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

**Evidence:** direct terminal outputs from HP EliteBook 850 G8. Ubuntu, ~14 GiB RAM and 4 GiB swap; free/available memory varies with warm-up and shared workloads. The 850 is now a **functionally tested local ASK/ASSESS CPU host**, **not** a public, reboot-tested deployment. Git branch `assess-progressive-20261209`; work tree reported clean after local API configuration. Public DNS and email are separately governed below.

| Component | 850 observed and measured | Persistence / remaining gate |
|---|---|---|
| Qwen2.5-3B Instruct Q4_K_M | Existing 2.1 GB GGUF on llama.cpp CPU; alias `tecreg-qwen25-3b`; loopback `:8081`, context 4096, 4 threads, one inference slot; `/health` HTTP 200 | User systemd `tecreg-qwen25.service` active/enabled, `Linger=yes`; restart/reboot recovery untested |
| PostgreSQL | Existing Docker `tecreg-postgres`, `127.0.0.1:55432`, database `tecreg`; B008 experiment record present; SQLAlchemy test connection passed | `unless-stopped` configured; actual reboot/data-restore untested |
| Qdrant | Existing Docker `tecreg-qdrant`, loopback `:16333`; B008 collection `tecreg_ai_act_en_bge_m3_cba5c6b49a82_06167447` | `unless-stopped`; collection and point identity validated by FastAPI startup; backup/reboot untested |
| BGE-M3 CPU | Existing local model and CPU vLLM environment reused; alias `tecreg-bge-m3`, `127.0.0.1:8001`, 1024-dimensional embeddings, maximum length 8192; HTTP 200 and embedding POST verified. Full fingerprint `06167447e8b97b1519cc53a885f1c60e652382e193ea5714324625fed7667275` **exactly matched** B008 | User systemd `tecreg-bge-m3.service` active/enabled, no restart recorded in test; cold start ~248 s (13:38:14–13:42:22). Readiness is distinct from systemd `active`; reboot untested |
| FastAPI ASK/ASSESS | Local Uvicorn `api:app --app-dir src --host 127.0.0.1 --port 8003`; `/api/health` ready, `/api/assess/schema` HTTP 200. Private `.env.tecreg` created with mode 600 and Git-ignored. Corpus SHA-256 `cba5c6b49a82721ac22f61c4f99a7291dda7df0a2a16200a2ca4e996e84a7000` matched | **Terminal-managed, not yet systemd**. Generated ASK explanation, service supervision, reboot/reconnection pending |
| ASK evidence test | Article 4 question, `generate=false`: HTTP 200, `evidence_selected`, 2 evidence records, first citation `02024R1689-20260727:art_4`; 57.43 s | Structural smoke test only, not a correctness benchmark |
| ASSESS tests | Deterministic `/api/assess/route` HTTP 200, stage `prohibition`; full synthetic report HTTP 200, 4 candidate/conditional items, two unknowns in 39.45 s. Retest explicitly answered Article 50 feature flags `false`: HTTP 200, stage `obligations`, **no missing facts**, only A04 (grey) and A02_PRIVACY (N/A) | Validates tested routes and conservative handling of unknowns, **not** a legal compliance assessment. Broad `article_50_trigger=false` was initially projected out until feature questions answered; consider improving report explanation later |
| Host network / services | `docker` and `tailscaled` enabled/active, `Linger=yes`; model services bind loopback | Tailscale reconnection, logout, machine suspend, failed-service recovery and controlled reboot untested |

**850 architecture for independent study (status shown at each node):**

```text
850 Ubuntu system manager
  ├─ Docker daemon [enabled, active]
  │    ├─ PostgreSQL :55432 [running, unless-stopped, connected]
  │    └─ Qdrant :16333 [running, unless-stopped, B008 checked]
  ├─ tailscaled [enabled, active; reconnection untested]
  └─ systemd --user [Linger=yes]
       ├─ Qwen2.5-3B llama.cpp :8081 [active, enabled, HTTP 200]
       ├─ BGE-M3 CPU vLLM :8001 [active, enabled, HTTP 200, embeddings 1024]
       └─ TECREG FastAPI ASK/ASSESS :8003 [RUNNING IN TERMINAL; functional smoke tests passed]
            ├─ PostgreSQL: B008 configuration and registered corpus
            ├─ Qdrant + BGE-M3: identity-checked retrieval
            └─ Qwen: selector used; generated explanation NOT yet tested

Shared multi-host dispatcher / gateway [PLANNED; not yet routing to 850]
Professional email for tecreg.eu [EXTERNAL Zoho cloud; NOT hosted by either workstation]
```

**Learning distinctions:** Docker supervises database containers, but restart policy is not backup. User-systemd supervises native inference processes independently of a terminal; `enable` configures automatic activation, `Linger=yes` supports user services without interactive login. Model warm-up can take several minutes while systemd says `active`; ready HTTP and correct end-to-end results must be checked separately. Tailscale governs private connectivity, not process recovery. Zoho cloud email and authoritative DNS will be separate from both processing hosts.

**Next 850 gates:** ASK with `generate=true` and validated evidence points; FastAPI user-systemd with model-readiness dependencies, persistent secret handling and benchmark disabled; non-destructive controlled reboot, local/remote reconnect and actual recovery verification. Keep the same blueprint updated with non-secret commands and measured results. Do not reinstall models, regenerate databases or declare multi-host parity from these smokes.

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

### Professional email and domain operations — 850 administration track (decision 16 December 2026)

**Adopted configuration, NOT provisioned:** registered domain `tecreg.eu` (registrar: Porkbun, as reported by owner); primary professional address `contact@tecreg.eu`; sender display name **user-editable, not obligatory**; candidate `tecReg` for the shared `contact` address and `Mircea Bordeianu` for optional `mircea@tecreg.eu` alias to the same mailbox (not yet selected). Preferred provider **Zoho Mail Free in EU data centre**; fallback **Migadu Micro ($19/year)** *only* if free plan cannot be activated or is unsuitable. Target **€0 incremental annual subscription** (existing domain renewal excluded). Cloud email must be accessible while both Z4 and 850 are off; **no local SMTP/IMAP server**.

**Provider research verified 16 December via official Zoho documentation:** Free plan available to eligible US/EU/India-region signups for **one custom domain, up to 5 users, 5 GB each**, with browser/webmail and Zoho mobile-app access. Standard IMAP/POP/ActiveSync are **not included**; **new Free-plan accounts cannot use automatic external forwarding to Gmail/Yahoo**. Zoho's official SMTP instructions list outbound SMTP for Free organisation users, so **do not claim SMTP is categorically unavailable**; actual permission must be verified inside the account. Manual webmail/mobile correspondence is available; **automated website transactional mail is a separate service/workflow**, not required by current ASK/ASSESS. Custom-domain email aliases are documented for Free users. The EU free-plan offer is documented, but **account-specific availability, chosen data-centre assignment and free checkout have not yet been confirmed**. Official references: https://www.zoho.com/mail/compare/overview.html ; https://www.zoho.com/mail/zohomail-pricing.html ; https://www.zoho.com/mail/help/adminconsole/subscription.html ; https://www.zoho.com/mail/help/adminconsole/user-settings.html .

**DNS observation from 850, 16 December (read-only `resolvectl`, recursive DNS; corroborate in Porkbun dashboard before editing):** `NS` `salvador.ns.porkbun.com`, `maceio.ns.porkbun.com`, `fortaleza.ns.porkbun.com`, `curitiba.ns.porkbun.com`; `SOA` master `curitiba.ns.porkbun.com` (RNAME `dns.cloudflare.com` in SOA is **not** evidence that Cloudflare hosts the zone); these records indicate **Porkbun-authoritative DNS**. Root `tecreg.eu A`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (GitHub Pages). Root `AAAA`: absent. `www.tecreg.eu CNAME` -> `mircea11.github.io`, resolved A/AAAA of GitHub Pages; preserve. Root `MX`: absent, `TXT`/SPF: absent, `CAA`: absent; `_dmarc.tecreg.eu TXT`: absent. DKIM selector records and other existing subdomains were **not** systematically queried; do not assume absent. Resolver output was not DNSSEC-authenticated; check authoritative Porkbun dashboard before modification. The current website DNS must remain unchanged.

**Forwarding and mailbox trade-off verified with provider documentation (16 December):** Porkbun offers **up to 20 free incoming forwarding addresses** per domain, directly to a personal Gmail/Yahoo inbox, but **does not provide independent sending as the custom-domain address**. Porkbun forwarding requires Porkbun MX; Zoho hosting requires Zoho MX, so **do not combine Porkbun free forwards and Zoho Mail for the same domain** without changing the architecture. Zoho Free has professional sending/receiving but **no new-account external forwarding**, and no standard IMAP/POP mailbox access. Migadu Micro currently advertises **$19/year**, standards-based SMTP/IMAP/POP, forwarding and 20 outgoing messages/day cap; validate exact forwarding/security limits at signup if selecting paid fallback. References: https://porkbun.com/products/email_forwarding ; https://kb.porkbun.com/article/10-how-to-set-up-email-forwarding-service ; https://www.zoho.com/mail/help/email-forwarding.html ; https://www.zoho.com/mail/help/zoho-smtp.html ; https://www.migadu.com/pricing/ ; https://www.migadu.com/ . **Decision pending:** is automatic Gmail/Yahoo forwarding essential, or can the owner use Zoho's separate webmail/mobile inbox? This determines whether the preferred €0 hosted-mail option is suitable. Do not provision MX until selected.




**Account status / new desired mail flow, reported 16 December (not technically verified):** Owner reports **registered with Zoho**; actual Free subscription, EU data centre and `tecreg.eu` ownership verification are **not yet confirmed**. Desired split: `contact@tecreg.eu` automatically to personal Gmail/Yahoo; `support@tecreg.eu` maintained in dedicated Zoho inbox. This **cannot be achieved through Zoho Free plus Porkbun free forwarding for the same root domain**: their MX assignments conflict, and new Zoho Free users lack external auto-forwarding. Zoho Free workaround: `support` mailbox with `contact` alias (or separate Zoho users), both delivered to Zoho; use recipient-based filters, no Gmail/Yahoo auto-forwarding. Costed alternatives if forwarding is mandatory: Zoho paid account with forwarding, Porkbun paid hosted inbox plus free forwards, or Migadu Micro ($19/year; its operational limits to review). **Do not set MX before owner selects the intended mail-flow approach.** A Zoho domain-verification TXT is safe to add first while preserving GitHub Pages records. Sources: https://kb.porkbun.com/article/10-how-to-set-up-email-forwarding-service ; https://www.zoho.com/mail/help/adminconsole/subscription.html ; https://www.zoho.com/mail/help/email-forwarding.html ; https://www.zoho.com/mail/help/adminconsole/group-settings.html .

**Safe incremental runbook / gates:**
1. **DNS inventory [PARTLY VERIFIED]:** 850 resolver indicates Porkbun authoritative NS and GitHub Pages A/CNAME, with no MX/SPF/DMARC. Confirm actual records in **Porkbun DNS dashboard** and check relevant subdomains/any other TXT records before editing. No MX implies new mail setup, not an observed existing-mail migration. Preserve all site DNS.
2. **Provider choice / Zoho signup [PENDING]:** first resolve whether automatic forwarding to Gmail/Yahoo is essential: Zoho Free new accounts lack it. If Zoho retained, use EU signup, verify EU organisation and `Mail Free` status (not time-limited trial), register one custom domain `tecreg.eu`; create primary `contact` mailbox with a freely selected display name. Add optional `mircea` alias only after primary delivery passes (no second mailbox needed). Confirm independent-device webmail access.
3. **Ownership proof [PENDING]:** obtain unique domain verification TXT/CNAME generated in Zoho Admin Console; add **only** that record to confirmed authoritative DNS, verify it in Zoho. Never paste passwords, backup codes, API tokens or account cookies into repo/chat.
4. **Mail DNS [PENDING]:** use **the EU-specific Zoho console values**, not generic `mx.zoho.com` examples. Add/check MX priorities; consolidate to **one** SPF TXT authorising all actual sending sources (avoid duplicate SPF); generate DKIM selector/public key in Zoho and verify signing; add `_dmarc` TXT with initial monitoring policy `p=none` only if no existing DMARC policy, then consider `quarantine`/`reject` after authentication/legitimate sources checked. Preserve any pre-existing records unless explicitly reviewed; add only validated mail-related records. Zoho admin must confirm MX/SPF/DKIM status.
5. **Account protection [PENDING]:** long unique password, enable MFA for administrator/mail user (authenticator/passkey/security key per account support), verify recovery address/phone and recovery method, test alternative login; keep recovery codes **offline and outside GitHub, services and ChatGPT**. Review active sessions and administration ownership.
6. **Delivery acceptance [PENDING]:** external mailbox → `contact@tecreg.eu` incoming, outgoing from Zoho to independent receivers (e.g. Gmail and Outlook), reply both directions, inspect received message headers for SPF pass, DKIM pass and DMARC pass/alignment; check spam placement and alias receive/send if configured; repeat from an independent device with both workstations off. Verify no loss of current website/application connectivity. Record date, anonymised headers/results and measured propagation; never publish private email content.
7. **Website handoff [BLOCKED]:** only after successful deliverability and independent-cloud access, coordinate with **Z4 frontend owner**; inspect exact Yahoo occurrences in website/public documentation, amend those public locations with `contact@tecreg.eu` in a separate reviewed Git change, retest links/contact flows. Do not rewrite private backups, historical evidence or unrelated third-party references.
8. **Recovery/rollback [PENDING]:** keep domain-registrar and DNS-provider recovery separately from Zoho credentials; export non-secret NS/MX/SPF/DKIM/DMARC baseline and access instructions in this blueprint. For lost mailbox access: use verified Zoho recovery/MFA backup; for DNS failure: restore known-good mail records in the **authoritative** zone; for provider failure: preserve/transfer domain ownership, provision independent replacement provider and change MX/SPF/DKIM/DMARC in controlled order. Recheck web endpoints after any DNS change. Email must not depend on 850, Z4 or their backups.

**Acceptance ledger, 16 Dec:** EU Free-plan availability documented; 850 DNS resolver **VERIFIED Porkbun nameservers, GitHub Pages A/CNAME and absence of MX/SPF/DMARC** (Porkbun dashboard corroboration pending). Owner **reports Zoho registration**, not domain verification or confirmed Free/EU account. The proposed `contact`->Gmail/Yahoo and `support`->Zoho split is **not supported at €0 by combining Zoho Free with Porkbun free forwards**. Account plan, MX provider decision, domain verification TXT, SPF/DKIM/DMARC, MFA/recovery, delivery tests, alias and website changes are **PENDING**. No subscription purchased/activated reported; no DNS changes. Do not claim `contact@tecreg.eu` currently receives mail. Next action: inspect Zoho Free plan/EU region and verify domain ownership via TXT in Porkbun; choose routing before any MX edits.

## 9. Priority roadmap and acceptance gates

| Priority | Workstream | Next gate / acceptance evidence | State |
|---|---|---|---|
| **P0** | Z4 stability and presentation | Existing 15 Dec status block; functional ASK + ASSESS smoke tests; no unnecessary restart or public exposure | Pending validation |
| **P0** | Multi-host compatibility contract | Compare exact routes, payloads, response schemas, languages, source fingerprints, context limits and backend capabilities | Planned |
| **P1** | Dispatcher prototype (850 workstream) | Mocked busy/busy, available/busy, offline/online, timeout, FIFO/quota and no-double-execution tests | Planned |
| **P1** | Autonomous 850 backend | BGE-M3 + Qwen user-systemd healthy, PostgreSQL/Qdrant persistent configuration, 850 local FastAPI ASK evidence and ASSESS report smoke tests passed; generated explanation, FastAPI systemd and reboot/reconnect tests next | Functional local runtime; recovery pending |
| **P1** | Professional domain email (850-administered; Z4 frontend coordinated) | Verify live authoritative DNS and Zoho EU Free signup; configure primary mailbox and SPF/DKIM/DMARC; prove inbound/outbound + independent-cloud access before public address replacement | Zoho EU offer verified; DNS/account/setup pending |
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

- **850 workstream:** backend contract, dispatcher, CPU profile, 850 supervision and compatibility/performance tests; **professional email provider/domain administration and recovery**, with no modifications to public Z4 frontend until accepted. Primary shared files in this track: `src/public_gateway.py` and `tests/test_public_gateway.py` (after contract).
- **Z4 workstream:** interface/graphics, frontend status, FR/EN application support and progressive Monitor feature. Do not overwrite dispatcher development. Shared API or retrieval changes require agreed contract and integration tests.
- **Integration:** review latest commits and diffs, selectively merge validated changes, preserve existing data/experiments, and keep public Z4 services unchanged until the release is deliberately authorised. No force pushes, blind resets or destructive rebuilds.
- **Documents:** update this living blueprint only for architectural decisions, scope and measured capability. Put ephemeral status, raw command outputs, incident diagnostics and next-session checkpoints in dated docs and `README.md`, not permanent architectural claims.

**First unfinished tasks:**
1. **850:** CPU runtime and ASK retrieval/ASSESS preliminary report now passed local smoke tests. Next run one ASK generated-explanation test, supervise FastAPI via user-systemd, then plan non-destructive reboot/reconnect verification. In parallel only for domain administration: collect authoritative DNS baseline, confirm EU Zoho Free account selection, then add mail DNS without disturbing website.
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
- **16 Dec (850 tested):** full BGE-M3 B008 SHA-256 identity match, BGE+Qwen user-systemd ready, private DB URL in Git-ignored mode-600 `.env.tecreg`, corpus checksum match, FastAPI API health/schema HTTP 200, ASK evidence 2 records in 57.43 s, ASSESS report 4 items/2 unknowns in 39.45 s; feature-level Article 50 negatives retest yielded 2 items/0 unknowns. Generated explanation, FastAPI persistence and reboot remain untested.
- **16 Dec (professional email, DNS observed):** 850 `resolvectl` found four Porkbun NS, GitHub Pages A/CNAME, no root MX/TXT or DMARC; Zoho EU Free eligibility documented but newly free accounts cannot forward to Gmail/Yahoo; Porkbun offers up to 20 free incoming forwards but no custom-domain sending; Migadu Micro $19/year fallback. Owner's forwarding preference and Zoho account signup remain pending. No DNS/email/site changes. Section 8 runbook updated.

**Evidence rule:** source code and dated operational checkpoints establish implemented scope; actual test outputs establish measured performance. Plans and decisions do not become verified deployments merely by appearing here.
