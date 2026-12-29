#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AllWays Reconcile Board — cross-industry, six-dimension reconciliation (v7).

Universal core (industry-agnostic): connection, entity index, asset integrity,
reports, scope layers, ownership & compliance. Industry profiles supply key
fields and aliases (`entityKeyFields` / `entityKeyAliases` / `entityKeyNames`),
detection globs, file-role globs, layer labels, ledgers and P0-P2 platform API
suggestions; music is the first verified category, nine verticals are `tested`
against bundled synthetic fixtures (not a customer-site certification).

v7.0.0 makes the six checks evidence-backed and industry-complete:
  * composite primary keys (field tuples) and declared-key aliases;
  * missing evidence (inventory, ownership doc, asset inventory) becomes WARN
    instead of PASS, and an empty workspace can no longer produce any PASS;
  * reverse manifest check (index -> physical file) reports ghost entries;
  * recursive file discovery with profile `files` roles and a stdlib XLSX reader;
  * scored industry detection with ambiguity candidates and JSON `industry` field;
  * declarative amount/quantity reconciliation and date-limit rules (`--rules`
    or workspace `reconcile_rules.json`), reporting every variance and writing
    `六相符_金额勾稽差异.csv`;
  * `--redact` masks entity keys and account name in every output; `--sample`
    marks reports as sample data; 0-byte assets and OFD/XML/EML/CSV/JSON magic
    headers are validated.

Read-only on source data. Writes only declared reports, a chained audit log and
an optional variance CSV inside the workspace. No network access, no
subprocesses, no credential handling, EXCEPT the explicit opt-in one-click
update actions (--check-update / --update / --rollback-update / --update-bridge),
which run before reconciliation and are implemented in modules/updater.py
(checked HTTPS allowlist, checksum verified, backup kept). Plugin version comes
from .codebuddy-plugin/plugin.json (single source of truth).

Exit codes: 0 ok; 1 FAIL (or WARN under --strict, or drift under
--fail-on-drift); 2 invalid workspace / unreadable --rules path.
"""
import argparse
import csv
import datetime
import fnmatch
import glob
import hashlib
import json
import os
import sys
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MODULES = os.path.join(ROOT, "modules")
if MODULES not in sys.path:
    sys.path.insert(0, MODULES)
try:
    import xlsx_lite
except Exception:  # pragma: no cover - adapter is shipped; stay graceful if removed
    xlsx_lite = None
try:
    import reconcile_rules as RR
except Exception:  # pragma: no cover
    RR = None
try:
    import netsec_guard as NS
except Exception:  # pragma: no cover
    NS = None


def _manifest_version():
    for rel in (os.path.join(".codebuddy-plugin", "plugin.json"), "version.json"):
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                return str(json.load(f).get("version", "0.0.0")).split("+")[0]
        except (OSError, ValueError):
            continue
    return "0.0.0"


PLUGIN_VERSION = _manifest_version()
POLICY_VERSION = "six-way-2.0"
CHECK_IDS = ("D1.connection", "D2.entity_index", "D3.asset_integrity",
             "D4.reports", "D5.scope_layers", "D6.ownership")
SELF = {"六相符_逐项核对.csv", "六相符_同步看板.md", "六相符_看板.html",
        "_six_check_summary.json", "六相符_审计日志.jsonl",
        "_six_check_baseline.json", "六相符_金额勾稽差异.csv",
        "六相符_网络安全体检.md"}
# Renderer artifacts: HTML reports written by render_dashboard.py / render_insight.py.
# They are derived views over registered assets, never source ledger files, so
# re-rendering a board must not count as an unregistered "missing" file (nor as a
# ghost entry once the board is deleted). Matched on the basename only.
SELF_PATTERNS = ("insight_board_*.html", "insight-*.html", "six_way_dashboard_*.html",
                 "T0数据洞察*.html", "六相符_看板*.html")


def _is_self(rel):
    name = os.path.basename(str(rel).replace("\\", "/"))
    return name in SELF or any(fnmatch.fnmatchcase(name, pat) for pat in SELF_PATTERNS)
BASELINE_FILE = "_six_check_baseline.json"
IGNORE_DIRS = {".workbuddy", "__pycache__", ".codebuddy-plugin", ".git", ".allways_ctx"}
PROFILE_FILE = os.path.join(ROOT, "profiles", "industries.json")


def parse_args():
    p = argparse.ArgumentParser(description="Cross-industry six-way reconciliation check")
    p.add_argument("workspace", nargs="?", default=".", help="Workspace directory to reconcile")
    p.add_argument("--deep", action="store_true", help="Also compute SHA-256 for registered assets")
    p.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as FAIL (CI gate)")
    p.add_argument("--format", choices=("md", "csv", "json"), default="md", help="Report output format")
    p.add_argument("--locale", choices=("zh", "en"), default="zh", help="Report language")
    p.add_argument("--industry", default="auto", help="Industry profile key, 'universal' or 'auto'")
    p.add_argument("--redact", action="store_true",
                   help="Mask entity keys and account name (SHA-256 prefix) in all outputs")
    p.add_argument("--sample", action="store_true",
                   help="Mark reports as SAMPLE DATA (workflow validation, not a certificate)")
    p.add_argument("--security-report", action="store_true",
                   help="Write 六相符_网络安全体检.md (source baseline + workspace PII/secret scan, masked)")
    p.add_argument("--rules", default=None,
                   help="Reconciliation rule JSON inside the workspace (default: auto-detect reconcile_rules.json)")
    p.add_argument("--no-audit", action="store_true", help="Skip chained audit log append")
    p.add_argument("--save-baseline", action="store_true",
                   help="Write _six_check_baseline.json snapshot for later drift comparison")
    p.add_argument("--compare-baseline", action="store_true",
                   help="Compare this run against _six_check_baseline.json and report drift")
    p.add_argument("--fail-on-drift", action="store_true",
                   help="Exit 1 when --compare-baseline finds new FAIL or new WARN versus the baseline")
    p.add_argument("--check-update", action="store_true",
                   help="One-click update (read-only step): compare the local version with the latest published release")
    p.add_argument("--update", action="store_true",
                   help="One-click update: check, download, verify checksum, back up, replace and re-validate the plugin")
    p.add_argument("--update-dry-run", action="store_true",
                   help="One-click update dry run: check + report the planned source/asset, no download, no writes")
    p.add_argument("--rollback-update", action="store_true",
                   help="Restore the plugin files from the most recent update backup")
    p.add_argument("--rollback-to", default=None, metavar="VERSION",
                   help="With --rollback-update: restore a specific backup version (see --list-backups)")
    p.add_argument("--list-backups", action="store_true",
                   help="List available update backups (newest last)")
    p.add_argument("--target-version", default=None, metavar="VERSION",
                   help="With --update: update (or with --allow-downgrade, downgrade) to this exact version")
    p.add_argument("--allow-downgrade", action="store_true",
                   help="With --update --target-version: allow installing an older version")
    p.add_argument("--update-bridge", action="store_true",
                   help="Start the local-only (127.0.0.1) update bridge used by the board's one-click update button")
    p.add_argument("--bridge-port", type=int, default=47653,
                   help="Port for --update-bridge (default 47653; next 9 ports are tried if busy)")
    p.add_argument("--open-board", default=None,
                   help="With --update-bridge: serve and open this board HTML file (http://127.0.0.1:<port>/board)")
    p.add_argument("--update-source", choices=("auto", "github", "npm"), default="auto",
                   help="Release source for --check-update / --update (default: auto = GitHub Releases for zip installs — CN zip for +cn, global zip for +global — and the npm registry for npm-installed copies)")
    return p.parse_args()


A = parse_args()
if A.check_update or A.update or A.update_dry_run or A.rollback_update or A.update_bridge or A.list_backups or A.rollback_to:
    # Opt-in update actions short-circuit before any workspace reconciliation.
    # Only modules/updater.py touches the network (fixed HTTPS allowlist) and
    # only here, when the user explicitly asks for it.
    try:
        import updater as UPD
    except Exception as _exc:  # pragma: no cover
        print("ERROR: updater module unavailable: %s" % _exc, file=sys.stderr)
        sys.exit(2)
    if A.update_bridge:
        sys.exit(UPD.serve_bridge(ROOT, port=A.bridge_port, open_board=A.open_board))
    try:
        if A.list_backups:
            _rows = UPD.list_backups(ROOT)
            if A.format == "json":
                print(json.dumps({"ok": True, "backups": _rows}, ensure_ascii=False, indent=2))
            else:
                print(UPD.format_backups(_rows, locale=A.locale))
            sys.exit(0)
        if A.rollback_update or A.rollback_to:
            res = UPD.rollback(ROOT, to=A.rollback_to)
        elif A.update or A.update_dry_run:
            res = UPD.apply(ROOT, source=A.update_source, dry_run=bool(A.update_dry_run),
                            target_version=A.target_version, allow_downgrade=A.allow_downgrade)
        else:
            res = UPD.check(ROOT, source=A.update_source)
    except Exception as _exc:
        print("ERROR: %s" % _exc, file=sys.stderr)
        sys.exit(1)
    if A.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(UPD.format_result(res, locale=A.locale))
    if A.check_update and not (A.update or A.update_dry_run) and res.get("ok") and res.get("updateAvailable"):
        sys.exit(10)
    sys.exit(0 if res.get("ok") else 1)
T0 = time.perf_counter()
BASE = os.path.abspath(A.workspace)
BASE_DISPLAY = os.path.normpath(A.workspace) if not os.path.isabs(A.workspace) else BASE
if not os.path.isdir(BASE):
    print(f"ERROR: workspace does not exist or is not a directory: {BASE}", file=sys.stderr)
    sys.exit(2)

NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
STAMP = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
ZH_OUT = A.locale == "zh"


def _t(zh, en):
    return zh if ZH_OUT else en


# ---------------------------------------------------------------- magic headers
def _xml_head(h):
    s = h.lstrip(b"\xef\xbb\xbf \t\r\n")
    return s.startswith(b"<?xml") or s.startswith(b"<")


def _eml_head(h):
    s = h.lstrip(b"\xef\xbb\xbf \t\r\n")
    heads = (b"From ", b"From:", b"Return-Path:", b"Received:", b"Date:", b"Subject:",
             b"Message-ID:", b"MIME-Version:", b"To:", b"Delivered-To:", b"Content-Type:")
    return any(s.startswith(x) for x in heads)


def _csv_head(h):
    try:
        text = h.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = h.decode("gb18030")
        except UnicodeDecodeError:
            return False
    first = next((ln for ln in text.splitlines() if ln.strip()), "")
    return bool(first) and any(sep in first for sep in (",", "\t", ";"))


def _json_head(h):
    s = h.lstrip(b"\xef\xbb\xbf \t\r\n")
    return s.startswith(b"{") or s.startswith(b"[")


# Magic-header rules for common asset types (extension -> validator on first 512 bytes)
ASSET_MAGIC = {
    "wav": lambda h: h[:4] == b"RIFF" and h[8:12] == b"WAVE",
    "mp3": lambda h: h[:3] == b"ID3" or h[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2", b"\xff\xfa"),
    "png": lambda h: h[:8] == b"\x89PNG\r\n\x1a\n",
    "jpg": lambda h: h[:3] == b"\xff\xd8\xff",
    "jpeg": lambda h: h[:3] == b"\xff\xd8\xff",
    "gif": lambda h: h[:6] in (b"GIF87a", b"GIF89a"),
    "pdf": lambda h: h[:5] == b"%PDF-",
    "zip": lambda h: h[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
    "xlsx": lambda h: h[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
    "docx": lambda h: h[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
    "pptx": lambda h: h[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
    "ofd": lambda h: h[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
    "mp4": lambda h: h[4:8] == b"ftyp",
    "m4a": lambda h: h[4:8] == b"ftyp",
    "flac": lambda h: h[:4] == b"fLaC",
    "ogg": lambda h: h[:4] == b"OggS",
    "xml": _xml_head,
    "eml": _eml_head,
    "csv": _csv_head,
    "json": _json_head,
}


# ---------------------------------------------------------------- basic helpers
def rd_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def raw_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def raw_table(path):
    """Raw cell rows for CSV or XLSX (XLSX needs the bundled stdlib adapter)."""
    if os.path.splitext(path)[1].lower() == ".xlsx":
        if xlsx_lite is None:
            raise RuntimeError("xlsx adapter unavailable")
        return xlsx_lite.read_sheet(path)
    return raw_csv(path)


def table(path):
    """Return (header, rows, error) for a CSV/XLSX table; rows are dicts."""
    try:
        raw = raw_table(path)
    except Exception as exc:
        return [], [], "%s: %s" % (type(exc).__name__, exc)
    if not raw:
        return [], [], None
    header = [str(h).strip() for h in raw[0]]
    rows = []
    for r in raw[1:]:
        if not any(str(x).strip() for x in r):
            continue
        rows.append({header[i]: (r[i] if i < len(r) else "") for i in range(len(header))})
    return header, rows, None


def safe_join(rel):
    """Resolve a relative path and confirm it stays inside BASE."""
    if not rel or os.path.isabs(rel):
        return None
    p = os.path.realpath(os.path.join(BASE, rel))
    root = os.path.realpath(BASE)
    if p != root and not p.startswith(root + os.sep):
        return None
    return p


def resolve_near(rel, near_dirs):
    """Resolve a registered relative path against the table's dir first, then BASE."""
    if not rel or os.path.isabs(rel):
        return None
    root = os.path.realpath(BASE)
    for d in near_dirs:
        if not d:
            continue
        p = os.path.realpath(os.path.join(d, rel))
        if p != root and not p.startswith(root + os.sep):
            continue
        if os.path.isfile(p):
            return p
    return safe_join(rel)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


_DIGEST_CACHE = {}


def digest_of(path):
    """SHA-256 with per-run cache so deep mode hashes a shared asset only once."""
    if path not in _DIGEST_CACHE:
        _DIGEST_CACHE[path] = sha256_file(path)
    return _DIGEST_CACHE[path]


def to_int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- redaction
SENSITIVE = set()
REDACT = bool(A.redact)
SAMPLE = bool(A.sample)


def add_sensitive(value):
    value = str(value if value is not None else "").strip()
    if len(value) >= 2:
        SENSITIVE.add(value)


def mask_token(value):
    return "••" + hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]


def redact_text(text):
    if not REDACT or not isinstance(text, str) or not text:
        return text
    out = text
    for tok in sorted(SENSITIVE, key=len, reverse=True):
        if tok in out:
            out = out.replace(tok, mask_token(tok))
    return out


# ---------------------------------------------------------------- discovery
_WALK_CACHE = {}


def _walk_entries():
    if "v" not in _WALK_CACHE:
        out = []
        for root, dirs, names in os.walk(BASE):
            dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
            rel_root = os.path.relpath(root, BASE)
            if rel_root == ".":
                continue
            depth = rel_root.count(os.sep) + 1
            for n in sorted(names):
                out.append((depth, os.path.relpath(os.path.join(root, n), BASE).replace(os.sep, "/"),
                            os.path.join(root, n), n))
        out.sort(key=lambda x: (x[0], x[1]))
        _WALK_CACHE["v"] = out
    return _WALK_CACHE["v"]


def _variants(patterns):
    out = []
    for pi, pat in enumerate(patterns):
        if not isinstance(pat, str) or not pat.strip():
            continue
        out.append((pi, 0, pat))
        if pat.lower().endswith(".csv"):
            out.append((pi, 1, pat[:-4] + ".xlsx"))
    return out


def _find(patterns, exclude=()):
    """Find a file by glob: top-level matches first (pattern order), then subdirs.

    A ``*.csv`` pattern also tries the same name with ``.xlsx`` (the bundled
    reader handles it). Subdirectories are searched recursively, shallowest first.
    """
    ex = {os.path.abspath(x) for x in exclude if x}
    variants = _variants(patterns)
    for _pi, _vi, v in variants:
        if os.sep in v or "/" in v:
            hits = sorted(glob.glob(os.path.join(BASE, v)))
            if hits:
                for h in hits:
                    if os.path.isfile(h) and os.path.abspath(h) not in ex:
                        return h
        else:
            for h in sorted(glob.glob(os.path.join(BASE, v))):
                if os.path.isfile(h) and os.path.abspath(h) not in ex:
                    return h
    entries = _walk_entries()
    for _pi, _vi, v in variants:
        name = v.replace("\\", "/").split("/")[-1]
        for _depth, _rel, path, n in entries:
            if fnmatch.fnmatch(n, name) and os.path.abspath(path) not in ex:
                return path
    return None


def find_sync_dir():
    cands = []
    for root, dirs, _names in os.walk(BASE):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
        for d in dirs:
            if d == "_mainstation_sync" or d.endswith("_sync") or "同步目录" in d:
                rel = os.path.relpath(os.path.join(root, d), BASE).replace(os.sep, "/")
                cands.append((rel.count("/"), 0 if d == "_mainstation_sync" else 1, rel))
    if not cands:
        return None
    cands.sort()
    return cands[0][2]


# ---------------------------------------------------------------- profiles
def load_profiles():
    try:
        with open(PROFILE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"universal": {}, "industries": {}}


PROFILES = load_profiles()
UNI = PROFILES.get("universal", {})
IND = PROFILES.get("industries", {})


def detect_industry(idx_p):
    """Scored auto-detection: index `industry`/`groups` (+3/+5) > detect globs (+1 each)."""
    if A.industry != "auto":
        return A.industry, {"method": "explicit", "ambiguous": False,
                            "chosen": A.industry, "candidates": [], "scores": {}}
    scores = {}
    if idx_p:
        try:
            j = rd_json(idx_p)
        except Exception:
            j = {}
        if isinstance(j, dict):
            if isinstance(j.get("groups"), list):
                scores["music"] = scores.get("music", 0) + 5
            ind = j.get("industry")
            if isinstance(ind, str) and ind.strip() in IND:
                scores[ind.strip()] = scores.get(ind.strip(), 0) + 3
    for key, prof in IND.items():
        for pat in (prof.get("detect") or []):
            if _find([pat]):
                scores[key] = scores.get(key, 0) + 1
    order = list(IND)
    ranked = sorted(((k, s) for k, s in scores.items() if s > 0), key=lambda kv: (-kv[1], order.index(kv[0])))
    cands = [{"key": k, "score": s} for k, s in ranked]
    if not cands:
        return "universal", {"method": "fallback", "ambiguous": False, "chosen": "universal",
                             "candidates": [], "scores": {}}
    top = cands[0]
    ambiguous = len(cands) > 1 and (top["score"] - cands[1]["score"]) <= 1
    return top["key"], {"method": "auto", "ambiguous": ambiguous, "chosen": top["key"],
                        "candidates": cands, "scores": scores}


_idx0 = _find(["_mainstation_index.json", "*_index.json", "*索引*.json"])
INDUSTRY, DETECT_INFO = detect_industry(_idx0)
if INDUSTRY != "universal" and INDUSTRY not in IND:
    PROFILE = UNI
else:
    PROFILE = UNI if INDUSTRY == "universal" else IND.get(INDUSTRY, UNI)
IND_LABEL_ZH = PROFILE.get("label", INDUSTRY)
IND_LABEL_EN = PROFILE.get("labelEn", IND_LABEL_ZH)
IND_STATUS = PROFILE.get("status", "framework" if INDUSTRY == "universal" else "configured")
CUES = PROFILE.get("complianceCues", UNI.get("complianceCues", []))
CUES_EN = PROFILE.get("complianceCuesEn", UNI.get("complianceCuesEn", []))
ENTITY_FIELDS = list(PROFILE.get("entityKeyFields") or UNI.get("entityKeyFields") or ["entity_id"])
ENTITY_ALIASES = dict(PROFILE.get("entityKeyAliases") or UNI.get("entityKeyAliases") or {})
ENTITY_NAMES = list(PROFILE.get("entityKeyNames") or UNI.get("entityKeyNames") or [])


# ---------------------------------------------------------------- role discovery
_USED = set()


def take(role, defaults):
    prof = PROFILE.get("files") if isinstance(PROFILE, dict) else None
    pats = []
    for pat in list((prof or {}).get(role) or []) + list(defaults):
        if pat not in pats:
            pats.append(pat)
    p = _find(pats, exclude=_USED)
    if p:
        _USED.add(os.path.abspath(p))
    return p


rt_p = take("realtime", ["_realtime_state.json"])
idx_p = take("index", ["_mainstation_index.json", "*_index.json", "*索引*.json"])
all_p = take("manifest", ["全量落盘总索引*.csv", "*落盘总索引*.csv"])
inv_p = take("inventory", ["现有版本总清单*.csv", "*总清单*.csv"])
inv_err = None
inv_header, inv_rows = [], []
aud_p = take("assetInventory", ["*资产落盘总清单*.csv", "*音频落盘总清单*.csv", "*资产清单*.csv"])
ver_p = take("verify", ["_mainstation_sync_verify.csv", "*_sync_verify.csv", "*校验*.csv"])
rep_p = take("syncReport", ["_mainstation_sync_report.csv", "*_sync_report.csv", "*同步报表*.csv"])
ly_p = take("ownership", ["*权属定稿*.md", "*歌词与曲风定稿*.md", "*合规定稿*.md"])
man_p = take("manual", ["*逐屏录入*.csv"])
SYNC_DIR = find_sync_dir()
sync_dir = os.path.join(BASE, SYNC_DIR) if SYNC_DIR else None

ZH = {
    "title": "实时清 · 实时结 · T0结清，T0结算，T0数据六维互证数据洞察",
    "sub": "四账 × 四层（实时清 → 对账 → 实时结 → 凭证）",
    "def": "标准定义", "word": "字诀", "meaning": "落地含义",
    "clear": "幂等事件归集、异常实时冲正，重复扣费为 0",
    "settle": "秒级落盘与状态回写，差异 100% 有凭证解释",
    "six": "账号连接、实体索引、资产实物、清单报表、口径分层、内容权属六维持续互证",
    "result": "本次核对结论", "item": "项目", "value": "结果",
    "status": "状态", "elapsed": "核对耗时", "dir": "工作目录",
    "total": "落盘总量", "layers": "口径分层", "detail": "T0结清，T0结算，T0数据六维互证数据洞察逐项实测",
    "dim": "相符维度", "check": "核对项", "measured": "实测", "note": "说明",
    "ind": "适配行业",
    "boundary": "收口与边界（如实记录，不冒充已同步）",
    "b1": "可做到：一键秒级复核已落盘数据、增量发现新增/缺失/字节变化、生成可重复执行的看板与凭证。",
    "b2": "做不到（平台侧无接口时）：平台事件驱动的新增对象自动秒级落盘；需平台开放只读事件流、全量对象与资产清单、逐笔权益账本接口后方能端到端达成。",
    "b3": "待补数据：缺少主键 ID 的条目需提供分享链接或主键 ID 方可纳入下一轮核对。",
    "b4": "轻量策略：默认核对文件大小与文件头，不重复计算 GB 级 SHA；使用 --deep 开启深度 SHA-256 校验；勾稽规则与脱敏为可选开关。",
    "audit": "防篡改审计：每次核对追加链式 SHA-256 事件，可用 verify_audit.py 离线验证。",
    "drift": "基线漂移（对比 _six_check_baseline.json）",
    "nodrift": "未找到基线文件，已跳过漂移对比",
    "nofail": "新增 FAIL 0 / 新增 WARN 0 / 已消除 0",
}
EN = {
    "title": "Real-Time Clear · Real-Time Settle · Real-Time Six-Way Reconcile",
    "sub": "Four ledgers x four layers (Clear -> Reconcile -> Settle -> Evidence)",
    "def": "Standard Definition", "word": "Term", "meaning": "Operational meaning",
    "clear": "Idempotent event collection and real-time reversal; duplicate charges = 0",
    "settle": "Second-level persistence and status write-back; 100% of variances explained by evidence",
    "six": "Continuous six-way cross-verification: connection, entity index, asset integrity, reports, scope layers, ownership & compliance",
    "result": "Reconciliation Result", "item": "Item", "value": "Value",
    "status": "Status", "elapsed": "Elapsed", "dir": "Workspace",
    "total": "Persisted total", "layers": "Scope layers", "detail": "Six-Way Itemized Results",
    "dim": "Dimension", "check": "Check", "measured": "Measured", "note": "Note",
    "ind": "Industry profile",
    "boundary": "Close-Out and Boundaries (no fabricated synchronization)",
    "b1": "Supported: one-command second-level verification of persisted data, incremental drift detection, reproducible dashboards and evidence.",
    "b2": "Not supported without platform APIs: event-driven automatic persistence of newly created objects. Requires read-only event stream, full entity/asset inventory and per-entry entitlement ledger APIs.",
    "b3": "Missing data: entries without an entity key require a share link or primary key to be included in the next check.",
    "b4": "Light mode checks size and magic headers; use --deep for SHA-256 digests; reconciliation rules and redaction are optional switches.",
    "audit": "Tamper-evident audit: each check appends a chained SHA-256 event verifiable offline via verify_audit.py.",
    "drift": "Baseline drift vs _six_check_baseline.json",
    "nodrift": "No baseline file found; drift comparison skipped",
    "nofail": "new FAIL 0 / new WARN 0 / resolved 0",
}
T = ZH if ZH_OUT else EN

D1 = "一 · 账号连接" if ZH_OUT else "1 · Connection"
D2 = "二 · 实体索引" if ZH_OUT else "2 · Entity Index"
D3 = "三 · 资产实物" if ZH_OUT else "3 · Asset Integrity"
D4 = "四 · 清单报表" if ZH_OUT else "4 · Reports"
D5 = "五 · 口径分层" if ZH_OUT else "5 · Scope Layers"
D6 = "六 · 内容权属" if ZH_OUT else "6 · Ownership"

S = []


def rec(dim, item, status, got, note=""):
    cid = CHECK_IDS[len(S)] if len(S) < len(CHECK_IDS) else f"D{len(S) + 1}.extra"
    S.append({"id": cid, "dimension": dim, "item": item, "status": status, "measured": got, "note": note})


# 一 · 账号与连接相符
if rt_p:
    rt = rd_json(rt_p)
    st = rt.get("status", {})
    acc = rt.get("account", {})
    acc_name = str(acc.get("nickname") or acc.get("name") or "").strip()
    acc_bal = acc.get("availablePoints")
    if acc_bal in (None, ""):
        acc_bal = acc.get("balance", "—")
    if acc_bal in (None, ""):
        acc_bal = "—"
    add_sensitive(acc_name)
    ok1 = bool(st.get("ok")) and bool(st.get("credentialAvailable")) and bool(acc_name)
    rec(D1,
        "连接 / 凭据 / 主体身份与余额快照" if ZH_OUT else "Connection / credentials / identity / balance snapshot",
        "PASS" if ok1 else "WARN",
        (f"连接{st.get('ok')}, 凭据{st.get('credentialAvailable')}, {acc_name or '未记录'}, 余额/权益{acc_bal}"
         if ZH_OUT else
         f"ok={st.get('ok')}, credential={st.get('credentialAvailable')}, {acc_name or 'n/a'}, balance={acc_bal}"),
        (f"实时查询于 {rt.get('checked_at', '未记录')}；来源 {rt.get('source', '未记录')}" if ZH_OUT else
         f"checked_at={rt.get('checked_at', 'n/a')}; source={rt.get('source', 'n/a')}"))
else:
    rec(D1,
        "连接 / 凭据 / 主体身份与余额快照" if ZH_OUT else "Connection / credentials / identity / balance snapshot",
        "WARN", "未找到 _realtime_state.json" if ZH_OUT else "_realtime_state.json not found",
        "请先在会话中实时查询账号与连接状态并写入快照，勿手工编造" if ZH_OUT else
        "Query live status first; do not fabricate a snapshot")


# ---------------------------------------------------------------- entity key helpers
def _ent_tuple(entity):
    parts = []
    for field in ENTITY_FIELDS:
        val = ""
        for nm in [field] + list(ENTITY_ALIASES.get(field) or []):
            if entity.get(nm) not in (None, ""):
                val = str(entity.get(nm)).strip()
                break
        parts.append(val)
    if not any(parts):
        for nm in ENTITY_NAMES:
            if entity.get(nm) not in (None, ""):
                parts[0] = str(entity.get(nm)).strip()
                break
    return tuple(parts)


def _key_str(tup):
    return " + ".join(p for p in tup if p)


def _manifest_key_cols(header):
    cols = []
    for field in ENTITY_FIELDS:
        hit = next((nm for nm in [field] + list(ENTITY_ALIASES.get(field) or []) if nm in header), None)
        cols.append(hit)
    if not any(cols):
        for nm in ENTITY_NAMES:
            if nm in header:
                cols = [nm] + [None] * (len(ENTITY_FIELDS) - 1)
                break
    return cols


def _row_tuple(row, cols):
    return tuple(str(row.get(c, "") or "").strip() if c else "" for c in cols)


# 二 · 实体索引相符 (legacy "groups" index for music; generic "entities" index for any profile)
if idx_p:
    idx = rd_json(idx_p)
    groups = idx.get("groups", [])
    sid_bad = []
    a_rows = []
    gap = []
    inv_err = None
    inv_header, inv_rows = [], []
    if inv_p:
        inv_header, inv_rows, inv_err = table(inv_p)
    if groups:
        songs = [s for g in groups for s in g.get("songs", [])]
        live = [s for s in songs if not s.get("deleted")]
        deleted = [s for s in songs if s.get("deleted")]
        by_task = {g.get("task_id"): g for g in groups}
        if not inv_p:
            gap.append(_t("未找到总清单（仅索引自证，不构成账账相符）", "no inventory; index-only cannot prove ledger-to-ledger"))
        elif inv_err:
            gap.append(_t("总清单不可读：" + inv_err, "inventory unreadable: " + inv_err))
        elif "任务ID/链接ID" not in inv_header:
            gap.append(_t("总清单缺少任务ID/链接ID列", "inventory lacks the task key column"))
        else:
            a_rows = [r for r in inv_rows if str(r.get("分类", "")).startswith("A·")]
            for r in a_rows:
                tid = str(r.get("任务ID/链接ID", "") or "")
                add_sensitive(tid)
                g = by_task.get(tid)
                exp = " / ".join(s.get("song_id", "") for s in g.get("songs", [])) if g else ""
                if r.get("文件") != exp:
                    sid_bad.append(tid)
            if not a_rows:
                gap.append(_t("总清单无 A 层行", "inventory has no layer-A rows"))
        core_ok = not sid_bad and len(a_rows) == len(groups)
        status2 = "FAIL" if not core_ok else ("WARN" if gap else "PASS")
        measured = (f"{len(groups)}组 / {len(songs)}实体 / {len(live)}可同步 / {len(deleted)}已删；A区{len(a_rows)}行主键差{len(sid_bad)}"
                    if ZH_OUT else
                    f"{len(groups)} groups / {len(songs)} entities / {len(live)} active / {len(deleted)} deleted; A rows {len(a_rows)}, key mismatch {len(sid_bad)}")
        note = "；".join(gap) if gap else _t("索引与总清单逐条互证", "index cross-checked against inventory row by row")
        rec(D2, "对象/实体、可同步/已删、主键逐条互证" if ZH_OUT else "Objects / entities / active / deleted / key cross-check",
            status2, measured, note)
    else:
        ents = []
        for k in ("entities", "items", "records", "objects"):
            if isinstance(idx.get(k), list):
                ents = [e for e in idx[k] if isinstance(e, dict)]
                break
        tuples = [_ent_tuple(e) for e in ents]
        for t in tuples:
            for p in t:
                if p:
                    add_sensitive(p)
        nonempty = [t for t in tuples if any(t)]
        missing = len(tuples) - len(nonempty)
        dup_keys = len(nonempty) - len(set(nonempty))
        live = [e for e in ents if not e.get("deleted")]
        deleted = [e for e in ents if e.get("deleted")]
        key_cols = []
        if not inv_p:
            gap.append(_t("未找到总清单（仅索引自证，不构成账账相符）", "no inventory; index-only cannot prove ledger-to-ledger"))
        elif inv_err:
            gap.append(_t("总清单不可读：" + inv_err, "inventory unreadable: " + inv_err))
        else:
            key_cols = _manifest_key_cols(inv_header)
            if not any(key_cols):
                gap.append(_t("总清单缺少主键列（" + " / ".join(ENTITY_FIELDS) + "）",
                              "inventory lacks primary-key columns (" + " / ".join(ENTITY_FIELDS) + ")"))
            else:
                if "分类" in inv_header:
                    a_rows = [r for r in inv_rows if str(r.get("分类", "")).startswith("A·")]
                else:
                    a_rows = [r for r in inv_rows if any(str(r.get(c, "") or "").strip() for c in key_cols if c)]
                want = set(nonempty)
                for r in a_rows:
                    for c in key_cols:
                        if c and str(r.get(c, "") or "").strip():
                            add_sensitive(str(r.get(c)).strip())
                    t = _row_tuple(r, key_cols)
                    if not any(t):
                        continue
                    if t not in want:
                        sid_bad.append(_key_str(t) or "?")
                if not a_rows and ents:
                    gap.append(_t("总清单无 A 层行", "inventory has no layer-A rows"))
        row_diff = (len(a_rows) - len(tuples)) if (inv_p and not inv_err and any(key_cols)) else 0
        core_ok = dup_keys == 0 and missing == 0 and not sid_bad and row_diff == 0
        status2 = "FAIL" if not core_ok else ("WARN" if gap else "PASS")
        if ZH_OUT:
            measured = f"{len(ents)}实体 / {len(live)}可同步 / {len(deleted)}已删；清单主键差{len(sid_bad)} / 重复主键{dup_keys}"
            if missing:
                measured += f" / 缺主键{missing}"
            if row_diff:
                measured += f" / 清单行{len(a_rows)}≠实体{len(tuples)}"
        else:
            measured = f"{len(ents)} entities / {len(live)} active / {len(deleted)} deleted; key mismatch {len(sid_bad)} / duplicate keys {dup_keys}"
            if missing:
                measured += f" / missing keys {missing}"
            if row_diff:
                measured += f" / inventory rows {len(a_rows)} vs entities {len(tuples)}"
        fields_note = _t("主键字段：" + " + ".join(ENTITY_FIELDS), "key fields: " + " + ".join(ENTITY_FIELDS))
        note = ("；".join(gap) + "；" if gap else "") + fields_note
        rec(D2, "对象/实体、可同步/已删、主键逐条互证" if ZH_OUT else "Objects / entities / active / deleted / key cross-check",
            status2, measured, note)
else:
    rec(D2,
        "对象/实体、可同步/已删、主键逐条互证" if ZH_OUT else "Objects / entities / active / deleted / key cross-check",
        "WARN", "未找到实体索引快照 (*_index.json)" if ZH_OUT else "entity index snapshot (*_index.json) not found",
        "缺少实体索引，无法核对实体数与主键" if ZH_OUT else "Missing entity index; cannot cross-check counts and keys")


# 三 · 资产实物相符（通用资产类型）
bad3 = []
n_rep = n_aud = n_deep = 0
gap3 = []
if rep_p and sync_dir and os.path.isdir(sync_dir):
    rep_header, rep_rows, rep_err = table(rep_p)
    if rep_err:
        gap3.append(_t("同步报表不可读：" + rep_err, "sync report unreadable: " + rep_err))
    for r in rep_rows:
        fn = r.get("文件", "")
        sz = r.get("字节", "")
        fmt = str(r.get("格式", "")).lower().lstrip(".")
        if not fn or not sz:
            continue
        n_rep += 1
        szn = to_int(sz)
        if szn is None:
            bad3.append(str(fn) + _t(":字节非数字", ":non-numeric size"))
            continue
        p = resolve_near(os.path.join(SYNC_DIR, fn), [BASE])
        if not p or not os.path.isfile(p) or os.path.getsize(p) != szn:
            bad3.append(str(fn))
            continue
        if szn == 0 or os.path.getsize(p) == 0:
            bad3.append(str(fn) + _t(":0字节", ":0 bytes"))
            continue
        with open(p, "rb") as f:
            h = f.read(512)
        rule = ASSET_MAGIC.get(fmt)
        if rule and not rule(h):
            bad3.append(str(fn) + ":" + fmt.upper() + _t("头", " magic"))
        if A.deep:
            n_deep += 1
            digest = digest_of(p)
            expect = r.get("SHA256") or r.get("SHA256前12") or ""
            if expect and not digest.lower().startswith(str(expect).lower()):
                bad3.append(str(fn) + ":SHA256")
else:
    gap3.append(_t("未找到同步报表或同步目录", "sync report or sync directory not found"))

if aud_p:
    aud_header, aud_rows, aud_err = table(aud_p)
    if aud_err:
        gap3.append(_t("资产清单不可读：" + aud_err, "asset inventory unreadable: " + aud_err))
    aud_dir = os.path.dirname(aud_p)
    for r in aud_rows:
        rel = str(r.get("相对路径", "") or "")
        sz = r.get("字节", "")
        if not rel or not sz:
            continue
        n_aud += 1
        szn = to_int(sz)
        if szn is None:
            bad3.append(rel + _t(":字节非数字", ":non-numeric size"))
            continue
        p = resolve_near(rel, [aud_dir, BASE])
        if not p or not os.path.isfile(p) or os.path.getsize(p) != szn:
            bad3.append(rel)
            continue
        if szn == 0 or os.path.getsize(p) == 0:
            bad3.append(rel + _t(":0字节", ":0 bytes"))
            continue
        if A.deep:
            n_deep += 1
            digest = digest_of(p)
            expect = r.get("SHA256") or r.get("SHA256前12") or ""
            if expect and not digest.lower().startswith(str(expect).lower()):
                bad3.append(rel + ":SHA256")
else:
    gap3.append(_t("未找到资产清单", "asset inventory not found"))

if n_rep or n_aud:
    mode = "sha256+size+header" if A.deep else "size+header"
    if bad3:
        status3 = "FAIL"
    elif gap3:
        status3 = "WARN"
    else:
        status3 = "PASS"
    measured3 = (f"同步报表{n_rep}条、资产清单{n_aud}条，深度校验{n_deep}条，差异{len(bad3)}" if ZH_OUT else
                 f"sync rows {n_rep}, asset rows {n_aud}, deep checks {n_deep}, variances {len(bad3)}")
    note3 = _t((f"{mode}；异常示例：{', '.join(bad3[:3])}" if bad3 else f"{mode} verification") +
               ("；" + "；".join(gap3) if gap3 else ""),
               (f"{mode}; examples: {', '.join(bad3[:3])}" if bad3 else f"{mode} verification") +
               ("; " + "; ".join(gap3) if gap3 else ""))
    rec(D3, "同步目录字节/文件头 + 资产清单字节" if ZH_OUT else "Sync directory and asset inventory integrity",
        status3, measured3, note3)
else:
    rec(D3,
        "同步目录字节/文件头 + 资产清单字节" if ZH_OUT else "Sync directory and asset inventory integrity",
        "WARN", "未找到同步报表与资产清单" if ZH_OUT else "sync report and asset inventory not found",
        _t("；".join(gap3), "; ".join(gap3)) if gap3 else ("无可核对的资产登记数据" if ZH_OUT else "No registered asset data to verify"))


# 四 · 清单与报表相符
def _dup_header_rows(path):
    try:
        rows = raw_table(path)
    except Exception:
        return 0
    if not rows:
        return 0
    header = [str(x).strip() for x in rows[0]]
    if not any(header):
        return 0
    cnt = 0
    for r in rows[1:]:
        if [str(x).strip() for x in r] == header:
            cnt += 1
    return cnt


dup = 0
for _p in (inv_p, rep_p, ver_p, aud_p, all_p):
    if _p:
        dup += _dup_header_rows(_p)
ver_ok = ver_n = 0
if ver_p:
    _vh, vrows, _verr = table(ver_p)
    ver_n = len(vrows)
    ver_ok = sum(1 for r in vrows if str(r.get("校验", "")).upper() == "OK")
miss, ghost = [], []
if all_p:
    _ah, arows_m, _aerr = table(all_p)
    idx_paths = set()
    for r in arows_m:
        pth = str(r.get("相对路径", "") or "").strip().replace("\\", "/")
        while pth.startswith("./"):
            pth = pth[2:]
        if pth:
            idx_paths.add(pth)
    man_root = os.path.dirname(os.path.realpath(all_p))
    actual = set()
    for root, dirs, names in os.walk(man_root):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for n in names:
            actual.add(os.path.relpath(os.path.join(root, n), man_root).replace(os.sep, "/"))
    miss = sorted(p for p in (actual - idx_paths) if not _is_self(p))
    ghost = sorted(p for p in (idx_paths - actual) if not _is_self(p))

# ---- declarative reconciliation rules (amount/quantity + date limits)
rules_p = None
if A.rules:
    rules_p = safe_join(A.rules)
    if not rules_p or not os.path.isfile(rules_p):
        print(f"ERROR: rules file not found inside workspace: {A.rules}", file=sys.stderr)
        sys.exit(2)
else:
    rules_p = _find(["reconcile_rules.json", "*勾稽规则*.json"])
recon, recon_err, rules_rel = None, None, None
if rules_p:
    rules_rel = os.path.relpath(rules_p, BASE).replace(os.sep, "/")
    if RR is None:
        recon_err = _t("勾稽模块不可用", "reconcile module unavailable")
    else:
        try:
            recon = RR.evaluate(BASE, RR.load_rules_file(rules_p))
        except RR.RuleError as exc:
            recon_err = str(exc)
            recon = {"schema": "allways-reconcile-result/1", "ruleCount": 0, "matched": 0,
                     "varianceCount": 0, "errorCount": 1, "rules": [], "error": str(exc)}
rec_vars = recon.get("varianceCount", 0) if recon else 0
rec_errs = (recon.get("errorCount", 0) if recon else 0) + (1 if (recon_err and not recon) else 0)
rec_rules = recon.get("ruleCount", 0) if recon else 0

if recon is not None and RR is not None:
    hdr_csv = (["rule", "name", "variance type", "key", "left", "right", "diff", "tolerance"]
               if not ZH_OUT else ["规则ID", "规则名称", "差异类型", "主键", "左值", "右值", "差额", "容差"])
    try:
        rows_csv = RR.variance_rows(recon, A.locale)
        if REDACT:
            for row in rows_csv:
                if len(row) > 3:
                    row[3] = redact_text(row[3])
        with open(os.path.join(BASE, "六相符_金额勾稽差异.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr_csv)
            w.writerows(rows_csv)
    except Exception as exc:  # writing the variance table must never crash the check
        recon_err = "write variance csv failed: %s" % exc
        rec_errs += 1

ok4 = (dup == 0 and not miss and not ghost and (ver_n == 0 or ver_ok == ver_n)
       and rec_vars == 0 and rec_errs == 0)
if ver_n or all_p or rules_p:
    m4 = (f"校验OK {ver_ok}/{ver_n}, 重复表头{dup}, 索引漏登{len(miss)}, 索引幽灵{len(ghost)}" if ZH_OUT else
          f"checks OK {ver_ok}/{ver_n}, duplicate headers {dup}, index gaps {len(miss)}, ghost entries {len(ghost)}")
    if rules_p:
        m4 += (f"；勾稽规则{rec_rules} 差异{rec_vars} 错误{rec_errs}" if ZH_OUT else
               f"; reconcile rules {rec_rules} variances {rec_vars} errors {rec_errs}")
    n4 = _t("总索引与实物路径逐条双向比对", "Index compared against actual files in both directions")
    if rules_p:
        n4 += _t(f"；勾稽规则文件：{rules_rel}", f"; rule file: {rules_rel}")
    if miss:
        n4 += _t(f"；漏登示例：{', '.join(miss[:3])}", f"; missing examples: {', '.join(miss[:3])}")
    if ghost:
        n4 += _t(f"；幽灵路径：{', '.join(ghost[:3])}", f"; ghost paths: {', '.join(ghost[:3])}")
    if recon_err:
        n4 += _t("；规则错误：" + recon_err, "; rule error: " + recon_err)
    elif recon and recon.get("errorCount"):
        bad_rules = [r["id"] for r in recon.get("rules", []) if r.get("error")]
        n4 += _t("；规则错误：" + ", ".join(bad_rules), "; rule errors: " + ", ".join(bad_rules))
    rec(D4,
        "校验标记 / 重复表头 / 总索引双向核对 / 勾稽规则" if ZH_OUT else
        "Check flags / duplicate headers / bidirectional index check / reconciliation rules",
        "PASS" if ok4 else "FAIL", m4, n4)
else:
    rec(D4,
        "校验标记 / 重复表头 / 总索引双向核对 / 勾稽规则" if ZH_OUT else
        "Check flags / duplicate headers / bidirectional index check / reconciliation rules",
        "WARN", "未找到校验表与全量索引" if ZH_OUT else "verification table and full index not found",
        "缺少报表与总索引，无法验证账账相符" if ZH_OUT else "Missing reports and index; cannot verify ledger-to-ledger")


# 五 · 口径与分层相符
inv_rows = []
if inv_p and not inv_err:
    _ih, inv_rows, _ierr = table(inv_p)
a_n = sum(1 for r in inv_rows if str(r.get("分类", "")).startswith("A·"))
b_n = sum(1 for r in inv_rows if str(r.get("分类", "")).startswith("B·"))
d_n = sum(1 for r in inv_rows if str(r.get("分类", "")).startswith("D·"))
b3_n = len([n for n in os.listdir(sync_dir) if not n.startswith(".")]) if sync_dir and os.path.isdir(sync_dir) else 0
c_n = 0
if man_p:
    _mh, man_rows, _merr = table(man_p)
    c_n = len(man_rows)
has_any = any((a_n, b_n, b3_n, c_n, d_n)) or bool(inv_rows)
_LAYER_LABELS = PROFILE.get("layerLabels") or UNI.get("layerLabels") or {}


def _layer_label(code, fallback):
    lab = _LAYER_LABELS.get(code) or {}
    return (lab.get("zh") or fallback) if ZH_OUT else (lab.get("en") or fallback)


if ZH_OUT:
    layer_item = (f"A {_layer_label('A', '主数据')} / B {_layer_label('B', '本地')} / B3 {_layer_label('B3', '同步')} / "
                  f"C {_layer_label('C', '录入')} / D {_layer_label('D', '外链')}（可按行业重定义）")
else:
    layer_item = (f"A {_layer_label('A', 'Master')} / B {_layer_label('B', 'Local')} / B3 {_layer_label('B3', 'Synced')} / "
                  f"C {_layer_label('C', 'Entered')} / D {_layer_label('D', 'Linked')} (redefinable per industry)")
note5 = ("各类口径分列不相加；缺少主键的条目按已知边界单列，不冒充已同步" if ZH_OUT else
         "Layers listed separately without double counting; unkeyed entries disclosed as boundaries")
if DETECT_INFO.get("ambiguous"):
    cands = " / ".join(c["key"] for c in DETECT_INFO.get("candidates", []))
    note5 += _t(f"；行业识别存在候选：{cands}，请用 --industry 指定",
                f"; ambiguous industry candidates: {cands}; pass --industry")
rec(D5,
    layer_item,
    "PASS" if has_any else "WARN",
    (f"A{a_n}组 / B{b_n} + B3 {b3_n} / C{c_n} / D{d_n}" if ZH_OUT else
     f"A{a_n} / B{b_n} + B3 {b3_n} / C{c_n} / D{d_n}"),
    note5)

# 六 · 内容与权属相符
ly_ok = False
if ly_p:
    try:
        txt = open(ly_p, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        txt = ""
    cues_active = CUES_EN if (not ZH_OUT and CUES_EN) else CUES
    cues_default = ["定稿", "权属", "审核", "SHA"] if ZH_OUT else ["final draft", "ownership", "review", "SHA"]
    markers = [k for k in (cues_active or cues_default) if k in txt]
    ly_ok = len(txt) > 200 and len(markers) >= 2
    ly_note = (f"定稿{len(txt)}字符，命中权属标记：{'、'.join(markers) if markers else '无'}" if ZH_OUT else
               f"ownership doc {len(txt)} chars; cues hit: {', '.join(markers) if markers else 'none'}")
else:
    ly_note = ("未找到权属/合规定稿文档，不能确认权属留痕" if ZH_OUT else
               "No ownership/compliance document found; ownership evidence cannot be confirmed")
paths = []
if all_p:
    _ph, _prows, _perr = table(all_p)
    paths = [str(r.get("相对路径", "") or "").strip() for r in _prows if str(r.get("相对路径", "") or "").strip()]
dup_paths = len(paths) - len(set(paths))
ok6 = bool(ly_p) and ly_ok and dup_paths == 0
rec(D6,
    "权属/合规定稿留痕 + 索引路径唯一性" if ZH_OUT else "Ownership/compliance evidence + path uniqueness",
    "PASS" if ok6 else "WARN",
    f"索引路径{dup_paths}处重复；{ly_note}" if ZH_OUT else f"{dup_paths} duplicate paths; {ly_note}",
    "权属文档与账实记录互证；不把未取得授权的内容写成已同步" if ZH_OUT else
    "Ownership evidence cross-checked; unauthorized content never reported as synced")

# ---------------------------------------------------------------- summary
elapsed = round(time.perf_counter() - T0, 3)
pass_n = sum(1 for r in S if r["status"] == "PASS")
warn_n = sum(1 for r in S if r["status"] == "WARN")
fail_n = sum(1 for r in S if r["status"] == "FAIL")
if fail_n == 0 and warn_n == 0:
    summary = "T0结清，T0结算，T0数据六维互证数据洞察" if ZH_OUT else "T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified"
elif fail_n == 0:
    summary = "T0结清，T0结算，T0数据六维互证数据洞察（含已知边界）" if ZH_OUT else "Reconciled with known boundaries"
else:
    summary = "存在不符项，需处理" if ZH_OUT else "Variances require action"

# Apply redaction to every row string before any output is written.
if REDACT:
    for _r in S:
        _r["measured"] = redact_text(_r["measured"])
        _r["note"] = redact_text(_r["note"])

aud_n = file_n = 0
if aud_p:
    _ah2, _arows, _ = table(aud_p)
    aud_n = len(_arows)
if all_p:
    _ah3, _arows3, _ = table(all_p)
    file_n = len(_arows3)
size_mb = 0.0
if all_p:
    _bytes = 0
    for _r in _arows3:
        _sp = resolve_near(str(_r.get("相对路径", "") or ""), [os.path.dirname(all_p), BASE])
        if _sp and os.path.isfile(_sp):
            try:
                _bytes += os.path.getsize(_sp)
            except OSError:
                pass
    size_mb = round(_bytes / 1024 / 1024, 2)

# Baseline drift (optional): compare current statuses with a saved snapshot.
# Rows are matched by stable check ID (D1.connection … D6.ownership) so changing
# --locale between runs does not fabricate drift; legacy baselines without IDs
# fall back to (dimension, item) matching.
drift = None
drift_text = ""
baseline_p = os.path.join(BASE, BASELINE_FILE)
if A.compare_baseline:
    old_rows = None
    old_has_id = False
    old_ts = None
    if os.path.isfile(baseline_p):
        try:
            old = rd_json(baseline_p)
            old_list = old.get("rows", [])
            old_has_id = any(r.get("id") for r in old_list)
            old_rows = {(r.get("id") or (r.get("dimension"), r.get("item"))): r for r in old_list}
            old_ts = old.get("checked_at")
        except (ValueError, AttributeError, TypeError):
            old_rows = None
    if old_rows is None:
        drift = {"compared": False, "reason": "baseline missing or unreadable; run with --save-baseline first"}
        drift_text = T["nodrift"]
    else:
        if old_has_id:
            cur_rows = {(x.get("id") or (x["dimension"], x["item"])): x for x in S}
        else:
            cur_rows = {(x["dimension"], x["item"]): x for x in S}

        def _label(row):
            return f"{row['dimension']} | {row['item']}"

        new_fail = sorted(_label(r) for k, r in cur_rows.items()
                          if r["status"] == "FAIL" and old_rows.get(k, {}).get("status") != "FAIL")
        new_warn = sorted(_label(r) for k, r in cur_rows.items()
                          if r["status"] == "WARN" and old_rows.get(k, {}).get("status") not in ("WARN", "FAIL"))
        resolved = sorted(_label(r) for k, r in cur_rows.items()
                          if r["status"] == "PASS" and old_rows.get(k, {}).get("status") in ("WARN", "FAIL"))
        drift = {"compared": True, "baseline_checked_at": old_ts, "keyed_by": "id" if old_has_id else "text",
                 "new_fail": new_fail, "new_warn": new_warn, "resolved": resolved,
                 "drift_count": len(new_fail) + len(new_warn)}
        drift_text = (f"新增 FAIL {len(new_fail)} / 新增 WARN {len(new_warn)} / 已消除 {len(resolved)}"
                      if ZH_OUT else
                      f"new FAIL {len(new_fail)} / new WARN {len(new_warn)} / resolved {len(resolved)}")

if A.format in ("md", "csv"):
    with open(os.path.join(BASE, "六相符_逐项核对.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["相符维度", "核对项", "结果", "实测", "说明"])
        for r in S:
            w.writerow([r["dimension"], r["item"], r["status"], r["measured"], r["note"]])

if A.format == "md":
    ind_show = IND_LABEL_ZH if ZH_OUT else IND_LABEL_EN
    L = [f"# 「{T['title']}」（{NOW}）", "", f"> {T['sub']}", "",
         f"> {T['ind']}: **{ind_show}** (`{INDUSTRY}`) · Policy `{POLICY_VERSION}` · Plugin v{PLUGIN_VERSION}", ""]
    if SAMPLE:
        L += ["> ⚠ **样例数据（--sample）**：本报告仅用于流程验证，不得作为正式对账凭证。" if ZH_OUT else
              "> **SAMPLE DATA (--sample)**: for workflow validation only; not a formal reconciliation certificate.", ""]
    if REDACT:
        L += ["> 已脱敏（--redact）：主键与身份字段以 SHA-256 前 8 位掩码显示。" if ZH_OUT else
              "> REDACTED (--redact): primary keys and identity fields are masked with a SHA-256 prefix.", ""]
    L += [f"## 一、{T['def']}", "", f"| {T['word']} | {T['meaning']} |", "|---|---|",
          f"| **实时清 / Clear** | {T['clear']} |",
          f"| **实时结 / Settle** | {T['settle']} |",
          f"| **T0结清，T0结算，T0数据六维互证数据洞察 / Six-Way** | {T['six']} |", "",
          f"## 二、{T['result']}", "", f"| {T['item']} | {T['value']} |", "|---|---|",
          f"| {T['status']} | **{summary}**（PASS {pass_n} / WARN {warn_n} / FAIL {fail_n}） |",
          f"| {T['elapsed']} | **{elapsed} 秒**（{STAMP}） |",
          f"| {T['dir']} | `{BASE_DISPLAY}` |",
          f"| {T['total']} | **{file_n} 文件 / {size_mb} MB**；资产登记 {aud_n} 条 |",
          f"| {T['layers']} | A {a_n} / B {b_n} + B3 {b3_n} / C {c_n} / D {d_n} |"]
    if drift is not None:
        L.append(f"| {T['drift']} | **{drift_text}** |")
    L += ["", f"## 三、{T['detail']}", "",
          f"| {T['dim']} | {T['check']} | {T['status']} | {T['measured']} | {T['note']} |", "|---|---|---|---|---|"]
    for r in S:
        L.append(f"| {r['dimension']} | {r['item']} | **{r['status']}** | {r['measured']} | {r['note']} |")
    L += ["", f"## 四、{T['boundary']}", "",
          f"1. {T['b1']}", f"2. {T['b2']}", f"3. {T['b3']}", f"4. {T['b4']}", f"5. {T['audit']}", ""]
    open(os.path.join(BASE, "六相符_同步看板.md"), "w", encoding="utf-8").write("\n".join(L))

# Redacted copy of the reconciliation detail for JSON output and account snapshot.
recon_out = None
if recon is not None:
    try:
        recon_out = json.loads(json.dumps(recon, ensure_ascii=False))
        if REDACT and RR is not None:
            for rr in recon_out.get("rules", []):
                for v in rr.get("variances", []):
                    v["key"] = redact_text(v.get("key", ""))
                    if isinstance(v.get("left"), str):
                        v["left"] = redact_text(v["left"])
                    if isinstance(v.get("right"), str):
                        v["right"] = redact_text(v["right"])
    except ValueError:
        recon_out = recon
elif recon_err:
    recon_out = {"ruleCount": 0, "matched": 0, "varianceCount": 0, "errorCount": 1, "rules": [], "error": recon_err}

acc_out = {}
if rt_p:
    try:
        acc_out = dict(rd_json(rt_p).get("account", {}))
        if REDACT:
            nm = str(acc_out.get("nickname") or acc_out.get("name") or "").strip()
            if nm:
                acc_out["nickname"] = mask_token(nm)
    except (OSError, ValueError):
        acc_out = {}

netsec_out = None
sec_report_written = None
if NS is not None:
    try:
        netsec_out = NS.audit(BASE, plugin_root=ROOT, max_files=120, max_bytes=131072)
        if isinstance(netsec_out.get("workspace"), dict):
            netsec_out["workspace"]["base"] = BASE_DISPLAY
        if isinstance(netsec_out.get("source"), dict):
            netsec_out["source"]["root"] = os.path.basename(os.path.normpath(str(netsec_out["source"].get("root") or ROOT)))
        if A.security_report:
            _sec_name = "六相符_网络安全体检.md"
            with open(os.path.join(BASE, _sec_name), "w", encoding="utf-8") as _sf:
                _sf.write(NS.render_markdown(netsec_out, zh=ZH_OUT))
            sec_report_written = _sec_name
            netsec_out["reportFile"] = _sec_name
    except Exception:  # security posture is advisory; never aborts the reconciliation
        netsec_out = None

out = {
    "plugin": "AllWays Reconcile Board",     "plugin_version": PLUGIN_VERSION,
    "policy_version": POLICY_VERSION, "industry": INDUSTRY,
    "industry_label": IND_LABEL_ZH if ZH_OUT else IND_LABEL_EN,
    "industry_status": IND_STATUS,
    "base": BASE_DISPLAY, "checked_at": STAMP, "now": NOW,
    "elapsed": elapsed, "summary": summary, "pass": pass_n, "warn": warn_n, "fail": fail_n,
    "rows": S, "file_total": file_n, "size_mb": size_mb, "audio_total": aud_n, "asset_total": aud_n,
    "layers": {"A": a_n, "B": b_n, "B3": b3_n, "C": c_n, "D": d_n},
    "account": acc_out,
    "detection": DETECT_INFO,
    "redacted": bool(REDACT), "sample": bool(SAMPLE),
    "profile": {
        "key": INDUSTRY, "label": IND_LABEL_ZH, "labelEn": IND_LABEL_EN, "status": IND_STATUS,
        "entityKey": PROFILE.get("entityKey") or UNI.get("entityKey", ""),
        "entityKeyFields": ENTITY_FIELDS,
        "entityKeyNames": PROFILE.get("entityKeyNames") or UNI.get("entityKeyNames") or [],
        "assetExamples": PROFILE.get("assetExamples") or UNI.get("assetExamples") or [],
        "complianceCues": CUES,
        "complianceCuesEn": CUES_EN,
        "layerLabels": PROFILE.get("layerLabels") or UNI.get("layerLabels") or {},
        "dimensions": PROFILE.get("dimensions") or UNI.get("dimensions") or [],
        "dimensionsEn": PROFILE.get("dimensionsEn") or UNI.get("dimensionsEn") or [],
        "ledgers": PROFILE.get("ledgers") or UNI.get("ledgers") or [],
        "ledgersEn": PROFILE.get("ledgersEn") or UNI.get("ledgersEn") or [],
        "files": PROFILE.get("files") or {},
    },
    "evidence": {
        "realtime": os.path.relpath(rt_p, BASE).replace(os.sep, "/") if rt_p else None,
        "index": os.path.relpath(idx_p, BASE).replace(os.sep, "/") if idx_p else None,
        "manifest": os.path.relpath(all_p, BASE).replace(os.sep, "/") if all_p else None,
        "inventory": os.path.relpath(inv_p, BASE).replace(os.sep, "/") if inv_p else None,
        "assetInventory": os.path.relpath(aud_p, BASE).replace(os.sep, "/") if aud_p else None,
        "verify": os.path.relpath(ver_p, BASE).replace(os.sep, "/") if ver_p else None,
        "syncReport": os.path.relpath(rep_p, BASE).replace(os.sep, "/") if rep_p else None,
        "syncDir": SYNC_DIR,
        "ownership": os.path.relpath(ly_p, BASE).replace(os.sep, "/") if ly_p else None,
    },
    "reconciliation": recon_out if recon_out is not None else None,
    "rules_file": rules_rel,
    "security": netsec_out,
    "security_report": sec_report_written,
    "deep": A.deep, "locale": A.locale,
    "baseline": drift or {},
}
json_p = os.path.join(BASE, "_six_check_summary.json")
open(json_p, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))

if A.save_baseline:
    baseline = {
        "plugin_version": PLUGIN_VERSION, "policy_version": POLICY_VERSION,
        "industry": INDUSTRY, "industry_status": IND_STATUS, "checked_at": STAMP,
        "summary": {"summary": summary, "pass": pass_n, "warn": warn_n, "fail": fail_n},
        "rows": [{"id": r.get("id"), "dimension": r["dimension"], "item": r["item"],
                  "status": r["status"], "measured": r["measured"]} for r in S],
    }
    open(baseline_p, "w", encoding="utf-8").write(json.dumps(baseline, ensure_ascii=False, indent=2))

# Chained SHA-256 audit log (tamper-evident, offline verifiable)
if not A.no_audit:
    audit_p = os.path.join(BASE, "六相符_审计日志.jsonl")
    prev = "0" * 64
    seq = 1
    if os.path.isfile(audit_p):
        with open(audit_p, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    last = json.loads(line)
                    prev = last.get("hash", prev)
                    seq = int(last.get("seq", 0)) + 1
                except (ValueError, AttributeError):
                    continue
    event = {
        "seq": seq,
        "event_id": str(uuid.uuid4()),
        "ts": STAMP,
        "actor": "local-user",
        "tool": "six_check.py",
        "plugin_version": PLUGIN_VERSION,
        "policy_version": POLICY_VERSION,
        "input": {"workspace": BASE_DISPLAY, "industry": INDUSTRY, "deep": A.deep, "strict": A.strict,
                  "format": A.format, "locale": A.locale, "redact": bool(REDACT), "sample": bool(SAMPLE),
                  "rules": rules_rel, "security_report": bool(A.security_report)},
        "output": {"summary": summary, "pass": pass_n, "warn": warn_n, "fail": fail_n, "elapsed": elapsed,
                   "reconcileRules": rec_rules, "reconcileVariances": rec_vars, "reconcileErrors": rec_errs,
                   "securityRisk": (netsec_out or {}).get("riskLevel"),
                   "securityFindings": ((netsec_out or {}).get("workspace") or {}).get("findingCount", 0)},
        "prev_hash": prev,
    }
    event["hash"] = hashlib.sha256(json.dumps(event, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    with open(audit_p, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

print("SIX-CHECK v" + PLUGIN_VERSION, f"[{INDUSTRY}]", summary, "PASS", pass_n, "WARN", warn_n, "FAIL", fail_n, "in", elapsed, "s")
for r in S:
    print(" ", r["status"], r["dimension"], "|", r["measured"])
if netsec_out:
    _nw = netsec_out.get("workspace") or {}
    _ns = netsec_out.get("source") or {}
    _nb = _nw.get("bySeverity") or {}
    print("SECURITY risk=" + str(netsec_out.get("riskLevel", "low"))
          + " high=" + str(_nb.get("high", 0)) + " medium=" + str(_nb.get("medium", 0))
          + " low=" + str(_nb.get("low", 0)) + " source_ok=" + str(_ns.get("ok")))
    if sec_report_written:
        print("SECURITY report:", sec_report_written)
if SAMPLE:
    print("NOTE sample data (--sample): not a formal reconciliation certificate")
if REDACT:
    print("NOTE redacted (--redact): entity keys and account name are masked")
if drift is not None:
    print("BASELINE", f"[{INDUSTRY}/{IND_STATUS}]", drift_text)
    if drift.get("compared"):
        for k in drift.get("new_fail", []):
            print("  NEW FAIL", k)
        for k in drift.get("new_warn", []):
            print("  NEW WARN", k)
        for k in drift.get("resolved", []):
            print("  RESOLVED", k)
if fail_n or (A.strict and warn_n):
    sys.exit(1)
if A.fail_on_drift and drift and drift.get("compared") and drift.get("drift_count"):
    sys.exit(1)
