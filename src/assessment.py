"""TECREG Assess: first-stage classification from confirmed facts.

Working legal snapshot 2026-07-27; not a current-law verification or certificate.
Unknown facts are None; no inference from absence of evidence.
This module is independent of the running Ask service.
"""
from dataclasses import dataclass, fields
from typing import Optional
import json
import sys

SNAPSHOT = '2026-07-27'
CELEX = '02024R1689-20260727'

@dataclass(frozen=True)
class Facts:
    intended_purpose: str = ''
    in_scope: Optional[bool] = None
    ai_system: Optional[bool] = None
    provider: Optional[bool] = None
    deployer: Optional[bool] = None
    prohibited_practice: Optional[bool] = None
    annex_i_product_or_safety_component: Optional[bool] = None
    annex_i_third_party_required: Optional[bool] = None
    annex_iii_match: Optional[bool] = None
    annex_iii_point: str = ''
    profiling: Optional[bool] = None
    no_significant_risk_or_material_influence: Optional[bool] = None
    article_6_3_condition: Optional[bool] = None
    article_50_trigger: Optional[bool] = None
    gpai_model_provider: Optional[bool] = None
    systemic_risk: Optional[bool] = None

    def __post_init__(self):
        for f in fields(self):
            v = getattr(self, f.name)
            if f.name in ('intended_purpose', 'annex_iii_point'):
                if not isinstance(v, str):
                    raise ValueError(f'{f.name} must be a string')
            elif v is not None and type(v) is not bool:
                raise ValueError(f'{f.name} must be true, false or null')
        if self.annex_iii_point and self.annex_iii_match is not True:
            raise ValueError('Annex III point requires a confirmed Annex III match')


def tri_and(*values):
    if False in values:
        return False
    return True if all(v is True for v in values) else None


def legal_reference(provision):
    return {'legal_id': f'{CELEX}:{provision}',
            'source_url': f'https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A{CELEX}#{provision}'}


def classify(f: Facts):
    missing = []
    refs = set()
    def ask(field):
        if field not in missing:
            missing.append(field)
    def review_flag(value, field):
        if value is None:
            ask(field)
            return 'undetermined'
        return 'triggered' if value else 'not_triggered'

    report = {'snapshot': SNAPSHOT, 'intended_purpose': f.intended_purpose,
              'basis': 'Confirmed structured input; underlying evidence not independently verified.',
              'scope': 'undetermined', 'prohibition': 'undetermined',
              'risk_classification': 'undetermined', 'high_risk_routes': [],
              'article_50': 'undetermined', 'gpai': 'undetermined',
              'roles': [], 'missing_facts': missing,
              'limitations': ['No compliance or certification conclusion.',
                              'Application dates, transitional rules and obligation-level conditions require the next assessment stage.',
                              'Classification uses reviewed inputs; extracted candidates are not independent verification.']}
    refs.add('art_2')
    if f.in_scope is False:
        report.update(scope='reported_out_of_scope', prohibition='not_evaluated',
                      risk_classification='not_evaluated', article_50='not_evaluated', gpai='not_evaluated')
    elif f.in_scope is None:
        ask('in_scope')
    elif f.ai_system is False and f.gpai_model_provider is False:
        report.update(scope='reported_out_of_scope', prohibition='not_evaluated',
                      risk_classification='not_evaluated', article_50='not_evaluated',
                      gpai='not_triggered', scope_reason='Neither AI system nor GPAI model provision reported')
        refs.add('art_3')
    else:
        report['scope'] = 'reported_in_scope'
        if not f.intended_purpose.strip():
            ask('intended_purpose')
        for role in (('provider', 'deployer') if f.ai_system is True else ()):
            value = getattr(f, role)
            if value is True:
                report['roles'].append(role)
            elif value is None:
                ask(role)
        report['gpai'] = review_flag(f.gpai_model_provider, 'gpai_model_provider')
        if f.gpai_model_provider is True:
            refs.add('art_53')
            if f.systemic_risk is True:
                report['gpai'] = 'systemic_risk_reported'
                refs.update(('art_51', 'art_55'))
            elif f.systemic_risk is None:
                ask('systemic_risk')
                refs.add('art_51')
        if f.ai_system is None:
            ask('ai_system')
        elif f.ai_system is False:
            report.update(prohibition='not_evaluated_for_model_only',
                          risk_classification='not_evaluated_for_model_only',
                          article_50='not_evaluated_for_model_only')
        else:
            refs.update(('art_5', 'art_6', 'art_50'))
            report['prohibition'] = review_flag(f.prohibited_practice, 'prohibited_practice')
            report['article_50'] = review_flag(f.article_50_trigger, 'article_50_trigger')
            if f.prohibited_practice is True:
                report['risk_classification'] = 'prohibition_review_priority'
            else:
                a1 = tri_and(f.annex_i_product_or_safety_component, f.annex_i_third_party_required)
                if a1 is None:
                    for field in ('annex_i_product_or_safety_component', 'annex_i_third_party_required'):
                        if getattr(f, field) is None: ask(field)
                if a1 is True:
                    report['high_risk_routes'].append('article_6_1_annex_I')
                    refs.add('anx_I')
                a3 = f.annex_iii_match
                if a3 is None:
                    ask('annex_iii_match')
                elif a3 is True:
                    refs.add('anx_III')
                    if not f.annex_iii_point:
                        ask('annex_iii_point')
                    # Profiling overrides the Article 6(3) derogation.
                    if f.profiling is True:
                        a3 = True
                    elif f.no_significant_risk_or_material_influence is False or f.article_6_3_condition is False:
                        a3 = True
                    elif (f.profiling is False and f.no_significant_risk_or_material_influence is True
                          and f.article_6_3_condition is True):
                        a3 = False
                        report['annex_iii_exception'] = 'reported_candidate_for_article_6_3_review'
                    else:
                        a3 = None
                        for field in ('profiling', 'no_significant_risk_or_material_influence', 'article_6_3_condition'):
                            if getattr(f, field) is None: ask(field)
                    if a3 is True:
                        report['high_risk_routes'].append('article_6_2_annex_III')
                if report['high_risk_routes']:
                    report['risk_classification'] = 'high_risk_on_reported_facts'
                elif a1 is False and a3 is False:
                    report['risk_classification'] = 'no_high_risk_route_identified_on_reported_facts'
                else:
                    report['risk_classification'] = 'undetermined'
                if report['high_risk_routes']:
                    refs.add('art_113')
    report['references'] = [legal_reference(r) for r in sorted(refs)]
    report['review_required'] = True
    return report


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python src/assessment.py <facts.json>')
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(classify(Facts(**json.load(f))), indent=2, ensure_ascii=False))
