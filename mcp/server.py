#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only MCP stdio server for AllWays Reconcile Board.

Transport: JSON-RPC 2.0 over stdin/stdout, newline-delimited JSON (MCP stdio
transport, protocol revisions 2024-11-05 / 2025-03-26 / 2025-06-18). Zero
third-party dependencies, zero network calls, zero credentials.

Tools (all local, all bounded to the workspace the caller passes):
  - six_way_reconcile     : run the six-dimension check (writes only declared outputs)
  - render_dashboard      : render the self-contained HTML dashboard
  - verify_audit_chain    : verify the chained SHA-256 audit log offline
  - list_industry_profiles: list built-in industry profiles and their status
  - context_ledger        : layered extractive context compression within a budget
  - context_fold          : reversible layered context folding (fold/refold/unfold/search/status)
  - inspect_context       : context composition, pressure, duplicates, snapshots and trend
  - render_workbench      : build the offline single-file sidebar workbench
  - capability_catalog    : list / search / inspect / check / export bundled capabilities
  - security_audit        : offline network-security baseline + masked workspace PII/secret scan
  - t0_ledger             : T0 clearing + T0 settlement + six Token-named data-insight ledgers, four six-ledger stats groups and other-ledger tie-out
  - variance_attribution  : variance root-cause attribution + bounded linear trend forecast on daily series
  - release_readiness     : local release-readiness audit and compliance evidence pack (Markdown/JSON/optional ZIP)

Feature profile (v8.5.3): tools/list and tools/call follow modules/feature_gate.py
(manifest modules/features.json; default preset full = all thirteen tools).
ALLWAYS_FEATURES_PROFILE selects a preset or profile file; a workspace
.allways_features.json overrides per call; disabled tools are omitted / rejected.

The server spawns only the bundled scripts in this plugin with a fixed argv
list (no shell). Logs go to stderr; stdout carries JSON-RPC frames only.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

SERVER_NAME = "six-way-reconcile"
DEFAULT_PROTOCOL = "2025-06-18"
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _manifest_version():
    try:
        with open(os.path.join(ROOT, ".codebuddy-plugin", "plugin.json"), encoding="utf-8") as f:
            return str(json.load(f).get("version", "0.0.0")).split("+")[0]
    except (OSError, ValueError):
        return "0.0.0"


SERVER_VERSION = _manifest_version()
SCRIPTS = os.path.join(ROOT, "skills", "six-way-reconcile-dashboard", "scripts")
PROFILES = os.path.join(ROOT, "profiles", "industries.json")
INDUSTRY_KEY = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
TIMEOUT_S = 600

FEATURE_GATE_FILE = os.path.join(ROOT, "modules", "feature_gate.py")
FEATURES_FILE = os.path.join(ROOT, "modules", "features.json")
_GATE_CACHE = {}


def _feature_gate():
    """Load the bundled feature gate (modules/feature_gate.py) once; None if unavailable."""
    if "mod" not in _GATE_CACHE:
        mod = None
        if os.path.isfile(FEATURE_GATE_FILE) and os.path.isfile(FEATURES_FILE):
            try:
                spec = importlib.util.spec_from_file_location("_allways_feature_gate", FEATURE_GATE_FILE)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
            except Exception as exc:  # never take the server down for an optional gate
                _log("feature gate unavailable:", type(exc).__name__, str(exc))
                mod = None
        _GATE_CACHE["mod"] = mod
    return _GATE_CACHE["mod"]


def _allowed_tools(workspace=None):
    """Tool names enabled by the active feature profile; None means no filtering.

    Resolution lives in modules/feature_gate.py (ALLWAYS_FEATURES_PROFILE,
    ALLWAYS_FEATURES_WORKSPACE, the per-call workspace .allways_features.json and
    the manifest default preset). An unavailable gate or an invalid profile keeps
    the full surface and logs one stderr warning instead of failing a call.
    """
    gate = _feature_gate()
    if gate is None:
        return None
    try:
        resolved, _manifest = gate.effective_features(workspace=workspace)
    except Exception as exc:
        _log("feature profile rejected, keeping the full tool surface:", type(exc).__name__, str(exc))
        return None
    return set(resolved.get("mcpTools", []))


WRITE_ANNOTATIONS = {
    "readOnlyHint": False,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}
READ_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}

TOOLS = [
    {
        "name": "six_way_reconcile",
        "title": "Six-way reconciliation check",
        "description": (
            "Run a local, six-dimension reconciliation on a workspace directory "
            "(connection, entity index, asset integrity, reports, scope layers, "
            "ownership & compliance). Writes only the declared report/audit/variance "
            "outputs inside the workspace; never modifies source files; no network. "
            "Supports composite entity keys, evidence gating (missing evidence is WARN, "
            "never a fabricated PASS), reverse index ghost checks, XLSX ledgers, and "
            "declarative amount/date-limit rules (rules=workspace-relative JSON). "
            "Pass save_baseline=true to snapshot this run, compare_baseline=true to "
            "report drift; redact=true masks all entity keys in outputs; sample=true "
            "marks outputs as sample data. Returns exit code, verdict counts, detected "
            "industry and the per-dimension table."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute path of the workspace directory to reconcile."},
                "industry": {"type": "string", "default": "auto",
                             "description": "Industry profile key, 'universal', or 'auto' (default)."},
                "deep": {"type": "boolean", "default": False,
                         "description": "Also compute and compare SHA-256 digests (slower)."},
                "strict": {"type": "boolean", "default": False,
                           "description": "Treat WARN as a non-zero exit (CI gate)."},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "format": {"type": "string", "enum": ["md", "csv", "json"], "default": "md"},
                "save_baseline": {"type": "boolean", "default": False},
                "compare_baseline": {"type": "boolean", "default": False},
                "no_audit": {"type": "boolean", "default": False},
                "redact": {"type": "boolean", "default": False,
                           "description": "Mask all entity keys (hash-prefix tokens) in every report output."},
                "sample": {"type": "boolean", "default": False,
                           "description": "Mark all outputs as sample data (not a production reconciliation)."},
                "rules": {"type": "string",
                          "description": "Workspace-relative JSON file of declarative amount / date-limit reconciliation rules."}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Six-way reconciliation check"),
    },
    {
        "name": "render_dashboard",
        "title": "Render HTML reconcile board",
        "description": (
            "Render a self-contained HTML dashboard from the latest reconciliation "
            "summary in the workspace (no external fonts, scripts or CDN). Requires "
            "six_way_reconcile to have run first. Writes only 六相符_看板.html."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute path of the workspace directory."},
                "locale": {"type": "string", "enum": ["zh", "en", "bilingual"], "default": "en"},
                "output": {"type": "string", "description": "Output HTML filename inside the workspace.",
                           "default": "六相符_看板.html"}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Render HTML reconcile board"),
    },
    {
        "name": "verify_audit_chain",
        "title": "Verify audit hash chain",
        "description": (
            "Verify offline that the chained SHA-256 audit log "
            "(六相符_审计日志.jsonl) is intact and ordered. Strictly read-only. "
            "Returns intact=true/false plus the verifier message."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute path of the workspace directory."}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(READ_ANNOTATIONS, title="Verify audit hash chain"),
    },
    {
        "name": "list_industry_profiles",
        "title": "List industry profiles",
        "description": (
            "List the built-in cross-industry profiles with their entity key fields, "
            "aliases and maturity status on the four-level ladder: 'verified' (real "
            "reconciled evidence, currently music only), 'tested' (fixture-tested, not "
            "proof of production use), 'configured' (untested) or 'framework' for the "
            "universal fallback. Read-only."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": dict(READ_ANNOTATIONS, title="List industry profiles"),
    },
    {
        "name": "context_ledger",
        "title": "Layered context ledger",
        "description": (
            "Compress long notes/transcripts (files or directories inside the workspace) "
            "into a layered digest (L3 digest / L1 facts / L2 narrative) that fits a token "
            "budget. Extractive only: every kept line keeps [source:line] provenance, "
            "sources are never modified, no model or network. Supports focus terms and "
            "merging a prior ledger to carry facts forward. Writes only the named outputs."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute workspace directory."},
                "inputs": {"type": "array", "items": {"type": "string"},
                           "description": "Workspace-relative input files or directories; defaults to the whole workspace."},
                "budget": {"type": "integer", "minimum": 60, "default": 100000},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "focus": {"type": "string", "description": "Comma/space separated terms that boost matching sentences."},
                "merge": {"type": "string", "description": "Plain filename of a prior ledger JSON inside the workspace to carry forward."},
                "output": {"type": "string", "description": "Plain filename base inside the workspace.", "default": "上下文账本"}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Layered context ledger"),
    },
    {
        "name": "context_fold",
        "title": "Reversible layered context folding",
        "description": (
            "Fold workspace text files into extractive digest blocks while keeping the "
            "exact chunk text in a content-addressed store under <workspace>/.allways_ctx; "
            "refold blocks into higher levels (LSM-style), unfold any block with SHA-256 "
            "verification (exit 3 on tampered blobs), search folded digests plus optional "
            "visible files, or report window usage and integrity. Actions: fold, refold, "
            "unfold, search, status. Local only: it does not proxy model traffic, inject "
            "tools into a host conversation or edit client configuration."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute workspace directory."},
                "action": {"type": "string", "enum": ["fold", "refold", "unfold", "search", "status"], "default": "status"},
                "inputs": {"type": "array", "items": {"type": "string"},
                           "description": "Workspace-relative files or directories for action=fold."},
                "blocks": {"type": "array", "items": {"type": "string"},
                           "description": "Block ids (f<n>-<8 hex>) for refold (2+) or unfold (exactly 1)."},
                "query": {"type": "string", "description": "Search terms for action=search."},
                "visible": {"type": "array", "items": {"type": "string"},
                            "description": "Optional workspace-relative visible files/dirs to search too."},
                "focus": {"type": "string", "description": "Comma/space separated focus terms for action=fold."},
                "window": {"type": "integer", "minimum": 100},
                "target": {"type": "number", "minimum": 0.05, "maximum": 0.95},
                "output": {"type": "string", "description": "Plain filename inside the workspace for restore output."},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Reversible layered context folding"),
    },
    {
        "name": "inspect_context",
        "title": "Inspect context composition",
        "description": (
            "Report what the workspace context is made of: estimated tokens and share by "
            "category, largest contributors, budget pressure, duplicate text groups and "
            "reclaimable tokens, latest reconciliation verdict and audit actors, plus "
            "snapshot evolution with compare=true, plus an opt-in tracked history trend "
            "(track=true appends a compact record under .allways_ctx/ctx_history.json, "
            "trend=true includes records). Writes only _ctx_snapshot.json when "
            "save_snapshot=true and the history file when track=true."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute workspace directory."},
                "paths": {"type": "array", "items": {"type": "string"},
                          "description": "Optional workspace-relative sub-paths to inspect."},
                "budget": {"type": "integer", "minimum": 1},
                "preset": {"type": "string", "enum": ["32k", "128k", "200k", "1m"]},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "save_snapshot": {"type": "boolean", "default": False},
                "compare": {"type": "boolean", "default": False},
                "track": {"type": "boolean", "default": False},
                "trend": {"type": "boolean", "default": False}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Inspect context composition"),
    },
    {
        "name": "render_workbench",
        "title": "Build offline sidebar workbench",
        "description": (
            "Build a self-contained offline workbench HTML inside the workspace: overview, "
            "file search and text previews, reconciliation rows, audit log, read-only Git "
            "panel, registered third-party tabs and context snapshot panel. No network "
            "resources and no terminal. Writes only the named HTML file."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute workspace directory."},
                "output": {"type": "string", "description": "Plain HTML filename inside the workspace.", "default": "工作台侧栏.html"},
                "locale": {"type": "string", "enum": ["zh", "en"], "default": "en"},
                "max_files": {"type": "integer", "minimum": 50, "maximum": 5000, "default": 2000},
                "embed_limit": {"type": "integer", "minimum": 1024, "maximum": 200000, "default": 16384}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Build offline sidebar workbench"),
    },
    {
        "name": "security_audit",
        "title": "Network-security & data-leak posture audit",
        "description": (
            "Offline security hygiene audit: AST-scans the bundled runtime scripts for "
            "network client imports, dynamic code execution and non-allowlisted subprocess "
            "use, then scans text files in the workspace for private keys, cloud/API tokens, "
            "JWTs, password assignments, ID numbers, bank cards, mobile numbers and e-mails. "
            "Every hit is returned masked (type, file, line, length placeholder) — raw values "
            "are never emitted. Returns a risk level (high/medium/low) and recommendations "
            "mapped to PRC cybersecurity/data/PII laws plus common overseas expectations. "
            "This is a hygiene checklist, not a penetration test or compliance certificate. "
            "Pass report=true to also write 六相符_网络安全体检.md into the workspace."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute workspace directory to scan."},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "report": {"type": "boolean", "default": False,
                           "description": "Also write 六相符_网络安全体检.md in the workspace."},
                "max_files": {"type": "integer", "minimum": 50, "maximum": 1000, "default": 200}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Network-security & data-leak posture audit"),
    },
    {
        "name": "t0_ledger",
        "title": "T0 clearing, settlement & six Token-named data-insight ledgers",
        "description": (
            "Upgrade the bank doctrine 'daily clearing, monthly settlement, six-way tie-out' to T0, "
            "naming every ledger after mainstream LLM / Token statistics (DeepSeek, OpenAI, Anthropic, "
            "Gemini usage fields; Billion Context / DSH context / Better Sidebar / DSH market stats panels): "
            "T0 Clear (idempotent event clearing keyed by event_id, duplicate blocking, same-day "
            "reversals, deterministic T0C batch id), T0 Settle (same-day settlement tie-out per account "
            "or clearing batch, hash-chained T0V vouchers, late-settlement flags) and the six T0 "
            "data-insight ledgers — Token Consumption (token_consumption), Token Breakdown (token_breakdown), "
            "Cost Settlement (cost_settlement), Quota Position (quota_position), Call Voucher (call_voucher), "
            "Unattributed Variance (unattributed_variance). Other data ledgers declared in t0_ledgers.json "
            "may be grouped into four six-ledger families: token_mix (input/output/tool tokens, cache "
            "read/write, unattributed), latency (model wait/thinking/output, tool args/exec, other "
            "overhead), invocation (sessions, turns, model/tool calls, skill loads, command runs) and "
            "cost (input/output/cache-read/cache-write/tool cost, cost variance). Reads CSV/XLSX/JSONL "
            "inputs in the workspace, writes only declared T0清结_* outputs and appends one chained audit "
            "event; no network, no money movement. Missing settlement/balance/other-ledger evidence or an "
            "unfilled group slot yields WARN, never a fabricated PASS. init_sample=true writes a "
            "deterministic sample dataset first (pass sample=true to mark it)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute path of the workspace directory."},
                "events": {"type": "string", "description": "Workspace-relative events file (default: auto-discover t0_events.*)."},
                "settlements": {"type": "string", "description": "Workspace-relative settlement file (default: auto-discover t0_settlements.*)."},
                "balances": {"type": "string", "description": "Workspace-relative balance file (default: auto-discover t0_balance*.*)."},
                "ledgers": {"type": "string", "description": "Workspace-relative other-ledger config JSON (default: auto-discover t0_ledgers.json)."},
                "explanations": {"type": "string", "description": "Workspace-relative explanations CSV/JSON mapping variance key to reason."},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "redact": {"type": "boolean", "default": False,
                           "description": "Mask accounts, business ids and settlement ids (hash tokens)."},
                "sample": {"type": "boolean", "default": False,
                           "description": "Mark outputs as sample data (workflow validation, not a certificate)."},
                "strict": {"type": "boolean", "default": False,
                           "description": "Treat WARN as a non-zero exit (CI gate)."},
                "init_sample": {"type": "boolean", "default": False,
                                "description": "Write deterministic T0 sample inputs that are missing, then reconcile."},
                "no_audit": {"type": "boolean", "default": False,
                             "description": "Do not append an event to the chained audit log."}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="T0 clearing, settlement & six Token-named data-insight ledgers"),
    },
    {
        "name": "variance_attribution",
        "title": "Variance root-cause attribution & bounded forecast",
        "description": (
            "Attribute reconciliation variances to deterministic root causes and forecast the daily "
            "variance series. Reads workspace variance CSVs (six-way amount/date-limit differences and "
            "T0 other-ledger differences), an optional T0 summary JSON for blocked-duplicate context and "
            "explanations, and an optional daily series CSV (date,variance). Taxonomy: duplicate_entry, "
            "missing_on_right, missing_on_left, timing_or_deadline, rounding, unit_scale, "
            "billing_classification, data_quality, rule_error, plus explicitly unattributed residuals "
            "(amount_mismatch / unclassified). Forecast is ordinary-least-squares linear trend with MAE / "
            "RMSE / MAPE, residual std, one-step holdout error and a 90% prediction interval; fewer than "
            "3 observations yields forecast.available=false (never fabricated). Writes <out>.md and "
            "<out>.json inside the workspace only; no network. Heuristics explain structure, they are not "
            "proof of fraud, and residuals need human review."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute path of the workspace directory."},
                "variance": {"type": "string", "description": "Workspace-relative variance CSV (default: auto-discover 六相符_金额勾稽差异.csv / T0清结_其他账本差异.csv)."},
                "t0": {"type": "string", "description": "Workspace-relative T0 summary JSON (default: auto-discover T0清结_六本账.json)."},
                "series": {"type": "string", "description": "Workspace-relative daily series CSV with date,variance columns (default: auto-discover)."},
                "out": {"type": "string", "description": "Output prefix, plain filename without extension (default: 六相符_差异归因与预测)."},
                "horizon": {"type": "integer", "minimum": 1, "maximum": 12, "default": 3,
                            "description": "Forecast days ahead (1-12, default 3)."},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "init_sample": {"type": "boolean", "default": False,
                                "description": "Write deterministic sample variance/series inputs if missing, then analyze."},
                "sample": {"type": "boolean", "default": False,
                           "description": "Mark outputs as sample data (workflow validation, not a certificate)."},
                "strict": {"type": "boolean", "default": False,
                           "description": "Exit 1 when unattributed residuals remain."}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Variance root-cause attribution & bounded forecast"),
    },
    {
        "name": "release_readiness",
        "title": "Release-readiness audit & compliance evidence pack",
        "description": (
            "Run a local, deterministic release-readiness audit of the bundled plugin package and write a "
            "compliance evidence pack into the workspace: verdict ready / conditional / blocked, score "
            "0-100, grade and per-check details. Checks: manifest, dual-edition consistency, catalog "
            "integrity, MCP tool contract (tool count, handlers, openWorldHint=false), documentation & "
            "MIT license, offline source baseline, checksum verification and test evidence when supplied, "
            "package hygiene. Missing checksum/test evidence yields WARN, never a fabricated PASS. Writes "
            "<out>.md and <out>.json (and <out>.zip with zip=true) inside the workspace; no network. This "
            "is a self-assessment evidence pack, not a certification, legal opinion or marketplace approval."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace": {"type": "string", "description": "Absolute path of the workspace directory that receives the evidence pack."},
                "out": {"type": "string", "description": "Output prefix, plain filename without extension (default by locale: 发行就绪度与合规证据包 / Release_Readiness_Evidence_Pack)."},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"},
                "checksums": {"type": "string", "description": "Workspace-relative sha256sum-style checksums file to verify."},
                "tests": {"type": "string", "description": "Workspace-relative test evidence file (JSON total/passed or unittest output text)."},
                "zip": {"type": "boolean", "default": False,
                        "description": "Also write a deterministic evidence ZIP (pack + indexed evidence copies)."}
            },
            "required": ["workspace"],
            "additionalProperties": False
        },
        "annotations": dict(WRITE_ANNOTATIONS, title="Release-readiness audit & compliance evidence pack"),
    },
    {
        "name": "capability_catalog",
        "title": "Browse bundled capability catalog",
        "description": (
            "Read-only browse, search, inspect, integrity-check and export the bundled "
            "capability catalog (16 entries; Domestic export omits MCP entries). Listing "
            "bundled local capabilities only: downloads nothing, contacts no registry."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "search", "info", "check", "export"], "default": "list"},
                "query": {"type": "string", "description": "Search terms for action=search."},
                "id": {"type": "string", "description": "Capability id for action=info."},
                "tag": {"type": "string"},
                "kind": {"type": "string"},
                "surface": {"type": "string", "enum": ["cli", "mcp"]},
                "edition": {"type": "string", "enum": ["cn", "global"], "default": "global"},
                "locale": {"type": "string", "enum": ["en", "zh"], "default": "en"}
            },
            "additionalProperties": False
        },
        "annotations": dict(READ_ANNOTATIONS, title="Browse bundled capability catalog"),
    },
]

TOOL_NAMES = {t["name"] for t in TOOLS}
CATALOG_SCRIPT = os.path.join(ROOT, "modules", "catalog.py")
LEDGER_SCRIPT = os.path.join(ROOT, "modules", "ctx_ledger.py")
FOLD_SCRIPT = os.path.join(ROOT, "modules", "ctx_fold.py")
INSPECT_SCRIPT = os.path.join(ROOT, "modules", "ctx_inspect.py")
WORKBENCH_SCRIPT = os.path.join(ROOT, "modules", "workbench.py")
NETSEC_SCRIPT = os.path.join(ROOT, "modules", "netsec_guard.py")
T0_SCRIPT = os.path.join(ROOT, "modules", "t0_ledger.py")
VARIANCE_SCRIPT = os.path.join(ROOT, "modules", "variance_attrib.py")
READINESS_SCRIPT = os.path.join(ROOT, "modules", "release_readiness.py")


def _log(*parts):
    print("[six-way-mcp]", *parts, file=sys.stderr)


def _workspace(args, key="workspace"):
    raw = args.get(key)
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("'workspace' is required and must be a non-empty absolute path")
    path = os.path.abspath(os.path.expanduser(raw.strip()))
    if not os.path.isdir(path):
        raise ValueError(f"workspace does not exist or is not a directory: {path}")
    return path


def _run(argv):
    """Run a bundled script with a fixed argv list (no shell), return (rc, text)."""
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT_S,
                          shell=False, cwd=ROOT)
    text = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, text.strip()


def _result(text, is_error=False):
    return {"content": [{"type": "text", "text": text}], "isError": bool(is_error)}


def _run_split(argv):
    """Like _run but keeps stdout and stderr separate; returns (rc, out, err)."""
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT_S,
                          shell=False, cwd=ROOT)
    return proc.returncode, proc.stdout or "", proc.stderr or ""


def _plain_name(value, what="output"):
    if not isinstance(value, str) or not value.strip() or os.path.basename(value) != value or value in (".", ".."):
        raise ValueError(f"'{what}' must be a plain filename inside the workspace")
    return value.strip()


def _inside(ws, rel, must_exist=True):
    if not isinstance(rel, str) or not rel.strip() or "\x00" in rel:
        raise ValueError("path must be a non-empty workspace-relative string")
    full = os.path.abspath(os.path.join(ws, rel))
    try:
        inside = os.path.commonpath([ws, full]) == ws
    except ValueError:
        inside = False
    if not inside:
        raise ValueError(f"path escapes the workspace: {rel}")
    if must_exist and not os.path.exists(full):
        raise ValueError(f"path not found inside workspace: {rel}")
    return full


def tool_context_ledger(args):
    ws = _workspace(args)
    raw_inputs = args.get("inputs")
    if raw_inputs is None:
        raw_inputs = ["."]
    if not isinstance(raw_inputs, list) or not raw_inputs:
        raise ValueError("'inputs' must be a non-empty array of workspace-relative paths")
    paths = [_inside(ws, r) for r in raw_inputs]
    budget = args.get("budget", 100000)
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 60:
        raise ValueError("'budget' must be an integer >= 60")
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    output = _plain_name(args.get("output", "上下文账本"))
    focus = args.get("focus")
    if focus is not None and (not isinstance(focus, str) or len(focus) > 300):
        raise ValueError("'focus' must be a string of at most 300 characters")
    merge = args.get("merge")
    cmd = [sys.executable, LEDGER_SCRIPT] + paths + [
        "--budget", str(budget), "--locale", locale, "--out", os.path.join(ws, output)]
    if focus:
        cmd += ["--focus", focus]
    if merge is not None:
        mpath = _inside(ws, _plain_name(merge, "merge"))
        if not os.path.isfile(mpath):
            raise ValueError("'merge' must name an existing ledger JSON inside the workspace")
        cmd += ["--merge", mpath]
    rc, text = _run(cmd)
    led = {}
    out_json = os.path.join(ws, output + ".json")
    if os.path.isfile(out_json):
        try:
            with open(out_json, encoding="utf-8") as f:
                data = json.load(f)
            led = {"output_json": output + ".json", "output_md": output + ".md",
                   "budget": data.get("budget"), "est_tokens_in": data.get("est_tokens_in"),
                   "est_tokens_out": data.get("est_tokens_out"),
                   "compression_ratio": data.get("compression_ratio"),
                   "facts": len((data.get("layers") or {}).get("facts", [])),
                   "narrative": len((data.get("layers") or {}).get("narrative", [])),
                   "duplicates": (data.get("dropped") or {}).get("duplicates", 0),
                   "merged": data.get("merged")}
        except ValueError:
            led = {}
    structured = {"exit_code": rc}
    structured.update(led)
    return {"content": [{"type": "text", "text": text + "\n\nexit_code=" + str(rc)}],
            "structuredContent": structured, "isError": rc == 2}


def tool_inspect_context(args):
    ws = _workspace(args)
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    cmd = [sys.executable, INSPECT_SCRIPT, ws, "--format", "json", "--locale", locale]
    raw_paths = args.get("paths")
    if raw_paths is not None:
        if not isinstance(raw_paths, list) or not raw_paths:
            raise ValueError("'paths' must be a non-empty array of workspace-relative paths")
        cmd += ["--paths"] + [_inside(ws, r) for r in raw_paths]
    budget = args.get("budget")
    if budget is not None:
        if isinstance(budget, bool) or not isinstance(budget, int) or budget < 1:
            raise ValueError("'budget' must be a positive integer")
        cmd += ["--budget", str(budget)]
    preset = args.get("preset")
    if preset is not None:
        if preset not in ("32k", "128k", "200k", "1m"):
            raise ValueError("'preset' must be 32k, 128k, 200k or 1m")
        cmd += ["--preset", preset]
    if args.get("save_snapshot"):
        cmd.append("--save-snapshot")
    if args.get("compare"):
        cmd.append("--compare")
    for flag, name in (("--track", "track"), ("--trend", "trend")):
        if name in args and not isinstance(args[name], bool):
            raise ValueError(f"'{name}' must be a boolean")
        if args.get(name):
            cmd.append(flag)
    rc, out, err = _run_split(cmd)
    if rc != 0:
        return {"content": [{"type": "text", "text": (err or out).strip()}], "isError": True,
                "structuredContent": {"exit_code": rc}}
    try:
        report = json.loads(out)
    except ValueError:
        return {"content": [{"type": "text", "text": "inspector returned unreadable output"}],
                "isError": True, "structuredContent": {"exit_code": rc}}
    keep = ("schema", "plugin_version", "workspace", "budget", "total", "categories",
            "topFiles", "duplicates", "verdict", "audit", "drift", "history", "trend")
    trimmed = {k: report[k] for k in keep if k in report}
    t = report.get("total", {})
    headline = (f"CTX-INSPECT files={t.get('files')} tokens={t.get('est_tokens')} "
                f"budget={report.get('budget')} pressure={t.get('pressure')} "
                f"duplicates={report.get('duplicates', {}).get('groupsCount', 0)}")
    return {"content": [{"type": "text", "text": headline}],
            "structuredContent": dict(trimmed, exit_code=rc), "isError": False}


BLOCK_ID_RE = re.compile(r"^f[0-9]+-[0-9a-f]{8}$")


def _block_ids(args):
    raw = args.get("blocks")
    if not isinstance(raw, list) or not raw or len(raw) > 64:
        raise ValueError("'blocks' must be a non-empty array (at most 64 block ids)")
    out = []
    for bid in raw:
        if not isinstance(bid, str) or not BLOCK_ID_RE.match(bid):
            raise ValueError("block ids must look like f1-1a2b3c4d")
        out.append(bid)
    return out


def tool_context_fold(args):
    ws = _workspace(args)
    action = args.get("action", "status")
    if action not in ("fold", "refold", "unfold", "search", "status"):
        raise ValueError("'action' must be fold, refold, unfold, search or status")
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    cmd = [sys.executable, FOLD_SCRIPT, action, ws, "--locale", locale, "--json"]
    window = args.get("window")
    if window is not None:
        if isinstance(window, bool) or not isinstance(window, int) or window < 100:
            raise ValueError("'window' must be an integer >= 100")
        cmd += ["--window", str(window)]
    if action == "fold":
        inputs = args.get("inputs")
        if not isinstance(inputs, list) or not inputs:
            raise ValueError("'inputs' must be a non-empty array of workspace-relative paths for action=fold")
        cmd += [_inside(ws, p) for p in inputs]
        focus = args.get("focus")
        if focus is not None:
            if not isinstance(focus, str) or len(focus) > 300:
                raise ValueError("'focus' must be a string of at most 300 characters")
            if focus.strip():
                cmd += ["--focus", focus]
        target = args.get("target")
        if target is not None:
            if isinstance(target, bool) or not isinstance(target, (int, float)) or not (0.05 <= target <= 0.95):
                raise ValueError("'target' must be a number between 0.05 and 0.95")
            cmd += ["--target", str(float(target))]
    elif action == "refold":
        ids = _block_ids(args)
        if len(ids) < 2:
            raise ValueError("action=refold needs at least two block ids")
        cmd += ids
        target = args.get("target")
        if target is not None:
            if isinstance(target, bool) or not isinstance(target, (int, float)) or not (0.05 <= target <= 0.95):
                raise ValueError("'target' must be a number between 0.05 and 0.95")
            cmd += ["--target", str(float(target))]
    elif action == "unfold":
        ids = _block_ids(args)
        if len(ids) != 1:
            raise ValueError("action=unfold needs exactly one block id in 'blocks'")
        cmd.append(ids[0])
        if args.get("output") is not None:
            out_name = _plain_name(args["output"], "output")
            cmd += ["--out", out_name]
    elif action == "search":
        query = args.get("query")
        if not isinstance(query, str) or not query.strip() or len(query) > 200:
            raise ValueError("'query' must be a non-empty string of at most 200 characters")
        cmd.append(query.strip())
        visible = args.get("visible")
        if visible is not None:
            if not isinstance(visible, list) or not visible:
                raise ValueError("'visible' must be a non-empty array of workspace-relative paths")
            cmd += ["--visible"] + [_inside(ws, p) for p in visible]
    rc, out, err = _run_split(cmd)
    try:
        data = json.loads(out) if out.strip() else {}
    except ValueError:
        return {"content": [{"type": "text", "text": (err or out or "fold returned unreadable output").strip()}],
                "isError": True, "structuredContent": {"exit_code": rc}}
    if not isinstance(data, dict):
        data = {}
    if data.get("error"):
        structured = dict(data)
        structured["exit_code"] = rc or 2
        return {"content": [{"type": "text", "text": f"CTX-FOLD {action} error: {data['error']}"}],
                "structuredContent": structured, "isError": True}
    if action == "fold":
        t = data.get("totals", {})
        text = (f"CTX-FOLD fold blocks={len(data.get('folded', []))} skipped={data.get('skipped')} "
                f"saved={t.get('savingsPct')}% pressure={data.get('windowUsage', {}).get('pressure')}")
    elif action == "status":
        ig = data.get("integrity", {})
        text = (f"CTX-FOLD status blocks={data.get('totals', {}).get('blocks')} "
                f"visible={data.get('totals', {}).get('digestTokens')} "
                f"pressure={data.get('windowUsage', {}).get('pressure')} "
                f"integrity={'ok' if ig.get('ok') else 'broken'}")
    elif action == "unfold":
        text = (f"CTX-FOLD unfold id={data.get('id')} level={data.get('level')} "
                f"verified={data.get('verified')} bytes={data.get('bytes')}")
    elif action == "refold":
        b = data.get("block", {})
        text = f"CTX-FOLD refold block={b.get('id')} level={b.get('level')} skipped={data.get('skipped')}"
    else:
        text = (f"CTX-FOLD search hits={data.get('total')} "
                f"fold={data.get('byWhere', {}).get('fold')} visible={data.get('byWhere', {}).get('visible')}")
    structured = dict(data)
    structured["exit_code"] = rc
    if rc != 0 and err.strip():
        text += "\n" + err.strip()
    return {"content": [{"type": "text", "text": text}], "structuredContent": structured, "isError": rc != 0}


def tool_render_workbench(args):
    ws = _workspace(args)
    output = _plain_name(args.get("output", "工作台侧栏.html"))
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    max_files = args.get("max_files", 2000)
    embed_limit = args.get("embed_limit", 16384)
    if isinstance(max_files, bool) or not isinstance(max_files, int) or not (50 <= max_files <= 5000):
        raise ValueError("'max_files' must be an integer between 50 and 5000")
    if isinstance(embed_limit, bool) or not isinstance(embed_limit, int) or not (1024 <= embed_limit <= 200000):
        raise ValueError("'embed_limit' must be an integer between 1024 and 200000")
    rc, text = _run([sys.executable, WORKBENCH_SCRIPT, ws, "--out", output, "--locale", locale,
                     "--max-files", str(max_files), "--embed-limit", str(embed_limit)])
    out_path = os.path.join(ws, output)
    structured = {"exit_code": rc, "output": output}
    if os.path.isfile(out_path):
        structured["html_bytes"] = os.path.getsize(out_path)
    return {"content": [{"type": "text", "text": text + "\n\nexit_code=" + str(rc)}],
            "structuredContent": structured, "isError": rc != 0}


def tool_capability_catalog(args):
    action = args.get("action", "list")
    if action not in ("list", "search", "info", "check", "export"):
        raise ValueError("'action' must be list, search, info, check or export")
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    cmd = [sys.executable, CATALOG_SCRIPT, "--locale", locale]
    if action == "list":
        cmd.append("list")
        if args.get("tag") is not None:
            if not isinstance(args["tag"], str) or not args["tag"].strip():
                raise ValueError("'tag' must be a non-empty string")
            cmd += ["--tag", args["tag"].strip()]
        if args.get("kind") is not None:
            if not isinstance(args["kind"], str) or not args["kind"].strip():
                raise ValueError("'kind' must be a non-empty string")
            cmd += ["--kind", args["kind"].strip()]
        if args.get("surface") is not None:
            if args["surface"] not in ("cli", "mcp"):
                raise ValueError("'surface' must be 'cli' or 'mcp'")
            cmd += ["--surface", args["surface"]]
        cmd.append("--json")
    elif action == "search":
        query = args.get("query")
        if not isinstance(query, str) or not query.strip():
            raise ValueError("'query' is required for action=search")
        cmd += ["search"] + query.split()[:8] + ["--json"]
    elif action == "info":
        cid = args.get("id")
        if not isinstance(cid, str) or not re.match(r"^[a-z0-9][a-z0-9-]{0,40}$", cid):
            raise ValueError("'id' is required for action=info")
        cmd += ["info", cid]
    elif action == "check":
        cmd.append("check")
    else:
        edition = args.get("edition", "global")
        if edition not in ("cn", "global"):
            raise ValueError("'edition' must be 'cn' or 'global'")
        cmd += ["export", "--edition", edition]
    rc, out, err = _run_split(cmd)
    text = (out + err).strip()
    structured = {"action": action, "exit_code": rc}
    if action in ("list", "search", "info", "export") and rc == 0:
        try:
            structured["data"] = json.loads(out)
        except ValueError:
            structured["data"] = None
    elif action == "check":
        structured["ok"] = rc == 0
    return {"content": [{"type": "text", "text": text or "exit_code=" + str(rc)}],
            "structuredContent": structured, "isError": rc != 0}


def tool_six_way_reconcile(args):
    ws = _workspace(args)
    cmd = [sys.executable, os.path.join(SCRIPTS, "six_check.py"), ws]
    industry = args.get("industry", "auto")
    if industry != "auto":
        if not isinstance(industry, str) or (industry != "universal" and not INDUSTRY_KEY.match(industry)):
            raise ValueError("'industry' must be 'auto', 'universal' or a lowercase profile key")
        cmd += ["--industry", industry]
    for flag, name in (("--deep", "deep"), ("--strict", "strict"),
                       ("--save-baseline", "save_baseline"),
                       ("--compare-baseline", "compare_baseline"),
                       ("--no-audit", "no_audit"),
                       ("--redact", "redact"), ("--sample", "sample")):
        if args.get(name):
            cmd.append(flag)
    if args.get("rules") is not None:
        rules = args.get("rules")
        if (not isinstance(rules, str) or not rules.strip() or rules.startswith("/")
                or ".." in rules.replace("\\", "/").split("/") or os.path.isabs(rules)):
            raise ValueError("'rules' must be a workspace-relative file path")
        cmd += ["--rules", rules]
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    cmd += ["--locale", locale]
    fmt = args.get("format", "md")
    if fmt not in ("md", "csv", "json"):
        raise ValueError("'format' must be 'md', 'csv' or 'json'")
    cmd += ["--format", fmt]

    rc, text = _run(cmd)
    summary = {}
    summary_p = os.path.join(ws, "_six_check_summary.json")
    if os.path.isfile(summary_p):
        try:
            with open(summary_p, encoding="utf-8") as f:
                data = json.load(f)
            summary = {k: data.get(k) for k in (
                "plugin_version", "industry", "industry_status", "summary",
                "pass", "warn", "fail", "elapsed", "baseline", "rows",
                "detection", "redacted", "sample", "rules_file", "reconciliation",
                "evidence", "security", "security_report")}
        except ValueError:
            summary = {}
    body = text + "\n\nexit_code=" + str(rc)
    structured = {"exit_code": rc}
    structured.update(summary)
    return {
        "content": [{"type": "text", "text": body}],
        "structuredContent": structured,
        "isError": rc == 2,
    }


def tool_render_dashboard(args):
    ws = _workspace(args)
    locale = args.get("locale", "en")
    if locale not in ("zh", "en", "bilingual"):
        raise ValueError("'locale' must be 'zh', 'en' or 'bilingual'")
    output = args.get("output", "六相符_看板.html")
    if not isinstance(output, str) or not output.strip() or os.path.basename(output) != output:
        raise ValueError("'output' must be a plain filename inside the workspace")
    rc, text = _run([sys.executable, os.path.join(SCRIPTS, "render_dashboard.py"), ws,
                     "--locale", locale, "--output", output])
    return {"content": [{"type": "text", "text": text + "\nexit_code=" + str(rc)}],
            "isError": rc != 0}


def tool_verify_audit_chain(args):
    ws = _workspace(args)
    rc, text = _run([sys.executable, os.path.join(SCRIPTS, "verify_audit.py"), ws])
    return {"content": [{"type": "text", "text": text}],
            "structuredContent": {"intact": rc == 0, "exit_code": rc},
            "isError": False}


def tool_list_industry_profiles(_args):
    with open(PROFILES, encoding="utf-8") as f:
        data = json.load(f)
    unis = data.get("universal", {})
    out = {
        "framework": {
            "key": "universal", "label": unis.get("label"), "status": unis.get("status", "framework"),
            "entityKey": unis.get("entityKey"),
        },
        "industries": [
            {"key": k, "label": v.get("label"), "labelEn": v.get("labelEn"),
             "status": v.get("status", "configured"), "entityKey": v.get("entityKey"),
             "entityKeyFields": v.get("entityKeyFields", []),
             "entityKeyNames": v.get("entityKeyNames", [])}
            for k, v in data.get("industries", {}).items()
        ],
        "statusLadder": ["configured", "tested", "verified"],
        "honestLabelRule": "Only 'verified' profiles have real reconciled evidence (music today); "
                           "'tested' means fixture-tested only and must not be reported as production-verified; "
                           "'configured' profiles are untested and must never be reported as verified.",
    }
    return {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
            "structuredContent": out, "isError": False}


def tool_security_audit(args):
    ws = _workspace(args)
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    max_files = args.get("max_files", 200)
    if (not isinstance(max_files, int) or isinstance(max_files, bool)
            or max_files < 50 or max_files > 1000):
        raise ValueError("'max_files' must be an integer between 50 and 1000")
    cmd = [sys.executable, NETSEC_SCRIPT, ws, "--json", "--locale", locale,
           "--max-files", str(max_files)]
    if args.get("report"):
        cmd += ["--report", "六相符_网络安全体检.md"]
    rc, text = _run(cmd)
    data = {}
    if text.strip().startswith("{"):
        try:
            data = json.loads(text)
        except ValueError:
            data = {}
    structured = {"exit_code": rc, "risk_level": data.get("riskLevel"),
                  "report_file": data.get("reportFile")}
    if data:
        structured["result"] = data
    else:
        structured["error"] = text[:400]
    return {"content": [{"type": "text", "text": text or ("exit_code=" + str(rc))}],
            "structuredContent": structured, "isError": rc == 2}



def tool_t0_ledger(args):
    ws = _workspace(args)
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    cmd = [sys.executable, T0_SCRIPT, ws, "--json", "--locale", locale]
    for key in ("events", "settlements", "balances", "ledgers", "explanations"):
        if args.get(key) is not None:
            rel = args.get(key)
            if not isinstance(rel, str) or not rel.strip() or os.path.isabs(rel):
                raise ValueError(f"'{key}' must be a workspace-relative file path")
            full = _inside(ws, rel.strip(), must_exist=False)
            cmd += ["--" + key, os.path.relpath(full, ws).replace(os.sep, "/")]
    for arg, flag in (("redact", "--redact"), ("sample", "--sample"), ("strict", "--strict"),
                      ("no_audit", "--no-audit"), ("init_sample", "--init-sample")):
        if args.get(arg):
            cmd.append(flag)
    rc, text = _run(cmd)
    data = {}
    if text.lstrip().startswith("{"):
        try:
            data = json.loads(text[text.index("{"):])
        except ValueError:
            data = {}
    structured = {"exit_code": rc}
    if data:
        for k in ("verdict", "pass", "warn", "fail", "summary", "date", "ledgers", "t0",
                  "variances", "plugin_version", "sample", "redacted"):
            if k in data:
                structured[k] = data[k]
        data.pop("variances", None)
    else:
        structured["error"] = text[:400]
    body = (data.get("summary") if data else None) or text or ("exit_code=" + str(rc))
    if data:
        for l in data.get("ledgers", []):
            body += "\n%s %s" % (l.get("status"), l.get("name"))
        body += "\n\nexit_code=" + str(rc)
    return {"content": [{"type": "text", "text": body}],
            "structuredContent": structured, "isError": rc == 2}


def tool_variance_attribution(args):
    ws = _workspace(args)
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    horizon = args.get("horizon", 3)
    if isinstance(horizon, bool) or not isinstance(horizon, int) or not (1 <= horizon <= 12):
        raise ValueError("'horizon' must be an integer between 1 and 12")
    cmd = [sys.executable, VARIANCE_SCRIPT, ws, "--json", "--locale", locale,
           "--horizon", str(horizon)]
    if args.get("out") is not None:
        out = _plain_name(args.get("out"), "out")
        cmd += ["--out", out]
    else:
        out = "六相符_差异归因与预测"
    for key, flag in (("variance", "--variance"), ("t0", "--t0"), ("series", "--series")):
        if args.get(key) is not None:
            rel = args.get(key)
            if not isinstance(rel, str) or not rel.strip() or os.path.isabs(rel):
                raise ValueError(f"'{key}' must be a workspace-relative file path")
            full = _inside(ws, rel.strip(), must_exist=False)
            cmd += [flag, os.path.relpath(full, ws).replace(os.sep, "/")]
    for arg, flag in (("init_sample", "--init-sample"), ("sample", "--sample"), ("strict", "--strict")):
        if args.get(arg):
            cmd.append(flag)
    rc, stdout, stderr = _run_split(cmd)
    data = {}
    if stdout.lstrip().startswith("{"):
        try:
            data = json.loads(stdout)
        except ValueError:
            data = {}
    structured = {"exit_code": rc}
    if data:
        for k in ("verdict", "attribution", "forecast", "t0Context", "sources",
                  "boundary", "sample", "pluginVersion", "locale"):
            if k in data:
                structured[k] = data[k]
        a = data.get("attribution", {})
        f = data.get("forecast", {})
        _rate = a.get("attributionRate")
        _rate_txt = ("%s%%" % (_rate * 100)) if isinstance(_rate, (int, float)) else "N/A"
        body = ("variance_attribution %s | variances=%s attributed=%s unattributed=%s | rate=%s | forecast=%s" % (
            data.get("verdict"), a.get("totalVariances"), a.get("attributedCount"),
            a.get("unattributedCount"), _rate_txt,
            ("%s/%s" % (f.get("direction"), f.get("confidence"))) if f.get("available") else f.get("reason")))
        body += "\nwritten: %s.md, %s.json" % (out, out)
    else:
        structured["error"] = (stderr or stdout)[:400]
        body = (stdout + stderr).strip() or ("exit_code=" + str(rc))
    return {"content": [{"type": "text", "text": body}],
            "structuredContent": structured, "isError": rc == 2}


def tool_release_readiness(args):
    ws = _workspace(args)
    locale = args.get("locale", "en")
    if locale not in ("en", "zh"):
        raise ValueError("'locale' must be 'en' or 'zh'")
    prefix = args.get("out")
    if prefix is not None:
        prefix = _plain_name(prefix, "out")
    else:
        prefix = "Release_Readiness_Evidence_Pack" if locale == "en" else "发行就绪度与合规证据包"
    cmd = [sys.executable, READINESS_SCRIPT, ROOT, "--out-dir", ws, "--out", prefix,
           "--locale", locale, "--json"]
    for key, flag in (("checksums", "--checksums"), ("tests", "--tests")):
        if args.get(key) is not None:
            rel = args.get(key)
            if not isinstance(rel, str) or not rel.strip() or os.path.isabs(rel):
                raise ValueError(f"'{key}' must be a workspace-relative file path")
            full = _inside(ws, rel.strip(), must_exist=True)
            cmd += [flag, full]
    if args.get("zip"):
        cmd.append("--zip")
    rc, stdout, stderr = _run_split(cmd)
    data = {}
    if stdout.lstrip().startswith("{"):
        try:
            data = json.loads(stdout)
        except ValueError:
            data = {}
    structured = {"exit_code": rc}
    if data:
        for k in ("verdict", "score", "grade", "passed", "warn", "failed", "checkCount",
                  "toolCount", "capabilityCount", "missingEvidence", "checks", "boundary",
                  "version", "locale"):
            if k in data:
                structured[k] = data[k]
        outputs = [prefix + ".md", prefix + ".json"]
        if args.get("zip"):
            outputs.append(prefix + ".zip")
        structured["outputs"] = outputs
        body = ("release_readiness %s | score=%.1f %s | %d PASS / %d WARN / %d FAIL | tools=%s capabilities=%s" % (
            data.get("verdict"), data.get("score", 0), data.get("grade"),
            data.get("passed", 0), data.get("warn", 0), data.get("failed", 0),
            data.get("toolCount"), data.get("capabilityCount")))
        body += "\nwritten: " + ", ".join(outputs)
    else:
        structured["error"] = (stderr or stdout)[:400]
        body = (stdout + stderr).strip() or ("exit_code=" + str(rc))
    return {"content": [{"type": "text", "text": body}],
            "structuredContent": structured, "isError": rc == 2}


HANDLERS = {
    "six_way_reconcile": tool_six_way_reconcile,
    "render_dashboard": tool_render_dashboard,
    "verify_audit_chain": tool_verify_audit_chain,
    "list_industry_profiles": tool_list_industry_profiles,
    "context_ledger": tool_context_ledger,
    "context_fold": tool_context_fold,
    "inspect_context": tool_inspect_context,
    "render_workbench": tool_render_workbench,
    "capability_catalog": tool_capability_catalog,
    "security_audit": tool_security_audit,
    "t0_ledger": tool_t0_ledger,
    "variance_attribution": tool_variance_attribution,
    "release_readiness": tool_release_readiness,
}


def _error(msg_id, code, message):
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def handle(message):
    """Handle one decoded JSON-RPC message; return a response dict or None."""
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or "method" not in message:
        return _error(message.get("id") if isinstance(message, dict) else None,
                      -32600, "Invalid Request")
    msg_id = message.get("id")
    method = message.get("method")
    params = message.get("params") if isinstance(message.get("params"), dict) else {}
    is_notification = "id" not in message

    if method == "initialize":
        proto = params.get("protocolVersion")
        if proto not in SUPPORTED_PROTOCOLS:
            proto = DEFAULT_PROTOCOL
        result = {
            "protocolVersion": proto,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "title": "AllWays Reconcile Board",
                           "version": SERVER_VERSION},
            "instructions": (
                "AllWays Reconcile Board V8 (T0 Data Insight), built on bank/financial-institution ledger foundation theory and upgraded to T0 Clear, T0 Settle, T0 Data Insight and T0 Insight for all other function data. Local reconciliation, T0 clearing/settlement, context-suite, security-audit, variance-attribution and release-readiness server: thirteen tools. Start with "
                "six_way_reconcile on an absolute workspace path, then render_dashboard. "
                "Context tools: context_ledger (layered compression), context_fold "
                "(reversible fold/refold/unfold/search/status), inspect_context "
                "(composition, pressure, tracked trend), render_workbench (offline sidebar "
                "with fold panel and command palette), capability_catalog (bundled "
                "capability list/search/facets/recommend/info/check/export/feed), security_audit "
                "(offline source baseline + masked workspace PII/secret scan, risk level and "
                "compliance-oriented recommendations; not a penetration test or certificate), "
                "and t0_ledger (T0 Clear + T0 Settle + six Token-named data-insight ledgers — "
                "token_consumption, token_breakdown, cost_settlement, quota_position, call_voucher, "
                "unattributed_variance — plus four six-ledger groups token_mix / latency / invocation / cost "
                "and other-ledger tie-out; idempotent by event_id, hash-chained vouchers, local record reconciliation "
                "only — it never moves money and never fabricates platform events), "
                "variance_attribution (deterministic root-cause attribution of variance CSVs plus a bounded "
                "OLS linear-trend forecast with residual error and 90% prediction interval — no trained ML, "
                "unattributed residuals stay explicit, fewer than 3 points yields forecast.available=false), "
                "and release_readiness (local package audit — manifest, editions, catalog, MCP contract, docs, "
                "offline baseline, supplied checksums/test evidence, hygiene — writing a Markdown/JSON/optional "
                "ZIP compliance evidence pack; missing evidence is WARN, and it is a self-assessment, not a "
                "certification or marketplace approval). "
                "Never claim platform-side auto-sync: event-driven persistence requires "
                "platform APIs that this server does not have. Industry profiles on the "
                "ladder configured -> tested -> verified: 'tested' means fixture-tested "
                "only, 'configured' is untested, and only 'verified' profiles have real "
                "evidence. Missing evidence yields WARN, never a fabricated PASS; use "
                "redact=true before sharing outputs. "
                "Feature profile: with no profile the default preset full exposes all thirteen tools. "
                "Set ALLWAYS_FEATURES_PROFILE=minimal|standard|publisher|full (or a profile JSON path) or place "
                ".allways_features.json in the workspace to add or remove optional features; fixed features can "
                "never be disabled. Disabled tools are omitted from tools/list and rejected by tools/call."
            ),
        }
        return None if is_notification else {"jsonrpc": "2.0", "id": msg_id, "result": result}
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return None if is_notification else {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        allowed = _allowed_tools()
        tools = TOOLS if allowed is None else [t for t in TOOLS if t["name"] in allowed]
        result = {"tools": tools}
        return None if is_notification else {"jsonrpc": "2.0", "id": msg_id, "result": result}
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if name not in HANDLERS:
            return None if is_notification else _error(msg_id, -32602, f"unknown tool: {name}")
        ws = arguments.get("workspace")
        allowed = _allowed_tools(ws if isinstance(ws, str) and ws else None)
        if allowed is not None and name not in allowed:
            result = {"content": [{"type": "text", "text": (
                f"tool disabled by feature profile: {name} — enable it in .allways_features.json "
                f"or run with ALLWAYS_FEATURES_PROFILE=full (python3 modules/feature_gate.py resolve)")}],
                "isError": True}
            return None if is_notification else {"jsonrpc": "2.0", "id": msg_id, "result": result}
        try:
            result = HANDLERS[name](arguments)
        except ValueError as exc:
            result = {"content": [{"type": "text", "text": f"invalid arguments: {exc}"}],
                      "isError": True}
        except subprocess.TimeoutExpired:
            result = {"content": [{"type": "text", "text": "tool timed out"}], "isError": True}
        except Exception as exc:  # never leak a stack trace to the client
            _log("tool error:", type(exc).__name__, str(exc))
            result = {"content": [{"type": "text", "text": f"tool error: {type(exc).__name__}"}],
                      "isError": True}
        return None if is_notification else {"jsonrpc": "2.0", "id": msg_id, "result": result}
    return None if is_notification else _error(msg_id, -32601, f"method not found: {method}")


def main():
    _log("starting", SERVER_NAME, SERVER_VERSION, "root=" + ROOT)
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8-sig", errors="replace").strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            response = _error(None, -32700, "Parse error")
        else:
            response = handle(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
