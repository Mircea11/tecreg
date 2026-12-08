import sys
from pathlib import Path
import unittest
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from assessment import Facts
from assessment_report import build_report
from test_assessment import BASE

class ReportTests(unittest.TestCase):
    def report(self,f=BASE,ctx=None,evidence=None,as_of='2026-12-08'):
        return build_report(f,as_of,ctx,evidence)
    def row(self,r,id): return next(x for x in r['obligations'] if x['id']==id)
    def test_recruitment(self):
        r=self.report(ctx={'public_body_or_private_public_service':False})
        self.assertEqual(len(r['dimensions']),11)
        self.assertEqual(self.row(r,'D26_2')['general_application_dates'][0]['date'],'2027-12-02')
        self.assertEqual(self.row(r,'D27')['status'],'N/A')
        self.assertEqual(self.row(r,'D26_2')['status'],'grey')
        self.assertFalse(any(x['id']=='P09' for x in r['obligations']))
    def test_provider_annex_i(self):
        f=replace(BASE,provider=True,deployer=False,annex_iii_match=False,annex_iii_point='',annex_i_product_or_safety_component=True,annex_i_third_party_required=True)
        self.assertEqual(self.row(self.report(f),'P09')['general_application_dates'][0]['date'],'2028-08-02')
    def test_dual_route(self):
        f=replace(BASE,provider=True,annex_i_product_or_safety_component=True,annex_i_third_party_required=True)
        self.assertEqual(len(self.row(self.report(f),'P09')['general_application_dates']),2)
    def test_fria_public(self):
        self.assertEqual(self.row(self.report(ctx={'public_body_or_private_public_service':True}),'D27')['applicability'],'candidate')
    def test_fria_unknown(self):
        self.assertEqual(self.row(self.report(),'D27')['applicability'],'undetermined')
    def test_fria_insurance(self):
        f=replace(BASE,annex_iii_point='5(c)')
        self.assertEqual(self.row(self.report(f,{'public_body_or_private_public_service':False}),'D27')['applicability'],'candidate')
    def test_fria_infrastructure(self):
        f=replace(BASE,annex_iii_point='2')
        self.assertEqual(self.row(self.report(f,{'public_body_or_private_public_service':True}),'D27')['status'],'N/A')
    def test_no_scope(self): self.assertEqual(self.report(Facts(in_scope=False))['obligations'],[])
    def test_prohibition(self):
        r=self.report(replace(BASE,prohibited_practice=True))
        self.assertEqual(self.row(r,'A05')['applicability'],'critical_review')
        self.assertFalse(any(x['id']=='D26_2' for x in r['obligations']))
    def test_gpai_transition(self):
        f=Facts(in_scope=True,ai_system=False,gpai_model_provider=True,systemic_risk=True)
        self.assertEqual(self.row(self.report(f,{'model_placed_on_market_date':'2025-07-01'}),'G55')['general_application_dates'][0]['date'],'2027-08-02')
    def test_synthetic_transition(self):
        f=replace(BASE,provider=True,article_50_trigger=True)
        r=self.report(f,{'article_50_synthetic':True,'system_placed_on_market_date':'2026-07-01'})
        self.assertEqual(self.row(r,'T50_2')['general_application_dates'][0]['date'],'2026-12-02')
    def test_unreviewed_stays_grey(self):
        r=self.report(evidence={'A04':{'reference':'training log','finding':'supports_fulfilment','reviewed':False}})
        self.assertEqual(self.row(r,'A04')['status'],'grey')
    def test_human_review_green(self):
        r=self.report(evidence={'A04':{'reference':'training log','finding':'supports_fulfilment','reviewed':True}})
        self.assertEqual(self.row(r,'A04')['status'],'green')
    def test_transition_blocks_green(self):
        r=self.report(evidence={'D26_2':{'reference':'training log','finding':'supports_fulfilment','reviewed':True}})
        self.assertEqual(self.row(r,'D26_2')['status'],'grey')
    def test_red_finding(self):
        r=self.report(evidence={'D26_2':{'reference':'audit 1','finding':'material_deficiency','reviewed':True}})
        self.assertEqual(self.row(r,'D26_2')['status'],'red')
    def test_context_input(self):
        self.assertEqual(self.row(self.report(ctx={'controls_input_data':False}),'D26_4')['status'],'N/A')
        with self.assertRaises(ValueError): self.report(ctx={'controls_input_data':'false'})
    def test_invalid_evidence(self):
        with self.assertRaises(ValueError): self.report(evidence={'fake':{}})
    def test_historical_rejected(self):
        with self.assertRaises(ValueError): self.report(as_of='2025-01-01')

if __name__=='__main__':unittest.main()
