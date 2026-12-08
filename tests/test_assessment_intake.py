import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from assessment_intake import propose,confirmed_report,validate_proposals,strict_json

class IntakeTests(unittest.TestCase):
    desc='The tool answers legal questions. It generates text. It uses no personal data in this test.'
    def sample(self):
        return {'proposals':[{'field':'intended_purpose','value':'Answer legal questions','quote':'answers legal questions','reason':'Explicit purpose'},{'field':'article_50_synthetic','value':True,'quote':'It generates text.','reason':'Reported text generation'}]}
    def intake(self): return propose(self.desc,lambda *a:json.dumps(self.sample()))
    def test_extract(self): self.assertEqual(len(self.intake()['proposals']),2)
    def test_no_auto_confirm(self): self.assertEqual(self.intake()['review']['facts'],{})
    def test_unknown(self): self.assertIn('annex_iii_match',self.intake()['questions'])
    def test_quote_rejected(self):
        d=self.sample();d['proposals'][0]['quote']='invented';p,r=validate_proposals(self.desc,d);self.assertEqual(len(r),1);self.assertNotIn('intended_purpose',p)
    def test_type_rejected(self):
        d=self.sample();d['proposals'][1]['value']='true';self.assertEqual(len(validate_proposals(self.desc,d)[1]),1)
    def test_unknown_field(self):
        d=self.sample();d['proposals'][0]['field']='compliant';self.assertEqual(len(validate_proposals(self.desc,d)[1]),1)
    def test_duplicate(self):
        d=self.sample();d['proposals'].append(d['proposals'][0]);self.assertEqual(len(validate_proposals(self.desc,d)[1]),1)
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): strict_json('{"a":1,"a":2}')
    def test_requires_ack(self):
        with self.assertRaises(ValueError): confirmed_report(self.intake(),'2026-12-08')
    def test_no_candidate_leak(self):
        i=self.intake();i['review']['acknowledged']=True;r=confirmed_report(i,'2026-12-08');self.assertEqual(r['classification']['intended_purpose'],'');self.assertEqual(r['classification']['risk_classification'],'undetermined')
    def test_confirmed(self):
        i=self.intake();i['review']={'acknowledged':True,'facts':{'intended_purpose':'Answer legal questions','in_scope':True,'ai_system':True,'provider':True},'context':{'personal_data_processed':False}};r=confirmed_report(i,'2026-12-08');self.assertEqual(r['classification']['intended_purpose'],'Answer legal questions');self.assertEqual(len(r['dimensions']),11);self.assertTrue(all(x['status'] in {'grey','N/A'} for x in r['obligations']))
    def test_tampering(self):
        i=self.intake();i['description']='changed';i['review']['acknowledged']=True
        with self.assertRaises(ValueError): confirmed_report(i,'2026-12-08')
    def test_bad_confirmed_field(self):
        i=self.intake();i['review']={'acknowledged':True,'facts':{'compliant':True}}
        with self.assertRaises(ValueError): confirmed_report(i,'2026-12-08')

    def test_empty_retry(self):
        calls=iter([json.dumps({'proposals':[]}),json.dumps(self.sample())]);r=propose(self.desc,lambda *a:next(calls))
        self.assertEqual(len(r['proposals']),2);self.assertEqual(len(r['extraction_diagnostics']['attempts']),2);self.assertFalse(r['review']['acknowledged'])
    def test_empty_twice(self):
        r=propose(self.desc,lambda *a:'{"proposals":[]}');self.assertEqual(r['extraction_diagnostics']['status'],'no_candidates_manual_review_required');self.assertEqual(len(r['questions']),25)
    def test_retry_legal_field_rejected(self):
        calls=iter(['{"proposals":[]}',json.dumps({'proposals':[{'field':'in_scope','value':True,'quote':'The tool answers legal questions.','reason':'not explicitly established'}]})]);r=propose(self.desc,lambda *a:next(calls));self.assertNotIn('in_scope',r['proposals']);self.assertEqual(len(r['rejected_proposals']),1)
    def test_partial_retry(self):
        sample=self.sample();calls=iter([json.dumps({'proposals':[sample['proposals'][1]]}),json.dumps(sample)]);r=propose(self.desc,lambda *a:next(calls));self.assertEqual(len(r['proposals']),2);self.assertEqual(r['review']['facts'],{})
