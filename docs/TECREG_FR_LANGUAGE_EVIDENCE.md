# TECREG — French language adapter: observed evidence

Date: 16 December 2026. Project: Z4 development, branch `assess-progressive-20261209`, baseline `508a7ab` plus locally installed French ASK adapter. Source: actual terminal response to POST `/api/ask` on localhost:8002, supplied by the operator. Model: Qwen3.5-9B configuration documented in previous deployment checkpoint. Snapshot: 27 July 2026. The English retrieval engine remains canonical for TECREG processing, not for the legal authority of EU language versions.

## FR-OBS-001 — Article 4: official terminology vs AI translation

- Input: `Quelles obligations impose l’article 4 du règlement sur intelligence artificielle ?`
- Translated query: `What obligations does Article 4 of the Artificial Intelligence Regulation impose?`
- Evidence: `02024R1689-20260727:art_4` (operative, E1); `32026R1744:rct_8` (interpretative, E2).
- Official French wording in retrieved E1: **« maîtrise de l'IA »**.
- Actual model translation in the French answer: **« littératie en IA »**. Original generated English point: `Providers and deployers of AI systems must take measures to support the development of AI literacy for their staff and other persons operating or using AI systems on their behalf.`
- Actual French point: `Les fournisseurs et les déployeurs de systèmes d'IA doivent prendre des mesures pour soutenir le développement de la littératie en IA auprès de leur personnel et d'autres personnes agissant ou utilisant des systèmes d'IA en leur nom.`
- Result: terminology drift, not by itself proof of a materially incorrect legal conclusion. The official French evidence remained intact, with its exact legal ID and EUR-Lex URL. The canonical English excerpt remained available in the JSON.
- Six generated points; all linked to E1. The first generation attempt produced invalid JSON; the second succeeded. Reported retrieval 26.62 ms; selection 1,210.98 ms; generation 8,093.64 ms (not total end-to-end translation latency). Unit tests: 7/7. This is one functional case, not a population-wide quality measurement.
- Official sources: [FR Article 4](https://eur-lex.europa.eu/legal-content/FR/TXT/HTML/?uri=CELEX%3A02024R1689-20260727#art_4) · [EN Article 4](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02024R1689-20260727#art_4) · [FR amendment recital 8](https://eur-lex.europa.eu/legal-content/FR/TXT/HTML/?uri=CELEX%3A32026R1744#rct_8).

## Presentation-ready argument (French, approximately 35 seconds)

**Un moteur juridique commun, des adaptateurs linguistiques.**

« Lors de notre test en français, le modèle a traduit *AI literacy* par *littératie en IA*, alors que le texte officiel utilise *maîtrise de l'IA*. Une traduction plausible n'est pas nécessairement la terminologie du législateur. Nous avons choisi un moteur de recherche et d'analyse commun en anglais, avec des adaptateurs linguistiques et un rapprochement des textes officiels par identifiant juridique. Les extraits officiels ne sont pas traduits par le modèle. Cette architecture réduit la duplication et facilite les tests de cohérence ; elle ne supprime pas le risque de traduction. »

Slide visual: three aligned blocks: English canonical evidence / AI-translated explanation / official French source. Use the Article 4 contrast as the observed example. The 912 aligned records per language are the documented corpus baseline, not a count of successful answers. All authentic EU language versions have equal legal authority; English is an engineering choice, not a legally superior source. No claim that this architecture outperforms independent French retrieval without comparative tests.

## Mandatory user disclosure and acceptance criteria

ASK (French): **Les explications en français sont des traductions réalisées par l’IA à partir d’une analyse du corpus juridique anglais. Elles peuvent comporter des imprécisions. Les extraits législatifs français affichés, lorsqu’ils sont disponibles, proviennent des versions officielles alignées et ne sont pas des traductions générées par l’IA. Consultez les liens vers les textes originaux sur EUR-Lex.**

ASSESS (French): **L’évaluation repose sur le même moteur de règles et le corpus juridique anglais. Les explications et suggestions en français sont produites ou traduites par l’IA ; certaines rubriques sont traduites à l’avance. Vérifiez les textes originaux via les liens EUR-Lex. Les faits confirmés et les citations originales du projet ne sont pas traduits automatiquement.**

Show a visible notice near generated results; keep official FR and canonical EN links distinct; label English-only fallbacks. Preserve notice in exported French report in the later language-selector integration. Do not call an original French official excerpt an AI translation. Keep source versions, dates, roles, negations, exceptions and stable IDs intact. Never present the checks as a guarantee of legal accuracy.
