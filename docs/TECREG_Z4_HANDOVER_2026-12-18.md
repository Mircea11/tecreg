# TECREG — Z4 handover checkpoint, 18 December 2026

**Status: inventory and primary private recovery transfer and database backup complete; Git connectivity checks passed; remaining private-file inventory and restore acceptance pending.** This is a dated recovery checkpoint, not a declaration that all local assets have been transferred. The Z4 may continue operating only with the institution's authorisation. It must not be a unique dependency or the only location of valuable work.

## Verified audit (owner terminal outputs)

- Z4 development HEAD `810c61b`; remote development branch reached `11a7f00` (final presentation, 18 December). No local branch commits absent from fetched remote refs, no modified tracked files, no staged changes, no stashes, one working tree.
- The untracked copies of `TECREG_2026-12-15_CHECKPOINT.md` and `TECREG_SYSTEMD_MANUAL.md` were confirmed byte-identical to their remote `docs/` copies using Git blob hashes.
- The earlier French ASK prototype was archived on the development branch in `scripts/maintenance/2026-12-15/tecReg_ASK_FR_v2.py`, commit `57f1687c`, from the reviewed Library copy. Remote content readback matched. The owner subsequently confirmed the Z4 original has the identical Git blob `0d0ae1f5ebeabfb040600323cf350d255f2ffef7`. Historical prototype only, not the current production backend.
- Previous presentation material and closeout helper are historical; the final presentation and both operations documents are already versioned. Do not copy private research materials into this public repository.
- Five Z4 user services are active/running and enabled; `Linger=yes`; AC idle sleep setting `nothing`; local gateway `/availability` returned `reachable`. SSH and Tailscale services running. No restart, shutdown, sleep-setting change or deletion performed. These checks do not prove external public-backend access or recovery after a reboot.

## Recovery transfer, 18 December (owner terminal evidence)

- The initial Z4-to-850 SSH connection was refused; the reverse SSH connection from 850 to Z4 succeeded. The owner completed a pull using rsync over the authenticated SSH connection, to a dedicated private directory on the 850, without overwriting existing working projects. The reported archive size is 2.3 GiB; the command completed successfully.
- Priority project working files/private configuration, other local project Git histories and linked Calorvia worktree files, and systemd user definitions were copied. Training repositories were copied selectively: Git metadata (including reflogs/stashes) and tracked/non-ignored working files. Reproducible virtual environments/caches in the priority copy, unused model directories, the restricted active standards directory, and approximately 8.32 GiB of temporary formation pack files were excluded.
- Tailscale reported Funnel active in a subsequent owner check (earlier 15 December documentation reported disabled). No tunnel settings were changed during this handover. External end-to-end availability still requires a functional check.
- Transfer completion is not an integrity test. Verify Git objects, local branch/stash recovery and the linked worktree, private configurations, remaining non-repository files, and whether unique PostgreSQL/Qdrant/operational state requires separate preservation. No deletion has been performed.

### Recovery verification and database backup

- Owner terminal outputs confirmed all six recovered Git repositories passed `git fsck --connectivity-only --no-dangling`. The previously identified local branches, three stash entries across the formation and Calorvia repositories, five TecReg user service definitions and private archive mode 700 were present. The recovered French ASK prototype matched its archived Git blob. Connectivity is not a full object-content or restore test.
- A PostgreSQL 17 logical custom-format dump was streamed to the 850 private archive; its archive magic was checked and a local SHA-256 manifest was created and rechecked. A complete database restore is not yet demonstrated.
- Qdrant v1.19.1 contained two identified TECREG collections. A full single-node snapshot of 19,092,992 bytes was copied to the 850 and verified against the server-reported SHA-256 checksum. The newly created server-side snapshot was removed after verification; running services were not restarted. The collection data, local dump, and model checksum manifest were retained privately (approximately 20 MiB in total).
- Exact model-file fingerprints for the Z4 Qwen3.5-9B quantised weight and BGE-M3 files were captured; unused model directories were not copied. This is a recovery identity manifest, not a transfer of those weights.
- Remaining outside this verified scope: non-repository private files, unrelated Docker database/volume recovery review, full restore and 850 independent functional/public routing tests. Do not equate backup completion with demonstrated restoration.

## Git-first recovery policy

1. Preserve application source, configuration templates without secrets, source register, data/version manifests, evaluation harnesses, reproducible scripts, documentation and dated evidence in Git.
2. Keep credentials, actual environment configuration, secret-bearing service definitions, private test inputs, operational telemetry and permitted restricted content in secure private storage, never in the public Git repository.
3. Keep exact model and embedding manifests, versions, checksums and download/reconstruction instructions in Git; retain model weights privately only when required or not reproducible. Do not copy unused Z4 model collections.
4. Preserve PostgreSQL/Qdrant state or demonstrate reconstruction from the registered sources and matching embedding fingerprint. Do not presume Docker persistence is a backup or overwrite the 850 databases with Z4 state without comparison.
5. Keep unrelated training and portfolio projects outside TECREG. Preserve unpublished working files, local branch history and all stash entries in their appropriate authorised repositories or a private Git-aware backup. Review credentials and data before any new remote push.

## 850 recovery baseline

The blueprint's 16 December checkpoint records a functionally tested local 850 CPU profile with Qwen2.5-3B, BGE-M3, matching B008 embedding fingerprint, PostgreSQL, Qdrant and ASK evidence / ASSESS preliminary-report smoke tests. Z4 uses Qwen3.5-9B and BGE-M3; this does not imply the GPU model should be installed on the memory-constrained 850. See the blueprint and the 15 December systemd manual.

## Retirement acceptance gates (pending unless noted above)

- [ ] Confirm latest development and public facade commits are fetchable from the 850.
- [ ] Verify remaining non-Git evidence, selected model manifests, private configurations and source/database recovery assets are preserved or demonstrably reproducible.
- [ ] Verify 850 independently produces a known ASK answer with checked references and completes a known ASSESS report; check French and English if relevant. Confirm it does not depend on the Z4 for inference, retrieval or storage.
- [ ] Establish 850 backup/recovery and intended public routing with explicit tests. Distinguish the static public facade from availability of live AI services. No automatic claims about public failover, routing or uptime.
- [ ] If authorised, leave the Z4 powered and screen locked. No public service or tunnel change is implied. Do not leave an unlocked personal session. Arrange eventual authorised shutdown, credential revocation and secure removal of remaining personal/project data once backup and operational continuity have been verified.

Related: `TECREG_PROJECT_BLUEPRINT.md`, `docs/TECREG_SYSTEMD_MANUAL.md`, `docs/TECREG_2026-12-15_CHECKPOINT.md`. This checkpoint records evidence and outstanding acceptance gates; no private data, secrets or raw device identifiers are included.

## 19 December 2026 — independent 850 public continuity checkpoint

- **Z4 unavailable:** 19 December owner terminal checks showed its Tailscale node offline, last seen 22 hours earlier, with SSH and Tailscale ping timing out. The physical cause is not confirmed. No additional Z4 changes or recovery assumptions.
- **850 independent runtime (owner terminal evidence):** BGE-M3 and Qwen2.5-3B CPU user services active/enabled, Linger=yes; local PostgreSQL and Qdrant running, model and database health HTTP 200. FastAPI on loopback 8003 returned HTTP 200, with EN/FR supported and benchmark mode disabled. Existing data and models were reused; no Z4 database restore or model reinstall was needed. FastAPI is still a terminal-managed process, not a persistent service.
- **Functional local gateway tests:** ASK English, Article 4, evidence selected (1 source), generated explanation (5 points), 101.8 s; ASK French evidence-only, 1 source, 60.06 s. French ASSESS synthetic deterministic stock-management case: manual intake 0.02 s, reviewed report 0.6 s, report language FR, zero obligations/missing facts for the reported out-of-scope case. These are functional smoke tests, not independent legal accuracy or automatic extraction acceptance.
- **850 gateway and controlled public access:** persistent user service on loopback 8780; Tailscale Funnel HTTPS to that gateway only. A temporary restricted mode was used to verify anonymous HTTP 401 and the gateway's IP-key consistency for three requests with/without fabricated forwarded-address headers, as reported by owner. Test password and test drop-in removed; persistent open-mode origin/IP-limit drop-in installed. Public policy: anonymous mode, 65 ASK and 13 automatic ASSESS requests per 24 h, one model slot and five waiting, verified-address limits enabled, document intake disabled for the CPU recovery profile. ASK/ASSESS pages HTTP 200 and internal health/docs/secret paths HTTP 404. Observed one transient 502 during gateway restart, then reachable. No direct forwarding of the internal API or database ports.
- **Published facade:** main commit `2134e6f75dfcfbc50e8e74c58e96b9e6fdc4f8f4` changed exactly three occurrences of the previous public backend hostname in index.html to the validated 850 endpoint; all other content was verified unchanged. Independent external browser confirmed live homepage “Application reachable”, links to 850, both ASK/ASSESS pages with EN/FR selectors and public document upload disabled. Public UI reachability and local functional tests are distinct from an external completed AI request.
- **Outstanding:** supervise the existing FastAPI configuration persistently before planned logout/reboot; validate controlled restart, public completed ASK/ASSESS including automatic extraction and FR generation, actual resource/latency under load, full DB restore and remaining private files. The 850 must remain powered and connected until an authorised alternative is available. Machine GM remains prospective, with VM/GPU allocation and network policy awaiting owner approval; no GM deployment performed. Automatic multi-host routing/failover is not yet implemented. Synchronise the temporary public endpoint in future reviewed frontend releases to avoid restoring an obsolete Z4 route.
