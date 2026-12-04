"""Deterministic exact references before topical search."""
import re
from legal_numbering import canonical_number, FR_SUFFIXES

# Recognise exact article references in English and French; no intent inference.
SUFFIX = "|".join(FR_SUFFIXES)
NUMBER = rf"[0-9]+(?:\s*(?:{SUFFIX}|[a-z]{{1,2}}))?"
REFERENCE = re.compile(rf"(?:article|art\.?)\s+({NUMBER}|premier)(?:\s*\(({NUMBER})\))?", re.I)


def route_query(question):
    text = question.strip().casefold()
    if not text:
        return "empty", None
    if text.isdigit():
        return "clarify", None
    match = REFERENCE.fullmatch(text)
    if match:
        article, paragraph = match.groups()
        article = "1" if article == "premier" else canonical_number(article)
        key = f"art_{article}"
        if paragraph:
            key += "_" + canonical_number(paragraph)
        return "reference", key
    return "topical", None


def lookup_reference(provision_id, records):
    # This local lookup assumes one document/language collection.
    return [r for r in records if r["provision_id"] == provision_id]


if __name__ == "__main__":
    from test_routing import ROUTER_CASES
    for question, route, key in ROUTER_CASES:
        assert route_query(question) == (route, key)
        print(repr(question), "->", (route, key))
    print("All routing tests passed.")
