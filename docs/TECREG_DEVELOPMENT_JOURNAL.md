# TECREG — Development and architecture journal

**Checkpoint:** 4 December 2026
**MVP deadline:** 10 December 2026
**Purpose:** Evidence for the final 15-minute AI Integration Specialist presentation. Keep this journal in `docs/` and append dated, verified milestones. Weekends excluded from development planning.

## 1. Project objective

Build a legal decision-support application for the EU AI Act: identify applicable provisions, retrieve verifiable evidence, support classification and assessment, and produce a cited report. The system is not a legal certification service. The frozen R12.1 scope remains authoritative.

## 2. Architecture evolution

| Stage | Change | Reason / observation | Status as of 4 Dec |
|---|---|---|---|
| 1 | Dedicated Python 3.12 environment; XHTML sources organised by version | Reproducible development and traceability | Environment and extraction execution verified locally |
| 2 | BeautifulSoup exploration, then reusable parser | Original and consolidated XHTML use different heading classes but share `eli-subdivision` article IDs | 119 EN consolidated, 119 FR consolidated, 113 original EN articles validated structurally |
| 3 | Replace hardcoded article inventory with structural identifier extraction | Generalise across document versions and languages | Validated on three files; independent completeness check remains necessary |
| 4 | Structure-based chunking: parent article plus numbered paragraph | Preserve legal boundaries and avoid arbitrary fixed-length splits | 675 records per language: 119 article + 556 paragraph records; 1,350 combined |
| 5 | BM25 lexical search over English records | Obtain a fast, reproducible baseline without a neural model | Six manual development questions executed; negative query test passed |
| 6 | Reject zero-score results | Unknown token previously returned first five arbitrary records with score 0 | `xyzabcdef` returned no matching provisions after fix |
| 7 | Deterministic query routing | Bare `3` returned unrelated paragraphs and references; direct legal lookup should not depend on ranking | Next implementation, not yet validated on Z4 |
| 8 | Review first independent ALTERTECREG experiment | Reuse tested design lessons and identify extraction gaps | Documentation reviewed; benchmark not independently reproduced |
| 9 | Semantic retrieval + Qdrant, RRF fusion, evidence selection | Complement lexical matching, preserve exact references and control redundant parent/child evidence | Planned |
| 10 | Applicability and provenance controls, grounded answers, PostgreSQL experiment persistence | Legal reliability, reproducibility, EN/FR evidence, assessment reports | Planned |

## 3. TECREG initial BM25 baseline (4 Dec)

Six manually executed development queries, assessed by first rank of expected **article**, not answer correctness or complete evidence.

| Question | Expected article | First relevant rank |
|---|---|---:|
| What are the requirements for a risk management system? | 9 | 3 |
| Which AI practices are prohibited? | 5 | 1 |
| What are the human oversight requirements? | 14 | 1 |
| What are the transparency obligations for deepfakes? | 50 | 1 |
| When does the AI Act apply? | 113 | Not in top 5 |
| Can a person intervene and stop an automated system? | 14 | 1 |

- Hit@1: 4/6 = 66.67%; Hit@3 and Hit@5: 5/6 = 83.33%; MRR@5: 72.22%.
- Directly relevant Article 50(4) ranked second; Article 5(1) did not appear in the top five. Article-level success overstates provision-level coverage.
- Risk management: quality management (Article 17) outranked Article 9.
- Date question: scope provisions outranked temporal provisions. Dates require dedicated controls.
- Negative control `xyzabcdef`: no results after zero-score fix. Bare number `3`: ambiguous, returns unrelated passages. This motivates routing.
- Automated benchmark script provided; execution and saved JSON not yet confirmed at this checkpoint.

## 4. Independent comparison: first ALTERTECREG experiment

Repository `Mircea11/altertecreg`, branch `codex/autonomous-mvp`. First pass `adcae8155bc6f35705ab0a1b675f44c7e8433582`, full regression `277cddd`, targeted follow-up `88c30ab`. Source documents: `docs/ARCHITECTURE.md`, `docs/CALIBRATION_RESULTS.md`, `docs/CODEX_RUN_REPORT.md`, `docs/CORPUS_AUDIT.md`. Reviewed 4 December 2026. Reported results, not independently reproduced.

| Metric | First pass | Full regression |
|---|---:|---:|
| Questions executed | 51/51 | 51/51 |
| Provisional rubric score | 38.73/100 | 67.57/100 |
| Adequate conclusion | 12/51 | 37/51 |
| Adequate explanation | 6/51 | 35/51 |
| At least one parsed citation hint in top 5 | 25/46 | 32/46 |
| All parsed hints in top 5 | 18/46 | 26/46 |
| English citation integrity | 157/157 | 223/223 |
| Expected answers incorrectly abstaining/refusing | 13/40 | 0/40 |
| Median HTTP latency | 3.600 s | 2.944 s |

The regression changed multiple components together, including official French parallel excerpts and restricting model output to evidence selection. Do not attribute the +28.84 points to routing alone. The six TECREG queries are not comparable to the 51-case end-to-end rubric. Independent legal sign-off remains outstanding.

**Important finding:** perfect citation integrity did not guarantee accurate legal conclusions. Unsupported open-source exemptions, overgeneralised impact-assessment obligations, categorical recruitment claims, and missing transitional evidence demonstrate the need for applicability and entailment checks.

**Corpus comparison:** ALTERTECREG reports 119 articles, 552 numbered article paragraphs, 14 annexes, 180 original and 47 amending recitals, and 1,263 passages across categories. Its audit identifies four markers belonging to quoted amendments to other laws. TECREG has 556 paragraph records; the four-record discrepancy is a hypothesis requiring reconciliation by identifier, not a confirmed parser defect. Editorial amendment markers also remain in TECREG text. Preserve original sources and distinguish authentic Official Journal acts from consolidated reading aids.

## 5. Target architecture (design, not yet fully implemented)

```text
Official sources → register/eligibility → versioned extraction → EN/FR aligned records
                                                                  │
Question → validation → deterministic router                      │
   ├─ Exact reference → direct lookup ────────────────────────────┤
   ├─ Ambiguous → clarification                                  │
   └─ Topic → BM25 + semantic search (Qdrant) → RRF ──────────────┤
                                                                  ▼
                  Evidence selection, parent context, dates, source authority
                                      ↓
                         Grounded answer / assessment report
                                      ↓
                        Lab: PostgreSQL corpus, runs, results
```

A minimal router starts with whole-query exact references and bare-number clarification. Natural-language questions with embedded references or dates need later context-aware handling; do not silently treat every mention of an article as a request for its complete text. Annex/recital lookup requires those units to be ingested first. No additional routing LLM is required for basic deterministic cases.

## 6. Candidate presentation segment (about 2 minutes of 15)

**Slide:** From generic retrieval to legally controlled evidence.

- Before: 119 articles → 675 records; BM25 found an expected article in five of six development questions.
- Failure: a bare number produced irrelevant passages; a date question missed Article 113; correct citations were insufficient for legal conclusions in the independent experiment.
- Design decision: direct-reference routing, hybrid ranking for topical searches, official bilingual evidence and date/applicability checks.
- Show a live example of explicit reference lookup versus topical search, followed by a benchmark comparison after testing. Label planned components honestly.

Suggested overall 15-minute presentation allocation: 2 min problem and scope; 3 min sources and data engineering; 3 min architecture evolution and results; 5 min working demonstration; 2 min limits and next steps. Revisit after MVP acceptance; no slides or results should claim unfinished functionality.

## 7. Next checkpoint

Preserve the existing BM25 baseline, then test deterministic exact-reference lookup and clarification on current corpus. Record actual outputs before proceeding to semantic retrieval. Keep TECREG and ALTERTECREG separate. No repository changes have been made by the assistant when preparing this journal.
