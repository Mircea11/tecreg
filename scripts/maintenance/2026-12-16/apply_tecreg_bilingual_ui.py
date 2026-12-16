#!/usr/bin/env python3
"""TECREG EN/FR frontend migration; requires verified checkpoint 4dd2e45.
Only changes the three HTML pages. Uses no external JS, APIs or dependencies.
"""
from pathlib import Path
import hashlib, json, re, subprocess, tempfile, shutil, sys
ROOT = Path.cwd()
BLOBS = {'index.html':'fb39031e83ac3bd908c3d7570eb9ea4363a39aed','workspace.html':'7c0aab471b9f28c2402fb23ae6aa07acdb78dfe5','assess.html':'0d1b7066f65e9453d4808c7e61f6cbea04c98807'}
MARKER='TECREG_BILINGUAL_UI_20261216'
# Display-only dictionary. Machine codes, exact legal/project quotes, and dates are not translated.
PAIRS = '''EU Technology Regulation Observatory|Observatoire européen de la réglementation technologique
Home|Accueil
Examples|Exemples
Development|Développement
About|À propos
Contact|Contact
EXPLORE|EXPLORER
UNDERSTAND|COMPRENDRE
ASSESS|ÉVALUER
AI, Data & Cybersecurity|IA, données et cybersécurité
Regulation Observatory|Observatoire réglementaire
Explore European technology legislation and prepare evidence-supported preliminary assessments of AI systems.|Explorer la législation européenne sur les technologies et préparer des évaluations préliminaires des systèmes d’IA fondées sur des éléments de preuve.
Open beta · live service|Bêta ouverte · service en ligne
Checking connection…|Vérification de la connexion…
Live tools require the application server. Examples are always accessible here.|Les outils interactifs nécessitent le serveur applicatif. Les exemples restent accessibles ici.
Service conditions|Conditions du service
Legal evidence|Sources juridiques
Preliminary assessment|Évaluation préliminaire
Explore legislation and inspect cited legal evidence.|Explorer la législation et consulter les sources citées.
Analyse a project, review facts and identify regulatory obligations.|Analyser un projet, vérifier les faits et identifier les obligations réglementaires.
Planned|Prévu
Track legislative changes and regulatory developments.|Suivre les évolutions législatives et réglementaires.
Mission|Mission
Our purpose|Notre objectif
From legal complexity to|De la complexité juridique à
practical intelligence.|l’information opérationnelle.
tecReg organises European technology regulation into searchable evidence. The current prototype provides legal evidence search and preliminary AI Act assessments. It does not certify compliance.|tecReg organise la réglementation technologique européenne en sources consultables. Le prototype permet la recherche juridique et des évaluations préliminaires au titre du règlement sur l’IA. Il ne certifie pas la conformité.
Shielded against noise|Filtrer le bruit
Independent and structured|Indépendant et structuré
From signals to action|Des signaux à l’action
Who it is for|Publics concernés
Tailored|Des analyses adaptées
insights by role|à chaque rôle
Structured views for different needs|Des analyses structurées pour différents besoins
across the technology regulation landscape.|dans la réglementation technologique.
AI developers|Développeurs d’IA
Understand requirements|Comprendre les exigences
and build with confidence.|et développer en connaissance de cause.
Companies|Entreprises
Stay compliant and|Préparer la conformité et
manage regulatory risk.|gérer le risque réglementaire.
Students|Étudiants
Learn and explore the|Apprendre et explorer le
regulatory landscape.|cadre réglementaire.
Specialists|Spécialistes
Deep insights for legal,|Analyses pour les métiers juridiques,
policy and compliance.|les politiques publiques et la conformité.
Always accessible|Toujours accessible
Explore examples|Explorer les exemples
Ask and Assess showroom|Démonstrations ASK et ASSESS
Browse illustrative examples without consuming credits, even when the application server is unavailable. These are curated demonstrations, not captured live outputs or individual legal assessments. The library will grow with reviewed results.|Consultez des exemples illustratifs sans consommer de crédits, même si le serveur est indisponible. Il s’agit de démonstrations préparées, non de résultats réels enregistrés ni d’évaluations juridiques individuelles. La bibliothèque sera enrichie de résultats examinés.
Ask · legal evidence|ASK · sources juridiques
What is an AI system?|Qu’est-ce qu’un système d’IA ?
Start with the AI Act definition: a machine-based system that operates with varying levels of autonomy and infers from inputs how to generate outputs. Review the actual function rather than relying on a product label.|Partir de la définition du règlement : un système automatisé qui fonctionne avec différents niveaux d’autonomie et déduit de ses entrées comment générer des sorties. Examiner la fonction réelle plutôt que le nom du produit.
Evidence to inspect:|Source à consulter :
Article 3(1), AI system definition.|Article 3, point 1 : définition du système d’IA.
Official AI Act text ↗|Texte officiel du règlement sur l’IA ↗
What is human oversight for high-risk AI?|Qu’est-ce que le contrôle humain des systèmes d’IA à haut risque ?
Article 14 requires high-risk systems to be designed for effective human oversight. Depending on the system, the designated person should understand limitations, monitor operation and be able to intervene or stop the system.|L’article 14 exige que les systèmes à haut risque permettent un contrôle humain effectif. Selon le système, la personne désignée doit comprendre les limites, surveiller le fonctionnement et pouvoir intervenir ou arrêter le système.
Article 14, especially paragraph 4.|Article 14, notamment le paragraphe 4.
When does an AI chatbot need transparency?|Quand un agent conversationnel doit-il respecter les obligations de transparence ?
Article 50(1) concerns systems intended to interact directly with natural persons. Assess whether people must be informed that they are interacting with AI, including the exception where this is obvious in context.|L’article 50, paragraphe 1, concerne les systèmes destinés à interagir directement avec des personnes physiques. Vérifier si celles-ci doivent être informées qu’elles interagissent avec une IA, notamment l’exception lorsque cela ressort clairement du contexte.
Article 50(1) and the application dates.|Article 50, paragraphe 1, et dates d’application.
Assess · project examples|ASSESS · exemples de projets
Stock inventory · deterministic reporting|Inventaire des stocks · rapports déterministes
Scenario:|Scénario :
SQL queries and fixed formulas produce inventory reports, without AI inference.|Des requêtes SQL et des formules fixes produisent des rapports de stocks sans inférence par IA.
Review:|À vérifier :
establish the actual functionality against Article 3(1). If no AI system is identified, record the reason; other data or security duties may still apply.|établir la fonction réelle au regard de l’article 3, point 1. Si aucun système d’IA n’est identifié, documenter le motif ; d’autres obligations de sécurité ou de données peuvent s’appliquer.
Recruitment · AI-assisted ranking|Recrutement · classement assisté par IA
a model ranks applicants for employment.|un modèle classe les candidats à un emploi.
Annex III, point 4(a); provider and deployer roles, profiling, Article 6 conditions, human oversight and supporting evidence. Do not equate risk classification with compliance.|Annexe III, point 4 a) ; rôles du fournisseur et du déployeur, profilage, conditions de l’article 6, contrôle humain et preuves. Ne pas confondre classification du risque et conformité.
Legal research · private practice|Recherche juridique · cabinet privé
a lawyer searches public case law using a retrieval-augmented assistant.|un avocat recherche la jurisprudence publique avec un assistant à recherche augmentée.
confirm intended user and purpose, check the distinction between private research and use by or on behalf of judicial authorities, review privacy, confidentiality and citation reliability. A final classification requires confirmed facts.|confirmer l’utilisateur et la destination, distinguer la recherche privée de l’utilisation par une autorité judiciaire ou pour son compte, examiner la vie privée, la confidentialité et la fiabilité des citations. La classification nécessite des faits confirmés.
Service information|Informations sur le service
Open beta|Bêta ouverte
Free trial · limited resources|Essai gratuit · ressources limitées
The public façade is independent of the application server. Live Ask and Assess depend on shared, limited computing resources. A reachable service may still be busy or reject a request when a quota is reached; retry when indicated. The examples above remain accessible without the application server.|Le site public est indépendant du serveur applicatif. ASK et ASSESS partagent des ressources de calcul limitées. Un service accessible peut être occupé ou refuser une demande si un quota est atteint ; réessayer selon les indications. Les exemples restent disponibles sans serveur applicatif.
AI requests per 24 hours|requêtes IA par 24 heures
between expensive requests|entre les requêtes coûteuses
document request per 24 hours, when enabled|demande de document par 24 heures, si activée
Limits are initial beta settings, per browser and verified network address group when enabled, subject to shared capacity. A document assessment and a generated report may consume separate credits. Public document intake is restricted to short TXT or Markdown files, up to 5,000 characters including the description. No registration required for anonymous access.|Les limites initiales de la bêta s’appliquent par navigateur et, si activé, par groupe d’adresses réseau vérifié, selon les ressources partagées. L’import de documents publics est limité aux fichiers TXT ou Markdown courts, jusqu’à 5 000 caractères description comprise. Aucune inscription requise pour l’accès anonyme.
Submit only non-confidential information. Trial identifiers and operational metadata support fair use and reliability monitoring. The monitoring database is not intended to retain prompts or document contents. Preliminary information, not a certificate of compliance or legal opinion.|Ne transmettez que des informations non confidentielles. Les identifiants d’essai et les métadonnées opérationnelles contribuent à l’équité d’accès et au suivi de la fiabilité. La base de suivi n’est pas destinée à conserver les requêtes ni les contenus des documents. Information préliminaire, sans certificat de conformité ni avis juridique.
Current coverage|Couverture actuelle
EU AI Act|Règlement européen sur l’IA
English legal evidence · Working legislative snapshot: 27 July 2026|Corpus juridique anglais · version de travail du 27 juillet 2026
Further development|Développements futurs
Legislative updates and regulatory monitoring.|Actualités législatives et veille réglementaire.
Extended coverage|Couverture élargie
GDPR, NIS2, Data Act, CRA and other instruments from the 26-document research corpus.|RGPD, NIS2, règlement sur les données, CRA et autres instruments du corpus de recherche de 26 documents.
Extended assessment|Évaluation élargie
Expanded document and URL intake, OCR, implementation cost estimates and assessment history.|Import étendu de documents et d’URL, OCR, estimation des coûts de mise en œuvre et historique des évaluations.
Independent project|Projet indépendant
About & contact|À propos et contact
· Creator and developer of tecReg|· Créateur et développeur de tecReg
Brussels-based professional with experience in industrial data, economic analysis and decision support, developing practical tools for European technology regulation and AI integration.|Professionnel basé à Bruxelles, expérimenté en données industrielles, analyse économique et aide à la décision, développant des outils pratiques pour la réglementation européenne et l’intégration de l’IA.
Feedback, professional collaboration and research enquiries are welcome.|Les retours, collaborations professionnelles et demandes de recherche sont les bienvenus.
Email contact|Contact par courriel
Developer on GitHub ↗|Développeur sur GitHub ↗
European technology regulation intelligence|Intelligence réglementaire européenne des technologies
Service & privacy|Service et confidentialité
© 2026 Sinapsa SRL Website and branding; third-party sources retain their respective rights.|© 2026 Sinapsa SRL — Site et identité visuelle ; les sources tierces conservent leurs droits respectifs.
Local application|Application locale
Development connection. Public beta availability is not checked here.|Connexion de développement. La disponibilité de la bêta publique n’est pas vérifiée ici.
Examples remain available during this check.|Les exemples restent disponibles pendant cette vérification.
Application reachable|Application accessible
Open beta · shared capacity and trial limits apply. Reachability does not guarantee every AI request will succeed.|Bêta ouverte · ressources partagées et limites d’essai. L’accessibilité ne garantit pas la réussite de chaque requête IA.
Service busy|Service occupé
Please retry shortly or explore the offline examples.|Réessayez prochainement ou consultez les exemples hors ligne.
Temporarily unavailable|Temporairement indisponible
Live analysis cannot be reached. Explore examples and service information below.|L’analyse interactive est indisponible. Consultez les exemples et informations ci-dessous.
AI Act · Working legislative snapshot|Règlement sur l’IA · version législative de travail
Ask — legal evidence workspace|ASK — espace de recherche juridique
English evidence and model-generated explanations. Consolidated snapshot: 27 July 2026. For project-specific assessment, use Assess.|Recherche dans le corpus anglais et explications traduites par l’IA. Version consolidée du 27 juillet 2026. Pour évaluer un projet, utilisez ASSESS.
Use non-confidential information only. A trial cookie and local operational metadata help enforce usage limits and monitor service reliability. This is a preliminary information service.|Ne transmettez que des informations non confidentielles. Un cookie d’essai et des métadonnées opérationnelles locales permettent de gérer les limites d’utilisation et de suivre la fiabilité du service. Ce service fournit des informations préliminaires.
01 / Input|01 / Saisie
Question|Question
Enter a legal question|Saisissez une question juridique
What does Article 14(4) require?|Qu’exige l’article 14, paragraphe 4 ?
Generate an explanation|Générer une explication
Ask TECREG|Interroger TECREG
New question|Nouvelle question
Ready|Prêt
Example questions|Exemples de questions
When does the AI Act apply?|Quand le règlement sur l’IA s’applique-t-il ?
Which AI systems are covered by Annex III?|Quels systèmes d’IA relèvent de l’annexe III ?
02 / Evidence|02 / Sources
Legal source extracts|Extraits des sources juridiques
Operative text and interpretative context are displayed separately.|Les dispositions et le contexte interprétatif sont affichés séparément.
Submit a question to retrieve sources.|Soumettez une question pour rechercher des sources.
03 / Output|03 / Résultat
Generated explanation|Explication générée
Generated text is not official legislation or an independently verified legal conclusion. Check the linked sources.|Le texte généré n’est ni un texte législatif officiel ni une conclusion juridique vérifiée indépendamment. Consultez les sources liées.
No explanation generated yet.|Aucune explication générée pour le moment.
Open official source|Ouvrir la source officielle
Source link unavailable|Lien vers la source indisponible
Operative provisions|Dispositions normatives
Interpretative context|Contexte interprétatif
No validated evidence selected. Refine the question or inspect the source.|Aucune source validée sélectionnée. Précisez la question ou consultez le texte officiel.
Partial explanation; some claims could not be validated. Check all source extracts.|Explication partielle ; certaines affirmations n’ont pas pu être validées. Vérifiez tous les extraits.
Interpretative context —|Contexte interprétatif —
Sources:|Sources :
No validated explanation. Read the original evidence; completeness is not guaranteed.|Aucune explication validée. Consultez les sources originales ; l’exhaustivité n’est pas garantie.
No explanation: insufficient validated evidence.|Aucune explication : sources validées insuffisantes.
Evidence exceeds the configured prompt budget. Read the source extracts.|Les sources dépassent la limite de contexte configurée. Consultez les extraits.
Model output did not pass citation-format checks. Read the source extracts.|La sortie du modèle n’a pas satisfait les contrôles du format des citations. Consultez les extraits.
The explanation service is unavailable. Legal evidence remains available.|Le service d’explication est indisponible. Les sources juridiques restent disponibles.
No validated explanation.|Aucune explication validée.
Evidence-only mode.|Mode sources uniquement.
Evidence available|Sources disponibles
Insufficient relevant evidence|Sources pertinentes insuffisantes
Evidence selection could not be validated|La sélection des sources n’a pas pu être validée
More information needed|Informations complémentaires nécessaires
Source unavailable|Source indisponible
Request outside supported scope|Demande hors du champ pris en charge
Reference not found|Référence introuvable
Waiting for the model or preparing your answer…|Attente du modèle ou préparation de votre réponse…
Request failed:|Échec de la demande :
Pilot access. Service limits apply.|Accès pilote. Les limites du service s’appliquent.
ASK submissions and|requêtes ASK et
 automatic project analyses per 24 hours. Reports do not count towards these limits. One model request at a time, up to | analyses automatiques de projet par 24 heures. Les rapports ne sont pas comptabilisés dans ces limites. Une requête modèle à la fois, jusqu’à 
 waiting. | en attente. 
 text document request(s) per 24 hours; one TXT or Markdown file, up to | demande(s) de document texte par 24 heures ; un fichier TXT ou Markdown, jusqu’à 
 characters.| caractères.
Public document intake is temporarily disabled.|L’import de documents publics est temporairement désactivé.
Trusted tester access|Accès testeur autorisé
Assess — preliminary regulatory assessment|ASSESS — évaluation réglementaire préliminaire
AI Act working snapshot: 27 July 2026. Human-confirmed facts and deterministic assessment. Not a certificate of compliance.|Version de travail du règlement sur l’IA : 27 juillet 2026. Faits confirmés par une personne et évaluation déterministe. Aucun certificat de conformité.
1. Describe your application|1. Décrivez votre application
Tell us what you built, what it does, who uses it and where. No knowledge of the AI Act is needed.|Décrivez votre application, ses fonctions, ses utilisateurs et les lieux d’utilisation. Aucune connaissance préalable du règlement sur l’IA n’est nécessaire.
Describe the organisation, intended use, AI functionality, users, data and operational context.|Décrivez l’organisation, la destination, les fonctions d’IA, les utilisateurs, les données et le contexte opérationnel.
Need help describing your project? · View a template|Besoin d’aide pour décrire votre projet ? · Voir un modèle
Insert template once|Insérer le modèle une fois
Project documents|Documents du projet
— optional, select multiple files|— facultatif, sélectionner plusieurs fichiers
Up to eight files, 5 MB each, 10 MB total. Documents are processed by this TECREG server. Scanned pages require future OCR support. Website links are not yet retrieved automatically.|Jusqu’à huit fichiers, 5 Mo chacun, 10 Mo au total (selon les limites du service). Les documents sont traités par ce serveur TECREG. Les pages scannées nécessiteront l’OCR. Les liens web ne sont pas encore récupérés automatiquement.
Analyse project|Analyser le projet
Manual review|Revue manuelle
2. Review and complete the facts|2. Vérifiez et complétez les faits
Model suggestions are not confirmed facts. Resolve red questions first. Review reported facts before confirming. Yellow indicates a potential check; grey indicates an optional or conditional field.|Les suggestions du modèle ne sont pas des faits confirmés. Traitez d’abord les questions rouges. Vérifiez les faits déclarés avant de confirmer. Jaune : contrôle potentiel ; gris : champ facultatif ou conditionnel.
Fast Track|Parcours rapide
Extensive Review|Revue approfondie
I have checked the information above. Unanswered questions may remain unknown.|J’ai vérifié les informations ci-dessus. Les réponses manquantes peuvent rester inconnues.
Confirm the project information, not legal compliance. TECREG will produce a conditional assessment where information is missing.|Confirmez les informations du projet, et non la conformité juridique. TECREG produira une évaluation conditionnelle lorsque des informations manquent.
Assessment date|Date d’évaluation
Generate preliminary report|Générer le rapport préliminaire
3. Preliminary assessment report|3. Rapport d’évaluation préliminaire
Previous report — answers have changed. Generate a new report before using these findings.|Rapport précédent — les réponses ont changé. Générez un nouveau rapport avant d’utiliser ces constats.
Download JSON report|Télécharger le rapport JSON
Preparing manual review...|Préparation de la revue manuelle…
Waiting for the model or extracting project facts…|Attente du modèle ou extraction des faits du projet…
Document intake requires Analyse project. For manual review, remove files and enter a description.|L’import nécessite l’analyse du projet. Pour la revue manuelle, retirez les fichiers et saisissez une description.
Upload limits exceeded.|Limites d’import dépassées.
Analysing documents in bounded sections. Large documents require multiple local model calls.|Analyse des documents par sections limitées. Les documents volumineux nécessitent plusieurs appels au modèle local.
Document analysis —|Analyse documentaire —
 sources| sources
 extracted characters| caractères extraits
 conflicting fields · | champs contradictoires · 
 sections with no validated extraction or errors. Review conflicts and do not assume complete coverage.| sections sans extraction validée ou avec erreur. Examinez les contradictions ; la couverture n’est pas nécessairement complète.
 project facts identified. Review the preliminary interpretation and answer what you know.| faits du projet identifiés. Vérifiez l’interprétation préliminaire et répondez selon vos connaissances.
Screening unavailable:|Examen indisponible :
Project purpose|Destination du projet
AI functionality|Fonctionnalités d’IA
AI Act applicability|Applicabilité du règlement sur l’IA
Supplier role|Rôle de fournisseur
Professional use|Utilisation professionnelle
Prohibited uses|Usages interdits
Regulated products|Produits réglementés
Sensitive use cases|Usages sensibles
Transparency|Transparence
AI model supplier|Fournisseur de modèle d’IA
Personal data|Données à caractère personnel
All relevant questions for the active assessment branch are available.|Toutes les questions pertinentes pour la branche active sont disponibles.
Answer the priority questions or leave them unknown. A preliminary report is always available.|Répondez aux questions prioritaires ou laissez-les inconnues. Un rapport préliminaire reste disponible.
Calculating relevant assessment questions…|Calcul des questions d’évaluation pertinentes…
Inactive|Inactif
Risk flagged|Risque signalé
Answered|Réponse fournie
Clarify|Clarifier
Review|Examiner
Yes|Oui
No|Non
Provided|Renseigné
 details available · | éléments renseignés · 
 priority questions · | questions prioritaires · 
 further checks| contrôles supplémentaires
Hide answered questions|Masquer les questions traitées
Show answered questions|Afficher les questions traitées
Hide further checks|Masquer les contrôles supplémentaires
Show further checks|Afficher les contrôles supplémentaires
Review available information|Examiner les informations disponibles
Conditional|Conditionnel
Sensitive use — specific activity|Usage sensible — activité précise
What does your AI application do in this sensitive area?|Que fait votre application d’IA dans ce domaine sensible ?
Not sure / none selected|Incertain / aucune sélection
Remote biometric identification|Identification biométrique à distance
Biometric categorisation by sensitive characteristics|Catégorisation biométrique selon des caractéristiques sensibles
Emotion recognition|Reconnaissance des émotions
Safety components for critical infrastructure|Composants de sécurité d’infrastructures critiques
Education admission or access|Admission ou accès à l’éducation
Evaluate learning outcomes|Évaluer les acquis d’apprentissage
Determine education level|Déterminer le niveau d’éducation
Monitor prohibited behaviour during tests|Surveiller les comportements interdits durant les épreuves
Recruitment: analyse, filter, rank or evaluate applicants|Recrutement : analyser, filtrer, classer ou évaluer les candidats
Employment decisions, task allocation or worker monitoring|Décisions d’emploi, attribution de tâches ou suivi des travailleurs
Eligibility for public assistance or services|Admissibilité aux aides ou services publics
Creditworthiness assessment|Évaluation de la solvabilité
Life or health insurance risk and pricing|Risques et tarification en assurance vie ou santé
Emergency dispatch or patient triage|Orientation des secours ou triage des patients
Law enforcement victim risk|Risque d’être victime d’une infraction
Law enforcement polygraphs|Polygraphes dans la répression des infractions
Law enforcement evidence reliability|Fiabilité des preuves dans la répression des infractions
Law enforcement offending risk|Risque de commission d’infractions
Law enforcement profiling|Profilage dans la répression des infractions
Migration polygraphs|Polygraphes dans le contexte migratoire
Migration risk assessment|Évaluation des risques migratoires
Asylum, visa or residence applications|Demandes d’asile, de visa ou de séjour
Migration identification|Identification dans le contexte migratoire
Judicial research or application of law|Recherche judiciaire ou application du droit
Influence elections or referendums|Influencer des élections ou référendums
Suggested category: recruitment and selection — Annex III 4(a). Confirm that the application actually evaluates, filters or ranks applicants.|Catégorie suggérée : recrutement et sélection — annexe III, point 4 a). Confirmez que l’application évalue, filtre ou classe effectivement les candidats.
Confirm recruitment use (4(a))|Confirmer l’usage de recrutement (4 a))
Select the actual function, not the legal reference. Leave unknown if uncertain. Multiple use cases require separate review in this prototype.|Sélectionnez la fonction réelle, pas la référence juridique. Laissez inconnu en cas de doute. Les usages multiples nécessitent une revue séparée dans ce prototype.
Unknown / not sure|Inconnu / incertain
Unknown|Inconnu
Preliminary interpretation:|Interprétation préliminaire :
Still to clarify:|À préciser :
Use suggested answer|Utiliser la réponse suggérée
Use suggested answer (|Utiliser la réponse suggérée (
Conflicting source claims — choose the current fact or leave unknown.|Sources contradictoires — choisissez le fait actuel ou laissez inconnu.
Source:|Source :
Why this matters / supporting evidence|Pourquoi cette question / sources justificatives
Done · next question|Terminé · question suivante
Answers updated. Generate the report again to refresh the findings.|Réponses mises à jour. Régénérez le rapport pour actualiser les constats.
Please tick the highlighted confirmation box immediately above. Unknown answers are allowed.|Cochez la case de confirmation mise en évidence ci-dessus. Les réponses inconnues sont autorisées.
Waiting for the model or generating your report…|Attente du modèle ou génération du rapport…
Assessment generated.|Évaluation générée.
Read official provision|Lire la disposition officielle
Critical review|Revue critique
Review required|Revue nécessaire
Evidence supports|Éléments justificatifs
Evidence missing|Preuves manquantes
Not mapped|Non couvert
Evidence supports mapped duties|Preuves à l’appui des obligations identifiées
Assessment:|Évaluation :
 · Legal snapshot: | · Version législative : 
Reported|Déclaré
Critical|Critique
Reported outside AI Act scope|Hors du champ du règlement selon les déclarations
Reported within AI Act scope|Dans le champ du règlement selon les déclarations
AI Act applicability unresolved|Applicabilité du règlement à clarifier
Based on reviewed user information; not an independent legal conclusion.|Fondé sur les informations revues par l’utilisateur ; pas de conclusion juridique indépendante.
Confirm scope and any exclusions before assessing obligations.|Confirmez le champ d’application et les exclusions avant d’évaluer les obligations.
Preliminary|Préliminaire
Risk:|Risque :
Reported facts (|Faits déclarés (
Resolve next|Points à clarifier
Identify the specific sensitive activity|Identifier l’activité sensible précise
Verify the applicable transition and deadline (Article 111)|Vérifier la transition et l’échéance applicables (article 111)
Check the actual market placement date, subsequent significant design changes and applicable transitional rules with a qualified reviewer. This remains an external legal-review task; the prototype cannot resolve it automatically.|Vérifier la date réelle de mise sur le marché, les modifications importantes de conception et les dispositions transitoires avec un spécialiste. Cette revue juridique externe ne peut être résolue automatiquement par le prototype.
Obligations and review priorities (|Obligations et priorités de revue (
Colour indicates review priority; evidence status is shown separately. An answered question is not proof of compliance.|La couleur indique la priorité de revue ; l’état des preuves est distinct. Une réponse ne prouve pas la conformité.
Evidence:|Preuves :
Not verified|Non vérifié
Supports fulfilment|Éléments à l’appui du respect
Partial evidence|Preuves partielles
Reported deficiency|Insuffisance déclarée
Not applicable|Non applicable
What to review next|Éléments à examiner ensuite
Document the applicability and implementation evidence.|Documenter l’applicabilité et les preuves de mise en œuvre.
Collect the relevant records, check whether they support fulfilment, and document any gaps. Evidence review is not yet available in this preliminary report.|Rassembler les pièces pertinentes, vérifier si elles attestent le respect des obligations et documenter les lacunes. La revue des preuves n’est pas encore disponible dans ce rapport préliminaire.
No retrieved passage; verification required.|Aucun extrait récupéré ; vérification nécessaire.
Official reference|Référence officielle
No obligations mapped on the reviewed facts. This does not establish compliance.|Aucune obligation identifiée sur les faits revus. Cela n’établit pas la conformité.
Suggested next actions|Actions suivantes suggérées
Advisory|Indicatif
Management overview — 11 assessment areas|Synthèse de gestion — 11 domaines d’évaluation
No obligation mapped by the current assessment. No compliance conclusion.|Aucune obligation identifiée par l’évaluation actuelle. Aucune conclusion de conformité.
Technical details and limitations|Détails techniques et limites
Classification data|Données de classification
'''
# Use exact strings for JS; normalize whitespace only in static HTML.
D = dict(line.split('|',1) for line in PAIRS.splitlines() if '|' in line)
D.update({'high risk on reported facts':'haut risque selon les faits déclarés','no high risk route identified on reported facts':'aucune branche haut risque identifiée selon les faits déclarés','prohibition review priority':'pratique interdite potentielle à examiner en priorité','not evaluated':'non évalué','not evaluated for model only':'non évalué pour un modèle seul','undetermined':'indéterminé','general_date_reached':'date générale atteinte','future_general_date':'date générale future'})
MACHINE_CODES={'undetermined','general_date_reached','future_general_date'}
D.update({'tecReg™ — European Technology Regulation Observatory':'tecReg™ — Observatoire européen de la réglementation technologique','tecReg™ — Ask workspace':'tecReg™ — Espace ASK','TECREG™ — Assess':'TECREG™ — Évaluation ASSESS','Check live limits':'Consultez les limites en vigueur','Open the application to see the current request and document quotas.':'Ouvrez l’application pour consulter les quotas actuels de requêtes et de documents.'})
TEMPLATE='''PROJET
  Nom du projet :
  Organisation :

DESTINATION ET UTILISATEURS
  Destination :
  Utilisateurs et pays :

IA ET DONNÉES
  Fonctionnalités et modèles d’IA :
  Données traitées :
  Décisions et contrôle humain :

DÉPLOIEMENT
  Déploiement et distribution :
  Sécurité et documentation :'''
COMMON=r'''
// TECREG_BILINGUAL_UI_20261216
window.tecregLang='en';
const tecregDictionary=__DICT__;
const tecregStatic=new Map(Object.entries(tecregDictionary).map(([k,v])=>[k.trim().replace(/\s+/g,' '),v.trim()]));
function tecregT(s){if(window.tecregLang!=='fr'||typeof s!=='string')return s;if(Object.hasOwn(tecregDictionary,s))return tecregDictionary[s];const k=s.trim();if(Object.hasOwn(tecregDictionary,k))return s.replace(k,tecregDictionary[k]);return s;}
window.tecregLangReady=(async()=>{
 let requested='en';
 try{requested=localStorage.getItem('tecreg-language')==='fr'?'fr':'en';}catch(_){}
 if(location.hash==='#fr'||location.hash==='#en'){requested=location.hash.slice(1);try{localStorage.setItem('tecreg-language',requested);history.replaceState(null,'',location.pathname);}catch(_){}}
 const isHome=__HOME__;
 let supported=isHome;
 if(!isHome){try{const r=await fetch('/api/assess/schema',{cache:'no-store',signal:AbortSignal.timeout(4000)});const d=r.ok?await r.json():{};supported=Array.isArray(d.supported_languages)&&d.supported_languages.includes('fr');}catch(_){}}
 window.tecregLang=supported?requested:'en';
 if(document.readyState==='loading')await new Promise(resolve=>document.addEventListener('DOMContentLoaded',resolve,{once:true}));
 document.documentElement.lang=window.tecregLang;
 if(window.tecregLang==='fr'){
   document.title=tecregT(document.title);
   const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
   let n;while(n=walker.nextNode()){
     if(n.parentElement.closest('script,style,pre,textarea,code'))continue;
     const k=n.nodeValue.trim().replace(/\s+/g,' ');
     if(tecregStatic.has(k))n.nodeValue=n.nodeValue.replace(n.nodeValue.trim(),tecregStatic.get(k));
   }
   document.querySelectorAll('[placeholder]').forEach(e=>e.placeholder=tecregT(e.placeholder));
   const template=document.querySelector('#template-help pre');if(template)template.textContent=__TEMPLATE__;
   if(isHome)document.querySelectorAll('a[href="https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng"]').forEach(a=>a.href='https://eur-lex.europa.eu/eli/reg/2024/1689/oj/fra');
 }
 const nav=document.querySelector('.nav-links');
 const select=document.createElement('select');select.id='tecreg-language';select.setAttribute('aria-label','Language / Langue');select.style.cssText='font:inherit;color:var(--text);background:var(--card-bg);border:1px solid var(--border);border-radius:6px;padding:5px 8px;max-width:100px';
 for(const [v,t] of [['en','EN'],['fr','FR']]){const o=document.createElement('option');o.value=v;o.textContent=t;o.disabled=v==='fr'&&!supported;select.append(o);}
 select.value=window.tecregLang;nav.append(select);
 if(requested==='fr'&&!supported){const p=document.createElement('p');p.className='notice';p.textContent='Version française temporairement indisponible sur ce serveur. English version active.';document.querySelector('main').prepend(p);}
 if(window.tecregLang==='fr'&&!isHome){const p=document.createElement('p');p.className='notice';p.textContent=__NOTICE__;document.querySelector('main').prepend(p);}
 select.addEventListener('change',()=>{
   const next=select.value;
   const input=document.querySelector('#question,#description');
   if(input&&input.value.trim()&&!confirm(window.tecregLang==='fr'?'Changer de langue recharge la page et efface la saisie et le rapport en cours. Continuer ?':'Changing language reloads this page and clears the current input and report. Continue?')){select.value=window.tecregLang;return;}
   try{localStorage.setItem('tecreg-language',next);}catch(_){}
   location.hash=next;location.reload();
 });
 // Fragments carry the preference across the static public facade and app origins.
 // No query parameters: the gateway rejects them. Preserve section anchors.
 document.addEventListener('click',event=>{
   const a=event.target instanceof Element?event.target.closest('a[href]'):null;if(!a||a.getAttribute('aria-disabled')==='true')return;
   const h=a.getAttribute('href');if(h.startsWith('#'))return;
   const u=new URL(a.href,location.href);if(!['http:','https:'].includes(u.protocol))return;
   if(!['workspace.html','assess.html'].includes(u.pathname.split('/').pop())&&!(u.origin===location.origin&&u.pathname==='/'))return;
   if(u.hash&&!['#en','#fr'].includes(u.hash))return;
   if(u.origin===location.origin||['tecreg.eu','www.tecreg.eu','mircea11.github.io','bm-hp-z4-g4-workstation.tail8d1542.ts.net'].includes(u.hostname)){u.hash=window.tecregLang;a.href=u.href;}
 },true);
 document.documentElement.removeAttribute('data-tecreg-loading');
})().catch(err=>{window.tecregLang='en';document.documentElement.removeAttribute('data-tecreg-loading');console.error('TECREG language initialization',err);});
document.documentElement.setAttribute('data-tecreg-loading','1');
'''
ASK_NOTICE='Les explications en français sont des traductions réalisées par l’IA à partir d’une analyse du corpus juridique anglais. Les extraits français, lorsqu’ils sont disponibles, proviennent des versions officielles alignées. Vérifiez les textes originaux via les liens EUR-Lex.'
ASSESS_NOTICE='Le moteur de règles et la recherche juridique reposent sur le corpus anglais. Les explications et suggestions en français sont produites ou traduites par l’IA ; certaines rubriques sont traduites à l’avance. Les faits confirmés et citations du projet restent inchangés. Vérifiez les textes originaux via les liens EUR-Lex.'

def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('Expected exactly one anchor: '+a[:120]+'; found '+str(s.count(a)))
    return s.replace(a,b,1)

def translate_js(s):
    # Match complete JS string literals, avoiding identifiers and code values.
    # Do not translate object keys, URLs, regexes, or template interpolation.
    pat=r'''(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)|(?P<string>"(?:\\.|[^"\\\r\n])*"|'(?:\\.|[^'\\\r\n])*')'''
    def sub(m):
        if m.group('comment'):return m.group(0)
        q=m.group('string');v=q[1:-1]
        if v in MACHINE_CODES:return q
        if v not in D and v.strip() not in D:return q
        if re.match(r'\s*:',s[m.end():]) and re.search(r'[{,]\s*$',s[:m.start()]):return q
        # All entries are display copy; preserve the literal itself as the English argument.
        return 'tecregT('+q+')'
    return re.sub(pat,sub,s)

def patch(name,s):
    if MARKER in s:raise ValueError(name+' already patched')
    if name=='index.html':
        # The previous two-minute cooldown was removed on 14 December.
        old='<div class="beta-limits"><div><strong>5</strong><small>AI requests per 24 hours</small></div><div><strong>2 min</strong><small>between expensive requests</small></div><div><strong>1</strong><small>document request per 24 hours, when enabled</small></div></div>'
        s=once(s,old,'<p class="subtle"><strong>Check live limits</strong> — Open the application to see the current request and document quotas.</p>')
        old='Limits are initial beta settings, per browser and verified network address group when enabled, subject to shared capacity. A document assessment and a generated report may consume separate credits. Public document intake is restricted to short TXT or Markdown files, up to 5,000 characters including the description. No registration required for anonymous access.'
        new=old.replace(' A document assessment and a generated report may consume separate credits.','')
        D[new]=D[old]
        s=once(s,old,new)
        D['— Open the application to see the current request and document quotas.']='— Ouvrez l’application pour consulter les quotas actuels de requêtes et de documents.'
    elif name=='workspace.html':
        s=once(s,"generate:$('generate').checked}","generate:$('generate').checked,language:window.tecregLang}")
        s=once(s,"element('div',e.excerpt),sourceLink(e.url));", "element('div',e.excerpt),sourceLink(e.url));if(e.evidence_extent==='english_fallback')card.append(element('p','Extrait officiel anglais — équivalent français non disponible.','notice'));")
        # Avoid displaying a response as French when the upstream has silently ignored language.
        s=once(s,'render(data);}catch(error)',"if(window.tecregLang==='fr'&&data.language!=='fr')throw new Error('Réponse française indisponible sur ce serveur.');render(data);}catch(error)")
    elif name=='assess.html':
        s=once(s,'body:JSON.stringify(body)','body:JSON.stringify({...body,language:window.tecregLang})')
        s=once(s,'schema = (await request("/api/assess/schema")).fields;', '''schema = (await request("/api/assess/schema")).fields.map(f=>window.tecregLang==='fr'?{...f,question:f.question_fr||f.question,help:f.help_fr??f.help}:f);''')
        s=once(s,'        renderFields();','        if(window.tecregLang===\'fr\'&&intake.language!==\'fr\')throw Error("Réponse française indisponible sur ce serveur.");\n        renderFields();')
        s=once(s,'        renderReport();','        if(window.tecregLang===\'fr\'&&report.language!==\'fr\')throw Error("Rapport français indisponible sur ce serveur.");\n        renderReport();')
        s=once(s,'c.risk_classification.replaceAll("_"," ")','tecregT(c.risk_classification.replaceAll("_"," "))')
        s=once(s,'date.date+" · "+date.status','date.date+" · "+tecregT(date.status)')
        # Canonical reference, even if exact paragraph evidence is not present.
        s=once(s,'a.rel="noopener noreferrer";}\n        }\n    } else node', '''a.rel="noopener noreferrer";}
            const canonical=o.reference?.canonical_source_url;
            if(window.tecregLang==='fr'&&typeof canonical==='string'&&canonical.startsWith('https://eur-lex.europa.eu/legal-content/EN/')){const a=node('a','Original anglais (EUR-Lex)',d);a.href=canonical;a.target='_blank';a.rel='noopener noreferrer';}
        }
    } else node''')
    # Translate existing application display literals, then defer until capability check and DOM ready.
    scripts=[]
    def wrap(m):
        js=translate_js(m.group(1)); scripts.append(js)
        return '<script>\n(async()=>{await window.tecregLangReady;\n'+js+'\n})();\n</script>'
    s=re.sub(r'<script>(.*?)</script>',wrap,s,flags=re.S|re.I)
    if not scripts:raise ValueError(name+' has no scripts')
    bootstrap=COMMON.replace('__DICT__',json.dumps(D,ensure_ascii=False)).replace('__HOME__','true' if name=='index.html' else 'false').replace('__TEMPLATE__',json.dumps(TEMPLATE,ensure_ascii=False)).replace('__NOTICE__',json.dumps(ASK_NOTICE if name=='workspace.html' else ASSESS_NOTICE,ensure_ascii=False))
    css='<style>html[data-tecreg-loading] main{pointer-events:none;opacity:.85}html[data-tecreg-loading] .nav-links{pointer-events:none}</style>'
    return once(s,'</head>',css+'\n<script>\n'+bootstrap+'\n</script>\n</head>')

def validate(name,s):
    assert s.count(MARKER)==1
    assert 'await window.tecregLangReady' in s
    assert '© 2026 Sinapsa SRL' in s
    assert 'tecreg-parrot' in s
    if name!='index.html':assert 'language:window.tecregLang' in s
    if shutil.which('node'):
        for js in re.findall(r'<script>(.*?)</script>',s,re.S|re.I):
            with tempfile.NamedTemporaryFile(mode='w',suffix='.js',encoding='utf-8') as f:
                f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
    else:raise SystemExit('Node.js unavailable; no files written. Use the existing node executable for syntax validation.')

def main():
    if ROOT!=Path(git('rev-parse','--show-toplevel')) or git('branch','--show-current')!='assess-progressive-20261209':raise SystemExit('Run from ~/TecReg on assess-progressive-20261209.')
    if git('status','--porcelain','--',*BLOBS):raise SystemExit('Tracked HTML changes present; preserve them before applying.')
    pages={}
    for name,sha in BLOBS.items():
        if git('hash-object',name)!=sha:raise SystemExit('Unexpected source version: '+name+'. No files modified.')
        pages[name]=patch(name,(ROOT/name).read_text(encoding='utf-8'));validate(name,pages[name])
    # All checks finish before any files are written.
    cache=Path.home()/'.cache';cache.mkdir(exist_ok=True)
    backup=Path(tempfile.mkdtemp(prefix='tecreg-bilingual-ui-',dir=cache))
    for name in pages:shutil.copy2(ROOT/name,backup/name)
    for name,s in pages.items():(ROOT/name).write_text(s,encoding='utf-8')
    print('All three pages patched; JavaScript syntax checks passed.')
    print('Backup:',backup)
    print('No services restarted. FR switch requires bilingual backend on application pages.')
    print('Validate in browser on port 8002 before commit. Public backend remains unchanged.')
    subprocess.run(['git','diff','--stat','--',*BLOBS],check=True)
if __name__=='__main__':main()
