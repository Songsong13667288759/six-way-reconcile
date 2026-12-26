# AllWays Reconcile Board (Gemini CLI extension)

This extension bundles the six-way reconciliation skill, local scripts and an
MCP stdio server (`reconcile`).

- Reconcile: `python3 ${extensionPath}/skills/six-way-reconcile-dashboard/scripts/six_check.py <workspace>`
- Dashboard: `python3 ${extensionPath}/skills/six-way-reconcile-dashboard/scripts/render_dashboard.py <workspace>`
- Security audit: `python3 ${extensionPath}/modules/netsec_guard.py <workspace> --report 六相符_网络安全体检.md`
- Variance attribution & forecast: `python3 ${extensionPath}/modules/variance_attrib.py <workspace> --init-sample`
- Release readiness & evidence pack: `python3 ${extensionPath}/modules/release_readiness.py <workspace> --zip`

Boundaries: never fabricate PASS / verified status / platform auto-sync; missing
evidence is WARN; only `music` is verified and nine industries are fixture-tested.
Local-only: zero network, zero credentials, zero telemetry.
