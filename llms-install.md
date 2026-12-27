# llms-install.md — Cline one-click setup

This file is written for AI agents (Cline MCP Marketplace auto-installer). It is a
self-contained recipe; you do not need anything from the README to install the
AllWays Reconcile Board MCP server.

## What you are installing

- **Server**: `mcp/server.py` — an offline, read-only-on-source MCP **stdio** server
  exposing **13 tools** (six-way reconciliation, T0 ledger, variance attribution,
  release readiness, security audit, context suite, dashboard / insight rendering).
- **Requirements**: Python **3.9+** only (standard library). No `pip install`, no
  Node.js, no API keys, no accounts, no network calls, no credentials, no telemetry.
- **License**: MIT. The server only reads/writes inside the absolute `workspace`
  directory you pass to each tool.

## Step 1 — get the code

```bash
git clone https://github.com/Songsong13667288759/six-way-reconcile.git
```

Ask the user where to clone it, or use an existing checkout. Let `<REPO>` be the
absolute path (for example `/Users/me/six-way-reconcile`).

> Alternative: `npx -y allways-six-way-reconcile-mcp@8.5.5` runs a thin Node
> stdio wrapper around the same `python3 mcp/server.py` (Node 18+; needs network
> once to fetch the npm package; the server itself still stays offline).

## Step 2 — smoke test (no configuration yet)

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"setup","version":"1.0.0"}}}' '{"jsonrpc":"2.0","method":"notifications/initialized"}' '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | python3 <REPO>/mcp/server.py
```

Expected: the first JSON response reports `serverInfo.name = "six-way-reconcile"`,
`serverInfo.version = "8.5.5"`; the second response lists **13** tools.

## Step 3 — add it to Cline

Preferred: tell the user to open Cline → **MCP Servers** → **Configure** →
**Configure MCP Servers**, and paste this JSON (replacing `<REPO>` with the
absolute path from Step 1):

```json
{
  "mcpServers": {
    "six-way-reconcile": {
      "command": "python3",
      "args": ["<REPO>/mcp/server.py"],
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

If you edit the settings file directly instead, it lives at:

- macOS: `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json`
- Linux: `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json`
- Windows: `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings\cline_mcp_settings.json`

Do **not** add `env`, `apiKey`, or any secret — none are needed. Do not use a
relative path in `args`; Cline launches the command from its own working
directory, so the path to `mcp/server.py` must be absolute.

Remote option (nothing to install, runs on the maintainer's hosted endpoint):
add an MCP server of type **streamableHttp** pointing at
`https://allways-reconcile-mcp.app.workbuddy.host/mcp?sharecode=4QG3UUP4PC`.
Prefer the local stdio server above when the user wants zero network.

## Step 4 — verify in Cline

After saving, the server should show as connected with **13 tools**. If Cline
lists fewer tools, check that `python3 --version` is 3.9+ and that the path in
`args` exists.

First useful call: `six_way_reconcile` with
`{"workspace": "/absolute/path/to/a/folder"}`. A good demo folder is
`<REPO>/examples/quickstart-finance` (copy it somewhere first so you do not
mutate the repo). Output files are written inside that workspace only.

## Tool argument rules

- `workspace` — required, **must be an existing absolute directory**. Relative
  paths are rejected.
- `output` — optional, **plain file name only** (no `/`, `\` or `..`); it is
  resolved inside the workspace.
- Start with `six_way_reconcile` / `verify_audit_chain` (read-only), then
  `render_dashboard`, `release_readiness`, `t0_ledger`, `variance_attribution`
  as needed. Full tool list: `six_way_reconcile`, `render_dashboard`,
  `verify_audit_chain`, `list_industry_profiles`, `context_ledger`,
  `context_fold`, `inspect_context`, `render_workbench`, `security_audit`,
  `t0_ledger`, `variance_attribution`, `release_readiness`,
  `capability_catalog`.

## Troubleshooting

- **`python3: command not found`** — install Python 3.9+ or use the full path to
  the interpreter (for example `/usr/bin/python3` or `/opt/homebrew/bin/python3`).
- **`workspace must be an existing absolute directory`** — pass an absolute path
  to a real folder.
- **`output must stay inside workspace`** — use a plain file name for `output`.
- **Server exits immediately** — run the Step 2 smoke test in a terminal to see
  the stderr error; stdout must stay clean JSON-RPC, so never `print()` into it.
- **Cline shows 0 tools** — the JSON in `cline_mcp_settings.json` is invalid or
  the path is relative; re-paste the snippet exactly as shown.

## What not to do

- Do not ask the user for API keys, tokens, passwords, or bank data. This server
  takes none.
- Do not enable network access for the server; it makes zero network requests by
  design. If the user wants remote access, use the hosted URL above.

## Confirm the clone works

Step 2 is the acceptance test: `initialize` must return
`serverInfo.name = "six-way-reconcile"` and `tools/list` must return 13 tools.
No further install step exists — the server is a single Python file plus its
bundled `modules/` and `skills/` folders.

License: MIT (see `LICENSE`). Repository: https://github.com/Songsong13667288759/six-way-reconcile
