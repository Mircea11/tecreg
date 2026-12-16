# TECREG — Living project blueprint
**Updated:** 16 December 2026 | **Previous baseline:** R12.1 frozen MVP (3 December 2026) | **Reference:** branch `assess-progressive-20261209`, commit `70a2fdc` (15 December 2026)

> **Status convention:** **Implemented/documented** means supported by source or a recorded checkpoint, not necessarily verified on the live service today. **Pending validation** requires an actual functional or operational test. **Decision / planned** is an approved architectural direction, not implemented functionality. Dated checkpoints retain detailed evidence. This blueprint describes the project, not the instantaneous state of either workstation.

## 1. Purpose, positioning and scope

TECREG is a business-facing European AI Act information, regulatory assessment and decision-support demonstrator. Its purpose is to help organisations identify potentially applicable obligations, inspect official sources and evidence, clarify missing facts, and prepare a **preliminary, reviewable assessment report** with actions and limitations. The report is the principal business deliverable; grounded ASK supports it.

**Current application modules:** **ASK** and **ASSESS**. **Monitor** is the next planned functional module; **LAB** means experimental results, documentation and presentations, **not** a separate live application module. This reflects the scope refinement of 9 December and supersedes the older four-module navigation description.

Preserve the established TECREG name, visual identity and professional positioning. Improve clarity and usability without unnecessary rebranding. Do not claim certification, definitive legal compliance, comprehensive regulatory coverage or measured business savings not established by evidence. Preserve the existing static examples while the live backend is unavailable. The 18 December presentation is a near-term milestone, not an excuse to destabilise the working implementation.

**Boundaries:** AI Act first; full GDPR, NIS2, CRA and other frameworks remain future extensions, not silently included in today's live coverage. ALTERTECREG and the separate 26-document cross-regulatory statistical study are independent research workstreams, not prerequisites for TECREG delivery.

## 2. Legal sources, provenance and corpus

**Source governance from the R12.1 blueprint remains authoritative.** The source register (`data/source_register.csv`) controls admission to retrieval, not folder membership. Organise source files under `data/active`, `data/reference`, `data/archive`, `data/Dump` (local intake) and derived `data/processed`; retain checksums in `data/SHA256SUMS.txt`. Verify official origin, legal authority, publication and applicability dates, language, status, rights, version and content hash before indexing.

**Tracked source families:** (1) AI Act original/consolidated/amending texts EN/FR; (2) harmonisation decisions; (3) EN 18286 and selectively acquired standards; (4) Commission general guidance; (5) official FAQ; (6) AI definition and prohibited practices; (7) high-risk classification and examples/counterexamples; (8) Article 50; (9) GPAI guidance, Code of Practice chapters and Q&A. A tracked family is **not** proof that every item is admitted or deployed. Distinguish law, draft/official guidance, voluntary codes and standards. ISO 42001/27001/27701 metadata may inform optional recommendations; do not imply certification. The Canadian Vector Institute guide is tertiary and locally restricted; JRC/institutional materials are optional. Restricted EN 18286 text must not be published, exposed through public retrieval, uploaded to unauthorised inference or included in public backups.

**Implemented/documented AI Act baseline:** bilingual article/paragraph/annex/recital extraction and alignment, including a recorded 912 records per language (1,824 combined); operational benchmarks and the Z4's BGE-M3/Qdrant retrieval are recorded in `README.md`. This does **not** establish deployed bilingual answer quality or coverage of every registered source. Confirm deployed corpus, embedding fingerprint, collection hash and official snapshot on each host independently.

Retrieval architecture: exact legal-reference and temporal routing, BM25 + BGE-M3/Qdrant semantic retrieval, reciprocal-rank fusion, legal-role separation, grounded evidence selection, explicit provenance, citation/quotation validation and abstention when evidence is insufficient. Preserve article/paragraph identifiers, original amendment context, official French equivalents and document-version boundaries. Improve annex granularity, parent/child evidence deduplication, exception handling and temporal correctness only against preserved baselines.

## 3. ASSESS — classification and preliminary report

**Implemented/documented:** structured/manual intake, provisional model-assisted fact extraction, human review and clarification flow, progressive routing, deterministic classification and obligation mapping, source-linked suggestions, uncertainty markers and preliminary reporting. Current API routes include `/api/assess/schema`, `/api/assess/route`, `/api/assess/intake`, `/api/assess/sources` and `/api/assess/report`. Public document intake is intentionally bounded; full PDF/DOCX/web/OCR ingestion is **not** an established public capability.

**Current assessment logic:** intended purpose and scope; provider/deployer and GPAI-model-provider roles; Article 5 prohibitions; Article 6(1)/Annex I and 6(2)/Annex III routes; Article 6(3) exceptions/profiling; Article 50, Article 27 and GPAI obligations where applicable; dates and evidence requirements. Separate facts supplied by people, externally observed facts, model proposals and verified legal findings. Unknown is **unknown**, not 'no'; absence of evidence is not proof of non-compliance. Human confirmation and review are mandatory for consequential conclusions.

The **11 provisional dimensions** remain configurable reporting categories, not a statistically established optimum:
D01 Governance/accountability/competence; D02 Risk/safety/fundamental rights; D03 Data governance/quality; D04 Transparency/information; D05 Human oversight/control; D06 Technical performance/accuracy/robustness; D07 Cybersecurity/resilience; D08 Documentation/records/traceability; D09 Conformity assessment/market access; D10 Lifecycle monitoring/incidents/corrective actions; D11 Privacy/personal-data protection (GDPR relevance only).

A report finding should show applicable provision, factual/evidential basis, status, missing information and recommended action. Green = supported fulfilment; amber = partial fulfilment or demonstrated unresolved concern; red = evidenced material deficiency/prohibition; grey = insufficient evidence; N/A = documented non-applicability. No overall numerical compliance score or certificate. Never hide a critical finding through aggregation.

**Pending validation:** representative real-case ASK/ASSESS end-to-end trials, exported-report integrity, critical legal omissions, exception handling, bilingual correctness, consistency across small/large models and service recovery after restart.

## 4. ASK — evidence before generation

**Implemented/documented:** FastAPI `/api/ask`, evidence selection over official legal texts, optional generated explanation, separate evidence/output presentation, bounded JSON responses, structural citation checks, evidence-only mode, clarification/abstention, local development benchmark-selector override. Public API disallows benchmark overrides. The existing browser uses `workspace.html`.

Evidence may be retrieved correctly while the generated summary omits a duty; valid reference IDs do not prove that the claimed interpretation is supported. Preserve fallbacks when structured generation cannot be validated. An independent bilingual legal regression and human semantic review are prerequisites for any stronger accuracy claim.

## 5. Verified experiments, limitations and operational baseline

**Retrieval:** documented 912-record-per-language extended corpus and B008 article-level Hit@1/Hit@5 of 6/6 on a **six-question development set only**. This is not a general legal-accuracy result.

**Generation:** 9 December G177-03/G177-04 campaigns each evaluated 177 requests on Z4 (354 HTTP 200 responses). Recorded medians: 5.828 s LLM selector versus 4.109 s deterministic selector. Citation structural checks: 797/797 versus 854/854. Semantic/legal correctness remains to be reviewed. Earlier H051-04/H051-05 results and all previous experimental evidence remain preserved.

**Z4 deployment checkpoint, 15 December:** PostgreSQL (Docker, loopback 55432), Qdrant (Docker, loopback 16333), BGE-M3 (8001), Qwen3.5-9B (8081), development API (8002; benchmarks enabled), public API (8003; benchmarks disabled), public gateway (8780). Five application user-systemd services installed and enabled with existing `Linger=yes`; Docker databases use persistent containers. Component readiness/health checks passed at closeout. NVIDIA snapshot: 9,100/24,467 MiB total used when BGE-M3 and Qwen loaded. **Not yet verified:** completed ASK and ASSESS workflows after recovery, controlled reboot recovery, intentional logout and failure-restart tests, and SSH access from 850. The public Tailscale Funnel was **disabled**; running localhost services do **not** imply public internet availability. Do not change the Z4 public deployment casually.

**Gateway checkpoint, 14 December:** existing `src/public_gateway.py` has one allowed localhost upstream, a single worker/admission lock, FIFO waiting capacity of five (plus one processing), access modes, daily quotas, telemetry without prompt bodies, bounded public document intake and a public `/availability` endpoint. AI cooldown was removed. It does **not** yet route across several hosts. The homepage contains older illustrative quota/cooldown text; align its display with the live `/api/pilot/policy` rather than duplicating stale constants.

### EliteBook 850 CPU — verified architecture checkpoint (16 December 2026)

**Evidence:** outputs from the 850 terminal during guided inspection and configuration; this is **not** a completed ASK/ASSESS deployment or reboot test. Local Git was clean at `508a7ab` before subsequent remote commits. RAM ~14 GiB, swap 4 GiB; ~8.0 GiB RAM available at the last inspection (varies with activity).

| Component | 850 observed state | Persistence / pending validation |
|---|---|---|
| Qwen2.5-3B Instruct Q4_K_M | Existing 2.1 GB GGUF served on CPU by llama.cpp 0.2.0-dev (build 10718), alias `tecreg-qwen25-3b`, `127.0.0.1:8081`, 4 CPU threads, 4096 context, one inference slot; `/health` HTTP 200 and `/v1/models` verified | Local `~/.config/systemd/user/tecreg-qwen25.service` is active/enabled, with `Restart=on-failure`, `RestartSec=15`, limit 3 starts/300 seconds; needed `LD_LIBRARY_PATH` for pre-existing llama.cpp shared libraries. Actual generation speed, quality and recovery untested |
| PostgreSQL | Docker container `tecreg-postgres` running, loopback `:55432`, database `tecreg`, tables `corpus`, `runs`, `results`; 10 runs, 150 results; summed registered record counts = 2258, **not** unique active corpus size | Restart policy updated **in place** to `unless-stopped` without recreating the container; persistence after reboot untested |
| Qdrant | Docker `tecreg-qdrant`, loopback `:16333`; two AI Act BGE-M3 collections; PostgreSQL run B008 points to `tecreg_ai_act_en_bge_m3_cba5c6b49a82_06167447` | `unless-stopped` applied in place; model fingerprint and all points still require startup verification |
| BGE-M3 | Model files present in `~/models/embedding/bge-m3`, approximately 2.2 GB; `pytorch_model.bin`, `config.json`, `tokenizer.json` found | **No local embedding API on :8001.** Existing project `.venv` lacks PyTorch, Transformers, Sentence Transformers and FlagEmbedding; first look for another existing compatible CPU environment |
| FastAPI / ASK / ASSESS | Existing Python 3.12.14 environment has FastAPI, SQLAlchemy, Qdrant client, httpx and Uvicorn | Not started or functionally verified on 850. `~/TecReg/.env.tecreg` not found; recover private DB connection settings without publishing secrets |
| Host network / user service manager | `docker` and `tailscaled` enabled/active; `loginctl` confirms `Linger=yes` | Automatic network **reconnection**, private remote access, reboot recovery, intentional logout and laptop suspend behavior not tested |

**850 architecture for independent study (status shown at each node):**

```text
850 Ubuntu system manager
  ├─ Docker daemon [enabled, active]
  │    ├─ PostgreSQL :55432 [running, unless-stopped]
  │    └─ Qdrant :16333 [running, unless-stopped]
  ├─ tailscaled [enabled, active; reconnection untested]
  └─ systemd --user [Linger=yes; does not depend on open terminal]
       ├─ Qwen2.5-3B llama.cpp :8081 [active, enabled, HTTP 200]
       ├─ BGE-M3 CPU embedding server :8001 [PLANNED / NOT RUNNING]
       └─ TECREG FastAPI ASK/ASSESS :8003 [PLANNED / NOT RUNNING]
            ├─ PostgreSQL: B008 configuration and registered corpus
            ├─ Qdrant + BGE-M3: matching retrieval and embeddings
            └─ Qwen: evidence selection and generated explanation

Shared multi-host dispatcher / gateway [PLANNED; not yet routing to 850]
```

**Learning distinctions:** Docker manages database *containers*; `unless-stopped` governs their restart but is not a data backup. User-systemd supervises the native inference/API *processes*; `enable` configures automatic start, `Linger=yes` permits operation without an interactive login, and `Restart=on-failure` has bounded retries. A process marked `active` may still return HTTP 503 while its model loads; readiness (HTTP 200) and task correctness are separate. Tailscale handles private connectivity rather than model/process recovery. Neither service configuration nor a 200 response proves recovery after reboot or restoration of internet; suspension stops laptop processing.

**Final-record rule:** Keep this same blueprint as the learning and architecture reference. As stages are tested, replace *planned* nodes with their verified names, local ports, dependency/readiness rules and non-secret recovery commands. The final architecture is reached only after BGE-M3 CPU serving, local database configuration, end-to-end ASK/ASSESS, supervised services, controlled reboot and reconnection tests. Do not download additional models or rebuild existing databases without evidence.


## 6. Permanent architectural decision — interchangeable processing hosts (16 December)

**Decision adopted, implementation pending:** one public TECREG entry point and **configurable multi-host processing**, supporting the Z4 GPU host, EliteBook 850 CPU host and future authorised hosts (potentially Mache's machine, labelled `GM` if admitted). New hosts must be added by configuration and compatibility verification, without forking application business logic. Mache is **not yet provisioned or verified**.

Proposed logical architecture:

```text
GitHub Pages / TECREG public frontend
               |
       HTTPS public gateway
    (auth, quotas, telemetry, limits)
               |
      capability-aware dispatcher
    (health, admission, FIFO queue)
               |
         +-----+------+----------+
         |            |          |
      Z4 GPU      850 CPU     GM / future
      profile     profile       profile
         |            |          |
      Local API + local model / retrieval resources
```

**Contract and routing principles:**
1. Preserve existing external ASK/ASSESS request/response semantics. Specify a small versioned backend-capability/health contract before coding the dispatcher (supported routes, model/context, languages, corpus/snapshot identity, queue slots, readiness).
2. Keep the existing gateway's central authorisation, quotas, privacy safeguards and telemetry. Generalise its one-upstream routing **without multiplying public entry points or per-host public quotas**.
3. Select a **compatible and ready** backend per request. Use configurable priorities (quality, workload, latency and availability), not a fixed preference based solely on host name. A smaller-context CPU host may reject or redirect requests it cannot safely execute.
4. If the selected host is busy, route to another compatible available host; otherwise use a bounded central FIFO queue. Preserve light deterministic operations without unnecessary inference admission.
5. Retry/reroute **before work begins** when safe. Do not blindly replay a partially executed ASK or ASSESS request: timeouts do not prove that the previous host did no work. Define explicit idempotency/recovery rules before adding in-flight failover.
6. Keep backend models, embeddings and databases independently runnable where required. Synchronise immutable source/version manifests and collection compatibility; avoid hidden runtime dependency on the Z4 for an 'autonomous 850'.
7. Keep machine-specific paths, systemd units, environment variables, ports, resource caps and secrets outside shared business logic. Public-facing gateway/backends communicate over an authenticated private channel; no unreviewed host exposure.
8. One dispatcher is initially a **single point of control-plane failure**. Choose its permanent hosting and recovery strategy only after proving the core routing design; multi-backend inference alone does not ensure high availability.
9. Record request/backend identity, processing duration, model/profile, version and success/failure in operational metadata without storing private prompt/document bodies unnecessarily. Different model outputs must remain distinguishable for evaluation.
10. Implement against simulated 850/Z4/GM backends first; integrate the real 850 and Z4 only after API, snapshot and failure-path tests. Do not modify the currently deployed Z4 gateway merely to test experimental routing.

### Frontend status, not a new dashboard

Extend the existing `#service-state` / `#application-status` / `#application-detail` component in `index.html`. Preserve its location, visual language and accessibility. Compact examples: `Online · Z4 + 850 ready`, `Processing · 850`, `Busy · queued`, `Offline`. An actual completed ASK/ASSESS result may display `Processed by: Z4 / 850 / GM` using server-provided per-request metadata. Distinguish global availability from the backend assigned to a specific user request. Do not publish host IPs, sensitive internal topology or raw service diagnostics. Final public JSON/header shape must be agreed and tested before the frontend depends on it.

## 7. Languages, product interface and future features

**French and English (planned expansion):** provide language selection and preserve it across homepage, ASK, ASSESS, prompts, evidence labels, explanations and exported reports. Use official French legal counterparts where available; mark English-only fallback explicitly. Language selection must not invent a French source, change the legal snapshot silently or weaken citation validation. Current bilingual corpus records are not proof that full French application functionality has been tested. Extend benchmark cases with parallel EN/FR questions and human review.

**User experience (planned improvements):** make ASK versus ASSESS understandable from the first screen (question/evidence/explanation versus guided fact review/preliminary report); improve mobile layout, spacing and visual clarity; keep existing identity, examples and status component. Reconcile user-facing quota text with the gateway policy. Show backend-processing identity unobtrusively. Do not introduce untested controls or fictional metrics.

**Monitor (planned, not implemented as live service):** begin with an operator-approved regulatory-source register and change-review workflow: discover candidate official EU sources; detect version/status/checksum changes; assess authority, licence and applicability; review before admission; perform selective reindex with rollback; document provenance, snapshots and alerts. Automated recurring monitoring, multi-regulation expansion and autonomous legal conclusions remain later phases. Monitor should share source governance and retrieval assets, not silently expand today's legal coverage.

**Deferred:** broad file/website/OCR intake, persistent personal client dossiers, paid-host operations, AI agents/MCP/BI/Kubernetes, full GDPR assessment, additional regulation-specific classifiers and external certification.

## 8. Evaluation, safety, operations and recovery

**Comparison contract:** run matched cases across Z4 Qwen3.5-9B and 850 Qwen2.5-3B (and later GM when hardware is known). Freeze source snapshot, retrieval corpus and question version, then compare retrieval Hit@1/Hit@5/MRR, exact citation IDs and supporting quotation, French/English completeness and legal correctness, factual extraction, high-risk and other regulatory classification, abstention/unknown handling, median/P95 response time, prompt/decode throughput (tokens/s), peak RAM/swap, GPU VRAM where present, failures and cold-start/recovery. Maintain baseline results and independent human review. No equivalence claim before tests.

**Operations:** persistent systemd on each Linux host, explicit dependency/readiness checks, bounded restart policy, local health and functional endpoints, Docker data persistence, and validated separation of developer/public benchmark settings. Define and test RPO/RTO, backup manifests (code, non-Git models, corpus, Qdrant, PostgreSQL, protected configuration), restore on a fresh machine, bare-metal recovery and recovery after full compromise. Protect private credentials and licensed content. A health HTTP 200 is not evidence that a complete legal answer is available or correct.

**Security:** gateway authentication, quotas, provenance, network isolation, private endpoints, browser origin restrictions, bounded input size/type, SSRF and prompt-injection defenses. Do not re-enable public Funnel or alter firewall/Tailscale grants without explicit review. Keep service identity distinct from sensitive host infrastructure details.

## 9. Priority roadmap and acceptance gates

| Priority | Workstream | Next gate / acceptance evidence | State |
|---|---|---|---|
| **P0** | Z4 stability and presentation | Existing 15 Dec status block; functional ASK + ASSESS smoke tests; no unnecessary restart or public exposure | Pending validation |
| **P0** | Multi-host compatibility contract | Compare exact routes, payloads, response schemas, languages, source fingerprints, context limits and backend capabilities | Planned |
| **P1** | Dispatcher prototype (850 workstream) | Mocked busy/busy, available/busy, offline/online, timeout, FIFO/quota and no-double-execution tests | Planned |
| **P1** | Autonomous 850 backend | Existing model and databases reused; Qwen user-systemd healthy and enabled, Docker restart policies corrected; CPU BGE-M3, private DB settings, local ASK/ASSESS and recovery tests outstanding | Partly implemented; recorded 16 Dec |
| **P1** | Frontend status + usability (Z4 workstream) | Compact backend display and backend response metadata; live policy text correct; browser/mobile regression | Planned |
| **P1–P2** | Bilingual French/English support | Parallel EN/FR test cases, correct official citations, no silently translated legal evidence | Planned |
| **P2** | Real multi-host integration | Shared gateway directs work across Z4/850 with bounded queue and controlled failover; no public regression | Planned |
| **P2** | Comparative evaluation | Same legal snapshots and human-scored accuracy plus time, RAM and throughput on each host | Planned |
| **P3** | Monitor MVP | Source-change candidates → review → approve → version/reindex → rollback, with audit trail | Planned |
| **P3** | Source coverage and evidence precision | Controlled corpus versions; annex subdivision, deduplication, applicability and held-out legal tests | Planned |
| **P3** | Hosting economics and resilience | Cost per completed/reviewed assessment, recovery tests, measured availability; no speculative savings presented as fact | Planned |

Priorities may proceed in parallel where file ownership and API contracts allow, but **do not merge changes to the public serving path without compatibility tests and an explicit deployment decision**. Avoid scope expansion that undermines the 18 December demonstration or job-market proof of work.

## 10. Repository coordination and next steps

**Single source of truth:** `Mircea11/tecreg` on GitHub, with explicit branches and verified commit IDs. Both ChatGPT workstreams should read current GitHub branch/commits and inspect their **own local Git status** before editing. GitHub cannot reveal uncommitted machine-local changes. No manual file-exchange protocol is required.

- **850 workstream:** backend contract, dispatcher, CPU profile, 850 supervision and compatibility/performance tests. Primary shared files in this track: `src/public_gateway.py` and `tests/test_public_gateway.py` (after contract).
- **Z4 workstream:** interface/graphics, frontend status, FR/EN application support and progressive Monitor feature. Do not overwrite dispatcher development. Shared API or retrieval changes require agreed contract and integration tests.
- **Integration:** review latest commits and diffs, selectively merge validated changes, preserve existing data/experiments, and keep public Z4 services unchanged until the release is deliberately authorised. No force pushes, blind resets or destructive rebuilds.
- **Documents:** update this living blueprint only for architectural decisions, scope and measured capability. Put ephemeral status, raw command outputs, incident diagnostics and next-session checkpoints in dated docs and `README.md`, not permanent architectural claims.

**First unfinished tasks:**
1. **850:** inventory completed. Check for an existing CPU-compatible BGE-M3 environment before selecting a minimal serving runtime, verify stored B008 identity, then configure and test local ASK/ASSESS.
2. Validate local Z4 ASK and ASSESS after the 15 December service changes, without disrupting running infrastructure.
3. Agree the smallest versioned backend status/capability/result identity contract; only then implement simulated multi-host dispatch and matching UI indicator.
4. Continue isolated Z4 frontend improvements and French support; keep Monitor scoped to a later verified milestone.
5. After independent functional tests, integrate and benchmark both hosts. Mache/GM remains prospective until machine resources and safe hosting are confirmed.

## 11. Change log and evidence index

- **3 Dec:** R12.1 frozen legal/assessment blueprint (historical Git version retained).
- **7–9 Dec:** bilingual corpus work, BM25/BGE-M3/Qdrant retrieval, PostgreSQL experiment store, ASK, structured ASSESS, G177 results; see `README.md`, `docs/ASSESS_MVP.md`, `docs/ASSESS_INTAKE.md`.
- **9 Dec:** ASK and ASSESS confirmed as the live application scope; LAB moved to documentation, Monitor parked.
- **14 Dec:** five-place FIFO and traffic policy changes at `448fe13`, with tests in `tests/test_public_gateway.py`.
- **15 Dec:** Z4 services supervised and health-checked; recovery and complete functional tests pending; see `docs/TECREG_2026-12-15_CHECKPOINT.md` and `docs/TECREG_SYSTEMD_MANUAL.md` at `70a2fdc`.
- **16 Dec:** multi-host switching adopted as a **permanent architectural target**, not yet coded; shared GitHub coordination, 850/Z4 parallel workstreams, bilingual UI, backend indicator and progressive Monitor direction.
- **16 Dec (850 observed):** existing PostgreSQL/Qdrant with B008 identified, Qwen2.5-3B CPU HTTP 200, persistent user-systemd with linger, Docker containers changed to `unless-stopped`; BGE CPU, private app configuration, ASK/ASSESS and restart/network recovery remain unverified. Section 5 records the intended/observed learning architecture.

**Evidence rule:** source code and dated operational checkpoints establish implemented scope; actual test outputs establish measured performance. Plans and decisions do not become verified deployments merely by appearing here.
