# Optional MCP Surface — `mcp/server.py`

Read-only-on-source MCP stdio server for AllWays Reconcile Board. It ships in
every edition, but is **wired up only in the Global edition** via `mcp.json` +
`extensions["ai.workbuddy"].connectors[]`. The Domestic (CN) edition runs
skill-only with zero local-process connectors.

## Run manually

```bash
python3 mcp/server.py
```

The process speaks JSON-RPC 2.0 over stdin/stdout with newline-delimited JSON
(MCP stdio transport, protocol revision `2025-06-18`). It needs only the Python
3 standard library, makes no network requests, and asks for no credentials.
Logs are written to stderr; stdout carries JSON-RPC frames only.

## Tools

| Tool | Source writes | Annotations | Purpose |
|---|---|---|---|
| `six_way_reconcile` | declared report/audit outputs inside the workspace (+ optional variance CSV) | `readOnlyHint=false`, `destructiveHint=false`, `idempotentHint=true`, `openWorldHint=false` | Run the six-dimension check; optional `save_baseline` / `compare_baseline`, `redact`, `sample`, `rules` |
| `render_dashboard` | `六相符_看板.html` inside the workspace | same as above | Render the self-contained HTML board |
| `verify_audit_chain` | none (strictly read-only) | `readOnlyHint=true` | Verify the chained SHA-256 audit log offline |
| `list_industry_profiles` | none (strictly read-only) | `readOnlyHint=true` | List profiles with `entityKeyFields`, `entityKeyNames` and honest status on the ladder `configured → tested → verified` (+ `framework`) |
| `context_ledger` | `<output>.md` + `<output>.json` inside the workspace | write annotations | Extractive layered context ledger within a budget |
| `context_fold` | `.allways_ctx/` store inside the workspace; optional plain `output` file for `unfold` | write annotations | Reversible fold: `fold`, `refold`, `unfold`, `search`, `status` |
| `inspect_context` | `_ctx_snapshot.json` with `save_snapshot`; `.allways_ctx/ctx_history.json` with `track` | write annotations | Composition, pressure, duplicates, drift, tracked trend |
| `render_workbench` | plain `output` HTML inside the workspace | write annotations | Offline sidebar workbench (7 tabs, command palette) |
| `capability_catalog` | none (read-only) | `readOnlyHint=true` | List/search/info/check/export/feed of bundled capabilities |
| `security_audit` | optional `六相符_网络安全体检.md` with `report=true` | `readOnlyHint=false` | Offline network-security baseline + masked workspace scan for keys, tokens, passwords, IDs, bank cards, phones and e-mails; risk level and recommendations; raw values never emitted |
| `t0_ledger` | `T0清结_*` outputs inside the workspace; appends one chained audit event unless `no_audit=true` | write annotations | T0 Clear / T0 Settle + six Token-named data-insight ledgers + four six-ledger groups (`token_mix`, `latency`, `invocation`, `cost`) + other-ledger tie-out; evidence gating |
| `variance_attribution` | `<out>.md` + `<out>.json` inside the workspace | write annotations | Deterministic variance root-cause attribution (residuals stay explicit) + bounded OLS trend forecast with 90% interval; no trained ML |
| `release_readiness` | `<out>.md` + `<out>.json` (+ `<out>.zip` with `zip=true`) inside the workspace | write annotations | Nine-check package readiness audit and compliance evidence pack; missing checksum/test evidence is WARN, not a fabricated PASS; self-assessment only |

Thirteen tools in total: four core reconciliation tools, five context-suite tools,
`security_audit`, `t0_ledger`, `variance_attribution` and `release_readiness`.
Every tool validates its arguments first: `workspace` must be an existing
absolute directory; `output` must be a plain filename (no path separators);
`industry` and `locale` are restricted to known values; `rules` must be a workspace-relative path (absolute or `..` rejected); fold block ids must
match `f<n>-<8 hex>`; `target` lies in 0.05–0.95 and `window` is >= 100; `max_files`
is an integer between 50 and 1000. Child processes are
always the bundled scripts in this plugin, invoked with a fixed argv list and
`shell=False`.

## Feature profile (v8.6.2)

The MCP surface follows the feature gate (`modules/feature_gate.py` +
`modules/features.json`). With no profile the default preset `full` exposes all
thirteen tools (identical to 8.5.1). Set `ALLWAYS_FEATURES_PROFILE` to a preset
(`minimal` = 4 core tools, `standard` / `publisher` = 7 tools, `full`) or to a
profile JSON file, optionally point `ALLWAYS_FEATURES_WORKSPACE` at a workspace,
or drop `.allways_features.json` into the workspace passed to `tools/call`.
`tools/list` omits disabled tools; `tools/call` on a disabled tool returns
`isError` with a message. An invalid profile falls back to the full surface and
logs one warning to stderr.

```bash
ALLWAYS_FEATURES_PROFILE=minimal python3 mcp/server.py   # four core tools only
python3 modules/feature_gate.py resolve --preset standard --json
```

## Manual handshake check

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  | python3 mcp/server.py
```

## Boundaries

- No writes outside the workspace passed by the caller; no source file edits.
- No platform sync is implied: event-driven auto-persistence still requires
  platform P0 APIs that this server does not have and does not fake.
- The `bilingual` dashboard locale is intentionally not offered here; use
  `zh` or `en`.
