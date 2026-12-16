"""French display boundary for ASSESS. Never change classification or project evidence."""
from copy import deepcopy
import re
from pathlib import Path
from tecreg_language import french_index, french_evidence, LanguageUnavailable
from grounded_answer import citation

# Stable keys. Reviewed static wording; no model required for the questionnaire.
QUESTIONS_FR = {
'intended_purpose': ('Quelle est la destination (finalité prévue) du système ?', ''),
'ai_system': ('Le logiciel déduit-il ou génère-t-il des résultats à partir de données d’entrée au moyen d’un modèle d’IA ?', 'Article 3(1) : système automatisé qui déduit de ses entrées des prédictions, contenus, recommandations ou décisions, avec un certain degré d’autonomie. Un logiciel à règles fixes ne suffit pas à lui seul.'),
'in_scope': ('Le système est-il déjà utilisé conformément à sa destination ou fourni à des utilisateurs dans l’UE, plutôt qu’uniquement en développement ou en essai ?', 'Article 2 : vérifier les liens avec le marché ou l’utilisation dans l’UE et les exclusions. Certains travaux de recherche et essais avant mise sur le marché peuvent être exclus ; les essais en conditions réelles ne le sont pas automatiquement. La gratuité ou l’utilisation locale ne suffit pas à établir une exclusion.'),
'provider': ('Développez-vous ou faites-vous développer ce système, que vous fournissez ou mettez en service sous votre propre nom ?', 'Article 3(3) : un fournisseur de système peut utiliser un modèle existant. Un paiement n’est pas nécessaire.'),
'deployer': ('Votre organisation utilise-t-elle ce système d’IA sous son autorité à des fins professionnelles ?', 'Article 3(4) : rôle distinct de celui du fournisseur. L’usage personnel non professionnel est traité séparément.'),
'prohibited_practice': ('Un usage prévu ou prévisible correspond-il à une pratique interdite par l’article 5, après examen des exceptions ?', 'Vérifier notamment la manipulation préjudiciable, l’exploitation, la notation sociale et certains usages biométriques. Une absence d’information ne prouve pas l’absence de pratique interdite.'),
'annex_i_product_or_safety_component': ('L’IA fait-elle partie d’un produit réglementé relevant de l’annexe I, par exemple un dispositif médical ou une machine, ou en constitue-t-elle un composant de sécurité ?', 'Article 6(1) et annexe I : vérifier le produit et la procédure d’évaluation de la conformité.'),
'annex_i_third_party_required': ('Ce produit requiert-il une évaluation de la conformité par un organisme tiers ?', 'Question pertinente uniquement pour la branche annexe I.'),
'annex_iii_match': ('La destination du système correspond-elle à un usage sensible de l’annexe III (recrutement, éducation, crédit, services essentiels, biométrie, infrastructures critiques, police, migration ou justice) ?', 'Article 6(2) et annexe III : le seul secteur d’activité ne suffit pas à établir une correspondance.'),
'annex_iii_point': ('Quel point précis de l’annexe III correspond à la fonction confirmée ?', ''),
'profiling': ('Le système réalise-t-il un profilage de personnes physiques ?', ''),
'no_significant_risk_or_material_influence': ('Le système ne présente-t-il pas de risque important de préjudice et n’influence-t-il pas sensiblement le résultat des décisions au sens de l’article 6(3) ?', ''),
'article_6_3_condition': ('Une condition de dérogation de l’article 6(3) est-elle remplie ?', ''),
'article_50_trigger': ('Les utilisateurs interagissent-ils avec l’IA, reçoivent-ils des contenus générés par l’IA ou sont-ils concernés par les usages biométriques ou synthétiques visés ?', 'Article 50 : vérifier chaque fonctionnalité, les rôles et les exceptions. Toutes les obligations ne s’appliquent pas nécessairement.'),
'gpai_model_provider': ('L’organisation fournit-elle elle-même un modèle d’IA à usage général, au lieu de simplement en utiliser un ?', ''),
'systemic_risk': ('Son modèle d’IA à usage général est-il classé comme présentant un risque systémique ?', ''),
'personal_data_processed': ('Les entrées, sorties, journaux ou données stockées peuvent-ils contenir des informations relatives à des personnes identifiables ?', 'Article 2(7) : le droit applicable à la protection des données reste applicable. Une base dédiée n’est pas nécessaire pour traiter des données à caractère personnel.'),
'public_body_or_private_public_service': ('Le déployeur est-il un organisme public ou une entité privée assurant un service public ?', ''),
'controls_input_data': ('Le déployeur exerce-t-il un contrôle sur les données d’entrée ?', ''),
'article_50_interaction': ('Une interaction directe avec des personnes physiques est-elle prévue ?', ''),
'article_50_synthetic': ('Le système génère-t-il du son, des images, des vidéos ou du texte synthétiques ?', ''),
'article_50_emotion_biometric': ('Réalise-t-il une reconnaissance des émotions ou une catégorisation biométrique ?', ''),
'article_50_deepfake_public_interest': ('Génère-t-il des hypertrucages ou du texte destiné à informer le public sur des questions d’intérêt public ?', ''),
'system_placed_on_market_date': ('À quelle date le système d’IA a-t-il été mis sur le marché ?', ''),
'model_placed_on_market_date': ('À quelle date le modèle d’IA à usage général a-t-il été mis sur le marché ?', ''),
}
ROUTE_FR = {
'outside_scope':'Exclusion déclarée : vérifier son fondement juridique. D’autres textes peuvent s’appliquer.',
'not_ai':'Ni système d’IA ni fourniture de modèle d’IA à usage général déclarés. D’autres textes peuvent s’appliquer.',
'identify':'Identifier le système et l’activité de fourniture de modèle avant d’examiner le champ d’application.',
'scope':'Préciser le champ d’application territorial et matériel ainsi que les exclusions.',
'roles':'Identifier le rôle de l’organisation avant de déterminer ses obligations.',
'critical':'Indicateur déclaré de pratique interdite. Identifier la pratique précise et ses exceptions avant de poursuivre.',
'prohibition':'Examiner les usages prévus avant d’évaluer les autres obligations.',
'risk_screen':'Clarifier les branches pertinentes du haut risque ; les branches sans rapport restent inactives.',
'obligations':'Examiner uniquement les obligations activées et les preuves manquantes.',
}
DIMENSIONS_FR = dict(zip([f'D{i:02}' for i in range(1,12)], [
'Gouvernance, responsabilité et compétences','Gestion des risques, sécurité et droits fondamentaux','Gouvernance et qualité des données','Transparence et information','Contrôle humain','Performance technique, exactitude et robustesse','Cybersécurité et résilience','Documentation, enregistrements et traçabilité','Évaluation de la conformité et accès au marché','Suivi du cycle de vie, incidents et mesures correctives','Vie privée et protection des données (examen de pertinence uniquement)']))
# Titles and evidence requests keyed by stable obligation ID. A05 has two variants.
OBLIGATIONS_FR = {
'P09':('Maintenir la gestion des risques durant le cycle de vie','Registre des risques, essais et comptes rendus de revue'),
'P10':('Examiner les exigences applicables de gouvernance des données','Gouvernance des données d’entraînement, de validation et d’essai ; justification de l’applicabilité'),
'P11':('Établir et tenir à jour la documentation technique','Dossier technique et historique des modifications'),
'P12':('Prévoir un enregistrement automatique approprié','Conception et essais de la journalisation'),
'P13':('Fournir les informations et instructions aux déployeurs','Instructions d’utilisation'),
'P14':('Permettre un contrôle humain effectif','Conception, contrôles et essais de la supervision humaine'),
'P15':('Traiter l’exactitude, la robustesse et la cybersécurité','Résultats d’évaluation et mesures de sécurité'),
'P16':('Examiner les obligations du fournisseur et leurs conditions','Identité du fournisseur, système qualité, enregistrements, conformité, enregistrement et mesures correctives'),
'P17':('Maintenir un système de gestion de la qualité','Documentation de gestion de la qualité'),
'P43':('Déterminer la procédure d’évaluation de la conformité pertinente','Procédure et évaluation justificative'),
'D26_1':('Utiliser le système conformément aux instructions','Procédures et instructions d’utilisation'),
'D26_2':('Confier le contrôle humain à des personnes compétentes, autorisées et soutenues','Rôles désignés, formation et autorité'),
'D26_4':('Assurer la pertinence et la représentativité suffisante des entrées dans la mesure où elles sont contrôlées','Contrôles des données d’entrée et limites de responsabilité'),
'D26_5':('Surveiller le fonctionnement et agir sur les risques et incidents','Suivi, remontée des incidents et procédures de suspension'),
'D26_other':('Examiner les autres obligations du déployeur et leurs conditions','Conservation des journaux, enregistrement, information des personnes et au travail, protection des données et autres documents applicables'),
'G53':('Examiner les obligations du fournisseur de modèle d’IA à usage général, dont la documentation, le droit d’auteur et le résumé des contenus d’entraînement','Documentation du modèle, information en aval, politique de droit d’auteur, résumé et examen des exceptions open source'),
'G54':('Examiner l’exigence de mandataire','Établissement, représentation et exceptions applicables'),
'G55':('Évaluer et atténuer les risques systémiques, signaler les incidents graves et assurer la cybersécurité','Évaluations, essais contradictoires, atténuation, registre des incidents et preuves de sécurité'),
'A04':('Favoriser une maîtrise de l’IA adaptée au contexte','Plan et mesures de formation'),
'A02_PRIVACY':('Examiner la pertinence des règles de protection des données à caractère personnel','Inventaire des données, finalité et cadre applicable ; évaluer le RGPD séparément'),
'A05':('Examiner les pratiques interdites','Usage prévu et examen au regard de l’article 5'),
'D27':('Examiner l’obligation d’analyse d’impact sur les droits fondamentaux','Type d’opérateur, point de l’annexe III, analyse et notification'),
'A06_4':('Examiner la documentation et l’enregistrement liés à la dérogation alléguée de l’annexe III','Évaluation documentée au titre de l’article 6(3) et examen de l’enregistrement'),
'T50_1':('Information en cas d’interaction directe','Finalité, conception de l’information, justification des exceptions et essais'),
'T50_2':('Marquage des contenus synthétiques','Finalité, conception de l’information, justification des exceptions et essais'),
'T50_3':('Information sur la reconnaissance des émotions ou la catégorisation biométrique','Finalité, conception de l’information, justification des exceptions et essais'),
'T50_4':('Information sur les hypertrucages ou textes d’intérêt public','Finalité, conception de l’information, justification des exceptions et essais'),
}
TEXT_FR = {
'Insufficient reviewed company evidence':'Preuves de l’entreprise examinées insuffisantes',
'Reported absence of personal data':'Absence de données à caractère personnel déclarée',
'Privacy relevance only; no GDPR compliance conclusion.':'Examen de la pertinence du RGPD uniquement ; aucune conclusion de conformité au RGPD.',
'Reported trigger, not independently established prohibition':'Indicateur déclaré ; interdiction non établie indépendamment',
'Confirmed high-risk route on reported facts; provision-level conditions and transitions require review.':'Branche haut risque confirmée sur les faits déclarés ; conditions précises et dispositions transitoires à examiner.',
'High-risk deployer duty; confirm provision-level conditions.':'Obligation du déployeur d’un système à haut risque ; confirmer les conditions précises.',
'Deployer reports no control over input data.':'Le déployeur déclare ne pas contrôler les données d’entrée.',
'Article 27(1): Annex III point 2 excluded; covered public-law/public-service deployers and points 5(b)/(c).':'Article 27(1) : point 2 de l’annexe III exclu ; déployeurs de droit public ou de services publics visés et points 5(b)/(c).',
'Reported exception candidate, not confirmed non-high-risk classification.':'Exception potentielle déclarée ; classification hors haut risque non confirmée.',
'Review specific Article 50 exceptions, scope and disclosure timing.':'Vérifier les exceptions précises, le champ et le moment de l’information au titre de l’article 50.',
' Article 111(4) transition unresolved.':' Transition au titre de l’article 111(4) non résolue.',
' Reported pre-2 August 2026 placement: Article 111(4).':' Mise sur le marché déclarée avant le 2 août 2026 : article 111(4).',
'Article 111(3) depends on reported model placement date; review applicable exceptions.':'L’article 111(3) dépend de la date déclarée de mise sur le marché du modèle ; vérifier les exceptions applicables.',
'Human-reported evidence review; not independently verified. Timing and applicability remain separate.':'Examen des preuves déclaré par une personne, non vérifié indépendamment. Dates et applicabilité restent distinctes.',
'Retain documented applicability rationale; review if facts change.':'Conserver la justification documentée de l’applicabilité et réexaminer en cas de changement des faits.',
'Review and retain supporting evidence.':'Examiner et conserver les preuves justificatives.',
'Investigate the reported finding and document corrective action.':'Examiner le constat déclaré et documenter les mesures correctives.',
'Preliminary article-level checklist, not exhaustive legal coverage.':'Liste préliminaire par article, sans couverture juridique exhaustive.',
'General application dates are from the frozen snapshot, not verified current law or individual deadlines.':'Les dates générales proviennent de la version de référence figée ; elles ne constituent ni une vérification du droit actuel ni des échéances individuelles.',
'Article 111 high-risk transitions and detailed exceptions require legal review; no automatic prohibition or compliance conclusion.':'Les transitions haut risque de l’article 111 et les exceptions détaillées nécessitent une revue juridique ; aucune conclusion automatique d’interdiction ou de conformité.',
'Other operator roles, role changes, sector-specific duties and detailed Article 50/GPAI exceptions require further mapping.':'Les autres rôles, changements de rôle, obligations sectorielles et exceptions détaillées de l’article 50 ou des modèles d’IA à usage général restent à examiner.',
'Grey means insufficient reviewed evidence, not noncompliance. Empty dimensions mean not mapped, not compliant or N/A.':'Gris : preuves examinées insuffisantes, non pas non-conformité. Une dimension vide signifie non couverte, ni conforme ni non applicable.',
'D11 is GDPR relevance screening only. No overall score or certificate.':'D11 examine uniquement la pertinence du RGPD. Aucun score global ni certificat.',
}

def display_text(s):
    if not s: return s
    if s in TEXT_FR: return TEXT_FR[s]
    for suffix in (' Article 111(4) transition unresolved.', ' Reported pre-2 August 2026 placement: Article 111(4).'):
        if s.endswith(suffix) and s[:-len(suffix)] in TEXT_FR:
            return TEXT_FR[s[:-len(suffix)]] + TEXT_FR[suffix]
    return '[Texte anglais — traduction non disponible] ' + s


def schema_fr(fields):
    return [{**f, 'question': QUESTIONS_FR[f['key']][0], 'help': QUESTIONS_FR[f['key']][1]} for f in fields]


def route_fr(result):
    return {**result, 'canonical_reason': result['reason'], 'reason': ROUTE_FR[result['stage']]}


def fr_model(model):
    # Keep every quotation in the language and exact wording of its source.
    def call(system, description):
        return model(system + ' Write human-readable reasons, missing conditions, and advisory actions in French. Use the official French AI Act terminology (maîtrise de l’IA, fournisseur, déployeur, destination, modèle d’IA à usage général). Preserve all JSON keys, identifiers, codes, Boolean values, dates and exact source quotations. Do not translate a source quotation. Do not infer unknown facts.', description)
    return call


def _index(engine, root):
    return french_index(engine.records, Path(root) / 'data/processed/ai_act_fr_extended.json')


def map_passages(rows, fr):
    # Fail closed on mismatched legal ID/version; show explicitly labelled original.
    output = []
    for i, e in enumerate(rows,1):
        e={**e, 'evidence_id':e.get('evidence_id',f'E{i}')}
        try: output.extend(french_evidence([e], fr))
        except LanguageUnavailable:
            output.append({**e, 'language':'en', 'evidence_extent':'english_fallback'})
    return output


def fr_ref(ref, fr):
    if not isinstance(ref, dict): return ref
    if ref.get('legal_id') not in fr: return {**ref,'language':'en','evidence_extent':'english_fallback'}
    r = fr[ref['legal_id']]
    return {**ref, 'canonical_source_url':ref.get('source_url'), 'source_url':citation({'record':r,'excerpt':r['text']})['url'], 'language':'fr'}


def intake_fr(result, engine=None, root=None):
    result = deepcopy(result)
    result['language'] = 'fr'
    result['notice'] = 'Les propositions du modèle et les citations du projet ne sont pas des faits vérifiés. Seules les réponses revues par une personne entrent dans le moteur juridique. Les valeurs omises restent inconnues.'
    result['questions'] = {k:QUESTIONS_FR[k][0] for k in result.get('questions', {})}
    # Existing validator is English-oriented. Conservatively remove uncertain FR
    # candidates rather than treating a quote's presence as proof of a fact.
    uncertain = re.compile(r'\b(?:inconnu\w*|incertain\w*|à déterminer|à confirmer|pas encore (?:défini|connu|déterminé)\w*)\b', re.I)
    for k,p in list(result.get('proposals',{}).items()):
        if k != 'intended_purpose' and uncertain.search(p.get('quote','')):
            del result['proposals'][k]
            result['questions'][k] = QUESTIONS_FR[k][0]
            result.setdefault('rejected_proposals',[]).append({'field':k,'reason':'Information explicitement incertaine ; revue manuelle nécessaire.'})
    if result.get('guidance'):
        fr = _index(engine,root)
        g=result['guidance']
        g['questions']={k:{'question':QUESTIONS_FR[k][0],'help':QUESTIONS_FR[k][1]} for k in g.get('questions',{})}
        g['evidence']={k:map_passages(v,fr) for k,v in g.get('evidence',{}).items()}
        for finding in g.get('findings',{}).values():
            if finding.get('evidence'): finding['evidence']=map_passages([finding['evidence']],fr)[0]
            if uncertain.search(finding.get('quote','')): finding['value']=None
    return result


def report_fr(report, engine, root):
    """Localize display fields after confirmed_report and enrich_report finish."""
    out=deepcopy(report); fr=_index(engine,root); out['language']='fr'
    if out.get('progressive'): out['progressive']=route_fr(out['progressive'])
    for row in out['obligations']:
        canonical={k:row[k] for k in ('obligation','evidence_requested','condition','status_basis','recommendation')}
        row['canonical_display']=canonical
        title, evidence=OBLIGATIONS_FR.get(row['id'], (display_text(row['obligation']),display_text(row['evidence_requested'])))
        if row['id']=='A05' and row['applicability']=='critical_review':
            title,evidence='Clarifier la pratique potentiellement interdite déclarée avant de poursuivre','Pratique précise, exception juridique et faits vérifiés'
        row.update(obligation=title,evidence_requested=evidence,condition=display_text(row['condition']),status_basis=display_text(row['status_basis']))
        row['recommendation']='Confirmer l’applicabilité et obtenir les preuves : '+evidence if canonical['recommendation'].startswith('Confirm applicability and obtain evidence: ') else display_text(canonical['recommendation'])
        row['reference']=fr_ref(row['reference'],fr)
        row['legal_evidence']=map_passages(row.get('legal_evidence',[]),fr)
    for d in out['dimensions']:
        d['canonical_name']=d['name']; d['name']=DIMENSIONS_FR[d['id']]
    if out.get('classification',{}).get('references'):
        out['classification']['references']=[fr_ref(r,fr) for r in out['classification']['references']]
    out['canonical_limitations']=out['limitations'][:]
    out['limitations']=[display_text(x) for x in out['limitations']]
    out['additional_legal_evidence']=map_passages(out.get('additional_legal_evidence',[]),fr)
    for suggestion in out.get('proactive_suggestions',[]):
        if suggestion.get('evidence'): suggestion['evidence']=map_passages([suggestion['evidence']],fr)[0]
    return out
