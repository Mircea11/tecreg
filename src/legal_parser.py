"""EUR-Lex XHTML adapter; not a universal legal-document parser."""
from pathlib import Path
import re
from bs4 import BeautifulSoup
from legal_numbering import canonical_number, is_quoted_number

# Recognise complete article anchors, not nested title/paragraph IDs.
ARTICLE_ID = re.compile(r"^art_[0-9]+[a-z]*$")


def _read_articles(document_path):
    # Read once and retain each original HTML container for paragraph extraction.
    path = Path(document_path)
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    pairs = []
    for container in soup.find_all("div", class_="eli-subdivision", id=ARTICLE_ID):
        heading = container.find("p", class_=["title-article-norm", "oj-ti-art"])
        title = container.find("p", class_=["stitle-article-norm", "oj-sti-art"])
        if heading is None:
            raise ValueError(f"Missing article heading: {container.get('id')}")
        pairs.append((container, {
            "article_id": container["id"],
            "article_number": heading.get_text(" ", strip=True),
            "title": title.get_text(" ", strip=True) if title else "",
            "text": container.get_text(" ", strip=True),
            "source_file": path.name,
            "source_anchor": container["id"],
        }))
    validate_articles([record for _, record in pairs])
    return pairs


def extract_articles(document_path):
    # Expose the original article-level interface.
    return [record for _, record in _read_articles(document_path)]


def validate_articles(records):
    # Generic consistency checks; document-specific inventories belong in tests.
    ids = [record["article_id"] for record in records]
    if not ids or not all(ids) or len(ids) != len(set(ids)):
        raise ValueError("Missing or duplicate article identifiers")
    if any(not record["text"].strip() for record in records):
        raise ValueError("Empty article text")
    return {"articles": len(ids), "unique_ids": len(set(ids)), "status": "Structural validation passed"}


def extract_provisions(document_path):
    # Preserve complete parent articles, including quoted legislative amendments.
    provisions = []
    for container, article in _read_articles(document_path):
        provisions.append({**article, "provision_id": article["article_id"],
                           "paragraph_number": None, "original_paragraph_number": None,
                           "level": "article"})
        # Consolidated XHTML: numbered paragraphs are direct norm children.
        for paragraph in container.find_all("div", class_="norm", recursive=False):
            marker = paragraph.find("span", class_="no-parag", recursive=False)
            if marker is None:
                continue
            original = marker.get_text(" ", strip=True)
            if is_quoted_number(original):
                continue
            number = canonical_number(original)
            provisions.append({**article, "provision_id": f"{article['article_id']}_{number}",
                               "paragraph_number": number, "original_paragraph_number": original,
                               "text": paragraph.get_text(" ", strip=True), "level": "paragraph"})
    # Check that canonical identifiers remain unique and nonempty.
    ids = [record["provision_id"] for record in provisions]
    if len(ids) != len(set(ids)) or any(not r["text"].strip() for r in provisions):
        raise ValueError("Duplicate or empty legal provision")
    return provisions
