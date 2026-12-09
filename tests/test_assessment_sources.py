import base64
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from assessment_sources import read_document, chunks, analyse_sources

def doc(name,text):
    return {"name":name,"data":base64.b64encode(text.encode()).decode()}

def model(system,text):
    proposals=[]
    if "Uses AI." in text or "No AI." in text:
        quote="No AI." if "No AI." in text else "Uses AI."
        proposals.append({"field":"ai_system","value":quote=="Uses AI.","quote":quote,"reason":"Explicit statement"})
    if "Inventory" in text:
        proposals.append({"field":"intended_purpose","value":"Inventory","quote":"Inventory","reason":"Explicit purpose"})
    return json.dumps({"proposals":proposals})

class SourceTests(unittest.TestCase):
    def test_text(self):
        d=doc("PLAN.md","Inventory")
        self.assertEqual(read_document(d["name"],d["data"]),[("text","Inventory")])
    def test_chunk_coverage(self):
        text="a"*17000
        rebuilt=""
        for start,part in chunks(text):
            self.assertLessEqual(len(part),5000)
            rebuilt+=part[max(0,len(rebuilt)-start):]
        self.assertEqual(rebuilt,text)
    def test_provenance(self):
        r=analyse_sources("",[doc("PLAN.md","Inventory. Uses AI.")],model)
        self.assertTrue(r["proposals"]["ai_system"]["value"])
        self.assertEqual(r["proposals"]["ai_system"]["source_name"],"PLAN.md")
        self.assertFalse(r["review"]["acknowledged"])
    def test_conflict(self):
        r=analyse_sources("",[doc("PLAN.md","Inventory. No AI."),doc("CHANGELOG.md","Inventory. Uses AI.")],model)
        self.assertNotIn("ai_system",r["proposals"])
        self.assertEqual(len(r["source_conflicts"]["ai_system"]),2)
    def test_unsupported(self):
        with self.assertRaises(ValueError):
            read_document("bad.exe",doc("bad.exe","abc")["data"])
    def test_empty(self):
        with self.assertRaises(ValueError):
            analyse_sources("",[doc("empty.md","")],model)
    def test_too_many_sources(self):
        with self.assertRaises(ValueError):
            analyse_sources("",[doc("a.md","a")]*9,model)
