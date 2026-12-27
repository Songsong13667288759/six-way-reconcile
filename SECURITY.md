# Security Policy

## Scope

AllWays Reconcile Board (`six-way-reconcile`) is a local reconciliation and
dashboard plugin. It ships no CLI installer, no credentials, tokens or
certificates, and makes no network calls. It includes an optional zero-auth
MCP stdio server (`mcp/server.py`) that is inert unless wired by a manifest
(the Global edition's `mcp.json`); the base and Domestic editions run skill-only
with zero local-process connectors.

## Security properties

| Property | Implementation |
|---|---|
| Least privilege | Only reads files inside the explicitly selected workspace; writes only the declared report/audit outputs (CSV, Markdown, JSON, HTML, audit log, optional baseline, optional variance CSV, `.allways_ctx/` store). |
| No credential handling | No API keys, OAuth tokens, headers, or secrets in the package; the MCP server requires no authorization. |
| Data minimization | Does not read chat history, model memory, conversation transcripts, or unrelated personal data. |
| No dynamic code execution | Pure Python standard library; no `eval`, `exec`, `os.system`/`popen`, or remote downloads. `six_check.py` spawns no process. Three bundled files use `subprocess` and are disclosed in `modules/netsec_guard.py`'s allowlist: the optional `mcp/server.py` (launches bundled scripts with a fixed argv list and `shell=False`, validating tool arguments first), `modules/workbench.py` (read-only `git -C <workspace>` queries with fixed argv) and `scripts/run_checks.py` (CI gate running the bundled tests/builds). `netsec_guard.py` fails medium if any other runtime script imports `subprocess`. |
| Path boundedness | All outputs are resolved against the workspace root; symlinks escaping the root are ignored. MCP `output` accepts a plain filename only. |
| Stdout hygiene | The MCP server writes JSON-RPC frames only to stdout; diagnostics go to stderr; unexpected exceptions are reported as short error results, never stack traces. |
| Deterministic checks | Light mode checks file size and magic headers; `--deep` optionally computes SHA-256. |
| Tamper-evident audit | Each check appends a chained SHA-256 event to `六相符_审计日志.jsonl`; `verify_audit.py` verifies the chain offline. |
| Graceful failure | Missing snapshots produce WARN rather than fabricated PASS; no raw tracebacks in normal use; rule, XLSX and magic-header errors are reported per row/rule. |
| Offline security self-audit | `modules/netsec_guard.py` AST-scans bundled scripts (network imports, dynamic execution, subprocess allowlist, credential literals, sensitive filenames) and runs a bounded masked workspace scan for private keys, cloud/API tokens, JWTs, password assignments, resident IDs, bank cards, mobile numbers, e-mails and `.env`/key names. Findings keep only type, file, line and `••••[length]`; raw values are never printed, written or stored. It is a hygiene checklist — not a penetration test, legal advice or a compliance certificate. |
| Shareable outputs (`--redact`) | Masks every entity key, account nickname and variance key with `••<8 hex>` SHA-256 prefix tokens across Markdown, CSV, JSON, variance CSV and stdout. This is masking, not a guarantee of irreversible anonymisation — review outputs before sharing. `--sample` marks outputs as sample data. |

## Tool side-effect contract

All CLI operations and all thirteen MCP tools are documented in
`skills/six-way-reconcile-dashboard/references/tool-contract.md`, including MCP
annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`).
No hidden side effects, no external transmission, idempotent on retry. The fold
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
