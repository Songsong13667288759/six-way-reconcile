# AllWays Reconcile Board (Claude Code plugin)

Use the bundled skill `six-way-reconcile-dashboard` when the user asks to run a
six-way reconciliation, build a dashboard, compare baselines, verify the audit
chain or audit network/data security.

- Reconcile: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/six-way-reconcile-dashboard/scripts/six_check.py <workspace>`
- Dashboard: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/six-way-reconcile-dashboard/scripts/render_dashboard.py <workspace>`
- Security audit: `python3 ${CLAUDE_PLUGIN_ROOT}/modules/netsec_guard.py <workspace> --report 六相符_网络安全体检.md`
- MCP server (stdio, zero-auth, read-only on sources): `.mcp.json` → `reconcile`

Honest boundaries: missing evidence is WARN (never a fake PASS); only `music` is
`verified`, nine industries are fixture-`tested`; never claim platform-side
auto-persistence. Use `--redact` before sharing and `--sample` for sample data.
