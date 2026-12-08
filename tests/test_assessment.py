import sys
from pathlib import Path
import unittest
from dataclasses import replace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from assessment import Facts, classify

BASE = Facts(intended_purpose='Recruitment candidate ranking', in_scope=True, ai_system=True,
             provider=False, deployer=True, prohibited_practice=False,
             annex_i_product_or_safety_component=False, annex_iii_match=True,
             annex_iii_point='4(a)', profiling=True, article_50_trigger=False, gpai_model_provider=False)

class AssessmentTests(unittest.TestCase):
    def test_unknown_scope(self):
        self.assertEqual(classify(Facts())['missing_facts'], ['in_scope'])
    def test_outside_scope(self):
        self.assertEqual(classify(Facts(in_scope=False))['risk_classification'], 'not_evaluated')
    def test_recruitment_profiling(self):
        self.assertEqual(classify(BASE)['high_risk_routes'], ['article_6_2_annex_III'])
    def test_prohibition_priority(self):
        self.assertEqual(classify(replace(BASE, prohibited_practice=True))['risk_classification'], 'prohibition_review_priority')
    def test_profiling_overrides_exception(self):
        self.assertEqual(classify(replace(BASE, no_significant_risk_or_material_influence=True, article_6_3_condition=True))['high_risk_routes'], ['article_6_2_annex_III'])
    def test_exception_requires_all_facts(self):
        x=replace(BASE, profiling=False, no_significant_risk_or_material_influence=True, article_6_3_condition=None)
        self.assertEqual(classify(x)['risk_classification'], 'undetermined')
        self.assertIn('annex_iii_exception', classify(replace(x, article_6_3_condition=True)))
    def test_annex_i(self):
        x=replace(BASE, annex_iii_match=False, annex_iii_point='', annex_i_product_or_safety_component=True, annex_i_third_party_required=True)
        self.assertEqual(classify(x)['high_risk_routes'], ['article_6_1_annex_I'])
    def test_independent_transparency(self):
        self.assertEqual(classify(replace(BASE, article_50_trigger=True))['article_50'], 'triggered')
    def test_gpai_model_only(self):
        x=Facts(in_scope=True, ai_system=False, gpai_model_provider=True, systemic_risk=True)
        self.assertEqual(classify(x)['gpai'], 'systemic_risk_reported')
        self.assertEqual(classify(x)['risk_classification'], 'not_evaluated_for_model_only')
    def test_reject_string_boolean(self):
        with self.assertRaises(ValueError): Facts(in_scope='false')
    def test_unknown_prohibition_preserved(self):
        self.assertIn('prohibited_practice', classify(replace(BASE, prohibited_practice=None))['missing_facts'])

if __name__ == '__main__': unittest.main()
