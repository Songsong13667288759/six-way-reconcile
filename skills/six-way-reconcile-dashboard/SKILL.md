---
name: six-way-reconcile-dashboard
description: Use when the user needs cross-industry reconciliation of local data, audit of persisted asset/manifest snapshots, baseline drift comparison, or a "AllWays Reconcile Board" / "Real-Time Clear, Real-Time Settle, Real-Time Six-Way Reconcile" dashboard — for music, e-commerce, finance, SaaS, logistics, healthcare, manufacturing, education, government or any of the 360 lines. Typical Chinese prompts: 「跑一下T0结清，T0结算，T0数据六维互证数据洞察核对」「按电商/金融/物流口径做对账」「保存基线，对比上次差异」「生成T0结清，T0结算，T0数据六维互证数据洞察看板」「核对一下资产和清单有没有对上」「验证审计日志有没有被篡改」「做一份跨行业清分结算看板」「把长会话压到预算内并保留出处」「看看上下文被什么占满了」「生成离线侧栏工作台」「搜一下上下文压缩能力」「做一次网络安全与数据泄露体检」「生成全部厂商发行包」. Typical English prompts: "run a six-way reconciliation", "save a baseline and compare drift", "reconcile with industry ecommerce", "generate the English reconcile board", "verify the audit chain", "compress these notes within a token budget", "inspect what the context is made of", "build the offline sidebar workbench", "search bundled capabilities", "run a network-security and data-leak audit", "run T0 clearing and settlement", "reconcile the six Token-named T0 data-insight ledgers and other ledgers", "upgrade daily clearing / monthly settlement to T0", "name the six ledgers after Token statistics", "tie out token_mix / latency / invocation / cost six-ledger groups", "attribute these variances to root causes and forecast the trend", "prepare a release-readiness and compliance evidence pack", "build all vendor distribution packages". 「T0清、T0结、六本账对一下」「按日清月结做 T0 升级版清分结算」「把事件流水、结算、余额和其他账本对平」.
---

# AllWays Reconcile Board — Cross-Industry Six-Way Reconciliation Skill (v8.6.3)

**Launch positioning**: AllWays Reconcile Board V8 (a.k.a. T0 Data Insight) is built on the bank / financial-institution ledger foundation theory and upgraded to: T0 Clear, T0 Settle, T0 Data Insight and T0 Insight for all other function data.

Follow the financial control model of **four ledgers** (Entitlement / Entity /
Asset / Compliance) × **four layers** (Real-Time Clear → Reconcile → Real-Time
Settle → Evidence). The six dimensions are industry-agnostic; industry profiles
only supply naming, entity keys, asset types and compliance cues. **Music is the
first verified category, never a prerequisite.**

This skill is local-only at rest: no external connector, no CLI installer, no
credentials, no network calls unless the user explicitly asks for a self-update
(`--check-update` / `--update` / `--rollback-update` / `--update-bridge`), and
no access to chat history or model memory. If the user
mentions "authorization", "API not connected", or "auto-sync", stop retrying and
state the platform-side boundary honestly. Never fabricate a PASS or a sync claim.

## Steps

1. **Resolve the workspace and industry**: default to the current workspace and
   `--industry auto` (auto-detects `music` for music/audio snapshots, otherwise
   `universal`). Supported explicit keys live in `profiles/industries.json`
   (`music`, `ecommerce`, `finance`, `saas`, `logistics`, `healthcare`, `content`,
   `manufacturing`, `education`, `government`, or `universal`).
2. **Capture live status (optional, recommended)**: if a live account/connection
   query is available, write `_realtime_state.json` with `checked_at`, `status`
   (`ok`, `credentialAvailable`) and `account` (`nickname`, `availablePoints`).
   Do not invent values; absence produces a WARN.
3. **Run the six-way check**:
   ```bash
   python3 scripts/six_check.py <workspace> [--industry auto|universal|<key>] [--deep] [--strict] [--locale zh|en] [--format md|csv|json] [--save-baseline] [--compare-baseline] [--fail-on-drift] [--rules RULES.json] [--redact] [--sample] [--security-report]
   ```
   Auto-discovers entity index (`*_index.json`), sync report/verification CSVs,
   inventory, asset manifest, portal entries, ownership document and sync dir.
   Outputs `六相符_逐项核对.csv`, `六相符_同步看板.md`, `_six_check_summary.json`,
   and appends one chained SHA-256 event to `六相符_审计日志.jsonl`. `--format`
   picks files: `md` writes all three reports, `csv` omits the Markdown report,
   `json` writes only `_six_check_summary.json` (plus audit); verdict and exit
   code are identical in every format.
   Use `--deep` for SHA-256 verification, `--strict` as a CI gate (WARN becomes
   non-zero). Checks are numbered with stable IDs (`D1.connection` …
   `D6.ownership`) so results and baselines stay comparable across locales;
   profiles drive scoring auto-detection (`detect` + `groups` + `industry`;
   ambiguous ties are reported with candidates), composite entity-key
   cross-checks (`entityKeyFields` defines the key tuple order,
   `entityKeyAliases` maps aliases, `entityKeyNames` is derived), layer labels,
   file-role discovery (`files`), ledger names and API suggestions. Missing
   evidence yields WARN with an explicit "cannot confirm" note - never a
   fabricated PASS; an empty workspace is P0 / W6 / F0. `.xlsx` ledgers read
   their first worksheet's cached values. `--rules FILE` (workspace-relative)
   or auto-discovered `reconcile_rules.json` / `*勾稽规则*.json` evaluates
   declarative amount (amount or qty x unit, tolerance) and date-limit
   (max days, weekend-only business days) rules and writes
   `六相符_金额勾稽差异.csv`. `--redact` masks every entity key with
   hash-prefix tokens; `--sample` marks all outputs as sample data.
   Every run also records a `security` block (source baseline + bounded
   workspace scan for keys/tokens/passwords/IDs/bank cards/phones/e-mails, masked
   findings only) and prints `SECURITY risk=…`; `--security-report` writes
   `六相符_网络安全体检.md` (listed as a self artifact, never a ghost).
4. **Baseline drift (optional)**: `--save-baseline` writes
   `_six_check_baseline.json`; a later `--compare-baseline` run reports
   `new_fail`, `new_warn`, `resolved` and `drift_count` in JSON, the Markdown
   result table and stdout. Drift is keyed on check IDs, so switching
   `--locale` between runs is not reported as drift. A missing baseline
   degrades to a note, never a FAIL. Add `--fail-on-drift` to exit 1 when new
   FAIL/WARN appear versus the baseline.
5. **Render the dashboard**:
   ```bash
   python3 scripts/render_dashboard.py <workspace> [--locale zh|en|bilingual]
   ```
   Outputs self-contained `六相符_看板.html` with an industry badge. For the
   panoramic one-screen view render the insight board (catalog entry
   `insight-board`, optional feature `insight-board`):
   ```bash
   python3 scripts/render_insight.py <workspace> [--out T0数据洞察_全景洞察.html] [--locale zh|en]
   ```
   It fuses the check summary, audit log, context footprint and T0 results into
   one self-contained offline HTML page (health score, six dimension ring
   meters, verdict trend, 26-week activity heat map, security posture scale and
   ranked remediation cards).
5b. **One-click self-update (opt-in, v8.6.3 source tree)**: only when the user
   explicitly asks to check for or install a newer release:
   ```bash
   python3 scripts/six_check.py --check-update [--update-source auto|github|npm] [--format json]
   python3 scripts/six_check.py --update [--update-source auto|github|npm]
   python3 scripts/six_check.py --rollback-update
   python3 scripts/six_check.py --update-bridge [--bridge-port 47653] [--open-board T0数据洞察_全景洞察.html]
   ```
   `--check-update` is read-only (npm registry first, GitHub Releases fallback;
   explicit `--update-source` queries only that source). `--update` verifies
   sha256/sha512/sha1, extracts safely, pre-checks the candidate with its own
   `feature_gate.py check_package`, backs up the current plugin next to itself
   (`../.allways_update_backups/`) and swaps atomically; `--rollback-update`
   restores the latest backup. `--update-bridge` serves the loopback update
   bridge used by the "一键更新 / One-click update" button embedded in
   `render_insight.py` and `render_dashboard.py` outputs; if the bridge is not
   running the dialog only offers the copyable `--update` command. These flags
   short-circuit before reconciliation and never write workspace files. The
   rendered board itself stays offline; network access happens only after the
   user clicks the button. Never run an update without the user's request.
6. **Verify the audit chain**: `python3 scripts/verify_audit.py <workspace>`
   (exit 0 intact, exit 1 tampered).
7. **One-command CI gate**: `python3 scripts/run_checks.py <workspace>`.
8. **MCP surface (Global edition only)**: when the workspace client exposes the
   `reconcile` MCP server (`mcp/server.py`), the same operations are available as
   thirteen tools: `six_way_reconcile`, `render_dashboard`, `verify_audit_chain`,
   `list_industry_profiles`, `context_ledger`, `context_fold`, `inspect_context`,
   `render_workbench`, `capability_catalog`, `security_audit`, `t0_ledger`,
   `variance_attribution` and `release_readiness`. Inputs and paths are constrained
   to the workspace; invalid arguments return an error result, never a trace.
   Skill invocation stays the default in the base and Domestic editions, where
   no MCP connector is declared. Which tools are exposed follows the feature
   profile (`modules/feature_gate.py` + `modules/features.json`): no profile
   means the default `full` preset (all thirteen tools, identical to 8.5.1);
   `ALLWAYS_FEATURES_PROFILE=minimal|standard|publisher|full`, a profile JSON
   file, or `<workspace>/.allways_features.json` trims the surface (minimal = the
   four core tools, standard / publisher = seven). Disabled tools are omitted
   from `tools/list` and rejected by `tools/call` with `isError`; fixed features
   can never be disabled. Inspect with `python3 modules/feature_gate.py presets`
   or `resolve --preset standard`.
10. **Capability modules (`modules/`, v6 suite)** — use when the user asks beyond
    reconciliation itself:
    - `python3 modules/ctx_ledger.py <inputs...> [--budget 100000] [--locale zh|en] [--focus TERMS] [--merge PRIOR.json] [--out 上下文账本]`
      — extractive layered compression inside the budget, `[source:line]`
      provenance; `--focus` only boosts matching sentences; `--merge` carries up
      to 35% of the budget forward from a prior ledger and dedupes against it;
      never a semantic rewrite, never edits sources;
    - `python3 modules/ctx_fold.py fold|refold|unfold|search|status <workspace> ... [--json]`
      — reversible layered folding: extractive digest blocks, exact originals in
      a content-addressed store under `.allways_ctx/`, SHA-256-verified restore
      (exit 3 when tampered), nested refold, digest+visible search, window status;
      it is not an API proxy and never edits client configuration;
    - `python3 modules/ctx_inspect.py <workspace> [--budget N | --preset 32k|128k|200k|1m] [--save-snapshot] [--compare] [--track] [--trend] [--json FILE]`
      — context composition by category, top files, pressure level, duplicate
      content savings, verdict, audit actors, evolution, tracked history trend;
    - `python3 modules/workbench.py <workspace> [--out 工作台侧栏.html] [--locale zh|en]`
      — offline single-file sidebar workbench (files, reconcile, audit, fold,
      read-only Git, third-party tabs from `sidebar.tabs.json`, context snapshot
      panel, dark-mode CSS, keyboard shortcuts 1–7, copy-only command palette via
      Ctrl/Cmd+K); no shell or terminal, never executes commands;
    - `python3 modules/catalog.py list|search|facets|recommend|info|check|export|feed|new-industry ... [--edition cn|global] [--surface cli|mcp] [--format md]`
      — browse, facet, get explainable local recommendations, verify (including
      profile key-field consistency) and export bundled capabilities (16 entries
      incl. `ctx-fold`, `reconcile-rules`, `xlsx-lite`, `netsec-guard`, `t0-ledger`,
      `variance-attrib`, `release-readiness`, `insight-board` and module MCP tools), or
      emit `allways-market-feed/2` per edition; `new-industry <key>` scaffolds a
      new industry profile from `profiles/_template.json`;
    - `python3 modules/t0_ledger.py <workspace> [--events F] [--settlements F] [--balances F] [--ledgers F] [--explanations F] [--locale zh|en] [--redact] [--sample] [--strict] [--no-audit] [--json] [--init-sample]`
      — the bank doctrine 「日清月结」 upgraded to T0: **T0清** (idempotent
      clearing by `event_id`, duplicate blocking, same-day reversals, batch
      `T0C-YYYYMMDD-xxxxxxxx`), **T0结** (same-day settlement tie-out per account or
      clearing batch, hash-chained vouchers `T0V-...`, late-settlement warnings),
      **six Token-named T0 data-insight ledgers** — **Token 消耗账** `token_consumption` (event) ·
      **Token 清分账** `token_breakdown` (clear) · **费用结算账** `cost_settlement` (settle) ·
      **配额头寸账** `quota_position` (position) · **调用凭证账** `call_voucher` (voucher) ·
      **未归属差异账** `unattributed_variance` (variance) ↔ 账账 / 账款 / 账实 / 账据 / 账表 — and
      **other data ledgers** via `t0_ledgers.json` (`allways-t0-ledgers/1`: `pairs` plus optional
      `groups` — four six-slot families `token_mix` Token 构成, `latency` 耗时, `invocation` 调用,
      `cost` 费用; a missing slot is WARN, never a fabricated PASS). Writes `T0清结_六本账.json`/`.md`,
      six `T0清结_*账.csv`, vouchers, settlement detail and variance CSV; missing
      evidence is WARN (never a fabricated PASS); it reconciles records only — it
      never moves money, calls a platform API or invents an event stream;
      `--init-sample` writes deterministic sample inputs;
    - `python3 modules/variance_attrib.py <workspace> [--variance FILE ...] [--t0 FILE] [--series FILE] [--out 六相符_差异归因与预测] [--locale zh|en] [--horizon 3] [--init-sample] [--sample] [--strict] [--json]`
      — v8.5 **差异根因归因与预测**: deterministic root-cause taxonomy
      (duplicate_entry, missing_on_right/left, timing_or_deadline, rounding,
      unit_scale, billing_classification, data_quality, rule_error; residuals
      stay explicitly unattributed as amount_mismatch / unclassified), attribution
      rate by absolute amount and count, per-cause confidence and action, and a
      bounded OLS linear-trend forecast with MAE/RMSE/MAPE, one-step holdout
      error and 90% prediction interval (fewer than 3 points yields no forecast,
      never fabricated); writes `<out>.md` / `<out>.json`; `--init-sample` writes
      deterministic variance/series samples;
    - `python3 modules/release_readiness.py [ROOT] [--out-dir DIR] [--out PREFIX] [--locale zh|en] [--checksums FILE] [--tests FILE] [--zip] [--json]`
      — v8.5 **发行就绪度与合规证据包**: nine weighted local checks (manifest,
      dual editions, catalog integrity, MCP tool contract, documentation & MIT
      license, offline source baseline, supplied checksum verification, supplied
      test evidence, package hygiene) → 0-100 score, grade and
      ready/conditional/blocked verdict, Markdown + JSON + optional deterministic
      ZIP evidence pack with SHA-256 evidence index; missing checksum/test
      evidence is WARN, never PASS; it is a self-assessment, not a certification,
      legal opinion or marketplace approval;
    - `python3 modules/xlsx_lite.py <file.xlsx> [--json]` — first-worksheet
      cached values (read-only, never evaluates formulas or date serials);
    - `python3 modules/reconcile_rules.py --rules FILE [--workspace DIR] [--locale zh|en] [--json] [--out CSV]`
      — standalone declarative amount / date-limit rule evaluation;
    - `python3 modules/netsec_guard.py [<workspace>] [--json] [--locale zh|en] [--report FILE] [--strict]`
      — offline network-security baseline (AST: no network imports at rest;
      the single reviewed exception `modules/updater.py` is reported as
      `reviewedNetworkImports`; no dynamic
      execution, subprocess allowlist) plus a bounded masked workspace scan for
      private keys, cloud/API tokens, JWTs, password assignments, resident IDs,
      bank cards, mobile numbers, e-mails and `.env`/key filenames; returns risk
      level high/medium/low and 10 compliance-oriented recommendations. It is a
      hygiene checklist, not a penetration test, legal advice or a compliance
      certificate; raw sensitive values are never emitted. Exit 1 on high risk
      (or medium with `--strict`), 2 on bad arguments;
    - `python3 modules/feature_gate.py list|show|presets|resolve|check ...` —
      feature gate (schema `allways-features/1`): 12 fixed operations-essential
      features (never disable-able; the twelfth is the opt-in one-click
      self-update) + 10 optional features with presets
      `minimal` / `standard` (recommended start) / `publisher` / `full`
      (default); `resolve --workspace DIR` applies `<DIR>/.allways_features.json`;
      add or remove features is done with `--enable` / `--disable`
      (single id or bundle id such as `context-suite`), dependencies close
      automatically (`ctx-fold` pulls in `ctx-ledger`); `check` validates the
      manifest against the plugin package. Exit 2 on an unknown id or an attempt
      to disable a fixed feature; the gate only changes exposure (CLI / MCP /
      catalog), never data or output formats;
    - `python3 tools/build_vendors.py --out <dir>` (source tree only) — builds 16
      vendor distribution packages (Claude plugin, Gemini CLI extension,
      OpenAI-compatible tool schemas, Bedrock toolConfig, generic MCP); each is
      `distribution-package-ready` with `submitted: false`, `listed: false`.
    These are independent Python implementations mapped to capability classes of
    DSH ecosystem plugins (`parityOf` in `modules/catalog/catalog.json`); state
    the no-affiliation rule if the user asks, and never claim to run DSH plugins.
11. **Report**: PASS/WARN/FAIL counts, elapsed time, active industry, how it was
   detected (auto score / explicit / fallback, ambiguity candidates) and its
   status on the ladder (`verified` / `tested` / `configured` / `framework`),
   whether outputs are `redacted` or `sample`, the security risk level and
   finding counts (masked), every variance, any drift versus
   the baseline, and the explicit boundary: local second-level
   verification and drift detection are supported; event-driven automatic
   persistence of new objects requires platform P0 event stream, inventory and
   entitlement-ledger APIs. Entries without an entity key require a share link
   or primary key.

## Discovery Rules (generic, not audio-specific)

Missing snapshots produce WARN instead of crashing: `_realtime_state.json`,
`*_index.json`, `*_sync_report.csv` / `*同步报表*.csv`, `*_sync_verify.csv` /
`*校验*.csv`, `*总清单*.csv`, `*落盘总索引*.csv`, `*资产落盘总清单*.csv` /
`*资产清单*.csv`, `*逐屏录入*.csv`, `*权属定稿*.md` / `*合规定稿*.md`, `*_sync/`.
Profiles may override each role's globs via `files`; discovery checks the
top level first, then a shallow walk, and looks inside `*_sync` /
`*同步目录*` folders; a missing `*.csv` tries the same-named `.xlsx`. Any row
that repeats a table's own header row is reported as duplicate-header drift.

## Constraints

- Never fabricate data, statuses, or platform capabilities.
- Never present a variance forecast as a guarantee and never hide unattributed
  residuals; never call release readiness `ready` a certification or marketplace
  approval — missing checksum/test evidence stays WARN.
- Never label a `configured` or `tested` industry profile as `verified`: the
  ladder is `configured -> tested -> verified`, `tested` means fixture-tested
  only, and only music has live verified evidence so far.
- Keep A / B / B3 / C / D scope layers separate; never double-count.
- Light mode checks size and magic headers (wav, mp3, png, jpg, pdf, zip, xlsx,
  docx, pptx, mp4, m4a, flac, ogg, ofd, xml, eml, csv, json; unknown formats
  are size-checked only; zero-byte files always fail); `--deep` opts into
  SHA-256. `--redact` uses a hash-prefix token (not a reversible anonymiser);
  formulas or date serials inside XLSX are not evaluated (cached values only);
  rule business days exclude weekends only, not public holidays.
- Only write declared dashboard/audit/baseline outputs and the outputs named on
  the command line (`--out`, `--json`, snapshot, workbench HTML); never modify
  source files.
- Capability modules are extractive / deterministic / local: no LLM calls, no
  network, no downloads; the workbench never executes commands; `catalog.py`
  lists bundled capabilities only.
- The MCP server, when present, is read-only on source data, requires no
  authorization, and spawns only the bundled scripts with a fixed argv list.
- See `references/tool-contract.md` for side effects, MCP annotations, retry
  semantics and exit codes.
- See `../../references/财务逻辑与接口建议.md` and `../../references/360行业适配指南.md`
  (Global edition ships the English equivalents under `references/`).
