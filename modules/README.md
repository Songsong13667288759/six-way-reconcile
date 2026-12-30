# Capability Modules — v8.7.0 Suite

> **Launch positioning** — AllWays Reconcile Board V8 (a.k.a. T0 Data Insight) is built on the bank / financial-institution ledger foundation theory and upgraded to: T0 Clear, T0 Settle, T0 Data Insight and T0 Insight for all other function data.

Twelve modules are bundled as independent, Python standard-library
implementations: five context-suite capability classes (below), two
reconciliation helpers added in v7.0.0 — `xlsx_lite.py` (first-worksheet XLSX
reader, cached values only, no formula or date-serial evaluation) and
`reconcile_rules.py` (declarative amount / date-limit tie-out, schema
`allways-reconcile-rules/1` → `allways-reconcile-result/1`, CSV/XLSX inputs,
variance rows written to `六相符_金额勾稽差异.csv`) — one security guard
added in v8.0.0: `netsec_guard.py` (offline source baseline, bounded masked
workspace scan for secrets and personal data, risk level and
compliance-oriented recommendations; `allways-netsec/1`), the v8.3/v8.4 T0
clearing/settlement engine `t0_ledger.py`, and the two v8.5 function pillars:
`variance_attrib.py` (variance root-cause attribution + bounded linear-trend
forecast, `allways-variance-attribution/1`) and `release_readiness.py` (local
release-readiness audit + compliance evidence pack, `allways-release-readiness/1`).
`catalog.py` also gains `new-industry <key>` to scaffold a profile from
`profiles/_template.json` and `check` validates profile key-field consistency.
Each one is local-only, deterministic where it produces artifacts, read-only on
source files, and writes only the outputs named on the command line.

> **No affiliation, no copied code.** The `parityOf` fields in
> `catalog/catalog.json` name the DSH (DeepSeek Harness) ecosystem plugin whose
> *capability class* is independently re-implemented here: `billion-context`
> (long-session context compression), `dsh-context` (context dashboard),
> `Better Sidebar` (sidebar workbench) and `dsh-market` (plugin market browse).
> None of their source is bundled, none of them is required at runtime, and
> their behaviour inside DSH is not claimed to be reproduced — the DSH plugin
> protocol, UI runtime and remote registries are out of scope.

## 1. `ctx_ledger.py` — layered context ledger (Billion Context class)

Extractive compression of long notes/transcripts into a layered digest inside a
token budget: L3 digest → L1 facts (must / never / 结论 / 决定 / 金额 / 截止 /
IDs / dates) → L2 narrative. Every kept line keeps `[source:line]` provenance.
Duplicate lines are removed across all inputs (first path in sorted order wins,
counted in `dropped.duplicates`).

```bash
python3 modules/ctx_ledger.py notes/ report.md --budget 4000 --locale zh --out 上下文账本
# writes 上下文账本.md and 上下文账本.json
python3 modules/ctx_ledger.py followup.md --merge 上下文账本.json --focus "deadline,invoice" --budget 4000
```

- `--focus "a,b"`: boosts the ranking score of matching sentences (+3 per hit);
  never rewrites text, never marks a sentence as a fact by itself.
- `--merge prior.json`: carries up to 35% of the budget of kept facts/narrative
  from a prior ledger into the new one (`"carried": true`; summary in `merged`),
  skips new lines already kept previously (`merged.priorDuplicates`), and counts
  prior tokens as input in the compression ratio.

Guarantees: output token estimate ≤ budget (including carried items); no
rewriting or generation (so no hallucinated facts); source files untouched;
identical inputs + budget + focus + merge → identical JSON. Boundary: compression
is extractive, not semantic — dropped material stays in the sources, never in
the ledger.

## 2. `ctx_fold.py` — reversible layered context folding (billion-context class)

Folds local text into extractive digest blocks while keeping the exact chunk
text in a content-addressed store under `<workspace>/.allways_ctx/`:
`fold_store.json` (state, no timestamps) and `blobs/<sha256>.txt`. Not an API
proxy: it never intercepts model traffic, injects tools into a conversation or
edits client configuration.

```bash
python3 modules/ctx_fold.py fold . docs/ --window 200000 --target 0.35 --focus "budget" --json
python3 modules/ctx_fold.py refold . <id-a> <id-b> --json      # level + 1 (LSM-style nesting)
python3 modules/ctx_fold.py unfold . <id> --out restored.txt --json
python3 modules/ctx_fold.py search . "budget" --visible docs/notes.md --json
python3 modules/ctx_fold.py status . --window 200000 --json
```

- Deterministic block ids `f<level>-<8 hex>`; leaf ids hash path, line range and
  text, parent ids hash their ordered child ids. Re-folding identical input
  skips existing blocks (`skipped`).
- `fold` chunks by lines (`--chunk-tokens`, default 1800) and picks a digest per
  chunk within `max(24, originalTokens * target)` using fact/id cues, first
  sentence and `--focus` (+3 per hit; ranking only, no rewriting).
- `unfold` verifies SHA-256 of every leaf blob; a tampered or missing blob gives
  `verified: false` and **exit code 3** (text mode prints a one-line
  `ERROR`-style message to stderr and exits 3 without a traceback). Parent
  blocks restore the concatenated originals of their children in source order.
- `status` reports totals over root blocks (blocks not referenced by a parent),
  window usage/pressure (same thresholds as `ctx_inspect`), and integrity for
  every leaf and parent.
- `search` matches all query terms per line across folded digests (`fold:<id>`)
  and optional `--visible` files (`path:line`), ranked by hit count.

Boundary: extractive folding (not semantic summarisation); text-exact restore
(UTF-8 decoded text, line endings preserved as written); no model, no network.

## 3. `ctx_inspect.py` — context composition inspector (dsh-context class)

Shows what the workspace actually carries: files, chars and estimated tokens per
category, top contributors, budget pressure, duplicate text groups and
reclaimable tokens, latest six-way verdict, audit actors and tools, and evolution
between snapshots.

```bash
python3 modules/ctx_inspect.py . --preset 128k --save-snapshot
python3 modules/ctx_inspect.py . --compare --locale en --out 上下文构成.md
python3 modules/ctx_inspect.py . --format json   # prints JSON to stdout when --out is omitted
```

- Budget: `--budget N` or `--preset 32k|128k|200k|1m` (32000 / 128000 / 200000 /
  1000000 tokens; `--budget` wins if both given).
- `total.pressure`: `ok` (≤60%), `elevated` (≤85%), `high` (≤100%), `over` (>100%).
- `duplicates`: text files with identical content (16-char SHA-256 prefix) in
  groups of 2+, with tokens that could be reclaimed.
- `--track`: appends a compact record (`seq`, `budget`, `totalTokens`, `files`,
  `pressure`, `categories`, `deltaTokens`, `deltaFiles`) to
  `.allways_ctx/ctx_history.json` (schema `allways-ctx-history/1`, last 50).
- `--trend`: renders the tracked history table (Markdown section or JSON
  `trend`) with per-run deltas and the largest category delta; `.allways_ctx`
  is excluded from workspace scans.

Token counts are deterministic estimates (1 per CJK char, 1 per 4 ASCII chars),
not a target model's tokenizer. Snapshot file: `_ctx_snapshot.json`.

## 4. `workbench.py` — offline sidebar workbench (Better Sidebar class)

Builds one self-contained `工作台侧栏.html` (no external fonts/scripts/CDN) with
tabs: Overview (stats + context snapshot panel from `_ctx_snapshot.json` +
latest verdict), Files (search, text previews for files ≤ `--embed-limit`),
Reconcile (six-way rows + baseline drift), Audit (last 20 chained events), Fold
(reversible fold blocks from `.allways_ctx/fold_store.json`; empty-state hint
when absent), Git (branch, last 5 commits, status via read-only `git` commands)
and Ext Tabs. Dark-mode CSS via `prefers-color-scheme`, keyboard shortcuts (1–7
switch tabs, `/` focuses file search, Esc clears, Ctrl/Cmd+K opens the command
palette) and a copy-only command palette (switches tabs or copies CLI recipes;
never executes anything).

```bash
python3 modules/workbench.py . --out 工作台侧栏.html --locale zh
```

Third-party tab registration: drop a `sidebar.tabs.json` in the workspace:

```json
[
  {"title": "Release notes", "kind": "text", "content": "Plain text shown inside the tab."},
  {"title": "Project site", "kind": "link", "href": "https://example.com/project"}
]
```

Boundary: the HTML never executes shell commands and never performs terminal or
file writes — previews are embedded text only. A browser-side terminal is
deliberately **not** implemented.

## 5. `catalog.py` — capability catalog (dsh-market class)

Browse, search, integrity-check, get facets, rank local recommendations and
export the bundled capability catalog (`catalog/catalog.json`, 16 entries:
14 CLI + 2 MCP): modules, surfaces, tags, and honest capability-class mapping.
No remote downloads, no installs from the network, no invented ratings or
popularity.

```bash
python3 modules/catalog.py list --tag context --surface cli
python3 modules/catalog.py search context compress
python3 modules/catalog.py info ctx-ledger
python3 modules/catalog.py facets --json
python3 modules/catalog.py recommend --query "reversible context" --json
python3 modules/catalog.py check
python3 modules/catalog.py export --edition global --format md --out listing_excerpt.md
python3 modules/catalog.py feed --edition cn --out feed_cn.json
```

`export --edition cn` and `feed --edition cn` intentionally omit both
MCP-surface entries (`mcp-server` and `module-tools`), mirroring the Domestic
edition's zero-local-process-connector stance (13 entries for CN, 15 for Global).
`check` detects the package layout: in a standalone skill package (no
`.codebuddy-plugin/plugin.json`, `version.json`/`SKILL.md` at root) it maps
`skills/six-way-reconcile-dashboard/...` entry paths to the flattened root and
skips the two MCP-only entries, reporting them explicitly instead of failing.
`export --format md` renders a Markdown table of the same excerpt. `recommend`
returns `picks` with a score and an explicit `reason` (matched terms) and says
it uses no popularity data. `feed` emits `allways-market-feed/2` with entries,
per-edition availability and a tag facet.


## 6. `t0_ledger.py` — T0 clearing, settlement & six Token-named data-insight ledgers

Upgrades the bank accounting doctrine 「日清月结」 (daily clearing, monthly
settlement, six-way tie-out) to T0. Every ledger here is either a T0 data-insight ledger (T0数据洞察) or a T0 ledger for other function data, i.e. other-function T0 insight. Pure standard library, offline, read-only on
inputs; amounts use `Decimal` to the cent.

```bash
python3 modules/t0_ledger.py <workspace> [--init-sample] [--locale zh|en] [--redact] [--sample] [--strict] [--json]
```

- **T0清**: events are keyed by `event_id`; an identical replay is applied once
  (`duplicates` counted), conflicting payloads for one id reject the whole group;
  `reversal_of` must share account, be opposite in direction, equal in amount and
  used once — otherwise `orphan_reversal` / `double_reversal` /
  `reversal_mismatch` go to the variance ledger; deterministic clearing batch
  `T0C-YYYYMMDD-xxxxxxxx`.
- **T0结**: settlement lines (`settle_id`, `ts`, `account`, `amount`, optional
  `batch`) are de-duplicated and tied per account — or per clearing batch when
  every valid line carries `batch`; `unsettled` and `settlement_excess` are
  reported explicitly; settlement dated after the clearing date is a
  `t0_late_settlement` WARN; every valid line gets a hash-chained voucher
  `T0V-YYYYMMDD-0001-xxxxxxxx` (written to `T0清结_凭证.jsonl`) and both the
  chain and voucher total are re-verified.
- **Six Token-named T0 data-insight ledgers** (v8.4; legacy keys kept as aliases):
  1. **Token 消耗账** `token_consumption` (alias `event`, 账账·总账) — usage rows = applied once + idempotent replays + rejects
  2. **Token 清分账** `token_breakdown` (alias `clear`, 账账·明细) — consumption net = breakdown net
  3. **费用结算账** `cost_settlement` (alias `settle`, 账款) — broken-down net = settled cost
  4. **配额头寸账** `quota_position` (alias `position`, 账实) — opening quota + net = closing quota = declared balance
  5. **调用凭证账** `call_voucher` (alias `voucher`, 账据) — voucher chain intact; voucher total = settled total
  6. **未归属差异账** `unattributed_variance` (alias `variance`, 账表) — unexplained differences / unattributed = 0, or 100% explained
  Names follow mainstream LLM / Token statistics (OpenAI, Anthropic, Gemini, DeepSeek usage fields) and the
  DSH-ecosystem stats panels (Billion Context, DSH context, Better Sidebar, DSH market).
- **Other data ledgers** (`t0_ledgers.json`, schema `allways-t0-ledgers/1`):
  arbitrary pairs (`left`/`right` file, key columns, `amount` or `qty`×`unit`,
  `tol`) evaluated by `reconcile_rules`; variances join the variance ledger.
  `--init-sample` also writes 8 usage ↔ bill sample files
  (`t0_usage_*` / `t0_bill_*`) for the four groups below.
- **Four six-ledger groups** (`groups` in `t0_ledgers.json`; each slot maps to a `pairs[].id`):
  - `token_mix` **Token 构成六本账** (Token 统计): `input_tokens` 输入账 · `output_tokens` 输出账 · `tool_tokens` 工具账 · `cache_read_tokens` 缓存命中账 · `cache_write_tokens` 缓存写入账 · `unattributed` 未归属账
  - `latency` **耗时六本账** (耗时统计): `model_wait` 模型等待账 · `thinking_time` 模型思考账 · `output_time` 模型回复账 · `tool_args_time` 工具参数账 · `tool_exec_time` 工具执行账 · `other_overhead` 其他开销账
  - `invocation` **调用六本账** (调用统计): `sessions` 全部会话账 · `turns` 轮次账 · `model_calls` 模型调用账 · `tool_calls` 工具调用账 · `skill_loads` 技能加载账 · `command_runs` 命令执行账
  - `cost` **费用六本账** (费用统计): `input_cost` 输入费用账 · `output_cost` 输出费用账 · `cache_read_cost` 缓存读费用账 · `cache_write_cost` 缓存写费用账 · `tool_cost` 工具费用账 · `cost_variance` 费用差异账
  - Per-group PASS/WARN/FAIL in `t0.other.groups`; an unfilled slot is `other_group_incomplete` WARN
    (never a fabricated PASS); unknown group `other_group_unknown`, unknown slot
    `other_group_unknown_slot`, missing pair `other_group_missing_pair` are FAIL; explanations
    downgrade group variances to WARN.
    Example: `{"groups": [{"id": "token_mix", "slots": {"input_tokens": "token_mix_input_tokens", ...}}]}`
- **Evidence gating**: no settlement / balance / other-ledger evidence → WARN
  (`settlement_unverified`, `position_unverified`, `other_ledgers_unconfigured`);
  never a fabricated PASS. `t0_explanations.*` (`key -> reason`) turns blocking
  fails into explained notes. `--redact` masks accounts, business ids and
  settlement ids; `--sample` marks outputs; `--init-sample` writes deterministic
  sample inputs.
- **Outputs**: `T0清结_六本账.json` / `.md`, six `T0清结_*账.csv`,
  `T0清结_结算明细.csv`, `T0清结_凭证.jsonl`, `T0清结_其他账本差异.csv` and one
  chained event in `六相符_审计日志.jsonl` (unless `--no-audit`).
- Boundary: record reconciliation only — no money moves, no platform API, no
  invented event stream; the voucher chain is tamper-evident, not a legal
  invoice. Exit codes: 0 ok, 1 FAIL (or WARN under `--strict`), 2 bad arguments.

## 7. `variance_attrib.py` — variance root-cause attribution & bounded forecast

Seventh function pillar (v8.5). Turns raw variances into deterministic root
causes and a reproducible linear-trend forecast of the daily variance series.
Pure standard library, offline, deterministic (no timestamps, no trained ML).

```bash
python3 modules/variance_attrib.py <workspace> [--variance FILE ...] [--t0 FILE]
    [--series FILE] [--out 六相符_差异归因与预测] [--locale zh|en] [--horizon 3]
    [--init-sample] [--sample] [--strict] [--json]
```

- **Inputs** (auto-discovered when flags omitted): `六相符_金额勾稽差异.csv` /
  `T0清结_其他账本差异.csv` variance CSVs, `T0清结_六本账.json` (blocked
  duplicate context and `t0_explanations` notes), and a daily series CSV with
  `date,variance` columns. `--init-sample` writes deterministic sample inputs
  (`差异归因_样例差异.csv`, `差异归因_样例序列.csv`) if missing; a text run
  prints the exact rerun command (`--variance <sample> --series <sample> --sample`).
- **Taxonomy** (`allways-variance-attribution/1`): `duplicate_entry` (重复入账 /
  重复扣费), `missing_on_right`, `missing_on_left`, `timing_or_deadline`,
  `rounding`, `unit_scale`, `billing_classification` (计费口径 / 缓存归类),
  `data_quality`, `rule_error`, and explicitly **unattributed** residuals
  `amount_mismatch` / `unclassified`. Each row carries `cause`, `attributed`,
  `confidence` (`high`/`medium`/`low`), `absVariance` and machine-readable
  evidence codes; causes are aggregated by absolute variance with confidence
  and a recommended action. Attribution rate is reported by absolute amount and
  by row count; residual rows are never counted as explained. With zero variance
  rows the rate fields are `null` and rendered as `N/A` (never a vacuous 100%).
- **Forecast**: ordinary least squares on `(day index, variance)` when at least
  3 points exist; reports slope/day, intercept, in-sample MAE / RMSE / MAPE,
  residual standard deviation, one-step holdout error and a 90% prediction
  interval (normal approximation, t=1.645). Fewer than 3 points yields
  `forecast.available=false` with a reason, never a fabricated value.
- **Outputs**: `<out>.md` and `<out>.json` inside the workspace. Exit codes:
  0 ok; 1 unattributed residuals remain under `--strict`; 2 bad arguments or no
  data source.
- Boundary: heuristics explain structure, they do not prove fraud or error;
  low-confidence and unattributed residuals need human review. The forecast is
  planning extrapolation on local observations, not a commitment or guarantee.

## 8. `release_readiness.py` — release-readiness & compliance evidence pack

Eighth function pillar (v8.5). Deterministic local audit of a plugin package
producing a Markdown + JSON (+ optional deterministic ZIP) evidence pack.

```bash
python3 modules/release_readiness.py [ROOT] [--out-dir DIR] [--out PREFIX]
    [--locale zh|en] [--checksums FILE] [--tests FILE] [--zip] [--json]
```

- **Nine weighted checks** (`allways-release-readiness/1`):
  `manifest` (15) · `editions` (10) · `catalog` (10) · `mcp_contract` (15) ·
  `documentation` (10) · `offline_baseline` (10) · `integrity_checksums` (10) ·
  `tests_evidence` (10) · `hygiene` (10).
- **Layout detection** (`layout: plugin | skill`): the full plugin tree keeps
  the nine checks above. A standalone skill package (`version.json` +
  `SKILL.md`, no plugin manifest/MCP) swaps `editions` → `skill_bundle` (10) and
  `mcp_contract` → `entrypoints` (15, static AST contract + `CHECK_IDS=6`), and
  scores `manifest` from `version.json` + `SKILL.md` frontmatter with the
  documentation/license check against `LICENSE.md`; MCP-only catalog entries are
  reported as not bundled, never counted as failures.
- **MCP contract** is verified by loading `mcp/server.py` locally (no
  subprocess): tool count, unique names, required fields, `HANDLERS` parity,
  `openWorldHint=false`, `destructiveHint=false`, manifest version match.
  (`entrypoints` is pure AST parsing — no exec, no subprocess.)
- **Evidence discipline**: `--checksums` verifies a sha256sum-style file
  relative to ROOT; `--tests` accepts JSON (`total` / `passed` / `failed` /
  `errors`) or unittest output (`Ran N tests` + `OK`). When either is omitted
  the check is **WARN**, never PASS; the verdict becomes `conditional` unless
  all checks pass (`ready`) or any check fails (`blocked`).
- **Score**: PASS = full weight, WARN = half weight, FAIL = 0 → 0-100 with
  grade A+/A/B/C/D. Output includes an evidence index (path, role, bytes,
  SHA-256) and explicit boundary text. `--zip` packs the report plus copies of
  indexed evidence files with fixed timestamps (deterministic); setting
  `SOURCE_DATE_EPOCH` overrides the fixed timestamp (clamped to >= 1980).
- Exit codes: 0 ready/conditional; 1 blocked; 2 bad arguments/unreadable root.
- Boundary: self-assessment only — not a certification, legal opinion,
  penetration test or marketplace approval; no network.

## 8b. `updater.py` — opt-in one-click self-update (v8.7.0 source tree)

Pure standard library. Detects the install layout (plugin / SkillHub flat → refused with guidance) and channel (`package.json` marker → npm, otherwise zip). `check` reads the newest published version from GitHub Releases for zip installs (CN `..._CN.zip`/`..._国内版.zip` for `+cn`, `..._global.zip` for `+global`) and from the npm registry for npm installs; cross-edition payloads and `plugin.json` / `features.json` version drift (`corrupted`) are refused. `apply` downloads over a fixed HTTPS allowlist, verifies sha256 / npm integrity (sha512/sha256) / shasum, extracts safely (single top folder stripped, `..` and absolute paths rejected, symlinks skipped, size/count caps), overlays shipped plugin files, prunes obsolete manifest files, stages a copy, pre-checks it with the candidate's own `feature_gate.py check_package` (`packageProfiles` for cn / global / npm), backs up to `../.allways_update_backups/<root-hash>/` (latest 5 kept, `history.jsonl`), swaps through a journal with a post-swap validation (version, edition, required files, gate, `six_check.py --help` smoke test) and restores the previous tree if that fails; `recover()` finishes or rolls back an interrupted swap; a cross-process lock returns `busy`. `rollback(root, to=...)` restores the newest or a named backup; `list_backups` lists them. `serve_bridge` is a loopback-only (`127.0.0.1:47653`, next 9 ports tried) HTTP bridge for the board button: per-session token (`X-AllWays-Token` / JSON `token`), exact same-origin `Origin` (`Origin: null` refused), Host / header / body checks, `/board` on the same origin, one operation at a time (409). CLI: `python3 modules/updater.py [check|update|rollback|list-backups|bridge] [--json] [--source auto|github|npm] [--root DIR] [--dry-run] [--target VERSION] [--allow-downgrade] [--to VERSION] [--port N] [--open-board FILE]`. It never runs automatically and sends no telemetry; `netsec_guard.py` reports it as the single reviewed network exception.

## 9. `feature_gate.py` — fixed base + user-selectable feature gate (v8.5.2)

Declarative feature manifest (`features.json`, schema `allways-features/1`) and CLI:

- **Fixed 11** (locked, cannot be disabled): six-way core, baseline drift, industry
  profiles, XLSX reader + declarative rules, audit chain, embedded security
  baseline, basic dashboard, CI gate, package compliance, MCP stdio skeleton and
  the gate itself. **Optional 10**: context suite (`ctx-ledger`, `ctx-fold`,
  `ctx-inspect`, `workbench`), `security-audit`, `t0-ledger`,
  `variance-attribution`, `release-readiness`, `capability-catalog`,
  `insight-board`.
- **Presets**: `minimal` 11 features / 4 MCP tools / 5 catalog entries ·
  `standard` (recommended start) 15 / 7 / 9 · `full` (**default**) 21 / 13 / 16 ·
  `publisher` 15 / 7 / 9.
- **Profile** `<workspace>/.allways_features.json`
  (`allways-features-profile/1`: `preset`, `enable`, `disable`) or
  `ALLWAYS_FEATURES_PROFILE` (preset name or profile file path);
  `ALLWAYS_FEATURES_WORKSPACE` lets `tools/list` resolve a workspace profile.
- **Closure**: enabling `ctx-fold` auto-enables `ctx-ledger`; disabling
  `ctx-ledger` auto-disables `ctx-fold`; disabling any fixed feature exits 2;
  unknown ids / presets exit 2.
- **Commands**: `list`, `show <id>`, `presets`, `resolve [--preset] [--enable]
  [--disable] [--profile] [--workspace] [--save] [--json]`, `check [--profile <name>]`.
- **Distribution profiles (`packageProfiles`)**: `cn` (`+cn`), `global`
  (`+global`) and `npm` declare omitted / extra / forbidden paths and the
  required version suffix; `check_package` auto-detects the profile from
  `RELEASE.json` (`packageProfile`) or `package.json` (`allwaysPackageProfile`)
  and fails on unknown profiles.
- **Boundary**: the gate only controls exposure (CLI entry points, MCP tools,
  catalog entries); it never deletes or rewrites files and never alters
  reconciliation results or output formats.

```bash
python3 modules/feature_gate.py presets
python3 modules/feature_gate.py resolve --preset standard --json
python3 modules/feature_gate.py resolve --preset minimal --enable context-suite --save .allways_features.json
python3 modules/feature_gate.py check
```

## Exit codes (all modules)

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Catalog integrity failure (missing entry / unknown id); strict residual in variance attribution; blocked release readiness |
| 2 | Bad path, no readable input, output escaping the workspace, invalid budget, unknown block |
| 3 | Fold integrity failure (tampered or missing original blob) |
