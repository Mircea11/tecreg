"""Exact legal-unit selection for Assess, without changing Ask."""
from grounded_answer import citation

# Explicit anchors for the specific obligations, not merely the same article.
OBLIGATION_POINTS = {
    "A04": ("art_4_1",),
    "A02_PRIVACY": ("art_2_7",),
    "T50_1": ("art_50_1", "art_50_5"),
    "T50_2": ("art_50_2",),
    "T50_3": ("art_50_3", "art_50_5"),
    "T50_4": ("art_50_4", "art_50_5"),
    "D26_1": ("art_26_1",),
    "D26_2": ("art_26_2",),
    "D26_4": ("art_26_4",),
    "D26_5": ("art_26_5",),
    "D27": ("art_27_1",),
}

def exact_evidence(engine, points, retrieved=(), limit=2200):
    """Use only the frozen, validated corpus or existing retrieved excerpts.
    Never substitute a different paragraph if the requested unit is unavailable.
    """
    result = []
    for point in points:
        expected = "02024R1689-20260727:" + point
        records = [r for r in getattr(engine, "records", ())
                   if r.get("legal_id") == expected and r.get("legal_role") == "operative"]
        for r in records:
            text = r.get("text", "")
            if 0 < len(text) <= limit:
                result.append(citation({"record": r, "excerpt": text}))
                break
        else:
            match = next((e for e in retrieved if e.get("legal_id") == expected
                          and e.get("legal_role") == "operative"
                          and 0 < len(e.get("excerpt", "")) <= limit), None)
            if match:
                result.append(match)
    return result
