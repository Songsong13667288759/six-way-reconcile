#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Capability catalog — local market browse, search, integrity check, listing export.

Capability class: in-client plugin market browse/search (comparable to DSH
ecosystem plugins such as dsh-market). Independent Python standard-library
implementation for AllWays Reconcile Board; it lists only capabilities bundled
with this plugin, downloads nothing and claims no affiliation with dsh-market.

Usage:
    python3 catalog.py list [--tag TAG] [--kind module] [--surface cli|mcp] [--json]
    python3 catalog.py search <terms...> [--json]
    python3 catalog.py info <id>
    python3 catalog.py check
    python3 catalog.py new-industry <key> [--label "..."] [--label-en "..."] [--dry-run]
    python3 catalog.py export --edition cn|global [--format json|md] [--out FILE]

Exit codes: 0 ok; 1 integrity failure or unknown id; 2 bad usage.
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "modules", "catalog", "catalog.json")
if not os.path.isfile(CATALOG):
    _flat_catalog = os.path.join(ROOT, "modules", "catalog.json")
    if os.path.isfile(_flat_catalog):
        CATALOG = _flat_catalog
INDUSTRIES = os.path.join(ROOT, "profiles", "industries.json")
TEMPLATE = os.path.join(ROOT, "profiles", "_template.json")
STATUS_LADDER = ("framework", "configured", "tested", "verified")
FILE_ROLES = ("inventory", "manifest", "assetInventory", "ownership", "verify", "syncReport")
LAYERS = ("A", "B", "B3", "C", "D")
SKILL_ENTRY_PREFIX = "skills/six-way-reconcile-dashboard/"


def package_layout():
    """'plugin' for the full plugin tree, 'skill' for a standalone skill package."""
    if os.path.isfile(os.path.join(ROOT, ".codebuddy-plugin", "plugin.json")):
        return "plugin"
    if os.path.isfile(os.path.join(ROOT, "version.json")) or os.path.isfile(os.path.join(ROOT, "SKILL.md")):
        return "skill"
    return "plugin"


def manifest_version():
    for rel in (os.path.join(".codebuddy-plugin", "plugin.json"), "version.json"):
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                return str(json.load(f).get("version", "0.0.0")).split("+")[0]
        except (OSError, ValueError):
            continue
    return ""


def load_catalog():
    with open(CATALOG, encoding="utf-8") as f:
        return json.load(f)


def text_blob(entry):
    parts = [entry.get("id", ""), entry.get("name", ""), entry.get("nameZh", ""),
             entry.get("summary", ""), entry.get("summaryZh", ""), entry.get("parityOf") or ""]
    parts.extend(entry.get("tags", []))
    return " ".join(parts).lower()


def score(entry, terms):
    blob = text_blob(entry)
    total = 0
    for term in terms:
        t = term.lower()
        if not t:
            continue
        if t == entry.get("id", "").lower():
            total += 6
        if t in entry.get("tags", []) or t in [x.lower() for x in entry.get("tags", [])]:
            total += 4
        if t in entry.get("id", "").lower():
            total += 3
        total += blob.count(t)
    return total


def print_table(entries, as_json, locale):
    if as_json:
        print(json.dumps(entries, ensure_ascii=False, indent=2))
        return
    zh = locale == "zh"
    print("| id | " + ("名称" if zh else "Name") + " | " + ("类型" if zh else "Kind") + " | "
          + ("入口" if zh else "Entry") + " | " + ("说明" if zh else "Summary") + " |")
    print("|---|---|---|---|---|")
    for e in entries:
        name = e.get("nameZh") if zh else e.get("name")
        summary = e.get("summaryZh") if zh else e.get("summary")
        print(f"| `{e['id']}` | {name} | {e.get('kind', '')} | `{e.get('entry', '')}` | {summary} |")


def cmd_list(args):
    cat = load_catalog()
    entries = cat.get("entries", [])
    if args.tag:
        tag = args.tag.lower()
        entries = [e for e in entries if tag in [t.lower() for t in e.get("tags", [])]]
    if args.kind:
        entries = [e for e in entries if e.get("kind") == args.kind]
    if getattr(args, "surface", None):
        entries = [e for e in entries if e.get("surface") == args.surface]
    print_table(entries, args.json, args.locale)
    return 0


def cmd_search(args):
    cat = load_catalog()
    terms = args.terms
    ranked = []
    for e in cat.get("entries", []):
        s = score(e, terms)
        if s > 0:
            ranked.append((s, e))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    hits = [dict(e, _score=s) for s, e in ranked]
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    elif not hits:
        print("no capability matched:", " ".join(terms))
    else:
        print_table(hits, False, args.locale)
        print("\ntop match: " + hits[0]["id"] + f" (score {hits[0]['_score']})")
    return 0


def cmd_info(args):
    cat = load_catalog()
    for e in cat.get("entries", []):
        if e.get("id") == args.id:
            exists = os.path.isfile(os.path.join(ROOT, e.get("entry", "")))
            out = dict(e)
            out["entryExists"] = exists
            print(json.dumps(out, ensure_ascii=False, indent=2))
            return 0 if exists else 1
    print(f"ERROR: unknown capability id: {args.id}", file=sys.stderr)
    return 1


def validate_profile(name, prof):
    """Return a list of problems for one industry profile (v7 key-field truth)."""
    out = []
    if not isinstance(prof, dict):
        return [f"{name}: profile must be an object"]
    if not isinstance(prof.get("label"), str) or not prof.get("label", "").strip():
        out.append(f"{name}: missing label")
    if not isinstance(prof.get("labelEn"), str) or not prof.get("labelEn", "").strip():
        out.append(f"{name}: missing labelEn")
    if prof.get("status") not in STATUS_LADDER:
        out.append(f"{name}: status {prof.get('status')!r} not in {STATUS_LADDER}")
    fields = prof.get("entityKeyFields")
    if not isinstance(fields, list) or not fields or not all(isinstance(x, str) and x.strip() for x in fields):
        out.append(f"{name}: entityKeyFields must be a non-empty list of strings")
        fields = []
    elif len(set(fields)) != len(fields):
        out.append(f"{name}: entityKeyFields contains duplicates")
    names = prof.get("entityKeyNames")
    if not isinstance(names, list) or not names:
        out.append(f"{name}: entityKeyNames must be a non-empty list")
        names = []
    aliases = prof.get("entityKeyAliases")
    if aliases is not None and not isinstance(aliases, dict):
        out.append(f"{name}: entityKeyAliases must be an object")
        aliases = {}
    aliases = aliases or {}
    for f in fields:
        if f not in names:
            out.append(f"{name}: entityKeyFields field {f!r} missing from entityKeyNames")
        if f not in aliases:
            out.append(f"{name}: entityKeyFields field {f!r} missing from entityKeyAliases")
        else:
            av = aliases[f]
            if not isinstance(av, list) or not all(isinstance(x, str) and x.strip() for x in av):
                out.append(f"{name}: entityKeyAliases[{f!r}] must be a list of strings")
    for f, av in aliases.items():
        if f not in fields:
            out.append(f"{name}: entityKeyAliases key {f!r} is not in entityKeyFields")
        elif isinstance(av, list):
            for a in av:
                if isinstance(a, str) and a not in names:
                    out.append(f"{name}: alias {a!r} of {f!r} missing from entityKeyNames")
    ll = prof.get("layerLabels")
    if not isinstance(ll, dict) or any(k not in ll for k in LAYERS):
        out.append(f"{name}: layerLabels must define A/B/B3/C/D")
    else:
        for k in LAYERS:
            v = ll[k]
            if not isinstance(v, dict) or not str(v.get("zh", "")).strip() or not str(v.get("en", "")).strip():
                out.append(f"{name}: layerLabels[{k}] needs zh and en")
    for zh_k, en_k in (("p0", "p0En"), ("p1", "p1En"), ("p2", "p2En")):
        zh_v, en_v = prof.get(zh_k, []), prof.get(en_k, [])
        if not isinstance(zh_v, list) or not isinstance(en_v, list):
            out.append(f"{name}: {zh_k}/{en_k} must be lists")
        elif len(zh_v) != len(en_v):
            out.append(f"{name}: {zh_k} ({len(zh_v)}) and {en_k} ({len(en_v)}) length mismatch")
    fl = prof.get("files")
    if fl is not None:
        if not isinstance(fl, dict):
            out.append(f"{name}: files must be an object")
        else:
            for role in FILE_ROLES:
                v = fl.get(role)
                if not isinstance(v, list) or not v or not all(isinstance(x, str) and x.strip() for x in v):
                    out.append(f"{name}: files.{role} must be a non-empty list of glob strings")
    elif prof.get("status") in ("configured", "tested"):
        out.append(f"{name}: status {prof.get('status')} requires a files role map")
    return out


def cmd_new_industry(args):
    key = (args.key or "").strip()
    if not key or not all(ch.isalnum() or ch in "-_" for ch in key):
        print("ERROR: key must be a simple slug (letters, digits, - or _)", file=sys.stderr)
        return 2
    if not os.path.isfile(TEMPLATE):
        print(f"ERROR: template missing: {TEMPLATE}", file=sys.stderr)
        return 2
    with open(INDUSTRIES, encoding="utf-8") as f:
        data = json.load(f)
    inds = data.setdefault("industries", {})
    if key in inds or key == "universal":
        print(f"ERROR: industry profile already exists: {key}", file=sys.stderr)
        return 1
    with open(TEMPLATE, encoding="utf-8") as f:
        prof = json.load(f)
    if args.label:
        prof["label"] = args.label
    else:
        prof["label"] = f"新行业（{key}）"
    if args.label_en:
        prof["labelEn"] = args.label_en
    else:
        prof["labelEn"] = f"New Industry ({key})"
    prof["templateKey"] = key
    problems = validate_profile(key, prof)
    if problems:
        for p in problems:
            print("  -", p, file=sys.stderr)
        return 1
    inds[key] = prof
    if args.dry_run:
        print(json.dumps(prof, ensure_ascii=False, indent=2))
        print(f"INDUSTRY scaffold (dry-run): {key} — not written")
        return 0
    with open(INDUSTRIES, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"INDUSTRY scaffold written: {key} (status=configured) -> {INDUSTRIES}")
    print("Next: replace domain fields, add verify data, then raise status configured -> tested -> verified.")
    return 0


def cmd_check(_args):
    cat = load_catalog()
    entries = cat.get("entries", [])
    layout = package_layout()
    ids, problems = set(), []
    skipped_mcp = 0
    for e in entries:
        cid = e.get("id")
        if not cid or cid in ids:
            problems.append(f"missing or duplicate id: {cid!r}")
        ids.add(cid)
        entry = e.get("entry", "")
        if layout == "skill" and e.get("surface") == "mcp":
            skipped_mcp += 1  # MCP surface ships only in the full plugin / Global edition
        else:
            rel = entry[len(SKILL_ENTRY_PREFIX):] if (layout == "skill" and entry.startswith(SKILL_ENTRY_PREFIX)) else entry
            if not os.path.isfile(os.path.join(ROOT, rel)):
                problems.append(f"{cid}: entry missing: {entry}")
        if not e.get("summary") or not e.get("summaryZh") or not e.get("nameZh"):
            problems.append(f"{cid}: missing bilingual summary/summaryZh/nameZh")
        tags = e.get("tags")
        if not isinstance(tags, list) or not tags or not all(isinstance(t, str) and t.strip() for t in tags):
            problems.append(f"{cid}: missing tags or non-string tag")
        if not isinstance(e.get("entry"), str) or not e["entry"] or e["entry"].startswith("/") or ".." in e["entry"].split("/"):
            problems.append(f"{cid}: entry must be a relative path inside the plugin")
        if not isinstance(e.get("summary"), str) or not e["summary"].strip():
            problems.append(f"{cid}: missing English summary")
        if not isinstance(e.get("summaryZh"), str) or not e["summaryZh"].strip():
            problems.append(f"{cid}: missing Chinese summaryZh")
        if not isinstance(cid, str) or not cid or not all(ch.isalnum() or ch in "-_" for ch in cid):
            problems.append(f"{cid!r}: id must be a simple slug")
        if "parityOf" in e and e["parityOf"] is not None and not isinstance(e["parityOf"], str):
            problems.append(f"{cid}: parityOf must be a string or null")
        if e.get("surface") not in ("cli", "mcp"):
            problems.append(f"{cid}: surface must be cli or mcp")
    mv = manifest_version()
    if mv and cat.get("pluginVersion") != mv:
        problems.append(f"catalog pluginVersion {cat.get('pluginVersion')!r} != manifest {mv!r}")
    if os.path.isfile(INDUSTRIES):
        try:
            with open(INDUSTRIES, encoding="utf-8") as f:
                prof = json.load(f)
            profiles = [("universal", prof.get("universal", {}))] + list((prof.get("industries") or {}).items())
            for name, p in profiles:
                problems.extend(validate_profile(name, p))
        except (OSError, ValueError) as exc:
            problems.append(f"profiles unreadable: {exc}")
    note = f" · standalone skill layout: {skipped_mcp} MCP entry(ies) not bundled" if skipped_mcp else ""
    print(f"CATALOG check: {len(entries)} capabilities, {len(problems)} problem(s){note}")
    for p in problems:
        print("  -", p)
    return 1 if problems else 0


def cmd_export(args):
    cat = load_catalog()
    locale = "zh-CN" if args.edition == "cn" else "en"
    capabilities = []
    for e in cat.get("entries", []):
        if args.edition == "cn" and e.get("surface") == "mcp":
            continue  # Domestic edition is skill-only: zero local-process connectors
        capabilities.append({
            "id": e["id"],
            "name": e.get("nameZh") if args.edition == "cn" else e.get("name"),
            "kind": e.get("kind"),
            "surface": e.get("surface"),
            "status": e.get("status"),
            "entry": e.get("entry"),
            "summary": e.get("summaryZh") if args.edition == "cn" else e.get("summary"),
        })
    out = {
        "schema": "allways-market-listing-excerpt/1",
        "edition": args.edition,
        "locale": locale,
        "pluginIdentifier": cat.get("pluginIdentifier"),
        "pluginVersion": manifest_version() or cat.get("pluginVersion"),
        "capabilityCount": len(capabilities),
        "capabilities": capabilities,
        "note": "Generated from modules/catalog/catalog.json; attach to an edition listing or submit with reviewer notes.",
    }
    if getattr(args, "format", "json") == "md":
        zh = args.edition == "cn"
        lines = [
            f"# {'能力清单' if zh else 'Capability Catalog'} · {args.edition} · v{out['pluginVersion']}", "",
            f"| {'ID' if not zh else '编号'} | {'名称' if zh else 'Name'} | {'入口' if zh else 'Entry'} | {'说明' if zh else 'Summary'} |",
            "|---|---|---|---|",
        ]
        for c in capabilities:
            lines.append(f"| `{c['id']}` | {c['name']} | `{c['entry']}` | {c['summary']} |")
        lines += ["", ("仅列出随插件本地内置的能力；不下载、不联网、不代表任何第三方市场。"
                       if zh else
                       "Lists only capabilities bundled locally with this plugin; no downloads, no network, not a third-party marketplace."), ""]
        payload = "\n".join(lines)
    else:
        payload = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        with open(os.path.abspath(args.out), "w", encoding="utf-8") as f:
            f.write(payload)
        print(f"CATALOG export {args.edition}: {len(capabilities)} capabilities -> {args.out}")
    else:
        sys.stdout.write(payload)
    return 0


def cmd_facets(args):
    """Tag / kind / surface facets with counts (local, deterministic)."""
    cat = load_catalog()
    entries = cat.get("entries", [])
    tags, kinds, surfaces = {}, {}, {}
    for e in entries:
        for t in e.get("tags", []):
            tags[t] = tags.get(t, 0) + 1
        kinds[e.get("kind", "")] = kinds.get(e.get("kind", ""), 0) + 1
        surfaces[e.get("surface", "")] = surfaces.get(e.get("surface", ""), 0) + 1
    facet = {
        "schema": "allways-market-facets/1",
        "pluginVersion": manifest_version(),
        "entries": len(entries),
        "tags": dict(sorted(tags.items(), key=lambda kv: (-kv[1], kv[0]))),
        "kinds": dict(sorted(kinds.items())),
        "surfaces": dict(sorted(surfaces.items())),
    }
    if args.json:
        print(json.dumps(facet, ensure_ascii=False, indent=2))
        return 0
    zh = args.locale == "zh"
    print(("分面" if zh else "Facets") + f" · {len(entries)} entries")
    for t, n in facet["tags"].items():
        print(f"  {t}: {n}")
    return 0


def cmd_recommend(args):
    """Rank bundled capabilities for a need, with an explicit reason per pick."""
    cat = load_catalog()
    terms = []
    for raw in [args.query or ""] + list(args.tag or []):
        terms += [t.strip().lower() for t in raw.replace(",", " ").split() if t.strip()]
    terms = sorted(set(terms))
    if not terms:
        print("ERROR: recommend needs --query and/or --tag", file=sys.stderr)
        return 2
    zh = args.locale == "zh"
    ranked = []
    for e in cat.get("entries", []):
        s = score(e, terms)
        if s <= 0:
            continue
        matched = sorted({t for t in terms if t in text_blob(e)})
        reason = (("匹配：" if zh else "matches: ") + ", ".join(matched))
        ranked.append((s, e["id"], e, reason))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    top = ranked[: max(1, args.top)]
    out = {"schema": "allways-market-recommend/1", "query": args.query, "tags": list(args.tag or []),
           "terms": terms, "count": len(top),
           "picks": [{"id": e["id"], "name": e.get("nameZh") if zh else e.get("name"),
                      "score": s, "reason": reason,
                      "parityOf": e.get("parityOf")} for s, _i, e, reason in top],
           "note": "Local ranking over bundled capabilities only; no downloads, no popularity data."}
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    elif not top:
        print(("没有匹配的能力：" if zh else "no capability matched: ") + " ".join(terms))
    else:
        for p in out["picks"]:
            print(f"- {p['id']} ({p['score']}): {p['name']} — {p['reason']}")
    return 0


def cmd_feed(args):
    """Emit a schema-2 local market feed for one edition (bundled entries only)."""
    cat = load_catalog()
    zh = args.edition == "cn"
    entries, tags = [], {}
    for e in cat.get("entries", []):
        available = not (args.edition == "cn" and e.get("surface") == "mcp")
        item = {
            "id": e["id"], "name": e.get("name") if not zh else e.get("nameZh"),
            "nameAlt": e.get("nameZh") if not zh else e.get("name"),
            "kind": e.get("kind"), "surface": e.get("surface"), "status": e.get("status"),
            "tags": e.get("tags", []), "entry": e.get("entry"), "parityOf": e.get("parityOf"),
            "summary": e.get("summaryZh") if zh else e.get("summary"),
            "availableIn": {"cn": not (e.get("surface") == "mcp"), "global": True},
        }
        if not available:
            continue
        entries.append(item)
        for t in e.get("tags", []):
            tags[t] = tags.get(t, 0) + 1
    out = {
        "schema": "allways-market-feed/2",
        "pluginIdentifier": cat.get("pluginIdentifier"),
        "pluginVersion": manifest_version() or cat.get("pluginVersion"),
        "edition": args.edition,
        "locale": "zh-CN" if zh else "en",
        "entryCount": len(entries),
        "entries": entries,
        "facets": {"tags": dict(sorted(tags.items(), key=lambda kv: (-kv[1], kv[0])))},
        "mcpWired": args.edition == "global",
        "note": ("本地内置能力清单；不含下载、评分或热度数据，不代表任何第三方市场。"
                 if zh else
                 "Bundled local capability listing; no download, rating or popularity data; not a third-party marketplace."),
    }
    payload = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        with open(os.path.abspath(args.out), "w", encoding="utf-8") as f:
            f.write(payload)
        print(f"CATALOG feed {args.edition}: {len(entries)} entries -> {args.out}")
    else:
        sys.stdout.write(payload)
    return 0


def main():
    ap = argparse.ArgumentParser(description="AllWays capability catalog")
    ap.add_argument("--locale", choices=("zh", "en"), default="zh")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list")
    p.add_argument("--tag")
    p.add_argument("--kind")
    p.add_argument("--surface", choices=("cli", "mcp"))
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("search")
    p.add_argument("terms", nargs="+")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("info")
    p.add_argument("id")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("check")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("new-industry")
    p.add_argument("key")
    p.add_argument("--label")
    p.add_argument("--label-en")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_new_industry)

    p = sub.add_parser("export")
    p.add_argument("--edition", choices=("cn", "global"), required=True)
    p.add_argument("--format", choices=("json", "md"), default="json")
    p.add_argument("--out")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("facets")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_facets)

    p = sub.add_parser("recommend")
    p.add_argument("--query", default="")
    p.add_argument("--tag", action="append", default=[])
    p.add_argument("--top", type=int, default=3)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_recommend)

    p = sub.add_parser("feed")
    p.add_argument("--edition", choices=("cn", "global"), required=True)
    p.add_argument("--out")
    p.set_defaults(func=cmd_feed)

    A = ap.parse_args()
    return A.func(A)


if __name__ == "__main__":
    sys.exit(main())
