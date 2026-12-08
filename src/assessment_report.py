"""TECREG C05.2/3: preliminary obligation and evidence checklist.

Uses the frozen 2026-07-27 snapshot. Not a complete applicability determination.
Dates are general snapshot schedules, not individual legal deadlines.
No evidence is independently verified by this module.
"""
from datetime import date
import json
import sys
from assessment import Facts, classify, legal_reference, SNAPSHOT

DIMENSIONS = {
'D01':'Governance, accountability and competence',
'D02':'Risk management, safety and fundamental rights',
'D03':'Data governance and quality',
'D04':'Transparency and information',
'D05':'Human oversight and control',
'D06':'Technical performance, accuracy and robustness',
'D07':'Cybersecurity and resilience',
'D08':'Documentation, records and traceability',
'D09':'Conformity assessment and market access',
'D10':'Lifecycle monitoring, incidents and corrective actions',
'D11':'Privacy and personal data protection (relevance screening only)',
}
# Article-level checklist, deliberately not a complete catalogue of subparagraph duties.
# Each row: stable ID, article, dimensions, obligation summary, evidence request.
PROVIDER = [
('P09','art_9',['D02','D10'],'Maintain lifecycle risk management','Risk register, tests and review records'),
('P10','art_10',['D03','D11'],'Check data governance requirements where applicable','Training/validation/testing data governance records, applicability rationale'),
('P11','art_11',['D08'],'Prepare and maintain technical documentation','Technical file and change history'),
('P12','art_12',['D08','D10'],'Provide appropriate automatic logging','Logging design and tests'),
('P13','art_13',['D04'],'Provide information and instructions for deployers','Instructions for use'),
('P14','art_14',['D05'],'Enable effective human oversight','Oversight design, controls and tests'),
('P15','art_15',['D06','D07'],'Address accuracy, robustness and cybersecurity','Evaluation results and security controls'),
('P16','art_16',['D01','D08','D09','D10'],'Review provider duties and their conditions','Provider identity, quality system, records, conformity, registration and corrective-action evidence'),
('P17','art_17',['D01'],'Maintain quality management','Quality management documentation'),
('P43','art_43',['D09'],'Determine the relevant conformity assessment procedure','Conformity route and supporting assessment'),
]
DEPLOYER = [
('D26_1','art_26',['D01'],'Use the system in accordance with instructions','Operating procedures and instructions'),
('D26_2','art_26',['D05','D01'],'Assign competent, authorised and supported human oversight','Named oversight roles, training and authority'),
('D26_4','art_26',['D03'],'Ensure relevant and sufficiently representative inputs to the extent controlled','Input data controls and responsibility boundary'),
('D26_5','art_26',['D10'],'Monitor operation and act on risks and incidents','Monitoring, escalation and suspension procedures'),
('D26_other','art_26',['D04','D08','D09','D11'],'Review remaining deployer duties and their conditions','Log retention, registration, affected-person/workplace notices, data protection and other applicable records'),
]
GPAI = [
('G53','art_53',['D01','D04','D08'],'Review GPAI model-provider duties, including documentation, copyright and training-content summary','Model documentation, downstream information, copyright policy, summary; open-source exception assessment'),
('G54','art_54',['D01'],'Review authorised representative requirement','Establishment and representation information; applicable exceptions'),
]
SYSTEMIC = [
('G55','art_55',['D02','D06','D07','D10'],'Evaluate and mitigate systemic risks, report serious incidents and maintain cybersecurity','Evaluation, adversarial testing, risk mitigation, incident records and security evidence'),
]


def _iso(value):
    if not isinstance(value, str):
        raise ValueError('Date must be an ISO YYYY-MM-DD string')
    d = date.fromisoformat(value)
    if d.isoformat() != value:
        raise ValueError('Date must be an ISO YYYY-MM-DD string')
    return d


def _optional_bool(value, key):
    if value is not None and type(value) is not bool:
        raise ValueError(f'{key} must be true, false or null')
    return value


def build_report(facts, as_of, context=None, evidence=None):
    """Evidence input is human review only: {ID: {reference, finding, reviewed}}.

    'reviewed' means a human reports having reviewed the supplied evidence.
    No user/LLM can override legal applicability or mark N/A through evidence.
    """
    today = _iso(as_of)
    if today < _iso(SNAPSHOT):
        raise ValueError('Historical assessment before the working snapshot is not supported')
    context = {} if context is None else context
    evidence = {} if evidence is None else evidence
    if not isinstance(context, dict) or not isinstance(evidence, dict):
        raise ValueError('context and evidence must be objects')
    allowed = {'system_placed_on_market_date','model_placed_on_market_date','personal_data_processed','public_body_or_private_public_service','controls_input_data',
               'article_50_interaction','article_50_synthetic','article_50_emotion_biometric',
               'article_50_deepfake_public_interest'}
    if set(context)-allowed:
        raise ValueError('Unknown context fields: '+', '.join(sorted(set(context)-allowed)))
    date_keys = {'system_placed_on_market_date','model_placed_on_market_date'}
    system_placed = _iso(context['system_placed_on_market_date']) if context.get('system_placed_on_market_date') is not None else None
    model_placed = _iso(context['model_placed_on_market_date']) if context.get('model_placed_on_market_date') is not None else None
    for k in allowed-date_keys:
        _optional_bool(context.get(k),k)
    classification = classify(facts)
    rows = []
    missing = list(classification['missing_facts'])
    def ask(key):
        if key not in missing: missing.append(key)
    def add(spec, role, dates=(), applicability='candidate', condition='', transition=False):
        ident, art, dims, title, request = spec
        dates = list(dates)
        starts = [{'route':route,'date':d,'status':'general_date_reached' if today>=_iso(d) else 'future_general_date'} for route,d in dates]
        ref = legal_reference(art)
        row = {'id':ident,'role':role,'dimensions':dims,'obligation':title,'reference':ref,
               'applicability':applicability,'condition':condition,'general_application_dates':starts,
               'transition_review_required':transition,'evidence_requested':request,
               'evidence':None,'status':'grey','status_basis':'Insufficient reviewed company evidence',
               'recommendation':'Confirm applicability and obtain evidence: '+request}
        if applicability == 'not_applicable_on_reported_facts':
            row.update(status='N/A',status_basis=condition,recommendation='Retain documented applicability rationale; review if facts change.')
        rows.append(row)
    in_scope=facts.in_scope is True
    if in_scope and facts.ai_system is True:
        if facts.provider is True or facts.deployer is True:
            add(('A04','art_4',['D01'],'Support AI literacy appropriate to the context','Training plan and measures'), 'provider/deployer', [('general','2025-02-02')], 'applies_on_reported_facts')
        privacy=context.get('personal_data_processed')
        if privacy is None: ask('personal_data_processed')
        add(('A02_PRIVACY','art_2',['D11'],'Screen relevance of personal-data protection rules','Data inventory, purpose and applicable privacy framework; assess GDPR separately'),'relevant operator',[], 'not_applicable_on_reported_facts' if privacy is False else ('candidate' if privacy is True else 'undetermined'),'Reported absence of personal data' if privacy is False else 'Privacy relevance only; no GDPR compliance conclusion.')
        if facts.prohibited_practice is True:
            add(('A05','art_5',['D02'],'Resolve reported potential prohibited practice before proceeding','Specific practice, legal exception and verified facts'),'relevant operator',[('general','2025-02-02'),('amended provisions','2026-12-02')], 'critical_review','Reported trigger, not independently established prohibition')
        elif facts.prohibited_practice is None:
            add(('A05','art_5',['D02'],'Screen for prohibited practices','Intended use and Article 5 screening'),'relevant operator',[('general','2025-02-02'),('amended provisions','2026-12-02')], 'undetermined')
        routes = classification['high_risk_routes']
        route_dates = [(r, '2027-12-02' if r=='article_6_2_annex_III' else '2028-08-02') for r in routes]
        if routes:
            # Article 111(1)/(2) and sector-specific rules require human review.
            # Do not derive a system-specific due date from Article 113 alone.
            ask('article_111_high_risk_transition_review')
            if facts.provider is True:
                for spec in PROVIDER:
                    add(spec,'provider',route_dates,'candidate', 'Confirmed high-risk route on reported facts; provision-level conditions and transitions require review.',True)
            if facts.deployer is True:
                for spec in DEPLOYER:
                    applies='candidate'; condition='High-risk deployer duty; confirm provision-level conditions.'
                    if spec[0]=='D26_4':
                        v=context.get('controls_input_data')
                        if v is False:
                            applies='not_applicable_on_reported_facts'; condition='Deployer reports no control over input data.'
                        elif v is None:
                            applies='undetermined'; ask('controls_input_data')
                    add(spec,'deployer',route_dates,applies,condition,True)
                if 'article_6_2_annex_III' in routes:
                    point=facts.annex_iii_point.strip().lower().replace(' ','')
                    public=context.get('public_body_or_private_public_service')
                    if not point:
                        fr='undetermined'; ask('annex_iii_point')
                    elif point=='2' or point.startswith('2('):
                        fr='not_applicable_on_reported_facts'
                    elif point in ('5(b)','5(c)') or public is True:
                        fr='candidate'
                    elif public is False and point in {'1(a)','1(b)','1(c)','3(a)','3(b)','3(c)','3(d)','4(a)','4(b)','5(a)','5(d)','6(a)','6(b)','6(c)','6(d)','6(e)','7(a)','7(b)','7(c)','7(d)','8(a)','8(b)'}:
                        fr='not_applicable_on_reported_facts'
                    else:
                        fr='undetermined'; ask('public_body_or_private_public_service')
                    add(('D27','art_27',['D02','D05','D08'],'Review fundamental rights impact assessment requirement','Operator type, Annex III point, assessment and notification evidence'),'deployer',[('article_6_2_annex_III','2027-12-02')],fr,'Article 27(1): Annex III point 2 excluded; covered public-law/public-service deployers and points 5(b)/(c).',True)
        if classification.get('annex_iii_exception') and facts.provider is True:
            add(('A06_4','art_6',['D08','D09'],'Review documentation and registration for claimed Annex III derogation','Documented Article 6(3) assessment and registration review'),'provider',[('article_6_2_annex_III','2027-12-02')], 'candidate','Reported exception candidate, not confirmed non-high-risk classification.',True)
        if facts.article_50_trigger is not False:
            rules=[('T50_1','article_50_interaction','provider','Direct interaction disclosure'),('T50_2','article_50_synthetic','provider','Synthetic output marking'),('T50_3','article_50_emotion_biometric','deployer','Emotion recognition / biometric categorisation notice'),('T50_4','article_50_deepfake_public_interest','deployer','Deepfake / public-interest text disclosure')]
            for ident,key,role,title in rules:
                if getattr(facts,role) is not True: continue
                v=context.get(key)
                if v is None: ask(key)
                if v is False: continue
                schedule='2026-08-02'; condition='Review specific Article 50 exceptions, scope and disclosure timing.'
                if ident=='T50_2':
                    if system_placed is None: ask('system_placed_on_market_date'); condition+=' Article 111(4) transition unresolved.'
                    elif system_placed<_iso('2026-08-02'): schedule='2026-12-02'; condition+=' Reported pre-2 August 2026 placement: Article 111(4).'
                add((ident,'art_50',['D04','D08'],title,'Intended use, disclosure design, exception rationale and tests'),role,[('general/transition',''+schedule)],'candidate' if v is True else 'undetermined',condition,ident=='T50_2' and system_placed is None)
    if in_scope and facts.gpai_model_provider is True:
        d='2025-08-02'
        if model_placed is None: ask('model_placed_on_market_date')
        elif model_placed<_iso('2025-08-02'): d='2027-08-02'
        condition='Article 111(3) depends on reported model placement date; review applicable exceptions.'
        for spec in GPAI + (SYSTEMIC if facts.systemic_risk is True else []):
            add(spec,'GPAI model provider',[('general/transition',d)],'candidate',condition,model_placed is None)
    # Evidence is deliberately separate from classification and schedule.
    ids={r['id'] for r in rows}
    if set(evidence)-ids:
        raise ValueError('Unknown or non-selected evidence IDs: '+', '.join(sorted(set(evidence)-ids)))
    for r in rows:
        e=evidence.get(r['id'])
        if e is None: continue
        if not isinstance(e,dict) or set(e)-{'reference','finding','reviewed'}:
            raise ValueError(f"Invalid evidence entry: {r['id']}")
        reference=e.get('reference',''); finding=e.get('finding'); reviewed=e.get('reviewed',False)
        if not isinstance(reference,str) or not reference.strip() or type(reviewed) is not bool or finding not in {'supports_fulfilment','partial_or_concern','material_deficiency','insufficient'}:
            raise ValueError(f"Invalid evidence review: {r['id']}")
        r['evidence']={'reference':reference,'finding':finding,'reviewed':reviewed}
        # Do not assign green to unresolved applicability, transitions or a potential prohibition.
        if r['status']=='N/A' or not reviewed: continue
        if finding=='material_deficiency': r['status']='red'
        elif finding=='partial_or_concern': r['status']='amber'
        elif finding=='supports_fulfilment' and r['applicability']=='applies_on_reported_facts' and not r['transition_review_required'] and r['id']!='A05': r['status']='green'
        else: continue
        r['status_basis']='Human-reported evidence review; not independently verified. Timing and applicability remain separate.'
        r['recommendation']='Review and retain supporting evidence.' if r['status']=='green' else 'Investigate the reported finding and document corrective action.'
    dimensions=[{'id':k,'name':v,'obligation_ids':[r['id'] for r in rows if k in r['dimensions']]} for k,v in DIMENSIONS.items()]
    return {'snapshot':SNAPSHOT,'as_of':as_of,'classification':classification,'obligations':rows,
            'dimensions':dimensions,'missing_facts':missing,'review_required':True,
            'limitations':['Preliminary article-level checklist, not exhaustive legal coverage.',
             'General application dates are from the frozen snapshot, not verified current law or individual deadlines.',
             'Article 111 high-risk transitions and detailed exceptions require legal review; no automatic prohibition or compliance conclusion.',
             'Other operator roles, role changes, sector-specific duties and detailed Article 50/GPAI exceptions require further mapping.',
             'Grey means insufficient reviewed evidence, not noncompliance. Empty dimensions mean not mapped, not compliant or N/A.',
             'D11 is GDPR relevance screening only. No overall score or certificate.']}

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: python src/assessment_report.py docs/recruitment_report_example.json')
    with open(sys.argv[1],encoding='utf-8') as fp: data=json.load(fp)
    print(json.dumps(build_report(Facts(**data['facts']),data['as_of'],data.get('context'),data.get('evidence')),indent=2,ensure_ascii=False))
