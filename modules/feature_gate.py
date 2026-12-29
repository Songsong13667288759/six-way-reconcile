#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Feature gate for AllWays Reconcile Board (schema allways-features/1).

Splits the shipped surface into:
  * fixed    - operations-essential, locked on, users can never disable them
  * optional - user-selectable add-ons with presets, bundles, enable/disable

Local only, standard library only, read-only on the plugin package. The
declarative manifest ships next to this file as ``features.json``; the MCP
server consumes :func:`effective_features` so ``tools/list`` and ``tools/call``
honour the active feature profile.

Runtime profile resolution (no profile -> defaultPreset ``full``):
  ALLWAYS_FEATURES_PROFILE   preset name (minimal|standard|publisher|full) or a
                             path to an allways-features-profile/1 JSON file
  ALLWAYS_FEATURES_WORKSPACE workspace directory holding .allways_features.json
  <workspace>/.allways_features.json  used per call when a workspace is passed

Commands
  list    [--tier fixed|optional] [--json]
  show    <id> [--json]
  presets [--json]
  resolve [--preset NAME] [--enable a,b] [--disable c,d] [--profile FILE]
          [--workspace DIR] [--save FILE] [--json]
  check   [--root PLUGIN_ROOT] [--json]

Exit codes: 0 ok; 1 check failure; 2 invalid arguments / invalid profile.
"""
import argparse
import ast
import fnmatch
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MANIFEST = os.path.join(HERE, "features.json")
PROFILE_SCHEMA = "allways-features-profile/1"
PROFILE_NAME = ".allways_features.json"
DEFAULT_ROOT = os.path.dirname(HERE)
ENV_PROFILE = "ALLWAYS_FEATURES_PROFILE"
ENV_WORKSPACE = "ALLWAYS_FEATURES_WORKSPACE"


class GateError(Exception):
    """Invalid input / invalid manifest / invalid profile (exit code 2)."""


# --------------------------------------------------------------------------- io
def load_manifest(path):
    if not os.path.isfile(path):
        raise GateError("manifest not found: %s" % path)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError as exc:
        raise GateError("manifest is not valid JSON: %s" % exc)
    if not isinstance(data, dict) or data.get("schemaVersion") != "allways-features/1":
        raise GateError("manifest schemaVersion must be allways-features/1")
    return data


def split_csv(values):
    out = []
    for raw in values or []:
        for item in str(raw).replace(" ", ",").split(","):
            item = item.strip()
            if item:
                out.append(item)
    return out


def load_default_manifest(path=None):
    """Load the packaged manifest (modules/features.json unless overridden)."""
    return load_manifest(path or DEFAULT_MANIFEST)


def effective_features(workspace=None, env=None, manifest_path=None):
    """Resolve the feature set active for one runtime call.

    Order: ALLWAYS_FEATURES_PROFILE (preset name or profile JSON path) and the
    workspace ``.allways_features.json`` (explicit ``workspace`` wins over
    ALLWAYS_FEATURES_WORKSPACE). Raises GateError on invalid input so callers
    such as the MCP server can fall back to the full surface explicitly.
    """
    env = os.environ if env is None else env
    manifest = load_default_manifest(manifest_path)
    preset, enable, disable = None, [], []
    raw = (env.get(ENV_PROFILE) or "").strip()
    if raw:
        if os.path.isfile(raw):
            prof = read_profile(raw)
            preset = prof.get("preset")
            enable.extend(prof.get("enable", []))
            disable.extend(prof.get("disable", []))
        else:
            preset = raw
    ws = workspace or (env.get(ENV_WORKSPACE) or "").strip() or None
    if ws:
        ws_profile = os.path.join(ws, PROFILE_NAME)
        if os.path.isfile(ws_profile):
            prof = read_profile(ws_profile)
            if prof.get("preset"):
                preset = prof["preset"]
            enable.extend(prof.get("enable", []))
            disable.extend(prof.get("disable", []))
    return resolve(manifest, preset=preset, enable=enable, disable=disable), manifest


# ------------------------------------------------------------------- resolution
def resolve(manifest, preset=None, enable=None, disable=None):
    """Resolve an effective feature set; returns dict or raises GateError."""
    feats = manifest["features"]
    by_id = {f["id"]: f for f in feats}
    bundles = {b["id"]: b for b in manifest.get("bundles", [])}
    fixed = [f["id"] for f in feats if f["tier"] == "fixed"]
    optional = [f["id"] for f in feats if f["tier"] == "optional"]
    presets = manifest.get("presets", {})
    notes = []

    preset_name = preset or manifest.get("defaultPreset", "full")
    if preset_name not in presets:
        raise GateError("unknown preset: %s (available: %s)" % (
            preset_name, ", ".join(sorted(presets))))
    chosen = set(f["id"] for f in feats if f["tier"] == "fixed")
    for item in presets[preset_name].get("optional", []):
        if item not in by_id:
            raise GateError("preset %s references unknown feature: %s" % (preset_name, item))
        if by_id[item]["tier"] != "optional":
            raise GateError("preset %s may only select optional features: %s" % (preset_name, item))
        chosen.add(item)

    def expand(items, field):
        out = []
        for raw in items:
            if raw in bundles:
                for fid in bundles[raw]["features"]:
                    out.append(fid)
            elif raw in by_id:
                out.append(raw)
            else:
                raise GateError("unknown %s id: %s" % (field, raw))
        return out

    for fid in expand(enable or [], "enable"):
        if by_id[fid]["tier"] == "fixed":
            notes.append("fixed feature already always on: %s" % fid)
        chosen.add(fid)
    # enable closure first: optional requirements are pulled in automatically
    queue = list(chosen)
    while queue:
        fid = queue.pop()
        for req in by_id[fid].get("requires", []):
            if req not in by_id:
                raise GateError("feature %s requires unknown feature: %s" % (fid, req))
            if req not in chosen:
                chosen.add(req)
                queue.append(req)
                notes.append("auto-enabled dependency %s (required by %s)" % (req, fid))

    # explicit disables are sticky and applied after the enable closure
    for fid in expand(disable or [], "disable"):
        if by_id[fid]["tier"] == "fixed":
            raise GateError("fixed feature cannot be disabled: %s" % fid)
        chosen.discard(fid)

    # disable closure: anything requiring a disabled optional feature is disabled too
    changed = True
    while changed:
        changed = False
        for fid in list(chosen):
            if by_id[fid]["tier"] == "fixed":
                continue
            missing = [r for r in by_id[fid].get("requires", []) if r not in chosen]
            if missing:
                chosen.discard(fid)
                notes.append("auto-disabled %s (requires disabled %s)" % (fid, ", ".join(missing)))
                changed = True

    enabled = [fid for fid in by_id if fid in chosen]
    disabled = [fid for fid in optional if fid not in chosen]

    mcp = []
    catalogs = []
    files = []
    for fid in enabled:
        f = by_id[fid]
        mcp.extend(f.get("mcpTools", []))
        catalogs.extend(f.get("catalogEntries", []))
        files.extend(f.get("files", []))
    active_bundles = []
    for bid, b in bundles.items():
        members = b["features"]
        on = [m for m in members if m in chosen]
        if on:
            active_bundles.append(bid)
            catalogs.extend(b.get("catalogEntries", []))
            for fid in on:
                files.extend(by_id[fid].get("files", []))

    def uniq(seq):
        seen = set()
        return [x for x in seq if not (x in seen or seen.add(x))]

    return {
        "schemaVersion": "allways-features-resolved/1",
        "preset": preset_name,
        "enabled": enabled,
        "disabled": disabled,
        "fixed": [fid for fid in enabled if by_id[fid]["tier"] == "fixed"],
        "optionalEnabled": [fid for fid in enabled if by_id[fid]["tier"] == "optional"],
        "bundles": active_bundles,
        "mcpTools": uniq(mcp),
        "catalogEntries": uniq(catalogs),
        "files": uniq(files),
        "notes": notes,
    }


def normalize_profile(resolved, manifest):
    """Return a reusable profile: minimal baseline + explicit enable list."""
    return {
        "schemaVersion": PROFILE_SCHEMA,
        "preset": "minimal",
        "enable": resolved["optionalEnabled"],
        "disable": [],
    }


def read_profile(path):
    if not os.path.isfile(path):
        raise GateError("profile not found: %s" % path)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError as exc:
        raise GateError("profile is not valid JSON: %s" % exc)
    if not isinstance(data, dict) or data.get("schemaVersion") != PROFILE_SCHEMA:
        raise GateError("profile schemaVersion must be %s" % PROFILE_SCHEMA)
    allowed = {"schemaVersion", "preset", "enable", "disable", "note"}
    extra = sorted(set(data) - allowed)
    if extra:
        raise GateError("unknown profile field(s): %s" % ", ".join(extra))
    for key in ("enable", "disable"):
        val = data.get(key, [])
        if not isinstance(val, list) or any(not isinstance(x, str) for x in val):
            raise GateError("profile.%s must be a list of strings" % key)
    if "preset" in data and not isinstance(data["preset"], str):
        raise GateError("profile.preset must be a string")
    return data


# ----------------------------------------------------------------------- checks
def _parse_args_ast(tree_text, func_name, arg_name):
    """Read argparse add_argument flag strings for a named helper (best effort)."""
    flags = set()
    try:
        tree = ast.parse(tree_text)
    except SyntaxError:
        return flags
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value.startswith("--"):
                    flags.add(arg.value)
    return flags


def _load_mcp_tools(root):
    server = os.path.join(root, "mcp", "server.py")
    spec = importlib.util.spec_from_file_location("_allways_mcp_server_check", server)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [t["name"] for t in mod.TOOLS]


def _shipped_files(root):
    shipped = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", ".git", "tests", "tools"))
        for name in sorted(filenames):
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
            if rel.endswith(".pyc") or name == ".DS_Store":
                continue
            shipped.append(rel)
    # root-level tests/tools dirs were pruned above by dirnames only; prune files too
    shipped = [p for p in shipped if not p.startswith(("tests/", "tools/"))]
    return shipped


def detect_package_profile(manifest, root):
    """Return the declared package profile for a distribution tree, or None.

    Distribution packages trim the source tree (CN zip has no mcp.json, npm has
    no marketplace icons, ...) and add packaging metadata.  The manifest lists
    one profile per distribution in ``packageProfiles``; the package identifies
    itself through ``RELEASE.json`` (edition zips) or ``package.json`` (npm).
    An unmarked tree is the source tree and is checked with no omissions.
    """
    profiles = manifest.get("packageProfiles") or {}
    rel = os.path.join(root, "RELEASE.json")
    if os.path.isfile(rel):
        try:
            with open(rel, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            data = None
        if isinstance(data, dict):
            name = data.get("packageProfile") or data.get("edition")
            if isinstance(name, str) and name:
                return name if name in profiles else "__unknown__:" + name
    pkg = os.path.join(root, "package.json")
    if os.path.isfile(pkg):
        try:
            with open(pkg, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            data = None
        if isinstance(data, dict):
            name = data.get("allwaysPackageProfile")
            if not name and isinstance(data.get("allways"), dict):
                name = data["allways"].get("packageProfile")
            if isinstance(name, str) and name:
                return name if name in profiles else "__unknown__:" + name
    return None


def _match_any(rel, patterns):
    return any(rel == pat or fnmatch.fnmatch(rel, pat) for pat in patterns)


def check_package(manifest, root, profile=None):
    problems = []
    feats = manifest["features"]
    by_id = {f["id"]: f for f in feats}
    profiles = manifest.get("packageProfiles") or {}
    if profile is None:
        prof_name = detect_package_profile(manifest, root)
    else:
        prof_name = profile
    prof = {}
    if prof_name:
        if prof_name.startswith("__unknown__:"):
            problems.append("unknown package profile: %s" % prof_name.split(":", 1)[1])
            prof_name = None
        elif prof_name not in profiles:
            problems.append("unknown package profile: %s" % prof_name)
            prof_name = None
        else:
            prof = profiles.get(prof_name) or {}
    omitted = list(prof.get("omitted") or [])
    extra = list(prof.get("extra") or [])
    forbid = list(prof.get("forbid") or [])
    suffix = prof.get("versionSuffix")
    if len(by_id) != len(feats):
        problems.append("duplicate feature id")
    if not os.path.isdir(root):
        raise GateError("plugin root not found: %s" % root)

    # -- structural checks -------------------------------------------------
    for f in feats:
        fid = f["id"]
        if f.get("tier") not in ("fixed", "optional"):
            problems.append("%s: tier must be fixed|optional" % fid)
        if bool(f.get("locked")) != (f.get("tier") == "fixed"):
            problems.append("%s: locked must be true for fixed and false for optional" % fid)
        if not isinstance(f.get("default"), bool):
            problems.append("%s: default must be boolean" % fid)
        if f.get("tier") == "fixed" and f.get("default") is not True:
            problems.append("%s: fixed features must default true" % fid)
        if f.get("bundle") and f["bundle"] not in {b["id"] for b in manifest.get("bundles", [])}:
            problems.append("%s: unknown bundle %s" % (fid, f["bundle"]))
        for req in f.get("requires", []):
            if req not in by_id:
                problems.append("%s: unknown requires %s" % (fid, req))
        if not _match_any(f["entry"], omitted) and not os.path.isfile(os.path.join(root, f["entry"])):
            problems.append("%s: entry missing: %s" % (fid, f["entry"]))
        for path in f.get("files", []):
            if _match_any(path, omitted):
                continue
            if "*" not in path and not os.path.exists(os.path.join(root, path)):
                problems.append("%s: mapped file missing: %s" % (fid, path))
        for key in ("mcpTools", "catalogEntries"):
            vals = f.get(key, [])
            if len(vals) != len(set(vals)):
                problems.append("%s: duplicate entries in %s" % (fid, key))
    # dependency cycles
    seen, stack = set(), set()

    def walk(fid):
        if fid in stack:
            return True
        if fid in seen:
            return False
        stack.add(fid)
        for req in by_id.get(fid, {}).get("requires", []):
            if req in by_id and walk(req):
                return True
        stack.discard(fid)
        seen.add(fid)
        return False

    for fid in by_id:
        if walk(fid):
            problems.append("require cycle at %s" % fid)

    # unique tool / catalog ownership
    owners = {}
    for f in feats:
        for tool in f.get("mcpTools", []):
            if tool in owners:
                problems.append("mcp tool %s mapped by %s and %s" % (tool, owners[tool], f["id"]))
            owners[tool] = f["id"]
    cat_owners = {}
    for f in feats:
        for cid in f.get("catalogEntries", []):
            if cid in cat_owners:
                problems.append("catalog entry %s mapped by %s and %s" % (cid, cat_owners[cid], f["id"]))
            cat_owners[cid] = f["id"]
    for b in manifest.get("bundles", []):
        for fid in b.get("features", []):
            if fid not in by_id:
                problems.append("bundle %s references unknown feature %s" % (b["id"], fid))
            elif by_id[fid]["tier"] != "optional":
                problems.append("bundle %s may only contain optional features (%s)" % (b["id"], fid))
            elif by_id[fid].get("bundle") != b["id"]:
                problems.append("feature %s bundle field does not match %s" % (fid, b["id"]))
        for cid in b.get("catalogEntries", []):
            if cid in cat_owners:
                problems.append("catalog entry %s mapped by %s and bundle %s" % (cid, cat_owners[cid], b["id"]))
            cat_owners[cid] = "bundle:" + b["id"]
    optional_ids = {f["id"] for f in feats if f["tier"] == "optional"}
    for pname, p in manifest.get("presets", {}).items():
        for fid in p.get("optional", []):
            if fid not in optional_ids:
                problems.append("preset %s: not an optional feature: %s" % (pname, fid))
    if manifest.get("defaultPreset") not in manifest.get("presets", {}):
        problems.append("defaultPreset missing from presets")

    # -- package alignment --------------------------------------------------
    shipped = _shipped_files(root)
    patterns = [p for f in feats for p in f.get("files", [])]
    unmapped = []
    for rel in shipped:
        if _match_any(rel, extra):
            continue
        if _match_any(rel, forbid):
            problems.append("shipped file not allowed in package profile %s: %s" % (prof_name, rel))
            continue
        if not any(fnmatch.fnmatch(rel, pat) or rel == pat for pat in patterns):
            unmapped.append(rel)
    for rel in unmapped:
        problems.append("shipped file not mapped to any feature: %s" % rel)

    pkg_tools = _load_mcp_tools(root)
    mapped_tools = [t for f in feats for t in f.get("mcpTools", [])]
    missing_tools = [t for t in pkg_tools if t not in mapped_tools]
    extra_tools = [t for t in mapped_tools if t not in pkg_tools]
    for t in missing_tools:
        problems.append("MCP tool in package but not mapped: %s" % t)
    for t in extra_tools:
        problems.append("MCP tool mapped but not in package: %s" % t)

    with open(os.path.join(root, "modules", "catalog", "catalog.json"), encoding="utf-8") as fh:
        pkg_catalog = [e["id"] for e in json.load(fh)["entries"]]
    mapped_cat = list(cat_owners)
    for cid in pkg_catalog:
        if cid not in mapped_cat:
            problems.append("catalog entry in package but not mapped: %s" % cid)
    for cid in mapped_cat:
        if cid not in pkg_catalog:
            problems.append("catalog entry mapped but not in package: %s" % cid)

    # -- every declared file pattern must still match a shipped file -------
    for f in feats:
        for pat in f.get("files", []):
            if _match_any(pat, omitted):
                continue
            if not any(rel == pat or fnmatch.fnmatch(rel, pat) for rel in shipped):
                problems.append("%s: file pattern matches no shipped file: %s" % (f["id"], pat))

    # -- version / identity sync with the plugin manifest (v8.5.3) ----------
    pkg_meta = None
    pkg_json = os.path.join(root, ".codebuddy-plugin", "plugin.json")
    if os.path.isfile(pkg_json):
        try:
            with open(pkg_json, encoding="utf-8") as fh:
                pkg_meta = json.load(fh)
        except ValueError as exc:
            problems.append("plugin.json is not valid JSON: %s" % exc)
        if isinstance(pkg_meta, dict):
            if manifest.get("pluginIdentifier") != pkg_meta.get("name"):
                problems.append("pluginIdentifier %s != plugin.json name %s" % (
                    manifest.get("pluginIdentifier"), pkg_meta.get("name")))
            pkg_base = str(pkg_meta.get("version", "")).split("+")[0]
            man_base = str(manifest.get("pluginVersion", "")).split("+")[0]
            if not pkg_base or man_base != pkg_base:
                # build metadata suffixes (+cn / +global) are allowed on the package version
                problems.append("pluginVersion %s != plugin.json version %s" % (
                    manifest.get("pluginVersion"), pkg_meta.get("version")))
            if suffix and not str(pkg_meta.get("version", "")).endswith(suffix):
                problems.append("package profile %s requires plugin.json version ending with %s (got %s)" % (
                    prof_name, suffix, pkg_meta.get("version")))
    if "recommendedPreset" in manifest and manifest["recommendedPreset"] not in manifest.get("presets", {}):
        problems.append("recommendedPreset %s missing from presets" % manifest.get("recommendedPreset"))

    # -- presets resolve cleanly + per-preset surface counts ---------------
    preset_counts = {}
    for pname in manifest.get("presets", {}):
        try:
            resolved = resolve(manifest, preset=pname)
            preset_counts[pname] = {
                "features": len(resolved["enabled"]),
                "mcpTools": len(resolved["mcpTools"]),
                "catalogEntries": len(resolved["catalogEntries"]),
            }
        except GateError as exc:
            problems.append("preset %s does not resolve: %s" % (pname, exc))

    summary = {
        "schemaVersion": "allways-features-check/1",
        "root": root,
        "manifest": os.path.join(HERE, "features.json"),
        "packageProfile": prof_name or "source",
        "profileApplied": bool(prof),
        "ok": not problems,
        "problems": problems,
        "features": {"total": len(feats), "fixed": sum(1 for f in feats if f["tier"] == "fixed"),
                     "optional": len(optional_ids)},
        "version": {
            "manifest": manifest.get("pluginVersion"),
            "plugin": pkg_meta.get("version") if isinstance(pkg_meta, dict) else None,
            "inSync": bool(isinstance(pkg_meta, dict) and pkg_meta.get("version")
                           and str(manifest.get("pluginVersion", "")).split("+")[0]
                           == str(pkg_meta.get("version", "")).split("+")[0]),
        },
        "presets": preset_counts,
        "shippedFiles": len(shipped),
        "mappedFiles": len(shipped) - len(unmapped),
        "mcpTools": {"package": len(pkg_tools), "mapped": len(set(mapped_tools)), "unmapped": missing_tools},
        "catalogEntries": {"package": len(pkg_catalog), "mapped": len(mapped_cat)},
    }
    return summary


# ------------------------------------------------------------------------ text
def _table(rows, headers):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    lines = ["  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers)).rstrip(),
             "  ".join("-" * widths[i] for i in range(len(headers)))]
    for row in rows:
        lines.append("  ".join(str(c).ljust(widths[i]) for i, c in enumerate(row)).rstrip())
    return "\n".join(lines)


def cmd_list(manifest, args):
    feats = manifest["features"]
    if args.tier:
        feats = [f for f in feats if f["tier"] == args.tier]
    if args.json:
        print(json.dumps(feats, ensure_ascii=False, indent=2))
        return 0
    rows = []
    for f in feats:
        rows.append((f["tier"], f["id"], f["nameZh"], "on" if f["default"] else "off",
                     f.get("bundle") or "-", ",".join(f.get("mcpTools", [])) or "-",
                     ",".join(f.get("catalogEntries", [])) or "-"))
    print(_table(rows, ["TIER", "ID", "名称", "默认", "套件", "MCP", "目录"]))
    print("\n合计: fixed=%d optional=%d" % (
        sum(1 for f in manifest["features"] if f["tier"] == "fixed"),
        sum(1 for f in manifest["features"] if f["tier"] == "optional")))
    return 0


def cmd_show(manifest, args):
    by_id = {f["id"]: f for f in manifest["features"]}
    bundles = {b["id"]: b for b in manifest.get("bundles", [])}
    if args.id not in by_id:
        raise GateError("unknown feature id: %s" % args.id)
    f = by_id[args.id]
    if args.json:
        print(json.dumps(f, ensure_ascii=False, indent=2))
        return 0
    print("%s — %s\n" % (f["id"], f["nameZh"]))
    for key, label in (("tier", "层级"), ("lock", "锁定"), ("default", "默认"), ("bundle", "套件"),
                       ("surfaces", "暴露面"), ("entry", "入口"), ("mcpTools", "MCP 工具"),
                       ("catalogEntries", "目录条目"), ("requires", "依赖"), ("outputs", "产物")):
        if key == "lock":
            val = "是（不可关闭）" if f["tier"] == "fixed" else "否（用户可增减）"
        elif key == "bundle" and f.get("bundle"):
            val = "%s（%s）" % (f["bundle"], bundles[f["bundle"]]["nameZh"])
        else:
            val = f.get(key)
            val = ", ".join(val) if isinstance(val, list) else val
        print("  %-10s %s" % (label + ":", val))
    print("\n  说明: %s" % f["summary"])
    print("  依据: %s" % f["rationale"])
    return 0


def cmd_presets(manifest, args):
    rows = []
    for pid, p in manifest.get("presets", {}).items():
        r = resolve(manifest, preset=pid)
        rows.append((pid, p["nameZh"], len(r["enabled"]), len(r["optionalEnabled"]),
                     len(r["mcpTools"]), len(r["catalogEntries"]), p["summary"]))
    if args.json:
        print(json.dumps({"defaultPreset": manifest.get("defaultPreset"), "presets": manifest["presets"]},
                         ensure_ascii=False, indent=2))
        return 0
    print(_table(rows, ["PRESET", "名称", "启用项", "自选项", "MCP", "目录", "说明"]))
    print("\n默认预设: %s（未提供 profile 时启用全部功能项） · 推荐起步: %s" % (
        manifest.get("defaultPreset"), manifest.get("recommendedPreset", "standard")))
    return 0


def _print_resolved(r):
    print("预设: %s" % r["preset"])
    print("固定项 (%d): %s" % (len(r["fixed"]), ", ".join(r["fixed"])))
    print("自选启用 (%d): %s" % (len(r["optionalEnabled"]), ", ".join(r["optionalEnabled"]) or "-"))
    print("自选关闭 (%d): %s" % (len(r["disabled"]), ", ".join(r["disabled"]) or "-"))
    print("MCP 工具 (%d): %s" % (len(r["mcpTools"]), ", ".join(r["mcpTools"])))
    print("目录条目 (%d): %s" % (len(r["catalogEntries"]), ", ".join(r["catalogEntries"])))
    if r.get("notes"):
        print("调整说明:")
        for n in r["notes"]:
            print("  - " + n)


def cmd_resolve(manifest, args):
    preset = args.preset
    enable = list(args.enable or [])
    disable = list(args.disable or [])
    if args.profile:
        prof = read_profile(args.profile)
        preset = args.preset or prof.get("preset")
        enable = list(prof.get("enable", [])) + enable
        disable = list(prof.get("disable", [])) + disable
    if args.workspace:
        ws_profile = os.path.join(args.workspace, PROFILE_NAME)
        if os.path.isfile(ws_profile):
            prof = read_profile(ws_profile)
            preset = args.preset if args.preset is not None else prof.get("preset", preset)
            enable = list(prof.get("enable", [])) + list(args.enable or [])
            disable = list(prof.get("disable", [])) + list(args.disable or [])
        elif args.profile is None and not any([args.preset, args.enable, args.disable]):
            pass  # no workspace profile and no CLI choice: fall back to default preset
    r = resolve(manifest, preset=preset, enable=split_csv(enable), disable=split_csv(disable))
    if args.save:
        profile = normalize_profile(r, manifest)
        with open(args.save, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(profile, ensure_ascii=False, indent=2) + "\n")
        r["saved"] = args.save
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        _print_resolved(r)
        if args.save:
            print("已保存 profile: %s" % args.save)
    return 0


def cmd_check(manifest, args):
    summary = check_package(manifest, args.root, profile=getattr(args, "profile", None))
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print("feature gate check: %s" % ("PASS" if summary["ok"] else "FAIL"))
        print("  root: %s" % summary["root"])
        print("  package profile: %s" % summary["packageProfile"])
        print("  features: %d (fixed %d / optional %d)" % (
            summary["features"]["total"], summary["features"]["fixed"], summary["features"]["optional"]))
        ver = summary["version"]
        print("  version: manifest %s / plugin.json %s (%s)" % (
            ver["manifest"], ver["plugin"],
            "in sync" if ver["inSync"] else "MISMATCH"))
        parts = ["%s %d/%d/%d" % (name, c["features"], c["mcpTools"], c["catalogEntries"])
                 for name, c in summary["presets"].items()]
        if parts:
            print("  presets resolved (features/tools/catalog): " + " · ".join(parts))
        print("  shipped files mapped: %d/%d" % (summary["mappedFiles"], summary["shippedFiles"]))
        print("  MCP tools mapped: %d/%d" % (summary["mcpTools"]["mapped"], summary["mcpTools"]["package"]))
        print("  catalog entries mapped: %d/%d" % (
            summary["catalogEntries"]["mapped"], summary["catalogEntries"]["package"]))
        for p in summary["problems"]:
            print("  PROBLEM: " + p)
    return 0 if summary["ok"] else 1


def build_parser():
    ap = argparse.ArgumentParser(prog="feature_gate.py", description=__doc__.splitlines()[0])
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST, help="features manifest path")
    sub = ap.add_subparsers(dest="command")

    p = sub.add_parser("list", help="list features with tier/default")
    p.add_argument("--tier", choices=("fixed", "optional"))
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("show", help="show one feature")
    p.add_argument("id")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("presets", help="list presets")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("resolve", help="resolve effective features from preset/profile/flags")
    p.add_argument("--preset")
    p.add_argument("--enable", action="append", default=[])
    p.add_argument("--disable", action="append", default=[])
    p.add_argument("--profile")
    p.add_argument("--workspace")
    p.add_argument("--save", help="write normalized profile JSON (minimal + enable list)")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("check", help="validate manifest against the plugin package")
    p.add_argument("--root", default=os.environ.get("SIXWAY_ROOT", DEFAULT_ROOT))
    p.add_argument("--profile", default=None,
                   help="package profile (cn|global|npm); default: auto-detect from RELEASE.json / package.json")
    p.add_argument("--json", action="store_true")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    if not args.command:
        ap.print_help()
        return 2
    try:
        manifest = load_manifest(args.manifest)
        if args.command == "list":
            return cmd_list(manifest, args)
        if args.command == "show":
            return cmd_show(manifest, args)
        if args.command == "presets":
            return cmd_presets(manifest, args)
        if args.command == "resolve":
            return cmd_resolve(manifest, args)
        if args.command == "check":
            return cmd_check(manifest, args)
    except GateError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
