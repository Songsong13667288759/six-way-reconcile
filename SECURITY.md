# Security Policy

## Scope

AllWays Reconcile Board (`six-way-reconcile`) is a local reconciliation and
dashboard plugin. It ships no CLI installer, no credentials, tokens or
certificates, and makes no network calls at rest. The single opt-in network
path is the user-initiated self-updater (`modules/updater.py`, added in the
v8.6.3 and hardened in v8.7.0): it runs only when the user clicks the
one-click update control in a generated board or explicitly passes
`--check-update`, `--update`, `--rollback-update` or `--update-bridge`; it
contacts a fixed HTTPS allowlist (npm registry metadata/tarball, GitHub
Releases metadata/assets on port 443 only), verifies sha256 / sha512 / sha1
before any file is written, and is disclosed by `modules/netsec_guard.py` as
the one reviewed network exception (`reviewedNetworkImports`). It includes an optional zero-auth
MCP stdio server (`mcp/server.py`) that is inert unless wired by a manifest
(the Global edition's `mcp.json`); the base and Domestic editions run skill-only
with zero local-process connectors.

## Security properties

| Property | Implementation |
|---|---|
| Least privilege | Only reads files inside the explicitly selected workspace; writes only the declared report/audit outputs (CSV, Markdown, JSON, HTML, audit log, optional baseline, optional variance CSV, `.allways_ctx/` store). |
| No credential handling | No API keys, OAuth tokens, headers, or secrets in the package; the MCP server requires no authorization. |
| Data minimization | Does not read chat history, model memory, conversation transcripts, or unrelated personal data. |
| No dynamic code execution | Pure Python standard library; no `eval`, `exec`, `os.system`/`popen`, or remote downloads. `six_check.py` spawns no process. Four bundled files use `subprocess` and are disclosed in `modules/netsec_guard.py`'s allowlist: the optional `mcp/server.py` (launches bundled scripts with a fixed argv list and `shell=False`, validating tool arguments first), `modules/workbench.py` (read-only `git -C <workspace>` queries with fixed argv), `scripts/run_checks.py` (CI gate running the bundled tests/builds) and `modules/updater.py` (post-swap smoke check `python3 six_check.py --help` with a fixed argv list, `shell=False` and a 6 s timeout). `netsec_guard.py` fails medium if any other runtime script imports `subprocess`. |
| Path boundedness | All outputs are resolved against the workspace root; symlinks escaping the root are ignored. MCP `output` accepts a plain filename only. |
| Stdout hygiene | The MCP server writes JSON-RPC frames only to stdout; diagnostics go to stderr; unexpected exceptions are reported as short error results, never stack traces. |
| Deterministic checks | Light mode checks file size and magic headers; `--deep` optionally computes SHA-256. |
| Tamper-evident audit | Each check appends a chained SHA-256 event to `六相符_审计日志.jsonl`; `verify_audit.py` verifies the chain offline. |
| Graceful failure | Missing snapshots produce WARN rather than fabricated PASS; no raw tracebacks in normal use; rule, XLSX and magic-header errors are reported per row/rule. |
| Offline security self-audit | `modules/netsec_guard.py` AST-scans bundled scripts (network imports, dynamic execution, subprocess allowlist, credential literals, sensitive filenames) and runs a bounded masked workspace scan for private keys, cloud/API tokens, JWTs, password assignments, resident IDs, bank cards, mobile numbers, e-mails and `.env`/key names. Findings keep only type, file, line and `••••[length]`; raw values are never printed, written or stored. It is a hygiene checklist — not a penetration test, legal advice or a compliance certificate. |
| Opt-in self-update (v8.7.0) | `modules/updater.py` never runs automatically and never polls. The install channel and edition are detected first: zip installs update from GitHub Releases only (`+cn` accepts only `..._CN.zip` / `..._国内版.zip`, `+global` only `..._global.zip`); npm installs update from the npm registry only; cross-edition payloads and `plugin.json` / `features.json` version drift (`corrupted`) are refused. Downloaded archives are digest-checked before extraction; extraction strips the single top folder, rejects `..` and absolute paths, skips symlinks, and caps files (6000), single member (40 MB) and total size (300 MB); only shipped plugin files are overlaid (obsolete manifest files are pruned) and the staged tree must pass the candidate's own `feature_gate.py check_package` (distribution profiles in `packageProfiles`) before a per-install backup is written. The swap is journaled across the two renames, followed by a post-swap validation (version, edition, required files, gate, `six_check.py --help` smoke test); failure restores the previous tree automatically and an interrupted swap is recovered on the next run. A cross-process lock prevents overlapping updates. The local update bridge binds `127.0.0.1` only (ports 47653–47662), validates `Host`, an exact same-origin `Origin` (`http://127.0.0.1:<port>` / `http://localhost:<port>`; `Origin: null` and foreign origins get 403), a per-session token (`X-AllWays-Token` or JSON `token`, constant-time compare, 401 otherwise), `X-AllWays-Update: 1` and `Content-Type: application/json`, rejects bodies over 4096 bytes, accepts only `update` / `rollback` / `check` / `status`, echoes CORS only for the matching origin and allows one operation at a time (409 otherwise). No credentials, no cookies, no telemetry; User-Agent is `allways-updater/<version>`. |
| Shareable outputs (`--redact`) | Masks every entity key, account nickname and variance key with `••<8 hex>` SHA-256 prefix tokens across Markdown, CSV, JSON, variance CSV and stdout. This is masking, not a guarantee of irreversible anonymisation — review outputs before sharing. `--sample` marks outputs as sample data. |

## Tool side-effect contract

All CLI operations and all thirteen MCP tools are documented in
`skills/six-way-reconcile-dashboard/references/tool-contract.md`, including MCP
annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`).
No hidden side effects, no external transmission, idempotent on retry. The only
exception is the explicit self-update flags (`--check-update` reads public
release metadata; `--update` also downloads the published package and replaces
the plugin directory after checksum verification and a backup; `--update-bridge`
only listens on loopback). MCP tools never trigger the updater. The fold
store and history file live inside the caller's workspace under `.allways_ctx/`;
a tampered original blob is detected by SHA-256 and rejected (exit code 3).
Declarative rule files (`--rules`, `reconcile_rules.json`, `*勾稽规则*.json`) are
workspace-relative data only — they contain no code and are never executed.

## Local-process connector note

The Global edition declares one stdio MCP server (`reconcile` → `python3 mcp/server.py`).
Marketplace validators flag any local-process connector for stricter manual
review; this is expected and disclosed rather than hidden.

## Vulnerability disclosure

Please report suspected vulnerabilities privately to the package author through
the marketplace support channel rather than opening a public issue. Include:

1. Plugin version and platform.
2. Reproduction steps with synthetic data only (do not include real user data).
3. Expected vs. observed behavior and impact.

We will acknowledge reports and provide a remediation timeline before public
disclosure. Security updates are released as SemVer patch or minor versions with
an entry in `CHANGELOG.md`.

## Supported versions

| Version | Supported |
|---|---|
| 8.0.x | Yes |
| 7.0.x | Security fixes only |
| 6.0.x, 5.0.x, 4.0.x | Legacy, unsupported |
| 2.0.x | Legacy, unsupported |
| 1.0.x | Legacy, unsupported |
