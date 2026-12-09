import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from assessment_intake import validate_proposals, propose, confirmed_report
from assessment_api import enrich_report

class MVPTests(unittest.TestCase):
    def test_uncertain_privacy(self):
        q = "Personal data processing arrangements require further clarification."
        p, r = validate_proposals(q, {"proposals":[{"field":"personal_data_processed","value":False,"quote":q,"reason":"Unknown"}]})
        self.assertFalse(p)
        self.assertEqual(len(r),1)

    def test_provider_distinction(self):
        q = "The system uses an existing general-purpose language model."
        p, r = validate_proposals(q, {"proposals":[{"field":"provider","value":False,"quote":q,"reason":"Uses existing model"}]})
        self.assertFalse(p)

    def test_future_date(self):
        i = propose("Test project", lambda *_: '{"proposals":[]}')
        i["review"] = {"acknowledged":True,"facts":{},"context":{"model_placed_on_market_date":"2026-12-16"}}
        with self.assertRaises(ValueError):
            confirmed_report(i,"2026-12-09")

    def test_evidence_and_suggestion(self):
        e = {"legal_id":"02024R1689-20260727:art_4","excerpt":"AI literacy","legal_role":"operative","url":"https://eur-lex.europa.eu/example"}
        class Engine:
            def answer(self, *args, **kwargs):
                return {"evidence":[e]}
        r = {"obligations":[{"reference":{"legal_id":e["legal_id"]},"id":"A04","role":"provider","applicability":"candidate","obligation":"AI literacy","status":"grey"}],"classification":{"intended_purpose":"Test","scope":"reported_in_scope"},"missing_facts":[]}
        out = enrich_report(r, {"review":{}}, Engine(), lambda *_: json.dumps({"suggestions":[{"action":"Check training","legal_id":e["legal_id"]},{"action":"Invented","legal_id":"invalid"}]}))
        self.assertEqual(out["obligations"][0]["status"],"grey")
        self.assertEqual(out["obligations"][0]["legal_evidence"],[e])
        self.assertEqual(len(out["proactive_suggestions"]),1)

    def test_scope_gate(self):
        class Engine:
            def answer(self, *args, **kwargs):
                return {"evidence":[{"legal_id":"02024R1689-20260727:art_58_2"},{"legal_id":"02024R1689-20260727:art_2_1"}]}
        def forbidden(*args):
            self.fail("Generation must not run while scope is unresolved or excluded")
        for scope in ("undetermined", "reported_out_of_scope"):
            r = {"classification":{"scope":scope},"obligations":[],"missing_facts":["in_scope"]}
            out = enrich_report(r, {"review":{}}, Engine(), forbidden)
            self.assertEqual(out["proactive_suggestions"],[])
            self.assertEqual(len(out["additional_legal_evidence"]),1)
            self.assertTrue(out["additional_legal_evidence"][0]["legal_id"].endswith("art_2_1"))

    def test_no_unrelated_discovery(self):
        class Engine:
            def answer(self, *args, **kwargs):
                raise AssertionError("No obligation means no retrieval query")
        r = {"classification":{"scope":"reported_in_scope"},"obligations":[],"missing_facts":[]}
        out = enrich_report(r, {"review":{}}, Engine(), lambda *_: self.fail("No evidence"))
        self.assertEqual(out["proactive_suggestions"],[])
        self.assertEqual(out["additional_legal_evidence"],[])

if __name__ == "__main__":
    unittest.main()
