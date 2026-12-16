"""Offline localization contract tests. No model or DB required."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from copy import deepcopy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import tecreg_assess_fr as lang
from assessment_intake import FACTS, CONTEXT
from assessment_report import DIMENSIONS, PROVIDER, DEPLOYER, GPAI, SYSTEMIC

class AssessmentFrenchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        p=self.root/'data/processed/ai_act_fr_extended.json';p.parent.mkdir(parents=True)
        record={'legal_id':'TEST:art_4','document_id':'TEST','legal_role':'operative','level':'article','source_anchor':'art_4','language':'en','text':'Article 4 English','source_file':'en.html'}
        self.record=record
        self.engine=type('Engine',(),{'records':[record]})()
        p.write_text(json.dumps([{**record,'language':'fr','text':'Article 4 français','source_file':'fr.html'}]),encoding='utf-8')
        self.evidence=lang.citation({'record':record,'excerpt':record['text']})
    def test_schema_complete(self):
        self.assertEqual(set(lang.QUESTIONS_FR),set(FACTS)|set(CONTEXT))
        original=[{'key':k,'question':v,'help':'','type':'boolean','group':'facts'} for k,v in FACTS.items()]
        translated=lang.schema_fr(original)
        self.assertEqual([x['key'] for x in translated],[x['key'] for x in original])
        self.assertEqual([x['type'] for x in translated],[x['type'] for x in original])
        self.assertNotEqual(translated[0]['question'],original[0]['question'])
    def test_obligation_coverage(self):
        self.assertEqual(set(DIMENSIONS),set(lang.DIMENSIONS_FR))
        self.assertTrue({r[0] for r in PROVIDER+DEPLOYER+GPAI+SYSTEMIC} <= set(lang.OBLIGATIONS_FR))
    def test_route_preserves_machine_fields(self):
        original={'stage':'identify','reason':'English','active_fields':['ai_system'],'terminal':False,'missing_fields':['ai_system'],'next_field':'ai_system'}
        localized=lang.route_fr(original)
        for k in original:
            if k!='reason':self.assertEqual(localized[k],original[k])
        self.assertEqual(localized['canonical_reason'],'English')
    def test_evidence_and_fallback(self):
        fr=lang._index(self.engine,self.root)
        out=lang.map_passages([self.evidence],fr)[0]
        self.assertIn('/FR/',out['url']);self.assertEqual(out['excerpt'],'Article 4 français')
        self.assertEqual(out['canonical_excerpt'],'Article 4 English')
        bad={**self.evidence,'legal_id':'other'}
        self.assertEqual(lang.map_passages([bad],fr)[0]['language'],'en')
    def test_model_keeps_original_input(self):
        def fake(system,description):
            self.assertIn('exact source quotations',system)
            self.assertEqual(description,'Projet français');return 'ok'
        self.assertEqual(lang.fr_model(fake)('test','Projet français'),'ok')
    def test_intake_quotes_preserved(self):
        original={'description':'Nous recrutons. Champ inconnu.','questions':{},'proposals':{'intended_purpose':{'value':'Recruter','quote':'Nous recrutons.'},'in_scope':{'value':True,'quote':'Champ inconnu.'}},'review':{'facts':{},'context':{},'acknowledged':False}}
        out=lang.intake_fr(original)
        self.assertEqual(out['description'],original['description']);self.assertEqual(out['review'],original['review'])
        self.assertEqual(out['proposals']['intended_purpose']['quote'],'Nous recrutons.')
        self.assertNotIn('in_scope',out['proposals']);self.assertIn('in_scope',out['questions'])
        self.assertIn('in_scope',original['proposals'])
    def test_report_codes_unchanged(self):
        row={'id':'A04','role':'provider','dimensions':['D01'],'obligation':'Support AI literacy appropriate to the context','evidence_requested':'Training plan and measures','condition':'','status_basis':'Insufficient reviewed company evidence','recommendation':'Confirm applicability and obtain evidence: Training plan and measures','status':'grey','applicability':'applies_on_reported_facts','reference':{'legal_id':'TEST:art_4','source_url':self.evidence['url']},'legal_evidence':[self.evidence]}
        original={'obligations':[row],'dimensions':[{'id':'D01','name':'Governance','obligation_ids':['A04']}],'limitations':['Preliminary article-level checklist, not exhaustive legal coverage.'],'classification':{'scope':'reported_in_scope','risk_classification':'high_risk_on_reported_facts','references':[row['reference']]},'missing_facts':['provider'],'as_of':'2026-12-16'}
        saved=deepcopy(original);out=lang.report_fr(original,self.engine,self.root)
        self.assertEqual(original,saved)
        for k in ('id','role','dimensions','status','applicability'):self.assertEqual(out['obligations'][0][k],row[k])
        self.assertEqual(out['classification']['risk_classification'],original['classification']['risk_classification'])
        self.assertEqual(out['missing_facts'],original['missing_facts']);self.assertEqual(out['as_of'],original['as_of'])
        self.assertIn('maîtrise',out['obligations'][0]['obligation']);self.assertIn('/FR/',out['obligations'][0]['reference']['source_url'])
        self.assertEqual(out['obligations'][0]['canonical_display']['obligation'],row['obligation'])
    def test_unknown_text_labelled(self):
        self.assertIn('Texte anglais',lang.display_text('Unmapped text'))

if __name__=='__main__':unittest.main()
