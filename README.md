<p align="center">
  <img src="docs/assets/icon.svg" width="88" height="88" alt="AllWays Reconcile Board">
</p>

<h1 align="center">AllWays Reconcile Board</h1>

<p align="center"><b>T0 Data Insight · <code>six-way-reconcile</code> · 本地离线、可审计的跨行业T0结清，T0结算，T0数据六维互证数据洞察对账引擎</b></p>

<p align="center">
  <img alt="version 8.7.0" src="https://img.shields.io/badge/version-8.7.0-22d3ee?style=flat-square">
  <img alt="license MIT" src="https://img.shields.io/badge/license-MIT-34d399?style=flat-square">
  <img alt="tests 135/135 OK" src="https://img.shields.io/badge/tests-135%2F135%20OK-34d399?style=flat-square">
  <img alt="capabilities 16 (14 CLI + 2 MCP)" src="https://img.shields.io/badge/capabilities-16%20%C2%B7%2014%20CLI%20%2B%202%20MCP-7aa2ff?style=flat-square">
  <img alt="MCP tools 13" src="https://img.shields.io/badge/MCP%20tools-13-a78bfa?style=flat-square">
  <img alt="network 0 at rest · opt-in update only" src="https://img.shields.io/badge/network-0%20at%20rest%20%C2%B7%20opt--in%20update-34d399?style=flat-square">
</p>

<p align="center">
  <img src="docs/assets/shot-insight-en.webp" width="880" alt="T0 Data Insight panoramic board (English): bottom line, composite health score 100 (A+), six ring meters at 100%, evidence coverage 9/9, audit chain verified, security risk LOW">
</p>
<p align="center"><sub>随包 <code>examples/quickstart-finance</code> 样例真实运行 · 0.02 秒 · <a href="https://songsong13667288759.github.io/six-way-reconcile/demo-insight-zh.html">中文在线演示</a> · <a href="https://songsong13667288759.github.io/six-way-reconcile/demo-insight-en.html">English live demo</a></sub></p>

<p align="center"><b>一页案例 · One-page case</b>：<a href="https://songsong13667288759.github.io/six-way-reconcile/case-quickstart.html">从合成样例到全景洞察看板 v3.4 —— PASS 6 / WARN 0 / FAIL 0 · 健康分 100（A+）· 审计链 9/9 · 中文 + English →</a></p>

**Market display name: AllWays Reconcile Board** · identifier `six-way-reconcile` · version **8.7.0** (Cross-Industry · Dual Edition: Domestic CN + Global)

本项目授权 [DSH Plugin](https://dsh-plugin.org/) 收录本仓库，并在该站展示插件信息。

This project authorizes [DSH Plugin](https://dsh-plugin.org/) to list this repository and display plugin information on that site.

**DSH 安装**：`dsh plugin --profile web add dsh-allways-reconcile-board@8.7.0`（源码安装：`dsh plugin --profile web add github:Songsong13667288759/six-way-reconcile`）
**DSH install**: `dsh plugin --profile web add dsh-allways-reconcile-board@8.7.0` (from source: `dsh plugin --profile web add github:Songsong13667288759/six-way-reconcile`)

> **Launch positioning**: AllWays Reconcile Board V8 (a.k.a. T0 Data Insight) is built on the bank / financial-institution ledger foundation theory and upgraded to: T0 Clear, T0 Settle, T0 Data Insight and T0 Insight for all other function data.
>
> **上线产品定位**：AllWays Reconcile Board V8（又名「T0数据洞察」），底层逻辑理论是银行等金融机构账本基础理论，升级为：T0清、T0结、T0数据洞察以及其他功能数据 T0 洞察。

A local, financial-grade reconciliation and dashboard plugin for multi-platform
data synchronization — **any industry plugs in via configuration; music & audio is
the first verified category, not a prerequisite.** 中文说明见下半部分。

<details>
<summary><b>目录</b></summary>

- [What it does](#what-it-does)
- [What v8.7.0 changes — verifiable trust chain, ops diagnostics & overseas-grade boards](#what-v870-changes--verifiable-trust-chain-ops-diagnostics--overseasgrade-boards)
- [What v8.6.4 changes — one-click update works on every distribution and is trustworthy](#what-v864-changes--one-click-update-works-on-every-distribution-and-is-trustworthy)
- [What v8.6.3 changes — one-click self-update, English-locale output, portable paths](#what-v863-changes--one-click-self-update-english-locale-output-portable-paths)
- [What v8.6.2 changes — insight board v3.3 (run-detail table, 17-term glossary, unclipped KPI labels)](#what-v862-changes--insight-board-v33-run-detail-table-17-term-glossary-unclipped-kpi-labels)
- [What v8.6.1 changes — unified product copy](#what-v861-changes--unified-product-copy)
- [What v8.6.0 adds — insight board P0–P4 quality pass (allways-insight/3.2)](#what-v860-adds--insight-board-p0p4-quality-pass-allways-insight32)
- [What v8.5.5 adds — report-grade insight board (allways-insight/3.1) & renderer-artifact fix](#what-v855-adds--report-grade-insight-board-allways-insight31--renderer-artifact-fix)
- [What v8.5.3 adds — version-drift guard & preset counts in feature gate](#what-v853-adds--version-drift-guard--preset-counts-in-feature-gate)
- [What v8.5.2 adds — feature gate & metadata consistency](#what-v852-adds-feature-gate--metadata-consistency)
- [What v8.5.1 fixes — standalone skill package self-checks & edge cases (patch)](#what-v851-fixes-standalone-skill-package-self-checks-edge-cases-patch)
- [What v8.5.0 adds — variance attribution & forecast + release-readiness evidence pack (eight pillars complete)](#what-v850-adds-variance-attribution-forecast-release-readiness-evidence-pack-eight-pillars-complete)
- [What v8.4.0 adds — LLM / Token statistics naming + four six-ledger groups](#what-v840-adds-llm-token-statistics-naming-four-six-ledger-groups)
- [What v8.3.0 adds — T0 Clear, T0 Settle & six data-insight ledgers](#what-v830-adds-t0-clear-t0-settle-six-data-insight-ledgers)
- [What v8.0.0 adds](#what-v800-adds)
- [What v7.0.0 adds](#what-v700-adds)
- [What v6.0.0 adds](#what-v600-adds)
- [Cross-industry by design (360 lines, one core)](#cross-industry-by-design-360-lines-one-core)
- [Components](#components)
- [Capability modules (`modules/`, v8.5.0 suite)](#capability-modules-modules-v850-suite)
- [Usage examples](#usage-examples)
- [Boundaries](#boundaries)
- [中文说明](#中文说明)

</details>

## What it does

Cross-verifies six universal dimensions — account connection, entity index,
asset integrity, manifests and reports, scope layers, and ownership & compliance
— under **four ledgers** (Entitlement / Entity / Asset / Compliance) × **four
layers** (Real-Time Clear → Reconcile → Real-Time Settle → Evidence). Produces
reproducible Markdown, CSV, JSON and self-contained HTML dashboards, plus a
tamper-evident chained SHA-256 audit log.

## What v8.7.0 changes — verifiable trust chain, ops diagnostics & overseas-grade boards

Minor release on top of 8.6.4: the updater now verifies an independent offline Ed25519 release signature, the package ships read-only ops diagnostics and a single pre-release consistency gate, and all user-side boards match the website's overseas-release visual standard. Reconciliation results, the audit chain, the 13 MCP tools and all output file names are unchanged.

- **Offline Ed25519 trust anchor (`modules/trust_chain/`)**: `release_manifest.json` (`allways-release-manifest/1`) with asset SHA-256 / edition / profile / `minimumUpdatableVersion` / `keyId`, signed canonically as `release_manifest.json.sig`. Pinned `k1`/`k2` public keys with rotation policy; strict RFC 8032 checks; missing signature, tampered manifest or asset, revoked key and empty anchors are refused with no legacy fallback. 8.6.x clients keep legacy digest checks and report `upgrade_client_for_signed_trust`.
- **Read-only ops diagnostics**: `--doctor` (install shape, fixed HTTPS allowlist, trust anchor, journal/history/backups, disk, version consistency and the seven red lines in one screen, zero writes), `--update-history`, `--channel stable|beta`, `--to <version>` and Windows rename retry with auto-restore. `--mirror npmmirror` is opt-in transport only — metadata and integrity always come from the official allowlist, never from the mirror.
- **Pre-release consistency gate**: `tools/pre_release_gate.py` chains feature gate, security baseline, release readiness, version-source alignment, test badge & edition README checks, per-artifact gates and CHECKSUMS; any FAIL blocks packaging.
- **A+ root-cause fixes**: readiness default output no longer contaminates the root, single-edition packages are judged strictly by their own profile, and security scans require alphanumeric boundaries so usernames are not misread as phone numbers.
- **User-side art**: `allways-insight/3.4` + `allways-dashboard/4.0` share the website's 6 skins, embedded Instrument Sans, >=12px text floor, contrast 4.81–7.79:1, skip link / focus-visible / reduced-motion; 24/24 skin x language checks PASS, 0 external requests, 0 overflow across 7 viewports.
- **Tests & release**: full suite **135/135 OK**; version 8.7.0 (`+cn` / `+global`), built 2026-12-30.

## What v8.6.4 changes — one-click update works on every distribution and is trustworthy

Patch release on top of 8.6.3 that removes the measured P0 blockers which made the one-click self-update fail on real distribution packages and hardens its failure semantics. Reconciliation results, the audit chain, the 13 MCP tools and all output file names are unchanged.

- **Distribution profiles (`packageProfiles`)**: `modules/features.json` declares the three shipped shapes — `cn` (`+cn`; omits `mcp.json`, `marketplace/OVERSEAS_READINESS.md`, `editions/**`; allows `CHECKSUMS.sha256`, `RELEASE.json`), `global` (`+global`; adds `TERMS.md`, `marketplace/GLOBAL_SUBMISSION_CHECKLIST.md`) and `npm` (no suffix; omits icons, marketplace docs, `mcp.json`, `editions/**`; allows `README_EN.md`, `package.json`, `.claude-plugin/*`, `.codebuddy-plugin/marketplace.json`, `bin/*`). `feature_gate.detect_package_profile` reads `packageProfile` from `RELEASE.json` or `allwaysPackageProfile` from `package.json`; unknown profiles fail. CN zip, global zip, npm tarball, the source tree and all 16 vendor packages pass the gate with zero problems. `tools/build_editions.py` writes `packageProfile` into `RELEASE.json` and aborts if the gate fails; `tools/build_vendors.py` gates every vendor package.
- **Channel- and edition-aware sources**: `detect_channel()` distinguishes npm installs (`package.json` marker) from zip installs; `current_version()` keeps `+cn` / `+global`. Zip installs update from GitHub Releases only — `+cn` accepts only `..._CN.zip` / `..._国内版.zip`, `+global` only `..._global.zip`; npm installs update from the npm registry only. A release without the matching edition asset is refused (no cross-edition fallback); `source=npm` on a CN/global install is rejected before any network call; `plugin.json` vs `features.json` version drift is refused as `corrupted`.
- **Honest failure semantics**: after the two renames a post-swap validation runs (version, edition, required files, feature gate, `six_check.py --help` smoke test ≤ 6 s); failure moves the new tree aside and restores the previous tree (`postcheck_failed`, `restored=true`). A journal written before the first rename lets `recover()` restore a held tree, finish a valid swap or roll back a broken one on the next run. A cross-process file lock makes concurrent updates return `busy` (HTTP 409 on the bridge).
- **Backups, rollback, prune**: backups live in `.allways_update_backups/<sha1(realpath root)[:8]>/` per install (newest 5 kept) with `history.jsonl`; `--list-backups` / `rollback --to <version>` (also `--rollback-to`) pick any listed backup; files matched by the old manifest but removed from the candidate are pruned, kept in the backup and reported.
- **CLI**: `--update-dry-run`, `--target-version <v>` + `--allow-downgrade`, `--list-backups`, `--rollback-to <v>`; `--check-update` exits `10` when an update is available (`0` latest, `1` failure); read-only installs fail fast (`readonly`); a SkillHub flat skill package is refused with manual instructions (`unsupported_layout`).
- **Bridge hardening**: every `POST` needs the per-session token (`X-AllWays-Token` or JSON `token`) and an exact same-origin `Origin`; `Origin: null` and foreign origins get `403` (also on `/health`), missing/wrong tokens `401`, CORS is echoed only for the allowed origin (never `*`), ports 47653–47662 are tried in order, `POST /update` accepts `update|rollback|check|status`, and `GET /board` serves the board from the bridge origin.
- **Board UI**: shows source, asset, size, edition and a release-notes excerpt; falls back to the bridge `check` when the registry read fails; updates `D.current` and reveals "Restore previous version" after an update.
- **SemVer & retries**: SemVer 2.0.0 pre-release precedence; metadata retried once, 4xx (except 429) not retried.
- **Tests**: `TestSelfUpdate` expanded and a new `TestUpdateDistributions` class builds real CN / global archives (current and candidate) and runs end-to-end updates on CN zip, global zip and npm tarball trees, plus cross-edition refusal, SkillHub rejection, journal crash recovery, post-swap auto-restore, lock busy, read-only, target/downgrade, rollback-to, retry policy, bridge token / Origin-null / 409 and CLI options. Full suite **110/110 OK**.
- **Release**: version 8.6.4 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt, built 2026-12-29.

## What v8.6.3 changes — one-click self-update, English-locale output, portable paths

Patch release on top of 8.6.2 that packages the opt-in self-update, the English-locale output fixes and portable relative paths. Reconciliation results, the audit chain, the 13 MCP tools and all output file names are unchanged.

- **`modules/updater.py`** (stdlib only): `check` → `download` → verify sha256 / sha512 (npm integrity) / sha1 → safe extract (single top folder stripped, `..`/absolute paths rejected, symlinks skipped, size & file-count caps) → keep only shipped plugin files → stage a copy → pre-run the candidate's own `feature_gate.py check_package` → back up the current tree (`../.allways_update_backups/<name>-<version>-<stamp>.zip`, newest 5 kept) → atomic swap with automatic restore if the second rename fails. `rollback` restores the latest backup after the same gate pre-check. `apply(..., dry_run=True)` previews without writing.
- **Dual sources with fallback**: `npm` (`allways-six-way-reconcile-mcp` latest metadata, fast single JSON) first in `auto`, `github` Release assets (`AllWays_Reconcile_Board_v<ver>_global.zip` with its `sha256` digest) as fallback with a longer timeout; an explicit `--update-source github|npm` queries only that source. Fixed HTTPS allowlist, redirects re-validated, non-standard ports refused.
- **CLI**: `six_check.py --check-update | --update | --rollback-update` (read-only check by default; `--update-source auto|github|npm`; respects `--format json` / `--locale`) and `--update-bridge [--bridge-port 47653] [--open-board <html>]` to start the loopback update bridge. These explicit flags short-circuit before any reconciliation and touch no workspace files.
- **User-side button**: the insight board (`render_insight.py`) and the dashboard (`render_dashboard.py`) embed an "一键更新 / One-click update" chip and dialog. Clicking it is the only time the page touches the network: it reads the npm registry metadata in the browser, and the download / verify / replace runs through the local bridge at `127.0.0.1:47653` (loopback only, `Host` + `Origin` + custom header checks, JSON body ≤ 4 KB, one operation at a time). If the bridge is not running, the dialog falls back to copying one command: `python3 skills/six-way-reconcile-dashboard/scripts/six_check.py --update`.
- **Honest network boundary**: `modules/netsec_guard.py` keeps `networkImports = 0` and now reports the single reviewed exception (`modules/updater.py`) as `reviewedNetworkImports` / `networkAllowlist` in its JSON and Markdown. Pages remain single-file, zero-network at rest; nothing polls, nothing runs in the background, no telemetry and no credentials.
- **Tests**: `TestSelfUpdate` (12 tests, fake `fetch` only — no real network): version ordering, allowlist guard, npm→GitHub fallback and timeouts, digest mismatch, archive traversal / symlink / bad archive rejection, shipped-file filtering, full apply → rollback on a copied plugin, checksum + gate rejection, dry-run / up-to-date, bridge guardrails (health, CORS preflight, 400/403/413/415, JSON forwarding), HTML fragments contain no `http://` / `<script src>`, CLI no-backup rollback. Full suite **86/86 OK**.
- **English-locale output**: the dimension-5 measured line no longer embeds the Chinese classifier (`A3 / B1 + B3 4 / C0 / D1` → plain English); dimension-6 ownership cues use the new per-profile `complianceCuesEn` list (9 industries + universal); the security advice line uses `titleEn`.
- **Portable workspace path**: with a relative workspace argument, the summary `base`, the audit-log `workspace`, the Markdown "Workspace" row, the dashboard header and the security block echo the relative path as given; `security.source.root` keeps only the plugin directory name.
- **Docs & case**: README (zh + en) first screen and `docs/index.html` hero link to the one-page case `docs/case-quickstart.html`; `examples/README.md` reproduce command corrected (Chinese fixture runs with the default zh locale; use `examples/quickstart-finance-en` with `--locale en`).
- **Release**: version 8.6.3 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt and republished, built 2026-12-29.

## What v8.6.2 changes — insight board v3.3 (run-detail table, 17-term glossary, unclipped KPI labels)

A presentation + docs patch for the panoramic insight board (`allways-insight/3.3`). Reconciliation results, the audit chain, the 13 MCP tools and every output file name are unchanged.

- **Run-detail table**: under the trend chart, a collapsible `<details id="runsDetail">` (`#runsTable`) lists the same audit events as the chart — `# / time / pass / warn / fail / risk / elapsed (s)` — with zh/en labels and a footnote (`—` marks older events without a recorded risk tier).
- **Glossary 9 → 17 terms** (zh/en): six per-dimension definitions (connection, entity index, asset integrity, reports, scope layers, ownership), T0 clearing batch / voucher chain and security risk tier; the old "six-way tie-out" entry now reads the product slogan.
- **No clipped KPI labels**: `.kpi-lab` / `.kpi-sub` wrap (`white-space:normal; overflow-wrap:anywhere`) instead of ellipsizing at 1280 px or on narrow cards.
- **Public assets & docs**: README hero image link fixed (`.png` → `.webp`), v8.6.0 historical section version corrected; screenshots, og card, animated tour and quickstart video recaptured from the 8.6.1 pages; examples and demo pages re-run with the 8.6.2 engine (6 PASS / 0 WARN / 0 FAIL, score 100 / A+, audit chain 9/9, T0 PASS).
- **Release**: version 8.6.2 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt and republished, built 2026-12-28.

## What v8.6.1 changes — unified product copy

A pure copy + packaging patch: reconciliation results, the audit chain, the 13 MCP tools, every output file name and every data structure are unchanged.

- **Unified visible copy**: terminal output, Markdown / CSV / JSON reports and boards, the panoramic insight board (`render_insight.py`), the capability catalog, the plugin description and each edition README now use the product slogan 「T0结清，T0结算，T0数据六维互证数据洞察」; the English verdict line reads `T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified` and no longer falls back to Chinese.
- **Kept on purpose**: output file names (`六相符_*.csv` / `.md` / `.jsonl` / `.html`), search keywords and tags, the English brand name `Six-Way Reconcile`, and the banking term 「日清月结」 — so existing scripts, archives and saved searches keep working.
- **Release**: version 8.6.1 (`+cn` / `+global`); CN / Global / 16-vendor packages and the three npm packages rebuilt and republished, built 2026-12-28.

## What v8.6.0 adds — insight board P0–P4 quality pass (allways-insight/3.2)

v8.6.0 is a quality pass on the panoramic insight board (`render_insight.py`), driven by a vendor-client screenshot review against top-10 plugin benchmarks. Reconciliation results, the audit chain, the 13 MCP tools and every output file name are unchanged.

| Upgrade | Detail |
|---|---|
| **P0 — anti-break layout** | Grid and card children get `min-width:0`; cards and table cells wrap with `overflow-wrap:anywhere`; `td.dim` drops `nowrap`; tables switch to `table-layout:fixed` with fixed column widths (96px / 132px / 24%); long measured values get `mono-path` + full-text `title`. Injected long-path / hash / long-name regression: 0 KPI overlaps and 0 cell overflows at 1440 / 768 / 390; 72 viewport × theme combinations show 0 overflow. |
| **P1 — conclusion first + transparent basis** | New `#conclusion` bar above the hero states the verdict in one sentence (appending the top two focus dimensions when warnings or failures exist). All six KPI cards carry a basis footnote `.kpi-basis` — a short visible line plus the full explanation in `title`; the line wraps so it is never clipped. |
| **P2 — calm charts & interaction** | The trend chart picks an adaptive `nice_ceiling` y-axis; the full-marks reference line is drawn only when it fits and can be toggled with `#refBtn`; markers use shape + colour dual encoding (circle / diamond / triangle) with a matching legend; every point has `data-tip` + `<title>`, a shared `#chartTip` tooltip serves trend and heatmap cells; the chart is focusable and reads points with arrow keys into `#trendReadout` (`aria-live`). |
| **P3 — export loop + table search/sort** | `#downloadBtn` saves the full report as `T0-insight_<report_id>_<locale>.html`; `#copyJsonBtn` copies the embedded machine-readable `#reportPayload` (11 keys); `#checksSearch` combines with the status filter and shows an empty state; four sortable `th[data-sort]` headers work by click or keyboard and maintain `aria-sort`; print saves and restores filter/search state and opens `<details>`. |
| **P4 — glossary & mobile** | `<details id="glossary">` ships 9 terms in zh/en; `@media (max-width:520px)` gives two-column KPIs, scrollable chart and heatmap, a full-width search field and tighter table padding / widths; print hides tooltips and the readout. Minimum font size stays 11px and the light theme stays at WCAG AA (lowest 4.81:1). |
| **Tests & release** | `tests/test_plugin.py` asserts the v3.2 contract; source suite 67/67 + 9-industry fixture 5/5 = 72/72; Playwright pass: 72 combinations 0 overflow, long-string 3 viewports clean, 0 console errors. Version 8.6.0 (`+cn` / `+global`), built 2026-12-28. |

## What v8.5.5 adds — report-grade insight board (allways-insight/3.1) & renderer-artifact fix

v8.5.5 upgrades the panoramic insight board (`render_insight.py`) and fixes a false "index gap" after re-rendering. Reconciliation results, the audit chain, the 13 MCP tools and every output file name are unchanged.

| Upgrade | Detail |
|---|---|
| **Report-grade controls (allways-insight/3)** | Report fingerprint (`report_id`, first 12 hex of the SHA-256 over the report inputs), copyable redacted summary (10-line zh/en block; clipboard with legacy `execCommand` fallback and a `<dialog>` hand-off), full check table with a five-state filter (all / issue / pass / warn / fail), reference line on the trend chart, methodology notes, `prefers-reduced-motion` support, print stylesheet, skip link, focus rings, ARIA labels and mobile navigation reflow — still 100% self-contained (0 external links, 0 scripts from CDNs). |
| **Art refinement (allways-insight/3.1)** | CSS-only pass with zero DOM/JS change: minimum font size raised from 8.5px to 11px (p10 9.5 → 11px), light-theme text tokens re-tuned so every text pair reaches WCAG AA (lowest 4.81:1; previously 126 failing pairs), fluid `clamp()` type scale, six keyframe animations (switched off under `prefers-reduced-motion`), `text-wrap: balance/pretty`, `scroll-margin-top` for anchors and press feedback. File grows +0.8% (76.4 → 77.0 KB); 64 viewport × theme combinations show 0 overflow. |
| **Renderer-artifact exemption** (`six_check.py`) | D4 used to report freshly rendered boards (`insight-*.html`, `insight_board_*.html`, `six_way_dashboard_*.html`, `T0数据洞察*.html`) as unregistered files whenever they were not listed in `全量落盘总索引.csv`. They are derived views, so they are now exempt like `六相符_看板.html`; any other unregistered file still fails D4. The bundled `examples/quickstart-finance` index also registers its three board HTMLs. |
| **Tests** | New `test_v855_renderer_artifacts_are_self_not_gaps` (render artifacts exempt, stray unregistered file still flagged); source suite **72/72** incl. the 9-industry fixture. |

## What v8.5.3 adds — version-drift guard & preset counts in feature gate

v8.5.3 is a consistency patch: it adds the drift guards that were still missing after the v8.5.2 feature model shipped. Reconciliation results, the audit chain, the tool contract and every output file name are unchanged.

| Guard | Detail |
|---|---|
| **Gate version sync** (`modules/feature_gate.py check`) | Compares `features.json` `pluginIdentifier` / `pluginVersion` with `.codebuddy-plugin/plugin.json`; a mismatch fails the check (exit 1) instead of shipping silently. Also validates `recommendedPreset` exists, rejects duplicate `mcpTools` / `catalogEntries` inside one feature, and fails when a declared `files` pattern matches no shipped file. |
| **Preset surface counts** | `check` now resolves every preset and reports its real surface — `minimal 12/4/5 · standard 16/7/9 · full 22/13/16 · publisher 16/7/9` (features / MCP tools / catalog entries) — in text (`presets resolved …`) and `--json` (`version`, `presets`). |
| **Readiness drift guards** (`modules/release_readiness.py`) | The `manifest` check validates `modules/features.json` (schema, identifier, version, preset names) and appends `feature gate 22 (12 fixed + 10 optional)` to its detail; the `editions` check now also verifies `editions/{cn,global}/listing.json` and `marketplace/listing.json` `pluginVersion` against the core version (catalog already checked its own). |
| **Tests** | Two new acceptance cases: clean `check --json` (version in sync + preset counts), manifest-drift rejection via `--manifest`, and readiness FAIL on `features.json` / `listing.json` drift (source suite **71/71** incl. 9-industry fixture). |

```bash
python3 modules/feature_gate.py check
# feature gate check: PASS … version: manifest 8.7.0 / plugin.json 8.7.0 (in sync)
# presets resolved (features/tools/catalog): minimal 12/4/5 · standard 16/7/9 · full 22/13/16 · publisher 16/7/9
```

## What v8.5.2 adds — feature gate & metadata consistency

v8.5.2 declares the shipped surface as a feature model (fixed operations-essential base + user-selectable add-ons) and fixes the count / version drift found in a full package audit. Reconciliation results, audit chain and output file names are unchanged.

| Upgrade | Detail |
|---|---|
| **Feature gate** (`modules/feature_gate.py` + `modules/features.json`, schema `allways-features/1`) | **12 fixed features** — six-way core, baseline drift, industry profiles, XLSX reader + declarative rules, audit chain, embedded security baseline, basic dashboard, CI gate, package compliance, the feature gate itself, MCP stdio skeleton and the **opt-in one-click self-update** (`modules/updater.py`) — are always on and can never be disabled. **10 optional features** — context suite (`ctx-ledger`, `ctx-fold`, `ctx-inspect`, `workbench`), `security-audit`, `t0-ledger`, `variance-attribution`, `release-readiness`, `capability-catalog`, `insight-board` — can be added or removed by the user. |
| **Presets & profile** | `minimal` 11 features / 4 MCP tools / 5 catalog entries · `standard` (recommended start) 15 / 7 / 9 · `full` (**default**, identical to 8.5.1 behaviour) 21 / 13 / 16 · `publisher` 15 / 7 / 9. Pick a set with `<workspace>/.allways_features.json` (`allways-features-profile/1`: `preset` + `enable` + `disable`) or `ALLWAYS_FEATURES_PROFILE=minimal|standard|publisher|full|<profile.json>`. Enabling `ctx-fold` pulls in `ctx-ledger`; disabling `ctx-ledger` also disables `ctx-fold`; disabling a fixed feature exits 2. |
| **MCP enforcement** | `mcp/server.py` resolves the active profile: `tools/list` returns only enabled tools and `tools/call` answers `isError` for a disabled one. `tools/list` reads `ALLWAYS_FEATURES_PROFILE` / `ALLWAYS_FEATURES_WORKSPACE`; `tools/call` additionally honours `<workspace>/.allways_features.json`. An invalid profile falls back to the full surface with a stderr warning instead of crashing. |
| **Metadata consistency (D1–D5)** | The panoramic insight board is now catalog entry **16** (`insight-board`, 14 CLI + 2 MCP) and is listed in `SKILL.md`; `render_insight.py`'s tool list covers all thirteen tools; stale "nine / ten / eleven tools" and "fifteen capabilities" claims were corrected in both listings, edition manifests, vendor matrices, `SECURITY.md`, `modules/README.md`, `mcp/README.md` and `tool-contract.md`; `profiles/industries.json` carries the current version; `tools/build_vendors.py` and `tools/build_official_pr.py` read the version from `.codebuddy-plugin/plugin.json` instead of hard-coding it. |
| **Tests** | New acceptance coverage for feature-gate resolution, profile files, dependency closure, fixed-feature rejection, MCP tool filtering / rejection, panoramic insight board rendering (missing summary, normal summary, T0 ledgers, zh/en) and the 16-entry catalog. |

```bash
python3 modules/feature_gate.py presets                        # compare presets
python3 modules/feature_gate.py resolve --preset standard      # effective tools / catalog / files
python3 modules/feature_gate.py resolve --preset minimal --enable context-suite --save .allways_features.json
python3 modules/feature_gate.py check                          # manifest vs package (22 features, 62/62 files, 13/13 tools, 16/16 entries)
```

> The gate only changes exposure (CLI entry points, MCP tools, catalog entries). It never deletes files, edits data or alters reconciliation results; trimming the install payload at build time stays a later, separate step.

## What v8.5.1 fixes — standalone skill package self-checks & edge cases (patch)

v8.5.1 is a patch release: no new capability, no changed data formats or tool contracts. It fixes issues found when the flat standalone skill package (the SkillHub / WorkBuddy / ADP form) ran self-checks on itself:

| Fix | Before | After |
|---|---|---|
| `ctx_fold.py unfold` on a tampered blob in text mode | `TypeError` traceback, exit 1 | single-line error on stderr (zh/en), exit 3; `--json` still reports `verified=false` with exit 3 |
| `variance_attrib.py` with 0 variance rows | attribution rate `1.0` (looked like 100%) | JSON `null`, Markdown `N/A（0 条差异）` / `N/A (no variances)`, CLI `rate N/A`; `--init-sample` prints the rerun hint |
| `pluginVersion` inside a standalone skill package | `0.0.0` (modules only read `.codebuddy-plugin/plugin.json`) | resolves via `version.json` fallback → real version in every module and `six_check.py` |
| `catalog.py check` / `release_readiness.py` on the standalone skill layout | catalog exit 1 (missing flat paths, MCP server not bundled); readiness 30/100 D blocked | layout-aware: catalog exit 0 (`standalone skill layout: 2 MCP entry(ies) not bundled`), readiness 90/100 A conditional, 100/100 A+ with checksums + tests evidence; plugin-tree output unchanged |
| Documentation drift | `modules/README.md` said 9 entries / 7 CN | corrected to 15 entries: 13 CLI + 2 MCP (13 CN / 15 Global), new semantics documented |
| ZIP timestamps | hard-coded only | still deterministic by default, overridable via `SOURCE_DATE_EPOCH` (falls back when < 1980) |

## What v8.5.0 adds — variance attribution & forecast + release-readiness evidence pack (eight pillars complete)

v8.5.0 delivers the two formerly reserved function classes (⑦ and ⑧), so all eight function pillars are now bundled, tested and shipped locally.

| Upgrade | Detail |
|---|---|
| **Variance root-cause attribution** (`modules/variance_attrib.py`, MCP `variance_attribution`, catalog `variance-attrib`) | Reads declarative-rule and T0 other-ledger variance CSVs plus optional T0 context (`T0清结_六本账.json`) and attributes every row deterministically: `duplicate_entry`, `missing_on_right`, `missing_on_left`, `timing_or_deadline`, `rounding`, `unit_scale`, `billing_classification`, `data_quality`, `rule_error`; `amount_mismatch` / `unclassified` stay explicitly **unattributed**. Each row carries confidence, absolute variance and evidence codes; causes aggregate by absolute amount with share, confidence and recommended action; attribution rate is reported by amount and by count |
| **Bounded trend forecast** | Ordinary least-squares linear trend on a daily variance series (≥3 points) with slope/day, in-sample MAE / RMSE / MAPE, residual std, one-step holdout error and a 90% prediction interval; fewer than 3 observations yields `forecast.available=false` with a reason — never a fabricated forecast. Statistical extrapolation on local data only; not a trained ML model and not a guarantee |
| **Release-readiness audit** (`modules/release_readiness.py`, MCP `release_readiness`, catalog `release-readiness`) | Nine weighted local checks (weights total 100): manifest 15 · dual editions 10 · catalog 10 · MCP tool contract 15 (loads `mcp/server.py` locally, verifies tool count, unique names, annotations, `HANDLERS` parity) · documentation & MIT license 10 · offline source baseline 10 · checksum verification 10 · test evidence 10 · package hygiene 10 → 0-100 score, grade A+/A/B/C/D and verdict `ready` / `conditional` / `blocked` |
| **Compliance evidence pack** | Writes `<out>.md` + `<out>.json` (and optional deterministic `<out>.zip`) with per-check details and a SHA-256 evidence index; supplied `--checksums` / `--tests` evidence must pass, and **omitted evidence is WARN, never PASS**. Clearly a self-assessment and evidence-collection aid — not a certification, legal opinion, penetration test or marketplace approval |
| **Surfaces** | MCP **thirteen tools** (adds `variance_attribution` and `release_readiness`), catalog **fifteen capabilities**, `--init-sample` deterministic variance/series samples (10 rows covering the taxonomy + 8-day series), CLI/MCP docs and schema IDs `allways-variance-attribution/1` / `allways-release-readiness/1`; all local, zero network, zero credentials, zero telemetry |

**Roadmap — 八功能全部落地**: ① T0清 / T0结 + 六本数据洞察账本 ② 分层上下文账本 ③ 可逆折叠 + 上下文透视 ④ 离线侧栏工作台 ⑤ 能力目录 + 市场 feed ⑥ 离线网络安全体检 ⑦ 差异根因归因与预测 ⑧ 发行就绪度与合规证据包 — all eight function pillars are delivered as of v8.5.0 and will keep iterating together; no reserve item remains unshipped, and no capability beyond local, deterministic, offline operation is claimed. 中文：**八大功能全部落地，后续持续同步迭代**。

## What v8.4.0 adds — LLM / Token statistics naming + four six-ledger groups

**Naming upgrade**: every T0 ledger display name now follows mainstream LLM-vendor Token statistics (OpenAI, Anthropic, Gemini, DeepSeek usage fields) and the DSH-ecosystem stats panels (Billion Context, DSH context, Better Sidebar, DSH market: Token stats, Latency stats, Invocation stats, Cost stats). Legacy keys stay as aliases and output file names are unchanged.

| Upgrade | Before → After | Detail |
|---|---|---|
| **Six T0 data-insight ledgers** | 事件账 → **Token 消耗账** `token_consumption` · 清分账 → **Token 清分账** `token_breakdown` · 结算账 → **费用结算账** `cost_settlement` · 头寸账 → **配额头寸账** `quota_position` · 凭证账 → **调用凭证账** `call_voucher` · 差异账 → **未归属差异账** `unattributed_variance` | `ledgers[]` gains `alias` / `aliases`; bank tie-out roles kept (账账·总账 / 账账·明细 / 账款 / 账实 / 账据 / 账表); report shows a `Key` column |
| **Token 构成六本账** (`token_mix`, Token 统计) | — | `input_tokens` 输入账 · `output_tokens` 输出账 · `tool_tokens` 工具账 · `cache_read_tokens` 缓存命中账 · `cache_write_tokens` 缓存写入账 · `unattributed` 未归属账 |
| **耗时六本账** (`latency`, 耗时统计) | — | `model_wait` 模型等待账 · `thinking_time` 模型思考账 · `output_time` 模型回复账 · `tool_args_time` 工具参数账 · `tool_exec_time` 工具执行账 · `other_overhead` 其他开销账 |
| **调用六本账** (`invocation`, 调用统计) | — | `sessions` 全部会话账 · `turns` 轮次账 · `model_calls` 模型调用账 · `tool_calls` 工具调用账 · `skill_loads` 技能加载账 · `command_runs` 命令执行账 |
| **费用六本账** (`cost`, 费用统计) | — | `input_cost` 输入费用账 · `output_cost` 输出费用账 · `cache_read_cost` 缓存读费用账 · `cache_write_cost` 缓存写费用账 · `tool_cost` 工具费用账 · `cost_variance` 费用差异账 |
| **Groups in `t0_ledgers.json`** | pairs only → optional `groups` | Each group maps six slot names to `pairs[].id`; per-group PASS/WARN/FAIL; missing slot → `other_group_incomplete` WARN (evidence gating); unknown group / slot / missing pair → FAIL; explanations downgrade group variances to WARN |
| **Sample & board** | — | `--init-sample` adds 8 usage ↔ bill sample files (tokens / latency / calls / cost); sample declares 4 groups × 6 slots + orders ↔ receipts (25 rules, all PASS); insight board T0 panel shows four group cards with slot status chips and a group summary row |

## What v8.3.0 adds — T0 Clear, T0 Settle & six data-insight ledgers

**Underlying logic**: the bank / financial-institution accounting doctrine 「**日清月结**」 (daily clearing, monthly settlement, six-way tie-out), upgraded to **T0清 · T0结 · T0六本数据洞察账本 · 其他数据六本账本相符** (also known as **T0数据洞察**).

| Upgrade | Bank doctrine → T0 | Detail |
|---|---|---|
| **T0清** (`modules/t0_ledger.py`) | 日清 → T0 second-level clearing | Events keyed by `event_id`: an identical replay is applied once (`duplicates` counted, double-charge = 0); conflicting payloads for one id reject the whole group; reversals (`reversal_of`) must be same account, opposite direction, equal amount and single-use; deterministic clearing batch `T0C-YYYYMMDD-xxxxxxxx` |
| **T0结** | 月结 → same-day settlement | Settlement lines tie out per account, or per clearing batch when every valid line carries `batch`: `unsettled` / `settlement_excess` reported per scope; settlement dated after the clearing date is flagged `t0_late_settlement`; every line gets a hash-chained voucher `T0V-YYYYMMDD-0001-xxxxxxxx` (chain + total re-verified) |
| **T0 六本数据洞察账本** | T0结清，T0结算，T0数据六维互证数据洞察 → six insight ledgers | 事件账 (账账·总账) · 清分账 (账账·明细) · 结算账 (账款) · 头寸账 (账实) · 凭证账 (账据) · 差异账 (账表); each ledger carries a PASS / WARN / FAIL status and its tie-out statement |
| **其他数据六本账本相符** | 内外账相符 | `t0_ledgers.json` (`allways-t0-ledgers/1`: key + amount or qty×unit + tolerance) declares any number of other ledger pairs (orders ↔ receipts, stock ↔ shipments …), evaluated by `reconcile_rules`; variances join the variance ledger |
| **Evidence gating & privacy** | No invented PASS | Missing settlement / balance / other-ledger evidence yields WARN; `t0_explanations.*` turns blocking fails into explained notes; `--redact` masks accounts / biz ids / settlement ids; `--sample`, `--init-sample`, `--strict`, `--no-audit` |
| **Surfaces** | — | CLI `modules/t0_ledger.py`, MCP tool `t0_ledger` (11th tool), T0 section in `render_insight.py`, catalog capability `t0-ledger` (13 capabilities); boundary: local record reconciliation only — no money moves, no platform API, no invented event stream |

## What v8.0.0 adds

v8.0.0 adds an offline **network & data security audit** and **16-vendor distribution-grade packaging**.

| Addition | Detail |
|---|---|
| Network-security baseline (`modules/netsec_guard.py`) | AST scan of bundled runtime scripts: 0 network client imports, 0 dynamic code execution (`eval`/`exec`/`os.system`), `subprocess` only in three disclosed allowlisted files (`mcp/server.py`, `modules/workbench.py` read-only git, `scripts/run_checks.py` CI gate), 0 hard-coded credential literals, 0 sensitive filenames |
| Workspace leak scan (masked) | Bounded text scan for private keys, cloud/API tokens, JWTs, password assignments, Chinese resident IDs, bank cards, mobile numbers, e-mails and `.env`/key filenames. Hits keep only type, file, line and `••••[length]` — raw values are never printed, written or stored; risk level high / medium / low |
| Recommendations & compliance map | 10 engineering recommendations with PRC Cybersecurity Law / Data Security Law / PIPL references and overseas expectations (GDPR Art.5/25, OWASP ASVS), plus explicit boundaries: not a penetration test, not legal advice, not a compliance certificate |
| `--security-report` + summary `security` | `six_check.py` always records a `security` block (source baseline + bounded workspace scan, 120 files / 128 KB) in `_six_check_summary.json` and stdout `SECURITY risk=…`; `--security-report` writes `六相符_网络安全体检.md`; the dashboard shows posture and a risk banner; `catalog.py` lists `netsec-guard` (12 entries) |
| MCP `security_audit` (10th tool) | Offline audit over MCP; `report=true` writes the Markdown report; `max_files` 50–1000; masked output only; workspace-bound |
| 16-vendor distribution packages (`tools/build_vendors.py` + `tools/vendors.json`) | Per-vendor zip with the full edition payload plus adapter: Claude Code plugin (`.claude-plugin/plugin.json` + `marketplace.json` + `.mcp.json` + Claude skill zip), Gemini CLI extension (`gemini-extension.json` + `GEMINI.md`), OpenAI-compatible tool schemas (Chat Completions + Responses), Amazon Bedrock Converse `toolConfig`, generic MCP stdio config + `AGENTS.md`; tool schemas generated live from `mcp/server.py` (13 tools) |
| Vendors covered | Anthropic (Claude), OpenAI (GPT / ChatGPT), Google DeepMind (Gemini), xAI (Grok), Alibaba (Qwen), DeepSeek, ByteDance (Doubao), Moonshot (Kimi), Zhipu (GLM), Tencent (Hunyuan), Baidu (ERNIE), Huawei (Pangu), Meta (Llama / Muse), Mistral AI, NVIDIA (Nemotron), Amazon (Nova) — 8 overseas (Global) + 8 domestic (CN), reproducible zips with `CHECKSUMS.sha256` and `VENDOR.json`; see `marketplace/VENDOR_MATRIX.md` |
| Official CodeBuddy market PR bundle (`tools/build_official_pr.py`) | Offline builder for a PR against `https://cnb.cool/codebuddy/marketplace`: `plugins/six-way-reconcile/` from the CN payload (no dev-only files, plain `8.0.0`, concise zh/en descriptions), root `mcp.json` wired with `${CODEBUDDY_PLUGIN_ROOT}`, publisher-supplied HTTPS links (homepage / support / privacy / terms required, repository optional; non-HTTPS and placeholder hosts rejected), patch + PR body + reviewer notes + manifest; `official-pr-bundle-ready` only when the required links are supplied, always `submitted: false`, `listed: false` |
| Honest status | `distribution-package-ready`, `submitted: false`, `listed: false` — prepared packages only; no listing, approval, download figure or vendor endorsement is claimed, and adapters must be re-checked against each vendor's current docs |

## What v7.0.0 adds

v7.0.0 acts on every P0/P1/P2 item from the nine-industry trial review: trust fixes first, then configuration that is actually honoured, then industry depth.

| Addition | Detail |
|---|---|
| Composite primary keys (`entityKeyFields`) | `entityKeyFields` (ordered field list) is the single source of truth; `entityKeyAliases` maps each field to its alias list and `entityKeyNames` is derived from fields + aliases. `six_check` builds a key tuple per entity and per manifest row, so the same `order_id` with a different `sku_id` is no longer a duplicate, while a real duplicate key still fails (`重复主键N`). `catalog check` enforces field ⊆ names and alias ⊆ names |
| Evidence gating | Missing evidence is never a silent PASS: missing inventory/manifest/ownership evidence yields WARN with an explicit "cannot confirm" note; an empty workspace yields P0/W6/F0; `--strict` turns WARN into a non-zero gate. D6 passes only with a real ownership document (length + compliance cues) and unique paths |
| Reverse index check | `ghost = index paths − files on disk` (self/excluded artifacts ignored); any ghost path makes D4 fail and lists example ghosts. The variance CSV is part of the ignore list |
| File roles + recursive discovery + XLSX | Profiles declare `files` role globs (`inventory`, `manifest`, `assetInventory`, `ownership`, `verify`, `syncReport`); discovery prefers top-level, falls back to a shallow walk and `*_sync` / `*同步目录*` folders; `modules/xlsx_lite.py` (stdlib `zipfile` + `ElementTree`) reads the first worksheet's cached values so `.xlsx` inventories and ledgers work natively |
| Scoring industry detection | `groups`, `industry` and per-profile `detect` globs score candidate profiles; ties are reported as `ambiguous` with candidates in the D5 note and `detection` in the summary (`method`, `score`, `candidates`). `--industry` still overrides |
| Multi-layer manifests & duplicate headers | Non-music D2 counts only `A·` layer rows (or all non-empty keys when there is no layer column); manifest rows vs entity tuples are reconciled explicitly (`清单行N≠实体M`). Any row repeating a table's own header in inventory/report/verify/audit/manifest is counted and fails D4 (`重复表头N`) |
| Declarative reconciliation rules | `modules/reconcile_rules.py` (`allways-reconcile-rules/1` → `allways-reconcile-result/1`): `amount` (direct amount or `qty` × `unit`, tolerance) and `date_limit` (max days, optional weekend-only business days) between CSV/XLSX files. Variances are written to `六相符_金额勾稽差异.csv`; `--rules FILE` (workspace-relative) or auto-discovery of `reconcile_rules.json` / `*勾稽规则*.json` |
| `--redact` and `--sample` | `--redact` masks every entity key (hash-prefix tokens `••xxxxxxxx`) across Markdown/CSV/JSON/stdout, account nickname and variance rows; `--sample` marks every output as sample data. Both are recorded in the summary and the audit event |
| 9 profiles deepened to `tested` | Every industry now has `layerLabels`, `ledgers/ledgersEn`, `p0–p2/p0En–p2En`, extended `detect` and asset examples, key fields/aliases and file roles. Status ladder: `configured → tested → verified`; 9 industries are `tested` (fixture-tested), music stays `verified`. `_template.json` + `catalog.py new-industry <key>` scaffold a new profile that passes `catalog check` |
| Stronger magic headers | Magic checks now cover `ofd` (PK zip), `xml`, `eml`, `csv` and `json`; zero-byte files always fail asset integrity |
| Fixtures in tests | `tests/test_industry_trials.py` turns the 9-industry trial scenarios into reproducible tests |

## What v6.0.0 adds

v6.0.0 deepens the context suite around the four DSH ecosystem capability classes it mirrors (see `references/上下文套件对标分析.md`; the Global edition ships `references/context-suite-benchmark.md`):

| Addition | Detail |
|---|---|
| Reversible context fold (`modules/ctx_fold.py`) | `fold` chunks sources and folds each chunk into an extractive digest block (level 1) while keeping the exact text in a content-addressed store under `.allways_ctx/blobs/`; `refold` nests blocks into higher levels (LSM-style); `unfold` verifies SHA-256 and returns exit code 3 on a tampered blob; `search` covers digests plus optional visible files; `status` reports window usage, pressure and integrity |
| Context trend history (`ctx_inspect.py`) | `--track` appends a compact record (tokens, files, pressure, per-category tokens, delta tokens/files) to `.allways_ctx/ctx_history.json`; `--trend` renders the history table in Markdown/JSON; `.allways_ctx` is excluded from workspace scans |
| Workbench 2.0 (`workbench.py`) | Seventh tab `fold` reads the fold store and degrades to an empty state when absent; Ctrl/Cmd+K command palette switches tabs or **copies** CLI recipes (never executes); keys 1–7, `/`, Esc; copy falls back when the async clipboard is unavailable |
| Catalog 2.0 (`catalog.py`) | 9 entries (adds `ctx-fold`); `facets` counts tags/kinds/surfaces; `recommend --query/--tag` ranks bundled capabilities with explicit match reasons; `feed --edition cn|global` emits `allways-market-feed/2` (7 entries for CN, 9 for Global); stricter `check` (slug ids, relative entries, non-empty bilingual summaries/tags) |
| Nine MCP tools (`mcp/server.py`) | Adds `context_fold` (actions `fold/refold/unfold/search/status`) and `track`/`trend` flags on `inspect_context`; workspace-bounded inputs, plain output names, block-id validation, structured errors |
| Docs & tests | Tests grow from 35 to 39: reversible fold + tamper detection + nested refold, tracked trend, workbench fold panel/palette, catalog facets/recommend/feed; English-only Global docs checked |

### v5.0.0 baseline

| Addition | Detail |
|---|---|
| Context ledger 5.0 | `--focus` boosts matching sentences (ranking only, never rewrites); `--merge` carries up to 35% of budget from a prior ledger (`carried: true`, `merged.priorDuplicates`); duplicates removed across all sources |
| Context inspector 5.0 | `--preset 32k/128k/200k/1m`; `total.pressure` levels ok/elevated/high/over; duplicate text groups by SHA-256 with reclaimable tokens; `--format json` prints to stdout |
| Workbench & catalog 5.0 | Workbench adds dark-mode CSS, keyboard shortcuts (1–6, `/`, Esc) and a context snapshot panel; catalog now 8 entries, `--surface` filter, Markdown export, stricter integrity checks |
| Eight MCP tools | Added `context_ledger`, `inspect_context`, `render_workbench`, `capability_catalog`; all paths constrained inside the workspace, bad input returns a clean error |
| Format contract · dedupe · English APIs | `--format md` / `csv` / `json` output matrix is documented and tested (same verdict and exit code in all three); `ctx_ledger` removes duplicate lines across all sources (`dropped.duplicates`); English dashboard API suggestions come from `p0En`–`p2En` in the profile |
| Profile-driven core | Industry profiles now really drive the engine: `detect` globs feed auto-detection, `entityKeyNames` drive the entity-key cross-check on generic `entities` indexes, `layerLabels` rename scope layers per industry, `ledgers` + `p0–p2` drive dashboard ledger names and API suggestions; `_six_check_summary.json` gains a `profile` block |
| Locale-independent drift | Each check row carries a stable ID (`D1.connection` … `D6.ownership`); baseline comparison keys on IDs, so changing `--locale` between runs no longer reports false drift (legacy text-keyed baselines still work); `--fail-on-drift` exits non-zero when new FAIL/WARN appear |
| Single source of version | Every script reads the version from `.codebuddy-plugin/plugin.json`; no hard-coded version strings left in scripts, dashboards or MCP metadata |
| Protocol negotiation | MCP `initialize` echoes only supported protocol revisions (2025-06-18 / 2025-03-26 / 2024-11-05) and falls back to 2025-06-18 otherwise |
| Robustness & wording | Per-run SHA-256 digest cache for `--deep`, safe integer parsing, single-pass index size sum, `.DS_Store` removed, English dashboard no longer mixes Chinese ledger names, listing wording corrected to "15 file types across 10 magic-header families" |

Carried from v4.0–4.2:

| Addition | Detail |
|---|---|
| Baseline drift | `--save-baseline` snapshots a run; `--compare-baseline` reports new FAILs, new WARNs and resolved items against it |
| Zero-auth MCP server | `mcp/server.py` (stdlib only, stdio, JSON-RPC 2.0) with 4 annotated tools: `six_way_reconcile`, `render_dashboard`, `verify_audit_chain`, `list_industry_profiles`; wired via `mcp.json` + `connectors[]` in the Global edition |
| Machine-readable honesty | every industry profile carries `status` (`verified` / `configured` / `framework`); `_six_check_summary.json` exposes `industry_status` |
| Dual editions | one source tree builds a Chinese-first Domestic (CN) edition and an English-first Global edition; each package carries `CHECKSUMS.sha256` + `RELEASE.json` and is reproducible byte-for-byte |
| Measured performance | `marketplace/BENCHMARK.md`: synthetic 2,000-asset workspace, light + deep + drift + dashboard + audit timings (see file for environment) |

## Cross-industry by design (360 lines, one core)

| Generic dimension | Music (first verified) | E-commerce | Finance | SaaS | Healthcare |
|---|---|---|---|---|---|
| Connection | account + points | shop + deposit | subject + balance | tenant + quota | clinic + credits |
| Entity index | groups / `songId` | `order_id` / SKU | account / txn | subscription / usage | visit / order |
| Asset integrity | WAV / MP3 | invoice / image | receipt / contract | bill / SLA report | report / prescription |
| Reports | 55/55 sync flags | order-invoice list | statement tie-out | usage-bill list | fee detail |
| Scope layers | internal/local/sync | platform/self/offline | book/clearing/regulator | billing/CRM/finance | HIS/EMR/insurance |
| Ownership | lyric & review evidence | licence & invoice | contract & suitability | terms & audit log | consent & privacy |

10 built-in profiles ship in `profiles/industries.json` (music, e-commerce,
finance, SaaS, logistics, healthcare, content, manufacturing, education,
government). Adding another industry = add one profile entry (3 steps in
`references/360行业适配指南.md`). Each profile now carries `detect` (workspace
auto-detection globs), `entityKey` + `entityKeyNames` (primary-key aliases used
by the entity-index cross-check), `layerLabels` (redefinable scope-layer names),
`assetExamples`, `complianceCues` and `p0–p2` API suggestions — the core reads
all of them. Profiles follow a four-level ladder: `framework` (universal
fallback), `configured` (untested), `tested` (fixture-tested) and `verified`
(real reconciled evidence). Only **music is `verified`**; the nine configured
industries are `tested` (fixtures in `tests/test_industry_trials.py`), which is
not proof of production use.

## Components

| Component | Purpose |
|---|---|
| Skill `six-way-reconcile-dashboard` | Bilingual triggers, workflow, honest boundary handling |
| `scripts/six_check.py` | Six-way check, `--industry`, `--deep` SHA-256, `--strict` CI gate, baseline drift, `--rules`, `--redact`, `--sample`, `--security-report`, chained audit log |
| `scripts/render_dashboard.py` | Self-contained HTML dashboard with `--locale zh\|en\|bilingual` and industry badge |
| `scripts/verify_audit.py` | Offline SHA-256 hash-chain verification |
| `scripts/run_checks.py` | One-command CI gate (validation + tests + live check + dashboard + audit + editions) |
| `scripts/render_insight.py` | Panoramic insight board (catalog entry `insight-board`): summary + audit + context + T0 fused into one self-contained HTML page |
| `modules/feature_gate.py`, `modules/features.json` | Fixed (11) vs user-selectable (10) feature gate with presets, profile file and MCP tool filtering |
| `modules/ctx_ledger.py`, `ctx_fold.py`, `ctx_inspect.py`, `workbench.py`, `catalog.py` | Context ledger, reversible context fold, context inspector, offline sidebar workbench, capability catalog |
| `mcp/server.py`, `mcp/README.md` | Optional zero-auth MCP stdio server (Global edition via `mcp.json` wired with `${CODEBUDDY_PLUGIN_ROOT}`; also wired in the official CodeBuddy market bundle) |
| `profiles/industries.json` | Industry adaptation layer with machine-readable `status` |
| `modules/xlsx_lite.py`, `modules/reconcile_rules.py` | Stdlib XLSX first-sheet reader; declarative amount / date-limit rule engine |
| `modules/netsec_guard.py` | Offline network-security baseline (AST) + masked workspace PII/secret scan + compliance-oriented recommendations (`--json`, `--report`, `--strict`) |
| `modules/t0_ledger.py` | T0清 / T0结 / T0 六本数据洞察账本（Token 命名：Token 消耗账 / 清分账 / 费用结算账 / 配额头寸账 / 调用凭证账 / 未归属差异账）/ 其他数据四组六本账（Token 构成 / 耗时 / 调用 / 费用）+ 任意账本对相符: idempotent clearing, settlement tie-out, hash-chained vouchers, six ledger CSVs + report, group tie-out |
| `tools/build_vendors.py`, `tools/vendors.json` | 16-vendor distribution packaging (Claude / Gemini / OpenAI-compatible / Bedrock / generic MCP) + `marketplace/VENDOR_MATRIX.md` |
| `tools/build_official_pr.py` | Official CodeBuddy market (`cnb.cool/codebuddy/marketplace`) PR bundle builder: plugin tree + marketplace entry + patch + PR body + reviewer notes + manifest; refuses non-HTTPS or placeholder links |
| `references/360行业适配指南.md`, `references/财务逻辑与接口建议.md` | 360-line mapping; four-ledger logic and P0–P2 API asks |
| `tests/test_plugin.py`, `tests/test_industry_trials.py`, `tests/CASES.md` | Positive + negative acceptance cases incl. MCP, editions and nine-industry fixtures |
| `editions/cn`, `editions/global`, `tools/build_editions.py` | Dual-edition overlays and reproducible release builder |
| `tools/benchmark.py`, `marketplace/BENCHMARK.md` | Synthetic performance benchmark |
| `LICENSE`, `SECURITY.md`, `PRIVACY.md`, `CHANGELOG.md` | Compliance skeleton |
| `marketplace/listing.json`, `marketplace/OVERSEAS_READINESS.md` | Listing metadata and benchmark matrix |
| `ai.workbuddy/assets/icon.svg` | Six-node hexagon with check mark |

No external connector is enabled in the base/Domestic form, no credentials are
required, and there are no network calls. Runs fully locally with Python 3
standard library.

## Capability modules (`modules/`, v8.5.0 suite)

Five capability classes, two reconciliation helpers (v7), one security guard
(v8), the T0 clearing/settlement ledger engine (v8.3/v8.4) and the v8.5
variance-attribution and release-readiness pillars are bundled as independent
Python standard-library implementations (no third-party code; no affiliation
with the DSH ecosystem plugins whose capability classes they mirror — see
`modules/README.md`):

| Module | Capability class | What it does |
|---|---|---|
| `modules/ctx_ledger.py` | long-session context compression | Extractive layered digest (L3 digest / L1 facts / L2 narrative) inside a token budget, every kept line keeps `[source:line]` provenance, deterministic, never rewrites sources |
| `modules/ctx_fold.py` | reversible layered context fold | `fold` / `refold` / `unfold` / `search` / `status`: extractive digest blocks, exact originals in a content-addressed store, SHA-256-verified restore, nested levels, window usage and pressure |
| `modules/ctx_inspect.py` | context dashboard | Tokens per category, top contributors, budget fit, latest verdict, audit actors, snapshot-to-snapshot evolution (`--save-snapshot`, `--compare`) and opt-in tracked history (`--track`, `--trend`) |
| `modules/workbench.py` | sidebar workbench | One self-contained offline `工作台侧栏.html`: files + preview, reconciliation rows + drift, audit trail, fold panel, read-only Git panel, third-party tabs via `sidebar.tabs.json`, dark mode and a copy-only command palette (Ctrl/Cmd+K) |
| `modules/catalog.py` + `modules/catalog/catalog.json` | plugin market browse | Browse / search / facets / recommend / integrity-check bundled capabilities (including profile key-field consistency) and scaffold new industry profiles (`new-industry`); export per-edition listing excerpts and a schema-2 local feed (`export`, `feed --edition cn\|global`) |
| `modules/xlsx_lite.py` | spreadsheet ingest | Reads cached cell values of the first worksheet in `.xlsx` (shared strings, inline strings, basic numbers/booleans) for inventories and rule inputs |
| `modules/reconcile_rules.py` | declarative tie-out | Amount (amount or qty × unit, tolerance) and date-limit rules with per-row variance rows and bilingual labels |
| `modules/t0_ledger.py` | T0 clearing & settlement ledgers | **T0清** (idempotent clearing by `event_id`, duplicate blocking, same-day reversals, batch `T0C-…`), **T0结** (same-day settlement tie-out per account / batch, hash-chained `T0V-…` vouchers), **six Token-named T0 data-insight ledgers** (Token Consumption `token_consumption` / Token Breakdown `token_breakdown` / Cost Settlement `cost_settlement` / Quota Position `quota_position` / Call Voucher `call_voucher` / Unattributed Variance `unattributed_variance` ↔ 账账 / 账款 / 账实 / 账据 / 账表) and **other data ledgers** via `t0_ledgers.json` (`pairs` + four six-slot groups `token_mix` / `latency` / `invocation` / `cost`) |
| `modules/netsec_guard.py` | network & data security audit | Source baseline (no network imports at rest; the single reviewed exception `modules/updater.py` is reported as `reviewedNetworkImports`; no dynamic execution, subprocess allowlist) + bounded workspace scan for keys, tokens, passwords, IDs, bank cards, phones and e-mails with masked hits, risk level and compliance-oriented recommendations |
| `modules/variance_attrib.py` | variance root-cause attribution & forecast (v8.5) | Deterministic attribution of variance rows into 9 structural causes + explicit unattributed residuals, aggregation by absolute variance, and an OLS linear-trend forecast with MAE/RMSE/MAPE, holdout error and 90% prediction interval (`allways-variance-attribution/1`) |
| `modules/feature_gate.py` + `modules/features.json` | fixed / optional feature gate (v8.5.2) | Declares 12 fixed + 10 optional features with presets `minimal` / `standard` / `publisher` / `full`; resolves `<workspace>/.allways_features.json` or `ALLWAYS_FEATURES_PROFILE`; the MCP server filters `tools/list` and rejects disabled `tools/call`; exposure only, no data or format change |
| `modules/updater.py` | one-click self-update (v8.7.0, opt-in network, offline Ed25519 trust anchor) | Explicit `check` / `update` / `rollback` / `list-backups` / `bridge` plus `--dry-run`, `--target-version`, `--allow-downgrade`: channel-aware sources (GitHub Releases for zip installs, npm registry for npm installs), edition profiles (`cn` / `global` / `npm`), sha256 / sha512 / sha1 verification, safe extraction, shipped-file overlay + prune, candidate `feature_gate` pre-check, per-install backups with history, journaled two-rename swap with post-swap validation and automatic restore, crash recovery, cross-process lock; loopback-only update bridge (`127.0.0.1:47653`, ports 47653–47662) with per-session token, exact same-origin check, no `Origin: null`, `X-AllWays-Update` header. No background activity, no telemetry |
| `modules/trust_chain/` + `tools/pre_release_gate.py` | offline Ed25519 manifest signing/verification, dual-key rotation and one-command pre-release consistency gate (v8.7.0) |
| `modules/release_readiness.py` | release readiness & compliance evidence pack (v8.5) | Nine weighted local package checks → 0-100 score, grade and ready/conditional/blocked verdict, Markdown + JSON + optional deterministic ZIP evidence pack with SHA-256 evidence index (`allways-release-readiness/1`) |

```bash
python3 modules/ctx_ledger.py notes/ --budget 4000 --out 上下文账本
python3 modules/ctx_fold.py fold . notes/ --window 200000 --target 0.35
python3 modules/ctx_fold.py status . --json
python3 modules/ctx_inspect.py . --budget 100000 --save-snapshot --track
python3 modules/ctx_inspect.py . --budget 100000 --trend --locale en
python3 modules/workbench.py . --out 工作台侧栏.html --locale zh
python3 modules/catalog.py check && python3 modules/catalog.py recommend --query "reversible context"
python3 modules/catalog.py feed --edition global --out feed.json
python3 modules/netsec_guard.py <workspace> --locale zh --report 六相符_网络安全体检.md
python3 modules/t0_ledger.py . --init-sample --sample   # T0清 / T0结 / six ledgers demo
python3 modules/t0_ledger.py <workspace> --locale zh --json
python3 modules/variance_attrib.py <workspace> --init-sample --sample --locale zh
python3 modules/variance_attrib.py <workspace> --series 差异归因_序列.csv --horizon 3
python3 modules/release_readiness.py <plugin-root> --out-dir dist --checksums CHECKSUMS.sha256 --tests tests.json --zip
python3 modules/feature_gate.py presets && python3 modules/feature_gate.py resolve --preset standard
python3 modules/feature_gate.py resolve --preset minimal --enable context-suite --save .allways_features.json
python3 tools/build_vendors.py --out dist/v8.7.0   # 16 vendor packages
```

Boundaries stated up front: compression and folding are extractive (not
semantic summarisation) and originals are kept for verified restore; token
counts are deterministic estimates, not a model tokenizer; the fold module is
not an API proxy and never edits client configuration; the sidebar workbench
embeds previews only, never executes shell commands or terminals, and its
command palette only copies recipes; the catalog lists bundled capabilities,
downloads nothing and never invents ratings or popularity.

## Usage examples

- 「跑一下T0结清，T0结算，T0数据六维互证数据洞察核对」 / "Run a six-way reconciliation on this workspace"
- 「按电商行业口径核对一下」 / "Reconcile with `--industry ecommerce`"
- 「保存基线，下次对比漂移」 / "`--save-baseline`, then `--compare-baseline`"
- 「生成T0结清，T0结算，T0数据六维互证数据洞察看板」 / "Generate the English reconcile board"
- 「验证审计日志有没有被篡改」 / "Verify the audit chain"
- `python3 scripts/six_check.py <workspace> --industry auto|universal|music|<key>`
- `python3 scripts/run_checks.py <workspace>` (CI gate)
- `python3 tools/build_editions.py --out <dir>` (build Domestic + Global editions)
- `python3 tools/build_vendors.py --out <dir>` (build 16 vendor distribution packages)
- `python3 tools/build_official_pr.py --repo <codebuddy/marketplace clone> --out <dir> [--homepage URL --repository URL --support URL --privacy URL --terms URL]` (official CodeBuddy market PR bundle)
- 「做一次网络安全与数据泄露体检」 / `python3 modules/netsec_guard.py <workspace> --report 六相符_网络安全体检.md`
- 「把长会话压到 4000 token 以内并保留出处」 / `python3 modules/ctx_ledger.py notes/ --budget 4000`
- 「看看这个工作区的上下文都被什么占满了」 / `python3 modules/ctx_inspect.py . --budget 100000`
- 「生成离线侧栏工作台」 / `python3 modules/workbench.py . --out 工作台侧栏.html`
- 「搜一下有没有上下文压缩的能力」 / `python3 modules/catalog.py search context`
- 「把这个目录折叠起来，之后还能原样还原」 / `python3 modules/ctx_fold.py fold . docs/ --json`
- 「看看上下文占用这段时间怎么变的」 / `python3 modules/ctx_inspect.py . --track --trend`
- 「给我一个适合当前需求的本地能力推荐」 / `python3 modules/catalog.py recommend --query "context fold"`
- 「检查有没有新版本」 / "Is there a newer release?" → `python3 skills/six-way-reconcile-dashboard/scripts/six_check.py --check-update [--update-source npm|github]`
- 「更新到最新版」 / "Update to the latest release" → `... six_check.py --update` (or click 「一键更新」 in the board; start `--update-bridge` first for in-page replacement)
- 「退回更新前的版本」 / "Roll back the last update" → `... six_check.py --rollback-update` (or `--list-backups` / `--rollback-to <version>`)
- 「只预演不改动」 / "Dry run only" → `... six_check.py --update-dry-run`; a specific version → `... six_check.py --update --target-version <version>` (`--allow-downgrade` to force an older one)

## Boundaries

Supported: one-command second-level verification of persisted data, incremental
drift detection, baseline comparison, tamper-evident audit evidence, bilingual
cross-industry dashboards. Not supported: event-driven automatic persistence of
newly created objects until the platform opens read-only event stream, full
inventory and per-entry entitlement ledger APIs. No fabricated PASS, no
unverified sync or industry claims, no data leaving the machine at rest: the
only outbound request is the user-initiated self-update (npm registry / GitHub
Releases, fixed HTTPS allowlist, checksum verified before any file is written;
run it from the CLI with `--check-update` / `--update`, or in the browser page via
the loopback bridge started by `--update-bridge`).

---

## 中文说明

把「实时清、实时结、T0结清，T0结算，T0数据六维互证数据洞察」做成**跨行业通用**的一键核对与看板插件：内核不绑定
音乐或任何单一行业，**音乐/音频只是首个已实测类别**。按四账（权益账 / 业务对象账 /
资产账 / 合规账）× 四层（实时清 → 对账 → 实时结 → 凭证）对任意行业工作区做六维交叉
互证，输出 Markdown/CSV/JSON/HTML 看板与防篡改 SHA-256 链式审计日志。

**上线产品定位**：AllWays Reconcile Board V8（又名「T0数据洞察」），底层逻辑理论是银行等金融机构账本基础理论，升级为：T0清、T0结、T0数据洞察以及其他功能数据 T0 洞察。

**v8.7.0 新增（可验证的信任链 + 运维与排障 + 用户端美工对标官网海外发行级标准）**（对账结果、审计链、13 个 MCP 工具与输出文件名不变）：
① 离线 Ed25519 发布信任锚：`modules/trust_chain/` 与 `release_manifest.json` + `.sig`，客户端固定 `k1`/`k2` 公钥，强制验签 + 资产 SHA-256 绑定；缺签名、篡改清单或资产、撤销密钥、空锚点一律拒绝且不回退 legacy，8.6.x 仍走摘要校验并提示升级客户端。
② 只读运维诊断：`--doctor` 一屏汇总安装形态、固定 HTTPS 白名单、信任锚、journal/历史/备份、磁盘与版本一致性（零写盘）；`--update-history`、`--channel stable|beta`、`--to` 钉版本、Windows 目录占用重试与自动还原；`--mirror npmmirror` 仅显式开启且只负责字节传输，绝不作为信任源。
③ 发布前一致性门禁 `tools/pre_release_gate.py`：串起功能门禁、安全基线、就绪度、版本一致性、测试徽章、edition 文档、逐包门禁与 CHECKSUMS，任一 FAIL 阻断打包。
④ A+ 三项根因修复：默认输出不污染源码根、单版发行形态按自身 profile 严格判分、安全扫描对手机号/身份证/银行卡要求字母数字边界消除用户名误报。
⑤ 用户端四张演示页与官网同源：6 皮肤、内嵌 Instrument Sans、≥12px 字号地板、对比度 4.81–7.79:1 与无障碍基线；24/24 皮肤×语言通过、0 外链、7 视口 0 溢出。
⑥ 测试与发行：全量 **135/135 OK**；版本 8.7.0（`+cn` / `+global`），构建日期 2026-12-30。

**v8.6.4 新增（一键更新在全部发行物上跑通并可信）**（对账结果、审计链、13 个 MCP 工具与输出文件名不变）：
① 发行形态清单：`features.json` 新增 `packageProfiles`（cn / global / npm），CN zip、global zip、npm tgz 自带 `feature_gate` 全部零问题通过；`build_editions.py` 把 `packageProfile` 写入 `RELEASE.json` 并在门禁失败时拒绝出包，`build_vendors.py` 对 16 家厂商包逐个门禁。
② 按安装渠道与版本形态选源：zip 安装只走 GitHub Releases（`+cn` 仅 `..._CN.zip`/`..._国内版.zip`，`+global` 仅 `..._global.zip`），npm 安装只走 npm registry；缺少对应形态资产直接拒绝，不跨形态回退；`plugin.json` 与 `features.json` 版本不一致按 `corrupted` 拒绝。
③ 诚实的失败语义：两次重命名后做替换后校验（版本、形态、必需文件、feature 门禁、`six_check.py --help` 冒烟 ≤ 6 秒），失败自动还原旧版本并返回 `postcheck_failed`；替换前写 journal，下次运行自动恢复中断的替换；跨进程锁让并发更新返回 `busy`（桥上 HTTP 409）。
④ 备份与回滚：按安装根哈希隔离 `.allways_update_backups/<hash>/`，`history.jsonl` 记录 update / rollback / recover；`--list-backups` 与 `--rollback-to` 可选任意备份；候选不再包含的旧随包文件会被清理（保留在备份中）并在 `pruned` 报告。
⑤ 命令行：`--update-dry-run`、`--target-version` + `--allow-downgrade`、`--list-backups`、`--rollback-to`；`--check-update` 有更新返回码 10（0 最新 / 1 失败）；只读目录提前失败；SkillHub 扁平技能包明确拒绝并给出指引。
⑥ 更新桥加固：每次 POST 必须带一次性会话 token（`X-AllWays-Token` 或 JSON `token`）与同源 `Origin`；`Origin: null` 与外部来源一律 403（`/health` 同样），缺/错 token 401，CORS 不再返回 `*`；端口 47653–47662 自动顺延；`/board` 由桥同源提供。
⑦ 看板：展示来源 / 资产 / 体积 / 形态 / 更新说明摘要；registry 读取失败回落桥 `check`；更新后刷新 `D.current` 并显示「恢复上一版本」按钮与回滚动作。
⑧ 版本比较改为 SemVer 2.0.0 预发布规则；元数据与下载失败重试一次（4xx 不重试）。
⑨ 测试：`TestSelfUpdate` 扩充，新增 `TestUpdateDistributions` 真实构建 CN / global 包与 npm 形态树做 8.6.3 → 候选版本端到端更新、跨形态拒绝、SkillHub 拒绝、journal 崩溃恢复、替换后自动还原、并发锁、只读目录、目标版本/降级、rollback-to、桥 token 与 `Origin: null`、CLI；全量 **110/110 OK**。
⑩ 发行：版本 8.6.4（`+cn` / `+global`），CN / Global / 16 家厂商包、npm 三包与 SkillHub 技能包重新打包发布，构建日期 2026-12-29。

**v8.6.3 新增（用户端一键更新、英文 locale 输出修复、相对路径可移植）**（对账结果、审计链、13 个 MCP 工具与输出文件名不变）：
① 新增 `modules/updater.py`（纯标准库）：检查 → 下载 → 校验（sha256 / npm integrity sha512 / shasum）→ 安全解压（去顶层目录、拒绝 `..` 与绝对路径、跳过符号链接、限制文件数与体积）→ 只保留随包插件文件 → 暂存副本 → 用候选版本自带的 `feature_gate.py check_package` 预检 → 备份旧版（`../.allways_update_backups/<名称>-<版本>-<时间>.zip`，保留最近 5 份）→ 原子替换（第二步失败自动恢复），支持 `rollback` 回滚与 `dry_run` 预演。
② 双源回退：默认先查 npm（`allways-six-way-reconcile-mcp` 最新元数据，单个小 JSON，约 1 秒），失败再查 GitHub Release 资产（`AllWays_Reconcile_Board_v<版本>_global.zip` 及其 `sha256` 摘要，超时更长）；`--update-source github|npm` 只查指定源；固定 HTTPS 白名单、重定向复检、拒绝非 443 端口。
③ 命令行：`six_check.py --check-update | --update | --rollback-update`（默认只读检查）与 `--update-bridge`（本地更新桥，默认 127.0.0.1:47653）；这些显式参数在对账之前短路，不触碰工作区文件。
④ 看板按钮：全景洞察看板与基础看板右上角新增「一键更新」按钮与弹窗；点击才开始联网——浏览器读取 npm 元数据，下载/校验/替换经本机回环桥执行（仅监听 127.0.0.1，校验 Host / Origin / 自定义请求头，JSON 体 ≤ 4KB，同一时间只允许一个操作）；桥未启动时弹窗退化为「复制一条命令」：`python3 skills/six-way-reconcile-dashboard/scripts/six_check.py --update`。
⑤ 诚实的网络边界：页面本身仍是单文件、静置零网络、无轮询、无遥测、无凭据；`modules/netsec_guard.py` 保持 `networkImports = 0`，将唯一经评审的例外 `modules/updater.py` 记入 `reviewedNetworkImports` / `networkAllowlist` 并在报告中单独一行披露。
⑥ 测试：新增 `TestSelfUpdate` 12 项（全部用假 `fetch`，不访问真实网络），全量 **86/86 OK**。
⑦ 英文 locale 输出：维度 5 实测行不再混入中文分级符（`A3 / B1 + B3 4 / C0 / D1` → 纯英文）；维度 6 权属线索改用每行业 `complianceCuesEn`（9 行业 + 通用）；安全建议行用 `titleEn`。
⑧ 相对路径可移植：workspace 传相对路径时，summary `base`、审计日志 `workspace`、Markdown「Workspace」行、看板页头与安全区块原样回显相对路径；`security.source.root` 只保留插件目录名。
⑨ 文档与案例：README（中英）首屏与 `docs/index.html` 首屏加一页案例入口 `docs/case-quickstart.html`；修正 `examples/README.md` 复现命令（中文夹具用默认 zh，英文夹具才配 `--locale en`）。
⑩ 发行：版本 8.6.3（`+cn` / `+global`），CN / Global / 16 家厂商包、npm 三包与 SkillHub 技能包重新打包发布，构建日期 2026-12-29。

**v8.6.2 新增（全景洞察看板 allways-insight/3.3：运行明细对照表、术语表 17 条、KPI 不截断）**：
① 趋势图下新增可折叠「运行明细」表 `<details id="runsDetail">`（表 `#runsTable`），列出与趋势图同一批审计事件的 `# / 时间 / 通过 / 提示 / 不符 / 风险 / 耗时 (s)`，中英标签与脚注（「—」表示旧事件未记录风险等级）。
② 中英术语表由 9 条扩至 17 条：新增六维逐条定义（账号连接 / 实体索引 / 资产实物 / 清单报表 / 口径分层 / 内容权属）、「T0 清分批次 / 凭证链」、「安全风险等级」，原「六相符」条目改为产品口号条目。
③ KPI 标签与副行 `.kpi-lab` / `.kpi-sub` 由 `nowrap + ellipsis` 改为 `white-space:normal; overflow-wrap:anywhere`，1280 px 与窄卡片下主指标标签不再被省略号切断。
④ 公开资产与文档：README 首图断链修复（`shot-insight-zh.png` → `.webp`）、v8.6.0 历史段版本号错位修正；截图 / og 卡 / 动态导览 / quickstart 视频按 8.6.1 页面重拍；示例与演示页用 8.6.2 引擎重跑（6 PASS / 0 WARN / 0 FAIL，健康分 100 / A+，审计链 9/9，T0 PASS）。
⑤ 测试与发行：`tests/test_plugin.py` 为 v3.3 断言（`runsDetail` / `runsTable` / 术语 17 条 / `allways-insight/3.3`），源仓库 67/67 + 九行业固件 5/5 = 72/72；版本 8.6.2（`+cn` / `+global`），构建日期 2026-12-28。

**v8.6.0 新增（全景洞察看板 allways-insight/3.2：P0→P4 质量闭环）**：
① P0 防破版：网格/卡片子项 `min-width:0`、卡片与表格单元格 `overflow-wrap:anywhere`、`td.dim` 取消 `nowrap`、表格 `table-layout:fixed` + 列宽 96px / 132px / 24%、长文本 `mono-path` 与 `title` 全文；长串注入回归 1440 / 768 / 390 三视口 0 压卡 0 溢出，72 组视口 × 主题 0 溢出。
② P1 结论先行 + 口径：首屏 `#conclusion` 一句话结论（有提示/不符时追加前 2 个优先关注维度）；6 张 KPI 卡口径脚注 `.kpi-basis`（短口径展示 + 完整 `title`，可换行不截断）。
③ P2 图表降噪与交互：趋势图自适应纵轴 `nice_ceiling`、满配参考线仅在不超过上限时绘制并可用 `#refBtn` 开关、色 + 形双编码（圆/菱形/三角）同步图例、每点 `data-tip` + `<title>`、共享 `#chartTip` tooltip 与热力图 tooltip、趋势图可聚焦并用 ← → ↑ ↓ Home End Esc 键盘读数写入 `#trendReadout`（`aria-live`）。
④ P3 导出闭环 + 搜索排序：`#downloadBtn` 下载完整 HTML 报告、`#copyJsonBtn` 复制内嵌机器可读 JSON `#reportPayload`（11 键）、`#checksSearch` 与状态筛选叠加并含空态、4 列表头 `data-sort` 点击/键盘排序维护 `aria-sort`、打印前保存/恢复筛选并展开 `<details>`。
⑤ P4 术语表与移动端：`#glossary` 中英各 9 条术语、`@media (max-width:520px)` 两列 KPI / 图表与热力图横滚 / 搜索整行 / 表格内边距 7px 与列宽 78px·104px、打印隐藏 tooltip 与读数；最小字号 11px、浅色对比度最低 4.81:1 与 v3.1 持平。
⑥ 测试与发行：`tests/test_plugin.py` 更新为 v3.2 断言，67/67 + 九行业固件 5/5 = 72/72；Playwright 72 组 0 溢出、长串 3 视口 0 压卡、console/pageerror 0；版本 8.6.0（`+cn` / `+global`），构建日期 2026-12-28。

**v8.5.0 新增（补齐第八大功能：差异根因归因与预测 + 发行就绪度与合规证据包，八项功能全部落地）**：
① 第 7 项功能 `modules/variance_attrib.py`（MCP 第 12 个工具 `variance_attribution`，能力目录 `variance-attrib`）：读取声明式勾稽差异与 T0 其他账本差异 CSV、T0 摘要（拦截重复扣费与已说明差异）及按日差异序列，按确定性规则归因为重复入账/重复扣费、右表漏记、左表漏记、时间性/时限、舍入尾差、数量级/单位错配、计费口径/缓存归类、数据质量、规则配置错误；`amount_mismatch` 与 `unclassified` 明确保留为**未归因残差**，不冒充已解释；每行带置信度、绝对差额与证据码，根因按绝对金额汇总占比/置信度/建议动作，归因率分金额口径与笔数口径。
② 预测：按日差异序列做普通最小二乘线性趋势（≥3 个观测点），输出每日斜率、样本内 MAE/RMSE/MAPE、残差标准差、一步留出回测误差与 90% 预测区间；少于 3 点返回 `forecast.available=false` 并说明原因，绝不伪造预测；仅为本地统计外推，不是训练型机器学习模型，也不是承诺。
③ 第 8 项功能 `modules/release_readiness.py`（MCP 第 13 个工具 `release_readiness`，能力目录 `release-readiness`）：九项加权本地检查（清单 15、双版本一致 10、能力目录 10、MCP 工具契约 15、文档与 MIT 许可 10、离线源码基线 10、校验和验证 10、测试证据 10、包体卫生 10，合计 100）→ 0-100 分、A+/A/B/C/D 等级与 `ready` / `conditional` / `blocked` 结论；输出 Markdown + JSON + 可选确定性 ZIP 证据包（含 SHA-256 证据索引）；未提供校验和/测试证据只记 WARN 绝不计 PASS；属于自评与证据归集，不是认证、法律意见、渗透测试或市场审批。
④ 界面与文档：MCP 十三工具、能力目录 15 条（国内导出 13 条）；`--init-sample` 生成 10 行覆盖全分类的样例差异与 8 日样例序列；全本地离线、零网络、零凭据、零遥测。

**v8.4.0 新增（账本命名升级：大模型 / Token 统计口径 + 四组其他数据六本账）**：
① T0 六本数据洞察账本改用主流大模型 / Token 统计名称（旧键保留为别名，输出文件名不变）：**Token 消耗账** `token_consumption`（旧 event）、**Token 清分账** `token_breakdown`（旧 clear）、**费用结算账** `cost_settlement`（旧 settle）、**配额头寸账** `quota_position`（旧 position）、**调用凭证账** `call_voucher`（旧 voucher）、**未归属差异账** `unattributed_variance`（旧 variance）；命名参照 OpenAI（prompt/completion/cached tokens）、Anthropic（input/output/cache_read/cache_creation tokens）、Gemini（promptTokenCount/candidatesTokenCount/cachedContentTokenCount）、DeepSeek（prompt_cache_hit/miss_tokens）与 DSH 生态统计面板（Billion Context / DSH context / Better Sidebar / DSH market 的 Token 统计、耗时统计、调用统计、费用统计）。
② `t0_ledgers.json` 新增 `groups`：四组六本账各六槽位——**Token 构成六本账**（输入/输出/工具/缓存命中/缓存写入/未归属）、**耗时六本账**（模型等待/模型思考/模型回复/工具参数/工具执行/其他开销）、**调用六本账**（全部会话/轮次/模型调用/工具调用/技能加载/命令执行）、**费用六本账**（输入/输出/缓存读/缓存写/工具费用/费用差异）；槽位引用 `pairs[].id`，缺槽位 `other_group_incomplete` 只记 WARN，未知组/槽位/缺失规则记 FAIL，解释表可降级为 WARN。
③ `--init-sample` 追加 8 个用量 ↔ 账单样例（Token / 耗时 / 调用 / 费用各一对），样例声明四组 24 槽位 + 订单↔收款，全部 PASS；洞察看板 T0 区块新增四组六本账卡片与槽位状态、账本组摘要。

**v8.3.0 新增（底层逻辑：银行等金融机构账本基础理论「日清月结」→ 提质升级为 T0清、T0结、T0六本数据洞察账本、以及其他数据六本账本相符；又名「T0数据洞察」）**：
① `modules/t0_ledger.py`（MCP 第 11 个工具 `t0_ledger`）：**T0清**——按 `event_id` 幂等清分，完全相同的重放只入账一次并拦截重复扣费，冲突整组拒绝；冲正（`reversal_of`）校验同账户/反方向/等金额/仅一次，孤立冲正、重复冲正、金额不符全部入差异账；确定性清分批次 `T0C-YYYYMMDD-xxxxxxxx`。**T0结**——按账户或清分批次勾稽清分净额与结算到账，输出未结 `unsettled` / 超结 `settlement_excess`，结算晚于清分日记 `t0_late_settlement`（跨日结）；逐笔哈希链凭证 `T0V-…` 落盘并复验链完整与凭证合计＝结算合计。**T0 六本数据洞察账本**——事件账（账账·总账）、清分账（账账·明细）、结算账（账款）、头寸账（账实：期初＋清分净额＝期末＝实有余额）、凭证账（账据）、差异账（账表：未解释差异＝0 或 100% 有凭证解释），每本给出 PASS/WARN/FAIL 与相符口径，金额全程 Decimal 两位小数。**其他数据六本账本相符（内外账相符）**——`t0_ledgers.json`（`allways-t0-ledgers/1`：主键＋金额或数量×单价＋容差）声明任意多组其他账本对（订单↔收款、库存↔出库…），复用 `reconcile_rules` 核对，差异并入差异账。
② 证据门控与隐私：缺结算/余额/其他账本证据只记 WARN 并写明原因，绝不伪造 PASS；`t0_explanations.*` 按差异键给出原因后降级为已解释差异；`--redact` 掩码账户/业务单号/结算单号，`--sample` 标记样例，`--init-sample` 写入确定性样例，`--strict` WARN 即非零退出。
③ 产物：`T0清结_六本账.json` / `.md`、六本账 CSV（事件账/清分账/结算账/头寸账/凭证账/差异账）、`T0清结_结算明细.csv`、`T0清结_凭证.jsonl`、`T0清结_其他账本差异.csv`，并向 `六相符_审计日志.jsonl` 追加一条链式审计事件。
④ 洞察看板 `render_insight.py` 新增 T0 区块（T0清 → 清分批次 → T0结 → 未结 流程、六本账卡片、其他数据账本与清结摘要面板）、导航与 T0 行动建议，中英双语、深浅主题；能力目录新增 `t0-ledger`（共 13 条能力）。边界：本地账务记录核对，不移动资金、不调用平台接口、不伪造事件流；凭证链为防篡改哈希链而非法律发票。

**v8.0.0 新增（网络安全建议全量分析落地 + 16 家厂商应用市场发行级适配）**：
① 离线网络安全体检 `modules/netsec_guard.py`：以 AST 扫描随包运行时脚本，确认零网络客户端导入、零动态代码执行（eval/exec/os.system/popen）、`subprocess` 仅存在于 3 个已披露白名单文件（`mcp/server.py` 固定 argv、`modules/workbench.py` 只读 git、`scripts/run_checks.py` CI 门禁）、零硬编码凭据字面量与零敏感文件名；对工作区做有界文本扫描（默认 400 文件 / 200KB，`six_check` 内 120 文件 / 128KB），识别私钥块、云/API 令牌（AKIA/sk-/ghp_/xox/AIza 等）、JWT、口令赋值、居民身份证号、银行卡号、手机号、邮箱与 `.env`/密钥文件名，命中仅保留类型/文件/行号与 `••••[长度]` 掩码（原始值不打印、不写入、不保存），给出 high/medium/low 风险级别与 10 条工程建议（对照《网络安全法》第二十一条、《数据安全法》第二十一条/第二十七条、《个人信息保护法》第六条/第五十一条/第七十三条及 GDPR/OWASP），并声明非渗透测试、非法律意见、非合规认证；
② `six_check.py` 每次运行在 `_six_check_summary.json` 写入 `security` 块（源码基线 + 工作区扫描）并在 stdout 输出 `SECURITY risk=…`，`--security-report` 写出 `六相符_网络安全体检.md`（自动列入忽略清单不误判幽灵），审计事件记录 `securityRisk`/`securityFindings`；看板展示安全姿态并在中高风险时显示横幅；能力目录新增 `netsec-guard`（共 12 条）；MCP 新增第 10 个工具 `security_audit`（可 `report=true` 落盘，`max_files` 50–1000，仅返回掩码结果）；
③ 16 家厂商应用市场发行级适配包 `tools/build_vendors.py` + `tools/vendors.json`：Anthropic（Claude，含 `.claude-plugin/plugin.json`、`marketplace.json`、`.mcp.json`、CLAUDE.md 与 Claude Skill 压缩包）、OpenAI（GPT / ChatGPT，`AGENTS.md` + Chat Completions / Responses 工具清单）、Google DeepMind（Gemini，`gemini-extension.json` + `GEMINI.md` + functionDeclarations）、xAI（Grok）、阿里巴巴（通义千问 Qwen）、深度求索（DeepSeek）、字节跳动（豆包）、月之暗面（Kimi）、智谱（GLM）、腾讯（混元）、百度（文心）、华为（盘古）、Meta（Llama / Muse）、Mistral AI、NVIDIA（Nemotron）、Amazon（Nova，Bedrock Converse `toolConfig` + 动作组需托管端点说明）；8 海外（全球版）+ 8 国内（国内版），工具清单由 `mcp/server.py` 的 10 个工具实时生成，每包附 `VENDOR.json`、`INSTALL.md`、`CHECKSUMS.sha256`，固定时间戳可复现；状态一律 `distribution-package-ready`、`submitted: false`、`listed: false`，**不代表已上架、已获审核或厂家背书**，提交前须对照各厂家最新文档复核。

**v7.0.0 新增（按九行业实测报告 P0→P1→P2 全部落地）**：
① 可信度修复（P0）：`entityKeyFields` 成为主键唯一真源（`entityKeyAliases` 字段→别名表，`entityKeyNames` 派生并包含全部字段，`catalog check` 强校验）；复合主键按字段顺序逐元组比对（同 `order_id` 不同 `sku_id` 不再误判重复，真重复仍 FAIL）；缺证据一律 WARN 并写明「不能确认」，空工作区 P0/W6/F0，`--strict` 时非零退出，D6 需真实权属文档与唯一路径才 PASS；总索引反向核对（索引→实物，幽灵路径即 D4 FAIL 并列示例，勾稽差异 CSV 列入忽略清单）；
② 配置名副其实（P1）：profile 增 `files` 六类角色 glob（库存/清单/索引/资产/权属/校验/同步报表），发现顺序顶层优先→浅层遍历→`*_sync`/`*同步目录*` 目录，`*.csv` 缺失自动尝试同名 `.xlsx`；新增 `modules/xlsx_lite.py`（纯标准库读首个工作表缓存值）打通 `.xlsx` 清单与校验表；打分制行业识别（groups + industry + detect 命中计分，分差≤1 标 `ambiguous` 并把候选写入 D5 提示与 summary `detection`，`--industry` 仍可覆盖）；非音乐 D2 支持多层同键（仅取 `分类` 为 `A·` 的行，或全部非空主键行）并显式给出清单行 vs 实体数；任意表重复表头行即计数并判 D4 FAIL；9 行业补齐 `layerLabels`/`ledgers/ledgersEn`/`p0–p2` 中英/`detect`/`assetExamples`，状态由 `configured` 升 `tested`（三级阶梯 `configured → tested → verified`，tested ≠ verified，音乐仍 `verified`）；
③ 行业深化（P2）：`--redact` 对全部主键（含账号昵称、差异表键/左右值、CSV 与 stdout）做哈希前缀掩码，`--sample` 为全部输出加样例横幅并写入 summary 与审计事件；魔数扩展 `ofd/xml/eml/csv/json`，0 字节文件必判差异；新增声明式勾稽规则 `modules/reconcile_rules.py`（`allways-reconcile-rules/1`：`amount` 直接金额或数量×单价+容差、`date_limit` 最大天数与仅排除周末的工作日；结果写入 `六相符_金额勾稽差异.csv`，`--rules FILE` 或自动发现 `reconcile_rules.json`/`*勾稽规则*.json`，规则文件/数据错误不崩溃、计入 `errorCount` 并判 D4 FAIL）；`profiles/_template.json` + `catalog.py new-industry <key>` 生成新行业骨架并通过校验；九行业实测固件固化进 `tests/test_industry_trials.py`。

**v6.0.0 新增（可逆折叠 + 历史趋势 + 工作台 2.0 + 能力目录 2.0 + 九工具 MCP）**：
① 可逆分层折叠 `modules/ctx_fold.py`：`fold` 将来源切块并抽取折叠成摘要块（保留原文于内容寻址库 `.allways_ctx/blobs/`），`refold` 嵌套折叠为更高级块，`unfold` 先做 SHA-256 校验再还原（被篡改返回退出码 3），`search` 同时检索摘要与可见文件，`status` 给出窗口占用、压力分级与逐块完整性；重复折叠自动跳过；
② 上下文历史趋势：`ctx_inspect.py --track` 把每次 tokens、文件数、压力、分类占用与增量写入 `.allways_ctx/ctx_history.json`，`--trend` 以 Markdown/JSON 输出趋势（含最大分类变化）；`.allways_ctx` 不计入工作区扫描；
③ 工作台 2.0：新增折叠面板（无账本时优雅降级）、Ctrl/⌘+K 命令面板（只切换标签或复制 CLI 命令，不执行）、1–7 标签快捷键、复制降级兜底；
④ 能力目录 2.0：条目 9 条（新增 `ctx-fold`）；`facets` 分面统计、`recommend` 附匹配理由的本地推荐、`feed --edition cn|global` 输出 `allways-market-feed/2`（国内 7 条 / 海外 9 条）、`check` 校验强化；
⑤ MCP 扩至九个工具：新增 `context_fold`（fold/refold/unfold/search/status），`inspect_context` 支持 `track`/`trend`；块 ID 与输出文件名均校验，路径不得越出工作区；
⑥ 测试 35 → 39 项；新增 `references/上下文套件对标分析.md`（海外版 `references/context-suite-benchmark.md`），逐项拆解 billion-context、dsh-context、Better Sidebar、DSH Market 的功能与数据，并写明只吸收能力类别与数据设计、不打包代码、不声称关联。

**v5.0.0 新增（上下文套件深化 + 八工具 MCP + 工作台与能力目录增强）**：
① 上下文账本：`--focus` 聚焦词只做排序加权（不改写原文）；`--merge` 承接上次账本（最多占预算 35%，承接项带 `carried: true`，明细见 `merged`，与既有要点重复计数 `priorDuplicates`）；去重跨全部来源；合并时压缩比把上次账本 tokens 计入输入；
② 上下文透视：`--preset 32k/128k/200k/1m`；`total.pressure` 四档（ok ≤60% / elevated ≤85% / high ≤100% / over >100%）；按 16 位 SHA-256 分组报告重复文本与可回收 tokens；`--format json` 无 `--out` 时直接输出到 stdout；
③ 侧栏工作台：`prefers-color-scheme` 深色模式、快捷键（1–6 切标签、`/` 搜索、Esc 清空）、从 `_ctx_snapshot.json` 读取的上下文占用面板；无快照时优雅降级；
④ 能力目录：条目增至 8 条（新增 `module-tools` 模块 MCP 工具），`list --surface cli|mcp` 筛选，`export --format md` 输出 Markdown 上架摘录，`check` 增补标签/双语/`parityOf`/`surface` 校验；
⑤ MCP 服务扩至八个工具：新增 `context_ledger`、`inspect_context`、`render_workbench`、`capability_catalog`；输入路径必须落在工作区内，非法参数返回 `isError` 简短信息、不泄露堆栈。

**v4.3–4.4 既有升级（配置驱动内核 + 稳定检查 ID + 单一版本真源）**：
① 行业配置真正驱动内核——`detect` 通配符参与自动识别（例如工作区含 `*订单*.csv` 自动落到 `ecommerce`），
`entityKeyNames` 主键别名对通用 `entities` 索引逐条互证，`layerLabels` 按行业重定义口径层名称，
`ledgers` / `p0–p2` 驱动看板的账本名与平台接口建议；`_six_check_summary.json` 新增 `profile` 块；
② 六项检查各自带稳定 ID（`D1.connection`…`D6.ownership`），基线漂移按 ID 比对，切换 `--locale`
不再误报漂移（旧版文本键基线自动兼容）；新增 `--fail-on-drift`，出现新增 FAIL/WARN 即非零退出；
③ 版本号单一真源：所有脚本、看板、MCP 服务与能力目录从 `.codebuddy-plugin/plugin.json` 读取版本；
④ MCP `initialize` 只回显受支持协议版本（2025-06-18 / 2025-03-26 / 2024-11-05），未知版本回退默认；
⑤ `--format md|csv|json` 输出矩阵写进契约并测试（判定与退出码一致）；`ctx_ledger` 跨来源重复行只保留首次出现（计入 `dropped.duplicates`）；
⑥ 英文看板的平台接口建议改由配置 `p0En–p2En` 提供，不再硬编码；
⑦ 健壮性：`--deep` 同轮同文件 SHA-256 只算一次、字节数非数字不再中断、索引体积单次安全求和、
清掉误入的 `.DS_Store`；英文看板不再混入中文账本名；上架文案更正为「15 种文件类型 / 10 个文件头家族」。

**v4.0–4.2 既有能力**：① 基线漂移对比（`--save-baseline` 存快照，`--compare-baseline` 报
新增 FAIL / 新增 WARN / 已消除）；② 可选零授权只读 MCP stdio 服务（`mcp/server.py`，
四个带注解的工具，海外版通过 `mcp.json` 启用）；③ 行业状态机器可读（`verified` /
`configured` / `framework`）；④ 双版本可复现构建（国内版 + 海外版，包内附
`CHECKSUMS.sha256` 与 `RELEASE.json`）；⑤ `marketplace/BENCHMARK.md` 实测数据；⑥ 能力模块套件
`modules/`：上下文分层压缩账本（预算内、保留 `[来源:行号]` 出处）、上下文构成透视
（分类 token、快照演进、审计主体）、离线侧栏工作台（单文件 HTML：文件预览 / 核对 /
审计 / 只读 Git 面板 / 第三方 Tab 注册）、能力目录与上架清单导出（`catalog.py`）。
五个模块均为 Python 标准库独立实现，仅按能力类别对标 DSH 生态对应插件，不含第三方代码、
不声称关联；压缩为抽取式（非语义摘要），工作台不执行任何终端命令。

**双版本对照**

| 项目 | 国内版（CN） | 海外版（Global） |
|---|---|---|
| 语言 | 中文优先 | 英文优先 |
| 形态 | 技能 + 本地脚本，零本地进程连接器 | 技能 + 本地脚本 + 零授权只读 MCP 服务 |
| 上架元数据 | `listing.json`（CN） | `listing.json`（EN） |
| 合规文档 | `references/境内合规与上架说明.md` | `TERMS.md` + `SECURITY.md` + `PRIVACY.md` |
| 内核 | v8.7.0 | v8.7.0 |

**已注册**：本地 `workbuddy-plugins-local` 市场 v8.7.0；国内公开市场与海外公开市场
均需发布主体完成开发者身份验证、提供真实 HTTPS 链接并通过门户提审，**不声称已公开上架**。

**迭代**：修改后必须提升 `version` 并重新校验、注册；`name` 与目录名不可修改。
