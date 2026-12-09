# TECREG
Professional EU AI Act regulatory assessment and decision support. [Frozen R12.1 blueprint](TECREG_PROJECT_BLUEPRINT.md). Assess, Ask, Monitor and Lab. Original facade retained. No certification claim.

## Development checkpoints

### 2026-12-03 — R12.1 freeze
- Consolidated source organisation and established Python exploration environment.
- Extracted 119 article records from the English consolidation.

### 2026-12-04 — Legal extraction and lexical retrieval
- Article extraction on Z4: 119 consolidated EN, 119 consolidated FR, 113 original EN.
- Initial corpus: 675 records per language (119 articles + 556 numbered markers). Bilingual ID intersection: 655/675 (97.04%).
- Initial manual BM25 benchmark: six development questions, article-level Hit@1 4/6, Hit@5 5/6, MRR@5 0.7222. Application dates missed Article 113. These are development results, not legal accuracy.
- Zero-score results rejected; exact-reference routing introduced. Seven router tests and eight integrated tests passed on Z4 before this checkpoint.
- Compared independent ALTERTECREG first experiment (38.73/100) and full regression (67.57/100), both provisional. Citation integrity did not establish legal correctness.
- Compared ALTERTECREG audit (552 paragraphs) and inspected actual EN/FR markers: 15 suffix differences, four quoted amendments (Articles 105, 106, 107, 109) and one numbering punctuation difference (Article 97).
- Prepared shared legal numbering and exact bilingual reference routing; maintain original numbering and parent-article text. Add snapshot-scoped legal IDs and language-specific record IDs, and source SHA-256 metadata.
- New fixture tests: 4/4 passed in preparation environment. Full Z4 verification pending. Expected corrected corpus: 119 articles + 552 paragraphs = 671 records per language with matching legal IDs. Identifier alignment does not prove translation equivalence.
- Preserve the previous 675-record manual benchmark in `tests/evaluation/bm25_baseline_675_manual.json`. New runs go into ignored `data/processed/evaluation/`, keyed by corpus size and hash.

### Restart — Monday 2026-12-07
Run from the root with the existing `.venv` active:

```bash
python -m unittest discover -s tests -p test_legal_numbering.py -v
python src/test_extraction.py
python src/build_corpus.py
python src/test_routing.py
python src/evaluate_retrieval.py
```

Then use existing BGE-M3 and Qdrant resources, establish semantic baseline, implement RRF and compare on identical questions. Complete source eligibility, annexes, recitals, evidence provenance, temporal controls, assessment and PostgreSQL persistence within the frozen MVP scope. Deadline Thursday 10 December; weekend protected.

Limitations: the parser is an EUR-Lex XHTML adapter. Quote recognition is a format-specific heuristic. Other formats, other regulations, annexes, editorial-marker exclusion, full legal interpretation, source admission and global multi-document query routing are not yet validated. No Qdrant or PostgreSQL integration in this checkpoint.

## Development checkpoint — 2026-12-07

### Validated implementation on Z4

- PostgreSQL 17: dedicated TECREG database on port 55432.
- Three relational tables: corpus, runs, results.
- BGE-M3 embedding model served through vLLM on port 8001.
- Qdrant: dedicated persistent container on port 16333.
- 671 indexed English records, 1024 dimensions per vector.
- Longest embedding input: 3841 tokens.
- Reciprocal Rank Fusion: 20 candidates per method, k=60,
  equal weights, five final results.
- Four experimental runs and 24 question-level results
  recorded in PostgreSQL.

### Retrieval benchmarks

| Run | Method | Records | Hit@1 | Hit@5 | MRR@5 |
|---|---|---:|---:|---:|---:|
| B001 | Initial BM25 | 675 | 66.67% | 83.33% | 0.7222 |
| B002 | Corrected BM25 | 671 | 66.67% | 83.33% | 0.7222 |
| B003 | BGE-M3 semantic | 671 | 83.33% | 83.33% | 0.8333 |
| B004 | Hybrid RRF | 671 | 83.33% | 83.33% | 0.8333 |

Six development questions evaluated at article level.
Hybrid retrieval showed no measured improvement over semantic
retrieval. Article 113 remains a retrieval failure.

B003 and B004 were executed before the implementation was
committed. Their reports retain the preceding Git HEAD and
the actual script fingerprints.

### Legal structure inspection

| Document | Articles | Annexes | Recitals |
|---|---:|---:|---:|
| Original AI Act | 113 | 13 | 180 |
| Amending Regulation | 4 | 0 | 47 |
| Consolidated AI Act | 119 | 14 | 0 |

Inventories verified independently for English and French.

Next: extend the corpus with consolidated annexes and original
and amending recitals, preserving source identity and legal role.
The minimum target is 912 records per language before finer
annex subdivision.

Preserve the 671-record baseline, its Qdrant collection and
all historical experimental results.

## Development checkpoint — Extended legal retrieval

### Corpus extension

- 119 consolidated articles.
- 552 numbered legal paragraphs.
- 14 consolidated annexes.
- 180 original regulation recitals.
- 47 amending regulation recitals.
- 912 records per language; 1824 bilingual records.
- 100% bilingual identifier alignment.
- 671 existing embeddings reused; 241 newly generated.
- All new embedding inputs fit the model token limit.
- Original corpus and vector collection preserved.

### Experimental results

| Run | Method | Records | Hit@1 | Hit@5 | MRR@5 |
|---|---|---:|---:|---:|---:|
| B005 | Extended hybrid | 912 | 66.67% | 83.33% | 0.7500 |
| B006 | Legal-role hybrid | 912 | 83.33% | 83.33% | 0.8333 |

B006 separates operative legal provisions from interpretative
recitals: five operative results and up to three recitals.

Median retrieval latency:
- B005: 15.13 ms.
- B006: 23.36 ms.

Legal-role separation restored article-level retrieval performance.
Article 113 remains a persistent retrieval failure.
Paragraph-level relevance and answer accuracy remain unvalidated.

Next: temporal query interpretation and expanded evaluation.

## Development checkpoint — Functional RAG web application
### 7 December 2026

Implemented and tested on the Z4 workstation:

- Legal query interpretation and explicit reference lookup.
- Temporal applicability retrieval.
- Corrected legal numbering and definition recognition.
- Grounded legal evidence selection using Qwen.
- Optional natural-language answer generation.
- Citation identifier and quotation validation.
- FastAPI application server.
- Browser-based three-pane Ask workspace.
- Separate legal evidence and generated explanation.
- Evidence-only operating mode.
- Abstention for an unrelated test question.

### Retrieval evaluation

| Run | Method | Records | Hit@1 | Hit@5 | MRR@5 |
|---|---|---:|---:|---:|---:|
| B007 | Legal query interpretation | 912 | 50% | 100% | 0.7500 |
| B008 | Corrected query interpretation | 912 | 100% | 100% | 1.0000 |

B007 introduced overly broad definition detection and incorrect
reference suffix recognition. Both defects were corrected in B008.

Results concern six development questions evaluated at article level.
They do not establish overall legal answer accuracy.

### Known application limitations

- Generated answers may omit relevant legal requirements.
- Valid citation identifiers do not guarantee semantic support.
- Long provisions and annexes may be incompletely represented.
- Some generated answers fail structured-output validation.
- Question management and homepage usability require improvement.
- Assess, Monitor and Lab are not yet integrated.
- Public interactive deployment remains pending.

### Revised delivery target

Wednesday 9 December: functional application and code freeze.
Thursday 10 December: deployment and presentation preparation.
Friday 11 December: preliminary class presentation.

## 2026-12-08 — Revised MVP scope and future development

- Code freeze Wednesday 9 December; Thursday deployment and presentation preparation; Friday 11 December preliminary class presentation.
- MVP: Ask, Assess and LAB. Monitor is parked: controlled regulatory-source intake, monitoring, versioning and updates are future development, not an implemented service.
- Deployment profiles: EliteBook 850 CPU / Qwen2.5-3B; Z4 CUDA / Qwen3.5-9B. Both use a shared application architecture. The Z4 native server was loaded with an 8192-token context on port 8081; a structured recruitment question was answered successfully after disabling thinking in the JSON requests. This is a smoke test, not a legal accuracy benchmark.
- H051-04/H051-05 compare LLM and deterministic ranked evidence selection under the same Qwen3.5 configuration, corpus and question set. Historical runs are retained; structural citations and HTTP success do not establish legal accuracy. The selector override is for local benchmarking only.
- Future model study: Qwen3.5 versus Gemma 4 26B-A4B; permanent loading versus dynamic model switching (including unloading other GPU models); compare legal quality, latency, throughput, VRAM/RAM, startup and operational complexity. No Gemma deployment in this MVP.
- Future technical/economic study for presentation: CPU, workstation GPU, dedicated server and hosted inference alternatives; capital costs, electricity, hosting/API costs, maintenance, human review and cost per completed assessment. Compare capability, time, technical requirements and total cost. No unmeasured savings or performance claims.


## Development checkpoint — 8 December 2026: Assess C05.2/3

- H051-04 and H051-05 completed on Z4 with 51 results each, PostgreSQL registration confirmed in local terminal. Median latency 5.176 s (LLM selector) and 3.889 s (deterministic selector). Structural citation checks 194/194 and 239/239. Semantic review pending; neither speed nor structural citation integrity proves legal correctness.
- Assess: structured-input classification, preliminary obligation mapping, general snapshot application dates and 11 provisional dimensions; independent of Ask inference. See [Assess scope and limitations](docs/ASSESS_MVP.md).
- Monitor parked. Next delivery milestones: 9 December code freeze, 10 December deployment/presentation, 11 December preliminary class presentation, 18 December public/company presentation. See [prioritised future development roadmap](docs/FUTURE_DEVELOPMENT.md), including annex subdivision, evidence deduplication, Gemma and infrastructure/economic alternatives.

## Development checkpoint — 9 December 2026: G177 and Assess C05.4

### Infrastructure
- Ubuntu kernel 7.0.0-48, NVIDIA driver 595.112.07.
- CUDA toolkit 13.5.1. CUDA graphs remain enabled.
- PostgreSQL, Qdrant, BGE-M3, Qwen3.5 and FastAPI operational.
- GitHub SSH restored; repository-specific SSH configuration verified
  through successful pull and push dry-run.

### G177 operational benchmark
- G177-03 and G177-04 completed: 177 results each.
- Both campaigns registered in PostgreSQL.
- All 354 requests returned HTTP 200.
- LLM selector: 155 generated, 5 extractive fallback,
  2 partial, 15 not generated.
- Deterministic selector: 150 generated, 18 extractive fallback,
  3 partial, 6 not generated.
- Median latency: 5.828 s versus 4.109 s.
- Mean latency: 6.045 s versus 4.087 s.
- Citation integrity: 797/797 versus 854/854.
- Questions 17-177 resumed after infrastructure upgrade.
- Semantic correctness and provision-level retrieval review pending.
- Preserve all historical experiments and configurations.

### Assess C05.4
- Modified src/assessment_intake.py.
- Added JSON response format to the llama-server request.
- Added invalid JSON recovery within the extraction procedure.
- Existing regression suite: 46/46 passed.
- First successful live extraction: tecreg_intake_03.json.
- Intended purpose accepted with a verbatim source quotation.
- Two proposals rejected by strict boolean validation.
- Extraction quality remains incomplete.
- Unknown values remain unknown; human confirmation mandatory.

### Next unfinished step
C05.5: integrate description intake, human fact review,
clarification and preliminary assessment report into FastAPI
and the existing browser interface.

Reuse the existing classification, obligation and reporting
engines. Do not modify the benchmarked Ask pipeline.

## 2026-12-09 — Application scope refinement

- The operational application contains two functional modules:
  Ask and Assess.
- LAB is removed from the application interface scope.
- Experimental results, evaluation scripts, PostgreSQL records
  and historical benchmarks remain preserved.
- Experimental methodology and results belong to the presentation
  and technical documentation.
- A presentation slideshow may later be integrated into the homepage.
- Monitor remains parked.
- Simplify the homepage around two functional entry points:
  Ask and Assess.

## 2026-12-09 — Assess MVP development branch

- Baseline main: 92ce295. Development branch: assess-mvp-20261209.
- Local regression validation at 3b50d6e: 50/50 tests passed, Python compilation passed.
- Added conservative extraction guards, environment-specific inference settings, prefilled factual candidates, optional description template, expandable review, existing Ask evidence-engine reuse, advisory suggestions linked to retrieved passages and certainty labels.
- Homepage refinement at 11baa38 retains original assets and separates operational Ask/Assess from planned Monitor and wider regulatory coverage.
- Live extraction, evidence relevance, suggestion quality and browser validation remain pending. No new legal accuracy claim.
- Deferred: unified file/URL intake (TXT, Markdown, DOCX, PPTX, PDF, XLSX/CSV, website and GitHub), OCR fallback, monetary estimates for recommendations, persistent assessment history, PDF page mapping, wider 26-document corpus coverage, Monitor. LAB remains presentation/documentation only.
- Preserve historical G177 results; do not rerun or overwrite them for this checkpoint.
- Next: refresh browser, test intake and report against TECREG description, inspect actual exported report, then correct defects and validate before merging to main.
