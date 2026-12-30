#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Release-readiness & compliance evidence pack (v8.5.3).

Eighth function pillar: audit a plugin package locally and emit a reproducible,
self-contained evidence pack (Markdown + JSON, optional deterministic ZIP).

Checks (weights sum to 100):
  manifest (15) · editions (10) · catalog (10) · mcp_contract (15) ·
  documentation (10) · offline_baseline (10) · integrity_checksums (10) ·
  tests_evidence (10) · hygiene (10)

Verdict: ``ready`` (every check PASS with supplied checksum + test evidence),
``conditional`` (no FAIL, at least one WARN such as missing external evidence),
``blocked`` (any FAIL). Score 0-100 with grade A+/A/B/C/D.

Boundary: this is a self-assessment and evidence-collection aid. It is not a
certification, legal opinion, penetration test or marketplace approval, it
makes no network requests, and supplied test / checksum files remain the
caller's evidence. Missing evidence yields WARN, never a fabricated PASS.

Usage:
    python3 release_readiness.py [ROOT] [--out-dir DIR] [--out PREFIX]
        [--locale zh|en] [--checksums FILE] [--tests FILE] [--zip] [--json]

Exit codes: 0 ready/conditional; 1 blocked; 2 bad arguments / unreadable root.
"""
import argparse
import ast
import datetime
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
import time
import zipfile

SCHEMA = "allways-release-readiness/1"
PREFIX_ZH = "发行就绪度与合规证据包"
PREFIX_EN = "Release_Readiness_Evidence_Pack"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _zip_time():
    """Deterministic zip timestamp, overridable via SOURCE_DATE_EPOCH."""
    sde = (os.environ.get("SOURCE_DATE_EPOCH") or "").strip()
    if sde.isdigit():
        t = time.gmtime(int(sde))
        if t.tm_year >= 1980:
            return (t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec)
    return (2026, 12, 26, 0, 0, 0)


ZIP_TIME = _zip_time()
IGNORE_DIRS = {".git", "__pycache__", ".allways_ctx", "node_modules", ".venv", "venv", "dist", "release"}
SENSITIVE = re.compile(r"(^|/)(\.env(\.[^/]+)?|id_rsa|id_dsa|id_ecdsa|id_ed25519|"
                       r"[^/]+\.(pem|key|p12|pfx|jks|keystore))$", re.I)
REQUIRED_DOCS = (
    ("README.md", "readme"), ("CHANGELOG.md", "changelog"), ("LICENSE", "license"),
    ("SECURITY.md", "security"), ("PRIVACY.md", "privacy"),
    ("modules/README.md", "module_docs"), ("mcp/README.md", "mcp_docs"),
    ("skills/six-way-reconcile-dashboard/SKILL.md", "skill"),
    ("skills/six-way-reconcile-dashboard/references/tool-contract.md", "tool_contract"),
)
EVIDENCE_FILES = (
    (".codebuddy-plugin/plugin.json", "manifest"),
    ("editions/cn/overlay.json", "edition_cn"),
    ("editions/global/overlay.json", "edition_global"),
    ("editions/cn/plugin.ext.json", "edition_cn_ext"),
    ("editions/global/plugin.ext.json", "edition_global_ext"),
    ("modules/catalog/catalog.json", "catalog"),
    ("mcp/server.py", "mcp_server"),
    ("mcp.json", "mcp_wiring"),
    ("README.md", "readme"),
    ("CHANGELOG.md", "changelog"),
    ("LICENSE", "license"),
    ("SECURITY.md", "security"),
    ("PRIVACY.md", "privacy"),
    ("modules/README.md", "module_docs"),
    ("mcp/README.md", "mcp_docs"),
    ("skills/six-way-reconcile-dashboard/SKILL.md", "skill"),
    ("skills/six-way-reconcile-dashboard/references/tool-contract.md", "tool_contract"),
)
SKILL_REQUIRED_DOCS = (
    ("SKILL.md", "skill"),
    ("modules/README.md", "module_docs"),
    ("references/tool-contract.md", "tool_contract"),
)
SKILL_SCRIPTS = ("scripts/six_check.py", "scripts/render_dashboard.py", "scripts/verify_audit.py")
SKILL_BUNDLE = ("profiles/industries.json", "modules/README.md", "references/tool-contract.md")
SKILL_ENTRY_PREFIX = "skills/six-way-reconcile-dashboard/"


def detect_layout(root):
    """'plugin' = full plugin tree (editions + MCP); 'skill' = standalone skill package."""
    if os.path.isfile(_abs(root, ".codebuddy-plugin/plugin.json")):
        return "plugin"
    if os.path.isfile(_abs(root, "version.json")) or os.path.isfile(_abs(root, "SKILL.md")):
        return "skill"
    return "plugin"


def detect_profile(root):
    """'dual' = full plugin tree with both edition overlays; 'single' = single-edition release.

    A broken dual tree (missing one overlay) still resolves to 'dual' so that
    check_editions reports the real defect instead of being silently adapted.
    """
    if all(os.path.isfile(_abs(root, "editions/%s/overlay.json" % e)) for e in ("cn", "global")):
        return "dual"
    single = (
        os.path.isfile(_abs(root, ".codebuddy-plugin/plugin.json"))
        and os.path.isfile(_abs(root, "marketplace/listing.json"))
        and os.path.isfile(_abs(root, "CHECKSUMS.sha256"))
        and (os.path.isfile(_abs(root, "VENDOR.json")) or os.path.isfile(_abs(root, "RELEASE.json")))
    )
    return "single" if single else "dual"


def catalog_rel(root):
    for rel in ("modules/catalog/catalog.json", "modules/catalog.json"):
        if os.path.isfile(_abs(root, rel)):
            return rel
    return "modules/catalog/catalog.json"


def evidence_files(root, layout):
    if layout != "skill":
        return EVIDENCE_FILES
    return (
        ("version.json", "manifest"),
        ("SKILL.md", "skill"),
        (catalog_rel(root), "catalog"),
        ("modules/README.md", "module_docs"),
        ("references/tool-contract.md", "tool_contract"),
        ("LICENSE.md", "license"),
        ("LICENSE", "license"),
        ("scripts/six_check.py", "skill_script"),
        ("scripts/render_dashboard.py", "skill_script"),
        ("scripts/verify_audit.py", "skill_script"),
    )


def parse_frontmatter(text):
    if not text or not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    out = {}
    for line in text[3:end].splitlines():
        if ":" not in line or line.startswith((" ", "\t")):
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            try:
                v = json.loads(v)
            except ValueError:
                v = v[1:-1]
        out[k.strip()] = v
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _abs(root, rel):
    return os.path.join(root, rel.replace("/", os.sep))


def _read_text(root, rel):
    try:
        with open(_abs(root, rel), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def check_manifest(root, state, layout="plugin"):
    if layout == "skill":
        return check_skill_manifest(root, state)
    issues = []
    p = _abs(root, ".codebuddy-plugin/plugin.json")
    manifest = None
    try:
        manifest = load_json(p)
    except (OSError, ValueError) as exc:
        issues.append("manifest unreadable: " + type(exc).__name__)
    if isinstance(manifest, dict):
        state["manifest"] = manifest
        version = str(manifest.get("version", ""))
        base = version.split("+")[0]
        state["version"] = base
        state["pluginName"] = str(manifest.get("name", ""))
        if state["pluginName"] != "six-way-reconcile":
            issues.append("name must be six-way-reconcile")
        if not re.match(r"^\d+\.\d+\.\d+$", base):
            issues.append("version must be semver")
        if manifest.get("license") != "MIT":
            issues.append("license must be MIT")
        desc = manifest.get("description")
        if not isinstance(desc, str) or len(desc.strip()) < 40:
            issues.append("description missing or too short")
        kws = manifest.get("keywords")
        if not isinstance(kws, list) or len(kws) < 6:
            issues.append("keywords missing or too short")
        display = (((manifest.get("extensions") or {}).get("ai.workbuddy") or {}).get("display") or {})
        if not isinstance(display, dict) or not display.get("displayName"):
            issues.append("displayName missing")
        if manifest.get("author") is None:
            issues.append("author missing")
    # v8.5.3: feature manifest / plugin manifest drift guard
    feat = None
    if isinstance(manifest, dict):
        fpath = _abs(root, "modules/features.json")
        if not os.path.isfile(fpath):
            issues.append("feature manifest missing: modules/features.json")
        else:
            try:
                feat = load_json(fpath)
            except (OSError, ValueError) as exc:
                issues.append("feature manifest unreadable: " + type(exc).__name__)
        if isinstance(feat, dict):
            base_ver = str(manifest.get("version", "")).split("+")[0]
            pkg_name = str(manifest.get("name", ""))
            if feat.get("schemaVersion") != "allways-features/1":
                issues.append("features.json schemaVersion must be allways-features/1")
            if feat.get("pluginIdentifier") != pkg_name:
                issues.append("features.json pluginIdentifier %s != %s" % (feat.get("pluginIdentifier"), pkg_name))
            if str(feat.get("pluginVersion")) != base_ver:
                issues.append("features.json pluginVersion %s != %s" % (feat.get("pluginVersion"), base_ver))
            presets = feat.get("presets") or {}
            for key in ("defaultPreset", "recommendedPreset"):
                if key in feat and feat[key] not in presets:
                    issues.append("features.json %s %s not in presets" % (key, feat[key]))
    status = "FAIL" if issues else "PASS"
    detail = ("manifest v%s · license MIT · %d keywords" % (state.get("version", "?"),
                                                           len(manifest.get("keywords", [])) if isinstance(manifest, dict) else 0))
    if not issues and isinstance(feat, dict):
        feats = feat.get("features") or []
        detail += " · feature gate %d (%d fixed + %d optional)" % (
            len(feats),
            sum(1 for f in feats if f.get("tier") == "fixed"),
            sum(1 for f in feats if f.get("tier") == "optional"))
    if issues:
        detail = "; ".join(issues)
    return {
        "id": "manifest", "name": "插件清单与元数据", "nameEn": "Plugin manifest & metadata",
        "weight": 15, "status": status, "detail": detail, "detailEn": detail,
        "evidence": [".codebuddy-plugin/plugin.json"],
    }


def check_skill_manifest(root, state):
    """Standalone skill package: version.json + SKILL.md frontmatter consistency."""
    issues = []
    version = ""
    try:
        meta = load_json(_abs(root, "version.json"))
    except (OSError, ValueError) as exc:
        meta = None
        issues.append("version.json unreadable: " + type(exc).__name__)
    if isinstance(meta, dict):
        version = str(meta.get("version", "")).split("+")[0]
        state["version"] = version
        state["pluginName"] = str(meta.get("name", ""))
        if not state["pluginName"]:
            issues.append("version.json name missing")
    if version and not re.match(r"^\d+\.\d+\.\d+$", version):
        issues.append("version must be semver")
    elif not version and meta is None:
        pass
    elif not version:
        issues.append("version.json version missing")
    text = _read_text(root, "SKILL.md")
    fm = parse_frontmatter(text) if text else {}
    if not fm:
        issues.append("SKILL.md frontmatter missing or unreadable")
    else:
        if not fm.get("name"):
            issues.append("SKILL.md name missing")
        desc = str(fm.get("description") or fm.get("summary") or "")
        if len(desc.strip()) < 40:
            issues.append("SKILL.md description missing or too short")
        fm_ver = str(fm.get("version") or "").lstrip("v")
        if fm_ver and version and fm_ver != version:
            issues.append("SKILL.md version %s != version.json %s" % (fm.get("version"), version))
    status = "FAIL" if issues else "PASS"
    detail = "; ".join(issues) if issues else (
        "skill v%s · name %s · SKILL.md frontmatter consistent" % (version, state.get("pluginName", "?")))
    return {
        "id": "manifest", "name": "技能清单与元数据", "nameEn": "Skill manifest & metadata",
        "weight": 15, "status": status, "detail": detail, "detailEn": detail,
        "evidence": ["version.json", "SKILL.md"],
    }


def check_skill_bundle(root, state):
    """Standalone skill package: required scripts, modules, profiles and references are bundled."""
    issues = []
    for rel in SKILL_SCRIPTS:
        if not os.path.isfile(_abs(root, rel)):
            issues.append("missing " + rel)
    for rel in SKILL_BUNDLE:
        if not os.path.isfile(_abs(root, rel)):
            issues.append("missing " + rel)
    mod_dir = _abs(root, "modules")
    mods = sorted(f for f in os.listdir(mod_dir) if f.endswith(".py")) if os.path.isdir(mod_dir) else []
    if len(mods) < 10:
        issues.append("modules/*.py incomplete (%d)" % len(mods))
    ref_dir = _abs(root, "references")
    refs = sorted(f for f in os.listdir(ref_dir) if f.endswith(".md")) if os.path.isdir(ref_dir) else []
    if len(refs) < 3:
        issues.append("references/*.md incomplete (%d)" % len(refs))
    status = "FAIL" if issues else "PASS"
    detail = ("%d scripts · %d modules · %d references bundled" % (len(SKILL_SCRIPTS), len(mods), len(refs))
              if not issues else "; ".join(issues[:6]))
    return {
        "id": "skill_bundle", "name": "独立技能包完整度", "nameEn": "Standalone skill bundle",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": list(SKILL_SCRIPTS) + ["modules/README.md", "profiles/industries.json"],
    }


def check_entrypoints(root, state):
    """Standalone skill package: shipped scripts parse and expose the expected CLI contract (static, no exec)."""
    issues = []
    py_files = []
    for sub in ("scripts", "modules"):
        d = _abs(root, sub)
        if os.path.isdir(d):
            py_files.extend(os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".py"))
    parsed = 0
    for p in py_files:
        try:
            with open(p, encoding="utf-8") as f:
                ast.parse(f.read(), filename=os.path.relpath(p, root))
            parsed += 1
        except (OSError, SyntaxError, ValueError) as exc:
            issues.append("parse %s: %s" % (os.path.basename(p), type(exc).__name__))
    for rel in ("scripts/six_check.py", "scripts/render_dashboard.py", "scripts/verify_audit.py"):
        src = _read_text(root, rel)
        if src is None:
            issues.append("missing " + rel)
            continue
        try:
            tree = ast.parse(src)
        except SyntaxError:
            issues.append("syntax error " + rel)
            continue
        top_names = set()
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                top_names.add(n.name)
            elif isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        top_names.add(t.id)
        has_argparse = any(
            isinstance(n, ast.Import) and any(a.name == "argparse" for a in n.names)
            for n in tree.body)
        if not has_argparse:
            issues.append("%s does not import argparse" % rel)
        if rel.endswith("six_check.py"):
            ids = None
            for n in tree.body:
                if isinstance(n, ast.Assign) and any(
                        isinstance(t, ast.Name) and t.id == "CHECK_IDS" for t in n.targets):
                    try:
                        ids = ast.literal_eval(n.value)
                    except (ValueError, SyntaxError):
                        ids = None
            if not isinstance(ids, (tuple, list)) or len(ids) != 6:
                issues.append("six_check CHECK_IDS != 6")
            if "PLUGIN_VERSION" not in top_names:
                issues.append("six_check PLUGIN_VERSION missing")
        elif rel.endswith("render_dashboard.py"):
            if not ({"PLUGIN_VERSION", "VERSION"} & top_names):
                issues.append("render_dashboard has no version constant")
        elif not any(isinstance(n, ast.Import) and any(a.name == "hashlib" for a in n.names)
                     for n in tree.body):
            issues.append("%s does not import hashlib" % rel)
    status = "FAIL" if issues else "PASS"
    detail = ("%d files parse · 3 scripts argparse + CHECK_IDS=6" % parsed) if not issues else "; ".join(issues[:6])
    return {
        "id": "entrypoints", "name": "脚本入口与契约", "nameEn": "Script entrypoints & contract",
        "weight": 15, "status": status, "detail": detail, "detailEn": detail,
        "evidence": list(SKILL_SCRIPTS),
    }


def check_single_edition(root, state):
    """Strict single-edition release consistency (10 pts), evidence from the package itself.

    Used when detect_profile(root) == 'single': CN/Global main editions and
    per-vendor standalone packages ship one edition only and therefore do not
    carry editions/{cn,global}/overlay.json.
    """
    issues, details = [], []
    expected = str(state.get("version", "?"))
    manifest = state.get("manifest") or {}
    pj_ver = str(manifest.get("version") or "")
    suffix = pj_ver.split("+", 1)[1] if "+" in pj_ver else None
    if suffix and suffix not in ("cn", "global"):
        issues.append("plugin.json version suffix %r not in {cn,global}" % suffix)
    if pj_ver:
        details.append("plugin=%s" % pj_ver)

    try:
        lp = load_json(_abs(root, "marketplace/listing.json"))
        if str(lp.get("pluginVersion")) != expected:
            issues.append("listing pluginVersion %s != %s" % (lp.get("pluginVersion"), expected))
        ed = lp.get("edition")
        if ed not in ("cn", "global"):
            issues.append("listing edition %r not in {cn,global}" % (ed,))
        elif suffix and suffix != ed:
            issues.append("plugin version suffix %s != listing edition %s" % (suffix, ed))
        details.append("edition=%s" % ed)
    except (OSError, ValueError) as exc:
        issues.append("listing.json unreadable (%s)" % type(exc).__name__)
        ed = None

    found_meta = False
    connectors = None
    for name, tag in (("VENDOR.json", "VENDOR.json"), ("RELEASE.json", "RELEASE.json")):
        p = _abs(root, name)
        if not os.path.isfile(p):
            continue
        found_meta = True
        try:
            meta = load_json(p)
            if str(meta.get("pluginVersion")) != expected:
                issues.append("%s pluginVersion %s != %s" % (tag, meta.get("pluginVersion"), expected))
            if tag == "VENDOR.json":
                if meta.get("region"):
                    details.append("region=%s" % meta["region"])
            else:
                if meta.get("edition") and ed and meta["edition"] != ed:
                    issues.append("RELEASE.json edition %s != listing edition %s" % (meta["edition"], ed))
                if meta.get("version") and pj_ver and meta["version"] != pj_ver:
                    issues.append("RELEASE.json version %s != plugin.json %s" % (meta["version"], pj_ver))
                connectors = meta.get("connectors")
                details.append("release=%s" % meta.get("version"))
        except (OSError, ValueError) as exc:
            issues.append("%s unreadable (%s)" % (tag, type(exc).__name__))
    if not found_meta:
        issues.append("neither VENDOR.json nor RELEASE.json present")

    ck = _abs(root, "CHECKSUMS.sha256")
    ok = bad = 0
    if os.path.isfile(ck):
        try:
            with open(ck, encoding="utf-8") as f:
                for ln in f:
                    ln = ln.strip()
                    if not ln:
                        continue
                    parts = ln.split(None, 1)
                    if len(parts) != 2 or not re.match(r"^[0-9a-fA-F]{64}$", parts[0]):
                        bad += 1
                        continue
                    digest, rel = parts[0].lower(), parts[1].strip().lstrip("*")
                    p = _abs(root, rel)
                    if os.path.isfile(p):
                        with open(p, "rb") as fp:
                            actual = hashlib.sha256(fp.read()).hexdigest()
                        if actual == digest:
                            ok += 1
                        else:
                            bad += 1
                    else:
                        bad += 1
            if ok == 0 or bad:
                issues.append("CHECKSUMS %d/%d verified (%d failed)" % (ok, ok + bad, bad))
            else:
                details.append("checksums=%d/%d" % (ok, ok + bad))
        except OSError as exc:
            issues.append("CHECKSUMS unreadable (%s)" % type(exc).__name__)
    else:
        issues.append("CHECKSUMS.sha256 missing")

    mcp_wired = False
    mp = _abs(root, "mcp.json")
    if os.path.isfile(mp):
        try:
            data = load_json(mp)
            args = (((data.get("mcpServers") or {}).get("reconcile") or {}).get("args") or [])
            if not any("mcp/server.py" in str(a) for a in args):
                issues.append("mcp.json does not wire mcp/server.py")
            else:
                mcp_wired = True
                details.append("mcp=wired")
        except (OSError, ValueError) as exc:
            issues.append("mcp.json unreadable (%s)" % type(exc).__name__)
    elif ed == "global":
        issues.append("global edition missing mcp.json")
    else:
        details.append("mcp=not-bundled(cn)")
    if connectors is not None:
        declared = "reconcile" in list(connectors)
        if declared != mcp_wired:
            issues.append("RELEASE.json connectors reconcile=%s != mcp wired=%s" % (declared, mcp_wired))

    detail = ("single-edition profile · " + "; ".join(details)
              + ("; " + "; ".join(issues) if issues else ""))
    return {
        "id": "editions", "name": "单版发行清单一致性", "nameEn": "Single-edition manifest consistency",
        "weight": 10, "status": "FAIL" if issues else "PASS",
        "detail": detail, "detailEn": detail,
        "evidence": [".codebuddy-plugin/plugin.json", "VENDOR.json", "RELEASE.json",
                     "marketplace/listing.json", "CHECKSUMS.sha256", "mcp.json"],
    }


def check_editions(root, state):
    issues = []
    base = state.get("version", "?")
    details = []
    for edition, suffix in (("cn", "cn"), ("global", "global")):
        op = _abs(root, "editions/%s/overlay.json" % edition)
        try:
            ov = load_json(op)
        except (OSError, ValueError) as exc:
            issues.append("%s overlay unreadable (%s)" % (edition, type(exc).__name__))
            continue
        want = "%s+%s" % (base, suffix)
        if ov.get("version") != want:
            issues.append("%s overlay version %s != %s" % (edition, ov.get("version"), want))
        zname = str(ov.get("zipName", ""))
        if base not in zname or not zname.endswith(".zip"):
            issues.append("%s zipName does not carry v%s" % (edition, base))
        if not ov.get("packageDir"):
            issues.append("%s packageDir missing" % edition)
        ext_rel = "editions/%s/%s" % (edition, ov.get("ext", "plugin.ext.json"))
        try:
            ext = load_json(_abs(root, ext_rel))
            if not isinstance(ext, dict) or not ext.get("description") or not ext.get("keywords"):
                issues.append("%s ext manifest incomplete" % edition)
        except (OSError, ValueError) as exc:
            issues.append("%s ext manifest unreadable (%s)" % (edition, type(exc).__name__))
        if edition == "cn":
            excl = ov.get("exclude") or []
            if "mcp.json" not in excl:
                issues.append("cn overlay must exclude mcp.json (skill-only edition)")
        lp = _abs(root, "editions/%s/listing.json" % edition)
        if os.path.isfile(lp):
            try:
                listing = load_json(lp)
                if str(listing.get("pluginVersion")) != base:
                    issues.append("%s listing pluginVersion %s != %s" % (
                        edition, listing.get("pluginVersion"), base))
            except (OSError, ValueError) as exc:
                issues.append("%s listing unreadable (%s)" % (edition, type(exc).__name__))
        details.append("%s=%s" % (edition, ov.get("version", "?")))
    mp = _abs(root, "marketplace/listing.json")
    if os.path.isfile(mp):
        try:
            ml = load_json(mp)
            if str(ml.get("pluginVersion")) != base:
                issues.append("marketplace listing pluginVersion %s != %s" % (ml.get("pluginVersion"), base))
        except (OSError, ValueError) as exc:
            issues.append("marketplace listing unreadable (%s)" % type(exc).__name__)
    try:
        mcp = load_json(_abs(root, "mcp.json"))
        srv = ((mcp.get("mcpServers") or {}).get("reconcile") or {})
        args = srv.get("args") or []
        if not any("mcp/server.py" in str(a) for a in args):
            issues.append("mcp.json does not wire mcp/server.py")
    except (OSError, ValueError, AttributeError) as exc:
        issues.append("mcp.json unreadable (%s)" % type(exc).__name__)
    detail = ("; ".join(details) if details else "no editions parsed") + ("; " + "; ".join(issues) if issues else "")
    return {
        "id": "editions", "name": "双版本清单一致性", "nameEn": "Dual-edition manifest consistency",
        "weight": 10, "status": "FAIL" if issues else "PASS",
        "detail": detail, "detailEn": detail,
        "evidence": ["editions/cn/overlay.json", "editions/global/overlay.json", "mcp.json"],
    }


def check_catalog(root, state, layout="plugin"):
    issues = []
    count = 0
    skipped_mcp = 0
    cat_rel = catalog_rel(root) if layout == "skill" else "modules/catalog/catalog.json"
    try:
        cat = load_json(_abs(root, cat_rel))
    except (OSError, ValueError) as exc:
        cat = None
        issues.append("catalog unreadable (%s)" % type(exc).__name__)
    if isinstance(cat, dict):
        base = state.get("version", "?")
        if str(cat.get("pluginVersion")) != base:
            issues.append("catalog pluginVersion %s != %s" % (cat.get("pluginVersion"), base))
        entries = cat.get("entries")
        if not isinstance(entries, list) or not entries:
            issues.append("catalog entries empty")
            entries = []
        seen = set()
        for e in entries:
            cid = str(e.get("id", ""))
            if not re.match(r"^[a-z0-9][a-z0-9-]{0,40}$", cid) or cid in seen:
                issues.append("bad or duplicate capability id: %s" % cid)
            seen.add(cid)
            for field in ("name", "nameZh", "summary", "summaryZh", "kind", "surface", "status", "entry"):
                if not e.get(field):
                    issues.append("%s missing %s" % (cid or "?", field))
            if e.get("surface") not in ("cli", "mcp"):
                issues.append("%s surface must be cli or mcp" % cid)
            if layout == "skill" and e.get("surface") == "mcp":
                skipped_mcp += 1  # MCP surface ships only in the full plugin / Global edition
                continue
            entry = str(e.get("entry") or "")
            if layout == "skill" and entry.startswith(SKILL_ENTRY_PREFIX):
                entry = entry[len(SKILL_ENTRY_PREFIX):]
            if entry and not os.path.isfile(_abs(root, entry)):
                issues.append("%s entry missing: %s" % (cid, entry))
        count = len(entries)
        state["capabilityCount"] = count
    detail = ("%d capabilities, entries exist" % count) if not issues else "; ".join(issues[:6])
    if not issues and skipped_mcp:
        detail += " · %d MCP entries not bundled in standalone skill" % skipped_mcp
    return {
        "id": "catalog", "name": "能力目录完整性", "nameEn": "Capability catalog integrity",
        "weight": 10, "status": "FAIL" if issues else "PASS",
        "detail": detail, "detailEn": detail,
        "evidence": [cat_rel],
    }


def check_mcp(root, state):
    issues = []
    tools = []
    server_path = _abs(root, "mcp/server.py")
    if not os.path.isfile(server_path):
        issues.append("mcp/server.py missing")
    else:
        try:
            spec = importlib.util.spec_from_file_location("_allways_mcp_probe", server_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            tools = list(getattr(mod, "TOOLS", []))
            server_name = getattr(mod, "SERVER_NAME", "")
            server_version = getattr(mod, "SERVER_VERSION", "")
            handlers = getattr(mod, "HANDLERS", {}) or {}
            if server_name != "six-way-reconcile":
                issues.append("server name %s" % server_name)
            if str(server_version) != state.get("version", "?"):
                issues.append("server version %s != manifest %s" % (server_version, state.get("version")))
            names = [str(t.get("name")) for t in tools]
            if len(names) != len(set(names)):
                issues.append("duplicate MCP tool names")
            for t in tools:
                nm = str(t.get("name"))
                for field in ("title", "description", "inputSchema", "annotations"):
                    if not t.get(field):
                        issues.append("%s missing %s" % (nm, field))
                ann = t.get("annotations") or {}
                if ann.get("openWorldHint") is not False:
                    issues.append("%s openWorldHint must be false" % nm)
                if ann.get("destructiveHint") is not False:
                    issues.append("%s destructiveHint must be false" % nm)
                if not isinstance(ann.get("readOnlyHint"), bool):
                    issues.append("%s readOnlyHint missing" % nm)
                if not isinstance(ann.get("idempotentHint"), bool):
                    issues.append("%s idempotentHint missing" % nm)
                schema = t.get("inputSchema") or {}
                if schema.get("type") != "object":
                    issues.append("%s inputSchema must be an object" % nm)
            if set(handlers) != set(names):
                issues.append("HANDLERS mismatch with TOOLS")
            state["toolCount"] = len(tools)
            state["toolNames"] = names
        except Exception as exc:  # static module import is local and offline
            issues.append("server import failed: %s" % type(exc).__name__)
    detail = ("%d tools · handlers match · openWorldHint=false" % len(tools)) if not issues else "; ".join(issues[:6])
    return {
        "id": "mcp_contract", "name": "MCP 工具契约", "nameEn": "MCP tool contract",
        "weight": 15, "status": "FAIL" if issues else "PASS",
        "detail": detail, "detailEn": detail,
        "evidence": ["mcp/server.py", "mcp.json"],
    }


def check_documentation(root, state, layout="plugin"):
    if layout == "skill":
        return check_skill_documentation(root, state)
    issues = []
    missing = []
    for rel, _role in REQUIRED_DOCS:
        text = _read_text(root, rel)
        if text is None or len(text.strip()) < 40:
            missing.append(rel)
    if missing:
        issues.append("missing/empty docs: " + ", ".join(missing))
    base = state.get("version", "?")
    warns = []
    for rel in ("README.md", "CHANGELOG.md", "skills/six-way-reconcile-dashboard/SKILL.md"):
        text = _read_text(root, rel) or ""
        if base not in text:
            warns.append("%s does not mention v%s" % (rel.split("/")[-1], base))
    lic = _read_text(root, "LICENSE") or ""
    if "MIT License" not in lic or "Permission is hereby granted" not in lic:
        issues.append("LICENSE is not a complete MIT license")
    status = "FAIL" if issues else ("WARN" if warns else "PASS")
    detail = ("%d required docs present; MIT license verified" % len(REQUIRED_DOCS)) if not (issues or warns) else "; ".join(issues + warns)
    return {
        "id": "documentation", "name": "文档与许可证", "nameEn": "Documentation & license",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": [r for r, _ in REQUIRED_DOCS],
    }


def check_skill_documentation(root, state):
    issues = []
    missing = []
    for rel, _role in SKILL_REQUIRED_DOCS:
        text = _read_text(root, rel)
        if text is None or len(text.strip()) < 40:
            missing.append(rel)
    if missing:
        issues.append("missing/empty docs: " + ", ".join(missing))
    base = state.get("version", "?")
    warns = []
    skill_text = _read_text(root, "SKILL.md") or ""
    if base and base not in skill_text:
        warns.append("SKILL.md does not mention v%s" % base)
    lic = _read_text(root, "LICENSE.md") or _read_text(root, "LICENSE") or ""
    if "MIT License" not in lic or "Permission is hereby granted" not in lic:
        issues.append("MIT license text missing (LICENSE.md)")
    status = "FAIL" if issues else ("WARN" if warns else "PASS")
    detail = ("%d required docs present; MIT license verified" % len(SKILL_REQUIRED_DOCS)) if not (issues or warns) else "; ".join(issues + warns)
    return {
        "id": "documentation", "name": "文档与许可证", "nameEn": "Documentation & license",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": [r for r, _ in SKILL_REQUIRED_DOCS] + ["LICENSE.md"],
    }


def check_offline(root, state):
    findings = []
    counts = {"filesScanned": 0, "networkImports": 0, "dynamicCalls": 0,
              "subprocessOutsideAllowlist": 0, "secretLiterals": 0, "sensitiveFiles": 0}
    try:
        import netsec_guard as ng
        src = ng.scan_source(root)
        for k in counts:
            counts[k] = int(src.get(k) or 0)
        findings = list(src.get("findings") or [])
    except Exception as exc:
        return {
            "id": "offline_baseline", "name": "离线安全源码基线", "nameEn": "Offline source baseline",
            "weight": 10, "status": "WARN",
            "detail": "netsec_guard unavailable: " + type(exc).__name__,
            "detailEn": "netsec_guard unavailable: " + type(exc).__name__,
            "evidence": ["modules/netsec_guard.py"],
        }
    high = [f for f in findings if f.get("severity") == "high"]
    med = [f for f in findings if f.get("severity") == "medium"]
    if high:
        status = "FAIL"
    elif med or findings:
        status = "WARN"
    else:
        status = "PASS"
    detail = ("%d files · networkImports=%d · dynamicCalls=%d · subprocessOutside=%d · secretLiterals=%d · sensitiveFiles=%d"
              % (counts["filesScanned"], counts["networkImports"], counts["dynamicCalls"],
                 counts["subprocessOutsideAllowlist"], counts["secretLiterals"], counts["sensitiveFiles"]))
    if findings:
        detail += " · findings=%d (masked)" % len(findings)
    return {
        "id": "offline_baseline", "name": "离线安全源码基线", "nameEn": "Offline source baseline",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": ["modules/netsec_guard.py"],
    }


def check_integrity(root, state, checksums_path):
    if not checksums_path:
        return {
            "id": "integrity_checksums", "name": "发行物校验和", "nameEn": "Artifact checksums",
            "weight": 10, "status": "WARN",
            "detail": "checksums file not supplied", "detailEn": "checksums file not supplied",
            "evidence": [],
        }
    try:
        with open(checksums_path, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
    except OSError as exc:
        return {
            "id": "integrity_checksums", "name": "发行物校验和", "nameEn": "Artifact checksums",
            "weight": 10, "status": "FAIL",
            "detail": "checksums unreadable: " + type(exc).__name__,
            "detailEn": "checksums unreadable: " + type(exc).__name__, "evidence": [],
        }
    ok = bad = 0
    details = []
    for ln in lines:
        parts = ln.split(None, 1)
        if len(parts) != 2 or not re.match(r"^[0-9a-fA-F]{64}$", parts[0]):
            bad += 1
            details.append("malformed line")
            continue
        digest, rel = parts[0].lower(), parts[1].strip().lstrip("*")
        p = rel if os.path.isabs(rel) else _abs(root, rel)
        if not os.path.isfile(p):
            bad += 1
            details.append("missing: %s" % rel)
        elif sha256_file(p) != digest:
            bad += 1
            details.append("mismatch: %s" % rel)
        else:
            ok += 1
    if not lines:
        status = "FAIL"
        detail = "checksums file is empty"
    elif bad:
        status = "FAIL"
        detail = "%d/%d verified · %d failed (%s)" % (ok, ok + bad, bad, "; ".join(details[:4]))
    else:
        status = "PASS"
        detail = "%d/%d checksums verified" % (ok, ok + bad)
    return {
        "id": "integrity_checksums", "name": "发行物校验和", "nameEn": "Artifact checksums",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": [os.path.basename(checksums_path)],
    }


def check_tests(tests_path):
    if not tests_path:
        return {
            "id": "tests_evidence", "name": "测试证据", "nameEn": "Test evidence",
            "weight": 10, "status": "WARN",
            "detail": "tests evidence not supplied", "detailEn": "tests evidence not supplied",
            "evidence": [],
        }
    try:
        with open(tests_path, encoding="utf-8") as f:
            raw = f.read()
    except OSError as exc:
        return {
            "id": "tests_evidence", "name": "测试证据", "nameEn": "Test evidence",
            "weight": 10, "status": "FAIL",
            "detail": "tests evidence unreadable: " + type(exc).__name__,
            "detailEn": "tests evidence unreadable: " + type(exc).__name__, "evidence": [],
        }
    total = passed = failed = errors = None
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            total = data.get("total", data.get("tests", data.get("count")))
            failed = data.get("failed", data.get("failures", 0))
            errors = data.get("errors", 0)
            passed = data.get("passed")
            total = int(total) if total is not None else None
            failed = int(failed or 0)
            errors = int(errors or 0)
            if passed is None and total is not None:
                passed = total - failed - errors
            passed = int(passed) if passed is not None else None
    except (ValueError, TypeError):
        m = re.search(r"Ran\s+(\d+)\s+tests?", raw)
        if m:
            total = int(m.group(1))
            if re.search(r"(?m)^OK\b", raw):
                failed, errors, passed = 0, 0, total
            else:
                fm = re.search(r"failures=(\d+)", raw)
                em = re.search(r"errors=(\d+)", raw)
                failed = int(fm.group(1)) if fm else 0
                errors = int(em.group(1)) if em else 0
                passed = max(0, total - failed - errors)
    if total is None or passed is None:
        status, detail = "FAIL", "tests evidence not parseable (expect JSON total/passed or unittest output)"
    elif total <= 0:
        status, detail = "FAIL", "tests total must be > 0"
    elif failed or errors or passed != total:
        status = "FAIL"
        detail = "%d/%d passed · failed=%d · errors=%d" % (passed, total, failed or 0, errors or 0)
    else:
        status = "PASS"
        detail = "%d/%d passed" % (passed, total)
    return {
        "id": "tests_evidence", "name": "测试证据", "nameEn": "Test evidence",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": [os.path.basename(tests_path)],
    }


def check_hygiene(root):
    bad, caches = [], 0
    for dirpath, dirnames, names in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in (".git", "node_modules", ".allways_ctx"))
        for d in list(dirnames):
            if d == "__pycache__":
                caches += 1
        for name in sorted(names):
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
            if name == ".DS_Store" or SENSITIVE.search(rel):
                bad.append(rel)
            elif name.endswith(".pyc"):
                caches += 1
    if bad:
        status = "FAIL"
        detail = "hygiene violations: " + ", ".join(bad[:6])
    else:
        status = "PASS"
        detail = "no .DS_Store / sensitive files · %d cache artifacts excluded from packages" % caches
    return {
        "id": "hygiene", "name": "包体卫生", "nameEn": "Package hygiene",
        "weight": 10, "status": status, "detail": detail, "detailEn": detail,
        "evidence": [],
    }


def grade_of(score):
    if score >= 95:
        return "A+"
    if score >= 85:
        return "A"
    if score >= 70:
        return "B"
    if score >= 55:
        return "C"
    return "D"


def audit(root, locale="zh", checksums_path=None, tests_path=None):
    root = os.path.abspath(root)
    layout = detect_layout(root)
    state = {}
    if layout == "skill":
        checks = [
            check_manifest(root, state, layout),
            check_skill_bundle(root, state),
            check_catalog(root, state, layout),
            check_entrypoints(root, state),
            check_documentation(root, state, layout),
            check_offline(root, state),
            check_integrity(root, state, checksums_path),
            check_tests(tests_path),
            check_hygiene(root),
        ]
    else:
        checks = [
            check_manifest(root, state, layout),
            (check_single_edition(root, state) if detect_profile(root) == "single"
             else check_editions(root, state)),
            check_catalog(root, state, layout),
            check_mcp(root, state),
            check_documentation(root, state, layout),
            check_offline(root, state),
            check_integrity(root, state, checksums_path),
            check_tests(tests_path),
            check_hygiene(root),
        ]
    passed = sum(1 for c in checks if c["status"] == "PASS")
    warned = sum(1 for c in checks if c["status"] == "WARN")
    failed = sum(1 for c in checks if c["status"] == "FAIL")
    earned = sum(c["weight"] * (1.0 if c["status"] == "PASS" else (0.5 if c["status"] == "WARN" else 0.0))
                 for c in checks)
    total_weight = sum(c["weight"] for c in checks) or 100
    score = round(earned * 100.0 / total_weight, 1)
    if failed:
        verdict = "blocked"
    elif warned:
        verdict = "conditional"
    else:
        verdict = "ready"
    missing = []
    for c in checks:
        if c["status"] == "WARN":
            if c["id"] == "integrity_checksums":
                missing.append("checksums")
            elif c["id"] == "tests_evidence":
                missing.append("tests")
            else:
                missing.append(c["id"])
    evidence = []
    for rel, role in evidence_files(root, layout):
        p = _abs(root, rel)
        if os.path.isfile(p):
            evidence.append({"path": rel, "role": role, "bytes": os.path.getsize(p),
                             "sha256": sha256_file(p)})
    return {
        "schema": SCHEMA,
        "tool": "release_readiness",
        "plugin": "six-way-reconcile",
        "layout": layout,
        "version": state.get("version", "?"),
        "license": "MIT",
        "locale": "en" if locale == "en" else "zh",
        "verdict": verdict,
        "score": score,
        "grade": grade_of(score),
        "passed": passed, "warn": warned, "failed": failed, "checkCount": len(checks),
        "toolCount": state.get("toolCount"),
        "capabilityCount": state.get("capabilityCount"),
        "missingEvidence": missing,
        "checks": checks,
        "evidenceIndex": evidence,
        "boundary": ("self-assessment and evidence-collection aid only; not a certification, legal opinion, "
                     "penetration test or marketplace approval; no network; supplied test/checksum files "
                     "remain the caller's evidence, missing evidence yields WARN"),
    }


def render_md(rep):
    zh = rep["locale"] != "en"
    L = []
    L += [("# 发行就绪度与合规证据包" if zh else "# Release Readiness & Compliance Evidence Pack"), "",
          "**AllWays Reconcile Board** · v%s · schema `%s`" % (rep["version"], rep["schema"]), "",
          ("> 自评与证据归集工具，不构成认证、法律意见、渗透测试或任何市场官方审批；缺失证据只记 WARN，不伪造 PASS。"
           if zh else
           "> Self-assessment and evidence-collection aid only; not a certification, legal opinion, penetration test or marketplace approval; missing evidence yields WARN, never a fabricated PASS."), "",
          ("## 结论：%s · %.1f / 100 · %s" if zh else "## Verdict: %s · %.1f / 100 · %s") % (
              rep["verdict"], rep["score"], rep["grade"]), "",
          "| %s | %s |" % (("指标", "值") if zh else ("Metric", "Value")), "|---|---|",
          "| %s | **%d PASS / %d WARN / %d FAIL** |" % (("检查项" if zh else "Checks"),
                                                       rep["passed"], rep["warn"], rep["failed"]),
          "| %s | %s |" % (("插件版本" if zh else "Plugin version"), rep["version"]),
          "| %s | %s |" % (("包体形态" if zh else "Package layout"), rep.get("layout", "plugin")),
          "| %s | %s |" % (("MCP 工具数" if zh else "MCP tools"), rep.get("toolCount") or "-"),
          "| %s | %s |" % (("能力目录条数" if zh else "Catalog capabilities"), rep.get("capabilityCount") or "-"),
          "| %s | %s |" % (("缺失外部证据" if zh else "Missing evidence"),
                           ", ".join(rep.get("missingEvidence") or []) or "-"),
          ""]
    L += [("## 一、检查结果" if zh else "## 1. Check results"), "",
          "| %s | %s | %s | %s |" % (("检查项", "权重", "状态", "说明") if zh else ("Check", "Weight", "Status", "Detail")),
          "|---|---|---|---|"]
    for c in rep["checks"]:
        label = c["name"] if zh else c["nameEn"]
        detail = c["detail"] if zh else c["detailEn"]
        L.append("| %s (`%s`) | %d | **%s** | %s |" % (label, c["id"], c["weight"], c["status"],
                                                      str(detail).replace("|", "\\|")))
    L += ["", ("## 二、证据索引" if zh else "## 2. Evidence index"), "",
          "| %s | %s | %s | %s |" % (("角色", "文件", "字节", "SHA-256") if zh else ("Role", "File", "Bytes", "SHA-256")),
          "|---|---|---|---|"]
    for e in rep["evidenceIndex"]:
        L.append("| %s | `%s` | %d | `%s` |" % (e["role"], e["path"], e["bytes"], e["sha256"]))
    if not rep["evidenceIndex"]:
        L.append("| - | - | 0 | - |")
    warn = [c for c in rep["checks"] if c["status"] != "PASS"]
    L += ["", ("## 三、后续动作" if zh else "## 3. Follow-up actions"), ""]
    if warn:
        for c in warn:
            label = c["name"] if zh else c["nameEn"]
            L.append("- **%s** (`%s`, %s): %s" % (label, c["id"], c["status"],
                                                   c["detail"] if zh else c["detailEn"]))
    else:
        L.append("- " + ("全部检查通过；仍建议由发布主体保留本证据包与原始测试/校验和文件备查。" if zh else
                         "All checks passed; keep this pack together with the original test/checksum files for records."))
    L += ["", ("## 四、边界声明" if zh else "## 4. Boundary"), "",
          "- " + ("本报告是本地确定性自检，不联网、不上传、不替代官方审核或法律意见；分值只反映已提供证据下的包体就绪度，不代表任何市场收录结果。" if zh else
                 "Local deterministic self-check; no network, no upload, no substitute for official review or legal advice; the score reflects package readiness under the supplied evidence only and does not represent any marketplace listing result."),
          "- " + ("边界：无网络、零凭据、零遥测。" if zh else "No network, no credentials, no telemetry."), ""]
    return "\n".join(L)


def write_zip(zip_path, files):
    """files: list of (arcname, path_or_bytes)."""
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arc, src in files:
            data = src if isinstance(src, (bytes, bytearray)) else open(src, "rb").read()
            info = zipfile.ZipInfo(arc, date_time=ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Release readiness & compliance evidence pack")
    ap.add_argument("root", nargs="?", default=ROOT, help="Plugin package root (default: bundled plugin root)")
    ap.add_argument("--out-dir", default=None,
                    help="Directory for outputs (default: isolated temp dir; never the audited root)")
    ap.add_argument("--out", default=None, help="Output prefix (plain filename; defaults by locale)")
    ap.add_argument("--locale", choices=("zh", "en"), default="zh")
    ap.add_argument("--checksums", default=None, help="sha256sum-style checksums file to verify")
    ap.add_argument("--tests", default=None, help="Test evidence JSON or unittest output text")
    ap.add_argument("--zip", action="store_true", help="Also write a deterministic evidence ZIP")
    ap.add_argument("--json", action="store_true", help="Print the JSON report to stdout")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print("ERROR: root directory does not exist: %s" % root, file=sys.stderr)
        return 2
    if args.out_dir is None:
        out_dir = tempfile.mkdtemp(prefix="allways-release-evidence-")
    else:
        out_dir = os.path.abspath(args.out_dir)
        if out_dir == root:
            print("ERROR: --out-dir must not equal the audited root (prevents source-tree contamination)",
                  file=sys.stderr)
            return 2
    if not os.path.isdir(out_dir):
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError as exc:
            print("ERROR: cannot create out dir: %s" % exc, file=sys.stderr)
            return 2
    prefix = args.out or (PREFIX_EN if args.locale == "en" else PREFIX_ZH)
    if os.path.isabs(prefix) or "/" in prefix or "\\" in prefix or prefix.startswith("."):
        print("ERROR: --out must be a plain filename prefix", file=sys.stderr)
        return 2
    for label, p in (("checksums", args.checksums), ("tests", args.tests)):
        if p is not None and not os.path.isfile(p):
            print("ERROR: %s file not found: %s" % (label, p), file=sys.stderr)
            return 2
    rep = audit(root, args.locale, args.checksums, args.tests)
    md_path = os.path.join(out_dir, prefix + ".md")
    json_path = os.path.join(out_dir, prefix + ".json")
    md_text = render_md(rep)
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_text)
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
        f.write("\n")
    if args.zip:
        zpath = os.path.join(out_dir, prefix + ".zip")
        items = [("evidence-pack/" + prefix + ".md", md_path),
                 ("evidence-pack/" + prefix + ".json", json_path)]
        base = os.path.basename(root)
        for e in rep["evidenceIndex"]:
            items.append(("evidence-pack/%s/%s" % (base, e["path"]), _abs(root, e["path"])))
        write_zip(zpath, items)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print("RELEASE READINESS %s | %.1f/100 %s | %d PASS / %d WARN / %d FAIL | tools=%s capabilities=%s" % (
            rep["verdict"].upper(), rep["score"], rep["grade"], rep["passed"], rep["warn"], rep["failed"],
            rep.get("toolCount"), rep.get("capabilityCount")))
        print("written: %s, %s%s" % (prefix + ".md", prefix + ".json",
                                      (", " + prefix + ".zip") if args.zip else ""))
    return 1 if rep["verdict"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
