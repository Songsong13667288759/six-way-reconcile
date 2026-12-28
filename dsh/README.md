# DeepSeek Harness (dsh) 适配说明 / DSH adapter

**AllWays Reconcile Board V8（又名「T0数据洞察」）** 的 DeepSeek Harness 插件入口。
底层逻辑理论是银行等金融机构账本基础理论，升级为：**T0清、T0结、T0数据洞察以及其他功能数据 T0 洞察**。

## 安装 / Install

```bash
# 从 GitHub 安装（或用 npx 执行，无需全局安装 dsh）
dsh plugin --profile web add github:Songsong13667288759/six-way-reconcile
npx -y @deepseek-ai/dsh plugin --profile web add github:Songsong13667288759/six-way-reconcile

# 固定版本（推荐）：把 <commit> 换成 Release 的提交号
npx -y @deepseek-ai/dsh plugin --profile web add github:Songsong13667288759/six-way-reconcile#<commit>
```

装完重启 DeepSeek Harness，会话中直接说出任务即可，例如「用 AllWays Reconcile Board 对 `/path/to/workspace` 做T0结清，T0结算，T0数据六维互证数据洞察核对并生成看板」。
安装要求：**Node.js ≥ 20** 与 **Python 3.9+（仅标准库，无第三方依赖、无网络、无凭据）**。
若 Python 不在 `PATH`，可设置环境变量 `DSH_RECONCILE_PYTHON=/path/to/python3`。

## 结构 / Layout

| 文件 | 作用 |
|---|---|
| `package.json` | DSH 清单：`dsh.bundle.patch`、`dsh.catalog`（分类 / 双语摘要 / 能力）、`keywords`（`dsh-plugin`、`deepseek-harness`）、图标 |
| `cordis.patch.yml` | bundle 层：把 `allways-reconcile-board` 插入 profile（`name` 为包名 `dsh-allways-reconcile-board`） |
| `dsh/index.mjs` | Cordis 插件入口（`name` / `inject: ['tools']` / `apply(ctx)`），向 DSH `tools` 服务注册 13 个工具 |
| `dsh/bridge.py` | 仅标准库的 Python 桥：`--list` 列出工具模式，单次调用转发到 `mcp/server.py` 的 `HANDLERS` |

**单一事实来源**：工具名、描述、JSON Schema 与分发逻辑全部来自 `mcp/server.py` 与 `modules/`，DSH 适配层不复制业务逻辑。

## 13 个工具 / 13 tools

`six_way_reconcile` · `render_dashboard` · `verify_audit_chain` · `list_industry_profiles` · `context_ledger` · `context_fold` · `inspect_context` · `render_workbench` · `security_audit` · `t0_ledger` · `variance_attribution` · `release_readiness` · `capability_catalog`

## DeepSeek 开放平台函数调用 / DeepSeek API function calling

同一套工具模式也可用于 DeepSeek 开放平台（OpenAI 兼容 `https://api.deepseek.com`）：
从发布包 `tools/tools.openai-chat.json` 取 `tools[]`（或由 `mcp/server.py` 的 `TOOLS` 生成），本地以 `python3 mcp/server.py` 提供 stdio MCP；平台侧只做函数调用，数据与计算全部留在本机。

## 边界 / Boundaries

- 全部本地、离线、确定性执行；零网络、零凭据、零遥测；不移动资金、不伪造平台事件。
- `release_readiness` / `security_audit` 是本地自评与证据收集工具，**不是**认证、法律意见、渗透测试或市场上架批准。
- 缺失证据记为 WARN，绝不伪造 PASS；少于 3 个观测点的预测明确标记 `available=false`。
- 这是社区分发包，不声称 DeepSeek 官方背书或已上架任何市场；上架状态以各市场页面为准。
