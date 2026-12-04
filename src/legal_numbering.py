"""Shared canonical numbering for identified EN/FR legal markers."""
import re
import unicodedata

# Recognise standard inserted-paragraph suffixes without losing their meaning.
FR_SUFFIXES = dict(zip(
    "bis ter quater quinquies sexies septies octies nonies decies".split(),
    "abcdefghi",
))


def canonical_number(marker):
    # Normalize formatting, not the original legal text.
    number = unicodedata.normalize("NFKC", marker).casefold().strip().rstrip(".)").strip()
    match = re.fullmatch(r"([0-9]+)\s*([a-z]*)", number)
    if not match:
        raise ValueError(f"Unrecognized legal number: {marker!r}")
    digits, suffix = match.groups()
    if suffix in FR_SUFFIXES:
        suffix = FR_SUFFIXES[suffix]
    elif len(suffix) > 2:
        raise ValueError(f"Unsupported legal suffix: {marker!r}")
    return digits + suffix


def is_quoted_number(marker):
    # XHTML adapter heuristic: do not confuse quoted amendments with own paragraphs.
    return marker.lstrip().startswith(("‘", "’", "“", "«", "'", '"'))
