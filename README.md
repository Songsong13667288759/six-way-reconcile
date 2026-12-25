# AllWays Reconcile Board · 国内版

**English**: [README_EN.md](README_EN.md) · **Website**: https://songsong13667288759.github.io/six-way-reconcile/ · **Latest release**: [v8.2.0](https://github.com/Songsong13667288759/six-way-reconcile/releases/tag/v8.2.0)

> 海外安装：Claude Code `/plugin marketplace add Songsong13667288759/six-way-reconcile`；Gemini CLI `gemini extensions install https://github.com/Songsong13667288759/six-way-reconcile`；通用 MCP 见 [README_EN.md](README_EN.md)。

> **任何人都能用（个人账号即可，无需企业认证）**
>
> **方式 A · 一条命令安装公开插件市场**（在已登录的 WorkBuddy / CodeBuddy 里输入）：
> ```bash
> /plugin marketplace add https://github.com/Songsong13667288759/six-way-reconcile
> /plugin install six-way-reconcile@allways-reconcile
> ```
> **方式 B · 直接下载使用**：[Release v8.2.0](https://github.com/Songsong13667288759/six-way-reconcile/releases/tag/v8.2.0) 里的 ZIP（技能包 / 16 厂商发行包 / 完整源码）解压即用，脚本只依赖 Python 3 标准库，全程离线。
> **方式 C · 公开市场上架进度**：WorkBuddy 开放平台「技能」市场（个人开发者可发布，待上传）、SkillHub（审核中）、WorkBuddy Market 社区目录 PR #145（审核中）、CodeBuddy 官方市场 PR #54（待维护者合并）。
> 官网：https://allways-reconcile.app.workbuddy.host/?sharecode=GQEK53MZSK

**插件标识** `six-way-reconcile` · **版本** 8.2.0（构建元数据 `8.2.0+cn`）· **形态** 技能 + 本地脚本（零本地进程连接器）· **运行** 全本地

跨行业、财务级的「六相符」对账与实时看板插件：把「实时清 · 实时结 · 实时六相符」
做成一条命令就能复核的本地能力。**音乐/音频只是首个已验证类别，不是前提**——任何行业
通过 `profiles/industries.json` 加一条配置即可接入。

## 演示（30 秒看到真实输出）

- 在线样例（合成金融数据，无真实信息）：[全景洞察看板](https://songsong13667288759.github.io/six-way-reconcile/demo-insight-en.html) · [六相符看板](https://songsong13667288759.github.io/six-way-reconcile/demo-dashboard-en.html)
- 本地复现：`python3 skills/six-way-reconcile-dashboard/scripts/six_check.py examples/quickstart-finance --locale en` → `PASS 6 WARN 0 FAIL 0`（0.02 s）；再跑 `render_insight.py examples/quickstart-finance --locale en --out insight_board_en.html`。
- 样例目录 `examples/quickstart-finance/` 含六维证据、2 条 SHA-256 审计链事件、两份英文看板与 4 条故障注入预期，说明见 [`examples/README.md`](examples/README.md)。

---

## 一、它回答三个问题

| 问题 | 对应 | 落地 |
|---|---|---|
| 账记了什么？ | 账账相符 | 实体索引 × 清单报表 × 口径分层逐条互证 |
| 实物在不在？ | 账实相符 | 资产登记条目与落盘文件逐字节 / 文件头 / 可选 SHA-256 比对 |
| 差异说得清吗？ | 凭证可解释 | 链式 SHA-256 审计日志 + 逐项实测表 + 基线漂移对比 |

## 二、六维 × 四账 × 四层

- **六维**：一 · 账号连接；二 · 实体索引；三 · 资产实物；四 · 清单报表；五 · 口径分层；六 · 内容与权属。
- **四账**：权益账 / 业务对象账 / 资产账 / 合规账。
- **四层**：实时清（幂等事件归集 · 异常冲正）→ 对账（六维互证）→ 实时结（秒级落盘回写）→ 凭证（差异 100% 可解释）。

## 三、v8.0.0 核心能力（网络安全体检 + 16 家厂商发行级适配）

1. **离线网络安全体检 `modules/netsec_guard.py`**：以 AST 扫描随包运行时脚本，确认零网络客户端导入、零动态代码执行（eval/exec/os.system/popen）、`subprocess` 仅限 3 个已披露白名单文件（`mcp/server.py`、只读 git 的 `modules/workbench.py`、CI 门禁 `scripts/run_checks.py`）、零硬编码凭据、零敏感文件名；对工作区做有界文本扫描，识别私钥块、云/API 令牌、JWT、口令赋值、身份证号、银行卡号、手机号、邮箱与 `.env`/密钥文件名，命中只保留类型/文件/行号与 `••••[长度]` 掩码（原始值不输出、不落盘），给出 high/medium/low 风险与 10 条建议（对照《网络安全法》第二十一条、《数据安全法》第二十一条/第二十七条、《个人信息保护法》第六条/第五十一条/第七十三条、GDPR/OWASP），明确非渗透测试、非法律意见、非合规认证。
2. **接入六相符与看板**：`six_check.py` 每次在 `_six_check_summary.json` 写入 `security` 块并输出 `SECURITY risk=…`，`--security-report` 写出 `六相符_网络安全体检.md`（入忽略清单不误判幽灵），审计事件记录 `securityRisk`/`securityFindings`；看板显示安全姿态，中高风险时加横幅；能力目录新增 `netsec-guard`（共 12 条）；MCP 新增第 10 个工具 `security_audit`。
3. **16 家厂商应用市场发行级适配包** `tools/build_vendors.py` + `tools/vendors.json`：Anthropic（Claude）、OpenAI（GPT / ChatGPT）、Google DeepMind（Gemini）、xAI（Grok）、阿里巴巴（通义千问 Qwen）、深度求索（DeepSeek）、字节跳动（豆包）、月之暗面（Kimi）、智谱（GLM）、腾讯（混元）、百度（文心）、华为（盘古）、Meta（Llama / Muse）、Mistral AI、NVIDIA（Nemotron）、Amazon（Nova）；8 海外（全球版）+ 8 国内（国内版），工具清单由 `mcp/server.py` 10 个工具实时生成，每包附 `VENDOR.json`、`INSTALL.md`、`CHECKSUMS.sha256`，固定时间戳可复现；状态一律 `distribution-package-ready`、`submitted: false`、`listed: false`，**不代表已上架、已获审核或厂家背书**。
4. **CodeBuddy 官方市场上架构建** `tools/build_official_pr.py`：针对官方市场仓库 `https://cnb.cool/codebuddy/marketplace` 离线生成 PR bundle——`plugins/six-way-reconcile/`（不含开发文件、纯 `8.0.0`）、`marketplace.json` 条目、根 `mcp.json`（`${CODEBUDDY_PLUGIN_ROOT}`）、补丁、PR 正文、审核说明与清单；要求发布主体提供真实 HTTPS 的官网/支持/隐私/条款地址（源码仓库可选；官方市场 206 个条目中 128 个未填该字段），占位域名或非 HTTPS 一律拒绝；`official-pr-bundle-ready` 仅表示材料就绪，始终 `submitted: false`、`listed: false`。
5. **详细说明**：`marketplace/VENDOR_MATRIX.md`（16 家矩阵与提交渠道）、`references/网络安全建议与实施报告.md`（数据分析、落地映射与边界）。

## 四、v7.0.0 核心能力（按九行业实测报告 P0→P1→P2 全部落地）

1. **可信度（P0）**：`entityKeyFields` 为主键唯一真源（`entityKeyAliases` 字段→别名，`entityKeyNames` 派生并全含，`catalog check` 强校验），D2 按复合主键元组比对；缺清单/资产/权属证据只判 WARN 并写明不能确认，空工作区 P0/W6/F0，`--strict` 非零退出；D6 需真实权属文档与唯一路径才 PASS；总索引反向核对，幽灵路径即 D4 FAIL 并给示例。
2. **配置名副其实（P1）**：profile 增 `files` 六类角色（库存/清单/索引/资产/权属/校验/同步报表），发现顺序顶层优先→浅层遍历→`*_sync`/`*同步目录*`；`modules/xlsx_lite.py` 纯标准库读 `.xlsx` 首个工作表缓存值（公式不计算）；打分制行业识别（groups +5 / industry +3 / detect 每命中 +1，分差 ≤1 标歧义并在 D5 与 summary 给出候选）；非音乐 D2 取多层同键 `A·` 行并给出「清单行≠实体数」；任意表重复表头行即计数并判 D4 FAIL；9 行业补全 `layerLabels`/`ledgers`/`p0–p2` 中英/`detect`/`assetExamples` 并升为 `tested`（固件入测，tested ≠ verified，音乐仍 `verified`）。
3. **行业深化（P2）**：`--redact` 全主键与昵称/差异表/输出掩码，`--sample` 样例横幅；魔数扩至 20 种类型 / 14 类文件头（含 OFD/XML/EML/CSV/JSON），0 字节必判差异；`modules/reconcile_rules.py` 声明式勾稽规则（金额、数量×单价、容差、日期时限（工作日仅排除周末）），差异写 `六相符_金额勾稽差异.csv`，`--rules` 或自动发现；`profiles/_template.json` + `catalog.py new-industry <key>` 脚手架；九行业固件固化入 `tests/test_industry_trials.py`；能力目录 11 条（新增 `reconcile-rules`、`xlsx-lite`）。

## 五、v6.0.0 核心能力

1. **一键六维核对**：`six_check.py` 自动发现索引、同步报表、校验表、总清单、资产清单、逐屏录入、权属定稿与同步目录；缺快照只报 WARN，不伪造 PASS。
2. **基线漂移按稳定 ID 比对**：每项检查带固定 ID（`D1.connection`…`D6.ownership`），`--save-baseline` 保存 `_six_check_baseline.json`，`--compare-baseline` 给出「新增 FAIL / 新增 WARN / 已消除」；切换 `--locale` 不再误报漂移；`--fail-on-drift` 出现新增差异即非零退出，可作 CI 门禁。
3. **轻量 + 深度双模式**：默认比对字节数与 10 类文件头（覆盖 15 种文件类型）；`--deep` 追加 SHA-256（同轮同文件只算一次，可对比登记摘要）。
4. **链式 SHA-256 审计日志**：每次运行追加一条事件（`seq`、`prev_hash`、`hash`），`verify_audit.py` 离线校验篡改。
5. **自包含 HTML 看板**：`render_dashboard.py --locale zh|en|bilingual`，无外链字体/脚本/CDN，含行业徽标；账本名与平台接口建议取自当前行业配置（中文取 `ledgers`/`p0–p2`，英文取 `ledgersEn`/`p0En–p2En`）。
6. **CI 门禁**：`--strict` 把 WARN 视为非零退出，`--fail-on-drift` 把新增漂移视为非零退出；`run_checks.py` 一条命令跑「清单校验 → 单测 → 实跑 → 看板 → 审计校验 → 双版本构建」。
7. **行业配置真正驱动内核**：每个配置带 `detect`（自动识别通配符）、`entityKeyNames`（主键别名，用于通用 `entities` 索引逐条互证）、`layerLabels`（口径层名称）、`ledgers` 与 `p0–p2`（账本名与接口建议），并带机器可读 `status`（`verified` / `configured` / `framework`），**当前仅音乐为 verified**。
8. **诚实边界写进代码**：不虚构同步、不虚构 PASS、不把未开放的平台能力写成已生效。
9. **单一版本真源**：脚本、看板、MCP 服务与能力目录统一从 `.codebuddy-plugin/plugin.json` 读取版本号。
10. **输出格式约定**：`--format md` 写 md + csv + summary，`csv` 不写 md，`json` 只写 summary（三种格式都追加审计事件，判定与退出码一致）；`ctx_ledger` 对跨来源重复行只保留首次出现并计入 `dropped.duplicates`。
11. **上下文账本 v5**：`--focus` 聚焦词排序加权（不改写原文）；`--merge` 承接上次账本（最多占预算 35%，承接项标记 `carried`，重复计数 `priorDuplicates`，压缩比计入上次账本 tokens）；去重覆盖全部来源。
12. **上下文透视 v5**：预算预设 `--preset 32k/128k/200k/1m`；`total.pressure` 四档（ok / elevated / high / over）；按 16 位 SHA-256 分组报告重复文本与可回收 tokens；`--format json` 无 `--out` 时直接输出 stdout。
13. **侧栏工作台与能力目录 v5**：深色模式、快捷键（1–6 切标签、`/` 搜索、Esc 清空）、上下文快照面板；能力目录扩至 8 条（含模块 MCP 工具），支持 `--surface cli|mcp` 筛选与 `--format md` 导出，校验项更严。
14. **MCP 十工具（海外版与官方市场启用）**：核心四工具 + `context_ledger`、`context_fold`、`inspect_context`、`render_workbench`、`capability_catalog`、`security_audit`；输入路径限制在工作区内，非法参数只返回简短错误。
15. **可逆分层折叠 v6**：`modules/ctx_fold.py` 的 `fold` 切块并抽取折叠为摘要块，原文按内容寻址保存在 `.allways_ctx/blobs/`；`refold` 嵌套再折叠；`unfold` 先做 SHA-256 校验再还原（篡改返回退出码 3）；`search` 检索摘要与可见文件；`status` 看窗口占用、压力与完整性。不是 API 代理，不改客户端配置。
16. **上下文历史趋势 v6**：`ctx_inspect.py --track` 记录每次 tokens、文件数、压力、分类占用与增量到 `.allways_ctx/ctx_history.json`，`--trend` 输出趋势表与最大分类变化；`.allways_ctx` 不计入工作区扫描。
17. **工作台 2.0**：新增「折叠」面板（无账本时优雅降级）、Ctrl/⌘+K 命令面板（仅切换标签或复制 CLI 命令，**不执行**）、1–7 标签快捷键。
18. **能力目录 2.0**：条目 9 条（新增 `ctx-fold`）；`facets` 分面、`recommend` 附理由的本地推荐、`feed --edition cn|global` 输出 `allways-market-feed/2`（国内 7 条 / 海外 9 条）、`check` 校验强化。
19. **对标分析文档**：`references/上下文套件对标分析.md` 逐项拆解 billion-context、dsh-context、Better Sidebar、DSH Market 的功能与数据，并明确只吸收能力类别与数据设计，不打包第三方代码、不声称关联。

## 六、能力模块（`modules/`）

| 模块 | 能力类别 | 做什么 |
|---|---|---|
| `modules/ctx_ledger.py` | 长会话上下文压缩 | 抽取式分层账本（L3 摘要 / L1 关键事实 / L2 叙述要点），严格落在 `--budget` 内；每行带 `[来源:行号]` 出处；确定性输出；不改写原文件、不生成内容 |
| `modules/ctx_fold.py` | 可逆分层折叠 | 抽取式摘要块 + 内容寻址原文；`fold` / `refold` / `unfold`（SHA-256 校验，篡改退出 3）/ `search`（摘要 + 可见文件）/ `status`（窗口占用、压力、完整性）；原文精确还原 |
| `modules/ctx_inspect.py` | 上下文构成透视 | 按分类估算 token 与占比、最大占用文件、预算占用、最近六相符结论、审计主体/工具；`--save-snapshot` / `--compare` 看演进；`--track` / `--trend` 看历史趋势 |
| `modules/workbench.py` | 离线侧栏工作台 | 生成单文件自包含 `工作台侧栏.html`：总览、文件树+预览、六相符+漂移、审计链、折叠面板、只读 Git 面板、扩展 Tab（`sidebar.tabs.json` 注册）、深色模式、快捷键与仅复制的命令面板 |
| `modules/catalog.py` + `catalog/catalog.json` | 能力目录 / 市场浏览 | 浏览、搜索、分面、推荐、完整性校验内置能力；`export --edition cn\|global` 导出上架摘录，`feed` 输出本地市场 feed（国内 10 条 / 海外 12 条） |
| `modules/netsec_guard.py` | 网络安全与数据泄露体检 | 源码零网络/零动态执行/子进程白名单基线 + 工作区私钥/令牌/口令/身份证/银行卡/手机号/邮箱掩码扫描，风险分级与合规对照建议，`--report` 写 Markdown |

```bash
python3 modules/ctx_ledger.py notes/ --budget 4000 --out 上下文账本
python3 modules/ctx_fold.py fold . notes/ --window 200000 --json && python3 modules/ctx_fold.py status . --json
python3 modules/ctx_inspect.py . --budget 100000 --save-snapshot --track
python3 modules/ctx_inspect.py . --budget 100000 --trend --locale en
python3 modules/workbench.py . --out 工作台侧栏.html --locale zh
python3 modules/catalog.py check && python3 modules/catalog.py recommend --query "reversible context"
python3 modules/catalog.py feed --edition cn --out feed_cn.json
python3 modules/netsec_guard.py <工作区> --locale zh --report 六相符_网络安全体检.md
python3 tools/build_vendors.py --out dist/v8.0.0   # 16 家厂商发行级包（源码树内）
python3 tools/build_official_pr.py --repo /path/to/cnb-marketplace --out dist/official_pr   # CodeBuddy 官方市场 PR bundle（链接由发布主体提供）
```

> 说明：五个上下文模块与安全体检/对账辅助模块均为 Python 标准库**独立实现**，只在能力类别上对标 DSH 生态的
> billion-context、dsh-context、Better Sidebar、dsh-market（详见 `modules/README.md` 与
> `references/上下文套件对标分析.md`）：不含任何第三方代码、不依赖其运行、不声称与其存在关联。
> 压缩与折叠为抽取式而非语义改写，折叠原文仅保存在工作区 `.allways_ctx/` 内并可校验还原，
> 不是 API 代理、不修改客户端配置；token 为确定性估算；工作台只内嵌文本预览，
> **不执行终端或任何 shell 命令**，命令面板只复制命令；能力目录只列出随包能力，
> 不联网下载、不远程安装、不编造下载量或热度。

## 七、三步上手

```bash
# 1) 六维核对 + 保存基线
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py <工作区> --save-baseline

# 2) 次日复核并对比漂移
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py <工作区> --compare-baseline

# 3) 生成看板并验证审计链
python3 skills/six-way-reconcile-dashboard/scripts/render_dashboard.py <工作区> --locale zh
python3 skills/six-way-reconcile-dashboard/scripts/verify_audit.py <工作区>
```

依赖：Python 3 标准库（3.8+），无需安装任何第三方包。平台支持：macOS / Linux / Windows。

## 八、组件

| 组件 | 作用 |
|---|---|
| `skills/six-way-reconcile-dashboard/SKILL.md` | 双语触发、核对流程、边界处理 |
| `scripts/six_check.py` | 六维核对、基线漂移、审计写入、CI 门禁 |
| `scripts/render_dashboard.py` | 自包含 HTML 看板（中 / 英 / 双语 + 行业徽标） |
| `scripts/verify_audit.py` | 审计链离线校验 |
| `scripts/run_checks.py` | 一键 CI |
| `profiles/industries.json` | 行业配置层（含 status） |
| `references/360行业适配指南.md` | 360 行映射方法 |
| `references/财务逻辑与接口建议.md` | 四账四层与 P0–P2 接口建议 |
| `references/境内合规与上架说明.md` | 境内合规自评与上架材料清单 |
| `references/上下文套件对标分析.md` | 四类 DSH 生态插件功能与数据拆解、纳入边界 |
| `marketplace/listing.json` | 国内市场上架元数据（中文） |
| `tests/test_plugin.py`、`tests/CASES.md` | 正例 / 反例验收用例 |
| `mcp/server.py` | 可选只读 MCP 服务源码（国内版**未启用**连接器，仅随包提供） |
| `modules/ctx_ledger.py`、`ctx_inspect.py`、`ctx_fold.py`、`workbench.py`、`catalog.py` | 能力模块：上下文账本、上下文透视、可逆分层折叠、离线侧栏工作台、能力目录 |
| `modules/catalog/catalog.json`、`modules/README.md` | 能力目录数据与模块说明（含独立实现声明） |
| `modules/netsec_guard.py` | 网络安全与数据泄露体检（源码基线 + 掩码扫描 + 建议） |
| `marketplace/VENDOR_MATRIX.md`、`references/网络安全建议与实施报告.md` | 16 家厂家发行包矩阵；网络安全分析与落地报告 |

## 九、国内版 vs 海外版

| 项目 | 国内版（本包） | 海外版（Global） |
|---|---|---|
| 语言 | 中文优先 | 英文优先 |
| 形态 | 技能 + 本地脚本 | 技能 + 本地脚本 + 零授权只读 MCP stdio 服务 |
| `mcp.json` / `connectors[]` | 不启用（零本地进程连接器） | 启用（1 个只读 MCP 服务） |
| 上架元数据 | `marketplace/listing.json`（CN） | `marketplace/listing.json`（EN） |
| 合规文档 | `references/境内合规与上架说明.md` | `TERMS.md` + `PRIVACY.md` + `SECURITY.md` |
| 内核 | 同一套 v8.0.0 内核 | 同一套 v8.0.0 内核 |

## 十、诚实边界

- **可做到**：本地一键秒级复核已落盘数据、增量发现新增/缺失/字节变化、基线漂移对比、可重复生成的看板与凭证。
- **做不到（平台未开放接口时）**：平台事件驱动的新增对象自动秒级落盘；需平台开放只读事件流、全量业务对象与资产清单、逐笔权益账本接口后才能端到端达成。
- **数据边界**：全本地运行；不联网、不采集遥测、不读取聊天记录或模型记忆；只在用户指定的工作区内写声明的输出文件。
- **行业边界**：仅音乐类别经真实数据验证（`verified`），其余九个行业为固件测试 `tested`（不等于生产已验证），看板与 JSON 中均如实标注。
- **安全体检边界**：`netsec_guard.py` 是本地静态与文本扫描清单，不是渗透测试、不是法律意见、不构成等保测评或合规认证；命中只留掩码占位，不保存原始敏感值。
- **厂商发行边界**：16 家厂商包为 `distribution-package-ready`（`submitted: false`、`listed: false`），不代表已提交、已上架、已获审核或厂家背书。

## 十一、迭代规则

修改后必须提升 `version`、重新校验、重新注册；`name`（`six-way-reconcile`）与目录名不可修改。


## 官方市场支持与法律信息

| 项目 | 地址 |
| --- | --- |
| 官网 / Homepage | https://allways-reconcile.app.workbuddy.host/?sharecode=GQEK53MZSK |
| 支持 / Support | https://allways-reconcile.app.workbuddy.host/support.html?sharecode=GQEK53MZSK |
| 隐私政策 / Privacy Policy | https://allways-reconcile.app.workbuddy.host/privacy.html?sharecode=GQEK53MZSK |
| 服务条款 / Terms of Service | https://allways-reconcile.app.workbuddy.host/terms.html?sharecode=GQEK53MZSK |
