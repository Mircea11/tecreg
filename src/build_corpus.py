"""Build the reviewed EN/FR consolidation collections; no remote intake."""
from pathlib import Path
from collections import Counter
import hashlib
import json
from legal_parser import extract_provisions

ROOT = Path(__file__).resolve().parent.parent
DOCUMENT_ID = "02024R1689-20260727"


def build():
    # Keep version-specific metadata outside the generic parser.
    source_dir = ROOT / "data/active/legislation"
    output_dir = ROOT / "data/processed"
    collections = {}
    for language in ("EN", "FR"):
        path = source_dir / f"REG-001_AI_Act_{language}_consolidated_2026-07-27.html"
        records = extract_provisions(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        for record in records:
            legal_id = f"{DOCUMENT_ID}:{record['provision_id']}"
            record.update(document_id=DOCUMENT_ID, language=language.lower(),
                          legal_id=legal_id, record_id=f"{legal_id}:{language.lower()}",
                          source_sha256=digest)
        # Snapshot-specific regression checks, independently documented by ALTERTECREG.
        counts = Counter(r["level"] for r in records)
        if counts != {"article": 119, "paragraph": 552}:
            raise ValueError(f"Unexpected {language} snapshot inventory: {counts}")
        if sum(r["article_id"] == "art_9" and r["level"] == "paragraph" for r in records) != 10:
            raise ValueError(f"Unexpected Article 9 inventory: {language}")
        collections[language] = records
    # Verify both datasets before replacing either generated output.
    if {r["legal_id"] for r in collections["EN"]} != {r["legal_id"] for r in collections["FR"]}:
        raise ValueError("Bilingual legal identifier mismatch")
    output_dir.mkdir(parents=True, exist_ok=True)
    for language, records in collections.items():
        output = output_dir / f"ai_act_{language.lower()}_provisions.json"
        temp = output.with_suffix(".json.tmp")
        temp.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(output)
        print(language, dict(Counter(r["level"] for r in records)), "total:", len(records), "->", output)
    print("Bilingual identifier alignment: 100%")


if __name__ == "__main__":
    build()
