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
        e = {"legal_id":"02024R1689-20260727:art_4","excerpt":"AI literacy","url":"https://eur-lex.europa.eu/example"}
        class Engine:
            def answer(self, *args, **kwargs):
                return {"evidence":[e]}
        r = {"obligations":[{"reference":{"legal_id":e["legal_id"]},"obligation":"AI literacy","status":"grey"}],"classification":{"intended_purpose":"Test"},"missing_facts":[]}
        out = enrich_report(r, {"review":{}}, Engine(), lambda *_: json.dumps({"suggestions":[{"action":"Check training","legal_id":e["legal_id"]},{"action":"Invented","legal_id":"invalid"}]}))
        self.assertEqual(out["obligations"][0]["status"],"grey")
        self.assertEqual(out["obligations"][0]["legal_evidence"],[e])
        self.assertEqual(len(out["proactive_suggestions"]),1)

if __name__ == "__main__":
    unittest.main()
