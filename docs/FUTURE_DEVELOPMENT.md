# TECREG — Development roadmap, 8 December 2026

Delivery: 9 December code freeze; 10 December deployment/presentation; 11 December preliminary class presentation; 18 December public/company presentation. Priorities are proposed, conditional on MVP stability. Effects are hypotheses, not measured gains.

| ID | Priority | Work | Expected effect | Test |
|---|---|---|---|---|
| F01 | P0 | Assess classification, obligations, evidence report | Main business workflow | Representative company cases, unknowns and exceptions |
| F02 | P0 | LAB results and comparison | Traceable experimental results | Reconcile displayed metrics with immutable reports/DB |
| F03 | P0 | Secure deployment | Accessible demo | External smoke tests, private model/DB, disable benchmark override |
| F04 | P1 | Annex subdivision and stable provision IDs | More precise evidence and smaller prompts | New versioned corpus; identical historical51 and official held-out tests |
| F05 | P1 | Parent/child evidence deduplication | Reduced tokens, lower latency | Paired comparison; ensure no missing legal conditions |
| F06 | P1 | Temporal applicability, exceptions, parser superscripts | Fewer material legal errors | Snapshot-specific legal regressions |
| F07 | P1 | Official Commission benchmark | Independent evidence of performance | Separate direct FAQ lookup from held-out generalisation; human review |
| F08 | P1 | Assessment questionnaire, report, evidence capture | Usability | Company scenarios and reviewer feedback |
| F09 | P1 | EliteBook CPU profile | Portability | Independent startup, smoke test and resource measurements |
| F10 | P2 | Qwen3.5 vs Gemma 4 | Potential quality/throughput gains | Same corpus, inputs, settings where compatible; human scoring and latency |
| F11 | P2 | Dynamic loading vs permanent model residency | VRAM efficiency | Measure startup, switching, throughput, contention and failure recovery |
| F12 | P2 | Economic and infrastructure comparison | Deployment decision support | CAPEX, electricity, maintenance, hosting/API, human review and unit costs |
| F13 | P2 | EN/FR processing and official citations | Accessibility | Bilingual legal regression |
| F14 | P2 | Additional verified guidance and FAQ | Coverage | Rights/version admission, provenance and source-specific retrieval tests |
| F15 | P3 | Monitor | Regulatory currency | Approved intake/update/reindex lifecycle |
| F16 | P3 | Wider EU digital regulations | Expansion | Separate research and obligation-level coverage checks |

P0: core before freeze; P1: preferred before 18 December; P2: experimental or presentation roadmap; P3: later. No new corpus during the running H051-04/05 comparison. Preserve both corpus versions and their benchmarks. Test corpus subdivision and deduplication independently before combining them. Prioritise accuracy and critical omissions over token savings. No numerical compliance certificate.

Economic comparison: CPU/EliteBook, Z4/Qwen3.5, Gemma with alternate GPU residency, dedicated hosting, managed inference. Report hardware amortisation, whole-system energy measured at wall, tariff, service costs, engineering and review labour, throughput and cost per successful validated assessment. Include privacy, licensing, availability, portability, context limits and operational complexity. Do not equate model parameter count with quality or GPU power with whole-system electricity. No speculative savings presented as measured.


<!-- TECREG_COMMON_BATTERY_V1 -->
## Frozen common benchmark and corpus evolution — 8 December
177 cases (H051 51, G114 114, G012 12); original 48 not recovered, overlap unverified. Keep all earlier runs and dimensions. Run the two selectors now on the unchanged AI Act corpus; compare ALTERTECREG separately on the same inputs. Missing-source behaviour and coverage must be scored separately. After 11 December: F04/F05 provision-level annex segmentation and deduplication; F14 independently acquire and verify Commission FAQ/guidance (including GPAI provider guidelines), keep drafts/rights restrictions and temporal versions distinct. Create new corpus fingerprints/collections; use the same fixed battery for regression. No reference keys in serving indexes, prompts or deployment. CPU/Gemma and extended hardware experiments parked until after Friday.
