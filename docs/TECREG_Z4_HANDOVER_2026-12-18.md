# TECREG — Z4 handover checkpoint, 18 December 2026

**Status: inventory performed; retirement acceptance pending.** This is a dated recovery checkpoint, not a declaration that all local assets have been transferred. The Z4 may continue operating only with the institution's authorisation. It must not be a unique dependency or the only location of valuable work.

## Verified audit (owner terminal outputs)

- Z4 development HEAD `810c61b`; remote development branch reached `11a7f00` (final presentation, 18 December). No local branch commits absent from fetched remote refs, no modified tracked files, no staged changes, no stashes, one working tree.
- The untracked copies of `TECREG_2026-12-15_CHECKPOINT.md` and `TECREG_SYSTEMD_MANUAL.md` were confirmed byte-identical to their remote `docs/` copies using Git blob hashes.
- The earlier French ASK prototype was archived on the development branch in `scripts/maintenance/2026-12-15/tecReg_ASK_FR_v2.py`, commit `57f1687c`, from the reviewed Library copy. Remote content readback matched. Compare the Z4 local untracked original's Git blob to the archived blob `0d0ae1f5ebeabfb040600323cf350d255f2ffef7` before marking the original as duplicate. Historical prototype only, not the current production backend.
- Previous presentation material and closeout helper are historical; the final presentation and both operations documents are already versioned. Do not copy private research materials into this public repository.
- Five Z4 user services are active/running and enabled; `Linger=yes`; AC idle sleep setting `nothing`; local gateway `/availability` returned `reachable`. SSH and Tailscale services running. No restart, shutdown, sleep-setting change or deletion performed. These checks do not prove external public-backend access or recovery after a reboot.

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
