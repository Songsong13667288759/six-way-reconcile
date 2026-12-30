<p align="center">
  <img src="docs/assets/icon.svg" width="88" height="88" alt="AllWays Reconcile Board">
</p>

<h1 align="center">AllWays Reconcile Board · T0 Data Insight</h1>

<p align="center"><b>Offline, audit-grade six-way reconciliation for AI agents · <code>six-way-reconcile</code></b></p>

<p align="center">
  <img alt="version 8.7.0" src="https://img.shields.io/badge/version-8.7.0-22d3ee?style=flat-square">
  <img alt="license MIT" src="https://img.shields.io/badge/license-MIT-34d399?style=flat-square">
  <img alt="tests 135/135 OK" src="https://img.shields.io/badge/tests-135%2F135%20OK-34d399?style=flat-square">
  <img alt="capabilities 16 (14 CLI + 2 MCP)" src="https://img.shields.io/badge/capabilities-16%20%C2%B7%2014%20CLI%20%2B%202%20MCP-7aa2ff?style=flat-square">
  <img alt="MCP tools 13" src="https://img.shields.io/badge/MCP%20tools-13-a78bfa?style=flat-square">
  <img alt="network 0 at rest · opt-in update only" src="https://img.shields.io/badge/network-0%20at%20rest%20%C2%B7%20opt--in%20update-34d399?style=flat-square">
  <img alt="UI skins 6 · 4K motion" src="https://img.shields.io/badge/UI%20skins-6%20%C2%B7%204K%20motion-ec4899?style=flat-square">
    <a href="https://dshpluginhub.ai/plugins/dsh-allways-reconcile-board"><img alt="Listed on DSH Plugin Hub" src="https://dshpluginhub.ai/badges/plugins/dsh-allways-reconcile-board.svg" height="20"></a>
</p>

<p align="center">
  <img src="docs/assets/skins-tour.gif" width="880" alt="Six switchable UI skins: Ink &amp; Gold, Porcelain, Cinnabar, Aurora Glass, Neon Cyber, Liquid Chrome">
</p>
<p align="center"><sub>Six switchable skins (Chinese style: Ink &amp; Gold / Porcelain / Cinnabar · modern: Aurora Glass / Neon Cyber / Liquid Chrome) + 4K motion backdrops · <a href="https://allways-reconcile.app.workbuddy.host/en/?sharecode=GQEK53MZSK&utm_source=github&utm_medium=readme_en&utm_campaign=v862">Official site</a> · <a href="https://songsong13667288759.github.io/six-way-reconcile/demo-insight-en.html">English demo</a> · <a href="https://songsong13667288759.github.io/six-way-reconcile/demo-insight-zh.html">中文在线演示</a></sub></p>

<p align="center"><b>One-page case</b>: <a href="https://songsong13667288759.github.io/six-way-reconcile/case-quickstart.html">from the synthetic fixture to the v3.3 panoramic insight board — 6 PASS / 0 WARN / 0 FAIL · health 100 (A+) · audit chain 9/9 · English + 中文 →</a></p>

**Hub listing authorization:** This project authorizes [DSH Plugin](https://dsh-plugin.org/) to list this repository and display plugin information on that site.

**In one line:** T0 Clear, T0 Settle and T0 Data Insight — a six-dimension cross-check engine that runs offline, stays auditable, and ships 13 read-only MCP tools. Zero network at rest (the only outbound request is the user-initiated one-click self-update), zero credentials, zero telemetry, Python standard library only.

- **T0 trio + six-way checks**: six universal dimensions (account connection / entity index / asset integrity / manifests & reports / scope layers / ownership & compliance) → Markdown, CSV, JSON and a self-contained HTML dashboard.
- **Proof you can re-verify**: chained SHA-256 audit log + release-readiness & compliance evidence pack (100.0 / A+) + root-cause attribution with a bounded 1–12 day forecast.
- **Installs everywhere**: Claude Code / Gemini CLI / DeepSeek Harness / WorkBuddy / any MCP stdio client; 16 capabilities (14 CLI + 2 MCP).

```bash
# 1) 30-second try: copy the bundled fixture, run the check and render the insight board (~0.02 s)
cp -R examples/quickstart-finance /tmp/qs-fin
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py /tmp/qs-fin --locale en
python3 skills/six-way-reconcile-dashboard/scripts/render_insight.py /tmp/qs-fin --locale en --out /tmp/qs-fin/insight_board_en.html
```

```json
{
  "mcpServers": {
    "six-way-reconcile": {
      "command": "npx",
      "args": ["-y", "allways-six-way-reconcile-mcp@8.7.0"]
    }
  }
}
```

```bash
# 2) Install as a plugin / skill (pick your host)
claude plugin marketplace add Songsong13667288759/six-way-reconcile
gemini extensions install https://github.com/Songsong13667288759/six-way-reconcile
dsh plugin --profile web add dsh-allways-reconcile-board@8.7.0
# Cline (MCP Marketplace auto-install) and any MCP stdio client: follow llms-install.md (python3 mcp/server.py, no keys, zero network)
```

```bash
# 3) Verify & update: strict mode (WARN exits 1 too) + audit-chain verification; bump @version to update
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py /tmp/qs-fin --locale en --strict
python3 skills/six-way-reconcile-dashboard/scripts/verify_audit.py /tmp/qs-fin
```

> **Launch positioning** — AllWays Reconcile Board V8 (a.k.a. T0 Data Insight) is built on the bank / financial-institution ledger foundation theory and upgraded to: T0 Clear, T0 Settle, T0 Data Insight and T0 Insight for all other function data.

**Offline, audit-grade six-way reconciliation for any industry — packaged as a Claude Code plugin, a Gemini CLI extension, a WorkBuddy / CodeBuddy plugin, a DeepSeek Harness (dsh) plugin and a plain MCP stdio server.**

[![Glama MCP server](https://glama.ai/mcp/servers/Songsong13667288759/six-way-reconcile/badges/score.svg)](https://glama.ai/mcp/servers/Songsong13667288759/six-way-reconcile)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-songsong13667288759-six-way-reconcile-5d66f0af/badge.svg)](https://www.tensorblock.co/mcp/servers/github-songsong13667288759-six-way-reconcile-5d66f0af)
[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/songsong13667288759/six-way-reconcile)

> **Official MCP Registry**: `io.github.Songsong13667288759/six-way-reconcile` v8.7.0 (status: active; discoverable by MCP clients that support the registry; remote endpoint over Streamable HTTP).
>
> **mcpservers.org**: listed — [AllWays Reconcile Board — mcpservers.org](https://mcpservers.org/servers/songsong13667288759/six-way-reconcile) (third-party directory operated by mcpservers.org, outside this project's offline local runtime).

<details>
<summary><b>Contents</b></summary>

- [Glama MCP Server listing](#glama-mcp-server-listing)
- [DeepSeek Harness (dsh) install](#deepseek-harness-dsh-install)
- [Overseas vendor packages (8 global editions, direct download)](#overseas-vendor-packages-8-global-editions-direct-download)
- [See it run — 30-second English demo](#see-it-run-30-second-english-demo)
- [What v8.7.0 changes - verifiable trust chain, ops diagnostics & overseas-grade boards](#what-v870-changes---verifiable-trust-chain-ops-diagnostics--overseasgrade-boards)
- [What v8.6.4 changes — one-click update works on every distribution and is trustworthy](#what-v864-changes--one-click-update-works-on-every-distribution-and-is-trustworthy)
- [What v8.6.3 changes — one-click self-update, English-locale output, portable paths](#what-v863-changes--one-click-self-update-english-locale-output-portable-paths)
- [What v8.6.2 changes — insight board v3.3 (run-detail table, 17-term glossary, unclipped KPI labels)](#what-v862-changes--insight-board-v33-run-detail-table-17-term-glossary-unclipped-kpi-labels)
- [What v8.6.1 changes — unified product copy](#what-v861-changes--unified-product-copy)
- [What v8.6.0 adds — insight board P0–P4 quality pass (allways-insight/3.2)](#what-v860-adds--insight-board-p0p4-quality-pass-allways-insight32)
- [What v8.5.5 adds — report-grade insight board (allways-insight/3.1) & renderer-artifact fix](#what-v855-adds--report-grade-insight-board-allways-insight31--renderer-artifact-fix)
- [What v8.5.3 adds — consistency guards: gate version sync, preset counts & readiness drift checks](#what-v853-adds--consistency-guards-gate-version-sync-preset-counts--readiness-drift-checks)
- [What v8.5.2 adds — feature gate (fixed base + user-selectable add-ons) & metadata consistency](#what-v852-adds-feature-gate-fixed-base-user-selectable-add-ons-metadata-consistency)
- [What v8.5.1 fixes — patch: standalone skill package self-checks & edge cases](#what-v851-fixes-patch-standalone-skill-package-self-checks-edge-cases)
- [What v8.5.0 adds — variance attribution, bounded forecast & release-readiness evidence pack (eight pillars complete)](#what-v850-adds-variance-attribution-bounded-forecast-release-readiness-evidence-pack-eight-pillars-complete)
- [What v8.4.0 adds — LLM / Token statistics naming + four six-ledger groups](#what-v840-adds-llm-token-statistics-naming-four-six-ledger-groups)
- [What v8.3.0 adds — T0 Clear, T0 Settle & six data-insight ledgers](#what-v830-adds-t0-clear-t0-settle-six-data-insight-ledgers)
- [Install (pick one)](#install-pick-one)
- [Thirteen MCP tools](#thirteen-mcp-tools)
- [What it actually does](#what-it-actually-does)
- [Verify it offline](#verify-it-offline)
- [Honest boundaries](#honest-boundaries)

</details>

## Glama MCP Server listing

The MCP server in this repository is indexed on Glama: [AllWays Reconcile Board — Glama](https://glama.ai/mcp/servers/Songsong13667288759/six-way-reconcile). The page lets you browse the schemas of all 13 read-only tools, check the quality score and try the server in MCP Inspector (the page is operated by Glama, not this project, and is outside this project's offline local runtime).

## DeepSeek Harness (dsh) install

The repository root is a DSH plugin package: `package.json` (`dsh.bundle` + `dsh.catalog`), `cordis.patch.yml`, `dsh/index.mjs` (Cordis entry registering 13 tools) and `dsh/bridge.py` (stdlib-only bridge to `mcp/server.py`).

```bash
npx -y @deepseek-ai/dsh plugin --profile web add github:Songsong13667288759/six-way-reconcile
# pinned: github:Songsong13667288759/six-way-reconcile#<commit>
```

Requires Node.js ≥ 20 and Python 3.9+ (standard library only). See [`dsh/README.md`](dsh/README.md).

## Overseas vendor packages (8 global editions, direct download)

All 8 global vendor packages are now published as public **v8.7.0 Release assets** (≈530–617 KB each, bundling the 13 read-only MCP tools, `CHECKSUMS.sha256`, `VENDOR.json`, `INSTALL.md`). You can also rebuild and verify locally with `python3 tools/build_vendors.py --out <dir>`.

| Vendor | Adapter | Direct download (Release v8.7.0) | Install entry |
|---|---|---|---|
| Anthropic (Claude) | Claude Code plugin (`.claude-plugin/plugin.json` + `marketplace.json` + Skill) | [anthropic_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_anthropic_global.zip) | `/plugin marketplace add Songsong13667288759/six-way-reconcile` → `/plugin install allways-reconcile-board@allways-reconcile` |
| OpenAI (GPT / ChatGPT) | OpenAI-compatible tool schemas (Chat Completions + Responses) | [openai_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_openai_global.zip) | Unzip and follow `INSTALL.md` (`tools.openai-*.json` + MCP stdio config) |
| Google DeepMind (Gemini) | Gemini CLI extension (`gemini-extension.json` + `GEMINI.md`) | [google_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_google_global.zip) | `gemini extensions install https://github.com/Songsong13667288759/six-way-reconcile` |
| xAI (Grok) | OpenAI-compatible tool schemas | [xai_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_xai_global.zip) | Follow `INSTALL.md` |
| Meta (Llama / Muse) | OpenAI-compatible tool schemas | [meta_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_meta_global.zip) | Same as above |
| Mistral AI | OpenAI-compatible tool schemas | [mistral_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_mistral_global.zip) | Same as above |
| NVIDIA (Nemotron) | OpenAI-compatible tool schemas | [nvidia_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_nvidia_global.zip) | Same as above |
| Amazon (Nova) | Amazon Bedrock Converse `toolConfig` | [amazon_global.zip](https://github.com/Songsong13667288759/six-way-reconcile/releases/download/v8.7.0/AllWays_Reconcile_Board_v8.7.0_amazon_global.zip) | Unzip and follow `INSTALL.md` (`tools.bedrock.json`) |

Note: the 8 packages are publicly downloadable Release assets. This does **not** mean they have been approved or listed by the Anthropic / OpenAI / Google / Amazon official marketplaces; see "Release status" below for official directory submission state.

[中文 README](README.md) · [Release v8.7.0](https://github.com/Songsong13667288759/six-way-reconcile/releases/tag/v8.7.0) · [Website](https://songsong13667288759.github.io/six-way-reconcile/)

> One local capability, zero network, zero credentials, zero telemetry. Everything runs on Python 3 standard library.

---

## See it run — 30-second English demo

Published sample outputs (synthetic finance fixture, no real data):

- **Panoramic insight board** → <https://songsong13667288759.github.io/six-way-reconcile/demo-insight-en.html>
- **Six-way dashboard** → <https://songsong13667288759.github.io/six-way-reconcile/demo-dashboard-en.html>

<p align="center">
  <a href="https://songsong13667288759.github.io/six-way-reconcile/demo-insight-en.html"><img src="docs/assets/shot-insight-en.webp" width="440" alt="T0 Data Insight panoramic board (English)"></a>
  <a href="https://songsong13667288759.github.io/six-way-reconcile/demo-dashboard-en.html"><img src="docs/assets/shot-dashboard-en.webp" width="440" alt="Six-way reconciliation dashboard"></a>
</p>

Reproduce locally on the bundled fixtures (`examples/quickstart-finance/` for Chinese sample data, `examples/quickstart-finance-en/` for English sample data):

```bash
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py examples/quickstart-finance --locale en
# SIX-CHECK v8.7.0 [finance] T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified PASS 6 WARN 0 FAIL 0 in 0.02 s
python3 skills/six-way-reconcile-dashboard/scripts/render_insight.py examples/quickstart-finance --locale en --out insight_board_en.html
```

The fixture ships with its six-dimension evidence (realtime snapshot, entity index, synced assets with magic headers, layered inventory, full manifest, ownership document), a 2-event SHA-256 audit chain, both English boards and four fault-injection expectations — see [`examples/README.md`](examples/README.md).

---

## What v8.7.0 changes - verifiable trust chain, ops diagnostics & overseas-grade boards

Minor release on top of 8.6.4: the updater now verifies an independent offline Ed25519 release signature, the package ships read-only ops diagnostics and a single pre-release consistency gate, and all user-side boards match the website's overseas-release visual standard. Reconciliation results, the audit chain, the 13 MCP tools and all output file names are unchanged.

- **Offline Ed25519 trust anchor (`modules/trust_chain/`)**: `release_manifest.json` (`allways-release-manifest/1`) with asset SHA-256 / edition / profile / `minimumUpdatableVersion` / `keyId`, signed canonically as `release_manifest.json.sig`. Pinned `k1`/`k2` public keys with rotation policy; strict RFC 8032 checks; missing signature, tampered manifest or asset, revoked key and empty anchors are refused with no legacy fallback. 8.6.x clients keep legacy digest checks and report `upgrade_client_for_signed_trust`.
- **Read-only ops diagnostics**: `--doctor` (install shape, fixed HTTPS allowlist, trust anchor, journal/history/backups, disk, version consistency and seven red lines in one screen, zero writes), `--update-history`, `--channel stable|beta`, `--to <version>` and Windows rename retry with auto-restore. `--mirror npmmirror` is opt-in transport only; metadata and integrity always come from the official allowlist.
- **Pre-release consistency gate**: `tools/pre_release_gate.py` chains feature gate, security baseline, release readiness, version-source consistency, test badge & edition README checks, per-artifact gates and CHECKSUMS; any FAIL blocks packaging.
- **A+ root-cause fixes**: readiness default output no longer contaminates the root, single-edition packages are judged strictly by their own profile, and security scans require alphanumeric boundaries so usernames are not misread as phone numbers.
- **User-side art**: `allways-insight/3.4` + `allways-dashboard/4.0` share the website's 6 skins, embedded Instrument Sans, >=12px text floor, contrast 4.81-7.79:1, skip link / focus-visible / reduced-motion; 24/24 skin x language checks PASS, 0 external requests, 0 overflow across 7 viewports.
- **Tests & release**: full suite **135/135 OK**; version 8.7.0 (`+cn` / `+global`), built 2026-12-30.

## What v8.6.4 changes — one-click update works on every distribution and is trustworthy

Patch release on top of 8.6.3 that removes the measured P0 blockers which made the one-click self-update fail on real distribution packages and hardens its failure semantics. Reconciliation results, the audit chain, the 13 MCP tools and all output file names are unchanged.

- **Distribution profiles (`packageProfiles`)**: `modules/features.json` declares the three shipped shapes — `cn` (`+cn`; omits `mcp.json`, `marketplace/OVERSEAS_READINESS.md`, `editions/**`; allows `CHECKSUMS.sha256`, `RELEASE.json`), `global` (`+global`; adds `TERMS.md`, `marketplace/GLOBAL_SUBMISSION_CHECKLIST.md`) and `npm` (no suffix; omits icons, marketplace docs, `mcp.json`, `editions/**`; allows `README_EN.md`, `package.json`, `.claude-plugin/*`, `.codebuddy-plugin/marketplace.json`, `bin/*`). `feature_gate.detect_package_profile` reads `packageProfile` from `RELEASE.json` or `allwaysPackageProfile` from `package.json`; unknown profiles fail. CN zip, global zip, npm tarball, the source tree and all 16 vendor packages pass the gate with zero problems; the build scripts enforce the gate before packaging.
- **Channel- and edition-aware sources**: `detect_channel()` distinguishes npm installs (`package.json` marker) from zip installs; `current_version()` keeps `+cn` / `+global`. Zip installs update from GitHub Releases only — `+cn` accepts only `..._CN.zip` / `..._国内版.zip`, `+global` only `..._global.zip`; npm installs update from the npm registry only. A release without the matching edition asset is refused (no cross-edition fallback); `source=npm` on a CN/global install is rejected before any network call; `plugin.json` vs `features.json` version drift is refused as `corrupted`.
- **Honest failure semantics**: after the two renames a post-swap validation runs (version, edition, required files, feature gate, `six_check.py --help` smoke test <= 6 s); failure moves the new tree aside and restores the previous tree (`postcheck_failed`, `restored=true`). A journal written before the first rename lets `recover()` restore a held tree, finish a valid swap or roll back a broken one on the next run. A cross-process file lock makes concurrent updates return `busy` (HTTP 409 on the bridge).
- **Backups, rollback, prune**: backups live in `.allways_update_backups/<sha1(realpath root)[:8]>/` per install (newest 5 kept) with `history.jsonl`; `--list-backups` / `rollback --to <version>` (also `--rollback-to`) pick any listed backup; files matched by the old manifest but removed from the candidate are pruned, kept in the backup and reported.
- **CLI**: `--update-dry-run`, `--target-version <v>` + `--allow-downgrade`, `--list-backups`, `--rollback-to <v>`; `--check-update` exits `10` when an update is available (`0` latest, `1` failure); read-only installs fail fast (`readonly`); a SkillHub flat skill package is refused with manual instructions (`unsupported_layout`).
- **Bridge hardening**: every `POST` needs the per-session token (`X-AllWays-Token` or JSON `token`) and an exact same-origin `Origin`; `Origin: null` and foreign origins get `403` (also on `/health`), missing/wrong tokens `401`, CORS is echoed only for the allowed origin (never `*`), ports 47653–47662 are tried in order, `POST /update` accepts `update|rollback|check|status`, and `GET /board` serves the board from the bridge origin.
- **Board UI**: shows source, asset, size, edition and a release-notes excerpt; falls back to the bridge `check` when the registry read fails; updates `D.current` and reveals "Restore previous version" after an update.
- **SemVer & retries**: SemVer 2.0.0 pre-release precedence; metadata retried once, 4xx (except 429) not retried.
- **Tests**: `TestSelfUpdate` expanded and a new `TestUpdateDistributions` class builds real CN / global archives and runs end-to-end updates on CN zip, global zip and npm tarball trees, plus cross-edition refusal, SkillHub rejection, journal crash recovery, post-swap auto-restore, lock busy, read-only, target/downgrade, rollback-to, retry policy, bridge token / Origin-null / 409 and CLI options. Full suite **110/110 OK**.
- **Release**: version 8.6.4 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt, built 2026-12-29.

## What v8.6.3 changes — one-click self-update, English-locale output, portable paths

Patch release on top of 8.6.2 that packages the opt-in self-update, the English-locale output fixes and portable relative paths. Reconciliation results, the audit chain, the 13 MCP tools and all output file names are unchanged.

| Part | Detail |
|---|---|
| **`modules/updater.py`** (stdlib only) | `check` → download → verify sha256 / sha512 (npm integrity) / sha1 → safe extract (single top folder stripped, `..` and absolute paths rejected, symlinks skipped, size and count caps) → keep only shipped plugin files → stage a copy → pre-check with the candidate's own `feature_gate.py check_package` → back up the current tree to `../.allways_update_backups/` (latest 5 kept) → atomic swap with automatic restore on failure. `rollback` restores the latest backup after the same pre-check; `dry_run` previews. |
| **Dual sources** | `auto` tries the npm registry first (one small JSON, fast) and falls back to GitHub Releases (global zip asset with its `sha256` digest, longer timeout); `--update-source github\|npm` queries only that source. Fixed HTTPS allowlist, redirects re-validated, port 443 only. |
| **CLI** | `six_check.py --check-update \| --update \| --rollback-update` (read-only check by default) and `--update-bridge [--bridge-port 47653] [--open-board <html>]`. These flags short-circuit before reconciliation and touch no workspace files. |
| **User-side button** | The insight board and the dashboard embed an "One-click update / 一键更新" chip and dialog. Nothing happens at rest; after the click the browser only reads the public npm metadata, and download / verify / replace runs through the loopback bridge at `127.0.0.1:47653` (Host / Origin / custom header checks, JSON body ≤ 4 KB, one operation at a time). Without the bridge the dialog offers the copyable command `python3 skills/six-way-reconcile-dashboard/scripts/six_check.py --update`. |
| **Network boundary** | Generated pages stay single-file and offline at rest, with no polling, no telemetry and no credentials. `modules/netsec_guard.py` keeps `networkImports = 0` and reports `modules/updater.py` as the single reviewed exception (`reviewedNetworkImports` / `networkAllowlist`) in its JSON and Markdown. |
| **Tests** | `TestSelfUpdate` (12 tests, fake `fetch` only — no real network requests); full suite **86/86 OK**. |
| **English-locale output** | The dimension-5 measured line no longer embeds the Chinese classifier; dimension-6 ownership cues use the per-profile `complianceCuesEn` list (9 industries + universal); the security advice line uses `titleEn`. |
| **Portable paths** | A relative workspace argument is echoed as given in the summary `base`, the audit-log `workspace`, the Markdown "Workspace" row, the dashboard header and the security block; `security.source.root` keeps only the plugin directory name. |
| **Docs & case** | README (zh + en) first screen and `docs/index.html` hero link to the one-page case `docs/case-quickstart.html`; `examples/README.md` reproduce command corrected (Chinese fixture runs with the default zh locale; use `examples/quickstart-finance-en` with `--locale en`). |
| **Release** | Version 8.6.3 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt and republished, built 2026-12-29. |

## What v8.6.2 changes — insight board v3.3 (run-detail table, 17-term glossary, unclipped KPI labels)

A presentation + docs patch for the panoramic insight board (`allways-insight/3.3`). Reconciliation results, the audit chain, the 13 MCP tools and every output file name are unchanged.

- **Run-detail table**: under the trend chart, a collapsible `<details id="runsDetail">` (`#runsTable`) lists the same audit events as the chart — `# / time / pass / warn / fail / risk / elapsed (s)` — with zh/en labels and a footnote (`—` marks older events without a recorded risk tier).
- **Glossary 9 → 17 terms** (zh/en): six per-dimension definitions (connection, entity index, asset integrity, reports, scope layers, ownership), T0 clearing batch / voucher chain and security risk tier; the old "six-way tie-out" entry now reads the product slogan.
- **No clipped KPI labels**: `.kpi-lab` / `.kpi-sub` wrap (`white-space:normal; overflow-wrap:anywhere`) instead of ellipsizing at 1280 px or on narrow cards.
- **Public assets & docs**: README hero image link fixed (`.png` → `.webp`), v8.6.0 historical section version corrected; screenshots, og card, animated tour and quickstart video recaptured from the 8.6.1 pages; examples and demo pages re-run with the 8.6.2 engine (6 PASS / 0 WARN / 0 FAIL, score 100 / A+, audit chain 9/9, T0 PASS).
- **Release**: version 8.6.2 (`+cn` / `+global`); CN / Global / 16-vendor packages, the three npm packages and the SkillHub skill package rebuilt and republished, built 2026-12-28.

## What v8.6.1 changes — unified product copy

A pure copy + packaging patch: reconciliation results, the audit chain, the 13 MCP tools, every output file name and every data structure are unchanged.

- **Unified visible copy**: terminal output, Markdown / CSV / JSON reports and boards, the panoramic insight board (`render_insight.py`), the capability catalog, the plugin description and each edition README now read `T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified` (Chinese edition: 「T0结清，T0结算，T0数据六维互证数据洞察」); the English verdict no longer falls back to Chinese.
- **Kept on purpose**: output file names, search keywords and tags, the `Six-Way Reconcile` brand name, and the banking term for daily-clear monthly-settle — so existing scripts, archives and saved searches keep working.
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

v8.6.1 upgrades the panoramic insight board (`render_insight.py`) and fixes a false "index gap" after re-rendering. Reconciliation results, the audit chain, the 13 MCP tools and every output file name are unchanged. (v8.5.4 was a SkillHub-only presentation patch — brand icon + display version; its kernel is identical to v8.5.3.)

| Upgrade | Detail |
|---|---|
| **Report-grade controls (allways-insight/3)** | Report fingerprint (`report_id`, first 12 hex of the SHA-256 over the report inputs), copyable redacted summary (10-line zh/en block; clipboard with legacy `execCommand` fallback and a `<dialog>` hand-off), full check table with a five-state filter (all / issue / pass / warn / fail), reference line on the trend chart, methodology notes, `prefers-reduced-motion` support, print stylesheet, skip link, focus rings, ARIA labels and mobile navigation reflow — still 100% self-contained (0 external links, 0 scripts from CDNs). |
| **Art refinement (allways-insight/3.1)** | CSS-only pass with zero DOM/JS change: minimum font size raised from 8.5px to 11px (p10 9.5 → 11px), light-theme text tokens re-tuned so every text pair reaches WCAG AA (lowest 4.81:1; previously 126 failing pairs), fluid `clamp()` type scale, six keyframe animations (switched off under `prefers-reduced-motion`), `text-wrap: balance/pretty`, `scroll-margin-top` for anchors and press feedback. File grows +0.8% (76.4 → 77.0 KB); 64 viewport × theme combinations show 0 overflow. |
| **Renderer-artifact exemption** (`six_check.py`) | D4 used to report freshly rendered boards (`insight-*.html`, `insight_board_*.html`, `six_way_dashboard_*.html` and the default Chinese insight report name) as unregistered files whenever they were not listed in the full manifest index. They are derived views, so they are now exempt like the classic HTML dashboard; any other unregistered file still fails D4. The bundled `examples/quickstart-finance` index also registers its three board HTMLs. |
| **Tests** | New `test_v855_renderer_artifacts_are_self_not_gaps` (render artifacts exempt, stray unregistered file still flagged); source suite **72/72** incl. the 9-industry fixture. |

## What v8.5.3 adds — consistency guards: gate version sync, preset counts & readiness drift checks

v8.5.3 is a patch release: reconciliation results, the audit chain, the tool contract and every output file name are unchanged. It closes the drift gaps left after the v8.5.2 feature model:

| Guard | Detail |
|---|---|
| **Gate version sync** (`modules/feature_gate.py check`) | Compares `modules/features.json` (`pluginIdentifier` / `pluginVersion`) with `.codebuddy-plugin/plugin.json` and fails on mismatch (exit 1); tolerates trimmed-edition build metadata (`+cn` / `+global`) by base version. Also validates `recommendedPreset`, rejects duplicate `mcpTools` / `catalogEntries` inside one feature, and fails when a `files` pattern matches no shipped file. |
| **Preset surface counts** | `check` resolves every preset and reports its real surface — `minimal 12/4/5 · standard 16/7/9 · full 22/13/16 · publisher 16/7/9` (features / MCP tools / catalog entries) — in text (`presets resolved …`) and `--json` (`version`, `presets`). |
| **Readiness drift guards** (`modules/release_readiness.py`) | The `manifest` check validates `modules/features.json` (schema / identifier / version / preset names) and appends `feature gate 22 (12 fixed + 10 optional)`; the `editions` check verifies `editions/{cn,global}/listing.json` and `marketplace/listing.json` `pluginVersion` against the core version. |
| **Tests** | Two new acceptance cases (gate version sync + preset counts; readiness drift rejection on `features.json` and listing); **71/71 OK** (`test_plugin.py` 66/66 + `test_industry_trials.py` 5/5). |

## What v8.5.2 adds — feature gate (fixed base + user-selectable add-ons) & metadata consistency

| Upgrade | Detail |
|---|---|
| **Feature gate** (`modules/feature_gate.py` + `modules/features.json`) | 22 features = **12 fixed operations-essential** (six-way core, baseline drift, industry profiles, XLSX + declarative rules, audit chain, security baseline, basic dashboard, CI gate, package compliance, the feature gate itself, MCP stdio skeleton, and the opt-in one-click self-update — never disable-able) + **10 optional** (context suite ×4, security-audit, t0-ledger, variance-attribution, release-readiness, capability-catalog, insight-board). |
| **Presets & profile** | `minimal` 12 features / 4 MCP tools / 5 catalog entries · `standard` (recommended start) 16 / 7 / 9 · `full` (**default**) 22 / 13 / 16 · `publisher` 16 / 7 / 9. Set a workspace `.allways_features.json` (`allways-features-profile/1`: preset / enable / disable) or `ALLWAYS_FEATURES_PROFILE` (preset name or profile path) and `ALLWAYS_FEATURES_WORKSPACE`. |
| **MCP enforcement** | `mcp/server.py` filters `tools/list` by the effective profile and answers `tools/call` for a disabled tool with `isError` and the enable hint; an invalid profile falls back to the full surface with a stderr warning. Dependency closure: enabling `ctx-fold` pulls in `ctx-ledger`; disabling `ctx-ledger` turns off `ctx-fold`; disabling a fixed feature exits 2. The switch only changes exposure — no file is deleted and no data format changes. |
| **Metadata consistency (D1–D5)** | The panoramic insight board is now catalog entry **16** (`insight-board`, 14 CLI + 2 MCP; CN export 14); `render_insight.py` lists all 13 MCP tools matching the server; listings, extension manifests, READMEs and vendor matrices state 13 tools / 16 capabilities; `profiles/industries.json` describes v8.5.2; new render tests cover missing summaries, path escapes and T0 ledgers. |
| **Tests** | `tests/test_plugin.py` 64/64 + `tests/test_industry_trials.py` 5/5 = **69/69 OK**; `catalog.py check` 16 entries / 0 problems; `feature_gate.py check` PASS (62/62 files, 13/13 tools, 16/16 catalog entries). |


## What v8.5.1 fixes — patch: standalone skill package self-checks & edge cases

No new capability, no data-format or tool-contract change. Fixes found when the flat standalone skill package (SkillHub / WorkBuddy / ADP form) ran self-checks on itself:

| Fix | Before | After |
|---|---|---|
| `ctx_fold.py unfold` on a tampered blob in text mode | `TypeError` traceback, exit 1 | single-line error on stderr (zh/en), exit 3; `--json` still `verified=false` with exit 3 |
| `variance_attrib.py` with 0 variance rows | attribution rate `1.0` (looked like 100%) | JSON `null`, Markdown `N/A (no variances)` / `N/A（0 条差异）`, CLI `rate N/A`; `--init-sample` prints the rerun hint |
| `pluginVersion` inside a standalone skill package | `0.0.0` (modules only read `.codebuddy-plugin/plugin.json`) | resolves via `version.json` fallback → real version in every module and `six_check.py` |
| `catalog.py check` / `release_readiness.py` on the standalone skill layout | catalog exit 1 (missing flat paths, MCP server not bundled); readiness 30/100 D blocked | layout-aware: catalog exit 0 (`standalone skill layout: 2 MCP entry(ies) not bundled`), readiness 90/100 A conditional, 100/100 A+ with checksums + tests evidence; plugin-tree output unchanged |
| Documentation drift | `modules/README.md` said 9 entries / 7 CN | corrected to 15 entries: 13 CLI + 2 MCP (13 CN / 15 Global) |
| ZIP timestamps | hard-coded only | still deterministic by default, overridable via `SOURCE_DATE_EPOCH` (falls back when < 1980) |

## What v8.5.0 adds — variance attribution, bounded forecast & release-readiness evidence pack (eight pillars complete)

| Upgrade | Detail |
|---|---|
| **Variance root-cause attribution** (`modules/variance_attrib.py`) | Reads declared tie-out variance CSVs and `T0清结_六本账.json` / `T0清结_其他账本差异.csv`, then classifies each row into one of nine structural causes: `duplicate_entry`, `missing_on_right`, `missing_on_left`, `timing_or_deadline`, `rounding`, `unit_scale`, `billing_classification`, `data_quality`, `rule_error`. Rows that no rule explains stay as explicit `amount_mismatch` / `unclassified` residuals — never silently attributed |
| **Evidence per row** | Deterministic `VA-…` row id, absolute variance, confidence (`high` / `medium` / `low`) and evidence codes such as `type=amount_diff`, `ratio~1000`, `rule_context=billing_or_cache`; causes are aggregated by absolute amount with share and recommended action |
| **T0 linkage** | Blocked duplicates, conflicts and other-ledger variances from T0 are carried into the report; T0-sourced rows remain open (`partial`) until they have an explicit T0 explanation, then flip to `t0Explained` with the given reason |
| **Bounded forecast** | Ordinary-least-squares linear trend on the daily variance series: slope, intercept, MAE, RMSE, MAPE, residual std, one-step holdout backtest error, direction, confidence, and a 90% prediction interval for 1–12 days. Fewer than 3 points → `available: false` (`insufficient_points`), never a fabricated forecast |
| **Release-readiness score** (`modules/release_readiness.py`) | Nine weighted checks summing to 100: manifest 15 · editions 10 · catalog 10 · MCP contract 15 (loads `mcp/server.py`, asserts 13 tools, annotations and handler parity) · documentation 10 · offline baseline 10 · integrity checksums 10 · tests evidence 10 · hygiene 10. PASS = full, WARN = half, FAIL = 0; grades A+ / A / B / C / D |
| **Compliance evidence pack** | Verdict `ready` / `conditional` / `blocked`; optional deterministic ZIP with the report plus copies of 17 key artifacts (manifest, overlays, catalog, server, docs) and SHA-256 index. Self-assessment only — not a certification, legal opinion, penetration test or marketplace approval |
| **Surfaces** | CLI, MCP tools `variance_attribution` and `release_readiness` (11 → 13 tools), catalog entries `variance-attrib` and `release-readiness` (13 → 15 capabilities); sample outputs: 10 variances → 90% count / 93.75% amount attributed, 8-day series slope +2.24/day with 3-day forecast; readiness with checksums + tests evidence = 100.0 / A+ |

---

## What v8.4.0 adds — LLM / Token statistics naming + four six-ledger groups

**Naming upgrade**: every T0 ledger display name follows mainstream LLM-vendor Token statistics (OpenAI, Anthropic, Gemini, DeepSeek usage fields) and the DSH-ecosystem stats panels (Billion Context, DSH context, Better Sidebar, DSH market: Token stats, Latency stats, Invocation stats, Cost stats). Legacy keys remain aliases and output file names do not change.

| Upgrade | Before → After | Detail |
|---|---|---|
| **Six T0 data-insight ledgers** | 事件账 → **Token 消耗账** `token_consumption` · 清分账 → **Token 清分账** `token_breakdown` · 结算账 → **费用结算账** `cost_settlement` · 头寸账 → **配额头寸账** `quota_position` · 凭证账 → **调用凭证账** `call_voucher` · 差异账 → **未归属差异账** `unattributed_variance` | `ledgers[]` gains `alias` / `aliases`; bank tie-out roles kept; report adds a `Key` column |
| **Token 构成六本账** (`token_mix`, Token stats) | — | `input_tokens` · `output_tokens` · `tool_tokens` · `cache_read_tokens` · `cache_write_tokens` · `unattributed` |
| **耗时六本账** (`latency`, Latency stats) | — | `model_wait` · `thinking_time` · `output_time` · `tool_args_time` · `tool_exec_time` · `other_overhead` |
| **调用六本账** (`invocation`, Invocation stats) | — | `sessions` · `turns` · `model_calls` · `tool_calls` · `skill_loads` · `command_runs` |
| **费用六本账** (`cost`, Cost stats) | — | `input_cost` · `output_cost` · `cache_read_cost` · `cache_write_cost` · `tool_cost` · `cost_variance` |
| **Groups in `t0_ledgers.json`** | pairs only → optional `groups` | Each group maps six slots to `pairs[].id`; per-group PASS/WARN/FAIL; missing slot → `other_group_incomplete` WARN; unknown group / slot / missing pair → FAIL; explanations downgrade group variances to WARN |
| **Sample & board** | — | `--init-sample` adds 8 usage ↔ bill sample files; sample declares 4 groups × 6 slots + orders ↔ receipts (25 rules, all PASS); insight board shows four group cards with slot chips and a group summary row |

**Eight function pillars — all implemented as of v8.5.0**: ① T0 clear / settle + six Token-named data-insight ledgers ② layered context ledger ③ reversible fold + context inspector ④ offline sidebar workbench ⑤ capability catalog + market feed ⑥ offline network-security audit ⑦ variance root-cause attribution & bounded forecast ⑧ release-readiness & compliance evidence pack.

---

## What v8.3.0 adds — T0 Clear, T0 Settle & six data-insight ledgers

**Underlying logic**: the bank / financial-institution accounting doctrine "daily clearing, monthly settlement, six-way tie-out" (日清月结), upgraded to **T0 clear (T0清) · T0 settle (T0结) · six T0 data-insight ledgers · other data ledgers tied out** — also known as **T0 Data Insight**.

| Upgrade | Bank doctrine → T0 | Detail |
|---|---|---|
| **T0 clear** (`modules/t0_ledger.py`) | Daily clearing → T0 second-level clearing | Events keyed by `event_id`: an identical replay is applied once; conflicting payloads for one id reject the whole group; reversals must be same account, opposite direction, equal amount and single-use; deterministic clearing batch `T0C-YYYYMMDD-xxxxxxxx` |
| **T0 settle** | Monthly settlement → same-day settlement | Settlement lines tie out per account, or per clearing batch; `unsettled` / `settlement_excess` per scope; settlement dated after the clearing date is flagged `t0_late_settlement`; each line gets a hash-chained voucher `T0V-YYYYMMDD-0001-xxxxxxxx` (chain + total re-verified) |
| **Six T0 data-insight ledgers** | Six-way tie-out → six ledgers | Event ledger (账账·总账) · clearing ledger (账账·明细) · settlement ledger (账款) · position ledger (账实) · voucher ledger (账据) · variance ledger (账表); each carries PASS / WARN / FAIL and its tie-out statement |
| **Other data ledgers** | Internal vs external books | `t0_ledgers.json` declares any number of ledger pairs (orders ↔ receipts, stock ↔ shipments …) evaluated by `reconcile_rules`; variances join the variance ledger |
| **Evidence gating & privacy** | No invented PASS | Missing evidence yields WARN; `t0_explanations.*` turns blocking fails into explained notes; `--redact` masks accounts / ids; `--sample`, `--init-sample`, `--strict`, `--no-audit` |
| **Surfaces** | — | CLI `modules/t0_ledger.py`, MCP tool `t0_ledger` (11th tool), T0 section in `render_insight.py`, catalog capability `t0-ledger` (13 capabilities). Boundary: local record reconciliation only — no money moves, no platform API, no invented event stream |

---

## Install (pick one)

### Claude Code plugin

```text
/plugin marketplace add Songsong13667288759/six-way-reconcile
/plugin install allways-reconcile-board@allways-reconcile
```

Or from the terminal:

```bash
claude plugin marketplace add Songsong13667288759/six-way-reconcile
claude plugin install allways-reconcile-board@allways-reconcile
```

This registers one skill (`six-way-reconcile-dashboard`) and one MCP stdio server (`reconcile`, 13 tools).

### Gemini CLI extension

```bash
gemini extensions install https://github.com/Songsong13667288759/six-way-reconcile
```

The extension exposes the `reconcile` MCP server and loads `GEMINI.md` as context.

### WorkBuddy / CodeBuddy

```text
/plugin marketplace add https://github.com/Songsong13667288759/six-way-reconcile
/plugin install six-way-reconcile@allways-reconcile
```

### Any MCP-capable client

Clone this repository, then add to your MCP client configuration (replace `/path/to/six-way-reconcile` with the clone path):

```json
{
  "mcpServers": {
    "reconcile": {
      "command": "python3",
      "args": ["/path/to/six-way-reconcile/mcp/server.py"]
    }
  }
}
```

No API key, no account, no outbound connection is needed or used.

---

## Thirteen MCP tools

| Tool | What it does |
|---|---|
| `six_way_reconcile` | Runs the six-dimension reconciliation over a workspace and writes `_six_check_summary.json` + audit event |
| `render_dashboard` | Builds a self-contained HTML board from the latest check (`zh` / `en` / bilingual) |
| `verify_audit_chain` | Recomputes the SHA-256 audit chain (`六相符_审计日志.jsonl`) event by event |
| `list_industry_profiles` | Lists industry profiles and their maturity (`verified` / `tested` / `configured`) |
| `context_ledger` | Layered context ledger with exact originals kept for provenance |
| `context_fold` | Reversible extractive folding — `fold / refold / unfold / search / status` |
| `inspect_context` | Context composition and trend inspector (`track` / `trend`) |
| `render_workbench` | Offline sidebar workbench HTML (7 tabs, dark mode, command palette, copy-only) |
| `security_audit` | Offline source baseline + masked workspace scan for secrets and personal data |
| `t0_ledger` | T0 clear / T0 settle, six Token-named data-insight ledgers, and four six-slot groups (token_mix / latency / invocation / cost) plus other ledger pairs (`--sample` runs a built-in synthetic fixture) |
| `variance_attribution` | Attribute declared rule variances and T0 other-ledger differences to root causes (duplicate, missing side, timing, rounding, unit scale, billing/cache classification, data quality, rule error) with explicit unattributed residuals and a bounded OLS trend forecast (90% interval, backtest error) |
| `release_readiness` | Nine weighted release-readiness checks (manifest, editions, catalog, MCP contract, docs, offline baseline, checksums, tests evidence, hygiene) with a score/grade and an optional deterministic compliance evidence ZIP |
| `capability_catalog` | Search the bundled 15-capability catalog and market feed |

---

## What it actually does

- **Six-dimension cross-verification**: account linkage, entity index, physical assets, manifests & reports, caliber layering, content & ownership — mapped onto four ledgers (entitlement / business object / asset / compliance) and four layers (real-time clear → reconcile → real-time settle → evidence).
- **Evidence-gated verdicts**: missing inventory, manifest or ownership evidence yields `WARN` ("cannot confirm"), never a fabricated `PASS`. Empty workspace = 0 PASS / 6 WARN / 0 FAIL.
- **Industry-neutral core**: 360-line adapter via `profiles/industries.json`. Music is the first verified category, not a prerequisite. Status ladder: `configured` → `tested` → `verified`; only `music` is `verified`, nine industries are fixture-`tested`.
- **Real-world ledger formats**: CSV / JSON / XLSX (stdlib reader) / OFD / XML / EML and more, 20 file types, 14 magic-header families, zero-byte files fail.
- **Declarative tie-out rules**: amount and date-limit rules with tolerance, business-day calculation, variance CSV.
- **Audit chain**: every check appends a chained SHA-256 event; `verify_audit_chain` detects tampering, and the dashboard shows pass/warn/fail trend, activity heatmap and security posture.
- **Security audit** (`modules/netsec_guard.py`): AST baseline of bundled scripts (0 network imports, 0 dynamic code execution, `subprocess` only in a disclosed allowlist), plus a bounded workspace scan for private keys, cloud/API tokens, JWTs, password assignments, resident IDs, bank cards, phones, e-mails and key files. Every hit is masked (`••••[length]`) — raw values never leave the file, never printed, never stored. Risk levels `high` / `medium` / `low`. It is a hygiene checklist — **not** a penetration test, legal advice or a compliance certificate.
- **Shareable by default**: `--redact` hashes identifiers across Markdown / CSV / JSON / stdout; `--sample` marks demo output.
- **Variance attribution & forecast (v8.5.0)**: `modules/variance_attrib.py` explains variances with deterministic structural causes, keeps residuals explicit, and projects the daily variance trend with an OLS fit, holdout backtest and 90% interval (statistical extrapolation only — not a trained ML model, not a guarantee).
- **Release readiness (v8.5.0)**: `modules/release_readiness.py` scores nine weighted evidence checks, never fakes PASS for missing evidence (WARN / half weight), and can bundle a reproducible evidence ZIP (`--checksums`, `--tests`, `--zip`).
- **T0 clear / settle ledgers (v8.4.0)**: `modules/t0_ledger.py` clears events idempotently, settles same-day with hash-chained vouchers and ties out six Token-named data-insight ledgers plus four six-ledger groups; `render_insight.py` renders the T0 section.
- **Panoramic insight board (v8.2.0, "Aurora Glass")**: `render_insight.py` fuses summary, audit events, context history, T0 ledgers and catalog into one offline HTML — animated SVG health gauge with grade, six ring meters, verdict trend chart, 26-week activity heat-map, full check registry, security posture scale, footprint tiles and ranked advice; dark theme by default with a persistent light theme, zero external assets.

---

## Verify it offline

```bash
python3 modules/catalog.py check
python3 modules/t0_ledger.py <workspace> --init-sample --sample   # T0 clear + T0 settle + six Token-named ledgers + four six-ledger groups
python3 modules/variance_attrib.py <workspace> --init-sample       # variance root-cause attribution + bounded forecast
python3 modules/release_readiness.py <workspace> --zip            # 9-check release readiness + evidence pack (WARN when evidence not supplied)
python3 modules/netsec_guard.py                                  # expect risk=low on source baseline
python3 skills/six-way-reconcile-dashboard/scripts/six_check.py <workspace> --security-report
python3 skills/six-way-reconcile-dashboard/scripts/render_insight.py <workspace>
python3 mcp/server.py                                            # stdio JSON-RPC, send initialize + tools/list
```

---

## Honest boundaries

- **Release status**: this repository is a public, directly installable plugin source (Claude Code, Gemini CLI, WorkBuddy / CodeBuddy, generic MCP). It is **not** listed in the Anthropic, OpenAI, Google or Amazon official marketplaces; per-vendor packages are built and marked `distribution-package-ready` with `submitted: false`, `listed: false`. No endorsement by any vendor is claimed.
- **Not a hosted service**: nothing is uploaded, synced or persisted remotely; there is no telemetry and no analytics.
- **Scope**: reconciliation control tooling, not an accounting opinion, legal advice or a compliance certification. Attribution uses deterministic heuristics (not proof of fraud or error); forecasts are planning hints, not guarantees; the release-readiness pack is a self-assessment, not an audit or marketplace approval.
- **License**: MIT.

---

**If it helped you**: a Star helps other reconciliation folks find it → [github.com/Songsong13667288759/six-way-reconcile](https://github.com/Songsong13667288759/six-way-reconcile); after the 30-second quickstart, tell us your industry and ledger setup in an [Issue](https://github.com/Songsong13667288759/six-way-reconcile/issues) (read-only and offline — no real business data needed).
