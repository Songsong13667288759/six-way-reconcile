# AllWays Reconcile Board · T0 Data Insight

**Offline, audit-grade six-way reconciliation for any industry — packaged as a Claude Code plugin, a Gemini CLI extension, a WorkBuddy / CodeBuddy plugin and a plain MCP stdio server.**

[中文 README](README.md) · [Release v8.4.0](https://github.com/Songsong13667288759/six-way-reconcile/releases/tag/v8.4.0) · [Website](https://songsong13667288759.github.io/six-way-reconcile/)

> One local capability, zero network, zero credentials, zero telemetry. Everything runs on Python 3 standard library.

---

## See it run — 30-second English demo

Published sample outputs (synthetic finance fixture, no real data):

- **Panoramic insight board** → <https://songsong13667288759.github.io/six-way-reconcile/demo-insight-en.html>
- **Six-way dashboard** → <https://songsong13667288759.github.io/six-way-reconcile/demo-dashboard-en.html>

Reproduce locally on the bundled fixture (`examples/quickstart-finance/`):

```bash
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py examples/quickstart-finance --locale en
# SIX-CHECK v8.4.0 [finance] All six dimensions reconciled PASS 6 WARN 0 FAIL 0 in 0.02 s
python3 skills/six-way-reconcile-dashboard/scripts/render_insight.py examples/quickstart-finance --locale en --out insight_board_en.html
```

The fixture ships with its six-dimension evidence (realtime snapshot, entity index, synced assets with magic headers, layered inventory, full manifest, ownership document), a 2-event SHA-256 audit chain, both English boards and four fault-injection expectations — see [`examples/README.md`](examples/README.md).

---

## What v8.4.0 adds — LLM / Token statistics naming + four six-ledger groups

**Naming upgrade**: every T0 ledger display name follows mainstream LLM-vendor Token statistics (OpenAI, Anthropic, Gemini, DeepSeek usage fields) and the DSH-ecosystem stats panels (Billion Context, DSH context, Better Sidebar, DSH market: Token stats, Latency stats, Invocation stats, Cost stats). Legacy keys remain aliases and output file names do not change.

| Upgrade | Before → After | Detail |
|---|---|---|
| **Six T0 data-insight ledgers** | 事件账 → **Token 消耗账** `token_consumption` · 清分账 → **Token 清分账** `token_breakdown` · 结算账 → **费用结算账** `cost_settlement` · 头寸账 → **配额头寸账** `quota_position` · 凭证账 → **调用凭证账** `call_voucher` · 差异账 → **未归属差异账** `unattributed_variance` | `ledgers[]` gains `alias` / `aliases`; bank tie-out roles kept; report adds a `Key` column |
| **Token 构成六本账** (`token_mix`, Token stats) | — | `input_tokens` · `output_tokens` · `tool_tokens` · `cache_read_tokens` · `cache_write_tokens` · `unattributed` |
| **耗时六本账** (`latency`, Latency stats) | — | `model_wait` · `thinking_time` · `output_time` · `tool_args_time` · `tool_exec_time` · `other_overhead` |
| **调用六本账** (`invocation`, Invocation stats) | — | `sessions` · `turns` · `model_calls` · `tool_calls` · `skill_loads` · `command_runs` |
| **费用六本账** (`cost`, Cost stats) | — | `input_cost` · `output_cost` · `cache_read_cost` · `cache_write_cost` · `tool_cost` · `cost_variance` |
| **Groups in `t0_ledgers.json`** | pairs only → optional `groups` | Each group maps six slots to `pairs[].id`; per-group PASS/WARN/FAIL; missing slot → `other_group_incomplete` WARN; unknown group / slot / missing pair → FAIL; explanations downgrade group variances to WARN |
| **Sample & board** | — | `--init-sample` adds 8 usage ↔ bill sample files; sample declares 4 groups × 6 slots + orders ↔ receipts (25 rules, all PASS); insight board shows four group cards with slot chips and a group summary row |

**Roadmap — six foundations · eight reserves**: the six bundled function classes (① T0 clear / settle + six Token-named data-insight ledgers ② layered context ledger ③ reversible fold + context inspector ④ offline sidebar workbench ⑤ capability catalog + market feed ⑥ offline network-security audit) keep iterating in lock-step; two reserve classes are queued for v8.5+ — ⑦ variance root-cause attribution, ⑧ release-readiness & compliance evidence pack (not implemented yet, not claimed as available in this version).

---

## What v8.3.0 adds — T0 Clear, T0 Settle & six data-insight ledgers

**Underlying logic**: the bank / financial-institution accounting doctrine "daily clearing, monthly settlement, six-way tie-out" (日清月结六相符), upgraded to **T0 clear (T0清) · T0 settle (T0结) · six T0 data-insight ledgers · other data ledgers tied out** — also known as **T0 Data Insight**.

| Upgrade | Bank doctrine → T0 | Detail |
|---|---|---|
| **T0 clear** (`modules/t0_ledger.py`) | Daily clearing → T0 second-level clearing | Events keyed by `event_id`: an identical replay is applied once; conflicting payloads for one id reject the whole group; reversals must be same account, opposite direction, equal amount and single-use; deterministic clearing batch `T0C-YYYYMMDD-xxxxxxxx` |
| **T0 settle** | Monthly settlement → same-day settlement | Settlement lines tie out per account, or per clearing batch; `unsettled` / `settlement_excess` per scope; settlement dated after the clearing date is flagged `t0_late_settlement`; each line gets a hash-chained voucher `T0V-YYYYMMDD-0001-xxxxxxxx` (chain + total re-verified) |
| **Six T0 data-insight ledgers** | Six-way tie-out → six ledgers | Event ledger (账账·总账) · clearing ledger (账账·明细) · settlement ledger (账款) · position ledger (账实) · voucher ledger (账据) · variance ledger (账表); each carries PASS / WARN / FAIL and its tie-out statement |
| **Other data ledgers** | Internal vs external books | `t0_ledgers.json` declares any number of ledger pairs (orders ↔ receipts, stock ↔ shipments …) evaluated by `reconcile_rules`; variances join the variance ledger |
| **Evidence gating & privacy** | No invented PASS | Missing evidence yields WARN; `t0_explanations.*` turns blocking fails into explained notes; `--redact` masks accounts / ids; `--sample`, `--init-sample`, `--strict`, `--no-audit` |
| **Surfaces** | — | CLI `modules/t0_ledger.py`, MCP tool `t0_ledger` (11th tool), T0 section in `render_insight.py`, catalog capability `t0-ledger` (13 capabilities). Boundary: local record reconciliation only — no money moves, no platform API, no invented event stream |

---

## Install (pick one)

### Claude Code plugin

```text
/plugin marketplace add Songsong13667288759/six-way-reconcile
/plugin install allways-reconcile-board@allways-reconcile
```

Or from the terminal:

```bash
claude plugin marketplace add Songsong13667288759/six-way-reconcile
claude plugin install allways-reconcile-board@allways-reconcile
```

This registers one skill (`six-way-reconcile-dashboard`) and one MCP stdio server (`reconcile`, 11 tools).

### Gemini CLI extension

```bash
gemini extensions install https://github.com/Songsong13667288759/six-way-reconcile
```

The extension exposes the `reconcile` MCP server and loads `GEMINI.md` as context.

### WorkBuddy / CodeBuddy

```text
/plugin marketplace add https://github.com/Songsong13667288759/six-way-reconcile
/plugin install six-way-reconcile@allways-reconcile
```

### Any MCP-capable client

Clone this repository, then add to your MCP client configuration (replace `/path/to/six-way-reconcile` with the clone path):

```json
{
  "mcpServers": {
    "reconcile": {
      "command": "python3",
      "args": ["/path/to/six-way-reconcile/mcp/server.py"]
    }
  }
}
```

No API key, no account, no outbound connection is needed or used.

---

## Eleven MCP tools

| Tool | What it does |
|---|---|
| `six_way_reconcile` | Runs the six-dimension reconciliation over a workspace and writes `_six_check_summary.json` + audit event |
| `render_dashboard` | Builds a self-contained HTML board from the latest check (`zh` / `en` / bilingual) |
| `verify_audit_chain` | Recomputes the SHA-256 audit chain (`六相符_审计日志.jsonl`) event by event |
| `list_industry_profiles` | Lists industry profiles and their maturity (`verified` / `tested` / `configured`) |
| `context_ledger` | Layered context ledger with exact originals kept for provenance |
| `context_fold` | Reversible extractive folding — `fold / refold / unfold / search / status` |
| `inspect_context` | Context composition and trend inspector (`track` / `trend`) |
| `render_workbench` | Offline sidebar workbench HTML (7 tabs, dark mode, command palette, copy-only) |
| `security_audit` | Offline source baseline + masked workspace scan for secrets and personal data |
| `t0_ledger` | T0 clear / T0 settle, six Token-named data-insight ledgers, and four six-slot groups (token_mix / latency / invocation / cost) plus other ledger pairs (`--sample` runs a built-in synthetic fixture) |
| `capability_catalog` | Search the bundled 13-capability catalog and market feed |

---

## What it actually does

- **Six-dimension cross-verification**: account linkage, entity index, physical assets, manifests & reports, caliber layering, content & ownership — mapped onto four ledgers (entitlement / business object / asset / compliance) and four layers (real-time clear → reconcile → real-time settle → evidence).
- **Evidence-gated verdicts**: missing inventory, manifest or ownership evidence yields `WARN` ("cannot confirm"), never a fabricated `PASS`. Empty workspace = 0 PASS / 6 WARN / 0 FAIL.
- **Industry-neutral core**: 360-line adapter via `profiles/industries.json`. Music is the first verified category, not a prerequisite. Status ladder: `configured` → `tested` → `verified`; only `music` is `verified`, nine industries are fixture-`tested`.
- **Real-world ledger formats**: CSV / JSON / XLSX (stdlib reader) / OFD / XML / EML and more, 20 file types, 14 magic-header families, zero-byte files fail.
- **Declarative tie-out rules**: amount and date-limit rules with tolerance, business-day calculation, variance CSV.
- **Audit chain**: every check appends a chained SHA-256 event; `verify_audit_chain` detects tampering, and the dashboard shows pass/warn/fail trend, activity heatmap and security posture.
- **Security audit** (`modules/netsec_guard.py`): AST baseline of bundled scripts (0 network imports, 0 dynamic code execution, `subprocess` only in a disclosed allowlist), plus a bounded workspace scan for private keys, cloud/API tokens, JWTs, password assignments, resident IDs, bank cards, phones, e-mails and key files. Every hit is masked (`••••[length]`) — raw values never leave the file, never printed, never stored. Risk levels `high` / `medium` / `low`. It is a hygiene checklist — **not** a penetration test, legal advice or a compliance certificate.
- **Shareable by default**: `--redact` hashes identifiers across Markdown / CSV / JSON / stdout; `--sample` marks demo output.
- **T0 clear / settle ledgers (v8.4.0)**: `modules/t0_ledger.py` clears events idempotently, settles same-day with hash-chained vouchers and ties out six Token-named data-insight ledgers plus four six-ledger groups; `render_insight.py` renders the T0 section.
- **Panoramic insight board (v8.2.0, "Aurora Glass")**: `render_insight.py` fuses summary, audit events, context history, T0 ledgers and catalog into one offline HTML — animated SVG health gauge with grade, six ring meters, verdict trend chart, 26-week activity heat-map, full check registry, security posture scale, footprint tiles and ranked advice; dark theme by default with a persistent light theme, zero external assets.

---

## Verify it offline

```bash
python3 modules/catalog.py check
python3 modules/t0_ledger.py <workspace> --init-sample --sample   # T0 clear + T0 settle + six Token-named ledgers + four six-ledger groups
python3 modules/netsec_guard.py                                  # expect risk=low on source baseline
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py <workspace> --security-report
python3 skills/six-way-reconcile-dashboard/scripts/render_insight.py <workspace>
python3 mcp/server.py                                            # stdio JSON-RPC, send initialize + tools/list
```

---

## Honest boundaries

- **Release status**: this repository is a public, directly installable plugin source (Claude Code, Gemini CLI, WorkBuddy / CodeBuddy, generic MCP). It is **not** listed in the Anthropic, OpenAI, Google or Amazon official marketplaces; per-vendor packages are built and marked `distribution-package-ready` with `submitted: false`, `listed: false`. No endorsement by any vendor is claimed.
- **Not a hosted service**: nothing is uploaded, synced or persisted remotely; there is no telemetry and no analytics.
- **Scope**: reconciliation control tooling, not an accounting opinion, legal advice or a compliance certification.
- **License**: MIT.
