# 01 — Import existing embedding functions.

import json
from collections import defaultdict

import httpx
import semantic_retrieval as sem


# 02 — Load both versions of the structured corpus.

baseline = json.loads(
    sem.CORPUS_PATH.read_text(encoding="utf-8")
)

extended_path = (
    sem.ROOT / "data/processed/ai_act_en_extended.json"
)

extended = json.loads(
    extended_path.read_text(encoding="utf-8")
)


# 03 — Compare embedding inputs using stable record identifiers.

baseline_by_id = {
    r["record_id"]: r for r in baseline
}

reusable = []
new_records = []
changed = []

for record in extended:

    previous = baseline_by_id.get(record["record_id"])

    if previous is None:
        new_records.append(record)

    elif sem.embedding_text(previous) == sem.embedding_text(record):
        reusable.append(record)

    else:
        changed.append(record)

print("Reusable embedding inputs:", len(reusable))
print("New records:", len(new_records))
print("Changed embedding inputs:", len(changed))


# 04 — Measure token lengths using the actual model tokenizer.

lengths = defaultdict(list)

with httpx.Client(timeout=180, trust_env=False) as client:

    for record in new_records + changed:

        count = sem.token_count(
            client,
            sem.embedding_text(record)
        )

        lengths[record["level"]].append(count)

        if record["level"] == "annex" or count > 8192:

            print(
                record["legal_id"],
                "tokens:", count,
                "TOO LONG" if count > 8192 else "OK"
            )


# 05 — Summarise token statistics by legal record type.

print("\nTOKEN STATISTICS")

for level, values in lengths.items():

    print(
        level,
        "| records:", len(values),
        "| min:", min(values),
        "| max:", max(values),
        "| average:", round(sum(values) / len(values), 1),
        "| exceeding 8192:", sum(v > 8192 for v in values)
    )