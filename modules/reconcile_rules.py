#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Declarative reconciliation rules — amount/quantity tie-out and date limits.

Pure Python standard library. Reads two tables (CSV or XLSX via xlsx_lite) or
one table plus date columns, joins on declared key columns, and reports every
variance instead of hiding it in an aggregate.

Rule file schema ``allways-reconcile-rules/1``::

    {
      "schema": "allways-reconcile-rules/1",
      "rules": [
        {"id": "order_payment", "name": "订单金额↔支付金额",
         "nameEn": "Order amount vs payment amount", "type": "amount",
         "left":  {"file": "订单*.csv", "key": ["订单号"], "amount": "金额"},
         "right": {"file": "支付*.csv", "key": ["订单号"], "amount": "金额"},
         "tol": 0.01},
        {"id": "usage_bill", "name": "用量×单价 ↔ 账单金额", "type": "amount",
         "left":  {"file": "用量*.csv", "key": ["租户"], "qty": "用量", "unit": "单价"},
         "right": {"file": "账单*.csv", "key": ["租户"], "amount": "账单金额"},
         "tol": 0.05},
        {"id": "case_limit", "name": "受理→办结时限", "type": "date_limit",
         "file": "审批台账.csv", "key": ["审批号"],
         "start": "受理日期", "end": "办结日期", "maxDays": 15, "businessDays": false}
      ]
    }

A side accepts ``amount`` (or ``value``) or a product of ``qty`` and ``unit``.
``type`` defaults to ``amount``. ``tol`` defaults to 0 and is compared with
``abs(left - right) <= tol + 1e-9`` (half-up rounding is never used).

Boundaries: keys are compared as exact trimmed strings (no fuzzy matching);
numbers are parsed from plain decimal text (thousands separators and currency
symbols stripped); dates accept ISO-like ``YYYY-MM-DD`` / ``YYYY/MM/DD`` /
``YYYYMMDD`` / ``YYYY年M月D日`` and are never inferred from Excel serials;
business-day counting excludes Saturdays and Sundays only (no holiday calendar).

Usage:
    python3 reconcile_rules.py --rules reconcile_rules.json --workspace WS [--json] [--out DIFF.csv]

Exit codes: 0 no variance and no rule error; 1 variance or rule error present;
2 bad usage or unreadable rule file.
"""
import argparse
import csv
import datetime
import fnmatch
import glob
import json
import math
import os
import sys

RULES_SCHEMA = "allways-reconcile-rules/1"
RESULT_SCHEMA = "allways-reconcile-result/1"
IGNORE_DIRS = {".workbuddy", "__pycache__", ".codebuddy-plugin", ".git", ".allways_ctx"}
VAR_TYPES = ("amount_diff", "left_only", "right_only", "invalid_number", "duplicate_key",
             "missing_key", "over_limit", "date_order", "missing_end", "invalid_date")
VAR_LABELS = {
    "amount_diff": ("金额差异", "amount difference"),
    "left_only": ("缺右表", "missing on right"),
    "right_only": ("缺左表", "missing on left"),
    "invalid_number": ("数值无效", "invalid number"),
    "duplicate_key": ("重复主键", "duplicate key"),
    "missing_key": ("主键为空", "empty key"),
    "over_limit": ("超时限", "over limit"),
    "date_order": ("日期倒挂", "end before start"),
    "missing_end": ("缺结束日期", "missing end date"),
    "invalid_date": ("日期无效", "invalid date"),
}


class RuleError(ValueError):
    """Invalid rule file or rule definition."""


def var_label(code, locale="zh"):
    pair = VAR_LABELS.get(code, (code, code))
    return pair[0] if locale == "zh" else pair[1]


def parse_number(raw):
    """Parse a decimal cell to float, or None when it is not numeric."""
    if raw is None:
        return None
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        val = float(raw)
        return val if math.isfinite(val) else None
    s = str(raw).strip()
    if not s:
        return None
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg, s = True, s[1:-1]
    for ch in (",", "，", " ", "\u00a0", "¥", "￥", "$", "€", "£", "元"):
        s = s.replace(ch, "")
    if s.endswith("-") and len(s) > 1 and s[:-1].replace(".", "", 1).lstrip("-").isdigit():
        neg, s = True, s[:-1]
    try:
        val = float(s)
    except ValueError:
        return None
    if not math.isfinite(val):
        return None
    return -val if neg else val


def parse_date(raw):
    """Parse a date cell to datetime.date, or None when unparseable."""
    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None
    if len(s) >= 10 and s[4] in "-/." and s[7] in "-/.":
        s = s[:10]
    s = s.replace("年", "-").replace("月", "-").replace("日", "").strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%Y%m%d"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def _workdays(start, end):
    days, cur = 0, start + datetime.timedelta(days=1)
    while cur <= end:
        if cur.weekday() < 5:
            days += 1
        cur += datetime.timedelta(days=1)
    return days


def _resolve_candidates(base, pattern):
    """All files matching a glob: top-level matches first, then subdirs shallow-first."""
    if not isinstance(pattern, str) or not pattern.strip():
        return []
    pattern = pattern.strip()
    out, seen = [], set()
    for p in sorted(glob.glob(os.path.join(base, pattern))):
        if os.path.isfile(p):
            ap = os.path.abspath(p)
            if ap not in seen:
                seen.add(ap)
                out.append(p)
    if out:
        return out
    name = pattern.replace("\\", "/").split("/")[-1]
    cands = []
    for root, dirs, names in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
        for n in sorted(names):
            if fnmatch.fnmatch(n, name):
                p = os.path.join(root, n)
                rel = os.path.relpath(p, base)
                if os.sep in rel:
                    cands.append((rel.count(os.sep), rel, p))
    cands.sort()
    for _d, _rel, p in cands:
        ap = os.path.abspath(p)
        if ap not in seen:
            seen.add(ap)
            out.append(p)
    return out


def _resolve_file(base, pattern):
    cands = _resolve_candidates(base, pattern)
    return cands[0] if cands else None


def _pick_side(base, name, spec, need):
    """Try every glob match and use the first file that carries all required columns."""
    cands = _resolve_candidates(base, spec["file"])
    if not cands:
        return None, None, None, "file not found for %s: %s" % (name, spec["file"])
    tried = []
    for path in cands:
        try:
            header, rows = _read_table(path)
        except Exception as exc:
            tried.append("%s unreadable (%s)" % (os.path.basename(path), exc))
            continue
        missing = [c for c in need if c not in header]
        if missing:
            tried.append("%s lacks %s" % (os.path.basename(path), ", ".join(missing)))
            continue
        return path, header, rows, None
    return None, None, None, "%s: no matching file has the required columns (%s)" % (name, "; ".join(tried[:3]))


def _read_table(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".xlsx":
        import xlsx_lite
        return xlsx_lite.read_table(path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        raw = list(csv.reader(f))
    if not raw:
        return [], []
    header = [str(h).strip() for h in raw[0]]
    rows = []
    for r in raw[1:]:
        if not any(str(x).strip() for x in r):
            continue
        rows.append({header[i]: (r[i] if i < len(r) else "") for i in range(len(header))})
    return header, rows


def _check_key(spec, where):
    if not isinstance(spec, list) or not spec or not all(isinstance(k, str) and k.strip() for k in spec):
        raise RuleError("%s: 'key' must be a non-empty list of column names" % where)
    return [k.strip() for k in spec]


def _check_side(side, where):
    if not isinstance(side, dict):
        raise RuleError("%s: side must be an object" % where)
    if not isinstance(side.get("file"), str) or not side["file"].strip():
        raise RuleError("%s: 'file' glob is required" % where)
    keys = _check_key(side.get("key"), where)
    has_amount = isinstance(side.get("amount"), str) and side["amount"].strip() or \
        isinstance(side.get("value"), str) and side["value"].strip()
    has_product = (isinstance(side.get("qty"), str) and side["qty"].strip() and
                   isinstance(side.get("unit"), str) and side["unit"].strip())
    if not has_amount and not has_product:
        raise RuleError("%s: side needs 'amount'/'value' or both 'qty' and 'unit'" % where)
    return {"file": side["file"].strip(), "key": keys,
            "amount": (side.get("amount") or side.get("value") or "").strip() or None,
            "qty": (side.get("qty") or "").strip() or None,
            "unit": (side.get("unit") or "").strip() or None}


def normalize_rule(raw, index=0):
    if not isinstance(raw, dict):
        raise RuleError("rule #%d must be an object" % (index + 1))
    rid = str(raw.get("id") or "rule-%d" % (index + 1)).strip()
    if not rid or any(not (ch.isalnum() or ch in "-_") for ch in rid):
        raise RuleError("rule #%d: id must be a simple slug" % (index + 1))
    rtype = raw.get("type", "amount")
    name = str(raw.get("name") or rid).strip()
    name_en = str(raw.get("nameEn") or name).strip()
    rule = {"id": rid, "name": name, "nameEn": name_en, "type": rtype}
    if rtype == "amount":
        rule["left"] = _check_side(raw.get("left"), rid + ".left")
        rule["right"] = _check_side(raw.get("right"), rid + ".right")
        tol = raw.get("tol", 0)
        if isinstance(tol, bool) or not isinstance(tol, (int, float)) or tol < 0 or not math.isfinite(float(tol)):
            raise RuleError("%s: 'tol' must be a non-negative number" % rid)
        rule["tol"] = float(tol)
    elif rtype == "date_limit":
        for k in ("file", "start", "end"):
            if not isinstance(raw.get(k), str) or not raw[k].strip():
                raise RuleError("%s: '%s' is required for date_limit" % (rid, k))
        rule["file"] = raw["file"].strip()
        rule["key"] = _check_key(raw.get("key"), rid)
        rule["start"] = raw["start"].strip()
        rule["end"] = raw["end"].strip()
        md = raw.get("maxDays")
        if isinstance(md, bool) or not isinstance(md, int) or md < 0:
            raise RuleError("%s: 'maxDays' must be a non-negative integer" % rid)
        rule["maxDays"] = md
        rule["businessDays"] = bool(raw.get("businessDays", False))
    else:
        raise RuleError("%s: unknown rule type %r (use 'amount' or 'date_limit')" % (rid, rtype))
    return rule


def load_rules_file(path):
    """Load and validate a rule file; raises RuleError on any structural problem."""
    if not os.path.isfile(path):
        raise RuleError("rule file not found: %s" % path)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        raise RuleError("rule file is not valid JSON: %s" % exc)
    if not isinstance(data, dict) or not isinstance(data.get("rules"), list) or not data["rules"]:
        raise RuleError("rule file needs a non-empty 'rules' array")
    if data.get("schema") and data["schema"] != RULES_SCHEMA:
        raise RuleError("unsupported schema %r (expected %s)" % (data.get("schema"), RULES_SCHEMA))
    rules, seen = [], set()
    for i, raw in enumerate(data["rules"]):
        rule = normalize_rule(raw, i)
        if rule["id"] in seen:
            raise RuleError("duplicate rule id: %s" % rule["id"])
        seen.add(rule["id"])
        rules.append(rule)
    return rules


def _fmt_num(val):
    if val is None:
        return ""
    if isinstance(val, int):
        return str(val)
    if isinstance(val, float):
        if val.is_integer() and abs(val) < 1e15:
            return str(int(val))
        return ("%.10f" % val).rstrip("0").rstrip(".")
    return str(val)


def _row_value(row, side):
    if side.get("amount"):
        return parse_number(row.get(side["amount"]))
    q = parse_number(row.get(side["qty"]))
    u = parse_number(row.get(side["unit"]))
    if q is None or u is None:
        return None
    return q * u


def _eval_amount(base, rule, result):
    sides = {}
    error = None
    for name in ("left", "right"):
        spec = rule[name]
        need = list(spec["key"])
        if spec.get("amount"):
            need.append(spec["amount"])
        else:
            need += [spec["qty"], spec["unit"]]
        path, header, rows, error = _pick_side(base, name, spec, need)
        if error:
            break
        sides[name] = {"file": os.path.relpath(path, base), "rows": len(rows), "header": header,
                       "groups": {}, "skipped": 0}
        for r in rows:
            key = tuple(str(r.get(k, "") or "").strip() for k in spec["key"])
            if not any(key):
                sides[name]["skipped"] += 1
                continue
            sides[name]["groups"].setdefault(key, []).append(_row_value(r, spec))
    if error:
        result["error"] = error
        for name in ("left", "right"):
            if name in sides:
                result[name] = {"file": sides[name]["file"], "rows": sides[name]["rows"]}
        return result
    left, right = sides["left"], sides["right"]
    result["left"] = {"file": left["file"], "rows": left["rows"]}
    result["right"] = {"file": right["file"], "rows": right["rows"]}
    variances = []
    matched = 0
    all_keys = sorted(set(left["groups"]) | set(right["groups"]), key=lambda k: " + ".join(k))
    for key in all_keys:
        ks = " + ".join(p for p in key if p)
        lrows, rrows = left["groups"].get(key, []), right["groups"].get(key, [])
        if len(lrows) > 1 or len(rrows) > 1:
            if len(lrows) > 1:
                variances.append({"type": "duplicate_key", "key": ks, "left": "%d rows" % len(lrows),
                                  "right": _fmt_num(rrows[0]) if len(rrows) == 1 else "", "diff": None})
            if len(rrows) > 1:
                variances.append({"type": "duplicate_key", "key": ks, "left": _fmt_num(lrows[0]) if len(lrows) == 1 else "",
                                  "right": "%d rows" % len(rrows), "diff": None})
            continue
        if not lrows:
            variances.append({"type": "right_only", "key": ks, "left": None,
                              "right": _fmt_num(rrows[0]), "diff": None})
            continue
        if not rrows:
            variances.append({"type": "left_only", "key": ks, "left": _fmt_num(lrows[0]),
                              "right": None, "diff": None})
            continue
        lv, rv = lrows[0], rrows[0]
        if lv is None or rv is None:
            variances.append({"type": "invalid_number", "key": ks,
                              "left": _fmt_num(lv), "right": _fmt_num(rv), "diff": None})
            continue
        diff = lv - rv
        if abs(diff) <= rule["tol"] + 1e-9:
            matched += 1
        else:
            variances.append({"type": "amount_diff", "key": ks, "left": _fmt_num(lv),
                              "right": _fmt_num(rv), "diff": _fmt_num(diff)})
    missing_keys = left["skipped"] + right["skipped"]
    if missing_keys:
        variances.append({"type": "missing_key", "key": "", "left": "%d row(s)" % left["skipped"],
                          "right": "%d row(s)" % right["skipped"], "diff": None})
    result["matched"] = matched
    result["variances"] = variances
    result["varianceCount"] = len(variances)
    return result


def _eval_date_limit(base, rule, result):
    spec = {"file": rule["file"]}
    need = list(rule["key"]) + [rule["start"], rule["end"]]
    path, header, rows, error = _pick_side(base, "date", spec, need)
    if error:
        result["error"] = error
        return result
    result["file"] = os.path.relpath(path, base)
    result["rows"] = len(rows)
    groups = {}
    skipped = 0
    for r in rows:
        key = tuple(str(r.get(k, "") or "").strip() for k in rule["key"])
        if not any(key):
            skipped += 1
            continue
        groups.setdefault(key, []).append(r)
    variances, matched = [], 0
    for key in sorted(groups, key=lambda k: " + ".join(k)):
        ks = " + ".join(p for p in key if p)
        items = groups[key]
        if len(items) > 1:
            variances.append({"type": "duplicate_key", "key": ks, "left": "%d rows" % len(items),
                              "right": "", "diff": None})
            continue
        row = items[0]
        s_raw, e_raw = str(row.get(rule["start"], "") or "").strip(), str(row.get(rule["end"], "") or "").strip()
        if not e_raw:
            variances.append({"type": "missing_end", "key": ks, "left": s_raw, "right": "", "diff": None})
            continue
        start, end = parse_date(s_raw), parse_date(e_raw)
        if start is None or end is None:
            variances.append({"type": "invalid_date", "key": ks, "left": s_raw, "right": e_raw, "diff": None})
            continue
        cal_days = (end - start).days
        if cal_days < 0:
            variances.append({"type": "date_order", "key": ks, "left": s_raw, "right": e_raw,
                              "diff": cal_days})
            continue
        days = _workdays(start, end) if rule["businessDays"] else cal_days
        if days > rule["maxDays"]:
            variances.append({"type": "over_limit", "key": ks, "left": s_raw, "right": e_raw,
                              "diff": days - rule["maxDays"], "days": days})
        else:
            matched += 1
    if skipped:
        variances.append({"type": "missing_key", "key": "", "left": "%d row(s)" % skipped,
                          "right": "", "diff": None})
    result["matched"] = matched
    result["variances"] = variances
    result["varianceCount"] = len(variances)
    return result


def evaluate(base, rules):
    """Evaluate normalized rules against workspace files; never raises on data issues."""
    out = {"schema": RESULT_SCHEMA, "rulesSchema": RULES_SCHEMA, "ruleCount": len(rules),
           "matched": 0, "varianceCount": 0, "errorCount": 0, "rules": []}
    for rule in rules:
        res = {"id": rule["id"], "name": rule["name"], "nameEn": rule["nameEn"], "type": rule["type"],
               "tolerance": rule.get("tol") if rule["type"] == "amount" else rule.get("maxDays"),
               "error": None, "matched": 0, "varianceCount": 0, "variances": []}
        if rule["type"] == "amount":
            _eval_amount(base, rule, res)
        else:
            _eval_date_limit(base, rule, res)
        if res.get("error"):
            res["variances"] = []
            res["varianceCount"] = 0
            out["errorCount"] += 1
        else:
            out["matched"] += res.get("matched", 0)
            out["varianceCount"] += res.get("varianceCount", 0)
        out["rules"].append(res)
    return out


def variance_rows(result, locale="zh"):
    """Flatten variances for CSV output: [rule_id, rule_name, type_label, key, left, right, diff, tolerance]."""
    rows = []
    for r in result.get("rules", []):
        if r.get("error"):
            rows.append([r["id"], r.get("nameEn") if locale == "en" else r.get("name"),
                         "rule error" if locale == "en" else "规则错误", "", r["error"], "", "", ""])
            continue
        for v in r.get("variances", []):
            rows.append([r["id"], r.get("nameEn") if locale == "en" else r.get("name"),
                         var_label(v.get("type"), locale), v.get("key", ""),
                         "" if v.get("left") is None else v.get("left"),
                         "" if v.get("right") is None else v.get("right"),
                         "" if v.get("diff") is None else v.get("diff"),
                         _fmt_num(r.get("tolerance"))])
    return rows


def write_variance_csv(result, path, locale="zh"):
    header = (["rule", "name", "variance type", "key", "left", "right", "diff", "tolerance"]
              if locale == "en" else
              ["规则ID", "规则名称", "差异类型", "主键", "左值", "右值", "差额", "容差"])
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(variance_rows(result, locale))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Evaluate declarative amount/date reconciliation rules")
    ap.add_argument("--rules", required=True, help="Rule JSON file (allways-reconcile-rules/1)")
    ap.add_argument("--workspace", default=".", help="Workspace directory the file globs resolve against")
    ap.add_argument("--locale", choices=("zh", "en"), default="zh")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", help="Write variance CSV to this path")
    args = ap.parse_args(argv)
    base = os.path.abspath(args.workspace)
    if not os.path.isdir(base):
        print("ERROR: workspace is not a directory: %s" % base, file=sys.stderr)
        return 2
    try:
        rules = load_rules_file(args.rules)
    except RuleError as exc:
        print("RULE ERROR: %s" % exc, file=sys.stderr)
        return 2
    res = evaluate(base, rules)
    if args.out:
        write_variance_csv(res, args.out, args.locale)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print("RECONCILE rules=%d matched=%d variances=%d errors=%d" % (
            res["ruleCount"], res["matched"], res["varianceCount"], res["errorCount"]))
        for row in variance_rows(res, args.locale):
            print("  | ".join(str(x) for x in row))
    return 1 if (res["varianceCount"] or res["errorCount"]) else 0


if __name__ == "__main__":
    sys.exit(main())
