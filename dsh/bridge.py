#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DeepSeek Harness (dsh) bridge for AllWays Reconcile Board V8.

Thin, dependency-free stdio bridge used by the DSH plugin entry
(dsh/index.mjs). It only imports the bundled MCP server module and calls one
of its handlers; all reconciliation logic stays in mcp/server.py and its
local modules. No network, no credentials, no telemetry.

Usage:
  python3 dsh/bridge.py --list
  python3 dsh/bridge.py <tool_name> '<json arguments>'   (or '-' to read stdin)
"""
import importlib.util
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_server():
    path = os.path.join(ROOT, "mcp", "server.py")
    spec = importlib.util.spec_from_file_location("allways_mcp_server", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _list(server):
    tools = []
    for t in server.TOOLS:
        tools.append({
            "name": t["name"],
            "title": t.get("title", t["name"]),
            "description": t["description"],
            "inputSchema": t["inputSchema"],
        })
    return {
        "server": server.SERVER_NAME,
        "version": server.SERVER_VERSION,
        "toolCount": len(tools),
        "tools": tools,
    }


def _call(server, name, args):
    if args is None:
        args = {}
    if not isinstance(args, dict):
        return {"text": "arguments must be a JSON object", "isError": True}
    if name not in server.HANDLERS:
        return {"text": "unknown tool: " + name, "isError": True}
    try:
        result = server.HANDLERS[name](args)
    except ValueError as exc:
        return {"text": "invalid arguments: %s" % exc, "isError": True}
    except subprocess.TimeoutExpired:
        return {"text": "tool timed out", "isError": True}
    except Exception as exc:  # never leak a stack trace to the model
        return {"text": "tool error: %s" % type(exc).__name__, "isError": True}
    text = "\n".join(
        block.get("text", "") for block in result.get("content", [])
        if isinstance(block, dict) and block.get("type") == "text"
    )
    out = {"text": text, "isError": bool(result.get("isError", False))}
    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        out["structuredContent"] = structured
    return out


def main(argv):
    # The bridge itself stays quiet on stdout except for one JSON document.
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.stdout.write(__doc__ or "")
        return 0
    try:
        server = _load_server()
    except Exception as exc:
        sys.stdout.write(json.dumps({"text": "cannot load mcp/server.py: %s" % type(exc).__name__,
                                     "isError": True}))
        return 1
    if argv[1] in ("--list", "list"):
        sys.stdout.write(json.dumps(_list(server), ensure_ascii=False))
        return 0
    if argv[1] in ("--version", "version"):
        sys.stdout.write(json.dumps({"server": server.SERVER_NAME,
                                     "version": server.SERVER_VERSION}))
        return 0
    name = argv[1]
    raw = argv[2] if len(argv) > 2 else "-"
    if raw == "-" or raw == "":
        raw = sys.stdin.read() if not sys.stdin.isatty() else "{}"
    try:
        args = json.loads(raw) if raw.strip() else {}
    except ValueError as exc:
        sys.stdout.write(json.dumps({"text": "invalid JSON arguments: %s" % exc,
                                     "isError": True}, ensure_ascii=False))
        return 1
    sys.stdout.write(json.dumps(_call(server, name, args), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
