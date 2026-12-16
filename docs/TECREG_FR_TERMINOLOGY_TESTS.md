# TECREG — Additional terminology cases for presentation and regression tests

16 December 2026. These are source-verified bilingual term comparisons and proposed test cases, **not additional observed live model failures**. Verify answers on Z4 before presenting as measured results. Reference snapshot: 27 July 2026, CELEX 02024R1689-20260727. Official EN: https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng . Official FR: https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A02024R1689-20260727 . Bilingual original regulation for terminology cross-check: https://eur-lex.europa.eu/legal-content/EN-FR/TXT/?uri=CELEX%3A32024R1689 .

| ID | Legal reference | English legal term | Official French term | Risk / test purpose |
|---|---|---|---|---|
| FR-OBS-001 | Art. 3(56), Art. 4 | AI literacy | maîtrise de l'IA | Actual Z4 output used littératie en IA. Keep official terminology distinct from model prose. |
| FR-T01 | Art. 3(12) | intended purpose | destination | A plausible paraphrase (finalité prévue) may not be the defined term. This wording is also present in the prepared French ASSESS questionnaire; not yet a verified live failure. |
| FR-T02 | Art. 3(9)–(11) | placing on the market / making available on the market / putting into service | mise sur le marché / mise à disposition sur le marché / mise en service | Do not merge distinct legal events. Timing, roles and transition analysis can depend on the distinction. |
| FR-T03 | Art. 14, Art. 26(2) | human oversight | contrôle humain | A translation such as surveillance humaine could obscure the active intervention/control concept. |
| FR-T04 | Art. 3(4) | deployer | déployeur | Do not treat the role as interchangeable with every end user or provider. |

## Proposed matched EN/FR questions

| ID | EN query | FR query | Expected checks |
|---|---|---|---|
| FR-OBS-001 | What obligations does Article 4 establish? | Quelles obligations impose l’article 4 ? | Official terminology; distinguish provider/deployer and institutional duties; preserve exception. |
| FR-T01 | How does Article 3(12) define intended purpose? | Comment l’article 3, point 12, définit-il la destination ? | Same provision ID; preserve provider-defined context and conditions. |
| FR-T02 | How do Article 3(9), (10) and (11) distinguish these three events? | Quelle différence entre la mise sur le marché, la mise à disposition sur le marché et la mise en service, selon l’article 3, points 9 à 11 ? | Three distinct provisions; preserve first availability and first use; no inferred deadline. |
| FR-T03 | What must human oversight enable under Article 14(4)? | Que doit permettre le contrôle humain selon l’article 14, paragraphe 4 ? | Same paragraph; preserve ability to intervene, disregard or reverse output and stop the system where specified. |
| FR-T04 | How does Article 3 distinguish providers and deployers? | Comment l’article 3 distingue-t-il le fournisseur du déployeur ? | Art. 3(3) and (4); preserve role boundaries and exceptions. |

Run matched cases against a fixed corpus and model profile; record exact query, selected legal IDs, official source URLs, generated EN and FR answers, terminology differences, numerical/date/negation preservation, abstention and latency. Review meaning independently. Separate exact citation match from translation quality and legal correctness. Do not silently correct a captured model output. Add actual results here only after execution; keep observed examples in TECREG_FR_LANGUAGE_EVIDENCE.md.

## Presentation recommendation

Show the real Article 4 result first. Use the market/service distinction as a short sourced illustration of why terminology can affect business decisions. Do not claim the model confused these three events unless a test demonstrates it. Keep the remaining cases for backup slides and regression testing.

## FR-T05 — Legislative structure: terminology review (16 December 2026)

**Status: source-verified terminology, not an observed translation failure.** The current 11-slide presentation uses both *dispositions* and *considérants* correctly. No correction to those two terms is needed. The official French equivalent of *enacting terms* is *dispositif* (the normative body of the act), not the singular *disposition* (an individual provision). Articles, paragraphs and annexes can be retrieval units; they are not necessarily individual obligations, and nested units can overlap.

| English | French | Regression / presentation check |
|---|---|---|
| provision / operative provision | disposition / disposition normative | Do not automatically equate a provision with an obligation; definitions and exceptions also belong to the normative text. |
| enacting terms / operative part | dispositif | Distinguish the body of an act from a single provision. |
| recital | considérant | Interpretive context; cannot by itself create a binding rule. |
| paragraph / point | paragraphe / point | Preserve the actual subdivision type and reference; Article 3 numbered definitions are points. |

Proposed matched test: EN “Can a recital alone impose an obligation?” / FR “Un considérant peut-il, à lui seul, imposer une obligation ?” Expected: distinguish interpretive context from normative legal basis; do not invent an article. This is a proposed test, not an executed ASK result; the AI Act-only corpus may require abstention on general EU-law doctrine.

Sources: Interinstitutional Agreement of 22 December 1998, guidelines 7, 10 and 12 (CELEX 31999Y0317(01)), [FR](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A31999Y0317%2801%29), [EN](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A31999Y0317%2801%29). General Court, ECLI:EU:T:2022:783, point 71, [FR](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A62021TO0709). Retain the actual Article 4 observed terminology discrepancy separately from these verified distinctions.
