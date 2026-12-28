#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T0数据洞察 — offline panoramic insight board builder (v2 "Aurora Glass").

Fuses the plugin's own workspace artifacts into one self-contained HTML file:
  _six_check_summary.json   six-dimension verdict, evidence, profile, security
  六相符_审计日志.jsonl       chained audit events (activity map + trends)
  .allways_ctx/             context ledger / fold / history footprint

Design v2 (render_insight.py 8.2.0):
  - Aurora command-center look: layered radial light, masked grid, glass cards,
    tabular numerals, gradient display type, dark theme by default + light toggle.
  - Animated SVG health gauge, six SVG ring meters (pass share per dimension),
    SVG verdict trend chart (pass / warn / fail), 26-week activity heat-map.
  - Full check registry sorted fail -> warn -> pass, security posture scale,
    context footprint tiles, MCP capability chips and ranked remediation cards.
  - Still 100% self-contained: no network, no external assets, no telemetry,
    no fonts/CDNs, works from file:// and in air-gapped environments.

Design v3 (allways-insight/3) — report-grade controls on top of v2:
  - Report fingerprint (12-hex report ID) + meta description / Open Graph tags.
  - Shareable redacted summary (copy button + dialog fallback): report ID,
    generated time, version, locale, score/grade, pass-warn-fail counts,
    evidence coverage, risk level, audit-chain status — no entity names,
    amounts, file paths or check details.
  - Check registry: all rows listed (no silent truncation), status filter chips
    (all / issues only / pass / warn / fail, ARIA pressed + live count).
  - Trend chart full-suite reference line; methodology & scoring disclosure.
  - Print / save-as-PDF button (auto-opens details, resets filter while printing),
    skip link, focus-visible rings, scrollable mobile section nav, toast status.

Design v3.1 (allways-insight/3.1) — art refinement only, zero DOM/JS contract
change, measured against the TOP10 visual benchmark:
  - Typography floor raised: 11px micro labels (was 8.5-9.5px), 12px small,
    13px secondary, 14px body; tighter tracking on tiny uppercase labels;
    fluid clamp() on the gauge numeral, KPI values and page title; text-wrap
    balance/pretty on display copy.
  - Light theme WCAG AA contrast: faint #5a6c85 (4.81:1 on bg), ok #047857,
    warn #a34a08, bad #c81e1e; --on-accent token fixes skip-link text.
  - Motion (all disabled under prefers-reduced-motion): page-head rise,
    card fade-in, dialog pop, button press feedback, anchor scroll-margin.

Design v3.2 (allways-insight/3.2) — P0–P4 quality pass (visual + controls,
reconciliation results untouched):
  - P0 anti-break hardening: min-width:0 on every grid/flex child, overflow-wrap
    anywhere on cards and table cells, fixed table layout with bounded columns,
    tabular numerals, ellipsis + native title on long values; long unbreakable
    identifiers (paths, hashes) can never overflow a card or cover a neighbour.
  - P1 conclusion first: one auto-generated bottom-line sentence (pass/warn/fail,
    score, security risk, audit chain, top focus dimensions) above the hero,
    plus a visible "口径" basis line on every KPI card.
  - P2 chart noise reduction and interaction: data-driven y-axis ceiling, line
    series with distinct markers (circle / diamond / triangle), toggleable
    full-suite reference line, shared hover tooltip, keyboard readout on the
    trend chart (← → Home End Esc), heat-map cell tooltips.
  - P3 export loop: download the full offline report (self-contained HTML),
    copy a machine-readable aggregate JSON, keep copy-redacted-summary and
    print/PDF; check registry gains search plus sortable columns (mouse and
    keyboard); empty states explain themselves.
  - P4 glossary, mobile pass and copy: bilingual glossary of key terms,
    <=520px refinements (2-column KPIs, scrollable charts, single-column
    glossary), print-safe.

Design v3.3 (allways-insight/3.3) — data-to-detail traceability:
  - Trend run details: a collapsible table (#runsDetail / #runsTable) lists the
    same audit events as the trend chart (seq, time, pass / warn / fail, risk,
    elapsed), so every chart point can be read as a row and cross-checked.
  - KPI labels and sub-lines wrap instead of ellipsizing: no primary metric
    label is cut off at 1280 px or on narrow cards.
  - Glossary expanded from 9 to 17 bilingual terms: six dimension definitions,
    T0 clearing batch / voucher chain and security risk tier on top of the
    v3.2 set (slogan, PASS/WARN/FAIL, score, evidence, chain, full suite, T0,
    redacted summary, report ID).

Usage:
    python3 render_insight.py <workspace> [--out T0数据洞察_全景洞察.html] [--locale zh|en]
Exit codes: 0 ok; 2 workspace/summary missing or output outside workspace.
"""
import argparse
import datetime
import hashlib
import html
import json
import math
import os
import sys

# v8.6.2: the rendered board stays a single offline file (zero network at rest);
# the optional "one-click update" control is only an opt-in click that reaches
# out to the npm registry / the local updater bridge. If updater.py is absent
# (e.g. a stripped copy), the board renders exactly as before.
_MODULES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
    "modules")
if _MODULES_DIR not in sys.path:
    sys.path.insert(0, _MODULES_DIR)
try:
    import updater as UPDATER
except Exception:  # pragma: no cover - stripped deployment
    UPDATER = None

TOOLS = ["six_way_reconcile", "render_dashboard", "verify_audit_chain", "list_industry_profiles",
         "context_ledger", "context_fold", "inspect_context", "render_workbench",
         "security_audit", "t0_ledger", "variance_attribution", "release_readiness",
         "capability_catalog"]

HEAT_WEEKS = 26

VERDICT_EN = {
    "T0结清，T0结算，T0数据六维互证数据洞察": "T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified",
    "T0结清，T0结算，T0数据六维互证数据洞察（含已知边界）": "Reconciled with known boundaries",
    "存在不符项，需处理": "Variances require action",
}


def verdict_text(s, zh):
    """Localize the six-way verdict line shown under the health grade."""
    raw = str((s or {}).get("summary") or "").strip()
    if not raw:
        return "-"
    if zh:
        return raw
    if raw in VERDICT_EN:
        return VERDICT_EN[raw]
    if any("\u4e00" <= ch <= "\u9fff" for ch in raw):
        if int((s or {}).get("fail") or 0):
            return VERDICT_EN["存在不符项，需处理"]
        if int((s or {}).get("warn") or 0):
            return VERDICT_EN["T0结清，T0结算，T0数据六维互证数据洞察（含已知边界）"]
        return VERDICT_EN["T0结清，T0结算，T0数据六维互证数据洞察"]
    return raw


def esc(s):
    return html.escape(str(s if s is not None else ""))


def fmt_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return v


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def load_jsonl(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    except Exception:
        pass
    return out


def verify_chain(events):
    """Re-verify the SHA-256 hash chain offline (returns ok/total/first_bad)."""
    ok, first_bad, prev = 0, None, "0" * 64
    for i, ev in enumerate(events):
        body = dict(ev)
        h = body.pop("hash", None)
        try:
            calc = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        except Exception:
            calc = None
        good = bool(h) and calc == h and ev.get("prev_hash") == prev
        if good:
            ok += 1
        elif first_bad is None:
            first_bad = i + 1
        prev = h or prev
    return ok, len(events), first_bad


def date_of(ts):
    s = str(ts or "")[:10]
    try:
        return datetime.date.fromisoformat(s)
    except Exception:
        return None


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


def compute(summary, events, ws, ctx_info, t0=None):
    rows = summary.get("rows") or []
    dims = {}
    for r in rows:
        dk = r.get("dimension") or "未分组"
        st = str(r.get("status") or "warn").strip().lower()
        dims.setdefault(dk, {"pass": 0, "warn": 0, "fail": 0})
        if st in ("pass", "warn", "fail"):
            dims[dk][st] += 1
    pass_n = int(summary.get("pass") or 0)
    warn_n = int(summary.get("warn") or 0)
    fail_n = int(summary.get("fail") or 0)
    total = max(1, pass_n + warn_n + fail_n)
    evidence = summary.get("evidence") or {}
    ev_total = max(1, len(evidence))
    ev_ok = sum(1 for v in evidence.values() if v)
    sec = summary.get("security") or {}
    risk = sec.get("riskLevel") or "low"
    sec_ws = sec.get("workspace") or {}
    sec_src = sec.get("source") or {}
    chain_ok, chain_total, first_bad = verify_chain(events)
    chain_good = (chain_total > 0 and chain_ok == chain_total)

    score = 0.0
    score += 45.0 * pass_n / total
    score += 15.0 * (1.0 if chain_good else (0.5 if not chain_total else 0.0))
    score += 20.0 * {"low": 1.0, "medium": 0.5, "high": 0.0}.get(risk, 0.6)
    score += 20.0 * ev_ok / ev_total
    score = int(round(score))

    # activity heat-map: last HEAT_WEEKS weeks (columns) x 7 weekdays (rows)
    today = datetime.date.today()
    start = today - datetime.timedelta(days=HEAT_WEEKS * 7 - 1)
    counts = {}
    for ev in events:
        d = date_of(ev.get("ts"))
        if d and start <= d <= today:
            counts[d] = counts.get(d, 0) + 1
    heat = []
    for w in range(HEAT_WEEKS):
        col = []
        for wd in range(7):
            d = start + datetime.timedelta(days=w * 7 + wd)
            n = counts.get(d, 0)
            lv = 0 if n == 0 else (1 if n == 1 else (2 if n <= 3 else (3 if n <= 6 else 4)))
            col.append((d, n, lv))
        heat.append(col)

    # remediation advice (bilingual: render picks by locale)
    advice = []

    def _adv(zh_text, en_text):
        advice.append({"zh": zh_text, "en": en_text})

    if not chain_total:
        _adv("尚无审计事件：先运行一次T0结清，T0结算，T0数据六维互证数据洞察对账（six_check / six_way_reconcile），生成链式审计记录。",
             "No audit events yet: run a six-way check (six_check / six_way_reconcile) once to create the hash-chained audit log.")
    elif not chain_good:
        _adv(f"审计链校验未通过（首个异常事件 #{first_bad}）：立即排查是否被人工改写，并重新基线化。",
             f"Audit chain verification failed (first bad event #{first_bad}): check whether the log was edited by hand, then re-baseline.")
    if fail_n:
        _adv(f"存在 {fail_n} 项 fail：优先核对证据目录、复合主键与金额/数量勾稽差异，修复后重跑。",
             f"{fail_n} failing checks: start with the evidence directory, composite primary keys and amount/quantity variances, then re-run.")
    if warn_n:
        _adv(f"存在 {warn_n} 项 warn：确认是口径分层差异还是缺证据，缺证据项只在有证据后再升 PASS。",
             f"{warn_n} warnings: confirm whether they are scope-layer differences or missing evidence; missing-evidence rows only turn PASS once evidence exists.")
    if ev_ok < ev_total:
        _adv(f"证据覆盖 {ev_ok}/{ev_total}：补齐未生成证据（实时/索引/清单/权属）后再签发报告。",
             f"Evidence coverage {ev_ok}/{ev_total}: generate the missing evidence (realtime / index / inventory / ownership) before signing off.")
    if risk in ("medium", "high"):
        _recs = sec.get("recommendations") or []
        top_zh = [r.get("title") or r.get("zh") or "" for r in _recs][:2]
        top_en = [r.get("titleEn") or r.get("en") or r.get("title") or "" for r in _recs][:2]
        _adv(f"安全风险等级 {risk.upper()}：工作区发现 {sec_ws.get('findingCount', 0)} 处疑似敏感信息"
             + ("；" + "、".join(t for t in top_zh if t) if top_zh else "") + "。",
             f"Security risk {risk.upper()}: {sec_ws.get('findingCount', 0)} suspected sensitive items in the workspace"
             + (" — " + "; ".join(t for t in top_en if t) if top_en else "") + ".")
    if len(events) >= 2:
        last = events[-1].get("output") or {}
        prev = events[-2].get("output") or {}
        dp = int(last.get("pass") or 0) - int(prev.get("pass") or 0)
        df = int(last.get("fail") or 0) - int(prev.get("fail") or 0)
        if df < 0 or dp > 0:
            _adv(f"趋势向好：最近一次比较 pass {dp:+d}、fail {df:+d}，建议固化当前口径与证据基线。",
                 f"Trend improving: latest delta pass {dp:+d}, fail {df:+d}; freeze the current definition and evidence baseline.")
        elif df > 0:
            _adv(f"趋势预警：最近一次 fail {df:+d}，检查新增文件或口径变更。",
                 f"Trend warning: latest fail {df:+d}; inspect new files or definition changes.")
    if isinstance(t0, dict):
        tv = str(t0.get("verdict") or "").strip().upper()
        bad = [l.get("name") for l in (t0.get("ledgers") or []) if str(l.get("status")).upper() == "FAIL"]
        bad_en = [l.get("nameEn") or l.get("name") for l in (t0.get("ledgers") or []) if str(l.get("status")).upper() == "FAIL"]
        if tv == "FAIL":
            _adv("T0 清结未通过（" + ("、".join(str(x) for x in bad) or "差异账") + " FAIL）：先核对 T0清结_差异账.csv 中未解释差异，补凭证解释、冲正或补齐结算/余额后重跑 t0_ledger。",
                 "T0 clearing/settlement failed (" + (", ".join(str(x) for x in bad_en) or "variance ledger") + " FAIL): review unexplained items in T0清结_差异账.csv, attach evidence, reverse or complete settlement/balances, then re-run t0_ledger.")
        elif tv == "WARN":
            _adv("T0 清结存在提示项（未结、未验证或已解释差异）：确认 未结/未验证 是否属当日应结范围，补齐结算与实有余额证据，或补全其他数据账本 t0_ledgers.json。",
                 "T0 clearing/settlement has warnings (unsettled, unverified or explained items): confirm whether they are due for same-day settlement and complete settlement, declared balances or other-ledger config t0_ledgers.json.")
        elif tv == "PASS":
            _adv("T0 清、T0 结与六本数据洞察账本全部相符，其他数据账本差异为 0：固化清分批次 " + str((t0.get("t0", {}).get("clear", {}) or {}).get("clearBatch", "-")) + " 与凭证链作为当日审计凭证。",
                 "T0 clearing, T0 settlement and all six data-insight ledgers tie out, other data ledgers show zero variance: freeze clearing batch " + str((t0.get("t0", {}).get("clear", {}) or {}).get("clearBatch", "-")) + " and the voucher chain as the day's audit evidence.")
    if not advice:
        _adv("当前无阻断项：保持定期体检，留存基线用于漂移对比。",
             "Nothing blocking: keep periodic checks and store baselines for drift comparison.")

    dim_meters = []
    order = summary.get("profile", {}).get("dimensions") or []
    keys = list(dims.keys())
    ordered = [k for k in order if k in dims] + [k for k in keys if k not in order]
    for k in ordered:
        v = dims[k]
        t = max(1, v["pass"] + v["warn"] + v["fail"])
        dim_meters.append({"name": k, "pass": v["pass"], "warn": v["warn"], "fail": v["fail"],
                           "pct": round(100 * v["pass"] / t, 1)})

    trend = []
    for ev in events[-30:]:
        o = ev.get("output") or {}
        trend.append({"seq": ev.get("seq"), "date": str(ev.get("ts") or "")[:16],
                      "pass": int(o.get("pass") or 0), "warn": int(o.get("warn") or 0),
                      "fail": int(o.get("fail") or 0), "risk": o.get("securityRisk") or "-",
                      "elapsed": o.get("elapsed") or "-"})
    return {"dims": dim_meters, "pass": pass_n, "warn": warn_n, "fail": fail_n, "score": score,
            "grade": grade_of(score), "ev_ok": ev_ok, "ev_total": ev_total, "risk": risk, "sec": sec,
            "chain_ok": chain_ok, "chain_total": chain_total, "chain_good": chain_good,
            "heat": heat, "trend": trend, "advice": advice, "ctx": ctx_info,
            "summary": summary, "rows": rows, "t0": t0}


# --------------------------------------------------------------------------- #
# design primitives
# --------------------------------------------------------------------------- #

ICONS = {
    "pass": '<circle cx="12" cy="12" r="9"/><path d="m8.4 12.4 2.4 2.4 4.8-5.2"/>',
    "warn": '<path d="M12 9v4.5"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.9 18a2 2 0 0 0 1.7 3h16.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/>',
    "fail": '<circle cx="12" cy="12" r="9"/><path d="m15 9-6 6M9 9l6 6"/>',
    "evidence": '<path d="m12 3 9 4.5-9 4.5-9-4.5L12 3Z"/><path d="m3 12.5 9 4.5 9-4.5"/><path d="m3 17 9 4.5 9-4.5"/>',
    "risk": '<path d="M12 3 4.5 6v5.6c0 4.4 3.2 7.6 7.5 8.9 4.3-1.3 7.5-4.5 7.5-8.9V6L12 3Z"/><path d="m9.2 12.2 2 2 3.6-4"/>',
    "chain": '<path d="M10.2 13.4a4.5 4.5 0 0 0 6.6.4l2-2a4.5 4.5 0 0 0-6.2-6.5l-1.1 1.1"/><path d="M13.8 10.6a4.5 4.5 0 0 0-6.6-.4l-2 2a4.5 4.5 0 0 0 6.2 6.5l1.1-1.1"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m8.2 12.3 2.6 2.6 5-5.4"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M2 12h2.5M19.5 12H22M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/>',
    "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5.5 15V6a2.5 2.5 0 0 1 2.5-2.5h9"/>',
    "print": '<path d="M7 9V3.5h10V9"/><rect x="3.5" y="9" width="17" height="8" rx="2"/><path d="M7 14.5h10V20.5H7z"/>',
    "download": '<path d="M12 3.5v11.5"/><path d="m7.2 10.4 4.8 4.8 4.8-4.8"/><path d="M4.5 20.5h15"/>',
    "json": '<path d="M8.5 4H7a2 2 0 0 0-2 2v3.6c0 .8-.6 1.4-1.4 1.4.8 0 1.4.6 1.4 1.4V16a2 2 0 0 0 2 2h1.5"/><path d="M15.5 4H17a2 2 0 0 1 2 2v3.6c0 .8.6 1.4 1.4 1.4-.8 0-1.4.6-1.4 1.4V16a2 2 0 0 1-2 2h-1.5"/>',
}

LOGO_SVG = (
    '<svg viewBox="0 0 40 40" aria-hidden="true">'
    '<defs><linearGradient id="lgMark" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#818cf8"/>'
    '<stop offset="1" stop-color="#34d399"/></linearGradient></defs>'
    '<rect x="2" y="2" width="36" height="36" rx="11" fill="url(#lgMark)" opacity=".14"/>'
    '<rect x="2.5" y="2.5" width="35" height="35" rx="10.5" fill="none" stroke="url(#lgMark)" stroke-opacity=".55"/>'
    '<path d="M11 13.5h18M20 13.5v15" stroke="url(#lgMark)" stroke-width="3.2" stroke-linecap="round"/>'
    '<circle cx="30.5" cy="29.5" r="2.2" fill="#34d399"/></svg>'
)


def icon(name, cls="ico"):
    return ('<svg class="' + cls + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + ICONS.get(name, "") + "</svg>")


def ring(pct, size, stroke, gid, colors, cls=""):
    """SVG progress ring with an animated gradient stroke."""
    pct = max(0.0, min(100.0, float(pct)))
    r = (size - stroke) / 2.0
    c = 2 * math.pi * r
    off = c * (1.0 - pct / 100.0)
    c1, c2 = colors
    return (
        f'<svg class="ring {cls}" viewBox="0 0 {size} {size}" role="img" aria-label="{pct:.0f}%">'
        f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/></linearGradient></defs>'
        f'<circle cx="{size / 2:.1f}" cy="{size / 2:.1f}" r="{r:.2f}" fill="none" stroke="var(--track)" stroke-width="{stroke}"/>'
        f'<circle class="ring-fg" cx="{size / 2:.1f}" cy="{size / 2:.1f}" r="{r:.2f}" fill="none" stroke="url(#{gid})" '
        f'stroke-width="{stroke}" stroke-linecap="round" stroke-dasharray="{c:.2f}" '
        f'style="--c:{c:.2f};--off:{off:.2f}" transform="rotate(-90 {size / 2:.1f} {size / 2:.1f})"/>'
        '</svg>'
    )


def nice_ceiling(v):
    v = max(1, int(v))
    return max(4, int(math.ceil(v / 4.0)) * 4)


def trend_svg(trend, L, total_checks=None):
    """SVG multi-series trend chart (pass / warn / fail per run).

    ``total_checks`` draws a dashed full-suite reference line (current suite
    size) so each run can be read against "all checks present" at a glance.
    v3.2: data-driven y-axis ceiling (a far reference line can never flatten
    the curve), distinct markers per series (circle / diamond / triangle),
    per-point ``data-tip`` for the shared tooltip, keyboard-focusable SVG.
    """
    W, H = 760, 252
    Lp, Rp, Tp, Bp = 44, 14, 16, 34
    n = len(trend)
    totals = [t["pass"] + t["warn"] + t["fail"] for t in trend]
    ref_n = int(total_checks or 0)
    data_max = max(totals + [1])
    srt = sorted(totals)
    p95 = srt[min(len(srt) - 1, int(round(0.95 * (len(srt) - 1))))] if srt else 1
    bounded_ref = min(ref_n, int(p95 * 1.35 + 0.999)) if ref_n else 0
    ymax = nice_ceiling(max(data_max, bounded_ref, 1))
    pw, ph = W - Lp - Rp, H - Tp - Bp

    def X(i):
        return Lp + pw * (i / (n - 1) if n > 1 else 0.5)

    def Y(v):
        return Tp + ph * (1.0 - float(v) / ymax)

    parts = []
    parts.append('<defs><linearGradient id="gArea" x1="0" y1="0" x2="0" y2="1">'
                 '<stop offset="0" stop-color="#34d399" stop-opacity=".30"/>'
                 '<stop offset="1" stop-color="#34d399" stop-opacity="0"/></linearGradient></defs>')
    for k in range(5):
        v = ymax * k / 4.0
        y = Y(v)
        dash = "" if k == 0 else ' stroke-dasharray="3 5"'
        parts.append(f'<line x1="{Lp}" y1="{y:.1f}" x2="{W - Rp}" y2="{y:.1f}" stroke="var(--grid)" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{Lp - 10}" y="{y + 3.5:.1f}" text-anchor="end" class="ax">{int(round(v))}</text>')

    idx = sorted(set([0, n - 1] + ([n // 2] if n >= 5 else [])))
    for i in idx:
        parts.append(f'<text x="{X(i):.1f}" y="{H - 9}" text-anchor="middle" class="ax">#{esc(trend[i]["seq"])}</text>')

    if ref_n > 0 and ref_n <= ymax and Tp <= Y(ref_n) <= Tp + ph + 0.5:
        yr = Y(ref_n)
        parts.append(f'<line class="ref" x1="{Lp}" y1="{yr:.1f}" x2="{W - Rp}" y2="{yr:.1f}" '
                     'stroke="var(--accent)" stroke-width="1.2" stroke-dasharray="2 5" opacity=".85"/>')
        parts.append(f'<text x="{W - Rp}" y="{yr - 5:.1f}" text-anchor="end" class="ax ref-lab">'
                     f'{esc(L["trend_ref"].format(n=ref_n))}</text>')

    if n == 1:
        t0 = trend[0]
        y = Y(t0["pass"])
        tip0 = f'{t0["date"]} · pass {t0["pass"]} · warn {t0["warn"]} · fail {t0["fail"]} · risk {t0["risk"]}'
        parts.append(f'<line x1="{Lp}" y1="{y:.1f}" x2="{W - Rp}" y2="{y:.1f}" stroke="var(--ok)" stroke-width="1.5" stroke-dasharray="4 6" opacity=".55"/>')
        parts.append(f'<circle cx="{X(0):.1f}" cy="{y:.1f}" r="6" fill="var(--ok)" data-tip="{esc(tip0)}"><title>{esc(tip0)}</title></circle>')
        parts.append(f'<circle cx="{X(0):.1f}" cy="{y:.1f}" r="12" fill="none" stroke="var(--ok)" stroke-opacity=".35"/>')
    else:
        pass_pts = [(X(i), Y(t["pass"])) for i, t in enumerate(trend)]
        area = (f'M {Lp:.1f} {Y(0):.1f} L '
                + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pass_pts)
                + f' L {X(n - 1):.1f} {Y(0):.1f} Z')
        parts.append(f'<path d="{area}" fill="url(#gArea)"/>')
        line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pass_pts)
        parts.append(f'<polyline points="{line}" fill="none" stroke="var(--ok)" stroke-width="2.4" '
                     'stroke-linejoin="round" stroke-linecap="round"/>')
        # v3.2: dashed warn line + triangle fail line; markers differ by shape too
        warn_pts = [(X(i), Y(t["warn"])) for i, t in enumerate(trend)]
        fail_pts = [(X(i), Y(t["fail"])) for i, t in enumerate(trend)]
        if any(t["warn"] for t in trend):
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in warn_pts)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="var(--warn)" stroke-width="2" '
                         'stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="5 4"/>')
        if any(t["fail"] for t in trend):
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in fail_pts)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="var(--bad)" stroke-width="2" '
                         'stroke-linejoin="round" stroke-linecap="round"/>')
        for i, t in enumerate(trend):
            x, y = pass_pts[i]
            tip = f'{t["date"]} · pass {t["pass"]} · warn {t["warn"]} · fail {t["fail"]} · risk {t["risk"]}'
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="var(--bg-dot)" stroke="var(--ok)" stroke-width="2" '
                         f'data-tip="{esc(tip)}"><title>{esc(tip)}</title></circle>')
            if t["warn"]:
                wx, wy = warn_pts[i]
                parts.append(f'<path d="M {wx:.1f} {wy - 4.2:.1f} L {wx + 4.2:.1f} {wy:.1f} L {wx:.1f} {wy + 4.2:.1f} '
                             f'L {wx - 4.2:.1f} {wy:.1f} Z" fill="var(--warn)" data-tip="{esc(tip)}">'
                             f'<title>{esc(tip)}</title></path>')
            if t["fail"]:
                fx, fy = fail_pts[i]
                parts.append(f'<path d="M {fx:.1f} {fy - 4.4:.1f} L {fx + 4.4:.1f} {fy + 3.4:.1f} '
                             f'L {fx - 4.4:.1f} {fy + 3.4:.1f} Z" fill="var(--bad)" data-tip="{esc(tip)}">'
                             f'<title>{esc(tip)}</title></path>')
    label = L["trend"]
    return (f'<svg class="trend-svg" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(label)}" '
            f'tabindex="0" data-trend="1" data-hint="{esc(L.get("chart_hint", ""))}">'
            + "".join(parts) + "</svg>")


def heatmap_html(heat, zh, L):
    weeks = len(heat)
    months, prev_m = [], None
    for col in heat:
        d0 = col[0][0]
        if d0.month != prev_m:
            months.append((d0.month, True))
            prev_m = d0.month
        else:
            months.append((d0.month, False))
    month_html = "".join(
        f'<span>{(f"{m}月" if zh else datetime.date(2024, m, 1).strftime("%b")) if show else ""}</span>'
        for m, show in months
    )
    wd_labels = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"] if zh else ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    day_html = ""
    for r in range(7):
        d = heat[0][r][0]
        lab = wd_labels[d.weekday()] if r in (0, 2, 4, 6) else ""
        day_html += f"<span>{esc(lab)}</span>"
    unit = L["events_unit"]
    cols_html, total = "", 0
    for col in heat:
        cells = []
        for (dt, n, lv) in col:
            total += n
            tip = f"{dt.isoformat()} · {n} {unit}"
            cells.append(f'<i class="hc lv{lv}" data-tip="{esc(tip)}" title="{esc(tip)}"></i>')
        cols_html += '<div class="heat-col">' + "".join(cells) + "</div>"
    grid_style = f"grid-template-columns:repeat({weeks},minmax(0,1fr))"
    return (
        f'<div class="heat" role="group" aria-label="{esc(L["activity"])}">'
        f'<div class="heat-days">{day_html}</div>'
        '<div class="heat-body">'
        f'<div class="heat-months" style="{grid_style}">{month_html}</div>'
        f'<div class="heat-cols" style="{grid_style}">{cols_html}</div>'
        '</div></div>'
        '<div class="heat-foot">'
        f'<span>{esc(L["heat_less"])}</span>'
        '<i class="hc lv0"></i><i class="hc lv1"></i><i class="hc lv2"></i><i class="hc lv3"></i><i class="hc lv4"></i>'
        f'<span>{esc(L["heat_more"])}</span>'
        f'<span class="heat-total">{esc(L["heat_total"].format(n=total))}</span>'
        '</div>'
    ), total


CSS = r"""
:root{
  --font:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI Variable","Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,"SF Mono","JetBrains Mono","Cascadia Code",Menlo,Consolas,"Liberation Mono",monospace;
  --radius:20px;
  --ok:#34d399;--warn:#fbbf24;--bad:#fb7185;
  --accent-cyan:#22d3ee;--accent-violet:#a78bfa;--accent-blue:#60a5fa;
}
:root[data-theme="dark"]{
  color-scheme:dark;--on-accent:#04121c;
  --bg:#05070e;--bg-dot:#0a1020;
  --card:rgba(15,23,42,.66);--card-2:rgba(15,23,42,.5);
  --border:rgba(148,178,255,.13);--border-strong:rgba(148,178,255,.28);
  --ink:#eef4ff;--ink-2:#c6d3e8;--muted:#93a5c0;--faint:#7b8ca6;
  --track:rgba(148,178,255,.12);--grid:rgba(148,178,255,.075);
  --chip-bg:rgba(148,178,255,.07);--chip-border:rgba(148,178,255,.15);
  --topbar:rgba(7,11,20,.68);
  --glow-1:rgba(34,211,238,.17);--glow-2:rgba(129,140,248,.15);--glow-3:rgba(52,211,153,.10);
  --shadow:0 30px 70px -42px rgba(0,0,0,.9);
  --accent:#22d3ee;
  --h0:rgba(148,178,255,.09);--h1:#0e4f5b;--h2:#0b7a7a;--h3:#14b8a6;--h4:#5eead4;
}
:root[data-theme="light"]{
  color-scheme:light;
  --bg:#eef3fa;--bg-dot:#ffffff;
  --card:rgba(255,255,255,.9);--card-2:#ffffff;
  --border:#dde6f2;--border-strong:#bccde3;
  --ink:#0c1a2e;--ink-2:#33465f;--muted:#516478;--faint:#5a6c85;
  --track:#e4ecf7;--grid:#e4ebf5;
  --chip-bg:#f2f6fc;--chip-border:#dbe5f2;
  --topbar:rgba(255,255,255,.78);
  --glow-1:rgba(14,165,233,.13);--glow-2:rgba(139,92,246,.10);--glow-3:rgba(16,185,129,.08);
  --shadow:0 24px 60px -44px rgba(15,40,80,.3);
  --accent:#0369a1;--ok:#047857;--warn:#a34a08;--bad:#c81e1e;--on-accent:#ffffff;
  --h0:#e9eff7;--h1:#c7efe3;--h2:#8fe0cd;--h3:#3dc7a7;--h4:#0f9f82;
}
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:var(--font);font-size:14px;line-height:1.5;color:var(--ink);background:var(--bg);
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
body::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(1100px 560px at 8% -8%,var(--glow-1),transparent 62%),
             radial-gradient(900px 520px at 96% -6%,var(--glow-2),transparent 58%),
             radial-gradient(900px 680px at 55% 112%,var(--glow-3),transparent 64%)}
body::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;opacity:.6;
  background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);
  background-size:58px 58px;
  -webkit-mask-image:radial-gradient(ellipse 90% 58% at 50% 0%,#000 0%,transparent 78%);
  mask-image:radial-gradient(ellipse 90% 58% at 50% 0%,#000 0%,transparent 78%)}
a{color:inherit;text-decoration:none}
button{font-family:inherit}

/* ---------- top bar ---------- */
.topbar{position:sticky;top:0;z-index:30;background:var(--topbar);border-bottom:1px solid var(--border);
  backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%)}
.topbar-in{max-width:1560px;margin:0 auto;padding:11px 28px;display:flex;align-items:center;gap:20px}
.brand{display:flex;align-items:center;gap:10px;flex:0 0 auto}
.brand-mark{width:36px;height:36px;display:block;filter:drop-shadow(0 6px 16px rgba(34,211,238,.28))}
.brand-mark svg{width:100%;height:100%;display:block}
.brand-txt{display:flex;flex-direction:column;line-height:1.15}
.brand-txt strong{font-size:14.5px;font-weight:720;letter-spacing:.01em}
.brand-txt span{font-size:11px;letter-spacing:.1em;color:var(--faint);font-weight:650;margin-top:2px}
.nav{display:flex;gap:2px;margin-left:8px}
.nav a{font-size:13px;color:var(--muted);padding:6px 11px;border-radius:99px;transition:color .2s,background .2s}
.nav a:hover{color:var(--ink);background:var(--chip-bg)}
.top-right{margin-left:auto;display:flex;align-items:center;gap:8px}
.chip{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:99px;background:var(--chip-bg);
  border:1px solid var(--chip-border);font-size:12.5px;color:var(--ink-2);white-space:nowrap}
.chip.mono{font-family:var(--mono);font-size:12px}
.chip .k{color:var(--faint)}
.live{color:var(--ok)}
.live i{width:6px;height:6px;border-radius:50%;background:currentColor;box-shadow:0 0 0 3px rgba(52,211,153,.22);animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
.icon-btn{width:34px;height:34px;border-radius:10px;border:1px solid var(--border);background:var(--chip-bg);
  color:var(--ink-2);display:grid;place-items:center;cursor:pointer;transition:all .2s}
.icon-btn:hover{border-color:var(--border-strong);color:var(--ink)}
.icon-btn:active,.btn:active,.fbtn:active{transform:scale(.97)}
.icon-btn svg{width:17px;height:17px}
:root[data-theme="dark"] .ico-sun{display:block}
:root[data-theme="dark"] .ico-moon{display:none}
:root[data-theme="light"] .ico-sun{display:none}
:root[data-theme="light"] .ico-moon{display:block}

/* ---------- layout ---------- */
.wrap{position:relative;z-index:1;max-width:1560px;margin:0 auto;padding:30px 28px 20px}
.page-head{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;margin-bottom:22px;flex-wrap:wrap;animation:rise .5s cubic-bezier(.22,1,.36,1) both}
.eyebrow{font-size:11px;font-weight:750;letter-spacing:.14em;color:var(--accent);text-transform:uppercase;margin-bottom:6px}
.page-head h1{margin:0;font-size:clamp(26px,3vw,38px);line-height:1.12;letter-spacing:-.025em;font-weight:760;text-wrap:balance;
  background:linear-gradient(100deg,var(--ink) 25%,var(--accent-cyan) 78%,var(--accent-violet));
  -webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent}
.lede{margin:8px 0 0;color:var(--muted);font-size:13.5px;max-width:780px;text-wrap:pretty}
.page-meta{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
section{margin-bottom:16px}
.card{position:relative;background:var(--card);border:1px solid var(--border);border-radius:var(--radius);
  padding:20px 22px;box-shadow:var(--shadow);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);overflow:hidden;animation:fadeIn .45s ease both}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes pop{from{opacity:0;transform:translateY(6px) scale(.985)}to{opacity:1;transform:none}}
.card::before{content:"";position:absolute;left:0;right:0;top:0;height:1px;pointer-events:none;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.18),transparent)}
:root[data-theme="light"] .card::before{opacity:0}
.card-head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:16px}
.card-head h2{margin:0;font-size:15px;font-weight:680;letter-spacing:-.01em;line-height:1.25}
.card-head .eyebrow{margin-bottom:3px}

/* ---------- hero ---------- */
.hero-grid{display:grid;grid-template-columns:minmax(0,1.06fr) minmax(0,.94fr);gap:16px;margin-bottom:16px}
.hero-card{display:flex;flex-direction:column}
.hero-body{display:flex;align-items:center;gap:26px;flex:1}
.gauge{position:relative;width:186px;height:186px;flex:0 0 auto}
.gauge .ring{width:100%;height:100%}
.gauge::after{content:"";position:absolute;inset:20px;border-radius:50%;pointer-events:none;
  background:radial-gradient(circle at 50% 32%,var(--g-glow,rgba(34,211,238,.16)),transparent 70%)}
.gauge-center{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;z-index:1}
.gauge-center b{font-size:clamp(40px,3.6vw,52px);line-height:1;font-weight:770;letter-spacing:-.045em;font-variant-numeric:tabular-nums}
.gauge-center span{font-size:11px;color:var(--faint);letter-spacing:.08em;text-transform:uppercase}
.hero-info{flex:1;min-width:0}
.grade-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.grade{display:inline-grid;place-items:center;min-width:44px;height:30px;padding:0 12px;border-radius:9px;
  font-size:14px;font-weight:780;letter-spacing:.02em;color:#04120f;
  background:linear-gradient(135deg,#5eead4,#34d399);box-shadow:0 8px 24px -10px rgba(52,211,153,.75)}
.grade.b{background:linear-gradient(135deg,#fde68a,#fbbf24)}
.grade.c{background:linear-gradient(135deg,#fdba74,#fb923c)}
.grade.d{background:linear-gradient(135deg,#fda4af,#fb7185)}
.hero-verdict{font-size:16px;font-weight:650;letter-spacing:-.01em;line-height:1.3}
.hero-sub{margin-top:6px;font-size:13px;color:var(--muted)}
.stack-bar{display:flex;height:8px;border-radius:99px;overflow:hidden;background:var(--track);margin-top:16px;gap:2px}
.stack-bar i{display:block;height:100%;border-radius:99px}
.stack-bar .ok{background:linear-gradient(90deg,#22d3ee,#34d399)}
.stack-bar .warn{background:var(--warn)}
.stack-bar .bad{background:var(--bad)}
.stack-legend{display:flex;gap:14px;margin-top:8px;font-size:12.5px;color:var(--muted);flex-wrap:wrap}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:5px;vertical-align:middle}
.dot.ok{background:var(--ok)}.dot.warn{background:var(--warn)}.dot.bad{background:var(--bad)}

/* ---------- KPI grid ---------- */
.kpi-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.kpi{position:relative;padding:15px 16px 14px;border-radius:16px;background:var(--card);border:1px solid var(--border);
  box-shadow:var(--shadow);overflow:hidden;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  transition:transform .25s,border-color .25s}
.kpi:hover{transform:translateY(-2px);border-color:var(--border-strong)}
.kpi::after{content:"";position:absolute;left:16px;right:16px;top:0;height:1px;opacity:.6;
  background:linear-gradient(90deg,transparent,var(--k-accent),transparent)}
.kpi.ok{--k-accent:var(--ok)}.kpi.warn{--k-accent:var(--warn)}.kpi.bad{--k-accent:var(--bad)}
.kpi.blue{--k-accent:var(--accent-blue)}.kpi.violet{--k-accent:var(--accent-violet)}.kpi.cyan{--k-accent:var(--accent-cyan)}
.kpi-top{display:flex;align-items:center;gap:8px;margin-bottom:9px}
.kpi-ico{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;color:var(--k-accent);
  background:color-mix(in srgb,var(--k-accent) 15%,transparent)}
.kpi-ico svg{width:14px;height:14px}
.kpi-lab{font-size:12.5px;color:var(--muted);font-weight:650;letter-spacing:.03em;white-space:normal;overflow-wrap:anywhere;line-height:1.3}
.kpi-val{font-size:clamp(26px,2.1vw,30px);line-height:1;font-weight:750;letter-spacing:-.035em;font-variant-numeric:tabular-nums}
.kpi-val small{font-size:13px;font-weight:500;color:var(--faint);margin-left:2px;letter-spacing:0}
.kpi-sub{font-size:12px;color:var(--faint);margin-top:6px;white-space:normal;overflow-wrap:anywhere;line-height:1.35}
.kpi-meter{height:4px;border-radius:99px;background:var(--track);margin-top:10px;overflow:hidden}
.kpi-meter i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--k-accent),color-mix(in srgb,var(--k-accent) 55%,#fff));animation:grow 1s .15s cubic-bezier(.22,1,.36,1) both}
@keyframes grow{from{width:0}}

/* ---------- rings ---------- */
.ring{display:block}
.ring-fg{stroke-dashoffset:var(--off);animation:ringIn 1.4s cubic-bezier(.22,1,.36,1) both}
@keyframes ringIn{from{stroke-dashoffset:var(--c)}to{stroke-dashoffset:var(--off)}}

/* ---------- dimensions ---------- */
.dim-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.dim-tile{position:relative;padding:16px 12px 14px;border-radius:14px;background:var(--card-2);border:1px solid var(--border);
  text-align:center;transition:transform .25s,border-color .25s}
.dim-tile:hover{transform:translateY(-2px);border-color:var(--border-strong)}
.dim-ring{position:relative;width:88px;height:88px;margin:0 auto 10px}
.dim-ring .ring{width:100%;height:100%}
.dim-ring span{position:absolute;inset:0;display:grid;place-items:center;font-size:16px;font-weight:740;
  font-variant-numeric:tabular-nums;letter-spacing:-.02em}
.dim-name{font-size:13px;font-weight:620;color:var(--ink-2);min-height:30px;display:flex;align-items:center;justify-content:center;line-height:1.3}
.dim-counts{display:flex;justify-content:center;gap:8px;font-size:12px;margin-top:6px;flex-wrap:wrap;font-variant-numeric:tabular-nums}
.dim-counts .c-ok{color:var(--ok)}.dim-counts .c-warn{color:var(--warn)}.dim-counts .c-bad{color:var(--bad)}

/* ---------- trend + heat ---------- */
.duo{display:grid;grid-template-columns:minmax(0,1.48fr) minmax(0,1fr);gap:16px}
.chart-wrap{margin-top:2px}
.trend-svg{display:block;width:100%;height:auto;overflow:visible}
.trend-svg .ax{font-size:12px;fill:var(--faint);font-family:var(--mono)}
.legend{display:flex;gap:12px;font-size:12.5px;color:var(--muted);align-items:center;flex-wrap:wrap;padding-top:2px}
.heat{display:flex;gap:8px}
.heat-days{display:grid;grid-template-rows:repeat(7,1fr);gap:4px;width:30px;padding-top:22px;flex:0 0 auto}
.heat-days span{display:flex;align-items:center;justify-content:flex-end;font-size:11px;color:var(--faint);line-height:1}
.heat-body{flex:1;min-width:0}
.heat-months{display:grid;gap:4px;height:16px;margin-bottom:6px;font-size:11px;color:var(--faint);letter-spacing:.02em}
.heat-months span{white-space:nowrap;overflow:visible}
.heat-cols{display:grid;gap:4px}
.heat-col{display:flex;flex-direction:column;gap:4px;min-width:0}
.hc{display:block;width:100%;aspect-ratio:1;border-radius:4px;background:var(--h0);transition:transform .15s}
.heat-col .hc:hover{transform:scale(1.22)}
.lv0{background:var(--h0)}.lv1{background:var(--h1)}.lv2{background:var(--h2)}.lv3{background:var(--h3)}
.lv4{background:var(--h4);box-shadow:0 0 10px -1px var(--h4)}
.heat-foot{display:flex;align-items:center;gap:4px;margin-top:12px;font-size:12px;color:var(--faint)}
.heat-foot .hc{width:11px;height:11px;aspect-ratio:auto;flex:0 0 auto}
.heat-total{margin-left:auto;font-variant-numeric:tabular-nums}

/* ---------- checks table ---------- */
.table-wrap{overflow-x:auto;margin:0 -4px;padding:0 4px}
table{width:100%;border-collapse:collapse;font-size:13px}
thead th{text-align:left;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--faint);
  font-weight:720;padding:0 12px 10px;border-bottom:1px solid var(--border);white-space:nowrap}
tbody td{padding:11px 12px;border-bottom:1px solid var(--border);vertical-align:top}
tbody tr:last-child td{border-bottom:0}
tbody tr{transition:background .15s}
tbody tr:hover{background:var(--chip-bg)}
tbody tr.is-warn{background:color-mix(in srgb,var(--warn) 5%,transparent)}
tbody tr.is-fail{background:color-mix(in srgb,var(--bad) 6%,transparent)}
td.dim{color:var(--ink-2);font-weight:640;overflow-wrap:anywhere}
td.item{color:var(--ink-2);min-width:180px}
td.measured{font-family:var(--mono);font-size:12.5px;color:var(--muted);word-break:break-word;line-height:1.55}
.pill{display:inline-flex;align-items:center;padding:2px 9px;border-radius:99px;font-size:12px;font-weight:750;
  letter-spacing:.02em;white-space:nowrap}
.pill.pass,.pill.low,.pill.ok{background:color-mix(in srgb,var(--ok) 16%,transparent);color:var(--ok)}
.pill.warn,.pill.medium,.pill.mid{background:color-mix(in srgb,var(--warn) 16%,transparent);color:var(--warn)}
.pill.fail,.pill.high,.pill.bad{background:color-mix(in srgb,var(--bad) 17%,transparent);color:var(--bad)}

/* ---------- security / context ---------- */
.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:14px 0 4px}
.tile{padding:12px 13px;border-radius:12px;background:var(--card-2);border:1px solid var(--border);min-width:0}
.tile span{display:block;font-size:11px;color:var(--faint);letter-spacing:.04em;margin-bottom:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tile b{font-size:19px;font-weight:740;letter-spacing:-.02em;font-variant-numeric:tabular-nums;white-space:nowrap}
.ok-txt{color:var(--ok)}.mid-txt{color:var(--warn)}.bad-txt{color:var(--bad)}
.risk-scale{margin:0 0 12px}
.risk-track{display:flex;gap:6px;height:8px}
.risk-track i{flex:1;border-radius:99px;opacity:.16;transition:opacity .3s}
.risk-track i.low{background:var(--ok);color:var(--ok)}.risk-track i.mid{background:var(--warn);color:var(--warn)}.risk-track i.bad{background:var(--bad);color:var(--bad)}
.risk-track i.on{opacity:1;box-shadow:0 0 18px -3px currentColor}
.risk-labels{display:flex;justify-content:space-between;font-size:11px;color:var(--faint);margin-top:6px;letter-spacing:.05em;text-transform:uppercase}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.chip .v{font-family:var(--mono);font-size:12px;color:var(--ink-2)}
.flist{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-direction:column;gap:6px}
.flist li{display:flex;gap:8px;align-items:baseline;font-size:13px;padding:8px 10px;border-radius:10px;background:var(--card-2);border:1px solid var(--border);flex-wrap:wrap}
.flist .mono{font-family:var(--mono);font-size:12px;color:var(--muted);word-break:break-all}
.empty{display:flex;align-items:center;gap:12px;padding:13px 15px;border-radius:12px;border:1px dashed var(--border-strong);
  color:var(--muted);font-size:13px;margin-top:12px;background:var(--card-2)}
.empty .ico{width:22px;height:22px;color:var(--ok);flex:0 0 auto}
.empty b{display:block;color:var(--ink-2);font-size:13px;font-weight:650}
.empty small{display:block;font-size:12.5px;color:var(--faint);margin-top:2px}
.tool{display:inline-block;padding:5px 10px;border-radius:9px;background:var(--chip-bg);border:1px solid var(--chip-border);
  font-family:var(--mono);font-size:12px;color:var(--ink-2)}
.tool::before{content:"›";color:var(--accent);margin-right:5px;font-weight:750}
.subhead{font-size:12.5px;font-weight:680;letter-spacing:.06em;text-transform:uppercase;color:var(--faint);margin:16px 0 0}

/* ---------- advice ---------- */
.advice-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.advice-grid.single{grid-template-columns:1fr}
.advice{display:flex;gap:12px;padding:14px 16px;border-radius:13px;background:var(--card-2);border:1px solid var(--border);
  position:relative;overflow:hidden}
.advice::before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:linear-gradient(180deg,var(--accent-cyan),var(--accent-violet))}
.adv-n{font-family:var(--mono);font-size:12.5px;font-weight:750;color:var(--accent);padding-top:1px;flex:0 0 auto}
.advice p{margin:0;font-size:13px;color:var(--ink-2);line-height:1.55}

/* ---------- T0 clearing & settlement ---------- */
.t0-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:4px}
.t0-led{display:flex;flex-direction:column;gap:5px;padding:13px 14px 12px;border-radius:13px;background:var(--card-2);
  border:1px solid var(--border);position:relative;overflow:hidden;min-width:0;transition:transform .25s,border-color .25s}
.t0-led:hover{transform:translateY(-2px);border-color:var(--border-strong)}
.t0-led::before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--t-accent,var(--accent-cyan));opacity:.9}
.t0-led.pass{--t-accent:var(--ok)}.t0-led.warn{--t-accent:var(--warn)}.t0-led.fail{--t-accent:var(--bad)}
.t0-led-top{display:flex;align-items:center;justify-content:space-between;gap:8px}
.t0-led-name{font-size:13px;font-weight:680;color:var(--ink);letter-spacing:-.005em;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.t0-led-bank{font-size:11px;color:var(--faint);letter-spacing:.05em;text-transform:uppercase;line-height:1.35}
.t0-led-tie{font-size:12.5px;color:var(--muted);line-height:1.45;overflow-wrap:anywhere}
.t0-led-foot{display:flex;align-items:center;gap:8px;margin-top:1px;font-size:12px;color:var(--faint);font-family:var(--mono);min-width:0;overflow-wrap:anywhere}
.t0-flow{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:2px;font-size:12.5px;color:var(--muted);min-width:0}
.t0-flow b{font-family:var(--mono);font-size:13px;color:var(--ink-2);font-weight:640;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.t0-arrow{color:var(--accent);font-family:var(--mono);opacity:.8}
.t0-split{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:12px}
.t0-panel{padding:12px 14px;border-radius:12px;background:var(--card-2);border:1px solid var(--border);min-width:0}
.t0-panel h4{margin:0 0 7px;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--faint);font-weight:720}
.t0-kv{display:flex;justify-content:space-between;gap:10px;font-size:13px;color:var(--muted);padding:2.5px 0;min-width:0}
.t0-kv span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.t0-kv b{font-family:var(--mono);font-size:13px;color:var(--ink-2);font-weight:640;font-variant-numeric:tabular-nums;white-space:nowrap}
.t0-note{margin-top:10px;font-size:12.5px;color:var(--faint);line-height:1.5}
.t0-groups{display:grid;gap:7px}
.t0-grp{padding:8px 9px;border-radius:9px;background:var(--card);border:1px solid var(--border);min-width:0}
.t0-grp-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;min-width:0}
.t0-grp-name{font-size:13px;font-weight:680;color:var(--ink);min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.t0-grp-stat{font-size:11px;font-weight:520;color:var(--faint);letter-spacing:.03em;margin-left:6px}
.t0-slots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px}
.t0-slot{display:flex;align-items:center;justify-content:space-between;gap:4px;font-size:11px;color:var(--muted);
  padding:3px 6px;border-radius:6px;background:var(--card-2);border:1px solid var(--border);min-width:0}
.t0-slot span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.t0-slot b{font-family:var(--mono);font-size:11px;letter-spacing:.03em;flex:0 0 auto}
.t0-slot.pass b{color:var(--ok)}.t0-slot.warn b{color:var(--warn)}.t0-slot.fail b{color:var(--bad)}
.t0-sub{margin:9px 0 3px;font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--faint);font-weight:680}
@media (max-width:1020px){.t0-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:720px){.t0-grid,.t0-split{grid-template-columns:1fr}.t0-slots{grid-template-columns:repeat(2,minmax(0,1fr))}}

/* ---------- report controls (v3) ---------- */
.skip{position:absolute;left:12px;top:-56px;z-index:99;padding:8px 14px;border-radius:10px;background:var(--accent);color:var(--on-accent);font-size:13px;font-weight:650;transition:top .2s}
.skip:focus{top:10px}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.filters{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:-2px 0 12px}
.fbtn{display:inline-flex;align-items:center;gap:6px;padding:5px 11px;border-radius:99px;border:1px solid var(--chip-border);
  background:var(--chip-bg);color:var(--muted);font-size:13px;font-weight:620;cursor:pointer;transition:color .2s,background .2s,border-color .2s,transform .15s}
.fbtn:hover{color:var(--ink);border-color:var(--border-strong)}
.fbtn[aria-pressed="true"]{color:var(--ink);background:color-mix(in srgb,var(--accent) 16%,transparent);border-color:color-mix(in srgb,var(--accent) 48%,transparent)}
.fbtn b{font-family:var(--mono);font-size:12px;font-weight:650;opacity:.85;font-variant-numeric:tabular-nums}
.filter-info{margin-left:auto;font-size:12px;color:var(--faint);font-family:var(--mono);font-variant-numeric:tabular-nums}
.trend-svg .ref-lab{fill:var(--accent);opacity:.95}
.method{margin-top:16px;padding-top:12px;border-top:1px solid var(--border)}
.method summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:650;color:var(--muted)}
.method summary::-webkit-details-marker{display:none}
.method summary::before{content:"\25B8";color:var(--accent);display:inline-block;transition:transform .2s}
.method[open] summary::before{transform:rotate(90deg)}
.method ul{margin:10px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:5px}
.method li{font-size:13px;color:var(--muted);line-height:1.55}
.toast{position:fixed;left:50%;bottom:26px;z-index:80;transform:translate(-50%,14px);max-width:min(92vw,540px);padding:9px 16px;border-radius:99px;
  background:var(--ink);color:var(--bg);font-size:13px;text-align:center;opacity:0;pointer-events:none;
  transition:opacity .25s,transform .25s;box-shadow:0 12px 40px -12px rgba(0,0,0,.55)}
.toast.show{opacity:1;transform:translate(-50%,0)}
section[id],main[id]{scroll-margin-top:92px}
.dlg{border:1px solid var(--border-strong);border-radius:16px;padding:18px 20px;background:var(--bg);color:var(--ink);
  width:min(560px,92vw);box-shadow:0 40px 90px -30px rgba(0,0,0,.7);animation:pop .22s cubic-bezier(.22,1,.36,1) both}
.dlg::backdrop{background:rgba(2,6,14,.62)}
.dlg h3{margin:0 0 4px;font-size:14.5px;font-weight:700}
.dlg p{margin:0 0 10px;font-size:13px;color:var(--muted);line-height:1.55}
.dlg textarea{width:100%;min-height:216px;resize:vertical;font-family:var(--mono);font-size:13px;line-height:1.65;
  color:var(--ink);background:var(--card-2);border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.dlg-foot{display:flex;justify-content:flex-end;gap:8px;margin-top:10px}
.btn{padding:7px 14px;border-radius:10px;border:1px solid var(--border-strong);background:var(--chip-bg);color:var(--ink-2);
  font-size:13px;font-weight:620;cursor:pointer;transition:border-color .2s,color .2s,transform .15s}
.btn:hover{color:var(--ink);border-color:var(--accent)}

/* ---------- footer ---------- */
.foot{position:relative;z-index:1;text-align:center;padding:22px 20px 40px;color:var(--faint);font-size:12px;letter-spacing:.03em}
.foot .sep{margin:0 8px;opacity:.5}

/* ---------- v3.2: anti-break hardening, conclusion, export, glossary ---------- */
.hero-grid>*,.duo>*,.kpi-grid>*,.dim-grid>*,.tiles>*,.t0-grid>*,.t0-split>*,.t0-slots>*,.advice-grid>*,.kpi-top>*,.card-head>*,.flist li>*,.stack-legend>*,.dim-counts>*{min-width:0}
.card,.kpi,.dim-tile,.tile,.t0-led,.t0-panel,.t0-grp,.t0-slot,.advice,.flist li{overflow-wrap:anywhere}
.kpi-val,.gauge-center b,.dim-ring span,.tile b,.t0-kv b,.chip .v,.filter-info,.heat-total,.dim-counts,.kpi-sub,.kpi-lab,.kpi-basis,.t0-led-foot,.t0-flow b{font-variant-numeric:tabular-nums}
.mono-path,td.item,td.measured,.flist .mono,.t0-led-foot,.t0-flow b,.chip .v{overflow-wrap:anywhere;word-break:break-word}
table{table-layout:fixed}
thead th:nth-child(1){width:96px}
thead th:nth-child(2){width:132px}
thead th:nth-child(3){width:24%}
th,td{overflow-wrap:anywhere}
td.item{min-width:0}
.conclusion{display:flex;gap:12px;align-items:flex-start;padding:12px 16px;margin:0 0 16px;border-radius:14px;
  background:var(--card);border:1px solid var(--border-strong);box-shadow:var(--shadow);font-size:14px;line-height:1.55;
  color:var(--ink-2);animation:fadeIn .45s ease both}
.conclusion .c-ico{flex:0 0 auto;width:22px;height:22px;color:var(--accent);margin-top:2px}
.conclusion .c-body{min-width:0}
.conclusion b{color:var(--ink);font-weight:730;font-variant-numeric:tabular-nums}
.conclusion .c-lab{display:block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--faint);font-weight:720;margin-bottom:2px}
.kpi-basis{font-size:11px;color:var(--faint);margin-top:4px;white-space:normal;overflow-wrap:anywhere;line-height:1.35;letter-spacing:.01em}
.mk{display:inline-block;width:8px;height:8px;margin-right:5px;vertical-align:middle;background:var(--muted)}
.mk.ok{border-radius:50%;background:var(--ok)}
.mk.warn{background:var(--warn);border-radius:1px;transform:rotate(45deg)}
.mk.bad{background:var(--bad);border-radius:0;clip-path:polygon(50% 0,100% 100%,0 100%)}
.refbtn{padding:3px 10px;font-size:12px}
.hide-ref .ref,.hide-ref .ref-lab{display:none}
.trend-svg:focus-visible{outline:2px solid var(--accent);outline-offset:4px;border-radius:8px}
.trend-readout{margin-top:6px;font-size:12px;color:var(--muted);min-height:18px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.chart-tip{position:fixed;z-index:70;pointer-events:none;max-width:min(320px,86vw);padding:6px 10px;border-radius:9px;
  border:1px solid var(--border-strong);background:var(--bg);color:var(--ink);font-size:12px;line-height:1.45;
  box-shadow:0 12px 30px -12px rgba(0,0,0,.5);opacity:0;transition:opacity .12s}
.chart-tip.show{opacity:1}
.search{display:inline-flex;align-items:center;gap:6px;margin-left:8px;max-width:100%}
.search input{font:inherit;font-size:13px;color:var(--ink);background:var(--chip-bg);border:1px solid var(--chip-border);
  border-radius:99px;padding:5px 12px;min-width:170px;max-width:100%}
.search input::placeholder{color:var(--faint)}
th[data-sort]{cursor:pointer;user-select:none}
th[data-sort]:hover{color:var(--ink-2)}
th[data-sort] .sarr{opacity:.5;margin-left:4px;font-family:var(--mono);font-size:11px}
th[aria-sort="ascending"],th[aria-sort="descending"]{color:var(--ink-2)}
th[aria-sort="ascending"] .sarr,th[aria-sort="descending"] .sarr{opacity:1;color:var(--accent)}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.glossary-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 18px;margin:10px 0 0;padding:0;list-style:none}
.glossary-list li{font-size:13px;color:var(--muted);line-height:1.5}
.glossary-list b{color:var(--ink-2);font-weight:650}
.runs-table{width:100%;border-collapse:collapse;margin-top:8px;font-size:13px}
.runs-table thead th{width:auto;font-size:12px;font-weight:650;color:var(--faint);text-align:left;padding:6px 8px;border-bottom:1px solid var(--border);white-space:nowrap}
.runs-table td{padding:6px 8px;border-bottom:1px solid var(--border);color:var(--ink-2);white-space:nowrap}
.runs-table tbody tr:last-child td{border-bottom:0}
.runs-table th.num,.runs-table td.num{text-align:right;font-variant-numeric:tabular-nums}
.runs-table td.mono{font-family:var(--mono);font-size:12px;color:var(--muted)}
.runs-table td.ok-t{color:var(--ok)}
.runs-table td.warn-t{color:var(--warn)}
.runs-table td.bad-t{color:var(--bad)}
.runs-foot{margin-top:6px;font-size:12px;color:var(--faint);line-height:1.5}

/* ---------- responsive ---------- */
@media (max-width:1280px){
  .topbar-in{flex-wrap:wrap;row-gap:2px}
  .nav{order:5;flex:1 0 100%;margin:0;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;padding-bottom:1px}
  .nav::-webkit-scrollbar{display:none}
  .nav a{flex:0 0 auto}
}
@media (max-width:1180px){.dim-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:1020px){
  .hero-grid,.duo{grid-template-columns:1fr}
  .wrap{padding:22px 18px 16px}
  .topbar-in{padding:10px 18px}
}
@media (max-width:720px){
  .kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .dim-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .tiles{grid-template-columns:repeat(2,minmax(0,1fr))}
  .advice-grid{grid-template-columns:1fr}
  .hero-body{flex-direction:column;align-items:flex-start;gap:18px}
  .gauge{width:158px;height:158px;margin:0 auto}
  .gauge-center b{font-size:44px}
  .live span{display:none}
  .page-head{align-items:flex-start}
  .filter-info{flex-basis:100%;margin-left:0}
  .brand-txt span{display:none}
  .top-right{flex-wrap:wrap;justify-content:flex-end}
}
@media (max-width:520px){
  .wrap{padding:16px 12px 14px}
  .topbar-in{padding:9px 12px}
  .card{padding:16px 14px}
  .kpi-grid,.dim-grid,.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}
  .chart-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:4px}
  .trend-svg{min-width:520px}
  .heat{overflow-x:auto;padding-bottom:4px}
  .heat-body{min-width:320px}
  .glossary-list{grid-template-columns:1fr}
  .top-right .chip.live,.top-right .chip.mono{display:none}
  .search{margin-left:0;flex:1 0 100%}
  .search input{width:100%}
  .filter-info{font-size:11px}
  th,td{padding-left:7px;padding-right:7px}
  thead th:nth-child(1){width:78px}
  thead th:nth-child(2){width:104px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media print{
  body{background:#fff}
  body::before,body::after{display:none}
  .skip,.toast,.dlg,.filters,.filter-info,.chart-tip,.trend-readout,.top-right .icon-btn{display:none!important}
  .topbar{position:static;backdrop-filter:none;-webkit-backdrop-filter:none}
  .card,.kpi{box-shadow:none;break-inside:avoid;backdrop-filter:none;-webkit-backdrop-filter:none}
  .card-head{break-after:avoid}
  .method{border-top-color:#c9d2de}
  .method summary::before{display:none}
}
"""

THEME_BOOT_JS = (
    "(function(){try{var t=localStorage.getItem('t0-insight-theme');"
    "if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();"
)

THEME_JS = r"""
(function(){
  var root=document.documentElement, btn=document.getElementById('themeBtn');
  if(!btn) return;
  function sync(){
    var light=root.getAttribute('data-theme')==='light';
    btn.setAttribute('aria-pressed', light?'true':'false');
    btn.title = light ? (btn.dataset.titleLight||'Switch to dark') : (btn.dataset.titleDark||'Switch to light');
    btn.setAttribute('aria-label', btn.title);
  }
  sync();
  btn.addEventListener('click', function(){
    var next = root.getAttribute('data-theme')==='light' ? 'dark' : 'light';
    root.setAttribute('data-theme', next);
    try{ localStorage.setItem('t0-insight-theme', next); }catch(e){}
    sync();
  });
})();
"""

REPORT_JS = r"""
(function(){
  var main=document.getElementById('main');
  var bodyRows=[].slice.call(document.querySelectorAll('#checksBody tr[data-st]'));
  var bar=document.getElementById('filterBar');
  var info=document.getElementById('checksCount');
  var emptyRow=document.getElementById('checksEmpty');
  var btns=bar?[].slice.call(bar.querySelectorAll('button[data-filter]')):[];
  var search=document.getElementById('checksSearch');
  var curFilter='all', curQuery='', savedFilter=null, savedQuery='';

  function apply(f){
    if(typeof f==='string'){ curFilter=f; }
    var q=(curQuery||'').trim().toLowerCase();
    var shown=0;
    bodyRows.forEach(function(r){
      var st=r.getAttribute('data-st');
      var ok=(curFilter==='all') || (curFilter==='issue' ? (st==='warn'||st==='fail') : st===curFilter);
      if(ok && q){ ok=(r.textContent||'').toLowerCase().indexOf(q)!==-1; }
      if(ok){ r.removeAttribute('hidden'); shown++; } else { r.setAttribute('hidden',''); }
    });
    btns.forEach(function(b){
      b.setAttribute('aria-pressed', b.getAttribute('data-filter')===curFilter ? 'true':'false');
    });
    if(emptyRow) emptyRow.hidden = shown!==0;
    if(info && info.getAttribute('data-tpl')){
      info.textContent = info.getAttribute('data-tpl')
        .replace('{shown}', String(shown)).replace('{total}', String(bodyRows.length));
    }
  }
  if(bar && bodyRows.length){
    bar.addEventListener('click', function(e){
      var t=e.target && e.target.closest ? e.target.closest('button[data-filter]') : null;
      if(t) apply(t.getAttribute('data-filter'));
    });
  }
  if(search && bodyRows.length){
    search.addEventListener('input', function(){ curQuery=search.value || ''; apply(); });
  }

  /* v3.2: sortable check registry (mouse + keyboard) */
  var checksTable=document.getElementById('checksTable');
  var checksBody=document.getElementById('checksBody');
  if(checksTable && checksBody && bodyRows.length){
    var ths=[].slice.call(checksTable.querySelectorAll('thead th[data-sort]'));
    var sortKey=null, sortDir=1;
    var sortRows=function(th){
      var key=th.getAttribute('data-sort');
      var idx=ths.indexOf(th);
      if(sortKey===key){ sortDir=-sortDir; } else { sortKey=key; sortDir=1; }
      ths.forEach(function(t){
        t.setAttribute('aria-sort','none');
        var a=t.querySelector('.sarr'); if(a) a.textContent='\u2195';
      });
      th.setAttribute('aria-sort', sortDir===1?'ascending':'descending');
      var arr=th.querySelector('.sarr'); if(arr) arr.textContent=sortDir===1?'\u2191':'\u2193';
      var rows=bodyRows.slice();
      var ord={fail:0,warn:1,pass:2};
      rows.sort(function(x,y){
        if(key==='status'){
          return ((ord[x.getAttribute('data-st')]||9)-(ord[y.getAttribute('data-st')]||9))*sortDir;
        }
        var ax=(x.cells[idx]?x.cells[idx].textContent:'').trim();
        var bx=(y.cells[idx]?y.cells[idx].textContent:'').trim();
        var nx=parseFloat(ax.replace(/[^0-9.\-]/g,'')), ny=parseFloat(bx.replace(/[^0-9.\-]/g,''));
        if(!isNaN(nx) && !isNaN(ny) && /^[0-9]/.test(ax) && /^[0-9]/.test(bx)){ return (nx-ny)*sortDir; }
        return ax.localeCompare(bx, (main && main.getAttribute('data-locale')==='en') ? 'en' : 'zh')*sortDir;
      });
      rows.forEach(function(r){ checksBody.appendChild(r); });
      if(emptyRow) checksBody.appendChild(emptyRow);
    };
    ths.forEach(function(th){
      th.addEventListener('click', function(){ sortRows(th); });
      th.addEventListener('keydown', function(e){
        if(e.key==='Enter' || e.key===' '){ e.preventDefault(); sortRows(th); }
      });
    });
  }

  var toast=document.getElementById('toast'), toastTimer=null;
  function showToast(msg){
    if(!toast) return;
    toast.textContent=msg; toast.classList.add('show');
    if(toastTimer) clearTimeout(toastTimer);
    toastTimer=setTimeout(function(){ toast.classList.remove('show'); }, 2800);
  }
  function legacyCopy(text){
    try{
      var tmp=document.createElement('textarea');
      tmp.value=text; tmp.setAttribute('readonly','');
      tmp.style.position='fixed'; tmp.style.top='-1000px'; tmp.style.opacity='0';
      document.body.appendChild(tmp); tmp.select();
      var done=document.execCommand('copy');
      document.body.removeChild(tmp);
      return !!done;
    }catch(e){ return false; }
  }

  var copyBtn=document.getElementById('copyBtn');
  var dlg=document.getElementById('summaryDialog');
  var ta=document.getElementById('summaryText');
  var srcEl=document.getElementById('reportSummary');
  var summary='';
  try{ summary=srcEl ? JSON.parse(srcEl.textContent) : ''; }catch(e){ summary=''; }
  function openDlg(){
    if(!dlg || !ta) return;
    ta.value=summary;
    if(dlg.showModal){ try{ dlg.showModal(); }catch(e){} }
    try{ ta.focus(); ta.select(); }catch(e){}
  }
  if(copyBtn && summary){
    copyBtn.addEventListener('click', function(){
      var ok=function(){ showToast(copyBtn.getAttribute('data-ok')||''); };
      var fail=function(){ showToast(copyBtn.getAttribute('data-manual')||''); openDlg(); };
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(summary).then(ok, fail);
      }else{
        if(legacyCopy(summary)){ ok(); }else{ fail(); }
      }
    });
  }

  /* v3.2: copy machine-readable aggregate JSON */
  var jsonBtn=document.getElementById('copyJsonBtn');
  var payloadEl=document.getElementById('reportPayload');
  if(jsonBtn && payloadEl){
    jsonBtn.addEventListener('click', function(){
      var txt=payloadEl.textContent || '';
      var ok=function(){ showToast(jsonBtn.getAttribute('data-ok')||''); };
      var fail=function(){ showToast(jsonBtn.getAttribute('data-manual')||''); };
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(txt).then(ok, function(){ if(legacyCopy(txt)){ ok(); }else{ fail(); } });
      }else{
        if(legacyCopy(txt)){ ok(); }else{ fail(); }
      }
    });
  }

  /* v3.2: download the full offline report as one self-contained HTML file */
  var dlBtn=document.getElementById('downloadBtn');
  if(dlBtn){
    dlBtn.addEventListener('click', function(){
      try{
        var htmlStr='<!DOCTYPE html>\n'+document.documentElement.outerHTML;
        var blob=new Blob([htmlStr], {type:'text/html;charset=utf-8'});
        var url=URL.createObjectURL(blob);
        var a=document.createElement('a');
        var rid=(main && main.getAttribute('data-report-id')) || 'report';
        var loc=(main && main.getAttribute('data-locale')) || 'zh';
        a.href=url; a.download='T0-insight_'+rid+'_'+loc+'.html';
        document.body.appendChild(a); a.click(); document.body.removeChild(a);
        setTimeout(function(){ try{ URL.revokeObjectURL(url); }catch(e){} }, 1500);
        showToast(dlBtn.getAttribute('data-ok')||'');
      }catch(e){
        showToast(dlBtn.getAttribute('data-fail')||'');
      }
    });
  }

  var printBtn=document.getElementById('printBtn');
  if(printBtn){ printBtn.addEventListener('click', function(){ window.print(); }); }

  /* v3.2: shared chart tooltip (trend points + heat-map cells) */
  var tip=document.getElementById('chartTip');
  var readout=document.getElementById('trendReadout');
  function showTip(txt, x, y){
    if(!tip || !txt) return;
    tip.textContent=txt; tip.classList.add('show');
    var pad=10, w=tip.offsetWidth, h=tip.offsetHeight;
    var vw=window.innerWidth || 1024, vh=window.innerHeight || 768;
    var left=Math.min(Math.max(pad, x - w/2), Math.max(pad, vw - w - pad));
    var top=y - h - 14; if(top < pad){ top=Math.min(vh - h - pad, y + 16); }
    tip.style.left=left+'px'; tip.style.top=top+'px';
  }
  function hideTip(){ if(tip) tip.classList.remove('show'); }
  if(tip){
    document.addEventListener('pointerover', function(e){
      var t=e.target && e.target.closest ? e.target.closest('[data-tip]') : null;
      if(t){ showTip(t.getAttribute('data-tip'), e.clientX, e.clientY); }
    });
    document.addEventListener('pointermove', function(e){
      if(!tip.classList.contains('show')) return;
      var t=e.target && e.target.closest ? e.target.closest('[data-tip]') : null;
      if(t){ showTip(t.getAttribute('data-tip'), e.clientX, e.clientY); } else { hideTip(); }
    });
    document.addEventListener('pointerout', function(e){
      var t=e.target && e.target.closest ? e.target.closest('[data-tip]') : null;
      if(t && !(e.relatedTarget && t.contains && t.contains(e.relatedTarget))){ hideTip(); }
    });
  }

  /* v3.2: reference-line toggle + keyboard readout on the trend chart */
  var refBtn=document.getElementById('refBtn');
  var tsvg=document.querySelector('svg.trend-svg[data-trend]');
  if(refBtn && tsvg){
    refBtn.addEventListener('click', function(){
      var on=refBtn.getAttribute('aria-pressed')==='true';
      refBtn.setAttribute('aria-pressed', on ? 'false' : 'true');
      if(on){ tsvg.classList.add('hide-ref'); } else { tsvg.classList.remove('hide-ref'); }
    });
  }
  if(tsvg){
    var pts=[].slice.call(tsvg.querySelectorAll('[data-tip]'));
    var ti=-1;
    var defaultReadout=(readout && readout.getAttribute('data-default')) || '';
    var setActive=function(i){
      if(!pts.length) return;
      ti=(i + pts.length) % pts.length;
      var p=pts[ti];
      var txt=p.getAttribute('data-tip') || '';
      var r=p.getBoundingClientRect();
      showTip(txt, r.left + r.width/2, r.top);
      if(readout) readout.textContent=txt;
    };
    tsvg.addEventListener('keydown', function(e){
      if(e.key==='ArrowRight' || e.key==='ArrowDown'){ e.preventDefault(); setActive(ti+1); }
      else if(e.key==='ArrowLeft' || e.key==='ArrowUp'){ e.preventDefault(); setActive(ti-1); }
      else if(e.key==='Home'){ e.preventDefault(); setActive(0); }
      else if(e.key==='End'){ e.preventDefault(); setActive(pts.length-1); }
      else if(e.key==='Escape'){ hideTip(); if(readout) readout.textContent=defaultReadout; ti=-1; }
    });
    tsvg.addEventListener('blur', function(){
      hideTip();
      if(readout) readout.textContent=defaultReadout;
      ti=-1;
    });
  }

  window.addEventListener('beforeprint', function(){
    savedFilter=curFilter;
    savedQuery=curQuery;
    [].slice.call(document.querySelectorAll('details')).forEach(function(d){
      if(!d.open){ d.setAttribute('data-was-closed','1'); d.open=true; }
    });
    if(curQuery){ curQuery=''; if(search) search.value=''; }
    if(bar && bodyRows.length && curFilter!=='all'){ apply('all'); } else if(bodyRows.length){ apply(); }
  });
  window.addEventListener('afterprint', function(){
    [].slice.call(document.querySelectorAll('details[data-was-closed]')).forEach(function(d){
      d.open=false; d.removeAttribute('data-was-closed');
    });
    if(savedQuery){ curQuery=savedQuery; if(search) search.value=savedQuery; }
    if(savedFilter && savedFilter!=='all'){ apply(savedFilter); } else if(bodyRows.length){ apply(); }
    savedFilter=null; savedQuery='';
  });
})();
"""


def render(d, locale):
    zh = locale != "en"
    L = {
        "brand_sub": "PANORAMIC INSIGHT BOARD",
        "nav_overview": "总览" if zh else "Overview",
        "nav_dims": "六维" if zh else "Dimensions",
        "nav_trend": "趋势" if zh else "Trend",
        "nav_checks": "核对" if zh else "Checks",
        "nav_security": "安全" if zh else "Security",
        "nav_t0": "T0清结" if zh else "T0 Clear/Settle",
        "nav_actions": "行动" if zh else "Actions",
        "offline": "离线运行 · 零遥测" if zh else "Offline · zero telemetry",
        "theme_to_light": "切换到浅色主题" if zh else "Switch to light theme",
        "theme_to_dark": "切换到深色主题" if zh else "Switch to dark theme",
        "skip": "跳到主内容" if zh else "Skip to main content",
        "report_id": "报告 ID" if zh else "Report ID",
        "copy_summary": "复制脱敏摘要" if zh else "Copy redacted summary",
        "print_btn": "打印 / 导出 PDF" if zh else "Print / save as PDF",
        "copy_ok": "已复制脱敏摘要（不含实体、金额、路径）" if zh else "Redacted summary copied (no entities, amounts or paths)",
        "copy_manual": "无法自动复制：已打开摘要框，请全选复制" if zh else "Auto-copy unavailable — summary opened, please select and copy",
        "dlg_title": "脱敏摘要（可分享）" if zh else "Redacted summary (shareable)",
        "dlg_hint": ("只含汇总指标，不含实体名称、金额、文件路径或检查项明细。" if zh else
                     "Aggregate metrics only — no entity names, amounts, file paths or check details."),
        "dlg_close": "关闭" if zh else "Close",
        "filters_lab": "按状态筛选检查项" if zh else "Filter checks by status",
        "f_all": "全部" if zh else "All",
        "f_issue": "仅异常" if zh else "Issues only",
        "f_pass": "通过" if zh else "Pass",
        "f_warn": "提示" if zh else "Warn",
        "f_fail": "不符" if zh else "Fail",
        "f_info": "显示 {shown} / {total} 项" if zh else "Showing {shown} / {total} rows",
        "trend_ref": "满配 {n}" if zh else "Full suite {n}",
        "method": "口径与评分说明" if zh else "Methodology & scoring",
        "glossary": "术语表" if zh else "Glossary",
        "conclusion_lab": "一句话结论" if zh else "Bottom line",
        "search_lab": "搜索检查项" if zh else "Search checks",
        "search_ph": "搜索检查项 / 实测值…" if zh else "Search checks / measured…",
        "copy_json": "复制 JSON（汇总指标）" if zh else "Copy JSON (aggregate)",
        "copy_json_ok": "已复制机器可读 JSON（仅汇总指标）" if zh else "Machine-readable JSON copied (aggregate only)",
        "copy_json_manual": "无法自动复制 JSON" if zh else "Auto-copy unavailable for JSON",
        "download_btn": "下载完整报告（HTML）" if zh else "Download full report (HTML)",
        "download_ok": "已生成离线报告文件" if zh else "Offline report file saved",
        "download_fail": "当前环境不支持下载，请用打印 / 导出 PDF" if zh else "Download unsupported here — use Print / save as PDF",
        "aux_toggle": "满配参考线" if zh else "Full-suite line",
        "chart_hint": "悬停或聚焦图表后按 ← → 逐点读数" if zh else "Hover the chart, or focus it and press ← → to read points",
        "runs_title": "运行明细（最近 {n} 次）" if zh else "Run details (last {n} runs)",
        "runs_seq": "#",
        "runs_time": "时间" if zh else "Time",
        "runs_risk": "风险" if zh else "Risk",
        "runs_elapsed": "耗时 (s)" if zh else "Elapsed (s)",
        "runs_note": ("与上方趋势图同一批审计事件；风险为当次安全体检等级，— 表示旧事件未记录。" if zh
                      else "Same audit events as the trend chart above; risk is that run's security tier, — means the older event did not record it."),
        "f_empty": "当前筛选或搜索下没有记录" if zh else "No rows match the current filter or search",
        "glossary_items": ([
            ("T0结清，T0结算，T0数据六维互证数据洞察", "账号连接、实体索引、资产实物、清单报表、口径分层、内容权属六个维度的相互印证"),
            ("六维 · ① 账号连接", "凭证、身份与余额快照可读且一致"),
            ("六维 · ② 实体索引", "业务对象/实体主键唯一，与清单逐条对上"),
            ("六维 · ③ 资产实物", "同步目录与资产清单一致，文件头与大小对得上"),
            ("六维 · ④ 清单报表", "索引、凭证清单、去重表头与规则勾稽"),
            ("六维 · ⑤ 口径分层", "A 核心 / B 清算批次 / B3 银行回单 / C 手工凭证 / D 外部匹配，按行业可重定义"),
            ("六维 · ⑥ 内容权属", "权属与合规证据摘要、路径唯一性"),
            ("PASS / WARN / FAIL", "通过 / 非阻断提示 / 阻断不符；缺证据只记提示，不判通过"),
            ("综合健康分", "通过占比 45% + 审计链 15% + 安全风险 20% + 证据覆盖 20%"),
            ("证据覆盖", "证据目录中已就绪的证据来源占比"),
            ("审计链", "逐条哈希串联的审计事件，任一条被改动即校验异常"),
            ("满配", "当前口径下的检查项总数，趋势图中的参考线"),
            ("T0清 / T0结", "按事件号幂等清分、重复拦截与冲正；当日结算勾稽与哈希链凭证（本地留痕，不移动资金）"),
            ("T0 清分批次 / 凭证链", "清分批次号（如 T0C-…）与逐笔调用凭证据，用于复核当日结算"),
            ("安全风险等级", "LOW / MEDIUM / HIGH，按工作区疑似敏感发现分级；仅为本地静态与文本扫描"),
            ("脱敏摘要", "仅含汇总指标的分享文本，不含实体、金额、文件路径或检查项明细"),
            ("报告 ID", "报告输入的 SHA-256 指纹前 12 位，用于对齐同一份报告"),
        ] if zh else [
            ("T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified", "Mutual verification across account linkage, entity index, asset integrity, inventory & reports, scope layers and content ownership"),
            ("Dimension 1 · Connection", "Credentials, identity and balance snapshot readable and consistent"),
            ("Dimension 2 · Entity Index", "Unique entity keys, cross-checked line by line against the inventory"),
            ("Dimension 3 · Asset Integrity", "Sync directory matches the asset inventory: magic headers and byte sizes tie out"),
            ("Dimension 4 · Reports", "Index, voucher inventory, duplicate headers and rule tie-outs"),
            ("Dimension 5 · Scope Layers", "A core / B clearing batch / B3 bank receipt / C manual voucher / D external match — redefinable per industry"),
            ("Dimension 6 · Ownership", "Ownership & compliance evidence digest and path uniqueness"),
            ("PASS / WARN / FAIL", "Passed / non-blocking note / blocking variance; missing evidence only warns, never passes"),
            ("Composite health score", "Pass share 45% + audit chain 15% + security risk 20% + evidence coverage 20%"),
            ("Evidence coverage", "Share of evidence sources ready in the evidence directory"),
            ("Audit chain", "Hash-chained audit events; any edited event fails verification"),
            ("Full suite", "Total checks under the current profile, drawn as the trend reference line"),
            ("T0 Clear / T0 Settle", "Idempotent clearing by event id, duplicate blocking and reversals; same-day settlement tie-out with hash-chained vouchers (local evidence only, no funds move)"),
            ("T0 clearing batch / voucher chain", "Batch id (e.g. T0C-…) and per-call voucher evidence used to re-check the day's settlement"),
            ("Security risk tier", "LOW / MEDIUM / HIGH from suspected sensitive findings in the workspace; local static and text scan only"),
            ("Redacted summary", "Shareable text with aggregate metrics only — no entities, amounts, paths or check details"),
            ("Report ID", "First 12 hex chars of the SHA-256 fingerprint of report inputs, to align the same report"),
        ]),
        "title": "全景洞察 · 一屏看懂T0结清，T0结算，T0数据六维互证数据洞察" if zh else "Panoramic insight, one screen",
        "lede": ("六维互证 × 证据门控 × 哈希链审计 × 安全体检，全部离线融合为一张洞察看板。"
                 if zh else
                 "Six-way reconciliation × evidence gates × hash-chained audit × security audit, fused offline into one insight board."),
        "overview": "综合健康分" if zh else "Composite health score",
        "gauge_of": "满分 100" if zh else "out of 100",
        "evidence": "证据覆盖" if zh else "Evidence coverage",
        "risk": "安全风险" if zh else "Security risk",
        "chain": "审计链" if zh else "Audit chain",
        "pass": "通过" if zh else "Pass",
        "warn": "提示" if zh else "Warn",
        "fail": "不符" if zh else "Fail",
        "kpi_pass_sub": "项检查通过" if zh else "checks passed",
        "kpi_warn_sub": "项非阻断提示" if zh else "non-blocking notes",
        "kpi_fail_sub": "项阻断不符" if zh else "blocking variances",
        "kpi_ev_sub": "项证据来源已就绪" if zh else "evidence sources ready",
        "kpi_risk_sub": "处发现 · 扫描 {files} 个文件" if zh else "{files} files scanned for findings",
        "chain_ok": "校验通过" if zh else "verified",
        "chain_bad": "校验异常" if zh else "broken",
        "chain_na": "暂无记录" if zh else "no events",
        "dims": "六维互证" if zh else "Six dimensions",
        "pass_rate": "通过率" if zh else "pass rate",
        "dims_note": "圆环 = 该维 PASS 占比" if zh else "ring = PASS share per dimension",
        "trend": "通过趋势（最近 30 次）" if zh else "Verdict trend (last 30 runs)",
        "trend_empty": "暂无审计事件 · 先运行一次T0结清，T0结算，T0数据六维互证数据洞察对账" if zh else "No audit events yet — run a six-way check first",
        "trend_empty_sub": "运行 six_check 后这里会出现逐次趋势曲线" if zh else "Run six_check and the per-run curve will appear here",
        "activity": "活动热力图（近 26 周）" if zh else "Activity heat-map (last 26 weeks)",
        "events_unit": "次" if zh else "events",
        "heat_less": "少" if zh else "Less",
        "heat_more": "多" if zh else "More",
        "heat_total": "共 {n} 次审计事件" if zh else "{n} audit events total",
        "checks": "逐项核对" if zh else "Check registry",
        "checks_badge": "{f} fail · {w} warn" if zh else "{f} fail · {w} warn",
        "th_status": "状态" if zh else "Status",
        "th_dim": "维度" if zh else "Dimension",
        "th_item": "检查项" if zh else "Check",
        "th_measured": "实测值" if zh else "Measured",
        "security": "安全与数据泄露体检" if zh else "Security & data-leak audit",
        "risk_low": "低风险" if zh else "Low",
        "risk_med": "中风险" if zh else "Medium",
        "risk_high": "高风险" if zh else "High",
        "src": "源码与工作区扫描" if zh else "Source & workspace scan",
        "findings": "疑似敏感发现" if zh else "Suspected findings",
        "files_scanned": "扫描文件" if zh else "Files scanned",
        "bytes_scanned": "扫描字节" if zh else "Bytes scanned",
        "source_files": "源码文件" if zh else "Source files",
        "src_ok": "源码体检" if zh else "Source audit",
        "network": "网络导入" if zh else "Network imports",
        "dynamic": "动态调用" if zh else "Dynamic calls",
        "subprocess": "子进程" if zh else "Subprocess",
        "outside": "白名单外" if zh else "Outside allow-list",
        "secret_lit": "凭据字面量" if zh else "Credential literals",
        "sensitive_files": "敏感文件" if zh else "Sensitive files",
        "no_findings": "未发现疑似敏感信息" if zh else "No suspected sensitive findings",
        "no_findings_sub": "本地静态与文本扫描清单，非渗透测试、不构成合规认证" if zh else "Local static & text-scan checklist; not a penetration test or compliance certification",
        "ctx": "上下文与工作区足迹" if zh else "Context & workspace footprint",
        "ctx_artifacts": "上下文产物" if zh else "Context artifacts",
        "ctx_bytes": "上下文字节" if zh else "Context bytes",
        "ctx_history": "历史记录" if zh else "History records",
        "ctx_fold": "折叠缓存字节" if zh else "Fold store bytes",
        "ctx_none": "暂无上下文数据" if zh else "No context data yet",
        "ctx_none_sub": "运行上下文折叠或账本工具后会在这里汇总" if zh else "Run the context fold or ledger tools and totals will appear here",
        "tools": "可用能力 · MCP 工具" if zh else "Capabilities · MCP tools",
        "t0_title": "T0清结 · 六本数据洞察账本" if zh else "T0 clear/settle · six data-insight ledgers",
        "t0_clear": "T0清" if zh else "T0 Clear",
        "t0_batch": "清分批次" if zh else "Clearing batch",
        "t0_settle_lab": "T0结" if zh else "T0 Settle",
        "t0_unsettled": "未结" if zh else "Unsettled",
        "t0_other": "其他数据六本账相符 · 四组六本账（内外账）" if zh else "Other six-ledger tie-out · four six-ledger groups (internal vs external)",
        "t0_other_none": "未声明其他数据账本（t0_ledgers.json）" if zh else "No other ledgers declared (t0_ledgers.json)",
        "t0_pairs": "其他对账规则" if zh else "Other pair rules",
        "t0_bound": "组内规则 {n} 条随组卡片展示" if zh else "{n} group-bound rules are shown in the group cards",
        "t0_group_line": "其他四组六本账（槽位）" if zh else "Four six-ledger groups (slots)",
        "t0_more": "清分与结算摘要" if zh else "Clearing & settlement summary",
        "t0_rows": "账行" if zh else "rows",
        "t0_rows_in": "输入行 → 入账一次" if zh else "Input rows → applied once",
        "t0_dupes": "幂等重复已拦截" if zh else "Idempotent duplicates blocked",
        "t0_reversals": "当日冲正笔数" if zh else "Same-day reversals",
        "t0_settled": "已结 / 清分净额" if zh else "Settled / cleared net",
        "t0_vouchers": "凭证 · 哈希链" if zh else "Vouchers · hash chain",
        "t0_note": ("命名：大模型 / Token 统计口径（Token 消耗账 · Token 清分账 · 费用结算账 · 配额头寸账 · 调用凭证账 · 未归属差异账）+ 四组六本账（Token 构成 / 耗时 / 调用 / 费用）；银行「日清月结」→ T0清（幂等清分）· T0结（当日结算 + 凭证链）· 其他数据账本相符；本地留痕，不移动资金。"
                    if zh else
                    "Naming: LLM / Token statistics vocabulary (Token Consumption · Token Breakdown · Cost Settlement · Quota Position · Call Voucher · Unattributed Variance ledger) + four six-ledger groups (Token mix / Latency / Invocation / Cost); bank doctrine \u201cdaily clearing, monthly settlement, six-way tie-out\u201d upgraded to T0 Clear (idempotent) · T0 Settle (same-day + voucher chain) · other data ledgers tied out. Local evidence only; no money moves."),
        "advice": "行动建议" if zh else "Actionable advice",
        "advice_badge": "按优先级排序" if zh else "ranked by priority",
        "none": "无" if zh else "none",
        "generated": "生成于" if zh else "Generated",
        "footer": ("T0数据洞察 · 由 render_insight.py 离线生成 · 本地数据 · 零网络 · 零凭据 · 零遥测"
                   if zh else
                   "T0 Data Insight · generated offline by render_insight.py · local data · zero network · zero credentials · zero telemetry"),
    }
    s = d["summary"]
    prof = s.get("profile") or {}
    sec = d["sec"] or {}
    ws = sec.get("workspace") or {}
    src = sec.get("source") or {}
    ctx = d["ctx"] or {}
    ver = esc(s.get("plugin_version") or "")
    checked_at = esc(s.get("checked_at") or "-")
    elapsed = esc(s.get("elapsed") or "-")
    prof_label = ((prof.get("label") if zh else (prof.get("labelEn") or prof.get("label")))
                  or prof.get("key") or "-")
    prof_status = prof.get("status") or "-"
    total_checks = max(1, d["pass"] + d["warn"] + d["fail"])
    risk_cls = {"low": "ok", "medium": "warn", "high": "bad"}.get(d["risk"], "warn")
    risk_pill = {"low": "low", "medium": "medium", "high": "high"}.get(d["risk"], "medium")
    risk_pct = {"low": 100.0, "medium": 62.0, "high": 26.0}.get(d["risk"], 50.0)
    chain_txt = L["chain_ok"] if d["chain_good"] else (L["chain_na"] if not d["chain_total"] else L["chain_bad"])
    chain_cls = "ok" if d["chain_good"] else ("warn" if not d["chain_total"] else "bad")
    grade = d["grade"]
    gcls = {"A+": "a", "A": "a", "B": "b", "C": "c"}.get(grade, "d")
    if d["score"] >= 80:
        hero_cols, hero_glow = ("#22d3ee", "#34d399"), "rgba(34,211,238,.16)"
    elif d["score"] >= 60:
        hero_cols, hero_glow = ("#fbbf24", "#fb923c"), "rgba(251,191,36,.16)"
    else:
        hero_cols, hero_glow = ("#fb7185", "#f43f5e"), "rgba(251,113,133,.18)"

    # ---------- report identity & shareable redacted summary ----------
    raw_ver = str(s.get("plugin_version") or "-")
    raw_checked = str(s.get("checked_at") or "-")
    fp_src = json.dumps({"v": raw_ver, "t": raw_checked, "score": d["score"], "grade": grade,
                         "p": d["pass"], "w": d["warn"], "f": d["fail"],
                         "ev": [d["ev_ok"], d["ev_total"]], "risk": d["risk"],
                         "chain": [d["chain_ok"], d["chain_total"]], "rows": len(d["rows"])},
                        sort_keys=True, ensure_ascii=False)
    report_id = hashlib.sha256(fp_src.encode("utf-8")).hexdigest()[:12]
    chain_state_zh = "校验通过" if d["chain_good"] else ("暂无记录" if not d["chain_total"] else "校验异常")
    chain_state_en = "verified" if d["chain_good"] else ("no events" if not d["chain_total"] else "broken")
    if zh:
        summary_lines = [
            "T0数据洞察 · 脱敏摘要",
            "报告 ID：" + report_id,
            "生成时间：" + raw_checked,
            "引擎版本：v" + raw_ver + " · 语言：zh",
            "综合健康分：%d / 100（%s）" % (d["score"], grade),
            "检查结果：%d 通过 / %d 提示 / %d 不符" % (d["pass"], d["warn"], d["fail"]),
            "证据覆盖：%d / %d" % (d["ev_ok"], d["ev_total"]),
            "安全风险：" + d["risk"].upper(),
            "审计链：%d / %d（%s）" % (d["chain_ok"], d["chain_total"], chain_state_zh),
            "边界：仅汇总指标，不含实体名称、金额、文件路径或检查项明细；本地离线生成，非合规鉴证。",
        ]
    else:
        summary_lines = [
            "T0 Data Insight · redacted summary",
            "Report ID: " + report_id,
            "Generated: " + raw_checked,
            "Engine: v" + raw_ver + " · locale: en",
            "Health score: %d / 100 (%s)" % (d["score"], grade),
            "Checks: %d pass / %d warn / %d fail" % (d["pass"], d["warn"], d["fail"]),
            "Evidence coverage: %d / %d" % (d["ev_ok"], d["ev_total"]),
            "Security risk: " + d["risk"].upper(),
            "Audit chain: %d / %d (%s)" % (d["chain_ok"], d["chain_total"], chain_state_en),
            "Boundary: aggregate metrics only — no entity names, amounts, file paths or check details; generated offline, not a compliance attestation.",
        ]
    summary_text = "\n".join(summary_lines)
    summary_json = json.dumps(summary_text, ensure_ascii=False).replace("</", "<\\/")
    meta_title = f"{prof.get('key') or 'workspace'} · {L['title']}"
    meta_desc = f"{meta_title} · {d['score']}/100 {grade} · {d['pass']} {L['pass']} / {d['warn']} {L['warn']} / {d['fail']} {L['fail']}"
    method_items = ([
        "综合健康分 = 通过占比 45% + 审计链 15% + 安全风险 20% + 证据覆盖 20%（满分 100）。",
        "等级：A+ ≥ 95 · A ≥ 85 · B ≥ 70 · C ≥ 55 · 其余 D。",
        "趋势图取最近 30 次审计运行，虚线为当前满配检查项数；热力图为最近 26 周审计事件。",
        "逐项核对按 不符 → 提示 → 通过 排序并全部列出，可用状态筛选聚焦异常项。",
        "脱敏摘要只含：报告 ID、生成时间、版本、语言、评分等级、三项计数、证据覆盖、风险等级与审计链状态；不含实体、金额、路径或检查项内容。",
        "口径边界：本地离线静态与文本扫描，非渗透测试、不构成合规或审计鉴证；缺证据只记提示，不判通过。",
    ] if zh else [
        "Health score = pass share 45% + audit chain 15% + security risk 20% + evidence coverage 20% (max 100).",
        "Grades: A+ ≥ 95 · A ≥ 85 · B ≥ 70 · C ≥ 55 · otherwise D.",
        "Trend covers the last 30 audit runs; the dashed line marks the current full check count. Heat-map covers the last 26 weeks of audit events.",
        "Checks are ordered fail → warn → pass with every row listed; status filters focus on issues.",
        "The redacted summary contains only: report ID, generated time, version, locale, score, grade, the three counts, evidence coverage, risk level and audit-chain status — no entities, amounts, paths or check details.",
        "Scope: local offline static and text scan — not a penetration test, compliance or audit attestation; missing evidence is only a warning and never a pass.",
    ])

    # ---------- v3.2: machine-readable aggregate payload + bottom-line conclusion ----------
    payload = {
        "report_id": report_id, "generated": raw_checked, "engine": "v" + raw_ver,
        "locale": "zh" if zh else "en", "score": d["score"], "grade": grade,
        "checks": {"pass": d["pass"], "warn": d["warn"], "fail": d["fail"]},
        "evidence": {"ready": d["ev_ok"], "total": d["ev_total"]},
        "security_risk": d["risk"],
        "audit_chain": {"ok": d["chain_ok"], "total": d["chain_total"], "verified": bool(d["chain_good"])},
    }
    _t0_payload = d.get("t0")
    if isinstance(_t0_payload, dict):
        payload["t0"] = {"verdict": _t0_payload.get("verdict")}
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    focus_dims = []
    for m in sorted(d["dims"], key=lambda x: (-(x["fail"]), -(x["warn"]), x["name"])):
        if m["fail"] or m["warn"]:
            focus_dims.append(m["name"])
    focus_txt = ("、".join(focus_dims[:2]) if zh else ", ".join(focus_dims[:2]))
    if zh:
        concl_txt = (
            f"本次T0结清，T0结算，T0数据六维互证数据洞察体检：<b>{d['pass']}</b> 项通过、<b>{d['warn']}</b> 项提示、<b>{d['fail']}</b> 项不符，"
            f"综合健康分 <b>{d['score']}</b>（{esc(grade)}）；安全风险 <b>{esc(d['risk'].upper())}</b>，"
            f"审计链{esc(chain_txt)}" + (f"；需优先关注 <b>{esc(focus_txt)}</b>。" if focus_txt else "。")
        )
    else:
        concl_txt = (
            f"<b>{d['pass']}</b> pass / <b>{d['warn']}</b> warn / <b>{d['fail']}</b> fail · health score "
            f"<b>{d['score']}</b> ({esc(grade)}) · security risk <b>{esc(d['risk'].upper())}</b> · "
            f"audit chain {esc(chain_txt)}" + (f"; focus on <b>{esc(focus_txt)}</b>." if focus_txt else ".")
        )
    conclusion_html = (
        f'<div class="conclusion" id="conclusion" role="note">{icon("check", "c-ico")}'
        f'<div class="c-body"><span class="c-lab">{esc(L["conclusion_lab"])}</span>{concl_txt}</div></div>'
    )

    # ---------- page head ----------
    page_head = f"""
    <div class="page-head">
      <div>
        <div class="eyebrow">{esc(L['brand_sub'])}</div>
        <h1>{esc(L['title'])}</h1>
        <p class="lede">{esc(L['lede'])}</p>
      </div>
      <div class="page-meta">
        <span class="chip">{esc(prof_label)} · {esc(prof_status)}</span>
        <span class="chip mono">{esc(L['generated'])} {checked_at}</span>
        <span class="chip mono">{elapsed}s</span>
        <span class="chip mono">{esc(L['report_id'])} {report_id}</span>
      </div>
    </div>"""

    # ---------- hero ----------
    pass_w = 100.0 * d["pass"] / total_checks
    warn_w = 100.0 * d["warn"] / total_checks
    fail_w = 100.0 * d["fail"] / total_checks
    hero = f"""
    <section class="hero-grid" id="overview">
      <article class="card hero-card">
        <div class="card-head">
          <div><div class="eyebrow">01 · Overview</div><h2>{esc(L['overview'])}</h2></div>
          <span class="pill {risk_pill}">{esc(L['risk'])} · {esc(d['risk'].upper())}</span>
        </div>
        <div class="hero-body">
          <div class="gauge" style="--g-glow:{hero_glow}">{ring(d['score'], 196, 14, 'gHero', hero_cols)}
            <div class="gauge-center"><b>{d['score']}</b><span>{esc(L['gauge_of'])}</span></div>
          </div>
          <div class="hero-info">
            <div class="grade-row">
              <span class="grade {gcls}">{esc(grade)}</span>
              <span class="hero-verdict">{esc(verdict_text(s, zh))}</span>
            </div>
            <div class="hero-sub">{esc(prof_label)} · {esc(prof_status)} · {esc(s.get('industry') or '-')}</div>
            <div class="stack-bar" role="img" aria-label="{d['pass']} pass / {d['warn']} warn / {d['fail']} fail">
              <i class="ok" style="width:{pass_w:.1f}%"></i><i class="warn" style="width:{warn_w:.1f}%"></i><i class="bad" style="width:{fail_w:.1f}%"></i>
            </div>
            <div class="stack-legend">
              <span><i class="dot ok"></i>{d['pass']} {esc(L['pass'])}</span>
              <span><i class="dot warn"></i>{d['warn']} {esc(L['warn'])}</span>
              <span><i class="dot bad"></i>{d['fail']} {esc(L['fail'])}</span>
            </div>
          </div>
        </div>
      </article>
      <div class="kpi-grid">
        {kpi_card('ok', 'pass', L['pass'], f"{d['pass']}<small>/{total_checks}</small>", L['kpi_pass_sub'], pass_w,
                  "口径：通过 / 总数 · 权重 45%" if zh else "Basis: passed / total · 45%",
                  "口径：通过项数 ÷ 检查总数；通过率占综合健康分 45% 权重" if zh else "Basis: passed checks ÷ total checks; pass rate carries 45% of the health score")}
        {kpi_card('warn', 'warn', L['warn'], f"{d['warn']}<small>/{total_checks}</small>", L['kpi_warn_sub'], warn_w,
                  "口径：非阻断提示" if zh else "Basis: non-blocking",
                  "口径：非阻断提示，不直接扣分" if zh else "Basis: non-blocking warnings, no direct deduction")}
        {kpi_card('bad', 'fail', L['fail'], f"{d['fail']}<small>/{total_checks}</small>", L['kpi_fail_sub'], fail_w,
                  "口径：阻断不符" if zh else "Basis: blocking",
                  "口径：阻断不符，拉低通过占比" if zh else "Basis: blocking mismatch, lowers the pass share")}
        {kpi_card('blue', 'evidence', L['evidence'], f"{d['ev_ok']}<small>/{d['ev_total']}</small>", L['kpi_ev_sub'], 100.0 * d['ev_ok'] / max(1, d['ev_total']),
                  "口径：就绪 / 总数 · 权重 20%" if zh else "Basis: ready / total · 20%",
                  "口径：已就绪证据 ÷ 证据总数；就绪率占综合健康分 20% 权重" if zh else "Basis: ready evidence ÷ total evidence; readiness carries 20% of the health score")}
        {kpi_card(risk_cls, 'risk', L['risk'], esc(d['risk'].upper()), L['kpi_risk_sub'].format(files=ws.get('filesScanned', '-')), risk_pct,
                  "口径：风险分级 · 权重 20%" if zh else "Basis: risk tier · 20%",
                  (f"口径：风险分级（LOW/MED/HIGH）；权重 20%；已扫描 {ws.get('filesScanned', '-')} 个文件" if zh else f"Basis: risk tier (LOW/MED/HIGH); 20% weight; {ws.get('filesScanned', '-')} files scanned"))}
        {kpi_card(chain_cls if chain_cls != 'warn' else 'cyan', 'chain', L['chain'], f"{d['chain_ok']}<small>/{d['chain_total']}</small>", chain_txt, 100.0 * d['chain_ok'] / max(1, d['chain_total']),
                  "口径：通过 / 总数 · 权重 15%" if zh else "Basis: verified / total · 15%",
                  "口径：校验通过事件 ÷ 事件总数；通过率占综合健康分 15% 权重" if zh else "Basis: verified events ÷ total events; pass rate carries 15% of the health score")}
      </div>
    </section>"""

    # ---------- dimensions ----------
    dim_cards = []
    for i, m in enumerate(d["dims"]):
        if m["fail"]:
            cols = ("#fb7185", "#f43f5e")
        elif m["warn"]:
            cols = ("#fbbf24", "#fb923c")
        else:
            cols = ("#22d3ee", "#34d399")
        dim_cards.append(f"""
        <div class="dim-tile">
          <div class="dim-ring">{ring(m['pct'], 88, 8, f'gDim{i}', cols)}<span>{m['pct']}%</span></div>
          <div class="dim-name">{esc(m['name'])}</div>
          <div class="dim-counts">
            <span class="c-ok">{m['pass']} {esc(L['pass'])}</span>
            <span class="c-warn">{m['warn']} {esc(L['warn'])}</span>
            <span class="c-bad">{m['fail']} {esc(L['fail'])}</span>
          </div>
        </div>""")
    dims_section = f"""
    <section class="card" id="dimensions">
      <div class="card-head">
        <div><div class="eyebrow">02 · Dimensions</div><h2>{esc(L['dims'])}</h2></div>
        <span class="chip">{esc(L['dims_note'])}</span>
      </div>
      <div class="dim-grid">{''.join(dim_cards)}</div>
    </section>"""

    # ---------- trend + heat ----------
    if d["trend"]:
        trend_body = trend_svg(d["trend"], L, total_checks)
        trend_extra = (f'<button id="refBtn" class="fbtn refbtn" type="button" aria-pressed="true">'
                       f'{esc(L["aux_toggle"])}</button>')
        readout_html = (f'<div class="trend-readout" id="trendReadout" aria-live="polite" '
                        f'data-default="{esc(L["chart_hint"])}">{esc(L["chart_hint"])}</div>')
        # v3.3: chart <-> table cross-check — the same audit events as a readable table
        _run_rows = ""
        for _t in d["trend"]:
            _risk = str(_t.get("risk") or "-")
            _risk = "-" if _risk == "-" else _risk
            _run_rows += (
                f'<tr><td class="num">{esc(str(_t.get("seq", "")))}</td>'
                f'<td class="mono">{esc(str(_t.get("date") or "-"))}</td>'
                f'<td class="num ok-t">{esc(str(_t.get("pass", 0)))}</td>'
                f'<td class="num warn-t">{esc(str(_t.get("warn", 0)))}</td>'
                f'<td class="num bad-t">{esc(str(_t.get("fail", 0)))}</td>'
                f'<td class="mono">{esc(_risk)}</td>'
                f'<td class="num mono">{esc(str(_t.get("elapsed") or "-"))}</td></tr>'
            )
        runs_html = (
            f'<details class="method" id="runsDetail">'
            f'<summary>{esc(L["runs_title"].format(n=len(d["trend"])))}</summary>'
            f'<div class="table-wrap"><table class="runs-table" id="runsTable">'
            f'<colgroup><col style="width:56px"><col><col style="width:60px"><col style="width:60px">'
            f'<col style="width:60px"><col style="width:76px"><col style="width:88px"></colgroup>'
            f'<thead><tr><th class="num">{esc(L["runs_seq"])}</th><th>{esc(L["runs_time"])}</th>'
            f'<th class="num">{esc(L["pass"])}</th><th class="num">{esc(L["warn"])}</th>'
            f'<th class="num">{esc(L["fail"])}</th><th>{esc(L["runs_risk"])}</th>'
            f'<th class="num">{esc(L["runs_elapsed"])}</th></tr></thead>'
            f'<tbody>{_run_rows}</tbody></table></div>'
            f'<div class="runs-foot">{esc(L["runs_note"])}</div>'
            f'</details>')
    else:
        trend_body = empty_state(L["trend_empty"], L["trend_empty_sub"])
        trend_extra = ""
        readout_html = ""
        runs_html = ""
    heat_body, _heat_total = heatmap_html(d["heat"], zh, L)
    trend_section = f"""
    <section class="duo" id="trend">
      <article class="card">
        <div class="card-head">
          <div><div class="eyebrow">03 · Trend</div><h2>{esc(L['trend'])}</h2></div>
          <div class="legend">
            <span><i class="mk ok"></i>{esc(L['pass'])}</span>
            <span><i class="mk warn"></i>{esc(L['warn'])}</span>
            <span><i class="mk bad"></i>{esc(L['fail'])}</span>
            {trend_extra}
          </div>
        </div>
        <div class="chart-wrap">{trend_body}</div>
        {readout_html}
        {runs_html}
      </article>
      <article class="card">
        <div class="card-head">
          <div><div class="eyebrow">04 · Activity</div><h2>{esc(L['activity'])}</h2></div>
        </div>
        {heat_body}
      </article>
    </section>"""

    # ---------- check registry ----------
    order = {"fail": 0, "warn": 1, "pass": 2}

    def _st(r):
        v = str(r.get("status") or "").strip().lower()
        return v if v in ("pass", "warn", "fail") else "warn"

    sorted_rows = sorted(d["rows"], key=lambda r: order.get(str(r.get("status") or "").strip().lower(), 3))
    rows_html = ""
    cnt = {"pass": 0, "warn": 0, "fail": 0}
    for r in sorted_rows:
        stx = _st(r)
        cnt[stx] += 1
        tr_cls = " is-warn" if stx == "warn" else (" is-fail" if stx == "fail" else "")
        measured = str(r.get("measured") or r.get("detail") or "")
        m_title = f' title="{esc(measured)}"' if len(measured) > 48 else ""
        rows_html += (
            f'<tr class="{tr_cls.strip()}" data-st="{stx}">'
            f'<td><span class="pill {stx}">{esc(str(r.get("status") or "-").upper())}</span></td>'
            f'<td class="dim">{esc(r.get("dimension") or "")}</td>'
            f'<td class="item">{esc(r.get("item") or r.get("name") or "")}</td>'
            f'<td class="measured mono-path"{m_title}>{esc(measured)}</td></tr>'
        )
    total_rows = len(sorted_rows)
    if total_rows:
        issue_n = cnt["warn"] + cnt["fail"]
        filter_btns = "".join(
            f'<button class="fbtn" type="button" data-filter="{key}" aria-pressed="{"true" if key == "all" else "false"}">'
            f'{esc(lab)}<b>{n}</b></button>'
            for key, lab, n in (("all", L["f_all"], total_rows), ("issue", L["f_issue"], issue_n),
                                ("pass", L["f_pass"], cnt["pass"]), ("warn", L["f_warn"], cnt["warn"]),
                                ("fail", L["f_fail"], cnt["fail"]))
        )
        filters_html = (
            f'<div class="filters" id="filterBar" role="group" aria-label="{esc(L["filters_lab"])}">{filter_btns}'
            f'<span class="search" id="searchWrap"><label class="vh" for="checksSearch">{esc(L["search_lab"])}</label>'
            f'<input id="checksSearch" type="search" autocomplete="off" placeholder="{esc(L["search_ph"])}"></span>'
            f'<span class="filter-info" id="checksCount" aria-live="polite" data-tpl="{esc(L["f_info"])}">'
            f'{esc(L["f_info"].format(shown=total_rows, total=total_rows))}</span></div>'
        )
        empty_row = f'<tr id="checksEmpty" hidden><td colspan="4" class="measured">{esc(L["f_empty"])}</td></tr>'
    else:
        rows_html = f'<tr><td colspan="4" class="measured">{esc(L["none"])}</td></tr>'
        filters_html = ""
        empty_row = ""
    checks_section = f"""
    <section class="card" id="checks">
      <div class="card-head">
        <div><div class="eyebrow">05 · Checks</div><h2>{esc(L['checks'])}</h2></div>
        <span class="chip">{esc(L['checks_badge'].format(f=d['fail'], w=d['warn']))}</span>
      </div>
      {filters_html}
      <div class="table-wrap">
        <table id="checksTable">
          <thead><tr>
            <th scope="col" data-sort="status" tabindex="0" aria-sort="none">{esc(L['th_status'])}<span class="sarr">↕</span></th>
            <th scope="col" data-sort="dim" tabindex="0" aria-sort="none">{esc(L['th_dim'])}<span class="sarr">↕</span></th>
            <th scope="col" data-sort="item" tabindex="0" aria-sort="none">{esc(L['th_item'])}<span class="sarr">↕</span></th>
            <th scope="col" data-sort="measured" tabindex="0" aria-sort="none">{esc(L['th_measured'])}<span class="sarr">↕</span></th>
          </tr></thead>
          <tbody id="checksBody">{rows_html}{empty_row}</tbody>
        </table>
      </div>
    </section>"""

    # ---------- security & context ----------
    findings = ws.get("findings") or []
    if findings:
        f_items = ""
        for f in findings[:8]:
            sev = str(f.get("severity") or "").strip().lower()
            sev_cls = sev if sev in ("high", "medium", "low") else "medium"
            ftype = f.get("type") or f.get("kind") or ""
            matched = f.get("matched") or f.get("preview") or f.get("file") or ""
            f_items += (
                f'<li><span class="pill {sev_cls}">{esc(sev.upper() or "-")}</span>'
                f'<span>{esc(ftype)}</span><span class="mono">{esc(matched)}</span></li>'
            )
        findings_html = f'<ul class="flist">{f_items}</ul>'
    else:
        findings_html = empty_state(L["no_findings"], L["no_findings_sub"])

    chips = [f'<span class="chip"><span class="k">{esc(L["src_ok"])}</span><span class="v">{esc(fmt_val(src.get("ok", "-")))}</span></span>']
    for key, lab in (("networkImports", L["network"]), ("dynamicCalls", L["dynamic"]),
                     ("secretLiterals", L["secret_lit"]), ("sensitiveFiles", L["sensitive_files"])):
        if key in src:
            v = src.get(key)
            v = len(v) if isinstance(v, list) else v
            chips.append(f'<span class="chip"><span class="k">{esc(lab)}</span><span class="v">{esc(fmt_val(v))}</span></span>')
    if "subprocessFiles" in src:
        v = src.get("subprocessFiles")
        chips.append(f'<span class="chip"><span class="k">{esc(L["subprocess"])}</span><span class="v">{esc(len(v) if isinstance(v, list) else v)}</span></span>')
    if "subprocessOutsideAllowlist" in src:
        chips.append(f'<span class="chip"><span class="k">{esc(L["outside"])}</span><span class="v">{esc(fmt_val(src.get("subprocessOutsideAllowlist")))}</span></span>')
    src_chips = "".join(chips)

    risk_on = {"low": "low", "medium": "mid", "high": "bad"}.get(d["risk"], "mid")
    sec_tiles = f"""
        <div class="risk-scale">
          <div class="risk-track">
            <i class="low {'on' if risk_on == 'low' else ''}"></i><i class="mid {'on' if risk_on == 'mid' else ''}"></i><i class="bad {'on' if risk_on == 'bad' else ''}"></i>
          </div>
          <div class="risk-labels"><span>{esc(L['risk_low'])}</span><span>{esc(L['risk_med'])}</span><span>{esc(L['risk_high'])}</span></div>
        </div>
        <div class="tiles">
          <div class="tile"><span>{esc(L['findings'])}</span><b class="{risk_cls}-txt">{esc(ws.get('findingCount', 0))}</b></div>
          <div class="tile"><span>{esc(L['files_scanned'])}</span><b>{esc(ws.get('filesScanned', '-'))}</b></div>
          <div class="tile"><span>{esc(L['bytes_scanned'])}</span><b>{esc(ws.get('bytesScanned', '-'))}</b></div>
          <div class="tile"><span>{esc(L['source_files'])}</span><b>{esc(src.get('filesScanned', '-'))}</b></div>
        </div>
        <div class="chips">{src_chips}</div>
        {findings_html}"""

    if ctx:
        ctx_tiles = [
            (L["ctx_artifacts"], ctx.get("artifacts", 0)),
            (L["ctx_bytes"], ctx.get("bytes", 0)),
            (L["ctx_history"], ctx.get("historyRecords", 0)),
            (L["ctx_fold"], ctx.get("foldStore", 0)),
        ]
        ctx_tiles_html = '<div class="tiles">' + "".join(
            f'<div class="tile"><span>{esc(k)}</span><b>{esc(v)}</b></div>' for k, v in ctx_tiles) + "</div>"
    else:
        ctx_tiles_html = empty_state(L["ctx_none"], L["ctx_none_sub"])

    tools_html = "".join(f'<span class="tool">{esc(t)}</span>' for t in TOOLS)
    security_section = f"""
    <section class="duo" id="security">
      <article class="card">
        <div class="card-head">
          <div><div class="eyebrow">06 · Security</div><h2>{esc(L['security'])}</h2></div>
          <span class="pill {risk_pill}">{esc(d['risk'].upper())}</span>
        </div>
        {sec_tiles}
      </article>
      <article class="card">
        <div class="card-head">
          <div><div class="eyebrow">07 · Context</div><h2>{esc(L['ctx'])}</h2></div>
        </div>
        {ctx_tiles_html}
        <div class="subhead">{esc(L['tools'])}</div>
        <div class="chips">{tools_html}</div>
      </article>
    </section>"""

    # ---------- T0 clearing & settlement ----------
    t0 = d.get("t0") if isinstance(d.get("t0"), dict) else None
    t0_section = ""
    if t0:
        tv = str(t0.get("verdict") or "WARN").strip().upper()
        tv_cls = {"PASS": "pass", "WARN": "warn", "FAIL": "fail"}.get(tv, "warn")
        tc = (t0.get("t0") or {}).get("clear") or {}
        ts = (t0.get("t0") or {}).get("settle") or {}
        to = (t0.get("t0") or {}).get("other") or {}
        cards = ""
        for l in (t0.get("ledgers") or []):
            ls = str(l.get("status") or "").strip().lower()
            ls = ls if ls in ("pass", "warn", "fail") else "warn"
            cards += (
                f'<div class="t0-led {ls}">'
                f'<div class="t0-led-top"><span class="t0-led-name">{esc(l.get("name" if zh else "nameEn") or l.get("name") or "")}</span>'
                f'<span class="pill {ls}">{esc(ls.upper())}</span></div>'
                f'<div class="t0-led-bank">{esc(l.get("bank" if zh else "bankEn") or l.get("bank") or "")}</div>'
                f'<div class="t0-led-tie">{esc(l.get("tie" if zh else "tieEn") or l.get("tie") or "")}</div>'
                f'<div class="t0-led-foot"><span>{esc(L["t0_rows"])} {esc(l.get("rows", 0))}</span></div>'
                f'</div>')
        groups = to.get("groups") or []
        group_html = ""
        if groups:
            gcards = ""
            for g in groups:
                gs = str(g.get("status") or "").strip().lower()
                gs = gs if gs in ("pass", "warn", "fail") else "warn"
                slots_html = ""
                for s in (g.get("slots") or []):
                    ss = str(s.get("status") or "").strip().lower()
                    ss = ss if ss in ("pass", "warn", "fail") else "warn"
                    slots_html += (
                        f'<div class="t0-slot {ss}">'
                        f'<span>{esc(s.get("name" if zh else "nameEn") or s.get("slot") or "")}</span>'
                        f'<b>{esc(ss.upper())}</b></div>')
                gname = g.get("name" if zh else "nameEn") or g.get("id") or ""
                gstat = g.get("stats" if zh else "statsEn") or ""
                gcards += (
                    f'<div class="t0-grp">'
                    f'<div class="t0-grp-head"><span class="t0-grp-name">{esc(gname)}<span class="t0-grp-stat">{esc(gstat)}</span></span>'
                    f'<span class="pill {gs}">{esc(gs.upper())} {esc(g.get("pass", 0))}/{esc(len(g.get("slots") or []))}</span></div>'
                    f'<div class="t0-slots">{slots_html}</div></div>')
            group_html = f'<div class="t0-groups">{gcards}</div>'
        bound = set()
        for g in groups:
            for sl in (g.get("slots") or []):
                if sl.get("pair"):
                    bound.add(sl.get("pair"))
        other_rows = ""
        skipped_bound = 0
        for r in (to.get("rules") or []):
            if r.get("id") in bound:
                skipped_bound += 1
                continue
            try:
                rst = "error" if r.get("error") else ("PASS" if int(r.get("varianceCount") or 0) == 0 else "FAIL")
            except (TypeError, ValueError):
                rst = "FAIL"
            rcls = "ok-txt" if rst == "PASS" else "bad-txt"
            rname = r.get("name") if zh else (r.get("nameEn") or r.get("name"))
            try:
                matched = int(r.get("matched") or 0)
                vc = int(r.get("varianceCount") or 0)
            except (TypeError, ValueError):
                matched, vc = 0, 0
            other_rows += (f'<div class="t0-kv"><span>{esc(rname)}</span>'
                           f'<b class="{rcls}">{esc(rst)} · {matched}/{matched + vc}</b></div>')
        if other_rows:
            other_rows = f'<div class="t0-sub">{esc(L["t0_pairs"])}</div>' + other_rows
        if skipped_bound:
            other_rows += f'<div class="t0-note" style="margin-top:7px">{esc(L["t0_bound"].replace("{n}", str(skipped_bound)))}</div>'
        if not other_rows:
            ost = str(to.get("status") or "not_configured")
            other_rows = (f'<div class="t0-kv"><span>{esc(L["t0_other_none"])}</span>'
                          f'<b class="{"ok-txt" if ost == "pass" else "mid-txt"}">{esc(ost.upper())}</b></div>')
        other_panel = group_html + other_rows
        summary_rows = (
            f'<div class="t0-kv"><span>{esc(L["t0_rows_in"])}</span><b>{esc(tc.get("rows", 0))} → {esc(tc.get("applied", 0))}</b></div>'
            f'<div class="t0-kv"><span>{esc(L["t0_dupes"])}</span><b>{esc(tc.get("duplicates", 0))}</b></div>'
            f'<div class="t0-kv"><span>{esc(L["t0_reversals"])}</span><b>{esc(tc.get("reversals", 0))}</b></div>'
            f'<div class="t0-kv"><span>{esc(L["t0_settled"])}</span><b>{esc(ts.get("settled", "-"))} / {esc(tc.get("net", "-"))}</b></div>'
            f'<div class="t0-kv"><span>{esc(L["t0_vouchers"])}</span><b>{esc(ts.get("vouchers", 0))} · {"OK" if ts.get("voucherChainOk") else "BROKEN"}</b></div>'
            + ((f'<div class="t0-kv"><span>{esc(L["t0_group_line"])}</span><b>{esc(to.get("groupPass", 0))}/{esc(to.get("groupCount", 0))} PASS</b></div>') if to.get("groupCount") else "")
        )
        t0_section = f"""
    <section class="card" id="t0">
      <div class="card-head">
        <div><div class="eyebrow">08 · T0 Clear · T0 Settle</div><h2>{esc(L['t0_title'])}</h2></div>
        <span class="pill {tv_cls}">{esc(tv)} · {esc(t0.get('pass', 0))} / {esc(t0.get('warn', 0))} / {esc(t0.get('fail', 0))}</span>
      </div>
      <div class="t0-flow">
        <span>{esc(L['t0_clear'])}</span><b>{esc(tc.get('grossIn', '-'))} − {esc(tc.get('grossOut', '-'))} = {esc(tc.get('net', '-'))}</b>
        <span class="t0-arrow">→</span><span>{esc(L['t0_batch'])}</span><b>{esc(tc.get('clearBatch', '-'))}</b>
        <span class="t0-arrow">→</span><span>{esc(L['t0_settle_lab'])}</span><b>{esc(ts.get('settled', '-'))}</b>
        <span class="t0-arrow">→</span><span>{esc(L['t0_unsettled'])}</span><b>{esc(ts.get('unsettled', '-'))}</b>
      </div>
      <div class="t0-grid" style="margin-top:12px">{cards}</div>
      <div class="t0-split">
        <div class="t0-panel"><h4>{esc(L['t0_other'])}</h4>{other_panel}</div>
        <div class="t0-panel"><h4>{esc(L['t0_more'])}</h4>{summary_rows}</div>
      </div>
      <div class="t0-note">{esc(L['t0_note'])}</div>
    </section>"""

    # ---------- advice ----------
    adv_cards = ""
    adv_cls = " single" if len(d["advice"]) == 1 else ""
    for i, a in enumerate(d["advice"], 1):
        adv_cards += (
            f'<div class="advice"><span class="adv-n">{i:02d}</span>'
            f'<p>{esc(a["zh"] if zh else a["en"])}</p></div>'
        )
    method_li = "".join(f"<li>{esc(x)}</li>" for x in method_items)
    gloss_li = "".join(f"<li><b>{esc(term)}</b> — {esc(desc)}</li>" for term, desc in L["glossary_items"])
    actions_section = f"""
    <section class="card" id="actions">
      <div class="card-head">
        <div><div class="eyebrow">09 · Actions</div><h2>{esc(L['advice'])}</h2></div>
        <span class="chip">{esc(L['advice_badge'])}</span>
      </div>
      <div class="advice-grid{adv_cls}">{adv_cards}</div>
      <details class="method" id="methodology">
        <summary>{esc(L['method'])}</summary>
        <ul>{method_li}</ul>
      </details>
      <details class="method" id="glossary">
        <summary>{esc(L['glossary'])}</summary>
        <ul class="glossary-list">{gloss_li}</ul>
      </details>
    </section>"""

    t0_nav = (f'<a href="#t0">{esc(L["nav_t0"])}</a>' if t0_section else "")
    if UPDATER is not None:
        _uloc = "zh" if zh else "en"
        upd_btn = UPDATER.update_button_html(_uloc, "chip upd")
        upd_dialog = UPDATER.update_dialog_html(_uloc, version=raw_ver)
        upd_css = UPDATER.UPDATE_CSS
        upd_js = "<script>" + UPDATER.UPDATE_JS + "</script>"
    else:
        upd_btn = upd_dialog = upd_css = upd_js = ""

    topbar = f"""
    <header class="topbar">
      <div class="topbar-in">
        <div class="brand">
          <span class="brand-mark">{LOGO_SVG}</span>
          <div class="brand-txt"><strong>{'T0数据洞察' if zh else 'T0 Data Insight'}</strong><span>{esc(L['brand_sub'])}</span></div>
        </div>
        <nav class="nav" aria-label="Sections">
          <a href="#overview">{esc(L['nav_overview'])}</a>
          <a href="#dimensions">{esc(L['nav_dims'])}</a>
          <a href="#trend">{esc(L['nav_trend'])}</a>
          <a href="#checks">{esc(L['nav_checks'])}</a>
          <a href="#security">{esc(L['nav_security'])}</a>
          {t0_nav}<a href="#actions">{esc(L['nav_actions'])}</a>
        </nav>
        <div class="top-right">
          <span class="chip live"><i></i><span>{esc(L['offline'])}</span></span>
          <span class="chip mono">v{ver}</span>
          {upd_btn}
          <button id="copyBtn" class="icon-btn" type="button" title="{esc(L['copy_summary'])}" aria-label="{esc(L['copy_summary'])}"
            data-ok="{esc(L['copy_ok'])}" data-manual="{esc(L['copy_manual'])}">{icon('copy')}</button>
          <button id="copyJsonBtn" class="icon-btn" type="button" title="{esc(L['copy_json'])}" aria-label="{esc(L['copy_json'])}"
            data-ok="{esc(L['copy_json_ok'])}" data-manual="{esc(L['copy_json_manual'])}">{icon('json')}</button>
          <button id="downloadBtn" class="icon-btn" type="button" title="{esc(L['download_btn'])}" aria-label="{esc(L['download_btn'])}"
            data-ok="{esc(L['download_ok'])}" data-fail="{esc(L['download_fail'])}">{icon('download')}</button>
          <button id="printBtn" class="icon-btn" type="button" title="{esc(L['print_btn'])}" aria-label="{esc(L['print_btn'])}">{icon('print')}</button>
          <button id="themeBtn" class="icon-btn" type="button" aria-pressed="false"
            data-title-dark="{esc(L['theme_to_light'])}" data-title-light="{esc(L['theme_to_dark'])}" title="{esc(L['theme_to_light'])}">
            {icon('sun', 'ico ico-sun')}{icon('moon', 'ico ico-moon')}
          </button>
        </div>
      </div>
    </header>"""

    footer = f"""
    <footer class="foot">{esc(L['footer'])}<span class="sep">·</span>v{ver}<span class="sep">·</span>{esc(L['report_id'])} {report_id}<span class="sep">·</span>{esc(L['generated'])} {checked_at}</footer>"""

    main_attrs = (
        f'id="main" data-report-id="{report_id}" data-score="{d["score"]}" data-grade="{esc(grade)}" '
        f'data-pass="{d["pass"]}" data-warn="{d["warn"]}" data-fail="{d["fail"]}" '
        f'data-ev="{d["ev_ok"]}/{d["ev_total"]}" data-risk="{esc(d["risk"].upper())}" '
        f'data-chain="{d["chain_ok"]}/{d["chain_total"]}" data-chain-good="{"1" if d["chain_good"] else "0"}" '
        f'data-version="{esc(raw_ver)}" data-locale="{"zh" if zh else "en"}" data-generated="{esc(raw_checked)}"'
    )
    share_dialog = f"""
<a class="skip" href="#main">{esc(L['skip'])}</a>
<dialog id="summaryDialog" class="dlg" aria-labelledby="summaryTitle">
  <form method="dialog">
    <h3 id="summaryTitle">{esc(L['dlg_title'])}</h3>
    <p>{esc(L['dlg_hint'])}</p>
    <textarea id="summaryText" readonly rows="12" aria-label="{esc(L['dlg_title'])}"></textarea>
    <div class="dlg-foot"><button class="btn" type="submit">{esc(L['dlg_close'])}</button></div>
  </form>
</dialog>
<div id="toast" class="toast" role="status" aria-live="polite"></div>
<div id="chartTip" class="chart-tip" role="tooltip"></div>"""

    return f"""<!DOCTYPE html>
<html lang="{'zh-CN' if zh else 'en'}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark light">
<meta name="generator" content="render_insight.py / allways-insight/3.3">
<meta name="description" content="{esc(meta_desc)}">
<meta property="og:title" content="{esc(meta_title)}">
<meta property="og:description" content="{esc(meta_desc)}">
<title>{esc(prof.get('key') or 'workspace')} · {esc(L['title'])}</title>
<script>{THEME_BOOT_JS}</script>
<style>{CSS}{upd_css}</style>
</head>
<body>
{share_dialog}
{upd_dialog}
{topbar}
<main class="wrap" {main_attrs}>
{page_head}
{conclusion_html}
{hero}
{dims_section}
{trend_section}
{checks_section}
{security_section}
{t0_section}
{actions_section}
</main>
{footer}
<script type="application/json" id="reportSummary">{summary_json}</script>
<script type="application/json" id="reportPayload">{payload_json}</script>
<script>{THEME_JS}</script>
<script>{REPORT_JS}</script>
{upd_js}
</body>
</html>
"""


def kpi_card(cls, icon_name, label, val_html, sub, pct, basis="", basis_full=""):
    pct = max(0.0, min(100.0, float(pct)))
    basis_html = f'<div class="kpi-basis" title="{esc(basis_full or basis)}">{esc(basis)}</div>' if basis else ""
    return (
        f'<div class="kpi {cls}">'
        f'<div class="kpi-top"><span class="kpi-ico">{icon(icon_name)}</span><span class="kpi-lab">{esc(label)}</span></div>'
        f'<div class="kpi-val">{val_html}</div>'
        f'<div class="kpi-sub">{esc(sub)}</div>'
        f'{basis_html}'
        f'<div class="kpi-meter"><i style="width:{pct:.1f}%"></i></div>'
        '</div>'
    )


def empty_state(title, sub=""):
    sub_html = f"<small>{esc(sub)}</small>" if sub else ""
    return f'<div class="empty">{icon("check")}<div><b>{esc(title)}</b>{sub_html}</div></div>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workspace")
    ap.add_argument("--out", default="T0数据洞察_全景洞察.html")
    ap.add_argument("--locale", choices=["zh", "en"], default=None)
    a = ap.parse_args()
    ws = os.path.abspath(a.workspace)
    if not os.path.isdir(ws):
        print("workspace not found", file=sys.stderr)
        return 2
    summary = load_json(os.path.join(ws, "_six_check_summary.json"))
    if not isinstance(summary, dict):
        print("missing _six_check_summary.json — run six_check first", file=sys.stderr)
        return 2
    out = a.out if os.path.isabs(a.out) else os.path.join(ws, a.out)
    out = os.path.abspath(out)
    if not out.startswith(ws + os.sep):
        print("output must stay inside workspace", file=sys.stderr)
        return 2
    events = load_jsonl(os.path.join(ws, "六相符_审计日志.jsonl"))
    ctxdir = os.path.join(ws, ".allways_ctx")
    ctx_info = {}
    if os.path.isdir(ctxdir):
        n, b = 0, 0
        for root, _, fs in os.walk(ctxdir):
            for fn in fs:
                n += 1
                try:
                    b += os.path.getsize(os.path.join(root, fn))
                except OSError:
                    pass
        ctx_info["artifacts"] = n
        ctx_info["bytes"] = b
        hist = load_json(os.path.join(ctxdir, "ctx_history.json"))
        if isinstance(hist, dict):
            recs = hist.get("records") or hist.get("history") or []
            if isinstance(recs, list):
                ctx_info["historyRecords"] = len(recs)
        elif isinstance(hist, list):
            ctx_info["historyRecords"] = len(hist)
        fold = os.path.join(ctxdir, "fold_store.json")
        if os.path.exists(fold):
            ctx_info["foldStore"] = os.path.getsize(fold)
    t0 = load_json(os.path.join(ws, "T0清结_六本账.json"))
    if not isinstance(t0, dict):
        t0 = None
    d = compute(summary, events, ws, ctx_info, t0=t0)
    locale = a.locale or summary.get("locale") or "zh"
    html_out = render(d, locale)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(json.dumps({"out": out, "bytes": len(html_out.encode("utf-8")), "score": d["score"],
                      "grade": d["grade"], "pass": d["pass"], "warn": d["warn"], "fail": d["fail"],
                      "chain": [d["chain_ok"], d["chain_total"]], "risk": d["risk"],
                      "heat_days": sum(1 for col in d["heat"] for _, n, _ in col if n),
                      "t0": (t0 or {}).get("verdict")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
