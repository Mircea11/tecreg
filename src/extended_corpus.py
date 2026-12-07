# 01 — Import tools for file access, parsing and validation.

from pathlib import Path
from collections import Counter
import hashlib
import json
import re

from bs4 import BeautifulSoup


# 02 — Define source and output directories.

ROOT = Path(__file__).resolve().parent.parent

SOURCE = ROOT / "data/active/legislation"
OUTPUT = ROOT / "data/processed"

CONSOLIDATED_ID = "02024R1689-20260727"


# 03 — Calculate a file fingerprint to preserve provenance.

def fingerprint(path):

    return hashlib.sha256(path.read_bytes()).hexdigest()


# 04 — Extract annexes or recitals from a source document.
# Preserve their original document identity and legal role.

def extract_units(path, document_id, language, level):

    soup = BeautifulSoup(
        path.read_text(encoding="utf-8"),
        "html.parser"
    )

    patterns = {
        "annex": r"^anx_[ivxlcdm]+$",
        "recital": r"^rct_[0-9]+[a-z]*$"
    }

    elements = soup.find_all(
        id=re.compile(patterns[level], re.IGNORECASE)
    )

    source_hash = fingerprint(path)
    records = []

    for element in elements:

        anchor = element["id"]

        # Standardise annex identifiers using Roman numerals.
        if level == "annex":
            number = anchor.split("_", 1)[1].upper()
            anchor = f"anx_{number}"
            label = "Annex" if language == "en" else "Annexe"
            role = "operative"

        else:
            number = anchor.split("_", 1)[1]
            label = "Recital" if language == "en" else "Considérant"
            role = "interpretative"

        legal_id = f"{document_id}:{anchor}"

        record = {
            "document_id": document_id,
            "language": language,
            "legal_id": legal_id,
            "record_id": f"{legal_id}:{language}",
            "provision_id": anchor,
            "article_id": None,
            "article_number": f"{label} {number}",
            "paragraph_number": None,
            "original_paragraph_number": None,
            "title": f"{label} {number}",
            "text": element.get_text(" ", strip=True),
            "level": level,
            "legal_role": role,
            "source_file": path.name,
            "source_anchor": element["id"],
            "source_sha256": source_hash
        }

        records.append(record)

    return records


# 05 — Extend the existing structured corpus for one language.

def build_language(language):

    lang = language.upper()

    baseline = OUTPUT / f"ai_act_{language}_provisions.json"

    records = json.loads(
        baseline.read_text(encoding="utf-8")
    )

    # Confirm that the starting corpus is complete.
    baseline_counts = Counter(r["level"] for r in records)

    if baseline_counts != {"article": 119, "paragraph": 552}:
        raise ValueError(f"Unexpected baseline: {baseline_counts}")

    # Classify existing articles and paragraphs as operative provisions.
    records = [
        {**r, "legal_role": "operative"}
        for r in records
    ]

    # Extract the annexes from the consolidated regulation.
    records.extend(
        extract_units(
            SOURCE / f"REG-001_AI_Act_{lang}_consolidated_2026-07-27.html",
            CONSOLIDATED_ID,
            language,
            "annex"
        )
    )

    # Extract the recitals from the original regulation.
    records.extend(
        extract_units(
            SOURCE / f"REG-001_AI_Act_2024-1689_{lang}_OJ.html",
            "32024R1689",
            language,
            "recital"
        )
    )

    # Extract the recitals from the amending regulation.
    records.extend(
        extract_units(
            SOURCE / f"REG-001A_AI_Act_Amendment_2026-1744_{lang}_OJ.html",
            "32026R1744",
            language,
            "recital"
        )
    )

    return records


# 06 — Validate completeness and unique identifiers.

def validate(records):

    expected = Counter({
        "article": 119,
        "paragraph": 552,
        "annex": 14,
        "recital": 227
    })

    counts = Counter(r["level"] for r in records)

    if counts != expected:
        raise ValueError(f"Unexpected inventory: {counts}")

    # Validate recitals separately for each source regulation.
    recital_counts = Counter(
        r["document_id"]
        for r in records
        if r["level"] == "recital"
    )

    if recital_counts != {"32024R1689": 180, "32026R1744": 47}:
        raise ValueError("Unexpected recital distribution")

    ids = [r["legal_id"] for r in records]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate legal identifiers")

    if any(not r["text"].strip() for r in records):
        raise ValueError("Empty legal text")

    return counts


# 07 — Build and compare both language versions before saving.

def main():

    corpora = {
        language: build_language(language)
        for language in ("en", "fr")
    }

    for language, records in corpora.items():
        counts = validate(records)

        print(language.upper(), dict(counts))
        print("Total records:", len(records))

    # Compare canonical legal identities independently of language.
    en_ids = {r["legal_id"] for r in corpora["en"]}
    fr_ids = {r["legal_id"] for r in corpora["fr"]}

    if en_ids != fr_ids:
        raise ValueError(
            f"Bilingual mismatch: EN only={en_ids - fr_ids}, "
            f"FR only={fr_ids - en_ids}"
        )

    print("Bilingual identifier alignment: 100%")

    # Save the extended corpora separately from the historical baseline.
    for language, records in corpora.items():

        path = OUTPUT / f"ai_act_{language}_extended.json"

        content = json.dumps(
            records,
            ensure_ascii=False,
            indent=2
        ) + "\n"

        temporary = path.with_suffix(".json.tmp")
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(path)

        print("Saved:", path)
        print("SHA-256:", fingerprint(path))


# 08 — Execute only when the module is launched directly.

if __name__ == "__main__":
    main()