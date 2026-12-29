# Privacy Policy

## Data collection

AllWays Reconcile Board runs entirely on the user's local machine. It collects
**no personal data**, sends **no telemetry**, and makes **no network requests at
rest**. Network access happens only when the user explicitly asks for a
self-update (see "Opt-in self-update" below).

In line with the Anthropic Software Directory Policy and OpenAI Plugin
Guidelines on data minimization, this plugin:

- does not collect or log unrelated conversation context;
- does not access chat history, assistant memory, conversation summaries, or
  uploaded user files outside the selected workspace;
- does not build user profiles;
- does not require an account, login, or API key.

## Data processed

Only the files that the user explicitly chooses to reconcile inside the
selected workspace: index/report JSON, CSV and XLSX ledger snapshots, file
headers and sizes, optional declarative rule files, and (in `--deep` mode)
SHA-256 digests. A local audit chain (`六相符_审计日志.jsonl`) stores hashed event
metadata and measured summaries; it stores no conversation text and no
credentials. With `--redact`, entity keys in the generated reports, variance
CSV and stdout are replaced by `••<8 hex>` hash-prefix tokens; the source files
are never modified. `--sample` only adds a sample-data marker.

The optional network/data security audit (`modules/netsec_guard.py`, the
`security` block in every summary, `--security-report`, and the
`security_audit` MCP tool) reads bounded text files in the selected workspace
(default at most 400 files / 200 KB each; inside `six_check.py` at most 120
files / 128 KB each) to look for private keys, cloud/API tokens, JWTs, password
assignments, resident ID numbers, bank card numbers, mobile numbers, e-mails
and sensitive filenames. Findings retain only the match type, file, line and a
masked length placeholder (`••••[length]`); the matched raw value is never
printed, written to disk, or stored in the summary, audit log or report. The
report file `六相符_网络安全体检.md` is written only when explicitly requested
(`--security-report`, `report=true`, or `--report FILE`).

## Opt-in self-update

The self-updater (`modules/updater.py`, v8.6.4 source tree) is the only code
that opens an outbound connection, and only on explicit user action — clicking
the board's update control or running `six_check.py --check-update`,
`--update`, `--rollback-update` or `--update-bridge`:

- It requests public release metadata from `https://api.github.com` plus the
  matching CN or global release asset from `github.com` / GitHub's asset CDN
  for zip installs (CN and global zips, chosen by the `+cn` / `+global` edition
  suffix), or from `https://registry.npmjs.org` for npm-installed copies (fixed
  allowlist, HTTPS only, port 443).
- It sends no account identifier, no workspace data, no file contents and no
  telemetry; the only identifying header is `User-Agent: allways-updater/<version>`.
- The downloaded package is verified against the published digest before
  anything is written. The previous plugin directory is backed up to
  `.allways_update_backups/<root-hash>/` next to the plugin directory (latest 5
  kept, with an update/rollback history log) so the update can be rolled back;
  the user may delete that folder at any time.
- A generated board performs the browser-side version check only after the
  user clicks the update control; the page itself remains a single offline HTML
  file with no polling and no background requests. Download and replacement go
  through a loopback-only bridge (`127.0.0.1`, `--update-bridge`) that is not
  started unless the user starts it.

## Optional MCP server

The bundled `mcp/server.py` is a local stdio process that reads JSON-RPC frames
from the client that launched it and calls only the bundled scripts. It opens no
network socket, requires no authorization, collects nothing, and processes the
same workspace files described above. It exists only when a manifest (the Global
edition's `mcp.json`) starts it.

## Storage and retention

All outputs are written to the selected workspace and remain under the user's
control. The plugin does not delete or retain data on any remote service. Users
may remove the generated dashboard, CSV/JSON reports, variance CSV, security
audit report (`六相符_网络安全体检.md`), audit log, baseline files, fold
store/history under `.allways_ctx/` and workbench HTML at any time.
The fold store keeps a copy of the folded source chunks locally so they can be
restored with SHA-256 verification; it never leaves the workspace.

## Sub-processors

None.

## Contact

Support and privacy inquiries are handled through the marketplace publisher
contact channel associated with this listing.
