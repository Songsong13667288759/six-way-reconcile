#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render a self-contained HTML dashboard from _six_check_summary.json.

Cross-industry: the universal six-way layout stays constant; the active industry
profile is shown as a badge and drives ledger names and platform API suggestions
(`ledgers` / `ledgersEn`, `p0`–`p2` / `p0En`–`p2En`) so music is clearly one
category among many. The English dashboard reads only English profile fields.
Version comes from the summary.
"""
import argparse
import html
import json
import os
import sys

p = argparse.ArgumentParser()
p.add_argument("workspace", nargs="?", default=".")
p.add_argument("--locale", choices=("zh", "en", "bilingual"), default="zh")
p.add_argument("--output", default="六相符_看板.html", help="Output HTML filename inside workspace")
A = p.parse_args()
BASE = os.path.abspath(A.workspace)
SUM = os.path.join(BASE, "_six_check_summary.json")
if not os.path.isfile(SUM):
    raise SystemExit("Run six_check.py first to generate _six_check_summary.json")

d = json.load(open(SUM, encoding="utf-8"))
esc = lambda x: html.escape(str(x))
rows = d.get("rows", [])
layers = d.get("layers", {})
acc = d.get("account", {})
en_mode = A.locale == "en"
bi = A.locale == "bilingual"
industry = d.get("industry", "universal")
ind_label = d.get("industry_label", industry)
VERSION = str(d.get("plugin_version") or "")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# v8.6.2: optional "one-click update" control (opt-in click only; the page itself
# stays offline). Degrades silently if updater.py is absent from this copy.
_MODULES = os.path.join(ROOT, "modules")
if _MODULES not in sys.path:
    sys.path.insert(0, _MODULES)
try:
    import updater as UPDATER
except Exception:  # pragma: no cover - stripped deployment
    UPDATER = None
try:
    with open(os.path.join(ROOT, "profiles", "industries.json"), encoding="utf-8") as _f:
        PROFILES = json.load(_f)
except (OSError, ValueError):
    PROFILES = {}
UNI = PROFILES.get("universal", {})
PROF = (PROFILES.get("industries", {}) or {}).get(industry) or UNI

DIM_EN = {
    "一 · 账号连接": "1 · Connection", "二 · 实体索引": "2 · Entity Index",
    "三 · 资产实物": "3 · Asset Integrity", "四 · 清单报表": "4 · Reports",
    "五 · 口径分层": "5 · Scope Layers", "六 · 内容权属": "6 · Ownership",
}
SUM_EN = {
    "T0结清，T0结算，T0数据六维互证数据洞察": "T0 cleared, T0 settled, six-dimensional T0 data insight cross-verified",
    "T0结清，T0结算，T0数据六维互证数据洞察（含已知边界）": "Reconciled with known boundaries",
    "存在不符项，需处理": "Variances require action",
}

TITLE = "Real-Time Six-Way Reconcile Board" if en_mode else "实时清 · 实时结 · T0结清，T0结算，T0数据六维互证数据洞察"
SUB = (f"AllWays Reconcile Board v{VERSION} · Cross-Industry Overseas Release Grade · Industry profile: {industry}") if en_mode else \
      (f"AllWays Reconcile Board v{VERSION} · 跨行业海外发行级 · 适用行业：" + f"{ind_label}（{industry}）")
HEADLINE = "Ledger-to-ledger · Ledger-to-asset · Evidence-backed" if en_mode else "账账相符 · 账实相符 · 凭证可解释"
DESC = ("Universal six-way core — connection, entity index, asset integrity, reports, scope layers, "
        "ownership & compliance. Any industry plugs in via configuration; music is the first verified category. "
        "No fabricated data, no unverified platform capability claims.") if en_mode else \
       ("通用T0结清，T0结算，T0数据六维互证数据洞察内核 —— 账号连接、实体索引、资产实物、清单报表、口径分层、内容权属；"
        "任意行业通过配置接入，音乐是首个已验证类别。不伪造数据、不把平台侧未开放的能力写成已生效。")
K1 = "persisted files / size" if en_mode else "全量落盘文件 / 体积"
K2 = "registered asset entries" if en_mode else "资产登记条目"
K3 = "scope layers (no double count)" if en_mode else "口径分层（不重复计数）"
K4 = "reconciled dimensions" if en_mode else "T0结清，T0结算，T0数据六维互证数据洞察通过维度"
SIX = "Six-Way Cross-Verification" if en_mode else "T0结清，T0结算，T0数据六维互证数据洞察 · 六维账账与账实互证"
LOGIC = "Financial Logic · Four Ledgers × Four Layers" if en_mode else "财务逻辑 · 四账 × 四层"
FLOW = ("Real-Time Clear (idempotent events · reversal) → Reconcile (six-way) → "
        "Real-Time Settle (persist & write-back) → Evidence (100% variance explained)") if en_mode else \
       "实时清（幂等事件归集 · 异常冲正） → 对账（六维互证） → 实时结（秒级落盘回写） → 凭证（差异 100% 可解释）"
APIS = "Platform Interface Recommendations (P0–P2, industry-agnostic)" if en_mode else "平台接口建议（P0–P2，跨行业通用）"
ACCEPT = ("Acceptance: six-way PASS 100% · event-to-persist P95 < 1s · duplicate charges 0 · "
          "variances 0 or 100% evidenced.") if en_mode else \
         "验收口径：T0结清，T0结算，T0数据六维互证数据洞察 PASS 100% · 事件到落盘 P95 小于 1s · 重复扣费 0 · 账实差异 0 或 100% 有凭证解释。"
BOUND = ("Boundary: one-command second-level verification is supported locally; event-driven auto-persistence "
         "requires platform event stream, inventory and entitlement ledger APIs. Every industry shares the same "
         "honest boundary statement.") if en_mode else \
        "边界声明：可做到一键秒级复核已落盘数据与增量发现；平台事件驱动的新增对象自动秒级落盘，需平台开放只读事件流、全量对象与资产清单、逐笔权益账本接口后方能达成。各行业共用同一诚实边界口径。"
AUDIT = "Tamper-evident chained SHA-256 audit log · offline verifiable via verify_audit.py" if en_mode else \
        "防篡改链式 SHA-256 审计日志 · 可用 verify_audit.py 离线验证"
SUMMARY = SUM_EN.get(d.get("summary", ""), d.get("summary", "")) if en_mode else d.get("summary", "")
STATUS = str(d.get("industry_status") or "")
DET = d.get("detection") or {}
SEC = d.get("security") or {}
_sec_ws = SEC.get("workspace") or {}
_sec_sev = _sec_ws.get("bySeverity") or {}
SEC_LEVEL = str(SEC.get("riskLevel") or "") if SEC else ""
if en_mode:
    STATUS_NOTE = (f" · profile status: {STATUS}" if STATUS else "") + \
                  (f" · detected by {DET.get('method')} (score {DET.get('score', '—')})" if DET else "")
    if DET.get("ambiguous"):
        STATUS_NOTE += " · AMBIGUOUS candidates: " + ", ".join(str(x) for x in (DET.get("candidates") or []))
    if SEC_LEVEL:
        STATUS_NOTE += f" · security posture: {SEC_LEVEL}"
    BANNERS = []
    if d.get("redacted"):
        BANNERS.append("REDACTED: all entity keys are masked (hash-prefix tokens) in this report.")
    if d.get("sample"):
        BANNERS.append("SAMPLE DATA: this run is marked as sample mode and is not a production reconciliation.")
    if SEC_LEVEL and SEC_LEVEL != "low":
        BANNERS.append("SECURITY CHECK: risk " + SEC_LEVEL.upper() + f" (high {_sec_sev.get('high', 0)} / medium {_sec_sev.get('medium', 0)} / low {_sec_sev.get('low', 0)}) — masked findings only; run security_audit or --security-report for details.")
else:
    STATUS_NOTE = (f" · 配置状态：{STATUS}" if STATUS else "") + \
                  (f" · 识别方式：{DET.get('method')}（分值 {DET.get('score', '—')}）" if DET else "")
    if DET.get("ambiguous"):
        STATUS_NOTE += " · 候选歧义：" + "、".join(str(x) for x in (DET.get("candidates") or []))
    if SEC_LEVEL:
        STATUS_NOTE += f" · 安全体检：{SEC_LEVEL}"
    BANNERS = []
    if d.get("redacted"):
        BANNERS.append("已脱敏：本报告内全部实体主键均已掩码（哈希前缀令牌）。")
    if d.get("sample"):
        BANNERS.append("样例数据：本次运行标记为样例模式，不构成生产对账结论。")
    if SEC_LEVEL and SEC_LEVEL != "low":
        BANNERS.append("网络安全体检：风险 " + SEC_LEVEL.upper() + f"（高危 {_sec_sev.get('high', 0)} / 中危 {_sec_sev.get('medium', 0)} / 低危 {_sec_sev.get('low', 0)}）；仅列掩码结果，运行 security_audit 或 --security-report 查看详情。")
BANNER_HTML = "".join(f'<div class="banner">{esc(b)}</div>' for b in BANNERS)

color = {"PASS": "#00A87A", "WARN": "#D97706", "FAIL": "#DC2626"}
bg = {"PASS": "#E6F9F3", "WARN": "#FEF3C7", "FAIL": "#FEE2E2"}

cards = []
for r in rows:
    st = r["status"]
    dim = DIM_EN.get(r["dimension"], r["dimension"]) if en_mode else r["dimension"]
    if bi:
        dim = f"{r['dimension']} / {DIM_EN.get(r['dimension'], '')}"
    cards.append(f"""
      <div class="card">
        <div class="card-head"><span class="dim">{esc(dim)}</span><span class="pill" style="color:{color.get(st,'#64748B')};background:{bg.get(st,'#F1F5F9')}">{esc(st)}</span></div>
        <div class="item">{esc(r['item'])}</div>
        <div class="measured">{esc(r['measured'])}</div>
        <div class="note">{esc(r['note'])}</div>
      </div>""")

DEFAULT_LEDGERS_ZH = ["权益账", "业务对象账", "资产账", "合规账"]
DEFAULT_LEDGERS_EN = ["Entitlement Ledger", "Entity Ledger", "Asset Ledger", "Compliance Ledger"]
LEDGER_DESC_ZH = [
    "可用 / 赠送 / 冻结 · 逐笔流水 · 冲正凭证",
    "创建 / 删除 / 状态机 · 主键 ID",
    "任意资产类型 · SHA 与跨端映射",
    "权属预检 · 审核状态 · 整改留痕",
]
LEDGER_DESC_EN = [
    "Available / granted / frozen · event ledger · reversal evidence",
    "Create / delete / state machine · primary keys",
    "Any asset type · SHA and cross-platform mapping",
    "Rights pre-check · review state · remediation trail",
]
if en_mode:
    names = (PROF.get("ledgersEn") or UNI.get("ledgersEn") or DEFAULT_LEDGERS_EN)[:4]
    names = names + DEFAULT_LEDGERS_EN[len(names):4]
    ledgers = [(names[i], LEDGER_DESC_EN[i]) for i in range(4)]
else:
    names = (PROF.get("ledgers") or UNI.get("ledgers") or DEFAULT_LEDGERS_ZH)[:4]
    names = names + DEFAULT_LEDGERS_ZH[len(names):4]
    ledgers = [(names[i], LEDGER_DESC_ZH[i]) for i in range(4)]
ledger_html = "".join(
    f'<div class="ledger"><div class="lname">{esc(a)}</div><div class="ldesc">{esc(b)}</div></div>'
    for a, b in ledgers)

apis = []
if en_mode:
    for prefix, key in (("P0", "p0En"), ("P1", "p1En"), ("P2", "p2En")):
        for i, txt in enumerate((PROF.get(key) or UNI.get(key) or []), 1):
            apis.append((f"{prefix}-{i}", txt))
    if not apis:
        apis = [
            ("P0-1", "Read-only event stream / Webhook: entity create, delete, state change, entitlement movement, artifact ready"),
            ("P1-1", "Cross-platform mapping API: key <-> portal entry <-> external object <-> derived task"),
            ("P2-1", "Sync idempotency: globally unique event IDs, replay-safe without duplicate charges or rows"),
        ]
else:
    for prefix, key in (("P0", "p0"), ("P1", "p1"), ("P2", "p2")):
        items = PROF.get(key) or UNI.get(key) or []
        for i, txt in enumerate(items, 1):
            apis.append((f"{prefix}-{i}", txt))
    if not apis:
        apis = [("P0-1", "只读事件流 / Webhook"), ("P1-1", "跨端资产映射 API"), ("P2-1", "同步幂等与去重")]
api_html = "".join(
    f'<div class="api-row"><span class="tag">{esc(a)}</span><span>{esc(b)}</span></div>'
    for a, b in apis)

if UPDATER is not None:
    _uloc = "en" if en_mode else "zh"
    UPD_BTN = UPDATER.update_button_html(_uloc, "upd-btn")
    UPD_DIALOG = UPDATER.update_dialog_html(_uloc, version=VERSION or "0.0.0")
    UPD_CSS = UPDATER.DASH_UPDATE_CSS
    UPD_JS = UPDATER.UPDATE_JS
else:
    UPD_BTN = UPD_DIALOG = UPD_CSS = UPD_JS = ""

doc = f"""<!DOCTYPE html>
<html lang="{'en' if en_mode else 'zh-CN'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(TITLE)} · {esc(d['now'])}</title>
<style>
:root{{--ink:#0F172A;--muted:#64748B;--line:#E5E7EB;--blue:#2563EB;--green:#00A87A;--bg:#F8F9FA}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}}
.wrap{{max-width:1200px;margin:0 auto;padding:36px 28px 60px}}
.head{{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}}
h1{{margin:0 0 8px;font-size:32px;letter-spacing:-.02em}}
.sub{{color:var(--muted);font-size:14px;line-height:22px}}
.badge{{padding:10px 16px;border-radius:10px;background:#E6F9F3;color:var(--green);font-weight:700;font-size:14px;white-space:nowrap}}
.ind{{display:inline-block;margin-top:8px;padding:4px 10px;border-radius:999px;background:#EFF6FF;color:var(--blue);font-size:12px;font-weight:700}}
.hero{{margin-top:26px;padding:28px 32px;border-radius:16px;background:#fff;border:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap}}
.big{{font-size:72px;font-weight:800;color:var(--blue);line-height:1;font-variant-numeric:tabular-nums}}
.unit{{color:var(--muted);font-size:14px;margin-top:6px}}
.hero-r{{flex:1;min-width:280px}}
.hero-r h2{{margin:0 0 8px;font-size:20px}}
.hero-r p{{margin:0;color:var(--muted);font-size:13px;line-height:20px}}
.kpis{{margin-top:20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px}}
.kpi .n{{font-size:26px;font-weight:800;color:var(--blue);font-variant-numeric:tabular-nums}}
.kpi .l{{margin-top:6px;color:var(--muted);font-size:12px}}
section{{margin-top:34px}}
h3{{margin:0 0 16px;font-size:19px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px}}
.card-head{{display:flex;justify-content:space-between;align-items:center;gap:10px}}
.dim{{font-weight:700;font-size:15px}}
.pill{{padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700}}
.item{{color:var(--blue);font-size:12px;margin-top:8px;font-weight:600}}
.measured{{margin-top:8px;font-size:13px;line-height:20px}}
.note{{margin-top:6px;color:var(--muted);font-size:12px;line-height:18px}}
.ledgers{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}}
.ledger{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px}}
.lname{{font-weight:700;color:var(--blue);font-size:15px}}
.ldesc{{color:var(--muted);font-size:12px;line-height:18px;margin-top:6px}}
.flow{{margin-top:14px;padding:16px;border-radius:12px;background:#E6F9F3;color:var(--ink);font-weight:600;font-size:13px;text-align:center;line-height:22px}}
.api-row{{display:flex;gap:14px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin-bottom:8px;font-size:13px;line-height:20px}}
.tag{{min-width:52px;font-weight:800;color:var(--blue);font-family:ui-monospace,Menlo,monospace}}
.foot{{margin-top:30px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px;color:var(--muted);font-size:12px;line-height:20px}}
.foot strong{{color:var(--ink)}}
.banner{{margin-top:10px;padding:8px 12px;border-radius:8px;background:#FEF3C7;color:#92400E;font-size:12px;font-weight:600}}
{UPD_CSS}</style></head><body><div class="wrap">
<div class="head">
  <div><h1>{esc(TITLE)}</h1>
  <div class="sub">{esc(SUB)}{esc(STATUS_NOTE)}</div>
  <div class="sub">Check at {esc(d['checked_at'])} · <code>{esc(d['base'])}</code></div>
  <span class="ind">{'Industry' if en_mode else '行业'}: {esc(industry)} · {esc(ind_label)}</span></div>
  <div class="head-r"><div class="badge">{esc(SUMMARY)} · PASS {d['pass']} / WARN {d['warn']} / FAIL {d['fail']}</div>{UPD_BTN}</div>
</div>{BANNER_HTML}
<div class="hero">
  <div><div class="big">{d['elapsed']}</div><div class="unit">{'s / one-command check' if en_mode else '秒 / 一键六维复核'}</div></div>
  <div class="hero-r"><h2>{esc(HEADLINE)}</h2>
  <p>{esc(DESC)} {('Account: ' + esc(acc.get('nickname','')) + ' · balance ' + esc(acc.get('availablePoints','—'))) if acc else ''}</p></div>
</div>
<div class="kpis">
  <div class="kpi"><div class="n">{d['file_total']} / {d['size_mb']} MB</div><div class="l">{esc(K1)}</div></div>
  <div class="kpi"><div class="n">{d['asset_total']}</div><div class="l">{esc(K2)}</div></div>
  <div class="kpi"><div class="n">A {layers.get('A',0)} / B3 {layers.get('B3',0)} / C {layers.get('C',0)} / D {layers.get('D',0)}</div><div class="l">{esc(K3)}</div></div>
  <div class="kpi"><div class="n">{d['pass']} / {len(rows)}</div><div class="l">{esc(K4)}</div></div>
</div>
<section><h3>{esc(SIX)}</h3><div class="grid">{''.join(cards)}</div></section>
<section><h3>{esc(LOGIC)}</h3><div class="ledgers">{ledger_html}</div>
<div class="flow">{esc(FLOW)}</div></section>
<section><h3>{esc(APIS)}</h3>{api_html}</section>
<div class="foot"><strong>{esc(ACCEPT)}</strong><br>
{esc(BOUND)}<br>{esc(AUDIT)}</div>
</div>{UPD_DIALOG}
<script>{UPD_JS}</script></body></html>"""

out = os.path.join(BASE, os.path.basename(A.output))
if os.path.commonpath([os.path.realpath(BASE), os.path.realpath(out)]) != os.path.realpath(BASE):
    raise SystemExit("Output path escapes workspace root")
open(out, "w", encoding="utf-8").write(doc)
print("DASHBOARD", out, round(len(doc) / 1024, 1), "KB", "locale=" + A.locale, "industry=" + industry)
