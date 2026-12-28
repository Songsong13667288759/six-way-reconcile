# Tool Side-Effect Contract

This document declares the behavior of every local operation exposed by the
skill, following the MCP `ToolAnnotations` vocabulary (`readOnlyHint`,
`destructiveHint`, `idempotentHint`, `openWorldHint`). Annotations are hints,
not enforcement; the scripts themselves enforce the bounds below.

## 1. `scripts/six_check.py <workspace> [--industry auto|universal|<key>] [--deep] [--strict] [--format md|csv|json] [--locale zh|en] [--save-baseline] [--compare-baseline] [--fail-on-drift] [--rules FILE] [--redact] [--sample] [--security-report] [--no-audit]`

| Attribute | Value |
|---|---|
| `readOnlyHint` | true for all source data; writes only the declared outputs in `<workspace>` (reports, audit log, optional baseline and `六相符_金额勾稽差异.csv`) |
| `destructiveHint` | false (never deletes or overwrites source files) |
| `idempotentHint` | true (re-running with unchanged inputs produces the same verdict; only timestamps and the audit chain advance) |
| `openWorldHint` | false (no network access, no external API, no subprocess) |
| Security block | every run adds `security` (`allways-netsec/1`: source AST baseline + bounded workspace scan, masked findings) and `security_report`; `--security-report` writes `六相符_网络安全体检.md` (self artifact, ignored by ghost checks); the audit event records `securityRisk` and `securityFindings` |

**Input**: one existing local directory path. Optional flags as above.
`--industry auto` (default) scores every profile: index `groups` (+5),
`industry` field (+3) and each matching `detect` glob (+1); the highest score
wins, a tie within 1 point marks `ambiguous: true` with the candidate list in
`detection` and in the D5 note. Zero score falls back to `universal`
(`method: "fallback"`). Explicit `--industry` records `method: "explicit"`.
Profiles load naming, composite entity-key fields/aliases, file-role globs,
asset cues and compliance cues from `profiles/industries.json`; unknown keys
fall back to `universal` without error. The selected industry, status and
`detection` block are written to `_six_check_summary.json` and the audit event.

**Evidence gating**: missing inventory / manifest / ownership evidence yields
WARN with an explicit "cannot confirm" note, an empty workspace yields P0 /
W6 / F0, and D6 passes only with a real ownership document (length > 200 chars,
at least 2 compliance cues) plus unique index paths. Reverse index checking
compares indexed paths against files on disk (ghosts fail D4). D2 compares
entity-key tuples in `entityKeyFields` order against manifest key columns
(`清单行N≠实体M`, duplicate keys fail). Multi-layer manifests without `A·` rows
are counted only when a layer column exists; otherwise all non-empty key rows
count. Any row repeating a table's own header is counted (`重复表头N` → D4
FAIL). `.xlsx` tables are read through `modules/xlsx_lite.py` (first worksheet,
cached values; formulas are not evaluated).

**Declarative rules**: `--rules FILE` (workspace-relative; absolute paths and
`..` rejected with exit 2) or auto-discovered `reconcile_rules.json` /
`*勾稽规则*.json`. Schema `allways-reconcile-rules/1`: `amount` (left/right file
glob, key field, `amount` or `qty` × `unit`, `tol`) and `date_limit` (start /
end, `maxDays`, optional `businessDays` excluding weekends only). Variances are
written to `六相符_金额勾稽差异.csv` (rule id, rule name, variance type, key,
left, right, difference, tolerance) and summarised under `reconciliation` in
the summary; data errors (missing columns, bad numbers/dates) are recorded per
rule as `error`, counted in `errorCount`, and fail D4 rather than crashing.

**Redaction & sample mode**: `--redact` replaces every entity key (entity
tuples, manifest keys, task ids, account nickname, variance keys/values, CSV
rows and stdout) with `••<8 hex>` tokens derived from SHA-256; this is a
masking token, not a reversible anonymiser. `--sample` adds a sample-data
banner to Markdown/JSON/stdout and flags `sample: true` in the summary and
audit event. Both flags are recorded in `redacted` / `sample` and in the audit
event input (`redact`, `sample`, `rules`).
**Outputs** (all inside `<workspace>`), by `--format`:

| File | `md` (default) | `csv` | `json` |
|---|---|---|---|
| `六相符_同步看板.md` | written | not written | not written |
| `六相符_逐项核对.csv` | written | written | not written |
| `_six_check_summary.json` | written | written | written |
| `六相符_审计日志.jsonl` | appended unless `--no-audit` | same | same |
| `_six_check_baseline.json` | only with `--save-baseline` | same | same |
| `六相符_金额勾稽差异.csv` | only when rules are present | same | same |

All three formats compute the same checks and the same exit code; `--format`
only selects which report files are written. `json` is intended for machine
consumption of `_six_check_summary.json` (rows, layers, profile, baseline).

**Baseline semantics**: every row carries a stable `id` (`D1.connection`,
`D2.entity_index`, `D3.asset_integrity`, `D4.reports`, `D5.scope_layers`,
`D6.ownership`). `--save-baseline` stores per-row `id` + status; a later
`--compare-baseline` run adds `baseline` to `_six_check_summary.json`
(`compared`, `keyed_by`, `new_fail`, `new_warn`, `resolved`, `drift_count`) and
a "Baseline drift" row to the Markdown result table. Drift matches on IDs, so
changing `--locale` between runs does not fabricate drift; legacy baselines
without IDs fall back to `(dimension, item)` matching. Comparing without a
baseline file degrades to a note, never a FAIL; `--strict` semantics are
unchanged. `--fail-on-drift` exits 1 when `drift_count > 0`.

**Profile fields consumed by the core** (`profiles/industries.json`):
`detect` (globs scored for `--industry auto`) and `groups` / `industry`
signals, `entityKeyFields` (ordered composite key fields; single source of
truth) with `entityKeyAliases` (field → alias list) and `entityKeyNames`
(derived from fields + aliases), `files` role globs (`inventory`, `manifest`,
`assetInventory`, `ownership`, `verify`, `syncReport`; top level first, then a
shallow walk, plus `*_sync` / `*同步目录*` folders), `layerLabels`, `ledgers` /
`ledgersEn`, `p0`–`p2` / `p0En`–`p2En`, `assetExamples`, `complianceCues`
(dimension 6) and `status` on the ladder `configured -> tested -> verified`
(plus `framework` for the universal fallback). `catalog check` enforces that
every `entityKeyFields` entry and every alias appears in `entityKeyNames` and
that `entityKeyAliases` keys equal `entityKeyFields`. `_six_check_summary.json`
mirrors the consumed fields under `profile`.

**Version**: all scripts read the plugin version from
`.codebuddy-plugin/plugin.json` and, when that manifest is absent (standalone
skill packages), fall back to `version.json` at the package root; nothing else
hard-codes it.

**Side effects**: writes/overwrites only the three derived report files and
appends to the audit log. No source file is modified. No data leaves the machine.

**Retry semantics**: safe to retry. Re-running never duplicates ledger entries
in the reports; the audit log intentionally gains a new chained event with a
new `event_id` and `seq`.

**Exit codes**: `0` when no FAIL (and no WARN under `--strict`, no drift under
`--fail-on-drift`); `1` when FAIL (or WARN under `--strict`, new drift under
`--fail-on-drift`, or rule variances/errors); `2` for invalid workspace path
or an invalid/escaping rules file.

## 2. `scripts/render_dashboard.py <workspace> [--locale zh|en|bilingual]`

| Attribute | Value |
|---|---|
| `readOnlyHint` | true for all source data; writes only `六相符_看板.html` |
| `destructiveHint` | false |
| `idempotentHint` | true |
| `openWorldHint` | false |

**Input**: `_six_check_summary.json` generated by step 1.
**Output**: self-contained HTML dashboard (no external fonts, scripts, or CDN),
showing the detected industry and profile status, ambiguity candidates, the
security posture (and a risk banner when medium/high), and redaction / sample
banners when those flags were used.

## 3. `scripts/verify_audit.py <workspace>`

| Attribute | Value |
|---|---|
| `readOnlyHint` | true (strictly read-only) |
| `destructiveHint` | false |
| `idempotentHint` | true |
| `openWorldHint` | false |

**Input**: `六相符_审计日志.jsonl`.
**Output**: exit `0` if the chained SHA-256 hash sequence is intact, exit `1`
if any event is missing, out of sequence, or tampered with.

## 4. MCP tools (`mcp/server.py`, Global edition wiring)

| MCP tool | Maps to | `readOnlyHint` | `destructiveHint` | `idempotentHint` | `openWorldHint` |
|---|---|---|---|---|---|
| `six_way_reconcile` | `six_check.py` | false (writes declared outputs only) | false | true | false |
| `render_dashboard` | `render_dashboard.py` | false (writes one HTML file) | false | true | false |
| `verify_audit_chain` | `verify_audit.py` | true | false | true | false |
| `list_industry_profiles` | reads `profiles/industries.json` | true | false | true | false |
| `context_ledger` | `modules/ctx_ledger.py` | false (named outputs only) | false | true | false |
| `context_fold` | `modules/ctx_fold.py` | false (`.allways_ctx/` store; optional plain `output` file for `unfold`) | false | true | false |
| `inspect_context` | `modules/ctx_inspect.py` | false (snapshot with `save_snapshot`, history with `track`) | false | true | false |
| `render_workbench` | `modules/workbench.py` | false (one HTML file) | false | true | false |
| `capability_catalog` | `modules/catalog.py` | true | false | true | false |
| `security_audit` | `modules/netsec_guard.py` | false (optional `六相符_网络安全体检.md` with `report=true`) | false | true | false |
| `t0_ledger` | `modules/t0_ledger.py` | false (declared `T0清结_*` outputs + one audit event) | false | true | false |
| `variance_attribution` | `modules/variance_attrib.py` | false (named `.md` / `.json` inside the workspace) | false | true | false |
| `release_readiness` | `modules/release_readiness.py` | false (named `.md` / `.json` / optional `.zip` inside the workspace) | false | true | false |

`six_way_reconcile` accepts `redact`, `sample` and `rules` (workspace-relative
path) in addition to the CLI flags; `list_industry_profiles` returns each
profile's `entityKeyFields`, `entityKeyNames`, `status` and `statusLadder`
with the rule that `tested` means fixture-tested only and never equals
`verified`.

Thirteen tools in total (four core + five context-suite tools + `security_audit` + `t0_ledger` + `variance_attribution` + `release_readiness`).
`t0_ledger` accepts `workspace`, optional workspace-relative `events` / `settlements` /
`balances` / `ledgers` / `explanations`, `locale` (`en`/`zh`), and booleans
`redact`, `sample`, `strict`, `init_sample`, `no_audit`; it returns `verdict`,
`pass` / `warn` / `fail`, `ledgers[6]`, `t0` (clear / settle / position / other)
and the variance list; exit code `2` maps to `isError`.
`variance_attribution` accepts `workspace`, optional workspace-relative
`variance`, `t0`, `series`, plain `out` prefix, `horizon` (1–12, default 3),
`locale`, and booleans `init_sample`, `sample`, `strict`; it returns `verdict`,
`attribution` (counts, rates — `null`/`N/A` when there are zero variance rows —
aggregated `causes`, per-row evidence; residuals
stay `attributed=false`), `forecast` (OLS trend with MAE/RMSE/MAPE, holdout
error, 90% interval or `available=false`), `t0Context` and `sources`.
`release_readiness` accepts `workspace` (output directory), plain `out` prefix,
`locale`, workspace-relative `checksums` / `tests` files and boolean `zip`; it
returns `verdict` (ready / conditional / blocked), 0–100 `score`, `grade`,
nine `checks`, `toolCount`, `capabilityCount`, `missingEvidence`, `outputs`;
missing checksum/test evidence is WARN, never PASS.
`security_audit` accepts `workspace`, optional `locale`, `report` (bool) and
`max_files` (50–1000, default 200); it returns masked findings only and the
risk level, never raw sensitive values. `context_fold`
accepts `action` = `fold` / `refold` / `unfold` / `search` / `status`; `blocks`
must match `f<n>-<8 hex>`; `target` is 0.05–0.95; `window` is an integer >= 100;
`output` is a plain filename; `inputs` / `visible` must resolve inside the
workspace. `inspect_context` accepts `track` and `trend` booleans.

**Input validation**: `workspace` must be an existing absolute directory;
`industry` is `auto`, `universal` or `[a-z0-9_-]{1,32}`; `locale` and `format` are
enumerations; `output` must be a plain filename (no separators); `inputs` and
`paths` must resolve inside the workspace (escaping paths are rejected before
any subprocess runs). Invalid input returns an `isError: true` result with a
short message, never a stack trace.

**Process model**: `mcp/server.py` launches only the bundled scripts via
`sys.executable` with a fixed argv list and `shell=False`; stdout carries
JSON-RPC frames only, diagnostics go to stderr. Transport: newline-delimited
JSON-RPC 2.0, protocol revision `2025-06-18`; `initialize`, `notifications/initialized`,
`ping`, `tools/list`, `tools/call` are handled; unknown methods return `-32601`.

**Retry semantics**: same as the underlying script. `six_way_reconcile` without
`no_audit` appends one audit event per call by design.

## 5. Capability modules (`modules/`, v8 suite)

| Command | `readOnlyHint` on sources | Writes | `idempotentHint` | `openWorldHint` |
|---|---|---|---|---|
| `ctx_ledger.py <inputs...> [--focus TERMS] [--merge PRIOR.json] --out BASE` | true | `BASE.md`, `BASE.json` (default `上下文账本.*`) | true | false |
| `ctx_fold.py fold\|refold\|unfold\|search\|status <workspace> ...` | true | `.allways_ctx/` store inside the workspace; optional `unfold --out FILE` | true | false |
| `ctx_inspect.py <workspace>` (+ `--budget` / `--preset`, `--format json`, `--out`, `--json`, `--save-snapshot`, `--compare`, `--track`, `--trend`) | true | only the named files / `_ctx_snapshot.json` / `.allways_ctx/ctx_history.json` (with `--track`) | true | false |
| `workbench.py <workspace> --out FILE` | true | one HTML file inside the workspace | true | false |
| `catalog.py list\|search\|facets\|recommend\|info\|check\|export\|feed` (+ `--surface`, `--format md`, `--edition`) | true | only the named `--out` file if given | true | false |
| `netsec_guard.py [workspace] [--json] [--report FILE] [--strict]` | true | optional workspace-relative Markdown report (validated, no escaping path) | true | false |
| `t0_ledger.py <workspace>` (+ `--events` / `--settlements` / `--balances` / `--ledgers` / `--explanations`, `--locale`, `--redact`, `--sample`, `--strict`, `--no-audit`, `--json`, `--init-sample`, `--only-init`) | true | `T0清结_六本账.json` / `.md`, six `T0清结_*账.csv`, `T0清结_结算明细.csv`, `T0清结_凭证.jsonl`, `T0清结_其他账本差异.csv`, optional sample inputs, one chained audit event (unless `--no-audit`) | true | false |
| `variance_attrib.py <workspace>` (+ `--variance FILE ...`, `--t0 FILE`, `--series FILE`, `--out PREFIX`, `--locale`, `--horizon`, `--init-sample`, `--sample`, `--strict`, `--json`) | true | `<out>.md`, `<out>.json`, optional sample variance/series inputs | true | false |
| `release_readiness.py [ROOT]` (+ `--out-dir`, `--out PREFIX`, `--locale`, `--checksums FILE`, `--tests FILE`, `--zip`, `--json`) | true | `<out>.md`, `<out>.json`, optional deterministic `<out>.zip` in `--out-dir` | true | false |

`netsec_guard.py` is offline: AST-parses bundled scripts (`modules/`, `mcp/`,
`skills/`) for network imports / dynamic execution / subprocess allowlist
(the opt-in self-updater `modules/updater.py` is the one reviewed network
exception, reported separately as `reviewedNetworkImports` / `networkAllowlist`)
(`mcp/server.py`, `modules/workbench.py`, `scripts/run_checks.py`), then scans
bounded workspace text files for keys, tokens, passwords, ID numbers, bank
cards, phones, e-mails and sensitive filenames; hits are masked as
`••••[length]` (raw values are never printed, written or stored). Exit 1 on
high risk, 1 on medium with `--strict`, 2 on bad arguments. It is a hygiene
checklist, not a penetration test, legal advice or a compliance certificate.

`variance_attrib.py` (schema `allways-variance-attribution/1`) attributes every
variance row to a deterministic cause (`duplicate_entry`, `missing_on_right`,
`missing_on_left`, `timing_or_deadline`, `rounding`, `unit_scale`,
`billing_classification`, `data_quality`, `rule_error`; `amount_mismatch` /
`unclassified` remain explicitly unattributed) with confidence and evidence
codes, aggregates by absolute variance, and forecasts the daily series by OLS
linear trend (MAE, RMSE, MAPE, residual std, one-step holdout error, 90%
prediction interval; fewer than 3 points yields no forecast). It is heuristic
attribution and statistical extrapolation, not proof of fraud or a guarantee.
With zero variance rows the rate fields are `null` and rendered as `N/A`
(never a vacuous 100%); `--init-sample` in text mode prints the exact rerun
command for the generated sample files.

`release_readiness.py` (schema `allways-release-readiness/1`) runs nine weighted
local checks (manifest, dual editions, catalog, MCP contract via local module
load, documentation & MIT license, offline source baseline, checksum
verification, test evidence, package hygiene) and writes a Markdown/JSON
evidence pack plus an optional deterministic ZIP with SHA-256 evidence index.
A standalone skill package (`version.json` + `SKILL.md`, no plugin manifest/MCP)
is detected as layout `skill`: `editions` → `skill_bundle` (required scripts,
modules, profiles, references), `mcp_contract` → `entrypoints` (static AST
contract, no exec/subprocess), and the report records `layout`. `SOURCE_DATE_EPOCH`
overrides the fixed ZIP timestamp (deterministic by default).
Verdict is `ready` only when every check passes with supplied checksum + test
evidence, `conditional` on WARN, `blocked` on FAIL; it is a self-assessment,
not a certification, legal opinion or marketplace approval.

`t0_ledger.py` implements the bank accounting doctrine 「日清月结」 upgraded to
T0: **T0清** (idempotent clearing keyed by `event_id`; identical replays are
applied once and counted as `duplicates`; conflicting payloads reject the whole
group; reversals must share account, opposite direction, equal amount and single
use; deterministic batch `T0C-YYYYMMDD-xxxxxxxx`), **T0结** (settlement tie-out per
account, or per clearing batch when every valid line carries `batch`; `unsettled`
/ `settlement_excess` variances; cross-day `t0_late_settlement` WARN; hash-chained
vouchers `T0V-...` whose chain and total are re-verified), the **six Token-named T0
data-insight ledgers** (Token 消耗账 `token_consumption` / Token 清分账 `token_breakdown` /
费用结算账 `cost_settlement` / 配额头寸账 `quota_position` / 调用凭证账 `call_voucher` /
未归属差异账 `unattributed_variance`, legacy keys `event / clear / settle / position /
voucher / variance` kept as aliases, mapped to 账账 / 账款 / 账实 / 账据 / 账表) and
**other data ledgers** declared in `t0_ledgers.json` (`allways-t0-ledgers/1`: `key` +
`amount` or `qty`×`unit` + `tol`, optional `groups` mapping each of `token_mix` /
`latency` / `invocation` / `cost` six-slot families to `pairs[].id`; missing slot is
`other_group_incomplete` WARN, unknown group / slot / missing pair are FAIL)
evaluated by `reconcile_rules`. All inputs are CSV / XLSX (events also
JSONL), auto-discovered in the workspace unless passed explicitly; outputs are
confined to the workspace; amounts use `Decimal` to the cent; raw inputs are never
modified. Missing settlement / balance / other-ledger evidence yields WARN, never
a fabricated PASS; `t0_explanations.*` maps a variance key to a reason and
downgrades blocking fails to explained notes. It is record reconciliation only:
no money moves, no platform API is called, no event stream is invented; the
voucher chain is tamper-evident, not a legal invoice. Exit codes: `0` ok, `1` FAIL
(or WARN under `--strict`), `2` bad workspace or path.

None of them spawns a shell; `workbench.py` runs `git -C <workspace>` with a
fixed read-only argv list (`rev-parse`, `branch`, `log`, `status`) and degrades
to "not a Git repository" on failure. `ctx_ledger.py` output is deterministic
(same inputs + budget + focus + merge → identical JSON); duplicate lines are
removed across all sources (first source in sorted path order wins) and counted
in `dropped.duplicates`. `--focus` only boosts the score of matching sentences
(never rewrites text). `--merge` carries up to 35% of the budget of kept lines
from a prior ledger (`carried: true` in output, summary under `merged`) and
deduplicates new inputs against them (`merged.priorDuplicates`); the compression
ratio counts the prior ledger tokens as input. `ctx_inspect.py` resolves
`--preset` (32k = 32000, 128k = 128000, 200k = 200000, 1m = 1000000 tokens),
reports `total.pressure` (`ok` ≤60%, `elevated` ≤85%, `high` ≤100%, `over`
>100%) and duplicate text groups by 16-char SHA-256 prefix (`duplicates`).
`ctx_fold.py` stores extractive digest blocks (level 1) in
`<workspace>/.allways_ctx/fold_store.json` and exact chunk text in
`.allways_ctx/blobs/<sha256>.txt`; `refold` nests blocks (level + 1); `unfold`
verifies every leaf SHA-256 and exits `3` on a tampered or missing blob; `search`
matches all terms per line across digests and optional `--visible` files;
`status --verify`-equivalent integrity is always included. Block ids are stable
`f<level>-<8 hex>` and re-folding identical input is idempotent (skipped).
`ctx_inspect.py` gains `--track` (append compact record, last 50) and `--trend`
(history table in Markdown / `trend` in JSON); `.allways_ctx` is excluded from
workspace scans. `workbench.py` adds a fold panel, a copy-only command palette
(Ctrl/Cmd+K — never executes), keys 1–7, `prefers-color-scheme: dark` CSS and a
context snapshot panel. `catalog.py` can filter by `--surface cli|mcp`, compute
`facets`, rank bundled capabilities with `recommend` (explicit match reasons,
no popularity data), emit `allways-market-feed/2` via `feed --edition cn|global`
(CN 14 entries / Global 16) and export `--format md`. Exit codes: `0` success,
`1` catalog integrity failure / unknown id, `2` bad path, empty input, invalid
budget/merge file, unknown block or an output escaping the workspace, `3` fold
integrity failure (tampered/missing original blob).

## Error handling

- Missing optional snapshot -> `WARN` with an explicit reason, never a
  fabricated `PASS` and never a raw traceback.
- Rule files or rule data errors -> recorded per rule (`error`), never a
  traceback; D4 reports the error count as FAIL.
- XLSX: only the first worksheet's cached values are read; formulas and date
  serial numbers are not evaluated; corrupt or non-XLSX files raise a clean
  table error.
- Workspace path missing or not a directory -> clear message and exit `2`.
- No secrets, credentials, or test accounts are required or stored.
