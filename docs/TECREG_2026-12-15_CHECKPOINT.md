# TECREG — operational checkpoint, 15 December 2026

**Baseline:** branch `assess-progressive-20261209`, commit `448fe13` (local and remote-tracking HEAD verified before maintenance). Workstation: Z4, Ubuntu 26.04.1 LTS. Companion: EliteBook 850 CPU deployment, unchanged. This record covers Z4 operations, not the separate presentation or research work.

## Incident and maintenance

- 12:37:22 CET: GNOME graphical session ended unexpectedly; OS did not reboot. The initiating cause remains undetermined. Terminal-launched BGE-M3, Qwen and development API stopped. Docker databases, Tailscale, transient public API and gateway survived.
- Checked kernel/session logs, memory/GPU indicators, gateway telemetry, SSH logs and GNOME settings. No supporting evidence of intrusion, OOM or GPU failure was found in the records examined. The VS Code refresh began at 12:37:26.606, after SessionOver. Historical IGMP traffic was consistent with routine multicast management; device identity and logout initiator remain unknown. No causal link established.
- Reviewed and applied 53 package updates (including GNOME, Docker/containerd, NVIDIA Container Toolkit and Tailscale). No removals in the simulation. Afterwards, no outstanding APT updates or dpkg audit errors were reported. Driver 595.112.07 remained operational; firmware and Snap checks showed no updates. No autoremove, model downloads, database reconstruction or Python environment replacement.
- Public Funnel disabled; `tailscale funnel status` returned `No serve config`. Tailscale upgraded to 1.106.6, remains active and enabled; SSH and Docker active/enabled. AC idle sleep setting `nothing`. Private access from the offline 850 was not tested.
- A reboot was requested by libc6/D-Bus. Deferred until remote access and functional operation are validated and a controlled reboot can be attended or authorised.

## Deployment changes and evidence

All five application services now use persistent systemd user unit files in `~/.config/systemd/user/`, enabled under `default.target`. `Linger=yes` was already set; no administrative policy change was required. Existing Python environments and `.env.tecreg` were reused. The database setting in the existing file matched the old public API runtime. Six other public API settings and five gateway settings were transferred from the live processes into their corresponding unit files. No credentials or private runtime values are published here.

| Component | Port (loopback) | Status at closeout | Startup mechanism |
|---|---:|---|---|
| PostgreSQL | 55432 | Running (observed) | Docker unless-stopped |
| Qdrant | 16333 | Health passed | Docker unless-stopped |
| BGE-M3 | 8001 | HTTP 200 | tecreg-bge-m3.service, enabled |
| Qwen 3.5 | 8081 | HTTP 200 | tecreg-qwen35.service, enabled |
| Development API | 8002 | ready; benchmark=true | tecreg-api-dev.service, enabled |
| Public API | 8003 | ready; benchmark=false | tecreg-public-api.service, enabled |
| Gateway | 8780 | reachable | tecreg-public-gateway.service, enabled |
| Tailscale | — | active, enabled | System service |
| Public Funnel | 443 | Disabled | No serve config |

BGE-M3 started at 16:07:28 and completed startup at 16:08:00. Qwen started at 16:08:43 and reported model loaded at 16:08:45. GPU snapshot at 16:09:17: 9,100/24,467 MiB total, BGE-M3 1,774 MiB, Qwen 5,812 MiB, 41°C. Development API startup completed 16:10:05. Public gateway waited for the public API readiness endpoint and started at 16:12:33. Initial immediate gateway check raced startup; subsequent health check passed without restarting. All five units subsequently listed active/running and enabled. Both API health responses reported matching hashes for api.py, grounded_answer.py, legal_query_retrieval.py and experiment_store.py; public benchmark disabled as intended.

## Not yet verified

- Actual ASK generation and ASSESS workflow through the restored API, beyond readiness checks.
- Full reboot recovery and failure-restart behaviour; new deployment has not yet been subjected to an intentional logout test. Existing transient units survived the actual logout.
- End-to-end SSH/private access from the 850; tailnet policy restricted to only that machine is not yet implemented. Public Funnel disabled does not remove other LAN exposures; SSH and unrelated Helpdesk Docker ports need separate authorised review.
- Deployment transfer to the 850; no changes made to CPU deployment. Unit files are local machine configuration; preserve securely before workstation handover. This Git record is documentation, not a backup of secret settings.

## Resume: 16 December (first unfinished step)

1. On Z4 or authorised SSH, run the status block in `TECREG_SYSTEMD_MANUAL.md`. Do not repeat completed updates or reinstall services if healthy.
2. Perform the local public API ASK smoke test, then inspect the assessment schema and run one validated end-to-end ASSESS case using the existing request format. Record actual results, not just HTTP status.
3. Test SSH from 850. Keep Funnel off; inspect existing tailnet policy before restricting to 850. Do not remove working access until verified.
4. Review boot readiness (model loading, Docker/database availability, retry limits), arrange controlled reboot with recovery access, then rerun the status and functional tests. Keep no-public-access configuration until explicitly authorised to reopen.
5. Save non-secret deployment templates/documentation and private configuration securely; finish portable recovery and the Friday presentation. Do not copy Z4 GPU paths blindly to the 850.

**End-of-day state:** system maintenance and supervised service installation completed; functional/reboot validation pending. Keep Z4 powered on and lock with Super+L, not logout or reboot. Git documentation should be committed and pushed explicitly; success must be confirmed by actual Git output.
