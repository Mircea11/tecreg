import itertools
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from assessment_progressive import route, project_review
from assessment import Facts, classify

BASE=dict(intended_purpose="Test application",ai_system=True,gpai_model_provider=False,in_scope=True,provider=True,deployer=False,prohibited_practice=False,annex_i_product_or_safety_component=False,annex_iii_match=False)

class ProgressiveTests(unittest.TestCase):
    def test_scope_matrix(self):
        for scope,ai,model,provider,deployer,prohibited,annex_i,annex_iii in itertools.product((None,False,True),repeat=8):
            f=dict(intended_purpose="Test",in_scope=scope,ai_system=ai,gpai_model_provider=model,provider=provider,deployer=deployer,prohibited_practice=prohibited,annex_i_product_or_safety_component=annex_i,annex_iii_match=annex_iii)
            state,projected,context=project_review(f)
            active=set(state["active_fields"])
            self.assertTrue(set(state["missing_fields"])<=active)
            self.assertFalse(set(state["inactive_fields"])&active)
            if scope is False or (ai is False and model is False):
                self.assertTrue(state["terminal"])
                self.assertFalse(active&{"provider","deployer","prohibited_practice","annex_iii_match"})
                self.assertEqual(classify(Facts(**projected))["scope"],"reported_out_of_scope")
            if scope is None:
                self.assertFalse(active&{"provider","deployer","prohibited_practice","annex_iii_match"})
            if ai is False:
                self.assertFalse(active&{"provider","deployer","annex_iii_match"})
            if annex_i is not True:
                self.assertNotIn("annex_i_third_party_required",active)
            if annex_iii is not True:
                self.assertNotIn("annex_iii_point",active)

    def test_simple_application(self):
        r=route(BASE,dict(article_50_interaction=True,article_50_synthetic=False,personal_data_processed=False))
        self.assertEqual(r["stage"],"obligations")
        self.assertIn("article_50_trigger",r["missing_fields"])
        self.assertNotIn("annex_i_third_party_required",r["active_fields"])
        self.assertNotIn("systemic_risk",r["active_fields"])

    def test_model_only(self):
        r=route(dict(BASE,ai_system=False,gpai_model_provider=True))
        self.assertIn("systemic_risk",r["active_fields"])
        self.assertNotIn("provider",r["active_fields"])
        self.assertNotIn("prohibited_practice",r["active_fields"])

    def test_upstream_change(self):
        f=dict(BASE,annex_iii_match=True,annex_iii_point="4(a)",profiling=True)
        self.assertIn("annex_iii_point",route(f)["active_fields"])
        f["annex_iii_match"]=False
        state, projected, _=project_review(f)
        self.assertNotIn("annex_iii_point",projected)
        self.assertEqual(f["annex_iii_point"],"4(a)")
        self.assertNotIn("profiling",projected)

    def test_critical_priority(self):
        r=route(dict(BASE,prohibited_practice=True))
        self.assertEqual(r["stage"],"critical")
        self.assertNotIn("annex_iii_match",r["active_fields"])

if __name__=="__main__":
    unittest.main()
