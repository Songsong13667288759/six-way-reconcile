#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T0数据洞察 — offline panoramic insight board builder.

Fuses the plugin's own workspace artifacts into one self-contained HTML file:
  _six_check_summary.json   six-dimension verdict, evidence, profile, security
  六相符_审计日志.jsonl       chained audit events (heat-map + trends)
  .allways_ctx/             context ledger / fold / history footprint

Beyond a plain usage dashboard it adds a composite health score, audit-chain
re-verification, risk-ranked remediation advice and anomaly drill-down.
No network, no external assets, no telemetry.

Usage:
    python3 render_insight.py <workspace> [--out T0数据洞察_全景洞察.html] [--locale zh|en]
Exit codes: 0 ok; 2 workspace/summary missing or output outside workspace.
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import sys

TOOLS = ["six_way_reconcile", "render_dashboard", "verify_audit_chain", "list_industry_profiles",
         "context_ledger", "context_fold", "inspect_context", "render_workbench",
         "security_audit", "capability_catalog"]


def esc(s):
    return html.escape(str(s if s is not None else ""))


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


def compute(summary, events, ws, ctx_info):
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

    # heat-map: last 12 weeks (84 days), counts by audit date
    today = datetime.date.today()
    start = today - datetime.timedelta(days=83)
    counts = {}
    for ev in events:
        d = date_of(ev.get("ts"))
        if d and start <= d <= today:
            counts[d] = counts.get(d, 0) + 1
    heat = []
    for w in range(12):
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
        _adv("尚无审计事件：先运行一次六相符对账（six_check / six_way_reconcile），生成链式审计记录。",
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
        top = [r.get("title") or "" for r in (sec.get("recommendations") or [])][:2]
        _adv(f"安全风险等级 {risk.upper()}：工作区发现 {sec_ws.get('findingCount', 0)} 处疑似敏感信息"
             + ("；" + "、".join(t for t in top if t) if top else "") + "。",
             f"Security risk {risk.upper()}: {sec_ws.get('findingCount', 0)} suspected sensitive items in the workspace"
             + (" — " + "; ".join(t for t in top if t) if top else "") + ".")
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
            "ev_ok": ev_ok, "ev_total": ev_total, "risk": risk, "sec": sec,
            "chain_ok": chain_ok, "chain_total": chain_total, "chain_good": chain_good,
            "heat": heat, "trend": trend, "advice": advice, "ctx": ctx_info,
            "summary": summary, "rows": rows}


def render(d, locale):
    zh = locale != "en"
    L = {
        "title": "T0数据洞察 · 全景洞察" if zh else "T0 Data Insight · Panoramic Board",
        "sub": "六相符对账 × 上下文账本 × 安全体检 的一体化离线洞察" if zh else "Six-way reconciliation × context ledger × security audit",
        "score": "综合健康分" if zh else "Health score",
        "pass": "通过" if zh else "Pass", "warn": "提示" if zh else "Warn", "fail": "不符" if zh else "Fail",
        "risk": "安全风险" if zh else "Security risk", "chain": "审计链" if zh else "Audit chain",
        "evidence": "证据覆盖" if zh else "Evidence", "verdict": "最近结论" if zh else "Latest verdict",
        "dims": "六维互证" if zh else "Six dimensions",
        "anomaly": "异常明细" if zh else "Anomaly drill-down",
        "incoming": "趋势（最近 30 次）" if zh else "Trend (last 30 runs)",
        "incoming2": "活动热力图（近 12 周）" if zh else "Activity heat-map (12 weeks)",
        "security": "安全与数据泄露体检" if zh else "Security & data-leak audit",
        "ctx": "上下文与工作区足迹" if zh else "Context & workspace footprint",
        "tools": "可用能力（MCP 工具）" if zh else "Available capabilities (MCP tools)",
        "advice": "行动建议" if zh else "Actionable advice",
        "none": "无" if zh else "none",
        "chain_ok": "校验通过" if zh else "verified",
        "chain_bad": "校验异常" if zh else "broken",
        "chain_na": "暂无记录" if zh else "no events",
        "heat_less": "少" if zh else "less", "heat_more": "多" if zh else "more",
        "footer": ("T0数据洞察 · 由 render_insight.py 离线生成 · 本地数据 · 零网络 · 零凭据 · 零遥测" if zh else
                   "T0 Data Insight · generated offline by render_insight.py · local data · zero network · zero credentials · zero telemetry"),
    }
    s = d["summary"]
    prof = s.get("profile") or {}
    sec = d["sec"] or {}
    ws = sec.get("workspace") or {}
    src = sec.get("source") or {}
    risk_cls = {"low": "ok", "medium": "mid", "high": "bad"}.get(d["risk"], "mid")
    chain_txt = L["chain_ok"] if d["chain_good"] else (L["chain_na"] if not d["chain_total"] else L["chain_bad"])
    chain_cls = "ok" if d["chain_good"] else ("mid" if not d["chain_total"] else "bad")

    kpi = f"""
    <section class="kpis">
      <div class="kpi hero"><div class="k-lab">{esc(L['score'])}</div><div class="k-num">{d['score']}<span>/100</span></div>
        <div class="ring" style="--p:{d['score']}"><span>{d['score']}</span></div></div>
      <div class="kpi"><div class="k-lab">{esc(L['pass'])}</div><div class="k-num ok-txt">{d['pass']}</div></div>
      <div class="kpi"><div class="k-lab">{esc(L['warn'])}</div><div class="k-num mid-txt">{d['warn']}</div></div>
      <div class="kpi"><div class="k-lab">{esc(L['fail'])}</div><div class="k-num bad-txt">{d['fail']}</div></div>
      <div class="kpi"><div class="k-lab">{esc(L['evidence'])}</div><div class="k-num">{d['ev_ok']}<span>/{d['ev_total']}</span></div></div>
      <div class="kpi"><div class="k-lab">{esc(L['risk'])}</div><div class="k-num {risk_cls}-txt">{esc(d['risk'].upper())}</div></div>
      <div class="kpi"><div class="k-lab">{esc(L['chain'])}</div><div class="k-num {chain_cls}-txt">{chain_txt}</div>
        <div class="k-sub">{d['chain_ok']}/{d['chain_total']} events</div></div>
      <div class="kpi"><div class="k-lab">{esc(L['verdict'])}</div><div class="k-verdict">{esc(s.get('summary') or '-')}</div>
        <div class="k-sub">{esc((prof.get('label') if zh else (prof.get('labelEn') or prof.get('label'))) or prof.get('key') or '-')} · {esc(prof.get('status') or '-')}</div></div>
    </section>"""

    dims_html = "".join(f"""
      <div class="dim"><div class="dim-h"><b>{esc(m['name'])}</b><span>{m['pct']}%</span></div>
        <div class="bar"><i class="ok" style="width:{round(100*m['pass']/max(1,m['pass']+m['warn']+m['fail']),1)}%"></i><i class="mid" style="width:{round(100*m['warn']/max(1,m['pass']+m['warn']+m['fail']),1)}%"></i><i class="bad" style="width:{round(100*m['fail']/max(1,m['pass']+m['warn']+m['fail']),1)}%"></i></div>
        <div class="dim-s"><span class="ok-txt">{m['pass']} pass</span> · <span class="mid-txt">{m['warn']} warn</span> · <span class="bad-txt">{m['fail']} fail</span></div></div>"""
                            for m in d["dims"])

    bad_rows = [r for r in d["rows"] if str(r.get("status") or "").strip().lower() in ("fail", "warn")]
    bad_rows = (bad_rows[:24])
    an_html = "".join(f"""
      <tr><td><span class="pill {esc(str(r.get('status') or '').lower())}">{esc(r.get('status'))}</span></td>
        <td>{esc(r.get('dimension') or '')}</td><td>{esc(r.get('item') or r.get('name') or '')}</td>
        <td class="mono">{esc(r.get('measured') or r.get('detail') or '')}</td></tr>""" for r in bad_rows) or \
             f'<tr><td colspan="4" class="muted">{esc(L["none"])}</td></tr>'

    if d["trend"]:
        mx = max([t["pass"] + t["warn"] + t["fail"] for t in d["trend"]] + [1])
        bars = "".join(f"""
          <div class="tbar" title="{esc(t['date'])} seq={esc(t['seq'])} pass={t['pass']} warn={t['warn']} fail={t['fail']} risk={esc(t['risk'])}">
            <div class="stack" style="height:{round(100*(t['pass']+t['warn']+t['fail'])/mx,1)}%">
              <i class="bad" style="flex:{max(t['fail'],0)}"></i><i class="mid" style="flex:{max(t['warn'],0)}"></i><i class="ok" style="flex:{max(t['pass'],0)}"></i>
            </div></div>""" for t in d["trend"])
        legend = f'<span class="lg"><i class="dot ok"></i>{esc(L["pass"])}</span><span class="lg"><i class="dot mid"></i>{esc(L["warn"])}</span><span class="lg"><i class="dot bad"></i>{esc(L["fail"])}</span>'
    else:
        bars, legend = f'<div class="muted">{esc(L["none"])}</div>', ""

    cell_cls = ["lv0", "lv1", "lv2", "lv3", "lv4"]
    heat_html = "".join(
        '<div class="hcol">' + "".join(
            f'<i class="{cell_cls[lv]}" title="{iso} · {n}"></i>' for (dt, n, lv) in col for iso in [dt.isoformat()])
        + "</div>" for col in d["heat"])

    src_bits = []
    for k in ("networkImports", "dynamicExec", "subprocess", "credentialLiterals"):
        if k in src:
            v = src.get(k)
            src_bits.append(f"<span class='chip'>{esc(k)}: {esc(v if not isinstance(v, list) else len(v))}</span>")
    findings_html = ""
    for f in (ws.get("findings") or [])[:8]:
        t = f.get("type") or f.get("kind") or ""
        m = f.get("matched") or f.get("preview") or f.get("file") or ""
        sev = f.get("severity") or ""
        findings_html += f"<li><span class='pill {esc(sev)}'>{esc(sev)}</span> {esc(t)} <span class='mono'>{esc(m)}</span></li>"
    findings_html = f"<ul class='flist'>{findings_html}</ul>" if findings_html else f"<div class='muted'>{esc(L['none'])}</div>"

    ctx = d["ctx"] or {}
    ctx_chips = "".join(f"<span class='chip'>{esc(k)}: {esc(v)}</span>" for k, v in ctx.items()) or \
                f"<span class='muted'>{esc(L['none'])}</span>"
    tools_html = "".join(f"<span class='tool'>{esc(t)}</span>" for t in TOOLS)
    advice_html = "".join(f"<li>{esc(a['zh'] if zh else a['en'])}</li>" for a in d["advice"])

    return f"""<!DOCTYPE html>
<html lang="{'zh-CN' if zh else 'en'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(prof.get('key') or 'workspace')} · {esc(L['title'])}</title>
<style>
:root{{--bg:#f3f6fb;--card:#fff;--ink:#132038;--muted:#6b7a90;--line:#e3e9f2;--ok:#0aa77a;--mid:#e6a23c;--bad:#d9534f;--brand:#1a4480;--accent:#00b389;--soft:#7fb3f5}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",Segoe UI,sans-serif}}
.wrap{{max-width:1440px;margin:0 auto;padding:22px 22px 40px}}
header{{display:flex;align-items:center;gap:14px;margin-bottom:18px}}
.logo{{width:44px;height:44px;border-radius:12px;background:var(--brand);display:grid;place-items:center;color:#fff;font-weight:700}}
h1{{font-size:20px;margin:0}} .sub{{color:var(--muted);font-size:12px}}
.meta{{margin-left:auto;color:var(--muted);font-size:12px;text-align:right}}
section{{margin-bottom:16px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 14px;position:relative;min-height:86px}}
.k-lab{{font-size:12px;color:var(--muted)}} .k-num{{font-size:26px;font-weight:700;margin-top:2px}} .k-num span{{font-size:13px;color:var(--muted);font-weight:500}}
.k-sub{{font-size:11px;color:var(--muted);margin-top:2px}} .k-verdict{{font-weight:600;margin-top:4px;font-size:13px}}
.kpi.hero{{background:linear-gradient(135deg,#1a4480,#0f2f5c);color:#fff;border:0}}
.kpi.hero .k-lab{{color:#bcd3f5}} .kpi.hero .k-sub{{color:#bcd3f5}}
.ring{{position:absolute;right:12px;top:12px;width:56px;height:56px;border-radius:50%;background:conic-gradient(#00d6a3 calc(var(--p)*1%),rgba(255,255,255,.18) 0);display:grid;place-items:center}}
.ring span{{display:none}}
.grid2{{display:grid;grid-template-columns:1.25fr 1fr;gap:16px}}
.grid2b{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}}
.card h2{{font-size:14px;margin:0 0 10px;display:flex;align-items:center;gap:8px}}
.card h2::before{{content:"";width:4px;height:14px;border-radius:2px;background:var(--accent)}}
.dim{{margin-bottom:11px}} .dim-h{{display:flex;justify-content:space-between;font-size:12.5px}}
.bar{{height:9px;background:#eef2f8;border-radius:99px;overflow:hidden;display:flex;margin:4px 0 2px}}
.bar i{{display:block;height:100%}} .bar .ok,.dot.ok,.lv3,.lv4{{background:var(--ok)}} .bar .mid,.dot.mid{{background:var(--mid)}} .bar .bad,.dot.bad{{background:var(--bad)}}
.dim-s{{font-size:11px;color:var(--muted)}}
table{{width:100%;border-collapse:collapse;font-size:12px}} th,td{{text-align:left;padding:6px 6px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{color:var(--muted);font-weight:600;font-size:11.5px}} .mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:#3c4a63;word-break:break-all}}
.pill{{display:inline-block;padding:1px 8px;border-radius:99px;font-size:11px;font-weight:600;background:#eef2f8;color:#4a5a73}}
.pill.fail,.pill.high{{background:#fde8e7;color:#b4362f}} .pill.warn,.pill.medium{{background:#fdf3e2;color:#9b6a10}} .pill.pass,.pill.low{{background:#e2f6ef;color:#087a5a}}
.ok-txt{{color:var(--ok)}} .mid-txt{{color:#b0771a}} .bad-txt{{color:#b4362f}} .muted{{color:var(--muted)}}
.trend{{display:flex;align-items:flex-end;gap:4px;height:130px;padding-top:6px}}
.tbar{{flex:1;min-width:6px;height:100%;display:flex;align-items:flex-end}}
.stack{{width:100%;display:flex;flex-direction:column-reverse;border-radius:4px 4px 2px 2px;overflow:hidden}}
.stack i{{display:block}} .lg{{font-size:11.5px;color:var(--muted);margin-left:10px}} .dot{{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:4px}}
.heat{{display:flex;gap:4px}} .hcol{{display:flex;flex-direction:column;gap:4px}}
.heat i{{width:13px;height:13px;border-radius:3px;display:block}} .lv0{{background:#eaf0f8}} .lv1{{background:#c9e9de}} .lv2{{background:#9fdcc6}} .lv3{{background:#41c49f}} .lv4{{background:#0aa77a}}
.chips{{display:flex;flex-wrap:wrap;gap:6px}} .chip{{background:#f1f5fb;border:1px solid var(--line);border-radius:8px;padding:3px 8px;font-size:11.5px}}
.tool{{background:#edf3fc;color:#20477f;border-radius:8px;padding:3px 9px;font-size:11.5px;font-family:ui-monospace,Menlo,monospace}}
.flist{{margin:0;padding:0;list-style:none}} .flist li{{padding:3px 0;font-size:12px;border-bottom:1px dashed var(--line)}}
ol.advice{{margin:0;padding-left:18px}} ol.advice li{{margin-bottom:6px}}
footer{{color:var(--muted);font-size:11px;margin-top:18px;text-align:center}}
@media (max-width:1000px){{.kpis{{grid-template-columns:repeat(2,1fr)}}.grid2,.grid2b{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<header><div class="logo">T0</div><div><h1>{esc(L['title'])}</h1><div class="sub">{esc(L['sub'])}</div></div>
<div class="meta">{esc(s.get('locale') or 'zh')} · {esc(s.get('elapsed', '-'))}s · allways-insight/1</div></header>
{kpi}
<section class="grid2">
  <div class="card"><h2>{esc(L['dims'])}</h2>{dims_html}</div>
  <div class="card"><h2>{esc(L['incoming'])}</h2><div class="trend">{bars}</div><div style="margin-top:6px">{legend}</div>
    <h2 style="margin-top:14px">{esc(L['incoming2'])}</h2><div class="heat">{heat_html}</div>
    <div class="sub" style="margin-top:4px">{esc(L['heat_less'])} ◻ → ◼ {esc(L['heat_more'])}</div></div>
</section>
<section class="card"><h2>{esc(L['anomaly'])}</h2>
<table><thead><tr><th>status</th><th>dimension</th><th>item</th><th>measured</th></tr></thead><tbody>{an_html}</tbody></table></section>
<section class="grid2b">
  <div class="card"><h2>{esc(L['security'])}</h2>
    <div class="chips" style="margin-bottom:8px">
      <span class="pill {esc(d['risk'])}">{esc(d['risk'].upper())}</span>
      <span class="chip">source ok: {esc(src.get('ok', '-'))}</span>
      {''.join(src_bits)}
      <span class="chip">workspace findings: {esc(ws.get('findingCount', 0))}</span>
      <span class="chip">files scanned: {esc(ws.get('filesScanned', '-'))}</span>
      <span class="chip">bytes: {esc(ws.get('bytesScanned', '-'))}</span>
    </div>{findings_html}</div>
  <div class="card"><h2>{esc(L['ctx'])}</h2><div class="chips">{ctx_chips}</div>
    <h2 style="margin-top:14px">{esc(L['tools'])}</h2><div class="chips">{tools_html}</div>
    <h2 style="margin-top:14px">{esc(L['advice'])}</h2><ol class="advice">{advice_html}</ol></div>
</section>
<footer>{esc(L['footer'])}</footer>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workspace")
    ap.add_argument("--out", default="T0数据洞察_全景洞察.html")
    ap.add_argument("--locale", choices=["zh", "en"], default=None)
    a = ap.parse_args()
    ws = os.path.abspath(a.workspace)
    if not os.path.isdir(ws):
        print("workspace not found", file=sys.stderr); return 2
    summary = load_json(os.path.join(ws, "_six_check_summary.json"))
    if not isinstance(summary, dict):
        print("missing _six_check_summary.json — run six_check first", file=sys.stderr); return 2
    out = a.out if os.path.isabs(a.out) else os.path.join(ws, a.out)
    out = os.path.abspath(out)
    if not out.startswith(ws + os.sep):
        print("output must stay inside workspace", file=sys.stderr); return 2
    events = load_jsonl(os.path.join(ws, "六相符_审计日志.jsonl"))
    ctxdir = os.path.join(ws, ".allways_ctx")
    ctx_info = {}
    if os.path.isdir(ctxdir):
        n, b = 0, 0
        for root, _, fs in os.walk(ctxdir):
            for fn in fs:
                n += 1
                try: b += os.path.getsize(os.path.join(root, fn))
                except OSError: pass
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
    d = compute(summary, events, ws, ctx_info)
    locale = a.locale or summary.get("locale") or "zh"
    html_out = render(d, locale)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(json.dumps({"out": out, "bytes": len(html_out.encode("utf-8")), "score": d["score"],
                      "pass": d["pass"], "warn": d["warn"], "fail": d["fail"],
                      "chain": [d["chain_ok"], d["chain_total"]], "risk": d["risk"],
                      "heat_days": sum(1 for col in d["heat"] for _, n, _ in col if n)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
