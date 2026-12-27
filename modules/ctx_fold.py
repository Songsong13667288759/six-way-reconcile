#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reversible layered context folding — fold, unfold, search, status.

Capability class: reversible, incremental, layered context compression
(comparable to DSH ecosystem plugins such as billion-context). Independent
Python standard-library implementation for AllWays Reconcile Board; no
third-party code is bundled and no affiliation is claimed. It is NOT an API
proxy: it never intercepts model traffic, never edits client configuration and
never injects tools into a host conversation. It folds the local text files the
caller names, on disk, inside the workspace:

  fold    chunk each source, extractively fold every chunk into a digest block
          (level 1) and keep the exact chunk text in a content-addressed blob
  refold  fold existing blocks into a higher-level block (LSM-style nesting)
  unfold  restore the exact original text of a block (leaf: verified blob;
          parent: recursive concatenation of its children's originals)
  search  keyword search over folded digests AND optional visible files
  status  window usage, pressure, savings and per-leaf SHA-256 integrity

Every leaf records the SHA-256 of its exact chunk text; `unfold` and `status`
verify it, so a tampered blob is reported (exit code 3), never silently served.
Extractive only: no model, no network. Deterministic block ids and JSON.

Store layout (default `<workspace>/.allways_ctx/`):
  fold_store.json    allways-ctx-fold/1 state (no timestamps)
  blobs/<sha256>.txt exact chunk text, content addressed

Usage:
  python3 ctx_fold.py fold <workspace> <input...> [--window 200000] [--target 0.35]
                          [--focus "a,b"] [--chunk-tokens 1800] [--store DIR] [--json]
  python3 ctx_fold.py refold <workspace> <block-id...> [--target 0.35] [--json]
  python3 ctx_fold.py unfold <workspace> <block-id> [--out FILE] [--json]
  python3 ctx_fold.py search <workspace> <query> [--visible PATH...] [--json]
  python3 ctx_fold.py status <workspace> [--window N] [--json]

Exit codes: 0 ok; 2 bad path/usage/unknown block; 3 integrity failure.
"""
import argparse
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ctx_ledger as ledger  # noqa: E402  (same directory, stdlib only)

FOLD_SCHEMA = "allways-ctx-fold/1"
STORE_DIR = ".allways_ctx"
STORE_FILE = "fold_store.json"
BLOB_DIR = "blobs"
DEFAULT_WINDOW = 200000
DEFAULT_TARGET = 0.35
DEFAULT_CHUNK_TOKENS = 1800
TEXT_EXTS = (".md", ".txt", ".log", ".jsonl", ".csv", ".tsv", ".py", ".json", ".yml", ".yaml", ".html", ".sh")
SKIP_DIRS = {".git", "__pycache__", ".workbuddy", STORE_DIR, ".allways_ctx", ".codebuddy-plugin", "node_modules"}
BLOCK_ID = re.compile(r"^f[0-9]+-[0-9a-f]{8}$")
PRESSURE = ((60, "ok"), (85, "elevated"), (100, "high"))


def _manifest_version():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for rel in (os.path.join(".codebuddy-plugin", "plugin.json"), "version.json"):
        try:
            with open(os.path.join(root, rel), encoding="utf-8") as f:
                return str(json.load(f).get("version", "0.0.0")).split("+")[0]
        except (OSError, ValueError):
            continue
    return "0.0.0"


PLUGIN_VERSION = _manifest_version()


class FoldError(Exception):
    def __init__(self, message, code=2):
        super(FoldError, self).__init__(message)
        self.code = code


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _inside(ws, rel, must_exist=True):
    if not isinstance(rel, str) or not rel.strip() or "\x00" in rel:
        raise FoldError("path must be a non-empty workspace-relative string")
    full = os.path.abspath(os.path.join(ws, rel))
    try:
        ok = os.path.commonpath([ws, full]) == ws
    except ValueError:
        ok = False
    if not ok:
        raise FoldError("path escapes the workspace: " + rel)
    if must_exist and not os.path.exists(full):
        raise FoldError("path not found inside workspace: " + rel)
    return full


def _store_dir(ws, raw):
    full = _inside(ws, raw or STORE_DIR, must_exist=False)
    if full == ws:
        raise FoldError("'store' must be a sub-directory of the workspace")
    return full


def pressure_of(share):
    if share is None:
        return "unknown"
    for limit, name in PRESSURE:
        if share <= limit:
            return name
    return "over"


def load_store(store_dir, create=False):
    path = os.path.join(store_dir, STORE_FILE)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as exc:
            raise FoldError("unreadable fold store: %s" % exc)
        if not isinstance(data, dict) or data.get("schema") != FOLD_SCHEMA:
            raise FoldError("unexpected fold store schema")
        data.setdefault("blocks", [])
        data.setdefault("nextSeq", len(data["blocks"]) + 1)
        return data
    if not create:
        return None
    return {"schema": FOLD_SCHEMA, "pluginVersion": PLUGIN_VERSION,
            "window": DEFAULT_WINDOW, "target": DEFAULT_TARGET,
            "nextSeq": 1, "blocks": []}


def save_store(store_dir, store):
    os.makedirs(os.path.join(store_dir, BLOB_DIR), exist_ok=True)
    path = os.path.join(store_dir, STORE_FILE)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(json.dumps(store, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, path)


def blocks_by_id(store):
    return {b["id"]: b for b in store.get("blocks", [])}


def chunk_text(text, chunk_tokens):
    """Split text into line-aligned chunks of roughly chunk_tokens each."""
    lines = text.splitlines(keepends=True)
    if not lines:
        return []
    chunks, buf, cur, start = [], [], 0, 1
    for i, line in enumerate(lines, 1):
        buf.append(line)
        cur += ledger.est_tokens(line)
        if cur >= chunk_tokens:
            chunks.append({"text": "".join(buf), "lineStart": start, "lineEnd": i})
            buf, cur, start = [], 0, i + 1
    if buf:
        chunks.append({"text": "".join(buf), "lineStart": start, "lineEnd": len(lines)})
    return chunks


def _trim_tokens(text, budget):
    if ledger.est_tokens(text) <= budget:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ledger.est_tokens(text[:mid]) <= budget:
            lo = mid
        else:
            hi = mid - 1
    cut = text[:lo].rstrip()
    return cut if cut else text[:max(1, lo)]


def make_digest(text, budget, focus=()):
    """Extractive digest within budget: fact/id cues, first sentence, focus boost."""
    units = ledger.split_units(text)
    if not units:
        return ""
    scored = []
    for idx, u in enumerate(units):
        s, is_fact = ledger.score_unit(u["text"], idx == 0)
        for term in focus:
            if term and term.lower() in u["text"].lower():
                s += 3.0
        scored.append((round(s, 3), idx, is_fact, u["text"]))
    scored.sort(key=lambda x: (-x[0], x[1]))
    picked, used = [], 0
    for s, idx, is_fact, utext in scored:
        cost = ledger.est_tokens(utext) + 1
        if picked and used + cost > budget:
            continue
        picked.append((idx, utext))
        used += cost
        if used >= budget:
            break
    picked.sort(key=lambda x: x[0])
    out = " ".join(t for _, t in picked)
    return _trim_tokens(out, budget)


def _collect_text_files(ws, inputs):
    files = []
    for item in inputs:
        full = _inside(ws, item)
        if os.path.isdir(full):
            for root, dirs, names in os.walk(full):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in sorted(names):
                    if name.lower().endswith(TEXT_EXTS):
                        files.append(os.path.join(root, name))
        elif os.path.isfile(full):
            files.append(full)
        else:
            raise FoldError("unsupported input: " + item)
    seen, out = set(), []
    for full in files:
        real = os.path.realpath(full)
        if real not in seen:
            seen.add(real)
            out.append(full)
    return sorted(out, key=lambda p: os.path.relpath(p, ws).replace(os.sep, "/"))


def _write_blob(store_dir, text):
    sha = _sha(text)
    os.makedirs(os.path.join(store_dir, BLOB_DIR), exist_ok=True)
    path = os.path.join(store_dir, BLOB_DIR, sha + ".txt")
    if not os.path.isfile(path):
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    return sha


def _leaf_id(rel, line_start, line_end, text):
    key = "%s\x00%d\x00%d\x00%s" % (rel, line_start, line_end, text)
    return "f1-" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:8]


def _parent_id(level, child_ids):
    return "f%d-%s" % (level, hashlib.sha256("|".join(child_ids).encode("utf-8")).hexdigest()[:8])


def _roots(store):
    """Blocks not referenced as a child by any other block."""
    referenced = set()
    for b in store["blocks"]:
        for s in b.get("sources", []):
            if s.get("kind") == "block":
                referenced.add(s["id"])
    return [b for b in store["blocks"] if b["id"] not in referenced]


def totals_of(store):
    roots = _roots(store)
    original = sum(b["originalTokens"] for b in roots)
    visible = sum(b["digestTokens"] for b in roots)
    saved = max(0, original - visible)
    levels = sorted({b["level"] for b in store["blocks"]})
    return {"blocks": len(store["blocks"]), "rootBlocks": len(roots), "levels": levels,
            "originalTokens": original, "digestTokens": visible, "savedTokens": saved,
            "ratio": round(visible / original, 4) if original else 1.0,
            "savingsPct": round(saved * 100.0 / original, 1) if original else 0.0}


def usage_of(store, window):
    tot = totals_of(store)
    share = round(tot["digestTokens"] * 100.0 / window, 2) if window else None
    return {"window": window, "visibleTokens": tot["digestTokens"], "budgetShare": share,
            "pressure": pressure_of(share), "withinWindow": tot["digestTokens"] <= window}


def _leaf_verify(store_dir, block):
    src = block["sources"][0]
    path = os.path.join(store_dir, BLOB_DIR, src["sha256"] + ".txt")
    if not os.path.isfile(path):
        return False, "missing blob " + src["sha256"][:12]
    try:
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
    except OSError as exc:
        return False, "unreadable blob: %s" % exc
    if _sha(text) != src["sha256"]:
        return False, "sha256 mismatch for " + block["id"]
    return True, text


def _unfold_text(store_dir, by_id, block_id, stack=None):
    """Return (verified, text, reason). Verifies every leaf on the way."""
    stack = stack or []
    if block_id in stack:
        return False, "", "cycle detected at " + block_id
    b = by_id.get(block_id)
    if b is None:
        raise FoldError("unknown block: " + block_id)
    if b["level"] == 1:
        ok, text = _leaf_verify(store_dir, b)
        return (True, text, "") if ok else (False, "", text)
    parts, n = [], 0
    for src in b.get("sources", []):
        if src.get("kind") != "block":
            return False, "", "unexpected source kind in parent block"
        ok, text, reason = _unfold_text(store_dir, by_id, src["id"], stack + [block_id])
        if not ok:
            return False, "", reason
        parts.append(text)
        n += 1
    if n == 0:
        return False, "", "parent block has no children"
    return True, "".join(parts), ""


def integrity_of(store_dir, store):
    by_id = blocks_by_id(store)
    leaves_ok, checked, broken = 0, 0, []
    for b in store["blocks"]:
        if b["level"] != 1:
            continue
        checked += 1
        ok, _text = _leaf_verify(store_dir, b)
        if ok:
            leaves_ok += 1
        else:
            broken.append(b["id"])
    for b in store["blocks"]:
        if b["level"] > 1:
            ok, _t, reason = _unfold_text(store_dir, by_id, b["id"])
            if not ok:
                broken.append(b["id"])
    return {"checked": checked, "ok": not broken, "broken": sorted(set(broken)),
            "leavesOk": leaves_ok}


# ---------------------------------------------------------------- commands

def cmd_fold(ws, args):
    store_dir = _store_dir(ws, args.store)
    store = load_store(store_dir, create=True)
    window = args.window if args.window is not None else int(store.get("window", DEFAULT_WINDOW))
    if window < 1:
        raise FoldError("'window' must be a positive integer")
    target = args.target if args.target is not None else float(store.get("target", DEFAULT_TARGET))
    if not (0.05 <= target <= 0.95):
        raise FoldError("'target' must be between 0.05 and 0.95")
    focus = [t.strip() for t in (args.focus or "").replace("\u3001", ",").split(",") if t.strip()]
    chunk_tokens = args.chunk_tokens or DEFAULT_CHUNK_TOKENS
    if chunk_tokens < 20:
        raise FoldError("'chunk-tokens' must be >= 20")
    files = _collect_text_files(ws, args.inputs)
    if not files:
        raise FoldError("no readable text input")
    existing = blocks_by_id(store)
    created, skipped = [], 0
    for full in files:
        rel = os.path.relpath(full, ws).replace(os.sep, "/")
        try:
            with open(full, encoding="utf-8", errors="replace", newline="") as f:
                text = f.read()
        except OSError as exc:
            raise FoldError("cannot read %s: %s" % (rel, exc))
        for chunk in chunk_text(text, chunk_tokens):
            ctext = chunk["text"]
            orig = ledger.est_tokens(ctext)
            bid = _leaf_id(rel, chunk["lineStart"], chunk["lineEnd"], ctext)
            if bid in existing:
                skipped += 1
                continue
            sha = _write_blob(store_dir, ctext)
            budget = max(24, int(orig * target))
            digest = make_digest(ctext, budget, focus)
            dt = ledger.est_tokens(digest)
            block = {
                "id": bid, "level": 1, "seq": store["nextSeq"],
                "sources": [{"kind": "file", "path": rel,
                             "lines": [chunk["lineStart"], chunk["lineEnd"]], "sha256": sha}],
                "originalTokens": orig, "digestTokens": dt, "savedTokens": max(0, orig - dt),
                "ratio": round(dt / orig, 4) if orig else 1.0,
                "digest": digest, "focus": focus,
            }
            store["nextSeq"] += 1
            store["blocks"].append(block)
            existing[bid] = block
            created.append(block)
    store["window"] = window
    store["target"] = target
    save_store(store_dir, store)
    out = {"schema": FOLD_SCHEMA, "command": "fold", "pluginVersion": PLUGIN_VERSION,
           "store": os.path.relpath(store_dir, ws).replace(os.sep, "/"),
           "folded": [{k: b[k] for k in ("id", "level", "seq", "sources", "originalTokens",
                                          "digestTokens", "savedTokens", "ratio")} for b in created],
           "skipped": skipped, "totals": totals_of(store), "windowUsage": usage_of(store, window)}
    return out, 0


def cmd_refold(ws, args):
    store_dir = _store_dir(ws, args.store)
    store = load_store(store_dir)
    if not store:
        raise FoldError("no fold store: run fold first")
    by_id = blocks_by_id(store)
    ids, seen = [], set()
    for raw in args.blocks:
        bid = raw.strip()
        if not BLOCK_ID.match(bid) or bid not in by_id or bid in seen:
            raise FoldError("unknown or duplicate block: " + raw)
        seen.add(bid)
        ids.append(bid)
    if len(ids) < 2:
        raise FoldError("refold needs at least two existing block ids")
    target = args.target if args.target is not None else float(store.get("target", DEFAULT_TARGET))
    level = max(by_id[i]["level"] for i in ids) + 1
    pid = _parent_id(level, ids)
    if pid in by_id:
        out = {"schema": FOLD_SCHEMA, "command": "refold", "pluginVersion": PLUGIN_VERSION,
               "skipped": True, "block": {k: by_id[pid].get(k) for k in ("id", "level", "digestTokens", "originalTokens")},
               "totals": totals_of(store)}
        return out, 0
    children_digest = "\n".join("[%s] %s" % (i, by_id[i]["digest"]) for i in ids)
    orig = sum(by_id[i]["originalTokens"] for i in ids)
    budget = max(24, int(orig * target))
    digest = make_digest(children_digest, budget, [])
    dt = ledger.est_tokens(digest)
    block = {
        "id": pid, "level": level, "seq": store["nextSeq"],
        "sources": [{"kind": "block", "id": i} for i in ids],
        "originalTokens": orig, "digestTokens": dt, "savedTokens": max(0, orig - dt),
        "ratio": round(dt / orig, 4) if orig else 1.0,
        "digest": digest, "focus": [],
    }
    store["nextSeq"] += 1
    store["blocks"].append(block)
    save_store(store_dir, store)
    out = {"schema": FOLD_SCHEMA, "command": "refold", "pluginVersion": PLUGIN_VERSION,
           "skipped": False, "block": block, "totals": totals_of(store)}
    return out, 0


def cmd_unfold(ws, args):
    store_dir = _store_dir(ws, args.store)
    store = load_store(store_dir)
    if not store:
        raise FoldError("no fold store: run fold first")
    bid = args.block.strip()
    if not BLOCK_ID.match(bid):
        raise FoldError("invalid block id: " + args.block)
    by_id = blocks_by_id(store)
    if bid not in by_id:
        raise FoldError("unknown block: " + bid)
    ok, text, reason = _unfold_text(store_dir, by_id, bid)
    b = by_id[bid]
    out = {"schema": FOLD_SCHEMA, "command": "unfold", "pluginVersion": PLUGIN_VERSION,
           "id": bid, "level": b["level"], "verified": ok, "bytes": len(text.encode("utf-8")),
           "sha256": _sha(text) if ok else None}
    if not ok:
        out["error"] = reason
        return out, 3
    if args.out:
        target = _inside(ws, args.out, must_exist=False)
        parent = os.path.dirname(target)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        out["out"] = os.path.relpath(target, ws).replace(os.sep, "/")
    else:
        out["content"] = text
    return out, 0


def cmd_search(ws, args):
    store_dir = _store_dir(ws, args.store)
    store = load_store(store_dir)
    terms = [t for t in re.split(r"[\s,]+", args.query.strip()) if t][:8]
    if not terms:
        raise FoldError("query must contain at least one term")
    lows = [t.lower() for t in terms]
    hits = []
    if store:
        for b in sorted(store["blocks"], key=lambda x: (-x["level"], x["seq"])):
            for ln, line in enumerate(b.get("digest", "").splitlines(), 1):
                low = line.lower()
                if all(t in low for t in lows):
                    hits.append({"where": "fold:" + b["id"], "level": b["level"], "line": ln,
                                 "text": line.strip()[:240],
                                 "hits": sum(low.count(t) for t in lows)})
    for rel in (args.visible or []):
        full = _inside(ws, rel)
        if os.path.isdir(full):
            found = _collect_text_files(ws, [rel])
        elif os.path.isfile(full):
            found = [full]
        else:
            found = []
        for path in found:
            r = os.path.relpath(path, ws).replace(os.sep, "/")
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError:
                continue
            for ln, line in enumerate(lines, 1):
                low = line.lower()
                if all(t in low for t in lows):
                    hits.append({"where": r + ":" + str(ln), "level": 0, "line": ln,
                                 "text": line.strip()[:240],
                                 "hits": sum(low.count(t) for t in lows)})
    hits.sort(key=lambda h: (-h["hits"], h["where"], h["line"]))
    fold_n = sum(1 for h in hits if h["where"].startswith("fold:"))
    out = {"schema": FOLD_SCHEMA, "command": "search", "pluginVersion": PLUGIN_VERSION,
           "query": args.query, "terms": terms, "hits": hits[:200],
           "total": len(hits), "byWhere": {"fold": fold_n, "visible": len(hits) - fold_n}}
    return out, 0


def cmd_status(ws, args):
    store_dir = _store_dir(ws, args.store)
    store = load_store(store_dir)
    if not store:
        return {"schema": FOLD_SCHEMA, "command": "status", "pluginVersion": PLUGIN_VERSION,
                "empty": True, "store": os.path.relpath(store_dir, ws).replace(os.sep, "/"),
                "totals": {"blocks": 0, "rootBlocks": 0, "levels": [], "originalTokens": 0,
                           "digestTokens": 0, "savedTokens": 0, "ratio": 1.0, "savingsPct": 0.0},
                "windowUsage": {"window": args.window or DEFAULT_WINDOW, "visibleTokens": 0,
                                "budgetShare": 0.0, "pressure": "ok", "withinWindow": True},
                "integrity": {"checked": 0, "ok": True, "broken": [], "leavesOk": 0}, "blocks": []}, 0
    window = args.window if args.window is not None else int(store.get("window", DEFAULT_WINDOW))
    out = {"schema": FOLD_SCHEMA, "command": "status", "pluginVersion": PLUGIN_VERSION,
           "empty": False, "store": os.path.relpath(store_dir, ws).replace(os.sep, "/"),
           "totals": totals_of(store), "windowUsage": usage_of(store, window),
           "integrity": integrity_of(store_dir, store),
           "blocks": [{"id": b["id"], "level": b["level"], "seq": b.get("seq"),
                       "sources": [s.get("path") or s.get("id") for s in b.get("sources", [])],
                       "originalTokens": b["originalTokens"], "digestTokens": b["digestTokens"],
                       "savedTokens": b["savedTokens"], "ratio": b["ratio"],
                       "focus": b.get("focus", [])} for b in sorted(store["blocks"], key=lambda x: x.get("seq", 0))]}
    return out, 0


# ---------------------------------------------------------------- rendering

def render_text(cmd, out, locale):
    zh = locale == "zh"
    if cmd == "status":
        t = out["totals"]
        u = out["windowUsage"]
        ig = out["integrity"]
        if out.get("empty"):
            return ("尚无折叠账本。" if zh else "No fold store yet.")
        lines = [
            ("折叠状态" if zh else "Fold status") + " · " + out["store"],
            ("块 %d（顶层 %d）· 层级 %s · 原始 %d tokens → 可见 %d tokens · 节省 %.1f%%" if zh else
             "blocks %d (roots %d) · levels %s · %d original tokens -> %d visible tokens · saved %.1f%%")
            % (t["blocks"], t["rootBlocks"], ",".join(map(str, t["levels"])), t["originalTokens"],
               t["digestTokens"], t["savingsPct"]),
            (("窗口 %d · 占比 %s%% · 压力 %s" if zh else "window %d · share %s%% · pressure %s")
             % (u["window"], u["budgetShare"], u["pressure"])),
            (("完整性：%s（校验 %d 叶子）" if zh else "integrity: %s (%d leaves checked)")
             % (("正常" if ig["ok"] else "异常：" + ", ".join(ig["broken"])), ig["checked"])),
            "",
            ("| id | 层级 | 原始tokens | 摘要tokens | 比例 | 来源 |" if zh else
             "| id | level | original | digest | ratio | sources |"),
            "|---|---|---|---|---|---|",
        ]
        for b in out["blocks"]:
            lines.append("| `%s` | %d | %d | %d | %.2f | %s |" % (
                b["id"], b["level"], b["originalTokens"], b["digestTokens"], b["ratio"],
                ", ".join("`%s`" % s for s in b["sources"][:3])))
        return "\n".join(lines) + "\n"
    if cmd == "search":
        lines = [("搜索 %r · 命中 %d（折叠 %d / 可见 %d）" if zh else "search %r · %d hits (fold %d / visible %d)")
                 % (out["query"], out["total"], out["byWhere"]["fold"], out["byWhere"]["visible"])]
        for h in out["hits"][:30]:
            lines.append("  [%s] %s" % (h["where"], h["text"]))
        return "\n".join(lines) + "\n"
    if cmd == "fold":
        t = out["totals"]
        lines = [("新折叠 %d 块，跳过 %d（已存在）" if zh else "folded %d blocks, skipped %d existing")
                 % (len(out["folded"]), out["skipped"]),
                 ("合计：块 %d（顶层 %d）· 原始 %d → 可见 %d tokens · 节省 %.1f%% · 窗口 %d · 压力 %s" if zh else
                  "totals: %d blocks (%d roots) · %d -> %d tokens · saved %.1f%% · window %d · pressure %s")
                 % (t["blocks"], t["rootBlocks"], t["originalTokens"], t["digestTokens"],
                    t["savingsPct"], out["windowUsage"]["window"], out["windowUsage"]["pressure"])]
        for b in out["folded"]:
            lines.append("  + %s  %s:%d-%d  %d -> %d tokens" % (
                b["id"], b["sources"][0]["path"], b["sources"][0]["lines"][0],
                b["sources"][0]["lines"][1], b["originalTokens"], b["digestTokens"]))
        return "\n".join(lines) + "\n"
    if cmd == "refold":
        b = out["block"]
        t = out["totals"]
        head = ("已存在，跳过" if out.get("skipped") and zh else "already exists, skipped") if out.get("skipped") else \
               ("已折叠为上层块" if zh else "folded into parent block")
        return "%s %s (level %s) · %d -> %d tokens · totals %d blocks\n" % (
            head, b["id"], b["level"], b.get("originalTokens", 0), b.get("digestTokens", 0), t["blocks"])
    if cmd == "unfold":
        if not out.get("verified"):
            reason = out.get("error") or "SHA-256 mismatch"
            return (("还原校验失败：%s（block %s，exit 3）\n" % (reason, out.get("id"))) if zh else
                    ("unfold verification failed: %s (block %s, exit 3)\n" % (reason, out.get("id"))))
        dig = out.get("sha256") or ""
        return ("已还原 %s（level %d，%d 字节，SHA-256 %s）\n" % (out["id"], out["level"], out["bytes"], dig[:16])) \
            if zh else ("restored %s (level %d, %d bytes, SHA-256 %s)\n" % (
                out["id"], out["level"], out["bytes"], dig[:16]))
    return json.dumps(out, ensure_ascii=False, indent=2) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Reversible layered context folding")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("workspace")
        p.add_argument("--store", default=STORE_DIR, help="Store directory inside the workspace")
        p.add_argument("--locale", choices=("zh", "en"), default="zh")
        p.add_argument("--json", action="store_true", help="Print JSON instead of text")

    p = sub.add_parser("fold")
    common(p)
    p.add_argument("inputs", nargs="+")
    p.add_argument("--window", type=int, default=None)
    p.add_argument("--target", type=float, default=None, help="Digest budget ratio of original tokens")
    p.add_argument("--focus", default="", help="Comma-separated focus terms that boost matching sentences")
    p.add_argument("--chunk-tokens", type=int, default=DEFAULT_CHUNK_TOKENS)
    p.set_defaults(func=cmd_fold)

    p = sub.add_parser("refold")
    common(p)
    p.add_argument("blocks", nargs="+")
    p.add_argument("--target", type=float, default=None)
    p.set_defaults(func=cmd_refold)

    p = sub.add_parser("unfold")
    common(p)
    p.add_argument("block")
    p.add_argument("--out", help="Write restored original text to this workspace-relative file")
    p.set_defaults(func=cmd_unfold)

    p = sub.add_parser("search")
    common(p)
    p.add_argument("query")
    p.add_argument("--visible", nargs="*", help="Workspace-relative visible files/dirs to search too")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("status")
    common(p)
    p.add_argument("--window", type=int, default=None)
    p.set_defaults(func=cmd_status)

    A = ap.parse_args()
    ws = os.path.abspath(os.path.expanduser(A.workspace))
    if not os.path.isdir(ws):
        print("ERROR: workspace not found: " + ws, file=sys.stderr)
        return 2
    try:
        out, rc = A.func(ws, A)
    except FoldError as exc:
        if A.json:
            print(json.dumps({"schema": FOLD_SCHEMA, "command": A.cmd, "error": str(exc), "exit_code": exc.code},
                             ensure_ascii=False))
        else:
            print("ERROR: " + str(exc), file=sys.stderr)
        return exc.code
    if A.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        text = render_text(A.cmd, out, A.locale)
        if rc:
            sys.stderr.write(text)
        else:
            sys.stdout.write(text)
    return rc


if __name__ == "__main__":
    sys.exit(main())
