import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from assessment_intake import validate_proposals, propose, confirmed_report
from assessment_api import enrich_report
from assessment_guidance import guidance
from assessment_evidence import exact_evidence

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
        e = {"legal_id":"02024R1689-20260727:art_4_1","excerpt":"AI literacy","legal_role":"operative","url":"https://eur-lex.europa.eu/example"}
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

    def test_guidance_preserves_unknown_and_requires_review(self):
        description = "The application generates text in Belgium. Deployment is not established."
        class Engine:
            def answer(self, question, **kwargs):
                return {"evidence":[{"legal_id":"02024R1689-20260727:art_2_8","legal_role":"operative","excerpt":"Pre-market development and testing exclusion."}]}
        result = guidance({"description":description,"review":{"acknowledged":False,"facts":{},"context":{}}},Engine(),lambda *_:json.dumps({"findings":[{"field":"in_scope","value":True,"quote":"generates text in Belgium","legal_id":"02024R1689-20260727:art_2_8","reason":"EU connection","missing":"Deployment status"}]}))
        self.assertIsNone(result["guidance"]["findings"]["in_scope"]["value"])
        self.assertFalse(result["review"]["facts"])
        self.assertFalse(result["review"]["acknowledged"])

    def test_guidance_rejects_invented_quote(self):
        class Engine:
            def answer(self, question, **kwargs):
                return {"evidence":[{"legal_id":"02024R1689-20260727:art_3_1","legal_role":"operative","excerpt":"Definition"}]}
        result=guidance({"description":"A website."},Engine(),lambda *_:json.dumps({"findings":[{"field":"ai_system","value":True,"quote":"invented AI","legal_id":"02024R1689-20260727:art_3_1","reason":"Inference","missing":""}]}))
        self.assertFalse(result["guidance"]["findings"])

    def test_exact_paragraph(self):
        class Engine:
            records = [{"legal_id":"02024R1689-20260727:art_50_1","legal_role":"operative","text":"Direct interaction disclosure.","language":"en","document_id":"02024R1689-20260727","source_anchor":"art_50","source_file":"snapshot.html"}]
        result = exact_evidence(Engine(), ("art_50_1",), [{"legal_id":"02024R1689-20260727:art_50_4","legal_role":"operative","excerpt":"Unrelated paragraph"}])
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["excerpt"],"Direct interaction disclosure.")
        self.assertEqual(exact_evidence(Engine(), ("art_50_2",)), [])

if __name__ == "__main__":
    unittest.main()
