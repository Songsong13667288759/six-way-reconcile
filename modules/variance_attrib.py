#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Variance root-cause attribution & deterministic trend forecast (v8.5.3).

Seventh function pillar: turn raw reconciliation variances (declarative
amount/date rules, T0 other-ledger tie-out) into attributed root causes and a
bounded, reproducible forecast of the daily variance series.

Inputs (all optional, workspace-relative, auto-discovered when omitted):
  - ``六相符_金额勾稽差异.csv`` / ``T0清结_其他账本差异.csv`` variance CSVs
  - ``T0清结_六本账.json`` (T0 context: blocked duplicates, explained variances)
  - ``差异归因_序列.csv`` / ``六相符_差异序列.csv`` daily series (date,variance)
Run with ``--init-sample`` to write a deterministic sample dataset first.

Attribution taxonomy (rules, deterministic, no model training):
  duplicate_entry, missing_on_right, missing_on_left, timing_or_deadline,
  rounding, unit_scale, billing_classification, data_quality, rule_error and
  amount_mismatch / unclassified as explicitly unattributed residuals.

Forecast: ordinary least-squares linear trend on the daily variance series with
residual standard error, 90% prediction interval, in-sample MAE / RMSE / MAPE
and a one-step holdout backtest error. Fewer than 3 points => unavailable.
This is statistical extrapolation on local observations only -- not a
commitment, not a trained ML model, no external data, no network.

Boundary: attribution heuristics explain structure, they do not prove fraud or
error; residual / low-confidence rows still need human review. The forecast
is a planning hint, never a guarantee.

Usage:
    python3 variance_attrib.py <workspace> [--variance FILE ...] [--t0 FILE]
        [--series FILE] [--out PREFIX] [--locale zh|en] [--horizon N]
        [--init-sample] [--sample] [--strict] [--json]

Exit codes: 0 report written; 1 residual unattributed under --strict;
2 bad arguments / unreadable inputs / no data source.
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import sys

SCHEMA = "allways-variance-attribution/1"
DEFAULT_OUT = "六相符_差异归因与预测"
SAMPLE_DIFF = "差异归因_样例差异.csv"
SAMPLE_SERIES = "差异归因_样例序列.csv"
AUTO_VARIANCES = ("六相符_金额勾稽差异.csv", "T0清结_其他账本差异.csv")
AUTO_SERIES = ("差异归因_序列.csv", "六相符_差异序列.csv")
AUTO_T0 = "T0清结_六本账.json"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TYPE_ALIASES = {
    "amount_diff": "amount_diff", "金额差异": "amount_diff",
    "left_only": "left_only", "缺右表": "left_only",
    "right_only": "right_only", "缺左表": "right_only",
    "invalid_number": "invalid_number", "数值无效": "invalid_number",
    "duplicate_key": "duplicate_key", "重复主键": "duplicate_key",
    "missing_key": "missing_key", "主键为空": "missing_key",
    "over_limit": "over_limit", "超时限": "over_limit",
    "date_order": "date_order", "日期倒挂": "date_order",
    "missing_end": "missing_end", "缺结束日期": "missing_end",
    "invalid_date": "invalid_date", "日期无效": "invalid_date",
    "rule error": "rule_error", "rule_error": "rule_error",
    "规则错误": "rule_error",
}

CAUSES = [
    {"id": "duplicate_entry", "name": "重复入账 / 重复扣费", "nameEn": "Duplicate entry / duplicate charge",
     "attributed": True, "confidence": "high",
     "action": "按事件号 / 主键去重，核对重复扣费拦截记录", "actionEn": "De-duplicate by event id / key and check duplicate blocking"},
    {"id": "missing_on_right", "name": "右表漏记", "nameEn": "Missing on right side",
     "attributed": True, "confidence": "high",
     "action": "在右表补记该主键，或确认左表单边记账", "actionEn": "Record the key on the right side or confirm the left-only entry"},
    {"id": "missing_on_left", "name": "左表漏记 / 单边入账", "nameEn": "Missing on left side",
     "attributed": True, "confidence": "high",
     "action": "在左表补记该主键，或确认右表单边记账", "actionEn": "Record the key on the left side or confirm the right-only entry"},
    {"id": "timing_or_deadline", "name": "时间性差异 / 时限超期", "nameEn": "Timing or deadline difference",
     "attributed": True, "confidence": "high",
     "action": "核对跨期归属与时限，必要时调整截止日口径", "actionEn": "Check period cut-off and deadline; adjust the cut-off policy if needed"},
    {"id": "rounding", "name": "舍入 / 尾差", "nameEn": "Rounding difference",
     "attributed": True, "confidence": "medium",
     "action": "确认舍入规则与容差一致，必要时在规则中显式声明", "actionEn": "Confirm rounding rule and tolerance; declare them explicitly in the rule"},
    {"id": "unit_scale", "name": "数量级 / 单位错配", "nameEn": "Unit or scale mismatch",
     "attributed": True, "confidence": "medium",
     "action": "核对单位（元/分、件/箱）与小数位换算", "actionEn": "Check units (cents vs yuan, pieces vs cases) and decimal scale"},
    {"id": "billing_classification", "name": "计费口径 / 缓存归类差异", "nameEn": "Billing classification / cache mix",
     "attributed": True, "confidence": "medium",
     "action": "核对缓存读/写归类、单价与工具费用口径", "actionEn": "Verify cache read/write classification, unit price and tool-cost basis"},
    {"id": "data_quality", "name": "数据质量（无效值 / 缺主键）", "nameEn": "Data quality (invalid value / missing key)",
     "attributed": True, "confidence": "medium",
     "action": "修正源数据中的无效数值、日期或空主键后重跑", "actionEn": "Fix invalid numbers, dates or empty keys at source and re-run"},
    {"id": "rule_error", "name": "规则配置错误", "nameEn": "Rule configuration error",
     "attributed": True, "confidence": "high",
     "action": "修正规则文件中的列名、文件匹配或字段映射", "actionEn": "Fix column names, file globs or field mappings in the rule file"},
    {"id": "amount_mismatch", "name": "金额错配（未归因残差）", "nameEn": "Amount mismatch (unattributed residual)",
     "attributed": False, "confidence": "low",
     "action": "人工抽查两侧原始凭证与计价依据，暂不视为已解释", "actionEn": "Manually inspect both source records and pricing; not treated as explained"},
    {"id": "unclassified", "name": "未归类差异", "nameEn": "Unclassified residual",
     "attributed": False, "confidence": "low",
     "action": "补充规则或差异说明后重新归因", "actionEn": "Add rules or explanations, then re-run attribution"},
]
CAUSE_BY_ID = {c["id"]: c for c in CAUSES}
CAUSE_ORDER = {c["id"]: i for i, c in enumerate(CAUSES)}

SAMPLE_VARIANCES = [
    ["order_payment", "订单金额↔支付金额", "重复主键", "O-1001", "2 rows", "120.00", "", "0.01"],
    ["order_payment", "订单金额↔支付金额", "缺右表", "O-1002", "50.00", "", "", "0.01"],
    ["refund_pair", "退款↔原单", "缺左表", "R-2003", "", "30.00", "", "0.01"],
    ["case_limit", "受理→办结时限", "超时限", "C-3004", "2026-12-01", "2026-12-20", "", "15"],
    ["invoice_tax", "价税合计↔明细", "金额差异", "I-4005", "1000.00", "999.996", "0.004", "0.001"],
    ["usage_unit", "用量×单价↔金额", "金额差异", "U-5006", "100.00", "0.10", "99.90", "0.01"],
    ["cost_tool_cost", "费用统计 · 工具费用账（用量 ↔ 账单）", "金额差异", "R1", "0.09", "0.30", "-0.21", "0.01"],
    ["order_payment", "订单金额↔支付金额", "金额差异", "O-6007", "100.00", "80.00", "20.00", "0.01"],
    ["inventory_qty", "库存数量↔明细", "数值无效", "S-7008", "abc", "12", "", "0.01"],
    ["bad_rule", "规则配置样例", "规则错误", "X-8009", "missing column", "", "", "0"],
]
SAMPLE_SERIES_ROWS = [
    ("2026-12-16", "-12.50"), ("2026-12-17", "-8.20"), ("2026-12-18", "-5.00"),
    ("2026-12-19", "-3.10"), ("2026-12-20", "-1.50"), ("2026-12-21", "0.80"),
    ("2026-12-22", "2.40"), ("2026-12-23", "4.10"),
]


def plugin_version():
    for rel in (os.path.join(".codebuddy-plugin", "plugin.json"), "version.json"):
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                return str(json.load(f).get("version", "0.0.0")).split("+")[0]
        except (OSError, ValueError):
            continue
    return "0.0.0"


def parse_num(raw):
    if raw is None:
        return None
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        v = float(raw)
        return v if math.isfinite(v) else None
    s = str(raw).strip()
    if not s:
        return None
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg, s = True, s[1:-1]
    for ch in (",", "，", " ", "\u00a0", "¥", "￥", "$", "€", "£", "元"):
        s = s.replace(ch, "")
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    return -v if neg else v


def parse_date(raw):
    s = str(raw or "").strip()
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


def r4(x):
    if x is None:
        return None
    try:
        return round(float(x) + 0.0, 4)
    except (TypeError, ValueError):
        return 0.0


def fmt_num(x):
    try:
        s = ("%.4f" % float(x)).rstrip("0").rstrip(".")
        return s if s not in ("", "-0") else "0"
    except (TypeError, ValueError):
        return str(x)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_type(raw):
    s = str(raw or "").strip()
    key = s.lower()
    if key in TYPE_ALIASES:
        return TYPE_ALIASES[key]
    if s in TYPE_ALIASES:
        return TYPE_ALIASES[s]
    for marker, code in (("金额差异", "amount_diff"), ("缺右表", "left_only"), ("缺左表", "right_only"),
                         ("重复主键", "duplicate_key"), ("数值无效", "invalid_number"),
                         ("超时限", "over_limit"), ("日期倒挂", "date_order"),
                         ("规则错误", "rule_error")):
        if marker in s:
            return code
    return s or "unclassified"


def _header_map(header):
    aliases = {
        "rule": ("规则id", "rule", "rule_id", "规则"),
        "name": ("规则名称", "name", "规则名"),
        "type": ("差异类型", "variance type", "type"),
        "key": ("主键", "key"),
        "left": ("左值", "left"),
        "right": ("右值", "right"),
        "diff": ("差额", "diff", "difference"),
        "tol": ("容差", "tolerance", "tol"),
        "date": ("日期", "date", "业务日期"),
    }
    out = {}
    for i, cell in enumerate(header):
        low = str(cell or "").strip().lower()
        for field, names in aliases.items():
            if low in names and field not in out:
                out[field] = i
    return out


def read_variance_csv(path, source_label):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            return rows
        idx = _header_map(header)
        if "type" not in idx or "rule" not in idx:
            raise ValueError("unrecognized variance CSV header in %s" % os.path.basename(path))
        for raw in reader:
            if not raw or not any(str(c).strip() for c in raw):
                continue
            def cell(field):
                i = idx.get(field)
                return raw[i].strip() if i is not None and i < len(raw) else ""
            rows.append({
                "source": source_label,
                "rule": cell("rule") or "unknown",
                "name": cell("name"),
                "rawType": cell("type"),
                "key": cell("key"),
                "left": cell("left"),
                "right": cell("right"),
                "diff": cell("diff"),
                "tol": cell("tol"),
                "date": cell("date"),
            })
    return rows


def rows_from_t0(t0, source_label):
    rows = []
    for v in t0.get("variances") or []:
        if not isinstance(v, dict):
            continue
        key = str(v.get("key") or "")
        rule = key.split(":", 1)[0] if ":" in key else str(v.get("type") or "t0")
        rows.append({
            "source": source_label,
            "rule": rule,
            "name": str(v.get("detail") or ""),
            "rawType": str(v.get("type") or ""),
            "key": key.split(":", 1)[1] if ":" in key else key,
            "fullKey": key,
            "left": "" if v.get("left") is None else str(v.get("left")),
            "right": "" if v.get("right") is None else str(v.get("right")),
            "diff": "" if v.get("diff") is None else str(v.get("diff")),
            "tol": "",
            "date": "",
        })
    return rows


def _billing_context(row):
    blob = ("%s %s" % (row.get("rule", ""), row.get("name", ""))).lower()
    cues = ("cost", "billing", "tariff", "费用", "计费", "缓存", "cache", "token")
    return any(c in blob for c in cues)


def _unit_ratio(left, right):
    if left is None or right is None:
        return None
    a, b = abs(left), abs(right)
    if a <= 0 or b <= 0:
        return None
    hi, lo = max(a, b), min(a, b)
    k = hi / lo
    for target in (10.0, 100.0, 1000.0, 10000.0):
        if abs(k - target) / target <= 0.005:
            return target
    return None


def classify_row(row):
    raw = row.get("rawType", "")
    vtype = norm_type(raw)
    left = parse_num(row.get("left"))
    right = parse_num(row.get("right"))
    diff = parse_num(row.get("diff"))
    tol = parse_num(row.get("tol")) or 0.0
    if diff is None and left is not None and right is not None:
        diff = left - right
    evidence = []
    abs_diff = abs(diff) if diff is not None else None
    magnitude = 0.0
    cause = "unclassified"
    confidence = "low"
    if vtype == "duplicate_key":
        cause, confidence = "duplicate_entry", "high"
        evidence = ["type=duplicate_key"]
        for val in (right, left):
            if val is not None:
                magnitude = abs(val)
                break
    elif vtype in ("left_only", "right_only"):
        cause = "missing_on_right" if vtype == "left_only" else "missing_on_left"
        confidence = "high"
        evidence = ["type=" + vtype]
        for val in (left, right):
            if val is not None:
                magnitude = abs(val)
                break
    elif vtype in ("over_limit", "date_order"):
        cause, confidence = "timing_or_deadline", "high"
        evidence = ["type=" + vtype]
    elif vtype in ("missing_end", "invalid_date", "invalid_number", "missing_key"):
        cause, confidence = "data_quality", "medium"
        evidence = ["type=" + vtype]
    elif vtype == "rule_error":
        cause, confidence = "rule_error", "high"
        evidence = ["type=rule_error"]
    elif vtype == "amount_diff":
        if abs_diff is not None:
            magnitude = abs_diff
            base = max(abs(left) if left is not None else 0.0, abs(right) if right is not None else 0.0)
            if abs_diff <= 0.01 + 1e-9 or (base > 0 and abs_diff / base <= 0.001):
                cause, confidence = "rounding", "medium"
                evidence = ["type=amount_diff", "abs_diff<=rounding_threshold"]
            else:
                ratio = _unit_ratio(left, right)
                if ratio is not None:
                    cause, confidence = "unit_scale", "medium"
                    evidence = ["type=amount_diff", "ratio~%s" % fmt_num(ratio)]
                elif _billing_context(row):
                    cause, confidence = "billing_classification", "medium"
                    evidence = ["type=amount_diff", "rule_context=billing_or_cache"]
                else:
                    cause, confidence = "amount_mismatch", "low"
                    evidence = ["type=amount_diff", "no_structural_rule_match"]
        else:
            cause, confidence = "amount_mismatch", "low"
            evidence = ["type=amount_diff", "diff_missing"]
    else:
        cause, confidence = "unclassified", "low"
        evidence = ["type=" + (vtype or "unknown")]
    if magnitude == 0.0 and abs_diff:
        magnitude = abs_diff
    meta = CAUSE_BY_ID[cause]
    row_id = "VA-" + hashlib.sha256(
        ("|".join([row.get("source", ""), row.get("rule", ""), row.get("rawType", ""),
                   row.get("key", ""), row.get("left", ""), row.get("right", ""),
                   row.get("diff", "")])).encode("utf-8")).hexdigest()[:8]
    return {
        "rowId": row_id,
        "source": row.get("source", ""),
        "rule": row.get("rule", ""),
        "name": row.get("name", ""),
        "rawType": raw,
        "type": vtype,
        "key": row.get("key", ""),
        "left": row.get("left", ""),
        "right": row.get("right", ""),
        "diff": row.get("diff", ""),
        "tolerance": row.get("tol", ""),
        "absVariance": r4(magnitude),
        "cause": cause,
        "causeName": meta["name"],
        "causeNameEn": meta["nameEn"],
        "confidence": confidence,
        "attributed": bool(meta["attributed"]),
        "evidence": evidence,
        "t0Explained": False,
        "t0Reason": "",
        "date": row.get("date", ""),
    }


def load_series(path):
    points = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            return points
        cells = [str(c or "").strip().lower() for c in header]
        di = vi = None
        for i, c in enumerate(cells):
            if di is None and c in ("date", "日期", "业务日期"):
                di = i
            if vi is None and c in ("variance", "差异", "value", "差额", "值"):
                vi = i
        if di is None or vi is None:
            if len(header) >= 2:
                di, vi = 0, 1
            else:
                raise ValueError("series CSV must have date and variance columns")
        for raw in reader:
            if not raw or not any(str(c).strip() for c in raw):
                continue
            if di >= len(raw) or vi >= len(raw):
                continue
            d = parse_date(raw[di])
            v = parse_num(raw[vi])
            if d is None or v is None:
                continue
            points.append((d, v))
    merged = {}
    for d, v in points:
        merged[d] = merged.get(d, 0.0) + v
    return sorted(merged.items())


def forecast_series(points, horizon):
    n = len(points)
    out = {
        "available": False,
        "method": "ordinary-least-squares-linear-trend",
        "horizon": horizon,
        "pointCount": n,
        "forecast": [],
        "boundary": "statistical extrapolation on local observations only; not a guarantee and not a trained ML model",
    }
    if n == 0:
        out["reason"] = "no_series"
        return out
    if n < 3:
        out["reason"] = "insufficient_points"
        return out
    base = points[0][0]
    xs = [float((d - base).days) for d, _ in points]
    ys = [float(v) for _, v in points]
    xbar = sum(xs) / n
    ybar = sum(ys) / n
    sxx = sum((x - xbar) ** 2 for x in xs)
    sxy = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    slope = (sxy / sxx) if sxx > 0 else 0.0
    intercept = ybar - slope * xbar
    fitted = [intercept + slope * x for x in xs]
    resid = [y - f for y, f in zip(ys, fitted)]
    mae = sum(abs(r) for r in resid) / n
    rmse = math.sqrt(sum(r * r for r in resid) / n)
    sse = sum(r * r for r in resid)
    resid_std = math.sqrt(sse / (n - 2)) if n > 2 else 0.0
    mape = None
    nz = [(abs(r), abs(y)) for r, y in zip(resid, ys) if abs(y) > 1e-12]
    if nz:
        mape = sum(a / b for a, b in nz) / len(nz)
    # one-step holdout backtest: fit on all but the last point
    holdout_error = None
    if n >= 4:
        xs2, ys2 = xs[:-1], ys[:-1]
        m = len(xs2)
        xb = sum(xs2) / m
        yb = sum(ys2) / m
        sxx2 = sum((x - xb) ** 2 for x in xs2)
        if sxx2 > 0:
            sl = sum((x - xb) * (y - yb) for x, y in zip(xs2, ys2)) / sxx2
            ic = yb - sl * xb
            holdout_error = (ic + sl * xs[-1]) - ys[-1]
    mean_abs = sum(abs(y) for y in ys) / n
    if mean_abs > 0:
        rel_slope = slope / mean_abs
    else:
        rel_slope = 0.0 if slope == 0 else math.copysign(1.0, slope)
    if rel_slope > 0.01:
        direction = "increasing"
    elif rel_slope < -0.01:
        direction = "decreasing"
    else:
        direction = "stable"
    conf_score = "low"
    if n >= 8 and mean_abs > 0 and mae / mean_abs <= 0.15 and (holdout_error is None or abs(holdout_error) <= 0.2 * mean_abs):
        conf_score = "high"
    elif n >= 5 and mean_abs > 0 and mae / mean_abs <= 0.35:
        conf_score = "medium"
    last_date = points[-1][0]
    fc = []
    if slope != 0 or sxx > 0:
        crit = 1.645
        for step in range(1, horizon + 1):
            d = last_date + datetime.timedelta(days=step)
            x = float((d - base).days)
            yhat = intercept + slope * x
            width = crit * resid_std * math.sqrt(1.0 + 1.0 / n + ((x - xbar) ** 2 / sxx if sxx > 0 else 0.0))
            fc.append({"date": d.isoformat(), "value": r4(yhat),
                       "low": r4(yhat - width), "high": r4(yhat + width)})
    out.update({
        "available": bool(fc),
        "reason": None if fc else "degenerate_series",
        "points": [{"date": d.isoformat(), "variance": r4(v)} for d, v in points],
        "metrics": {
            "n": n,
            "slopePerDay": r4(slope),
            "intercept": r4(intercept),
            "mae": r4(mae),
            "rmse": r4(rmse),
            "mape": None if mape is None else r4(mape),
            "residualStd": r4(resid_std),
            "holdoutError": None if holdout_error is None else r4(holdout_error),
        },
        "forecast": fc,
        "direction": direction,
        "confidence": conf_score,
        "interval": "90% prediction interval (t=1.645 normal approximation on residual std)",
    })
    return out


def init_sample(ws):
    diff_p = os.path.join(ws, SAMPLE_DIFF)
    series_p = os.path.join(ws, SAMPLE_SERIES)
    if not os.path.isfile(diff_p):
        with open(diff_p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["规则ID", "规则名称", "差异类型", "主键", "左值", "右值", "差额", "容差"])
            w.writerows(SAMPLE_VARIANCES)
    if not os.path.isfile(series_p):
        with open(series_p, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "variance"])
            w.writerows(SAMPLE_SERIES_ROWS)
    return diff_p, series_p


def build_report(ws, variance_files, t0_path, series_path, horizon, locale, sample):
    rows = []
    sources = []
    t0 = None
    if t0_path:
        try:
            with open(t0_path, encoding="utf-8") as f:
                t0 = json.load(f)
        except (OSError, ValueError) as exc:
            raise ValueError("cannot read T0 JSON: %s" % type(exc).__name__)
        sources.append({"kind": "t0_json", "path": os.path.basename(t0_path), "sha256": sha256_file(t0_path)})
    if variance_files:
        for p in variance_files:
            kind = "t0_other_diff" if "其他账本差异" in os.path.basename(p) else "rules_diff"
            rows.extend(read_variance_csv(p, kind))
            sources.append({"kind": kind, "path": os.path.basename(p), "sha256": sha256_file(p)})
    elif t0 is not None:
        rows.extend(rows_from_t0(t0, "t0_json"))
    # explanations carried in the T0 summary
    explain = {}
    if t0:
        for v in t0.get("variances") or []:
            if isinstance(v, dict) and v.get("explained"):
                explain[str(v.get("key") or "")] = str(v.get("reason") or "")
    analyzed = []
    for raw in rows:
        item = classify_row(raw)
        full_key = raw.get("fullKey") or item["key"]
        candidates = [full_key, item["rule"] + ":" + item["key"], item["key"]]
        for ck in candidates:
            if ck and ck in explain:
                item["t0Explained"] = True
                item["t0Reason"] = explain[ck]
                break
        analyzed.append(item)

    total_count = len(analyzed)
    attributed_rows = [r for r in analyzed if r["attributed"]]
    total_abs = sum(r["absVariance"] for r in analyzed)
    attr_abs = sum(r["absVariance"] for r in attributed_rows)
    # Empty input has no rate: report null / N/A instead of a vacuous 100%.
    count_rate = (len(attributed_rows) / total_count) if total_count else None
    amount_rate = (attr_abs / total_abs) if total_abs > 0 else count_rate
    agg = {}
    for r in analyzed:
        cid = r["cause"]
        g = agg.setdefault(cid, {"count": 0, "absVariance": 0.0, "confidences": []})
        g["count"] += 1
        g["absVariance"] += r["absVariance"]
        g["confidences"].append(r["confidence"])
    causes = []
    for cid, g in agg.items():
        meta = CAUSE_BY_ID[cid]
        confs = g["confidences"]
        conf = "low" if "low" in confs else ("medium" if "medium" in confs else "high")
        share = (g["absVariance"] / total_abs) if total_abs > 0 else (g["count"] / total_count)
        causes.append({
            "id": cid, "name": meta["name"], "nameEn": meta["nameEn"],
            "count": g["count"], "absVariance": r4(g["absVariance"]), "share": r4(share),
            "confidence": conf, "attributed": bool(meta["attributed"]),
            "action": meta["action"], "actionEn": meta["actionEn"],
        })
    causes.sort(key=lambda c: (-c["absVariance"], -c["count"], CAUSE_ORDER.get(c["id"], 99)))
    unattributed_count = total_count - len(attributed_rows)
    # When T0 context is present, rows that originate from T0 (the other-ledger
    # tie-out or its diff CSV) stay open until they carry an explicit T0
    # explanation -- a heuristic cause alone must not overrule a T0 FAIL.
    def _resolved(row):
        if row.get("source") in ("t0_json", "t0_other_diff"):
            return bool(row.get("t0Explained"))
        return bool(row.get("attributed"))

    unresolved_count = sum(1 for r in analyzed if not _resolved(r))
    if total_count == 0:
        verdict = "clear"
    elif unresolved_count == 0:
        verdict = "explained"
    else:
        verdict = "partial"

    series = []
    series_source = None
    if series_path:
        series = load_series(series_path)
        series_source = {"kind": "series_csv", "path": os.path.basename(series_path),
                         "sha256": sha256_file(series_path), "points": len(series)}
        sources.append(series_source)
    forecast = forecast_series(series, horizon)

    t0_context = None
    if t0:
        clear = (t0.get("t0") or {}).get("clear") or {}
        other = (t0.get("t0") or {}).get("other") or {}
        t0_context = {
            "verdict": t0.get("verdict"),
            "duplicatesBlocked": int(clear.get("duplicates") or 0),
            "conflicts": int(clear.get("conflicts") or 0),
            "rejected": int(clear.get("rejected") or 0),
            "otherStatus": other.get("status"),
            "otherVarianceCount": int(other.get("varianceCount") or 0),
            "explainedInT0": sum(1 for r in analyzed if r["t0Explained"]),
        }

    return {
        "schema": SCHEMA,
        "tool": "variance_attrib",
        "plugin": "six-way-reconcile",
        "pluginVersion": plugin_version(),
        "locale": "en" if locale == "en" else "zh",
        "sample": bool(sample),
        "verdict": verdict,
        "attribution": {
            "totalVariances": total_count,
            "attributedCount": len(attributed_rows),
            "unattributedCount": unattributed_count,
            "attributionRate": r4(amount_rate),
            "countAttributionRate": r4(count_rate),
            "amountAttributionRate": r4(amount_rate),
            "totalAbsVariance": r4(total_abs),
            "attributedAbsVariance": r4(attr_abs),
            "unattributedAbsVariance": r4(total_abs - attr_abs),
            "causes": causes,
            "rows": analyzed,
        },
        "forecast": forecast,
        "t0Context": t0_context,
        "sources": sources,
        "boundary": ("deterministic heuristic attribution and linear extrapolation on local data only; "
                     "not proof of fraud or error, not a trained ML model, not a financial guarantee, no network"),
    }


def render_md(rep):
    zh = rep["locale"] != "en"
    a = rep["attribution"]
    f = rep["forecast"]
    L = []
    title = ("# T0结清，T0结算，T0数据六维互证数据洞察 · 差异根因归因与预测报告" if zh else
             "# Six-Way Variance Root-Cause Attribution & Forecast Report")
    L += [title, "",
          "**AllWays Reconcile Board** · v%s · schema `%s`" % (rep["pluginVersion"], rep["schema"]), ""]
    if rep.get("sample"):
        L += ["> **SAMPLE DATA** · " + ("样例数据，仅用于流程验证，不构成正式对账结论。" if zh else
                                         "workflow sample only, not a formal reconciliation conclusion."), ""]
    verdict_label = {"clear": ("无差异", "clear"), "explained": ("已归因", "explained"),
                     "partial": ("部分归因", "partial")}[rep["verdict"]][0 if zh else 1]
    L += [("## 结论：%s（%s）" if zh else "## Verdict: %s (%s)") % (rep["verdict"], verdict_label), "",
          "| %s | %s |" % (("指标", "值") if zh else ("Metric", "Value")), "|---|---|",
          "| %s | **%d** |" % (("差异笔数" if zh else "Variances"), a["totalVariances"]),
          "| %s | **%d / %d** |" % (("已归因 / 未归因" if zh else "Attributed / unattributed"),
                                    a["attributedCount"], a["unattributedCount"]),
          "| %s | **%s** |" % (("金额口径归因率" if zh else "Amount-based attribution rate"),
                                ("%s%%" % fmt_num(a["attributionRate"] * 100)) if a["attributionRate"] is not None
                                else ("N/A（0 条差异）" if zh else "N/A (no variances)")),
          "| %s | %s |" % (("差异绝对额合计" if zh else "Total absolute variance"), fmt_num(a["totalAbsVariance"])),
          "| %s | %s |" % (("未归因绝对额" if zh else "Unattributed absolute variance"), fmt_num(a["unattributedAbsVariance"])),
          ""]
    L += [("## 一、根因归因" if zh else "## 1. Root-cause attribution"), "",
          "| %s | %s | %s | %s | %s | %s |" % (
              ("根因", "笔数", "绝对差额", "占比", "置信度", "建议动作") if zh else
              ("Cause", "Count", "Abs variance", "Share", "Confidence", "Recommended action")),
          "|---|---|---|---|---|---|"]
    for c in a["causes"]:
        L.append("| %s | %d | %s | %s%% | %s | %s |" % (
            c["name"] if zh else c["nameEn"], c["count"], fmt_num(c["absVariance"]),
            fmt_num(c["share"] * 100), c["confidence"], c["action"] if zh else c["actionEn"]))
    if not a["causes"]:
        L.append("| %s | 0 | 0 | 0%% | - | - |" % ("无差异" if zh else "No variance"))
    L += ["", ("### 差异明细（最多 50 条）" if zh else "### Variance detail (up to 50 rows)"), "",
          "| # | %s | %s | %s | %s | %s | %s |" % (
              ("规则", "主键", "类型", "差额", "根因", "证据") if zh else
              ("Rule", "Key", "Type", "Diff", "Cause", "Evidence")),
          "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(a["rows"][:50], 1):
        key = r["key"].replace("|", "\\|")
        L.append("| %d | `%s` | `%s` | %s | %s | %s | %s |" % (
            i, r["rule"], key, r["type"], r["diff"] or "-",
            r["causeName"] if zh else r["causeNameEn"], ", ".join(r["evidence"])))
    if not a["rows"]:
        L.append("| - | - | - | - | - | - | - |")
    if rep.get("t0Context"):
        t = rep["t0Context"]
        L += ["", ("## 二、T0 清结上下文" if zh else "## 2. T0 clearing context"), "",
              "| %s | %s |" % (("项目", "值") if zh else ("Item", "Value")), "|---|---|",
              "| %s | %s |" % (("T0 结论" if zh else "T0 verdict"), t["verdict"]),
              "| %s | %d |" % (("已拦截重复扣费" if zh else "Duplicate charges blocked"), t["duplicatesBlocked"]),
              "| %s | %d |" % (("冲突事件" if zh else "Conflicting events"), t["conflicts"]),
              "| %s | %s |" % (("其他账本状态" if zh else "Other-ledger status"), t["otherStatus"]),
              "| %s | %d |" % (("T0 中已说明差异" if zh else "Explained variances in T0"), t["explainedInT0"]), ""]
    sec = ("三" if rep.get("t0Context") else "二") if zh else ("3" if rep.get("t0Context") else "2")
    L += [("## %s、趋势预测" if zh else "## %s. Trend forecast") % sec, ""]
    if f.get("available"):
        m = f["metrics"]
        L += [("方法：`%s` · 预测步数 %d · 方向 **%s** · 置信度 **%s**" if zh else
               "Method: `%s` · horizon %d · direction **%s** · confidence **%s**") % (
                  f["method"], f["horizon"], f["direction"], f["confidence"]), "",
              "| %s | %s | %s |" % (("日期", "预测值", "90% 预测区间") if zh else ("Date", "Forecast", "90% interval")),
              "|---|---|---|"]
        for fc in f["forecast"]:
            L.append("| %s | %s | [%s, %s] |" % (fc["date"], fmt_num(fc["value"]),
                                                  fmt_num(fc["low"]), fmt_num(fc["high"])))
        L += ["", "| %s | %s |" % (("拟合指标", "值") if zh else ("Fit metric", "Value")), "|---|---|",
              "| n | %d |" % m["n"],
              "| %s | %s |" % (("斜率 / 日" if zh else "Slope / day"), fmt_num(m["slopePerDay"])),
              "| MAE | %s |" % fmt_num(m["mae"]),
              "| RMSE | %s |" % fmt_num(m["rmse"]),
              "| MAPE | %s |" % ("-" if m["mape"] is None else fmt_num(m["mape"] * 100) + "%"),
              "| %s | %s |" % (("一步留出回测误差" if zh else "One-step holdout error"),
                               "-" if m["holdoutError"] is None else fmt_num(m["holdoutError"])),
              ""]
    else:
        reason = f.get("reason") or "unavailable"
        L += [("- 预测不可用：`%s`（需要至少 3 个按日观测点；不会伪造预测）。" if zh else
               "- Forecast unavailable: `%s` (needs at least 3 daily observations; no fabricated forecast).") % reason, ""]
    sec4 = ("四" if rep.get("t0Context") else "三") if zh else ("4" if rep.get("t0Context") else "3")
    L += [("## %s、来源与边界" if zh else "## %s. Sources & boundary") % sec4, ""]
    for s in rep.get("sources", []):
        name = s["path"] if zh else s["kind"]
        L.append("- `%s` · %s" % (name, s.get("sha256", "")[:16]))
    L += ["- " + ("本报告为确定性启发式归因与线性外推，仅基于本地数据；不构成舞弊或差错的法律证明，不是训练型机器学习模型，不是收益或差异承诺；低置信度与未归因残差需人工复核。"
                  if zh else
                  "Deterministic heuristic attribution and linear extrapolation on local data only; not legal proof of fraud or error, not a trained ML model, not a guarantee; low-confidence and unattributed residuals need human review."),
          ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Variance root-cause attribution & bounded trend forecast")
    ap.add_argument("workspace", help="Workspace directory (inputs and outputs live here)")
    ap.add_argument("--variance", action="append", default=None,
                    help="Variance CSV file (repeatable; workspace-relative unless absolute)")
    ap.add_argument("--t0", default=None, help="T0 ledger summary JSON (default: auto-discover)")
    ap.add_argument("--series", default=None, help="Daily variance series CSV (date,variance)")
    ap.add_argument("--out", default=DEFAULT_OUT, help="Output prefix (writes .md and .json)")
    ap.add_argument("--locale", choices=("zh", "en"), default="zh")
    ap.add_argument("--horizon", type=int, default=3, help="Forecast days (1-12)")
    ap.add_argument("--init-sample", action="store_true", help="Write deterministic sample inputs if missing")
    ap.add_argument("--sample", action="store_true", help="Mark outputs as sample data")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when unattributed residuals remain")
    ap.add_argument("--json", action="store_true", help="Print the report JSON to stdout")
    args = ap.parse_args(argv)
    ws = os.path.abspath(args.workspace)
    if not os.path.isdir(ws):
        print("ERROR: workspace directory does not exist: %s" % ws, file=sys.stderr)
        return 2
    if not (1 <= args.horizon <= 12):
        print("ERROR: --horizon must be between 1 and 12", file=sys.stderr)
        return 2
    out = str(args.out or DEFAULT_OUT)
    if os.path.isabs(out) or "/" in out or "\\" in out or out.startswith("."):
        print("ERROR: --out must be a plain filename prefix", file=sys.stderr)
        return 2

    def resolve(p):
        return p if os.path.isabs(p) else os.path.join(ws, p)

    variance_files = []
    sample_diff = sample_series = None
    if args.init_sample:
        sample_diff, sample_series = init_sample(ws)
    try:
        if args.variance:
            for v in args.variance:
                p = resolve(v)
                if not os.path.isfile(p):
                    print("ERROR: variance file not found: %s" % v, file=sys.stderr)
                    return 2
                variance_files.append(p)
        else:
            for name in AUTO_VARIANCES:
                p = os.path.join(ws, name)
                if os.path.isfile(p):
                    variance_files.append(p)
            if not variance_files and sample_diff:
                variance_files.append(sample_diff)
        t0_path = None
        if args.t0:
            t0_path = resolve(args.t0)
            if not os.path.isfile(t0_path):
                print("ERROR: T0 summary not found: %s" % args.t0, file=sys.stderr)
                return 2
        else:
            cand = os.path.join(ws, AUTO_T0)
            if os.path.isfile(cand):
                t0_path = cand
        series_path = None
        if args.series:
            series_path = resolve(args.series)
            if not os.path.isfile(series_path):
                print("ERROR: series file not found: %s" % args.series, file=sys.stderr)
                return 2
        else:
            for name in AUTO_SERIES:
                p = os.path.join(ws, name)
                if os.path.isfile(p):
                    series_path = p
                    break
            if series_path is None and sample_series:
                series_path = sample_series
        if not variance_files and not t0_path:
            print("ERROR: no variance source found (use --variance/--t0/--init-sample)", file=sys.stderr)
            return 2
        rep = build_report(ws, variance_files, t0_path, series_path, args.horizon,
                           args.locale, bool(args.sample or args.init_sample))
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2
    md_path = os.path.join(ws, out + ".md")
    json_path = os.path.join(ws, out + ".json")
    with open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_md(rep))
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
        f.write("\n")
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        a = rep["attribution"]
        rate_txt = ("%s%%" % fmt_num(a["attributionRate"] * 100)) if a["attributionRate"] is not None else "N/A"
        print("VARIANCE ATTRIBUTION %s | %d variances | attributed %d, unattributed %d | rate %s | forecast %s" % (
            rep["verdict"].upper(), a["totalVariances"], a["attributedCount"], a["unattributedCount"],
            rate_txt,
            ("%s (%s)" % (rep["forecast"].get("direction"), rep["forecast"].get("confidence")))
            if rep["forecast"].get("available") else rep["forecast"].get("reason")))
        print("written: %s, %s" % (out + ".md", out + ".json"))
        if args.init_sample:
            print("sample inputs ready: %s, %s" % (SAMPLE_DIFF, SAMPLE_SERIES))
            print("rerun with: --variance %s --series %s --sample" % (SAMPLE_DIFF, SAMPLE_SERIES))
    if args.strict and rep["attribution"]["unattributedCount"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
