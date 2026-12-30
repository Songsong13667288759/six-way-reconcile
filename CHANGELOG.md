# Changelog

All notable changes to AllWays Reconcile Board are documented here. Versions
follow Semantic Versioning; the plugin identifier `six-way-reconcile` is
immutable.

## 8.7.0 — 2026-12-30 (verifiable trust chain, ops diagnostics, A+ root-cause fixes & overseas-grade user boards)

Minor release on top of 8.6.4. The release is now verifiable offline with an independent Ed25519 trust anchor, ships read-only ops diagnostics and a single pre-release consistency gate, fixes the three measured A+ root causes, and aligns all four user-side boards with the website's overseas-release visual standard. Reconciliation results, audit-chain format, the 13 MCP tools and all output file names are unchanged.

- **P0 · Offline Ed25519 release trust anchor**: new `modules/trust_chain/` (`ed25519.py`, `manifest.py`, `anchors.py`, `cli.py`), `release_manifest.json` (`allways-release-manifest/1`) + `.sig` covering canonical JSON, pinned `k1`/`k2` public keys in the client, strict RFC 8032 checks (small-order / S<L / y<Q / canonical JSON / keyId binding), asset SHA-256 binding and automatic verification in `modules/updater.py`. Missing signature, tampered manifest/asset, revoked key or empty anchors return `ok=false` (`unsigned_release` / `signature_invalid`) with no legacy fallback; 8.6.x clients keep legacy digest verification with `upgrade_client_for_signed_trust`.
- **P1 · Read-only ops diagnostics**: `--doctor` (one-screen install shape, fixed HTTPS allowlist, trust anchor, journal/history/backups, disk, version consistency and seven red lines, zero writes), `--update-history`, `--channel stable|beta`, `--to <version>` and Windows directory-lock retry with automatic restore. `--mirror npmmirror` is strictly opt-in transport only; metadata and sha256/integrity always come from the official allowlist.
- **P1 · Pre-release consistency gate**: `tools/pre_release_gate.py` chains `feature_gate`, `netsec_guard`, `release_readiness`, version-source consistency, README test badge alignment, edition README version alignment, per-artifact gates and CHECKSUMS verification; any FAIL blocks packaging.
- **A+ root-cause fixes (no adaptation)**: `release_readiness.py` no longer contaminates the root with default output or misjudges single-edition packages; `netsec_guard.py` requires alphanumeric boundaries for phone/ID/bank-card patterns (removing the username false positive while keeping 100% detection on real secrets).
- **User-side art aligned to overseas website standard**: `allways-insight/3.4` and `allways-dashboard/4.0` carry the same 6-skin tokens, embedded Instrument Sans WOFF2, >=12px text floor, contrast 4.81–7.79:1, focus-visible, skip link and reduced-motion support; 24/24 skin x language checks PASS, 7 viewports x 6 pages zero overflow, 0 external requests.
- **Tests & release**: full suite **135/135 OK**; version 8.7.0 (`+cn` / `+global`), CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt, built 2026-12-30.

## 8.6.4 — 2026-12-29 (one-click update works on every distribution + trustworthy failure semantics)

Patch release on top of 8.6.3: the measured P0 blockers that made the user-side one-click update fail on real distribution packages are fixed, and the updater's failure/bridge/backup semantics are hardened. Reconciliation results, audit-chain format, the 13 MCP tools and all output file names are unchanged.

- **Distribution profiles (`packageProfiles`)**: `modules/features.json` declares `cn` (`+cn`; omits `mcp.json`, `marketplace/OVERSEAS_READINESS.md`, `editions/**`; extra packaging files `CHECKSUMS.sha256`, `RELEASE.json`), `global` (`+global`; adds `TERMS.md`, `marketplace/GLOBAL_SUBMISSION_CHECKLIST.md`) and `npm` (no suffix; omits icons, marketplace docs, `mcp.json`, `editions/**`; extra `README_EN.md`, `package.json`, `.claude-plugin/*`, `.codebuddy-plugin/marketplace.json`, `bin/*`). `feature_gate.detect_package_profile` reads `packageProfile` from `RELEASE.json` or `allwaysPackageProfile` from `package.json`; unknown profiles fail the gate. CN / global / npm packages now pass their own gate with zero problems; `tools/build_editions.py` writes `packageProfile` into `RELEASE.json` and refuses to build when the gate fails; `tools/build_vendors.py` runs the same gate per vendor package.
- **Channel + edition routing**: `detect_channel()` treats a tree with `package.json` (`allwaysPackageProfile: npm` or name `allways-six-way-reconcile-mcp`) as an npm install; `current_version()` keeps `+cn` / `+global` build metadata (`current_edition()` exposes it). Zip installs update from GitHub Releases only (CN `..._CN.zip`/`..._国内版.zip`, global `..._global.zip`); npm installs update from the npm registry only. A missing edition asset is refused without cross-edition fallback; `source="npm"` on a CN/global install is rejected before any network call. `plugin.json` vs `features.json` version drift is refused as `corrupted`.
- **Post-swap validation + journal recovery**: after the two renames the tree is validated (version, edition, required files, feature gate, `six_check.py --help` smoke test ≤ 6 s). Failure moves the new tree aside, restores the previous tree and returns `reason=postcheck_failed`, `restored=true`. A fsync'd journal written before the first rename lets `recover()` restore the held tree (root missing), complete a valid swap (hold -> old dropped), or roll back a broken swap (`rolled_back_after_crash`), and runs automatically at the start of `check` / `apply` / `rollback`. A cross-process `flock` lock makes concurrent updates return `busy` (HTTP 409 on the bridge).
- **Backups, rollback, prune**: backups are isolated per install (`.allways_update_backups/<sha1(realpath root)[:8]>/`) with `history.jsonl` (update / rollback / recover events) and `last_update.json`; `list_backups()`, `rollback(to=...)`, `updater.py list-backups|rollback --to`, `six_check.py --list-backups|--rollback-to` select any listed backup. Files matched by the old manifest but absent from the candidate are pruned (kept in the backup) and reported in `pruned`.
- **CLI**: `six_check.py --update-dry-run`, `--target-version`, `--allow-downgrade`, `--list-backups`, `--rollback-to`; `--check-update` exits `10` when an update is available (`0` latest, `1` failure); read-only / platform-managed installs fail fast (`reason=readonly`); a skill-only SkillHub flat layout is refused with instructions (`reason=unsupported_layout`).
- **Bridge hardening**: per-session token (`X-AllWays-Token` header or JSON `token`, `secrets.compare_digest`), exact same-origin `Origin` (`http://127.0.0.1:<port>` / `http://localhost:<port>`), `Origin: null` and foreign origins `403` (GET `/health` included), missing/wrong token `401`, CORS never `*`, ports 47653–47662 tried in order, `POST /update` actions `update|rollback|check|status`, `GET /board` serves the board from the bridge origin.
- **Board UI**: dialog shows source / asset / size / edition / release-notes excerpt, falls back to bridge `check` when the registry lookup fails, updates `D.current` after an update and reveals "Restore previous version" (rollback action). Copy states the real guarantees (pre-check changes nothing, failed post-swap check restores automatically, previous version always recoverable).
- **SemVer & retries**: pre-release identifiers follow SemVer 2.0.0 (numeric vs alphanumeric, dot segments); metadata fetched with one retry (downloads retried once), 4xx except 429 not retried.
- **Tests**: `TestSelfUpdate` rewritten for the new behavior and expanded; new `TestUpdateDistributions` builds the real CN / global archives (current tree and a bumped candidate), exercises 8.6.3 -> candidate updates on CN zip, global zip and npm tarball trees, cross-edition refusal, SkillHub flat rejection, journal crash recovery (five scenarios), post-swap auto-restore, lock busy, read-only, target/downgrade, rollback-to, format branches, retry policy, bridge token/Origin-null/CORS/409 and CLI commands. Full suite **110/110 OK**.
- **Release**: version 8.6.4 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt, built 2026-12-29. Source suite **110/110 OK**.

## 8.6.3 — 2026-12-29 (one-click self-update, English-locale output, portable relative paths, one-page case)

Patch release on top of 8.6.2: the opt-in self-update that landed in the source tree after 8.6.2 is now packaged, together with the English-locale output fixes, portable relative paths and documentation updates. Reconciliation results, audit-chain format, the 13 MCP tools and all output file names are unchanged:

- **English locale output**: the dimension-5 measured line no longer embeds the Chinese classifier (`A3 / B1 + B3 4 / C0 / D1`); dimension-6 ownership cues use the new per-profile `complianceCuesEn` list (9 industries + universal); the security advice line uses `titleEn` in English.
- **Portable workspace path**: when the workspace argument is relative, the summary `base`, the audit-log `workspace`, the Markdown "Workspace" row, the dashboard header and the security block echo it as given instead of an absolute path; `security.source.root` is reduced to the plugin directory name.
- **Tests**: `tests/test_industry_trials.py` gains `build_happy(..., english=True)` and two tests (English-only output, relative path preserved) — 74/74 OK at that point.
- **用户端一键更新（opt-in；默认不联网，仅在用户点击或显式 `--update` 时访问）**:
  - 新增 `modules/updater.py`（纯标准库）：`check` / `apply` / `rollback`，固定 HTTPS 白名单（`registry.npmjs.org`、`api.github.com`、`github.com`、`objects.githubusercontent.com`、`release-assets.githubusercontent.com`，仅 443）；`auto` 先 npm 后 GitHub Release（GitHub 超时 ≥ 15 s）；校验 sha256 / npm integrity（sha512/sha256）/ shasum 任一存在且匹配才继续；解压去顶层目录、拒绝绝对路径与 `..`、跳过符号链接、限制 6000 文件 / 40 MB 单文件 / 300 MB 总量；仅覆盖随包插件文件（跳过 `tests/` `tools/` `bin/` `.pyc` `__pycache__` `.DS_Store`）；在父目录暂存整树并调用候选自带 `feature_gate.py check_package` 预检；备份旧版到 `../.allways_update_backups/`（保留最近 5 份）；原子替换失败自动回滚；`rollback` 走同一预检；`dry_run` 只预演不落盘。
  - **CLI**：`six_check.py` 新增 `--check-update`、`--update`、`--rollback-update`、`--update-bridge`、`--bridge-port`、`--open-board`、`--update-source auto|github|npm`；这些显式动作在对账前短路，不读写工作区；`--format json` / `--locale` 沿用。
  - **本地更新桥**：`--update-bridge` 在 `127.0.0.1:47653`（可改端口）启动仅回环的 HTTP 服务：`GET /health`（无敏感信息，允许任意 Origin）、`OPTIONS /update`、`POST /update`（校验 `Host`、`Origin` 仅限 `http://127.0.0.1:<port>` / `http://localhost:<port>` / `null`、`X-AllWays-Update: 1` 请求头、`Content-Type: application/json`、请求体 ≤ 4096 字节、动作仅 `update|rollback|check`、单并发 409）。
  - **用户端看板**：`render_insight.py` 顶栏新增 `#updateBtn`「一键更新 / One-click update」与 `#updateDialog` 弹窗（`render_dashboard.py` 同步注入）；点击前页面零网络，点击后浏览器只读 npm 元数据，下载/校验/替换经本地桥执行；桥未启动时退化为复制更新命令。看板渲染测试新增 `id="updateBtn"` / `id="updateDialog"` 断言与「无 `http://`」断言。
  - **安全体检口径**：`modules/netsec_guard.py` 新增 `NETWORK_ALLOW = {"modules/updater.py": ...}`，`scan_source` 保持 `networkImports = 0` 并新增 `reviewedNetworkImports` / `networkAllowlist` / `networkAllowReasons`；报告新增「经评审联网例外（仅用户主动更新）」一行；边界说明同步。
  - **功能清单**：`modules/features.json` 新增固定功能 `self-update`（`tier=fixed`、`locked=true`、`entry=modules/updater.py`）→ `features: 22 (fixed 12 / optional 10)`、`shipped files mapped: 62/62`，预设 `minimal 12/4/5 · standard 16/7/9 · full 22/13/16 · publisher 16/7/9`；`updated` 改为 2026-12-29。
  - **测试**：`tests/test_plugin.py` 新增 `TestSelfUpdate` 12 项（假 `fetch`，不访问网络：版本比较、HTTPS 白名单、npm→GitHub 回退与超时、摘要不符、压缩包穿越/符号链接/坏包、随包文件筛选、完整 apply→rollback、校验与门禁拒绝、dry-run/已是最新、桥护栏 200/204/400/403/413/415、UI 片段无 `http://`、无备份回滚），同步更新门禁计数断言；全量 **86/86 OK**。
- **Docs / demo / visual assets**: English demo pages and the re-captured English screenshots, animated tour and clip are generated from the English fixture `examples/quickstart-finance-en` and contain no Chinese sample values or machine paths.
- **Docs / case**: README (zh + en) first screen and `docs/index.html` hero link to the one-page case `docs/case-quickstart.html` (also listed in `sitemap.xml`); `examples/README.md` reproduce command corrected — the Chinese fixture runs with the default zh locale and prints `PASS 6`, the English fixture `examples/quickstart-finance-en` is the one to use with `--locale en`.
- **Release**: version 8.6.3 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt and republished, built 2026-12-29. Source suite **86/86 OK**.

## 8.6.2 — 2026-12-28 (全景洞察看板 allways-insight/3.3：运行明细对照表、术语表 17 条、KPI 不截断；公开视觉资产重制)

只改看板呈现与公开文档/资产，不改变对账结果、审计链、13 个 MCP 工具与任何输出文件名：

- **运行明细对照表**：趋势图下新增可折叠 `<details id="runsDetail">`（表 `#runsTable`），列出与趋势图同一批审计事件的 `# / 时间 / 通过 / 提示 / 不符 / 风险 / 耗时 (s)`，含中英标签与脚注（「—」表示旧事件未记录风险等级）。
- **术语表 9 → 17 条**（中英各 17）：新增六维逐条定义（账号连接 / 实体索引 / 资产实物 / 清单报表 / 口径分层 / 内容权属）、「T0 清分批次 / 凭证链」、「安全风险等级」；原「六相符」条目改为产品口号条目。
- **KPI 文案不截断**：`.kpi-lab` / `.kpi-sub` 由 `nowrap + ellipsis` 改为 `white-space:normal; overflow-wrap:anywhere`，1280 px 与窄卡片下主指标标签不再被省略号切断。
- **公开资产与文档**：README 首图断链修复（`shot-insight-zh.png` → `.webp`）、v8.6.0 历史段版本号错位修正；截图 / og 卡 / 动态导览 / quickstart 视频按 8.6.1 页面重拍；示例与演示页用 8.6.2 引擎重跑（6 PASS / 0 WARN / 0 FAIL，健康分 100 / A+，审计链 9/9，T0 PASS）。
- **测试**：`tests/test_plugin.py` 为 v3.3 断言；源仓库 67/67 + 九行业固件 5/5 = 72/72。
- **发行**：版本 8.6.2（`+cn` / `+global`），CN / Global / 16 家厂商包与 npm 三包、SkillHub 技能包重新打包发布；ZIP 时间戳与构建日期 2026-12-28。

## 8.6.1 — 2026-12-28 (全量可见文案统一为「T0结清，T0结算，T0数据六维互证数据洞察」；安装包重建)

纯文案与发行版修补，不改变对账结果、审计链、13 个 MCP 工具、输出文件名与任何数据结构：

- **可见文案统一**：终端输出、Markdown / CSV / JSON 报告与看板、全景洞察（`render_insight.py`）、能力目录、插件描述、各版 README 中的旧称全部替换为「T0结清，T0结算，T0数据六维互证数据洞察」；英文结论行同步为 `T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified`，不再出现中文结论。
- **保留项**：输出文件名（`六相符_*.csv` / `.md` / `.jsonl` / `.html`）、搜索关键词与标签、英文品牌名 `Six-Way Reconcile`、银行术语「日清月结」保持不变，避免破坏既有脚本、归档与检索。
- **发行**：版本 8.6.1（`+cn` / `+global`），CN / Global / 16 家厂商包与 npm 三包重新打包发布；ZIP 时间戳与构建日期 2026-12-28。

## 8.6.0 — 2026-12-28 (全景洞察看板 allways-insight/3.2：P0→P4 质量闭环 — 防破版 / 结论先行 / 图表降噪 / 导出闭环 / 术语表与移动端)

不改变对账结果、审计链、13 个 MCP 工具与任何输出文件名：

- **P0 防破版**：网格与卡片子项 `min-width:0`；卡片与表格单元格 `overflow-wrap:anywhere`；`td.dim` 取消 `nowrap`；表格 `table-layout:fixed` + 固定列宽（第 1 列 96px、第 2 列 132px、第 3 列 24%）；长文本单元格 `mono-path` 与 `title` 全文。长串注入回归 1440 / 768 / 390 三视口 0 压卡 0 溢出；72 组视口 × 主题 0 溢出。
- **P1 结论先行 + 口径**：首屏新增 `#conclusion` 一句话结论（有提示 / 不符时按 `(-fail, -warn, 名称)` 追加前 2 个优先关注维度）；6 张 KPI 卡全部加口径脚注 `.kpi-basis`（短口径展示 + 完整 `title`，可换行不截断；中英 × 7 视口截断 0）。
- **P2 图表降噪与交互**：趋势图纵轴按数据自适应 `nice_ceiling`，满配参考线仅当不超过纵轴上限时绘制并可用 `#refBtn` 开关（`aria-pressed` + `svg.hide-ref`）；标记改色 + 形双编码（pass 圆 / warn 菱形 / fail 三角）并同步图例；每点 `data-tip` + `<title>`，共享 `#chartTip` tooltip，热力图单元格 tooltip；趋势图可聚焦（`tabindex="0"`），← → ↑ ↓ Home End Esc 键盘读数写入 `#trendReadout`（`aria-live="polite"`）。
- **P3 导出闭环 + 表格搜索排序**：`#downloadBtn` 下载完整 HTML 报告（`T0-insight_<report_id>_<locale>.html`）；`#copyJsonBtn` 复制内嵌机器可读 JSON `#reportPayload`（11 键：report_id、generated、engine、locale、score、grade、checks、evidence、security_risk、audit_chain、t0）；`#checksSearch` 与状态筛选叠加并含空态；检查表 4 列表头 `data-sort` 点击 / Enter / Space 排序并维护 `aria-sort`；打印前保存 / 恢复筛选并展开 `<details>`。
- **P4 术语表与移动端**：`#glossary` 中英各 9 条术语（T0结清，T0结算，T0数据六维互证数据洞察、PASS/WARN/FAIL、综合健康分、证据覆盖、审计链、满配、T0清/T0结、脱敏摘要、报告 ID）；`@media (max-width:520px)` 两列 KPI、图表 / 热力图横滚、搜索整行、表格内边距 7px / 列宽 78px·104px；打印隐藏 tooltip 与读数；最小字号 11px、浅色对比度最低 4.81:1 与 v3.1 持平。
- **测试**：`tests/test_plugin.py` 更新为 v3.2 断言（`allways-insight/3.2` 存在且 `3.1` 不存在，结论条、KPI 口径、搜索、排序、参考线开关、tooltip、复制 JSON、下载、术语表、520px 媒体查询等）；源仓库 67/67 + 九行业固件 5/5 = 72/72；Playwright `verify_v32.mjs` 72 组 0 溢出、长串 3 视口 0 压卡、console / pageerror 0。
- **发行**：版本 8.6.0（`+cn` / `+global`），构建日期与 ZIP 时间戳 2026-12-28。

## 8.5.5 — 2026-12-28 (全景洞察看板 allways-insight/3.1 报告级与美工升级；渲染产物不再误报漏登)

不改变对账结果、审计链、13 个 MCP 工具与任何输出文件名：

- **全景洞察看板 v3（报告级控件）**：`render_insight.py` 生成报告指纹 `report_id`（报告输入 SHA-256 前 12 位，页眉与页脚展示）；可复制的脱敏摘要（中英 10 行，写入内嵌 JSON，`navigator.clipboard` → `execCommand` → `<dialog>` 手动复制三级回退）；全量检查表去掉 24 行截断并加五态筛选（全部 / 有问题 / 通过 / 警告 / 失败）与空态提示；趋势图绘制满配参考线；新增方法说明 `<details>`、打印样式（展开折叠 + 临时全彩）、跳过导航链接、键盘焦点环、`<dialog>` 与 toast、移动端导航次行横向滚动。
- **全景洞察看板 v3.1（美工提质，仅 CSS 层，DOM/JS 零变更）**：最小字号 8.5px → 11px（p10 9.5 → 11px，<12px 文本元素 278 → 95）；浅色主题文字令牌调校（`--ok #047857` / `--warn #a34a08` / `--bad #c81e1e` / `--faint #5a6c85`），全部文字对比度达 WCAG AA（最低 4.81:1，此前 126 处 <4.5:1）；`clamp()` 流式字号、6 组关键帧动效与 `prefers-reduced-motion` 关闭、`text-wrap: balance/pretty`、锚点 `scroll-margin-top`、按压反馈；文件 +0.8%（76.4 → 77.0 KB），64 组视口 × 主题 0 溢出，DOM/JS 变更 0%。
- **核查器修复**：`six_check.py` 将看板渲染产物（`insight-*.html`、`insight_board_*.html`、`six_way_dashboard_*.html`、`T0数据洞察*.html`、`六相符_看板*.html`）按文件名模式视为派生产物（`SELF_PATTERNS` / `_is_self()`），重渲染看板不再被 D4 记为索引漏登 / 幽灵；其他未登记文件仍照常 FAIL。`examples/quickstart-finance` 全量索引补登 3 个看板 HTML。
- **测试**：新增 `test_v855_renderer_artifacts_are_self_not_gaps`（渲染产物豁免、其他未登记文件仍被检出）；`tests/test_plugin.py` 67/67 + 九行业固件 5/5 = 72/72。
- **发行**：版本 8.5.5（`+cn` / `+global`），构建日期与 ZIP 时间戳 2026-12-28。

## 8.5.4 — 2026-12-27（SkillHub 展示补丁：品牌图标 + 展示版本号；内核与 v8.5.3 一致）

仅用于 SkillHub 平台的展示补丁，不随 GitHub / npm / 双版本包发布，内核代码与 v8.5.3 完全一致：

- **展示补丁**：SkillHub 已有 8.5.3 版本不接受带图标的重复提交（HTTP 409 VERSION_EXISTS），故以独立展示版本 8.5.4 上传：`SKILL.md` frontmatter `version: 8.5.4` 与 `version.json` 8.5.4，并随包绑定品牌图标。
- **说明**：8.5.4 不含内核变更；正式内核版本随后直接升级至 **8.5.5**（全景洞察看板 allways-insight/3.1 + 渲染产物豁免），SkillHub 下一次上传即与内核 8.5.5 对齐。

## 8.5.3 — 2026-12-27 (一致性守护：门禁版本同步 + 预设计数核对 + 就绪度漂移检测)

不改变对账结果、审计链、工具契约与输出格式；补齐 v8.5.2 功能模型落地后仍缺失的漂移守护：

- **`modules/feature_gate.py`**：`check` 新增版本同步校验（`features.json` 的 `pluginIdentifier` / `pluginVersion` 对照 `.codebuddy-plugin/plugin.json`，不一致即 FAIL / 退出码 1）；校验 `recommendedPreset` 存在于预设表；拒绝同一功能项内重复的 `mcpTools` / `catalogEntries`；`files` 模式匹配不到任何随包文件时报错。
- **预设计数核对**：`check` 解析全部预设并把真实暴露面写入输出——文本新增 `version:` 与 `presets resolved (features/tools/catalog): minimal 11/4/5 · standard 15/7/9 · full 21/13/16 · publisher 15/7/9`，`--json` 增 `version`（manifest / plugin / inSync）与 `presets` 字段。
- **`modules/release_readiness.py`**：`manifest` 检查增 `modules/features.json` 存在性、schema / identifier / version / 预设名一致性（`manifest` 明细附 `feature gate 21 (11 fixed + 10 optional)`）；`editions` 检查增 `editions/cn/listing.json`、`editions/global/listing.json`、`marketplace/listing.json` 的 `pluginVersion` 与内核版本比对，漂移即 FAIL。
- **措辞**：`features.json` 全量预设改称「全量版（与 8.5.1 全功能等价）」（原「当前 8.5.1」易误读为当前版本）。
- **测试**：新增 `test_v853_feature_gate_version_sync_and_presets`、`test_v853_readiness_metadata_drift_guards` 两用例（`tests/test_plugin.py` 66/66 + 九行业固件 5/5 = 71/71）。
- **发行**：版本 8.5.3（`+cn` / `+global`），构建日期与 ZIP 时间戳 2026-12-27。

## 8.5.2 — 2026-12-27 (功能门禁：固定底座 + 用户自选；数据一致性修复；全景洞察看板入目录)

不改变对账结果、审计链与既有输出文件名；把「固定运营必备 + 用户自由加减」做成声明式门禁，并修复全量盘点发现的元数据漂移：

- **功能门禁**（`modules/feature_gate.py` + `modules/features.json`，schema `allways-features/1`，随包固定）：**固定 11 项**（六维引擎、基线漂移、行业配置、XLSX 读取与勾稽规则、审计链、内嵌安全基线、基础看板、CI 门禁、包合规、MCP 协议骨架、门禁本身）锁定不可关；**自选 10 项**（上下文套件 4 项、`security-audit`、`t0-ledger`、`variance-attribution`、`release-readiness`、`capability-catalog`、`insight-board`）可按 `enable` / `disable` 增减（支持套件 id `context-suite`）。开启 `ctx-fold` 自动带上 `ctx-ledger`，关闭 `ctx-ledger` 连带停用 `ctx-fold`；关闭固定项报错 exit 2。
- **预设**：`minimal` 11 项 / 4 MCP 工具 / 5 目录 · `standard`（推荐起步）15 / 7 / 9 · `full`（**默认**，与 8.5.1 全量行为一致）21 / 13 / 16 · `publisher` 15 / 7 / 9。
- **MCP 生效**：`mcp/server.py` 解析 `ALLWAYS_FEATURES_PROFILE`（预设名或 profile 文件路径）、`ALLWAYS_FEATURES_WORKSPACE` 与调用侧 `<workspace>/.allways_features.json`；`tools/list` 只返回启用工具，`tools/call` 对已禁用工具返回 `isError` 说明；profile 非法时回退全量并写 stderr 警告，不崩溃。
- **D1 修复**：全景洞察看板 `render_insight.py` 成为能力目录第 16 条条目 `insight-board`（14 CLI + 2 MCP；国内导出 14 条），`SKILL.md` 增加渲染步骤与 MCP `feature_gate` 说明，`render_insight.TOOLS` 补齐 13 个工具。
- **D5 修复**：新增全景洞察看板渲染测试（缺摘要 WARN / 正常摘要 / T0 账本 / zh|en），此前引用次数为 0。
- **D2/D3/D4 及连带修复**：`marketplace/listing.json`、`editions/*/listing.json`、`editions/*/plugin.ext.json` 中 "nine / ten / eleven / 十 / 十一工具"、"fifteen / 15 条能力" 统一为十三工具 / 16 条；`editions/cn/README.md`、`editions/global/README.md`、`marketplace/VENDOR_MATRIX.md`、`editions/*/VENDOR_MATRIX.md`、`editions/global/references/vendor-distribution-matrix.md`、`SECURITY.md`、`modules/README.md`、`mcp/server.py` 文案、`tool-contract.md` 同步；`profiles/industries.json` 描述版本改为当前版本；`tools/build_vendors.py`（14 处硬编码）与 `tools/build_official_pr.py` 改从 `.codebuddy-plugin/plugin.json` 读取版本；README 双版本对照「内核」与「已注册」更新为 8.5.2，新增 8.5.2 章节与功能门禁模块行。
- **测试**：`tests/test_plugin.py` 新增功能门禁解析 / 预设 / 允许自选依赖闭包 / 固定项拒绝 / profile 文件 / MCP tools/list 过滤与 tools/call 拒绝 / 非法 profile 回退 / 全景洞察看板渲染用例，并更新 16 条目录断言；全量结果见 README 徽章。
- **发行**：版本 8.5.2（`+cn` / `+global`），构建日期与 ZIP 时间戳 2026-12-27。

## 8.5.1 — 2026-12-27 (补丁：独立技能包自检修复与边界情况)

不新增能力、不改数据格式与工具契约；修复独立技能包（扁平目录形态：SkillHub / WorkBuddy / ADP）自检暴露的问题：

- **P0 · `modules/ctx_fold.py`**：`unfold` 校验失败时文本模式不再抛 `TypeError` traceback——改为单行错误（中/英）写 stderr 并以退出码 3 结束；`--json` 维持 `verified=false` + exit 3。
- **P1 · `modules/variance_attrib.py`**：0 条差异时 `attributionRate` / `countAttributionRate` 由 `1.0`（易读成 100%）改为 `null`；Markdown 显示 `N/A（0 条差异）` / `N/A (no variances)`，文本摘要 `rate N/A`；`--init-sample` 在文本模式打印样例复跑命令；`mcp/server.py` 的 `variance_attribution` 摘要兼容 `None`。
- **P1 · 版本号统一回退 `version.json`**：`ctx_fold` / `ctx_inspect` / `ctx_ledger` / `t0_ledger` / `workbench` / `catalog` / `variance_attrib` / `release_readiness` / `six_check.py` 在独立技能包内解析到真实版本（原 `0.0.0`）。
- **P1 · 布局感知自检**：`modules/catalog.py check` 识别独立技能布局（扁平 `scripts/`、`modules/`；`surface=="mcp"` 的 2 条不计缺失，输出 `standalone skill layout: 2 MCP entry(ies) not bundled`）；`modules/release_readiness.py` 新增 `detect_layout()` 与技能包检查（manifest / bundle / catalog / entrypoints 纯 AST 静态校验 / documentation 含 MIT LICENSE），报告增 `layout` 字段。独立技能包由 4 问题 exit 1 / 30.0 D blocked → 0 问题 exit 0 / 90.0 A conditional；补 checksums + tests 证据后 **100.0 A+ ready**；插件源码树输出维持 90.0 A conditional 不变。
- **P3 · 文档与时间戳**：`modules/README.md` 条数纠偏（`15 entries: 13 CLI + 2 MCP`，CN 13 / Global 15）；`references/tool-contract.md` 同步 N/A、布局检查、exit 3 语义与 `SOURCE_DATE_EPOCH`；`release_readiness.py` 的 ZIP 时间戳默认固定（确定性），可用 `SOURCE_DATE_EPOCH` 覆盖（<1980 回退固定值）。
- **测试**：`tests/test_plugin.py` 新增 `test_v85_standalone_skill_layout_self_checks`（独立技能包布局 catalog/版本/就绪度/删 LICENSE 阻断），并补 ctx_fold exit 3、0 差异 N/A、init-sample 提示断言；全量 **66/66 OK**。
- **发行**：技能包构建补 `LICENSE.md`（MIT）入包；版本 8.5.1（`+cn` / `+global`），构建日期与 ZIP 时间戳 2026-12-27。

## 8.5.0 — 2026-12-26 (八项功能全部落地：差异根因归因与预测 + 发行就绪度与合规证据包)

- **第 7 项功能 — 差异根因归因与预测** `modules/variance_attrib.py`（MCP `variance_attribution`，能力目录 `variance-attrib`，schema `allways-variance-attribution/1`）：
  - 输入自动发现 `六相符_金额勾稽差异.csv` / `T0清结_其他账本差异.csv`、`T0清结_六本账.json`（拦截重复扣费上下文与 `t0_explanations`）和 `date,variance` 日序列；`--init-sample` 写入 10 行覆盖全分类的样例差异与 8 日样例序列。
  - 确定性根因分类：`duplicate_entry`（重复入账/重复扣费）· `missing_on_right` · `missing_on_left` · `timing_or_deadline` · `rounding` · `unit_scale`（10/100/1000/10000 倍数量级）· `billing_classification`（计费口径/缓存归类）· `data_quality` · `rule_error`；`amount_mismatch` 与 `unclassified` 明确为**未归因残差**（`attributed=false`），不冒充已解释。每行带 `rowId`、置信度、绝对差额与证据码；根因按绝对金额汇总占比/置信度/建议动作；同时给出金额口径与笔数口径归因率；`--strict` 有残差时退出 1。
  - 线性趋势预测：日序列 ≥3 点做普通最小二乘，输出每日斜率、截距、样本内 MAE/RMSE/MAPE、残差标准差、一步留出回测误差与 90% 预测区间（t=1.645 正态近似）；少于 3 点返回 `forecast.available=false` 与原因，绝不伪造预测；边界为本地统计外推、非训练型机器学习模型、非承诺。
- **第 8 项功能 — 发行就绪度与合规证据包** `modules/release_readiness.py`（MCP `release_readiness`，能力目录 `release-readiness`，schema `allways-release-readiness/1`）：
  - 九项加权本地检查（合计 100）：`manifest` 15 · `editions` 10 · `catalog` 10 · `mcp_contract` 15（本地加载 `mcp/server.py`，校验工具数、唯一名、必填字段、`HANDLERS` 对齐、`openWorldHint=false`、版本一致）· `documentation` 10（9 份必需文档 + MIT 许可全文 + 版本提及）· `offline_baseline` 10（复用 `netsec_guard.scan_source`）· `integrity_checksums` 10（`--checksums` sha256sum 校验）· `tests_evidence` 10（JSON 或 unittest 文本，`--tests`）· `hygiene` 10（无 `.DS_Store`/敏感文件，缓存计入排除说明）。
  - 评分：PASS 计全权重、WARN 计半权重、FAIL 计 0 → 0–100 分与 A+/A/B/C/D 等级；结论 `ready`（全部 PASS 且已提供校验和+测试证据）/ `conditional`（无 FAIL 但有 WARN）/ `blocked`（任一 FAIL，退出 1）。未提供校验和/测试证据只记 WARN，绝不伪造 PASS。
  - 输出 `<out>.md` + `<out>.json` + 可选确定性 `<out>.zip`（固定时间戳，含证据副本书），附 SHA-256 证据索引与边界声明：自评与证据归集，不是认证、法律意见、渗透测试或市场审批；全本地、零网络。
- **MCP / 能力目录 / 文档**：MCP 工具 11 → **13**（新增 `variance_attribution`、`release_readiness`）；能力目录 13 → **15** 条（国内导出 13 条，仍省略 2 个 MCP 条目）；`mcp/README.md`、`SKILL.md`、`modules/README.md`、`references/tool-contract.md`、README 中英、插件清单与双版本 `plugin.ext.json` / listing 同步；版本 8.5.0（`+cn` / `+global`）。
- **验证**：`tests/test_plugin.py` 60/60（新增 v8.5 模块/预测/门控/T0 上下文/MCP 用例）、`tests/test_industry_trials.py` 5/5、`catalog check` 15 capabilities / 0 problems、官方校验器 valid；详见发行回执。

## 8.4.0 — 2026-12-25 (账本命名升级：大模型 / Token 统计口径 + 四组其他数据六本账)

- **六本 T0 数据洞察账本改用主流大模型 / Token 统计命名**（旧键保留为别名，输出文件名不变，`ledgers[]` 增 `alias` / `aliases`）：
  - 1 事件账 → **Token 消耗账** `token_consumption`（旧 `event`）· 2 清分账 → **Token 清分账** `token_breakdown`（旧 `clear`）· 3 结算账 → **费用结算账** `cost_settlement`（旧 `settle`）· 4 头寸账 → **配额头寸账** `quota_position`（旧 `position`）· 5 凭证账 → **调用凭证账** `call_voucher`（旧 `voucher`）· 6 差异账 → **未归属差异账** `unattributed_variance`（旧 `variance`）；相符口径同步改写为 Token / 调用 / 费用 / 配额语境，报告增列 `键 / Key` 与命名口径说明。
  - 命名参照：OpenAI `prompt_tokens / completion_tokens / cached_tokens`、Anthropic `input_tokens / output_tokens / cache_read_input_tokens / cache_creation_input_tokens`、Gemini `promptTokenCount / candidatesTokenCount / cachedContentTokenCount`、DeepSeek `prompt_cache_hit_tokens / prompt_cache_miss_tokens`，以及 DSH 生态统计面板（Billion Context / DSH context / Better Sidebar / DSH market）的 Token 统计 / 耗时统计 / 调用统计 / 费用统计分类。
- **其他数据六本账：四组六本账（`t0_ledgers.json` 新增 `groups`）**：
  - `token_mix` **Token 构成六本账**（Token 统计）：输入账 `input_tokens` · 输出账 `output_tokens` · 工具账 `tool_tokens` · 缓存命中账 `cache_read_tokens` · 缓存写入账 `cache_write_tokens` · 未归属账 `unattributed`；
  - `latency` **耗时六本账**（耗时统计）：模型等待账 `model_wait` · 模型思考账 `thinking_time` · 模型回复账 `output_time` · 工具参数账 `tool_args_time` · 工具执行账 `tool_exec_time` · 其他开销账 `other_overhead`；
  - `invocation` **调用六本账**（调用统计）：全部会话账 `sessions` · 轮次账 `turns` · 模型调用账 `model_calls` · 工具调用账 `tool_calls` · 技能加载账 `skill_loads` · 命令执行账 `command_runs`；
  - `cost` **费用六本账**（费用统计）：输入费用账 `input_cost` · 输出费用账 `output_cost` · 缓存读费用账 `cache_read_cost` · 缓存写费用账 `cache_write_cost` · 工具费用账 `tool_cost` · 费用差异账 `cost_variance`。
  - 每个槽位引用 `pairs[].id`，每组独立给出 PASS/WARN/FAIL 与槽位状态；缺槽位 `other_group_incomplete` 只记 WARN（证据门控），未知组 `other_group_unknown` / 未知槽位 `other_group_unknown_slot` / 缺失规则 `other_group_missing_pair` 记 FAIL；`t0_explanations.*` 可把组内差异降级为 WARN。`t0.other` 新增 `groups / groupCount / groupPass / groupWarn / groupFail`。
- **样例数据**：`--init-sample` 追加 8 个用量 ↔ 账单样例（`t0_usage_* / t0_bill_*`：Token、耗时、调用、费用各一对），样例 `t0_ledgers.json` 声明四组 24 个槽位 + 订单↔收款 1 对；样例仍 PASS（六本账 6/6，四组 24/24 槽位，25 条对账规则）。
- **洞察看板**：T0 区块其他账本面板新增四组六本账卡片（组名 + 统计面板名 + 状态 pill + 六槽位状态芯片），摘要面板增加「其他四组六本账（槽位）N/N PASS」，底部命名口径更新；中英双语、深浅主题。
- **MCP / 目录 / 文档**：`t0_ledger` 工具描述更新为 Token 命名与四组六本账；能力目录 `t0-ledger` 条目更新；`plugin.json` / 国内版与海外版 `plugin.ext.json`、README、README_EN、`modules/README.md`、`SKILL.md`、`references/tool-contract.md` 同步；版本 8.4.0（`+cn` / `+global`）。
- **验证**：`tests/test_plugin.py` 58/58 OK、`tests/test_industry_trials.py` 5/5 OK、`catalog check` 13 capabilities / 0 problems、官方校验器 valid；样例与组边界路径（缺槽位 WARN、槽位失配 FAIL、解释降级、未知组/槽位/规则 FAIL、`--redact`）验证通过；headless Chromium 中英 / 深浅主题渲染 0 console error。

## 8.3.0 — 2026-12-25 (T0清 / T0结 / T0六本数据洞察账本：银行「日清月结」升级为 T0)

底层逻辑理论：银行等金融机构账本基础理论「**日清月结**」，提质升级为 **T0清、T0结、T0六本数据洞察账本、以及其他数据六本账本相符**。

- **新增** `modules/t0_ledger.py`（纯标准库、离线、只读输入）：
  - **T0清**：按 `event_id` 幂等清分——完全相同的重放只入账一次并计入 `duplicates`（重复扣费拦截），同一 `event_id` 内容不一致整组拒绝；冲正（`reversal_of`）校验同账户、反方向、等金额、仅可冲正一次，`orphan_reversal` / `double_reversal` / `reversal_mismatch` 全部入差异账；确定性清分批次 `T0C-YYYYMMDD-xxxxxxxx`。
  - **T0结**：按账户（或当全部有效结算行带 `batch` 时按清分批次）勾稽 `清分净额 ↔ 结算到账`，输出 `unsettled` / `settlement_excess` 差异；结算日期晚于清分日记 `t0_late_settlement`（跨日结，非 T0）；逐笔哈希链凭证 `T0V-YYYYMMDD-0001-xxxxxxxx` 写入 `T0清结_凭证.jsonl` 并校验链完整与凭证合计＝结算合计。
  - **T0 六本数据洞察账本**：事件账（账账·总账）· 清分账（账账·明细）· 结算账（账款）· 头寸账（账实）· 凭证账（账据）· 差异账（账表），每本给出 PASS/WARN/FAIL 与相符口径；金额全程 `Decimal` 保留两位小数。
  - **其他数据六本账本相符（内外账）**：`t0_ledgers.json`（`allways-t0-ledgers/1`：主键 + 金额或数量×单价 + 容差）声明任意多组其他账本对（如订单↔收款），复用 `reconcile_rules` 评估，差异并入差异账与 `T0清结_其他账本差异.csv`。
  - **证据门控**：缺结算数据 / 缺余额声明 / 未声明其他账本 → WARN（`settlement_unverified` / `position_unverified` / `other_ledgers_unconfigured`），绝不伪造 PASS；`t0_explanations.*` 按差异键给出原因后降级为已解释差异；`--redact` 掩码账户/业务单号/结算单号；`--sample` 标记样例；`--init-sample` 写入确定性样例数据；`--strict` WARN 即非零退出；`--no-audit` 不追加审计事件。
  - **产物**：`T0清结_六本账.json` / `.md`、六本账 CSV（`T0清结_事件账/清分账/结算账/头寸账/凭证账/差异账.csv`）、`T0清结_结算明细.csv`、`T0清结_凭证.jsonl`、`T0清结_其他账本差异.csv`，并向 `六相符_审计日志.jsonl` 追加一条链式审计事件。
- **MCP**：新增第 11 个工具 `t0_ledger`（复用既有 `reconcile` 连接器，无需新授权）；参数限工作区相对路径，返回 verdict / 六账本状态 / 汇总。
- **洞察看板**：`render_insight.py` 读取 `T0清结_六本账.json`，渲染 T0 区块（T0清 → 清分批次 → T0结 → 未结 流程、六本账卡片含银行相符口径、其他数据账本与清结摘要面板）、导航项与 T0 相关行动建议；中英双语、深浅主题。
- **能力目录与元数据**：新增 `t0-ledger` 能力（13 条能力），插件描述 / 关键词 / 连接器说明写入 T0 理论升级；`catalog check` 13 capabilities / 0 problems。
- **验证**：样例 PASS 6/0/0 且其他账本 PASS；边界夹具（重复冲突、无效金额/零金额/无效方向、孤立冲正与重复冲正、跨日结算、超结、余额不符）产生 12 条差异并 FAIL；解释表使全部 fail 差异降级为 WARN；批次模式、中文表头列名、`--redact`、`--locale en`、缺文件 WARN 路径、MCP `t0_ledger` 调用均验证；headless Chromium 中英 / 深浅主题 / 420px 宽度 0 console error、无横向溢出。

## 8.2.0 — 2026-12-25 (T0数据洞察 v2「Aurora Glass」美工与可视化全面升级)

- **Redesigned** `skills/six-way-reconcile-dashboard/scripts/render_insight.py`: the panoramic insight board is rebuilt as an aurora command-center dashboard — layered radial light, masked grid, glass cards, tabular numerals, gradient display type, sticky top bar with section nav.
- **New visual analytics**: animated SVG composite health gauge with score-band colours and A+/A/B/C/D grade; six SVG ring meters (PASS share per dimension); SVG verdict trend chart (pass / warn / fail, gradient area, hover tooltips); 26-week activity heat-map with month + weekday labels and a 5-level scale; full check registry sorted fail → warn → pass; security posture scale with stat tiles and severity pills; context footprint tiles; MCP capability chips; numbered remediation cards.
- **New theming**: dark theme by default, light theme one click away; choice persists via `localStorage`, with a pre-paint boot script (no flash) and `prefers-reduced-motion` support.
- **Localisation**: every UI string — nav, KPI labels, table headers, risk scale, empty states, footer — is bilingual zh/en, selected by `--locale` (English boards no longer show Chinese advice, footer or profile label).
- **Still offline by design**: one self-contained HTML file, zero network, zero external fonts/CDNs/scripts/images, zero credentials, zero telemetry; output path still confined to the workspace.
- **Verified**: rendered EN / ZH / light / mobile / stress (warn+fail+high risk+broken chain) fixtures in headless Chromium with 0 console errors; HTML structure, CSS braces and SVG gradient ids validated; plugin tests 53/53, industry trials 5/5, catalog check 12 capabilities / 0 problems.

## 8.1.1 — 2026-12-25 (全景洞察看板修复 + 能力目录版本对齐 + 测试基线修复)

- **Fixed** `render_insight.py` per-dimension meters and anomaly drill-down: row `status` in `_six_check_summary.json` is upper-case (`PASS`/`WARN`/`FAIL`) while the renderer compared lower-case only, so all six dimension bars read `0.0% / 0 pass` and the anomaly drill-down always showed “none”. Status is now normalised (`strip().lower()`) for both the meters and the drill-down table.
- **Fixed** `render_insight.py` English locale: action advice is now bilingual (zh/en picked by `--locale`), the footer is localised, and the verdict sub-line uses the profile's `labelEn`; previously English boards mixed Chinese advice, footer and industry label.
- **Fixed** `modules/catalog/catalog.json` `pluginVersion` lagging behind the manifest (catalog check: 1 problem → 0). Catalog `check` is clean again (12 capabilities, 0 problems).
- **Fixed** release test baseline: 13 hard-coded `8.0.0` version assertions now read the version from `.codebuddy-plugin/plugin.json` (`VER`), stale expectations for the 8.1.0 display-name / connector declaration / `${PLUGIN_ROOT}` mcp wiring were updated, and `tools/build_official_pr.py` follows the manifest version. `tests/test_plugin.py` 53/53 and `tests/test_industry_trials.py` 5/5 pass.
- **Bumped** versions to 8.1.1 / 8.1.1+cn / 8.1.1+global; rebuilt CN/global editions, 16 vendor packages and the master bundle; MCP server info, dashboard headers and all manifests report 8.1.1.

## 8.1.0 — 2026-12-25 (显示名升级为「T0数据洞察」+ 全景洞察看板)

- **Changed** display metadata to the WorkBuddy connector schema: `extensions.ai.workbuddy.display.name` / `name_zh` = **T0数据洞察**, `name_en` = T0 Data Insight, with zh/en descriptions, examples and data-insight keywords; added 256×256 PNG icon at `ai.workbuddy/assets/icon.png` (rendered from the existing SVG). Plugin identifier `six-way-reconcile` is unchanged.
- **Added** `skills/six-way-reconcile-dashboard/scripts/render_insight.py` — one self-contained offline HTML panoramic insight board (`T0数据洞察_全景洞察.html`) that fuses workspace artifacts already produced by the plugin: `_six_check_summary.json` (six-dimension verdict, evidence coverage, industry profile, security posture), `六相符_审计日志.jsonl` (audit-chain events, activity heatmap, pass/warn/fail trend, security-risk trend), `.allways_ctx/ctx_history.json` (context composition/trend when present) and the 12-capability catalog. Adds a composite health score, risk-ranked remediation advice and anomaly drill-down beyond a plain usage dashboard. No network, no external assets.

## 8.0.0 — 2026-12-25 (Offline network/data security audit + 16-vendor distribution packages)

- **Added** `modules/netsec_guard.py` — offline network-security and data-leak guard (`allways-netsec/1`). Source baseline AST-scans bundled runtime scripts (`modules/`, `mcp/`, `skills/`): 0 network client imports, 0 dynamic code execution (`eval`/`exec`/`os.system`/`popen`), `subprocess` only in the disclosed allowlist (`mcp/server.py`, `modules/workbench.py` read-only git, `scripts/run_checks.py` CI gate), 0 hard-coded credential literals, 0 sensitive filenames. Workspace scan (bounded by `--max-files` default 400 and `--max-bytes` default 200000) flags private key blocks, cloud/API tokens (AKIA/ASIA/sk-/ghp_/github_pat_/xox/AIza/glpat-/npm_), JWTs, password/secret assignments, PRC resident IDs, bank cards, mobile numbers, e-mails and `.env`/key filenames. Every hit is masked (`••••[length]`) — raw values are never emitted, written or stored. Risk level high/medium/low; 10 recommendations with PRC Cybersecurity Law / Data Security Law / PIPL and GDPR/OWASP references; explicit boundaries (not a penetration test, not legal advice, not a compliance certificate). CLI: `[workspace] [--json] [--locale zh|en] [--report FILE] [--strict]`; exit 1 on high (or medium with `--strict`), 2 on bad arguments/escaping report path.
- **Added** security posture in every check — `six_check.py` records `security` (source + bounded workspace scan, 120 files / 128 KB) and `security_report` in `_six_check_summary.json`, prints `SECURITY risk=…`, and with `--security-report` writes `六相符_网络安全体检.md` (added to the self-artifact ignore list so it never counts as a ghost). The audit event records `securityRisk` and `securityFindings`. The dashboard shows security posture and adds a risk banner when medium/high.
- **Added** 10th MCP tool `security_audit` — offline audit over MCP with `workspace`, optional `locale`, `report` (writes `六相符_网络安全体检.md`) and `max_files` (50–1000); masked results only; structured risk level; invalid input returns `isError` without a stack trace.
- **Added** `tools/build_vendors.py` + `tools/vendors.json` — 16 vendor distribution-grade packages built from the matching edition plus vendor adapters: Anthropic Claude (`.claude-plugin/plugin.json`, `marketplace.json`, `.mcp.json`, `CLAUDE.md`, Claude skill zip), Google Gemini CLI (`gemini-extension.json`, `GEMINI.md`), OpenAI-compatible (`AGENTS.md`, Chat Completions + Responses tool schemas), Amazon Bedrock (`tools.bedrock.json` `toolConfig`, notes that Agents action groups need a hosted HTTPS endpoint), generic MCP stdio config for xAI, Alibaba Qwen, DeepSeek, ByteDance Doubao, Moonshot Kimi, Zhipu GLM, Tencent Hunyuan, Baidu ERNIE, Huawei Pangu, Meta Llama/Muse, Mistral AI and NVIDIA Nemotron. Tool schemas (`tools.schema.json`, `tools.openai-chat.json`, `tools.openai-responses.json`, `tools.gemini.json`, `tools.bedrock.json`) are generated live from `mcp/server.py` (10 tools). Each zip carries `VENDOR.json`, `INSTALL.md`, `CHECKSUMS.sha256`; fixed timestamps make builds byte-reproducible. Status is uniformly `distribution-package-ready` with `submitted: false`, `listed: false`.
- **Added** docs `marketplace/VENDOR_MATRIX.md` / `editions/global/VENDOR_MATRIX.md` and `references/网络安全建议与实施报告.md` / `editions/global/references/vendor-distribution-matrix.md`.
- **Updated** catalog to 12 capabilities (`netsec-guard`), CI gate `run_checks.py` to build and count the 16 vendor packages, and tests to 53 (netsec source/workspace scan, six_check security summary/report/dashboard, MCP `security_audit`, vendor build + reproducibility + adapter layouts + schemas, official-market PR bundle).
- **Added** `tools/build_official_pr.py` — offline builder for a PR against the CodeBuddy official marketplace (`https://cnb.cool/codebuddy/marketplace`): CN payload without dev-only files, plain `8.0.0`, concise zh/en descriptions, root `mcp.json` (plus `extensions.ai.workbuddy.connectors` declaration required by the validator), marketplace entry upsert, WorkBuddy validator + `codebuddy plugin validate`, patch, PR body, reviewer notes, manifest and submission steps; rejects non-HTTPS and placeholder URLs; `submitted: false`, `listed: false` always.
- **Changed** `tools/build_official_pr.py`: required publisher links are `homepage` / `support` / `privacy` / `terms`; `repository` is optional (128 of 206 entries in the official marketplace omit it) and is validated like the others when supplied; `missingLinks` now lists only required fields.
- **Fixed** `editions/global/mcp.json` now uses `${CODEBUDDY_PLUGIN_ROOT}` (the CodeBuddy CLI substitutes `${CODEBUDDY_PLUGIN_ROOT}` / `${CLAUDE_PLUGIN_ROOT}`; `${PLUGIN_ROOT}` was not substituted).
- **Fixed** stale "nine tools" wording in the Global extension metadata, catalog `mcp-server` summary and listing features, and the CN README item 14 (now ten tools incl. `security_audit`).
- **Bumped** versions to 8.0.0 / 8.0.0+cn / 8.0.0+global; listing feature/long-description updates in all three listing files.

## 7.0.0 — 2026-12-25 (Priority actions from the nine-industry trial review: trust, configuration, depth)

- **Added** composite entity keys — `entityKeyFields` (ordered field list) is the single source of truth, `entityKeyAliases` maps each field to aliases, `entityKeyNames` is derived and must contain every field/alias; `catalog check` now enforces this and the `files` role map. D2 compares key tuples (same key with different sub-key is not a duplicate; real duplicates fail with `重复主键N`).
- **Added** evidence gating — missing inventory / manifest / ownership evidence yields WARN with an explicit "cannot confirm" note instead of a PASS; an empty workspace is P0 / W6 / F0; `--strict` exits 1 on WARN; D6 passes only with a real ownership document and unique paths.
- **Added** reverse index check — indexed paths absent on disk become `ghost` paths in D4 FAIL with examples; `六相符_金额勾稽差异.csv` joins the self-ignore list.
- **Added** `modules/xlsx_lite.py` — stdlib XLSX reader for the first worksheet's cached values (shared/inline strings, numbers, booleans). `six_check` reads `.xlsx` inventories, verification tables and rule inputs natively; profiles gain `files` role globs (top level first, shallow walk, `*_sync`/`*同步目录*` folders); a missing `*.csv` tries the same-named `.xlsx`.
- **Added** scoring industry detection — `groups` (+5), `industry` (+3) and each `detect` hit (+1); ties within 1 point set `ambiguous` with candidates in the D5 note and `detection` in the summary (`method`, `score`, `candidates`); `--industry` still overrides.
- **Added** multi-layer key rows (no layer column → all non-empty key rows; with `分类`, only `A·` rows count) and duplicate-header detection in any table (`重复表头N` → D4 FAIL).
- **Added** `modules/reconcile_rules.py` — declarative rules schema `allways-reconcile-rules/1` → `allways-reconcile-result/1`: `amount` (direct amount, or `qty` × `unit`, tolerance) and `date_limit` (`maxDays`, optional `businessDays` that exclude weekends only). `--rules FILE` (workspace-relative, escaping → exit 2) or auto-discovered `reconcile_rules.json` / `*勾稽规则*.json`; variances written to `六相符_金额勾稽差异.csv`; rule/data errors are recorded per rule (`errorCount`) and fail D4 instead of crashing.
- **Added** `--redact` (hash-prefix `••xxxxxxxx` masking of every entity key, account nickname, variance key/values, CSV rows and stdout) and `--sample` (sample-data banners in Markdown/JSON/stdout plus summary/audit flags).
- **Extended** magic headers to 20 file types across 14 families (`ofd`, `xml`, `eml`, `csv`, `json`); zero-byte files always fail asset integrity.
- **Deepened** nine industry profiles to `tested` (the ladder is `configured → tested → verified`; tested means fixture-tested, not production-verified): layer labels, ledgers, `p0–p2` / `p0En–p2En`, extra `detect` globs and asset examples, key fields and file roles. `profiles/_template.json` + `catalog.py new-industry <key>` scaffold a new profile that passes `catalog check`.
- **Updated** MCP: `six_way_reconcile` accepts `redact`, `sample`, `rules`; `list_industry_profiles` returns `entityKeyFields`, `entityKeyNames`, `statusLadder` and explains that `tested` ≠ `verified`; dashboard shows detected industry, status, ambiguity candidates and redaction/sample banners. Catalog grows to 11 entries (`reconcile-rules`, `xlsx-lite`).
- **Tests**: fixtures for all nine industries baked into `tests/test_industry_trials.py`; core suite extended for composite keys, evidence gating, ghost paths, XLSX, redaction/sample, rule variances/errors, magic headers, ambiguity, profile checks and scaffolding.
- **Bumped** versions to 7.0.0 / 7.0.0+cn / 7.0.0+global.

## 6.0.0 — 2026-12-25 (Reversible fold, trend history, workbench 2.0, catalog 2.0, nine MCP tools)

Deepens the context suite by studying four DSH ecosystem plugins — billion-context,
dsh-context, Better Sidebar and DSH Market — and re-implementing only capability
classes and data designs with the Python standard library (see
`references/上下文套件对标分析.md`; Global edition: `references/context-suite-benchmark.md`).
No third-party code is bundled and no affiliation or runtime compatibility is claimed.

- **Added** `modules/ctx_fold.py` — reversible layered folding. `fold` chunks
  sources and builds extractive digest blocks (level 1) while keeping exact text
  in `.allways_ctx/blobs/<sha256>.txt`; `refold` nests blocks (level + 1);
  `unfold` verifies SHA-256 and exits 3 on tampered blobs; `search` covers
  digests plus optional visible files; `status` reports window usage, pressure
  and integrity. Deterministic ids `f<level>-<8 hex>`, idempotent re-fold. Not an
  API proxy; never edits client configuration. Tested as P24.
- **Enhanced** `ctx_inspect.py` — `--track` records compact history in
  `.allways_ctx/ctx_history.json` (tokens, files, pressure, categories, deltas);
  `--trend` renders the history table in Markdown/JSON. `.allways_ctx` is
  excluded from workspace scans (six_check, ctx_inspect, ctx_ledger, workbench).
  Tested as P25.
- **Enhanced** `workbench.py` to 2.0 — seventh `fold` tab from the fold store
  (null + hint when absent), Ctrl/Cmd+K copy-only command palette (switches tabs
  or copies CLI recipes; never executes), keys 1–7, clipboard fallback, palette
  dark mode. Tested as P26.
- **Enhanced** `catalog.py` + catalog to 2.0 — 9 entries (new `ctx-fold`),
  `facets`, `recommend --query/--tag` with explicit match reasons, `feed
  --edition cn|global` emitting `allways-market-feed/2` (CN 7 / Global 9),
  stricter `check` (slug ids, relative entries, non-empty bilingual summaries
  and tags). Tested as P27.
- **Added** ninth MCP tool `context_fold` (`fold/refold/unfold/search/status`)
  plus `track`/`trend` flags on `inspect_context`. Block ids must match
  `f<n>-<8 hex>`; `target` 0.05–0.95; `window` >= 100; paths stay inside the
  workspace; tampered blob yields `isError` with structured `verified: false`.
- **Bumped** versions to 6.0.0 / 6.0.0+cn / 6.0.0+global; tests 35 -> 39.

## 5.0.0 — 2026-12-25 (Context suite 5.0, eight-tool MCP, richer workbench & catalog)

Deepens the four capability classes imported in 4.x and makes them reachable both
from the CLI and over MCP.

- **Added** `ctx_ledger.py --focus TERMS` (ranking boost only, text is never
  rewritten) and `--merge PRIOR.json` (carries up to 35% of the budget forward
  with `carried: true` markers, `merged` summary with `priorDuplicates`, prior
  tokens counted as input in the compression ratio, prior lines de-duplicated).
  Tested as P20.
- **Added** `ctx_inspect.py --preset 32k|128k|200k|1m`, `total.pressure`
  (`ok` / `elevated` / `high` / `over`), duplicate text groups by 16-char
  SHA-256 prefix with reclaimable tokens, and JSON printed to stdout when
  `--out` is omitted. Tested as P21.
- **Enhanced** `workbench.py`: `prefers-color-scheme: dark` styling, keyboard
  shortcuts (1–6 tabs, `/` search, Esc clear) and a context snapshot panel read
  from `_ctx_snapshot.json` with graceful degradation. Tested as P22.
- **Enhanced** `catalog.py` + catalog: new `module-tools` entry (8 capabilities
  in total), `list --surface cli|mcp`, `export --format md`, stricter `check`
  (tags, `summaryZh`, `parityOf` type, surface enum). Domestic export omits
  both MCP entries.
- **Added** four MCP tools — `context_ledger`, `inspect_context`,
  `render_workbench`, `capability_catalog` — for eight tools in total. Inputs
  and paths must resolve inside the workspace; invalid arguments return a short
  `isError` message, never a stack trace. Tested as P23.
- **Updated** manifests, listings, READMEs, `modules/README.md`, `SKILL.md` and
  `references/tool-contract.md`. 35 test methods total.

## 4.4.0 — 2026-12-25 (Closed remaining gaps: format contract, cross-source dedupe, config-driven English APIs)

Finishes the small items left open by the 4.3.0 audit.

- **Added** explicit `--format` output contract (documented in
  `references/tool-contract.md` and `SKILL.md`, tested as P17): `md` writes all
  three reports, `csv` omits the Markdown report, `json` writes only
  `_six_check_summary.json` (plus audit); verdict and exit code are identical
  in every format.
- **Changed** `ctx_ledger.py` duplicate removal from per-file to cross-source:
  an identical line appearing in several inputs is kept once (first source in
  sorted path order wins), counted in `dropped.duplicates`, and shown in the
  Markdown report. `sources[].units` now reflects de-duplicated units.
- **Changed** the English dashboard API suggestions to come from the active
  profile (`p0En`–`p2En`) instead of hard-coded strings; every built-in
  industry ships English P1 suggestions and inherits universal P0/P2.
  Chinese output still reads `p0`–`p2`; the English dashboard never falls back
  to Chinese strings.
- **Tests**: P17 (format outputs), P18 (cross-source dedupe), P19 (English API
  suggestions from profile); 31 test methods total.

## 4.3.0 — 2026-12-25 (Profile-driven core, stable check IDs, single version source)

Closes the gap between what the docs promised and what the core actually read:
industry profiles now drive detection, entity-key cross-checks, layer labels
and dashboard API suggestions. Drift comparison is keyed on stable check IDs,
and the version lives in one place.

- **Added** profile-driven auto-detection: `detect_industry()` walks each
  industry profile's `detect` globs (e.g. `*订单*.csv` → `ecommerce`) after the
  music markers, so `--industry auto` works beyond music.
- **Added** generic `entities` / `items` / `records` / `objects` index support
  in dimension 2 with primary-key aliases from `entityKeyNames`, duplicate-key
  detection and manifest key cross-check; the legacy music `groups` path is
  unchanged.
- **Added** `layerLabels` from profiles for dimension 5 layer names; D5 also
  passes when an inventory exists without A/B/C/D prefixes.
- **Added** `profile` block in `_six_check_summary.json` (entityKey,
  entityKeyNames, assetExamples, complianceCues, layerLabels, dimensions).
- **Changed** dashboard ledger names and (Chinese) platform API suggestions are
  read from the active profile (`ledgers`, `p0`–`p2`, universal fallback); the
  English dashboard shows English-only ledger names; version comes from the
  summary instead of a literal.
- **Changed** every check row carries a stable `id` (`D1.connection` …
  `D6.ownership`); baseline drift matches on IDs, so switching `--locale`
  between runs no longer fabricates drift; legacy text-keyed baselines fall
  back to `(dimension, item)` matching.
- **Added** `--fail-on-drift` (exit 1 when new FAIL/WARN appear versus the
  baseline).
- **Changed** version is read from `.codebuddy-plugin/plugin.json` by
  `six_check.py`, `render_dashboard.py` usage, `mcp/server.py`, all four
  `modules/*.py` and `tools/benchmark.py`; `catalog.py check` fails if
  `catalog.json` `pluginVersion` diverges from the manifest.
- **Fixed** MCP `initialize` now echoes only supported protocol revisions
  (2025-06-18 / 2025-03-26 / 2024-11-05) and otherwise falls back to
  2025-06-18.
- **Fixed** `--deep` hashes a shared asset once per run; non-numeric byte cells
  no longer crash D3; index size sum is computed once with OSError guards;
  stray `.DS_Store` removed from the package tree.
- **Fixed** listing wording: "15 magic-header families" → "15 file types across
  10 magic-header families".
- **Tests** added: profile auto-detection + `profile` block, generic entity
  index PASS/FAIL, locale-independent drift, `--fail-on-drift`, MCP protocol
  fallback, package hygiene (no `.DS_Store`/`__pycache__`), single-version
  consistency, profile-driven dashboard APIs.

## 4.2.0 — 2026-12-25 (Final project name: AllWays Reconcile Board)

The project and market display name is now **AllWays Reconcile Board** (final
spelling, with the trailing "s"). The immutable plugin identifier
`six-way-reconcile` and all six-dimension method names ("six-way") stay
unchanged.

- **Changed** every brand string to **AllWays Reconcile Board**
  (`extensions["ai.workbuddy"].display.displayName` zh/en, listings, READMEs,
  dashboard / sidebar / catalog / MCP server titles).
- **Changed** version to 4.2.0 (editions `4.2.0+cn`, `4.2.0+global`); edition
  ZIP names are now `AllWays_Reconcile_Board_v4.2.0_国内版.zip` and
  `AllWays_Reconcile_Board_v4.2.0_global.zip`.
- **Changed** generated-artifact schema IDs to `allways-context-ledger/1`,
  `allways-context-inspect/1`, `allways-context-snapshot/1`,
  `allways-market-listing-excerpt/1`.
- **Unchanged** plugin identifier `six-way-reconcile`, directory name, script
  names, output filenames (`六相符_*`) and every functional behaviour; test
  suite, benchmark and both edition builds re-run at 4.2.0.

## 4.1.0 — 2026-12-25 (Project renamed: AllWay Reconcile Board)

The project and market display name is now **AllWay Reconcile Board**. The
plugin identifier `six-way-reconcile` is immutable under Agent Plugins 1.0.0
and stays unchanged, as do all six-dimension method names ("six-way" describes
the reconciliation method, not the brand).

- **Changed** `extensions["ai.workbuddy"].display.displayName` (zh and en),
  `marketplace/listing.json` displayName and descriptions, edition READMEs,
  workbook / sidebar / catalog / MCP server titles to **AllWay Reconcile Board**.
- **Changed** version to 4.1.0 (editions `4.1.0+cn`, `4.1.0+global`); edition
  ZIP names are now `AllWay_Reconcile_Board_v4.1.0_国内版.zip` and
  `AllWay_Reconcile_Board_v4.1.0_global.zip`.
- **Changed** generated-artifact schema IDs to `allway-context-ledger/1`,
  `allway-context-inspect/1`, `allway-context-snapshot/1`,
  `allway-market-listing-excerpt/1` for consistency with the new name.
- **Unchanged** plugin identifier `six-way-reconcile`, directory name, script
  names, output filenames (`六相符_*`) and every functional behaviour; test
  suite, benchmark and both edition builds re-run at 4.1.0.

## 4.0.0 — 2026-12-25 (Dual Edition: Domestic CN + Global, MCP Surface, Drift)

Graduates from a single skill package to a **two-edition global-ready release**
built reproducibly from one source tree.

- **Added** baseline drift in `six_check.py`: `--save-baseline` writes
  `_six_check_baseline.json`; `--compare-baseline` reports new FAILs, new WARNs,
  resolved items and `drift_count` in JSON, Markdown result table and stdout.
- **Added** `mcp/server.py` — zero-dependency read-only-on-source MCP stdio
  server (JSON-RPC 2.0, newline-delimited, protocol revision 2025-06-18) with
  four annotated tools: `six_way_reconcile`, `render_dashboard`,
  `verify_audit_chain`, `list_industry_profiles`. Argument validation before any
  subprocess, fixed argv, `shell=False`, stdout carries JSON-RPC only.
- **Added** `editions/cn/` and `editions/global/` overlays plus
  `tools/build_editions.py`: per-edition manifest, listing, README, compliance
  docs; the Global edition wires the MCP server through `mcp.json` and
  `extensions["ai.workbuddy"].connectors[]` (zero-auth); the Domestic edition
  stays skill-only with zero local-process connectors.
- **Added** reproducible packaging: fixed ZIP timestamps, `CHECKSUMS.sha256` and
  `RELEASE.json` inside each package; two builds of the same inputs produce
  identical ZIP SHA-256 digests.
- **Added** machine-readable industry status: every profile in
  `profiles/industries.json` now carries `status` (`verified` for music,
  `configured` for the other nine, `framework` for `universal`);
  `_six_check_summary.json` exposes `industry_status`.
- **Added** `tools/benchmark.py` and `marketplace/BENCHMARK.md` — synthetic
  2,000-asset benchmark (light 1.16 s, deep SHA-256 2.34 s, dashboard 0.14 s on
  the recorded environment; full numbers in the file).
- **Added** `mcp/README.md`, `marketplace/GLOBAL_SUBMISSION_CHECKLIST.md`,
  `editions/cn/境内合规与上架说明.md`, `editions/global/TERMS.md`, English
  reference guides for the Global edition.
- **Added** the v4 capability suite under `modules/` (independent Python standard
  library implementations; no third-party code, no affiliation):
  - `ctx_ledger.py` — extractive layered context compression (L3 digest / L1
    facts / L2 narrative) strictly within `--budget`, `[source:line]` provenance,
    deterministic JSON, sources untouched (capability class of billion-context);
  - `ctx_inspect.py` — context composition inspector: tokens per category, top
    contributors, budget fit, latest verdict, audit actors, snapshot evolution
    via `--save-snapshot` / `--compare` (capability class of dsh-context);
  - `workbench.py` — one self-contained offline `工作台侧栏.html` with files and
    previews, reconciliation rows and drift, audit trail, read-only Git panel and
    third-party tabs from `sidebar.tabs.json`; no shell or terminal execution
    (capability class of Better Sidebar);
  - `catalog.py` + `catalog/catalog.json` — browse, search, integrity-check
    bundled capabilities and `export --edition cn|global` listing excerpts; the
    CN export omits the MCP entry to mirror the Domestic stance (capability
    class of dsh-market);
  - `modules/README.md` documents every boundary and the no-affiliation rule.
- **Added** `--save-baseline` / `--compare-baseline` details to `SKILL.md`,
  `references/tool-contract.md` and `tests/CASES.md` (P7–P9, N4).
- **Added** tests for MCP handshake/tools, baseline drift detection, edition
  build reproducibility and edition localization rules; `run_checks.py` now
  locates the validator in all known install layouts and adds an edition-build
  step to CI.
- **Changed** `version` to 4.0.0 (edition manifests use SemVer build metadata
  `4.0.0+cn` and `4.0.0+global`); identifier `six-way-reconcile` and display
  name `SixWay Reconcile Board` unchanged.
- **Changed** `marketplace/listing.json` long description and feature list
  (all features now ≤120 chars); `SECURITY.md` and `PRIVACY.md` updated to
  describe the optional local MCP server.
- **Verified** Domestic edition validates 0 errors / 0 warnings; Global edition
  validates 0 errors / 1 advisory warning (local-process connector review
  note, expected for any stdio MCP server). Music workspace reconciles
  PASS 6 / WARN 0 / FAIL 0.

## 3.0.0 — 2026-12-25 (Cross-Industry / 360-line Ready)

Repositioned from music/audio reconciliation to a **universal cross-industry
core**; music & audio is now explicitly the first verified category.

- **Added** `profiles/industries.json` — industry adaptation layer with
  `universal` + 10 built-in profiles (music, ecommerce, finance, saas,
  logistics, healthcare, content, manufacturing, education, government).
- **Added** `references/360行业适配指南.md` — how 360 lines map onto the six
  dimensions, 12-sector matrix and 3-step onboarding of a new industry.
- **Added** `--industry auto|universal|music|<key>` flag; auto-detects music
  workspaces and falls back to universal, recording `industry` and
  `industry_label` in JSON output and audit events.
- **Generalized** asset integrity: magic-header table now covers wav, mp3, png,
  jpg/jpeg, gif, pdf, zip, xlsx, docx, pptx, mp4, m4a, flac, ogg; unknown
  formats are size-checked only.
- **Generalized** discovery: `*_index.json`, `*_sync_report.csv`, `*_sync_verify.csv`,
  `*总清单*.csv`, `*落盘总索引*.csv`, `*资产落盘总清单*.csv`, `*逐屏录入*.csv`,
  `*权属定稿*.md`; sync directory no longer hard-coded.
- **Changed** six-dimension names to industry-neutral wording (实体索引 / 资产实物);
  four ledgers renamed to 权益账 / 业务对象账 / 资产账 / 合规账.
- **Changed** dashboard and reports to show an industry badge and neutral copy.
- **Added** test `test_positive_universal_workspace_with_pdf_asset` (non-music
  PDF workspace passes asset integrity) and manifest cross-industry test.
- **Changed** `version` to 3.0.0; display name `SixWay Reconcile Board` and
  identifier `six-way-reconcile` unchanged. Music workspace still reconciles
  PASS 6 / WARN 0 / FAIL 0 with identical counts.

## 2.0.0 — 2026-12-25 (Overseas Release Grade)

Benchmarked against Agent Plugins 1.0.0, OpenAI Plugins Directory, Anthropic
Software Directory Policy, EU AI Act Art. 12 traceability expectations, and
production reconciliation agents (Duco / BlackLine / Simetrik).

- **Added** compliance skeleton: `LICENSE` (MIT), `SECURITY.md` (vulnerability
  disclosure), `PRIVACY.md` (data minimization, no telemetry), `CHANGELOG.md`.
- **Added** tamper-evident chained SHA-256 audit log (`六相符_审计日志.jsonl`)
  and offline verifier `scripts/verify_audit.py`.
- **Added** `--deep` (optional SHA-256), `--strict` (CI gate), `--format`,
  `--locale en|zh|bilingual`, and explicit path/error handling.
- **Added** English dashboard localization and bilingual English skill triggers.
- **Added** tool side-effect contract, 5 positive + 3 negative test cases,
  automated `tests/test_plugin.py`, and one-command `scripts/run_checks.py`.
- **Added** overseas listing metadata (`marketplace/listing.json`) with
  brand color `#2563EB` verified for both light (5.17:1) and dark (3.12:1)
  contrast minima, plus `marketplace/OVERSEAS_READINESS.md`.
- **Changed** UI brand color from `#1A4480` (1.67:1 against `#212121`, below
  the 2:1 dark-mode threshold) to `#2563EB`.
- **Changed** `version` to 2.0.0; display name `SixWay Reconcile Board` and
  identifier `six-way-reconcile` unchanged.

## 1.0.2 — 2026-12-25

- Set exact user-specified display name `SixWay Reconcile Board` (no hyphen in
  SixWay) for both zh and en display fields.

## 1.0.1 — 2026-12-25

- Updated display name to `Six-Way Reconcile Board`.

## 1.0.0 — 2026-12-25

- Initial release: six-dimension lightweight reconciliation skill, Markdown /
  CSV / HTML dashboard generation, SVG icon, financial logic reference.
