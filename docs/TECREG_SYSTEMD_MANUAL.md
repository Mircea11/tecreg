# TECREG operations manual
## Linux service supervision, deployment and recovery
**Study edition — 15 December 2026 | Z4 GPU profile**

This manual records the deployment used on 15 December and explains the concepts for later study. It assumes the existing `~/TecReg` repository, existing models, databases and virtual environments. It is not a request to reinstall anything. See `TECREG_2026-12-15_CHECKPOINT.md` for verified results and unfinished tests.

## 1. Why the deployment changed

A screen lock protects an existing desktop session; logout ends it; reboot stops the operating system and starts it again. Processes started in a normal terminal may be terminated when the terminal/session ends. A folder, Bash, Python or VS Code does not by itself determine process persistence. VS Code is a development interface; Bash is a shell; systemd supervises processes. The integrated VS Code terminal can run the same shell commands as an ordinary terminal. A direct executable path to a Python virtual environment selects that environment without `source .venv/bin/activate`.

The 15 December logout stopped three terminal-launched services, but public services launched with `systemd-run --user` survived. They were transient units, so they would not automatically return after reboot. We converted all five to persistent user service definitions and enabled them. The Z4 already has lingering enabled, so its user systemd manager can run without an interactive login. This is not a guarantee against power loss, administrative shutdown, or every possible system failure.

```text
Ubuntu system manager (PID 1)
  |-- Docker -> PostgreSQL, Qdrant
  |-- tailscaled, ssh
  `-- user manager (systemd --user; Linger=yes)
       |-- BGE-M3 :8001
       |-- Qwen :8081
       |-- Development API :8002 (benchmark enabled)
       |-- Public API :8003 (benchmark disabled)
       `-- Gateway :8780 -> Public API
GNOME / VS Code / terminal: development and administration,
not the lifecycle owner of these five services.
```

The static public website is separate from the backend. The gateway is bound to localhost; public Funnel is disabled as of this checkpoint. It can remain a running local service without public exposure. The existing network and database architecture is preserved.

## 2. Know the existing environments

| Path | Role |
|---|---|
| `~/TecReg/` | Shared source repository |
| `~/TecReg/.venv/` | Existing application Python 3.12 environment (uv-managed) |
| `~/TecReg/.env.tecreg` | Existing database connection setting; private, not tracked |
| `~/formation/formation/vLLM/vllm_server/.venv/` | Existing vLLM environment |
| `~/models/rag/embedder/bge-m3` | Existing embedding model |
| `~/llama.cpp/build/bin/llama-server` | Existing native inference server |
| `~/models/qwen3.5-9b/llama/Qwen3.5-9B-UD-Q4_K_XL.gguf` | Existing quantised model |
| `~/.config/systemd/user/tecreg-*.service` | Five persistent startup instructions, outside Git |
| `~/.local/state/tecreg/` | Local operational state, potentially private |

A `.venv` contains Python and libraries. An `.env` file contains configuration values. A `.service` file contains lifecycle instructions. Creating a service is not creating a new virtual environment. `VIRTUAL_ENV=not activated` in a shell is normal when systemd invokes the exact existing executable directly.

## 3. What the service definition means

| Directive | Meaning |
|---|---|
| `[Unit] Description` | Human-readable identification |
| `After=` | Startup ordering if both units are in the transaction; not readiness and not a requirement to start the other unit |
| `StartLimitIntervalSec=300`, `StartLimitBurst=3` | Limit repeated startup attempts within five minutes |
| `[Service] Type=exec` | systemd waits for program execution, not completion of model loading |
| `WorkingDirectory=%h/TecReg` | Set working directory; `%h` is user's home |
| `Environment=` | Non-secret runtime settings; environment values must not be blindly published |
| `ExecStartPre=` | Pre-start command must succeed before the main process starts |
| `ExecStart=` | Actual program and arguments; use explicit executable paths |
| `TimeoutStartSec=240` | Maximum startup time for API/gateway pre-checks and execution |
| `Restart=on-failure`, `RestartSec=15` | Retry failed process after 15 seconds, subject to start limits; a deliberate stop is not a failure |
| `[Install] WantedBy=default.target` | `enable` links unit into the normal user startup target |

`systemctl --user start` starts now; `enable` configures future startup. `daemon-reload` reloads definitions but does not normally restart existing services. `restart` interrupts the service and reloads application code when a new process starts. `enable --now` combines enable and start. `systemd-run --user` creates a transient unit, not a permanent file. `loginctl show-user "$USER" -p Linger` reports persistence configuration.

## 4. Actual deployment configuration (reference, not an installer)

The Z4 uses these model launch commands in its installed units. They are the known commands from the previous validated deployment, with no change in model or quantisation.

```bash
# BGE-M3: unit tecreg-bge-m3.service
~/formation/formation/vLLM/vllm_server/.venv/bin/vllm serve \
  ~/models/rag/embedder/bge-m3 \
  --runner pooling --served-model-name tecreg-bge-m3 \
  --host 127.0.0.1 --port 8001 \
  --gpu-memory-utilization 0.25 --max-model-len 8192

# Qwen: unit tecreg-qwen35.service
~/llama.cpp/build/bin/llama-server \
  -m ~/models/qwen3.5-9b/llama/Qwen3.5-9B-UD-Q4_K_XL.gguf \
  --alias tecreg-qwen35 --host 127.0.0.1 --port 8081 \
  -ngl 99 --jinja -c 8192 --parallel 1
```

In the actual service files, `%h` replaces `~`. Both inference units use `Type=exec`, `WorkingDirectory=%h/TecReg`, `Restart=on-failure`, `RestartSec=15`, `StartLimitIntervalSec=300`, `StartLimitBurst=3`, and `WantedBy=default.target`. Qwen also has `After=tecreg-bge-m3.service`. The ordering does not wait for BGE-M3's HTTP readiness. Startup GPU allocation with both models loading near the same time remains to be tested on reboot.

The development API uses the following settings. Public API uses the same observed settings except `TECREG_BENCHMARK_ENABLED=0`; it also disables Uvicorn access logging. Both source the existing `.env.tecreg` through Bash, preserving the database connection without copying its value.

```ini
Environment=TECREG_LLM_URL=http://127.0.0.1:8081
Environment=TECREG_LLM_MODEL=tecreg-qwen35
Environment=TECREG_QDRANT_URL=http://127.0.0.1:16333
Environment=TECREG_CONTEXT_LIMIT=8192
Environment=TECREG_SELECTOR_PROMPT_LIMIT=6000
Environment=TECREG_BENCHMARK_ENABLED=1
```

API startup command pattern (actual development unit, one line):

```ini
ExecStart=/bin/bash -c 'set -e; set -a; source ./.env.tecreg; set +a; exec .venv/bin/python -m uvicorn api:app --app-dir src --host 127.0.0.1 --port 8002'
```

The public API uses port 8003 and `--no-access-log`. `set -a` exports the sourced variables to the application; `exec` replaces Bash with the Python process. Both APIs have `After=tecreg-bge-m3.service tecreg-qwen35.service` and pre-start checks for BGE-M3 `/health`, Qwen `/health`, and Qdrant `/healthz`. Each pre-check uses `/usr/bin/curl -fsS --retry 30 --retry-connrefused --retry-delay 2 --max-time 3` followed by its local URL. These checks cover initial readiness, not ongoing failure detection or PostgreSQL readiness. The APIs use `TimeoutStartSec=240`.

Gateway launch command:

```ini
ExecStart=%h/TecReg/.venv/bin/python -m uvicorn public_gateway:app --app-dir src --host 127.0.0.1 --port 8780 --no-access-log --no-proxy-headers
```

The gateway waits for `http://127.0.0.1:8003/api/health` using the same pre-check pattern and is ordered after the public API. The actual gateway settings were transferred from the previously running process: `TECREG_ACCESS_MODE`, `TECREG_APP_ORIGINS`, `TECREG_PILOT_UPSTREAM`, `TECREG_PUBLIC_DOCUMENTS`, `TECREG_TRUST_PROXY_IP`. Their values are intentionally omitted here; recover from the local installed unit, not from guessed defaults. Do not dump private settings into Git or chat. This manual documents the deployment; it is not a complete portable configuration bundle.

## 5. Daily operating commands

Run this status block from the Z4 shell or authorised SSH. No service is restarted by it.

```bash
cd ~/TecReg
git status --short --branch
git log -1 --oneline
systemctl --user list-units 'tecreg-*' --all --no-pager
systemctl --user list-unit-files 'tecreg-*' --no-pager
loginctl show-user "$USER" -p Linger -p State
docker ps --filter name=tecreg
nvidia-smi
systemctl is-active tailscaled ssh docker
tailscale ip -4
tailscale funnel status
for endpoint in 8001/health 8081/health 16333/healthz \
  8002/api/health 8003/api/health 8780/availability; do
  echo "=== $endpoint ==="
  curl -fsS --max-time 5 "http://127.0.0.1:$endpoint" || echo FAILED
  echo
done
```

Expected: all five units active/running and enabled, model checks HTTP 200, Qdrant healthy, both APIs ready, gateway reachable, Funnel `No serve config`. Development benchmark true; public false. A successful health response is not evidence that a regulatory answer is accurate or that all dependencies are functioning. Check actual functionality separately.

| Task | Command |
|---|---|
| Inspect a service | `systemctl --user status tecreg-qwen35 --no-pager -l` |
| Read recent logs | `journalctl --user -u tecreg-qwen35 -n 50 --no-pager` |
| Follow logs | `journalctl --user -u tecreg-qwen35 -f` (Ctrl+C exits viewer only) |
| Restart development after code edit | `systemctl --user restart tecreg-api-dev` |
| Stop a service intentionally | `systemctl --user stop tecreg-qwen35` |
| Start a service | `systemctl --user start tecreg-qwen35` |
| Reload changed unit definitions | `systemctl --user daemon-reload` |
| Clear a diagnosed startup rate-limit failure | `systemctl --user reset-failed tecreg-qwen35` |
| Inspect local ports | `ss -lntp` |
| Check system updates | `apt list --upgradable 2>/dev/null \| cat` |

Restart only the affected service after diagnosing its failure. Do not launch a second model or API on an already occupied port. Changes to source files require restarting the corresponding API to load new code; do not restart the public API automatically after every experiment. Do not start a parallel GPU model without checking memory. The unrelated `spice-vdagent` unit warning is not a TECREG failure; the optional `orjson` warning does not require installation.

## 6. Functional and recovery tests (pending at checkpoint)

```bash
# ASK: exercise retrieval and generation, not merely HTTP health
curl -fsS --max-time 120 http://127.0.0.1:8003/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What obligations does Article 4 of the AI Act establish?","generate":true}' \
  | python3 -m json.tool

# Inspect ASSESS schema before constructing a real workflow request
curl -fsS --max-time 10 http://127.0.0.1:8003/api/assess/schema \
  -o /tmp/tecreg-assess-schema.json
python3 -m json.tool /tmp/tecreg-assess-schema.json | head -40
```

For ASK, inspect evidence, relevant legal citations and the generated explanation. ASSESS schema is only an interface test: run a known valid assessment using its existing API contract and check the actual report. No claim of semantic/legal accuracy follows from a smoke test.

Controlled reboot: confirm authorised access and physical recovery option, preserve the current Git and local private configuration, check all enabled units, then reboot only in an agreed maintenance window. After boot, run section 5 and both functional tests. Test that closing the terminal or locking the screen does not stop the services. A deliberate failure-restart or logout exercise must be planned with recovery access and no active users. Check user service logs with `journalctl --user -b -u UNIT`. If dependencies are late, inspect logs and adjust measured readiness timing rather than blindly restart everything. Docker uses `unless-stopped` for the two TECREG containers; do not change unrelated Helpdesk containers. No autoremove of CUDA packages without dependency review.

## 7. Private access and security

The Z4 private Tailscale address is known to the user; retrieve it with `tailscale ip -4`. From the 850, use `tailscale ping <Z4-tailnet-IP>` and `ssh bm@<Z4-tailnet-IP>`. If using a browser remotely later, an authorised SSH local tunnel to a localhost service is possible; it does not require Funnel. Do not run `tailscale down`. Funnel was disabled with `sudo tailscale funnel --bg --https=443 off`; verify `tailscale funnel status` remains `No serve config`. Enforce 850-only access through reviewed tailnet grants, retaining a recovery route; no such restriction was verified today. LAN access rules, SSH exposure and unrelated Docker port publishing are separate. Do not publish IP/MAC incident data, private configs, database credentials, tokens, raw telemetry or private case files. Do not add a remote access policy to an institutional machine without appropriate authorisation.

## 8. Later study plan (parked)

Use the actual TECREG deployment as the lab. For each topic, explain it, run the commands, predict output, then reproduce without assistance. Completion of today's guided execution is not evidence of independent mastery.

| Block | Study objective | Independent exercise |
|---|---|---|
| 1 — 45 min | Process lifecycle and sessions | Use `ps`, `loginctl`, `man ps`; distinguish parent, terminal and service cgroup |
| 2 — 45 min | Networking and HTTP | Explain localhost, private IP, MAC, multicast, ports; inspect own interfaces, `ss`, `curl` |
| 3 — 45 min | systemd service files | Explain each directive; distinguish start/enable; inspect a harmless test service |
| 4 — 45 min | Logs and readiness | Diagnose a test startup failure with `journalctl`; distinguish active versus ready |
| 5 — 45 min | Docker and data persistence | Explain container restart policies, volumes, data vs process lifetime |
| 6 — 45 min | Secure remote administration | Explain SSH, Tailscale vs Funnel, access policy, private config handling |
| 7 — 45 min | Resilience and reproducibility | Design and execute a supervised non-production recovery test; document evidence |

Useful installed documentation: `man systemd.service`, `man systemctl`, `man loginctl`, `man journalctl`, `man systemd-run`, `man ip`, `man ss`, `man curl`. `q` exits a manual/pager. Use VS Code for development and systemd for continuous service execution. The EliteBook CPU profile remains a separate hardware configuration using the same application, not a duplicate engine.
