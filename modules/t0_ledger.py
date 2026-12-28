#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T0 Clearing, T0 Settlement & Six T0 Data-Insight Ledgers (v8.4 LLM / Token naming).

Upgrades the classic bank-accounting doctrine "日清月结" (daily clearing,
monthly settlement, six-way tie-out) to T0, using the mainstream LLM-vendor /
Token-statistics vocabulary (OpenAI, Anthropic, Gemini, DeepSeek usage fields)
and the DSH-ecosystem statistics panels (Billion Context, DSH context,
Better Sidebar, DSH market) for every ledger name:

  日清 → T0清 : intraday idempotent clearing (dedupe by event_id, same-day
                  reversal, deterministic clear batch T0C-YYYYMMDD-xxxxxxxx)
  月结 → T0结 : same-business-day settlement, per-account / per-batch tie-out,
                  chained settlement vouchers (T0V-...)
  T0结清，T0结算，T0数据六维互证数据洞察   → T0 六本数据洞察账本 (new key | legacy alias in brackets):
      1. Token 消耗账   Token Consumption Ledger     [token_consumption | event]     账账相符·总账
      2. Token 清分账   Token Breakdown Ledger       [token_breakdown | clear]       账账相符·明细
      3. 费用结算账     Cost Settlement Ledger       [cost_settlement | settle]      账款相符
      4. 配额头寸账     Quota Position Ledger        [quota_position | position]     账实相符
      5. 调用凭证账     Call Voucher Ledger          [call_voucher | voucher]        账据相符
      6. 未归属差异账   Unattributed Variance Ledger [unattributed_variance | variance] 账表相符
  + 其他数据六本账相符 (内外账相符): other ledger pairs declared in ``t0_ledgers.json``
    and evaluated by the bundled declarative ``reconcile_rules`` engine. Pairs may be
    organised into four six-ledger families, each named after a DSH-style stats panel:
      token_mix   Token 构成六本账 (Token 统计)  input_tokens / output_tokens / tool_tokens /
                                                  cache_read_tokens / cache_write_tokens / unattributed
      latency     耗时六本账 (耗时统计)           model_wait / thinking_time / output_time /
                                                  tool_args_time / tool_exec_time / other_overhead
      invocation  调用六本账 (调用统计)           sessions / turns / model_calls / tool_calls /
                                                  skill_loads / command_runs
      cost        费用六本账 (费用统计)           input_cost / output_cost / cache_read_cost /
                                                  cache_write_cost / tool_cost / cost_variance

Schema ``allways-t0-ledgers/1`` for the other-ledger config (``groups`` optional, slots
reference ``pairs[].id``; a missing slot is evidence-gated to WARN, never a fake PASS)::

    {"schema": "allways-t0-ledgers/1",
     "pairs": [{"id": "orders_receipts", "name": "订单 ↔ 收款", "nameEn": "Orders vs receipts",
                "left":  {"file": "t0_orders.csv",   "key": ["order_id"], "amount": "amount"},
                "right": {"file": "t0_receipts.csv", "key": ["order_id"], "amount": "amount"},
                "tol": 0.01}],
     "groups": [{"id": "token_mix", "slots": {"input_tokens": "token_mix_input_tokens", ...}}]}

Inputs (CSV / XLSX; events may also be JSONL), auto-discovered in the workspace
unless passed explicitly:
  - events       t0_events.* / t0_event*.* / 事件流水*.* / t0_流水*.* (required)
  - settlements  t0_settlements.* / t0_settlement*.* / 结算流水*.*
  - balances     t0_balance*.* / t0_balances.* / t0_头寸*.* / 头寸余额*.*
  - explanations t0_explanations.* (key -> reason: a variance with an explanation
                 is downgraded from blocking to a explained note)
  - ledgers      t0_ledgers.json / t0_other*.json / other_ledgers*.json

Event columns (bilingual aliases accepted): event_id, ts, account, amount,
direction (credit/debit or 收/付, 入/出, 贷/借, 增/减; omitted -> signed amount),
biz_id, reversal_of, kind, currency.
Settlement columns: settle_id, ts, account, amount, optional batch (when every
valid line carries a batch, tie-out is per account + clearing batch).
Balance columns: account, opening, closing (declared balance).

Boundaries: offline, stdlib only, read-only on inputs; Decimal arithmetic to the
cent; deterministic batch/voucher ids; the voucher chain is tamper-evident, not a
legal invoice; clearing/settlement here means *record* reconciliation — no money
is moved, no platform API is called, no event stream is fabricated. Missing
evidence yields WARN (settlement/balance/other ledgers unverified), never a fake
PASS. Exit codes: 0 ok; 1 FAIL (or WARN under --strict); 2 bad workspace/args.

Usage:
  python3 modules/t0_ledger.py <workspace> [--events F] [--settlements F]
      [--balances F] [--ledgers F] [--explanations F] [--locale zh|en]
      [--redact] [--sample] [--strict] [--no-audit] [--json]
      [--init-sample] [--only-init]
"""
import argparse
import csv
import datetime
import fnmatch
import hashlib
import json
import os
import re
import sys
import time
import uuid
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
try:
    import xlsx_lite
except Exception:  # pragma: no cover
    xlsx_lite = None
try:
    import reconcile_rules as RR
except Exception:  # pragma: no cover
    RR = None

SUMMARY_SCHEMA = "allways-t0-summary/1"
LEDGERS_SCHEMA = "allways-t0-ledgers/1"
POLICY_VERSION = "t0-1.0"
CENT = Decimal("0.01")
ZERO = Decimal("0")
OUT = {
    "json": "T0清结_六本账.json",
    "md": "T0清结_六本账.md",
    "event": "T0清结_事件账.csv",
    "clear": "T0清结_清分账.csv",
    "settle": "T0清结_结算账.csv",
    "position": "T0清结_头寸账.csv",
    "voucher": "T0清结_凭证账.csv",
    "variance": "T0清结_差异账.csv",
    "vouchers": "T0清结_凭证.jsonl",
    "settle_detail": "T0清结_结算明细.csv",
    "other_diff": "T0清结_其他账本差异.csv",
}
INPUT_PREFIX_EXCLUDE = "T0清结_"

LEDGER_META = [
    # id, legacy alias, name zh, name en, bank zh, bank en, tie zh, tie en
    ("token_consumption", "event", "Token 消耗账", "Token Consumption Ledger", "账账相符·总账", "Books tie · journal",
     "调用行 = 入账一次 + 幂等重放 + 拒绝", "usage rows = applied once + idempotent replays + rejects"),
    ("token_breakdown", "clear", "Token 清分账", "Token Breakdown Ledger", "账账相符·明细", "Books tie · sub-ledger",
     "Token 消耗净额 = 清分明细净额（T0 清分批次）", "consumption net = breakdown net (T0 clearing batch)"),
    ("cost_settlement", "settle", "费用结算账", "Cost Settlement Ledger", "账款相符", "Books tie · cash",
     "清分净额 = 费用结算到账（未结 / 超结逐项列明）", "broken-down net = settled cost (unsettled / excess per scope)"),
    ("quota_position", "position", "配额头寸账", "Quota Position Ledger", "账实相符", "Books tie · physical",
     "期初配额 + 清分净额 = 期末配额 = 实有余额", "opening quota + cleared net = closing quota = declared balance"),
    ("call_voucher", "voucher", "调用凭证账", "Call Voucher Ledger", "账据相符", "Books tie · vouchers",
     "结算逐笔调用凭证链完整，凭证合计 = 结算合计", "voucher chain intact; voucher total = settled total"),
    ("unattributed_variance", "variance", "未归属差异账", "Unattributed Variance Ledger", "账表相符", "Books tie · statements",
     "未解释差异 / 未归属 = 0，或 100% 有凭证解释", "unexplained differences / unattributed = 0, or 100% explained with evidence"),
]

# Four other-ledger families of six, named after mainstream LLM / DSH stats panels.
# slots: (slot key, zh name, en name, sample column)
OTHER_GROUPS = {
    "token_mix": {
        "zh": "Token 构成六本账", "en": "Token mix · six ledgers",
        "stats": "Token 统计", "statsEn": "Token stats",
        "usage": "t0_usage_tokens.csv", "bill": "t0_bill_tokens.csv", "key": "request_id",
        "slots": [
            ("input_tokens", "输入账", "Input tokens", "input_tokens"),
            ("output_tokens", "输出账", "Output tokens", "output_tokens"),
            ("tool_tokens", "工具账", "Tool tokens", "tool_tokens"),
            ("cache_read_tokens", "缓存命中账", "Cache-read", "cache_read_tokens"),
            ("cache_write_tokens", "缓存写入账", "Cache-write", "cache_write_tokens"),
            ("unattributed", "未归属账", "Unattributed", "unattributed"),
        ],
    },
    "latency": {
        "zh": "耗时六本账", "en": "Latency · six ledgers",
        "stats": "耗时统计", "statsEn": "Latency stats",
        "usage": "t0_usage_latency.csv", "bill": "t0_bill_latency.csv", "key": "request_id",
        "slots": [
            ("model_wait", "模型等待账", "Model wait", "model_wait_ms"),
            ("thinking_time", "模型思考账", "Thinking", "thinking_ms"),
            ("output_time", "模型回复账", "Model reply", "output_ms"),
            ("tool_args_time", "工具参数账", "Tool args", "tool_args_ms"),
            ("tool_exec_time", "工具执行账", "Tool exec", "tool_exec_ms"),
            ("other_overhead", "其他开销账", "Other overhead", "other_ms"),
        ],
    },
    "invocation": {
        "zh": "调用六本账", "en": "Invocation · six ledgers",
        "stats": "调用统计", "statsEn": "Invocation stats",
        "usage": "t0_usage_calls.csv", "bill": "t0_bill_calls.csv", "key": "session_id",
        "slots": [
            ("sessions", "全部会话账", "All sessions", "sessions"),
            ("turns", "轮次账", "Turns", "turns"),
            ("model_calls", "模型调用账", "Model calls", "model_calls"),
            ("tool_calls", "工具调用账", "Tool calls", "tool_calls"),
            ("skill_loads", "技能加载账", "Skill loads", "skill_loads"),
            ("command_runs", "命令执行账", "Command runs", "command_runs"),
        ],
    },
    "cost": {
        "zh": "费用六本账", "en": "Cost · six ledgers",
        "stats": "费用统计", "statsEn": "Cost stats",
        "usage": "t0_usage_cost.csv", "bill": "t0_bill_cost.csv", "key": "request_id",
        "slots": [
            ("input_cost", "输入费用账", "Input cost", "input_cost"),
            ("output_cost", "输出费用账", "Output cost", "output_cost"),
            ("cache_read_cost", "缓存读费用账", "Cache-read cost", "cache_read_cost"),
            ("cache_write_cost", "缓存写费用账", "Cache-write cost", "cache_write_cost"),
            ("tool_cost", "工具费用账", "Tool cost", "tool_cost"),
            ("cost_variance", "费用差异账", "Cost variance", "cost_variance"),
        ],
    },
}
GROUP_IDS = tuple(OTHER_GROUPS.keys())

EVENT_ALIASES = {
    "event_id": ("event_id", "eventid", "id", "事件id", "事件号", "流水号", "事件编号", "交易号"),
    "ts": ("ts", "time", "timestamp", "created_at", "时间", "发生时间", "交易时间", "事件时间"),
    "account": ("account", "wallet", "user", "uid", "账户", "账户号", "钱包", "户号", "账号"),
    "amount": ("amount", "value", "金额", "发生额", "变动金额", "交易金额"),
    "direction": ("direction", "dr_cr", "dc", "dir", "方向", "借贷", "收支", "借贷方向"),
    "biz_id": ("biz_id", "bizid", "biz", "business_id", "taskid", "songid", "order_id",
               "业务号", "业务单号", "订单号", "关联单号"),
    "reversal_of": ("reversal_of", "reverse_of", "reverses", "冲正对象", "冲正原事件", "冲正事件", "原事件"),
    "kind": ("kind", "type", "category", "事件类型", "业务类型", "类型"),
    "currency": ("currency", "币种", "货币"),
}
SETTLE_ALIASES = {
    "settle_id": ("settle_id", "settlement_id", "settleid", "id", "结算id", "结算单号", "结算流水", "结算号"),
    "ts": EVENT_ALIASES["ts"] + ("结算时间", "结算日期", "settle_time", "settled_at", "settle_ts"),
    "account": EVENT_ALIASES["account"],
    "amount": EVENT_ALIASES["amount"],
    "batch": ("batch", "clear_batch", "清分批次", "清分批次号", "批次"),
}
BALANCE_ALIASES = {
    "account": EVENT_ALIASES["account"],
    "opening": ("opening", "opening_balance", "open", "期初", "期初余额", "上日余额"),
    "closing": ("closing", "balance", "declared", "closing_balance", "closing_balance_declared",
                "期末余额", "实有余额", "账面余额", "余额"),
}
EXPLANATION_ALIASES = {
    "key": ("key", "variance_id", "id", "键", "差异键", "差异id"),
    "reason": ("reason", "explanation", "evidence", "voucher", "原因", "说明", "解释", "凭证"),
}
CREDIT_WORDS = {"credit", "cr", "c", "in", "+", "收", "入", "收入", "贷", "贷方", "增", "加", "inflow"}
DEBIT_WORDS = {"debit", "dr", "d", "out", "-", "付", "出", "支出", "借", "借方", "减", "outflow"}

TS_FORMATS = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
              "%Y/%m/%d %H:%M:%S", "%Y/%m/%d %H:%M", "%Y/%m/%d",
              "%Y%m%d%H%M%S", "%Y%m%d", "%Y年%m月%d日")


# --------------------------------------------------------------------------- helpers
def manifest_version():
    for rel in (os.path.join(".codebuddy-plugin", "plugin.json"), "version.json"):
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                return str(json.load(f).get("version", "0.0.0")).split("+")[0]
        except (OSError, ValueError):
            continue
    return "0.0.0"


def _norm_key(s):
    return re.sub(r"[\s_\-]+", "", str(s or "").strip().lower())


def find_col(header, names):
    m = {_norm_key(h): h for h in header}
    for n in names:
        if _norm_key(n) in m:
            return m[_norm_key(n)]
    return None


def dec(v):
    """Parse a money string/number to Decimal; raises ValueError."""
    if isinstance(v, Decimal):
        return v
    if isinstance(v, bool) or v is None:
        raise ValueError("not a number")
    s = str(v).strip()
    for ch in (",", "¥", "￥", "$", " ", "\u00a0"):
        s = s.replace(ch, "")
    if s.startswith("+"):
        s = s[1:]
    if not s or not re.fullmatch(r"-?\d+(\.\d+)?", s):
        raise ValueError("not a number: %r" % (v,))
    try:
        return Decimal(s)
    except InvalidOperation:
        raise ValueError("not a number: %r" % (v,))


def n2(d):
    return format(Decimal(d).quantize(CENT, rounding=ROUND_HALF_UP), "f")


def parse_ts(v):
    s = re.sub(r"\s+", " ", str(v or "").strip())
    if not s:
        return None
    s = s.replace("Z", "")
    s = re.sub(r"([+-]\d{2}:?\d{2}|[+-]\d{2})$", "", s).strip()
    s = s.replace("T", " ") if "T" in s and s[4:5] == "-" else s
    for fmt in TS_FORMATS:
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def read_table(path):
    """Return (header, list_of_cell_lists) for CSV / XLSX / JSONL."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".jsonl":
        header, rows = [], []
        with open(path, encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(obj, dict):
                    continue
                for k in obj:
                    if k not in header:
                        header.append(k)
                rows.append(obj)
        return header, [[r.get(h, "") for h in header] for r in rows]
    if ext == ".xlsx":
        if xlsx_lite is None:
            raise RuntimeError("xlsx adapter unavailable")
        raw = xlsx_lite.read_sheet(path)
    else:
        with open(path, encoding="utf-8-sig", newline="") as f:
            raw = list(csv.reader(f))
    raw = [r for r in raw if any(str(x).strip() for x in r)]
    if not raw:
        return [], []
    header = [str(h).strip() for h in raw[0]]
    rows = [[(r[i] if i < len(r) else "") for i in range(len(header))] for r in raw[1:]]
    return header, rows


def table_dicts(path, aliases):
    """Read a table and map columns via aliases -> list of (row_no, dict)."""
    header, raw = read_table(path)
    cmap = {k: find_col(header, v) for k, v in aliases.items()}
    out = []
    for i, r in enumerate(raw):
        row = {k: (r[header.index(col)] if col in header else "") for k, col in cmap.items()}
        out.append((i + 2, row))
    return cmap, out


def safe_rel(base, rel):
    """True when rel is a plain workspace-relative path."""
    if not isinstance(rel, str) or not rel.strip() or os.path.isabs(rel):
        return False
    parts = rel.replace("\\", "/").split("/")
    return ".." not in parts


def discover(base, patterns):
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return None
    for pat in patterns:
        for name in names:
            if name.startswith(INPUT_PREFIX_EXCLUDE) or name.startswith("."):
                continue
            if fnmatch.fnmatch(name.lower(), pat.lower()):
                p = os.path.join(base, name)
                if os.path.isfile(p):
                    return p
    return None


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


class Masks:
    def __init__(self, on):
        self.on = bool(on)
        self.m = {}

    def __call__(self, v):
        s = str(v if v is not None else "")
        if not self.on or not s:
            return s
        if s not in self.m:
            self.m[s] = "m-" + hashlib.sha256(("t0:" + s).encode("utf-8")).hexdigest()[:8]
        return self.m[s]


def _dec_or_none(v):
    try:
        return dec(v)
    except ValueError:
        return None


def _dir_slug(ts):
    return (ts or datetime.datetime.now()).strftime("%Y%m%d")


# --------------------------------------------------------------------------- sample
SAMPLE_EVENTS = [
    # event_id, ts, account, amount, direction, biz_id, reversal_of, kind, currency
    ("E1001", "2026-12-25 09:05:00", "alice", "500.00", "credit", "B-1001", "", "recharge", "CNY"),
    ("E1002", "2026-12-25 09:30:12", "alice", "120.50", "debit", "B-1002", "", "consume", "CNY"),
    ("E1002", "2026-12-25 09:30:12", "alice", "120.50", "debit", "B-1002", "", "consume", "CNY"),
    ("E1003", "2026-12-25 10:02:44", "alice", "30.00", "debit", "B-1003", "", "consume", "CNY"),
    ("E1004", "2026-12-25 10:15:03", "bob", "300.00", "credit", "B-1004", "", "recharge", "CNY"),
    ("E1005", "2026-12-25 10:40:27", "bob", "80.00", "debit", "B-1005", "", "consume", "CNY"),
    ("E1006", "2026-12-25 11:10:00", "alice", "200.00", "credit", "B-1006", "", "recharge", "CNY"),
    ("E1007", "2026-12-25 11:12:30", "alice", "200.00", "debit", "B-1006", "E1006", "reversal", "CNY"),
    ("E1008", "2026-12-25 11:45:18", "bob", "50.00", "credit", "B-1008", "", "refund", "CNY"),
]
SAMPLE_SETTLEMENTS = [
    ("S-0001", "2026-12-25 12:00:05", "alice", "300.00"),
    ("S-0002", "2026-12-25 12:00:05", "alice", "49.50"),
    ("S-0003", "2026-12-25 12:00:06", "bob", "270.00"),
]
SAMPLE_BALANCES = [("alice", "1000.00", "1349.50"), ("bob", "0.00", "270.00")]
SAMPLE_ORDERS = [("O-2001", "88.00"), ("O-2002", "12.50"), ("O-2003", "300.00")]
# usage-side vs bill-side synthetic rows (per group): key + six slot columns
SAMPLE_GROUP_ROWS = {
    "token_mix": [
        ("R1", "12000", "3200", "480", "6400", "512", "0"),
        ("R2", "2400", "860", "150", "1200", "0", "0"),
        ("R3", "8600", "1700", "360", "3000", "256", "0"),
        ("R4", "1500", "420", "0", "0", "0", "0"),
    ],
    "latency": [
        ("R1", "820", "2400", "640", "310", "120", "15"),
        ("R2", "260", "410", "180", "90", "0", "4"),
        ("R3", "610", "1500", "420", "220", "80", "9"),
        ("R4", "140", "260", "90", "0", "0", "2"),
    ],
    "invocation": [
        ("s1", "1", "14", "22", "37", "4", "9"),
        ("s2", "1", "6", "9", "12", "1", "3"),
    ],
    "cost": [
        ("R1", "0.36", "0.48", "0.10", "0.02", "0.09", "0.00"),
        ("R2", "0.07", "0.13", "0.02", "0.00", "0.03", "0.00"),
        ("R3", "0.26", "0.26", "0.05", "0.01", "0.07", "0.00"),
        ("R4", "0.05", "0.06", "0.00", "0.00", "0.00", "0.00"),
    ],
}


def sample_group_tables():
    """Return {filename: (header, rows)} for the four six-ledger groups."""
    tables = {}
    for gid, g in OTHER_GROUPS.items():
        cols = [c for _, _, _, c in g["slots"]]
        header = [g["key"]] + cols
        rows = SAMPLE_GROUP_ROWS[gid]
        tables[g["usage"]] = (header, rows)
        tables[g["bill"]] = (header, rows)
    return tables


def sample_ledger_config():
    """Build t0_ledgers.json: four six-slot groups + one ungrouped pair."""
    pairs = []
    slots = {}
    for gid, g in OTHER_GROUPS.items():
        slots[gid] = {}
        for slot, szh, sen, col in g["slots"]:
            pid = "%s_%s" % (gid, slot)
            slots[gid][slot] = pid
            pairs.append({
                "id": pid,
                "name": "%s · %s（用量 ↔ 账单）" % (g["stats"], szh),
                "nameEn": "%s · %s (usage vs bill)" % (g["statsEn"], sen),
                "group": gid, "slot": slot,
                "left": {"file": g["usage"], "key": [g["key"]], "amount": col},
                "right": {"file": g["bill"], "key": [g["key"]], "amount": col},
                "tol": 0.01,
            })
    pairs.append({
        "id": "orders_receipts", "name": "订单 ↔ 收款", "nameEn": "Orders vs receipts",
        "left": {"file": "t0_orders.csv", "key": ["order_id"], "amount": "amount"},
        "right": {"file": "t0_receipts.csv", "key": ["order_id"], "amount": "amount"},
        "tol": 0.01,
    })
    return {
        "schema": LEDGERS_SCHEMA,
        "pairs": pairs,
        "groups": [{"id": gid, "slots": slots[gid]} for gid in GROUP_IDS],
    }


SAMPLE_LEDGERS = sample_ledger_config()


def init_sample(base):
    """Write the deterministic T0 sample inputs that are not present yet."""
    written, kept = [], []
    files = {
        "t0_events.csv": (["event_id", "ts", "account", "amount", "direction", "biz_id", "reversal_of", "kind", "currency"],
                          SAMPLE_EVENTS),
        "t0_settlements.csv": (["settle_id", "ts", "account", "amount"], SAMPLE_SETTLEMENTS),
        "t0_balance.csv": (["account", "opening", "closing"], SAMPLE_BALANCES),
        "t0_orders.csv": (["order_id", "amount"], SAMPLE_ORDERS),
        "t0_receipts.csv": (["order_id", "amount"], SAMPLE_ORDERS),
    }
    files.update(sample_group_tables())
    for name, (header, rows) in files.items():
        p = os.path.join(base, name)
        if os.path.exists(p):
            kept.append(name)
            continue
        write_csv(p, header, rows)
        written.append(name)
    cfg = os.path.join(base, "t0_ledgers.json")
    if os.path.exists(cfg):
        kept.append("t0_ledgers.json")
    else:
        with open(cfg, "w", encoding="utf-8") as f:
            json.dump(SAMPLE_LEDGERS, f, ensure_ascii=False, indent=2)
        written.append("t0_ledgers.json")
    return written, kept


# --------------------------------------------------------------------------- core
class Engine:
    def __init__(self, base, locale="zh", redact=False, sample=False):
        self.base = base
        self.zh = locale != "en"
        self.mask = Masks(redact)
        self.redact = redact
        self.sample = sample
        self.vars = []
        self._seen_var = set()

    # ......... variance recording
    def add_var(self, vtype, severity, scope, key, left="", right="", diff="", detail=""):
        vid = "VAR-" + hashlib.sha256(
            ("|".join(str(x) for x in (vtype, scope, key, left, right, diff))).encode("utf-8")
        ).hexdigest()[:10]
        if vid in self._seen_var:
            return
        self._seen_var.add(vid)
        self.vars.append({"variance_id": vid, "type": vtype, "severity": severity, "scope": scope,
                          "key": key, "left": left, "right": right, "diff": diff, "detail": detail,
                          "explained": False, "reason": ""})

    def apply_explanations(self, mapping):
        for v in self.vars:
            for cand in (v["key"], v["variance_id"], "%s:%s" % (v["type"], v["key"])):
                if cand and str(cand) in mapping:
                    v["explained"] = True
                    v["reason"] = mapping[str(cand)]
                    break

    # ......... events → clearing
    def clear_events(self, path):
        cmap, rows = table_dicts(path, EVENT_ALIASES)
        zh = self.zh
        rejected = []
        groups = {}  # event_id -> list of records (valid shape)
        order = []
        row_count = len(rows)

        for row_no, r in rows:
            eid = str(r.get("event_id") or "").strip()
            ts_raw = r.get("ts")
            ts = parse_ts(ts_raw)
            acct = str(r.get("account") or "").strip()
            amt_raw = r.get("amount")
            dir_raw = str(r.get("direction") or "").strip()
            reversal_of = str(r.get("reversal_of") or "").strip()
            biz = str(r.get("biz_id") or "").strip()
            kind = str(r.get("kind") or "").strip()
            cur = str(r.get("currency") or "").strip() or "CNY"
            reason = ""
            amt = None
            direction = ""
            if not eid:
                reason = "invalid_event_id"
            else:
                try:
                    a = dec(amt_raw)
                    if a == 0:
                        reason = "zero_amount"
                    else:
                        amt = abs(a)
                except ValueError:
                    reason = "invalid_amount"
                if not reason:
                    d_txt = dir_raw.strip().lower()
                    if not d_txt:
                        direction = "credit" if dec(amt_raw) > 0 else "debit"
                    elif d_txt in CREDIT_WORDS:
                        direction = "credit"
                    elif d_txt in DEBIT_WORDS:
                        direction = "debit"
                    else:
                        reason = "invalid_direction"
                if not reason and ts is None:
                    reason = "invalid_ts"
            base_row = {"event_id": eid, "ts": ts.strftime("%Y-%m-%d %H:%M:%S") if ts else str(ts_raw or ""),
                        "account": acct or "default", "biz_id": biz, "reversal_of": reversal_of,
                        "kind": kind, "currency": cur, "row": row_no, "occurrences": 1}
            if reason:
                rec = dict(base_row, direction=direction, amount=None, signed=None, dt=ts,
                           decision="rejected", reason=reason)
                if reason == "invalid_event_id":
                    rejected.append(rec)
                else:
                    if eid not in groups:
                        order.append(eid)
                    groups.setdefault(eid, []).append(rec)
                continue
            rec = dict(base_row, direction=direction, amount=amt,
                       signed=(amt if direction == "credit" else -amt), dt=ts,
                       decision="applied", reason="")
            if eid not in groups:
                order.append(eid)
            groups.setdefault(eid, []).append(rec)

        applied = {}
        l1_rows = []
        for eid in order:
            recs = groups[eid]
            bad = [x for x in recs if x["reason"]]
            if bad:
                for x in bad:
                    x["decision"] = "rejected"
                    l1_rows.append(x)
                    self.add_var(x["reason"], "fail", "event", "%s@row%d" % (eid, x["row"]),
                                 left=x.get("ts") or "", right=self.mask(x.get("account") or ""),
                                 detail=self._invalid_detail(x["reason"], x["row"]))
                continue
            sigs = {self._canon(x) for x in recs}
            if len(sigs) > 1:
                keep = dict(recs[0], decision="conflict", reason="duplicate_conflict",
                            occurrences=len(recs), signed=None, amount=None, direction="")
                l1_rows.append(keep)
                self.add_var("duplicate_conflict", "fail", "event", eid,
                             left=n2(recs[0]["amount"]) if recs[0]["direction"] == "credit" else "-" + n2(recs[0]["amount"]),
                             right=n2(recs[1]["amount"]) if recs[1]["direction"] == "credit" else "-" + n2(recs[1]["amount"]),
                             detail=("同一 event_id 出现 %d 行且金额/方向/时间不一致，整组不入账" % len(recs)) if zh
                             else ("event_id appears %d times with conflicting payloads; whole group rejected" % len(recs)))
                continue
            keep = dict(recs[0], occurrences=len(recs))
            applied[eid] = keep
            l1_rows.append(keep)
        for rec in rejected:
            l1_rows.append(rec)
            self.add_var("invalid_event_id", "fail", "event", "row-%d" % rec["row"],
                         left=rec["ts"], right=self.mask(rec["account"]),
                         detail=self._invalid_detail("invalid_event_id", rec["row"]))

        # reversals (冲正) — validate before counting as cleared
        reversed_targets = set()
        for eid in order:
            rec = applied.get(eid)
            if not rec or not rec["reversal_of"]:
                continue
            ro = rec["reversal_of"]
            tgt = applied.get(ro)
            problem, detail = "", ""
            if tgt is None:
                problem = "orphan_reversal"
                detail = "冲正对象 %s 不存在或未入账" % ro if zh else "reversal target %s missing or not cleared" % ro
            elif tgt["reversal_of"]:
                problem = "orphan_reversal"
                detail = "冲正对象 %s 本身是一笔冲正，不允许连冲" % ro if zh else "reversal target %s is itself a reversal" % ro
            elif ro in reversed_targets:
                problem = "double_reversal"
                detail = "事件 %s 已被冲正过，重复冲正被拒绝" % ro if zh else "event %s already reversed; duplicate reversal rejected" % ro
            elif tgt["account"] != rec["account"] or tgt["signed"] + rec["signed"] != ZERO:
                problem = "reversal_mismatch"
                detail = ("冲正金额/方向/账户与被冲事件 %s 不一致" % ro) if zh else ("reversal amount/direction/account differs from %s" % ro)
            if problem:
                del applied[eid]
                rec.update(decision="rejected", reason=problem)
                l1_rows = [x for x in l1_rows if x is not rec]
                l1_rows.append(rec)
                self.add_var(problem, "fail", "event", eid, left=ro, right=n2(rec["amount"]), detail=detail)
                continue
            tgt["status"] = "reversed"
            rec["status"] = "reversal"
            reversed_targets.add(ro)

        for eid, rec in applied.items():
            rec.setdefault("status", "cleared")

        applied_list = [applied[e] for e in order if e in applied]
        neg = lambda d: "-" + n2(-d) if d < 0 else n2(d)
        # deterministic T0 clearing batch
        batch_date = None
        if applied_list:
            batch_date = max(x["dt"].date() for x in applied_list)
        seq_sig = "\n".join(sorted("%s|%s" % (x["event_id"], n2(x["signed"])) for x in applied_list))
        clear_batch = "T0C-%s-%s" % (_dir_slug(datetime.datetime.combine(batch_date, datetime.time()) if batch_date else None),
                                     hashlib.sha256((seq_sig or "empty").encode("utf-8")).hexdigest()[:8])

        # L2 rows
        l2_rows = []
        net = {}
        gross_in, gross_out = ZERO, ZERO
        for x in applied_list:
            l2_rows.append(x)
            net[x["account"]] = net.get(x["account"], ZERO) + x["signed"]
            if x["signed"] > 0:
                gross_in += x["signed"]
            else:
                gross_out += -x["signed"]

        # tie L1 applied ↔ L2
        l1_signed = sum((x["signed"] for x in l1_rows if x["decision"] == "applied"), ZERO)
        l2_signed = sum((x["signed"] for x in l2_rows), ZERO)
        l1_applied_n = sum(1 for x in l1_rows if x["decision"] == "applied")
        if l1_signed != l2_signed or l1_applied_n != len(l2_rows):
            self.add_var("ledger_tie", "fail", "clear", "event_clear",
                         left=n2(l1_signed), right=n2(l2_signed),
                         diff=n2(l1_signed - l2_signed),
                         detail="事件账入账合计 ≠ 清分账合计" if zh else "event ledger applied total != clearing ledger total")

        info = {
            "rows": row_count,
            "unique": len(order) + len(rejected),
            "applied": len(applied_list),
            "duplicates": sum(1 for x in l1_rows if x["decision"] == "applied" and x["occurrences"] > 1 for _ in range(x["occurrences"] - 1)),
            "conflicts": sum(1 for x in l1_rows if x["decision"] == "conflict"),
            "rejected": sum(1 for x in l1_rows if x["decision"] == "rejected"),
            "reversals": sum(1 for x in applied_list if x["status"] == "reversal"),
            "reversed": sum(1 for x in applied_list if x["status"] == "reversed"),
            "grossIn": n2(gross_in), "grossOut": n2(gross_out), "net": n2(gross_in - gross_out),
            "clearBatch": clear_batch, "date": batch_date.isoformat() if batch_date else None,
        }
        return {"l1": l1_rows, "l2": l2_rows, "net": net, "batch": clear_batch,
                "date": batch_date, "info": info}

    @staticmethod
    def _canon(r):
        return (r["ts"], r["account"], r["direction"], n2(r["amount"]), r["biz_id"],
                r["reversal_of"], r["kind"], r["currency"])

    def _invalid_detail(self, reason, row_no):
        zh = self.zh
        table = {
            "invalid_event_id": ("缺少 event_id，无法幂等归集", "missing event_id; cannot be keyed idempotently"),
            "invalid_amount": ("金额无法解析为数值", "amount is not a valid number"),
            "zero_amount": ("金额为 0，无清分意义", "zero amount has nothing to clear"),
            "invalid_direction": ("方向无法识别（应为 credit/debit 或 收/付、借/贷）",
                                  "direction not recognised (credit/debit)"),
            "invalid_ts": ("时间无法解析", "timestamp cannot be parsed"),
        }
        txt = table.get(reason, (reason, reason))[0 if zh else 1]
        return ("第 %d 行：%s" % (row_no, txt)) if zh else ("row %d: %s" % (row_no, txt))

    # ......... settlements
    def settle(self, path, clear):
        zh = self.zh
        net = clear["net"]
        batch_date = clear["date"]
        detail = []
        valid = []
        by_batch = False
        if not path:
            return {"rows": [], "valid": [], "detail": [], "settled": {}, "byBatch": False,
                    "present": False, "lines": 0, "duplicates": 0, "late": 0, "invalid": 0,
                    "vouchers": [], "chainOk": True}
        cmap, rows = table_dicts(path, SETTLE_ALIASES)
        groups = {}
        order = []
        invalid = 0
        for row_no, r in rows:
            sid = str(r.get("settle_id") or "").strip()
            ts = parse_ts(r.get("ts"))
            acct = str(r.get("account") or "").strip()
            batch = str(r.get("batch") or "").strip()
            amt = _dec_or_none(r.get("amount"))
            reason = ""
            if not sid:
                reason = "settlement_invalid:missing_id"
            elif not acct:
                reason = "settlement_invalid:missing_account"
            elif amt is None or amt <= 0:
                reason = "settlement_invalid:bad_amount"
            elif ts is None:
                reason = "settlement_invalid:bad_ts"
            if reason:
                invalid += 1
                detail.append({"settle_id": sid, "ts": str(r.get("ts") or ""), "account": acct,
                               "batch": batch, "amount": str(r.get("amount") or ""),
                               "status": "invalid", "row": row_no, "reason": reason.split(":")[1]})
                self.add_var("settlement_invalid", "fail", "settle", self.mask(sid) or ("row-%d" % row_no),
                             left=str(r.get("amount") or ""), right=self.mask(acct), detail=reason.split(":")[1] + ("" if zh else " (invalid settlement line)"))
                continue
            rec = {"settle_id": sid, "ts": ts.strftime("%Y-%m-%d %H:%M:%S"), "dt": ts,
                   "account": acct, "batch": batch, "amount": amt, "row": row_no}
            if sid not in groups:
                order.append(sid)
            groups.setdefault(sid, []).append(rec)

        dups = 0
        for sid in order:
            recs = groups[sid]
            sigs = {(x["ts"], x["account"], n2(x["amount"]), x["batch"]) for x in recs}
            if len(sigs) > 1:
                self.add_var("settlement_duplicate_conflict", "fail", "settle", self.mask(sid),
                             left=n2(recs[0]["amount"]), right=n2(recs[1]["amount"]),
                             detail="结算单号重复且内容不一致，整组不入账" if zh else "duplicate settle_id with conflicting payloads; group rejected")
                for x in recs:
                    detail.append({"settle_id": sid, "ts": x["ts"], "account": x["account"], "batch": x["batch"],
                                   "amount": n2(x["amount"]), "status": "conflict", "row": x["row"], "reason": "duplicate_conflict"})
                continue
            dups += len(recs) - 1
            keep = dict(recs[0], duplicates=len(recs) - 1)
            valid.append(keep)
            detail.append({"settle_id": sid, "ts": keep["ts"], "account": keep["account"], "batch": keep["batch"],
                           "amount": n2(keep["amount"]), "status": "settled", "row": keep["row"], "reason": ""})

        by_batch = bool(valid) and all(x["batch"] for x in valid)
        late = 0
        for x in valid:
            if batch_date and x["dt"].date() > batch_date:
                late += 1
                x["late"] = True
                for d in detail:
                    if d["settle_id"] == x["settle_id"] and d["status"] == "settled":
                        d["status"] = "late_settled"
                        d["reason"] = "t0_late"
                self.add_var("t0_late_settlement", "warn", "settle", self.mask(x["settle_id"]),
                             left=x["dt"].date().isoformat(), right=batch_date.isoformat(),
                             detail=("结算日期晚于清分日 %s，不是 T0 当日结" % batch_date.isoformat()) if zh
                             else ("settled on %s, after clearing date %s — not same-day T0" % (x["dt"].date().isoformat(), batch_date.isoformat())))

        settled = {}
        for x in valid:
            sc = (x["account"], x["batch"] if by_batch else "")
            settled[sc] = settled.get(sc, ZERO) + x["amount"]

        cleared_scopes = {}
        for acct, amt in net.items():
            if by_batch:
                for x in clear["l2"]:
                    if x["account"] == acct:
                        k = (acct, x.get("_batch") or clear["batch"])
                        cleared_scopes[k] = cleared_scopes.get(k, ZERO) + x["signed"]
            else:
                cleared_scopes[(acct, "")] = amt

        rows_out = []
        scopes = list(cleared_scopes.keys())
        for k in settled:
            if k not in scopes:
                scopes.append(k)
        scopes.sort(key=lambda k: (k[0], k[1]))
        for (acct, bt) in scopes:
            cn = cleared_scopes.get((acct, bt), ZERO)
            st = settled.get((acct, bt), ZERO)
            diff = st - cn
            vkey = "%s/%s" % (self.mask(acct), self.mask(bt) if bt else "account")
            if diff == 0:
                status = "matched"
            elif diff < 0:
                status = "unsettled"
                self.add_var("unsettled", "warn", "settle", vkey,
                             left=n2(cn), right=n2(st), diff=n2(diff),
                             detail=("清分净额 %s，已结 %s，未结 %s" % (n2(cn), n2(st), n2(-diff))) if zh
                             else ("cleared net %s, settled %s, unsettled %s" % (n2(cn), n2(st), n2(-diff))))
            else:
                status = "excess"
                self.add_var("settlement_excess", "fail", "settle", vkey,
                             left=n2(cn), right=n2(st), diff=n2(diff),
                             detail=("结算到账超出清分净额 %s" % n2(diff)) if zh else ("settled cash exceeds cleared net by %s" % n2(diff)))
            rows_out.append({"scope": "batch" if by_batch else "account", "account": acct, "batch": bt,
                             "cleared_net": n2(cn), "settled_total": n2(st), "difference": n2(diff),
                             "status": status})

        # vouchers: deterministic chained hash per valid settlement line
        vouchers = []
        prev = "0" * 64
        for i, x in enumerate(valid, 1):
            body = {"seq": i, "ts": x["ts"], "settle_id": x["settle_id"], "account": x["account"],
                    "amount": n2(x["amount"]), "prev_hash": prev}
            h = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
            vdate = (batch_date or x["dt"].date()).strftime("%Y%m%d")
            vouchers.append(dict(body, voucher_id="T0V-%s-%04d-%s" % (vdate, i, h[:8]), hash=h))
            prev = h
        return {"rows": rows_out, "valid": valid, "detail": detail, "settled": settled,
                "byBatch": by_batch, "present": True, "lines": len(rows), "duplicates": dups,
                "late": late, "invalid": invalid, "vouchers": vouchers}

    def verify_vouchers(self, vouchers):
        zh = self.zh
        prev = "0" * 64
        ok = True
        for i, v in enumerate(vouchers, 1):
            body = {"seq": v.get("seq"), "ts": v.get("ts"), "settle_id": v.get("settle_id"),
                    "account": v.get("account"), "amount": v.get("amount"), "prev_hash": v.get("prev_hash")}
            calc = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
            if calc != v.get("hash") or v.get("prev_hash") != prev or int(v.get("seq", -1)) != i:
                ok = False
                break
            prev = calc
        if not ok:
            self.add_var("voucher_chain_broken", "fail", "voucher", "chain",
                         detail="凭证哈希链校验失败" if zh else "voucher hash chain verification failed")
        return ok

    # ......... position (头寸账)
    def position(self, path, clear):
        zh = self.zh
        net = clear["net"]
        declared = {}
        opening = {}
        if path:
            cmap, rows = table_dicts(path, BALANCE_ALIASES)
            seen = {}
            for row_no, r in rows:
                acct = str(r.get("account") or "").strip()
                op = _dec_or_none(r.get("opening")) if str(r.get("opening") or "").strip() != "" else ZERO
                cl_raw = str(r.get("closing") or "").strip()
                cl = _dec_or_none(cl_raw) if cl_raw != "" else None
                if not acct or (cl_raw != "" and cl is None) or op is None:
                    self.add_var("balance_invalid", "fail", "position", self.mask(acct) or ("row-%d" % row_no),
                                 left=str(r.get("opening") or ""), right=cl_raw,
                                 detail="余额行无法解析" if zh else "unparseable balance row")
                    continue
                seen.setdefault(acct, []).append((row_no, op, cl))
            for acct, recs in seen.items():
                vals = {(n2(op), "" if cl is None else n2(cl)) for _, op, cl in recs}
                if len(vals) > 1:
                    self.add_var("balance_duplicate_conflict", "fail", "position", self.mask(acct),
                                 left=str(sorted(vals)[0]), right=str(sorted(vals)[1]),
                                 detail="同一账户余额行冲突，未采信" if zh else "conflicting balance rows for one account; not trusted")
                    continue
                opening[acct] = recs[0][1]
                if recs[0][2] is not None:
                    declared[acct] = recs[0][2]
        accounts = sorted(set(net) | set(opening) | set(declared))
        rows, computed = [], {}
        for acct in accounts:
            op = opening.get(acct, ZERO)
            cl = op + net.get(acct, ZERO)
            computed[acct] = cl
            dec_cl = declared.get(acct)
            status, diff_txt = "matched", ""
            if dec_cl is None:
                status = "unverified"
                self.add_var("position_unverified", "warn", "position", self.mask(acct),
                             left=n2(cl), right="",
                             detail=("缺少实有余额声明，仅给出计算期末 %s" % n2(cl)) if zh
                             else ("no declared balance; computed closing %s only" % n2(cl)))
            else:
                diff = dec_cl - cl
                diff_txt = n2(diff)
                if diff != 0:
                    status = "diff"
                    self.add_var("balance_diff", "fail", "position", self.mask(acct),
                                 left=n2(cl), right=n2(dec_cl), diff=n2(diff),
                                 detail=("账面计算期末 %s 与声明实有 %s 差额 %s" % (n2(cl), n2(dec_cl), n2(diff))) if zh
                                 else ("computed closing %s vs declared %s, difference %s" % (n2(cl), n2(dec_cl), n2(diff))))
                elif cl < 0 or dec_cl < 0:
                    status = "negative"
                    self.add_var("negative_balance", "fail", "position", self.mask(acct),
                                 left=n2(cl), right=n2(dec_cl),
                                 detail="期末余额为负" if zh else "closing balance is negative")
                elif cl < 0 or dec_cl < 0:
                    status = "negative"
            if status == "matched" and (cl < 0 or (dec_cl is not None and dec_cl < 0)):
                status = "negative"
                self.add_var("negative_balance", "fail", "position", self.mask(acct),
                             left=n2(cl), right=n2(dec_cl) if dec_cl is not None else "",
                             detail="期末余额为负" if zh else "closing balance is negative")
            rows.append({"account": acct, "opening": n2(op), "cleared_net": n2(net.get(acct, ZERO)),
                         "closing": n2(cl), "declared": "" if dec_cl is None else n2(dec_cl),
                         "difference": diff_txt, "status": status})
        return {"rows": rows, "computed": computed}

    # ......... other data ledgers (内外账相符)
    def other_ledgers(self, path):
        zh = self.zh
        res = {"configured": False, "ruleCount": 0, "matched": 0, "varianceCount": 0,
               "errorCount": 0, "status": "not_configured", "pairs": [], "rules": [],
               "groups": [], "groupCount": 0, "groupPass": 0, "groupWarn": 0, "groupFail": 0}
        if not path:
            self.add_var("other_ledgers_unconfigured", "warn", "other", "other_ledgers",
                         detail="未声明其他数据账本（t0_ledgers.json）" if zh else "no other data ledgers declared (t0_ledgers.json)")
            return res
        if RR is None:
            self.add_var("other_ledger_rule_error", "fail", "other", "engine",
                         detail="reconcile_rules 模块不可用" if zh else "reconcile_rules module unavailable")
            res["status"] = "fail"
            return res
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as exc:
            self.add_var("other_ledger_rule_error", "fail", "other", "config", detail=str(exc))
            res["status"] = "fail"
            res["configured"] = True
            return res
        if not isinstance(data, dict) or not isinstance(data.get("pairs"), list) or not data["pairs"]:
            self.add_var("other_ledger_rule_error", "fail", "other", "config",
                         detail="t0_ledgers.json 需要非空 pairs 数组" if zh else "t0_ledgers.json needs a non-empty pairs array")
            res["status"] = "fail"
            res["configured"] = True
            return res
        rules = []
        for i, raw in enumerate(data["pairs"]):
            try:
                if not isinstance(raw, dict):
                    raise ValueError("pair #%d must be an object" % (i + 1))
                raw = dict(raw)
                raw.setdefault("type", "amount")
                rules.append(RR.normalize_rule(raw, i))
            except Exception as exc:  # RuleError or structural problem
                self.add_var("other_ledger_rule_error", "fail", "other", str(raw.get("id") if isinstance(raw, dict) else i),
                             detail=str(exc))
        res["configured"] = True
        res["ruleCount"] = len(rules)
        if not rules:
            res["errorCount"] = 1
            res["status"] = "fail"
            return res
        try:
            result = RR.evaluate(self.base, rules)
        except Exception as exc:  # never abort the T0 run on a foreign rule table
            self.add_var("other_ledger_rule_error", "fail", "other", "evaluate",
                         detail="%s: %s" % (type(exc).__name__, exc))
            res["errorCount"] = 1
            res["status"] = "fail"
            return res
        res["result"] = result
        res["rules"] = [{"id": r["id"], "name": r["name"], "nameEn": r["nameEn"], "type": r["type"],
                         "matched": r.get("matched", 0), "varianceCount": r.get("varianceCount", 0),
                         "error": r.get("error")} for r in result.get("rules", [])]
        for rr in result.get("rules", []):
            if rr.get("error"):
                self.add_var("other_ledger_rule_error", "fail", "other", rr.get("id", ""),
                             detail=str(rr.get("error")))
            for v in rr.get("variances", []):
                lbl = RR.var_label(v.get("type"), "zh" if zh else "en")
                self.add_var("other_ledger", "fail", "other", "%s:%s" % (rr.get("id", ""), self.mask(v.get("key", ""))),
                             left="" if v.get("left") is None else str(v.get("left")),
                             right="" if v.get("right") is None else str(v.get("right")),
                             diff="" if v.get("diff") is None else str(v.get("diff")),
                             detail="%s · %s" % ((rr.get("name") if zh else (rr.get("nameEn") or rr.get("name"))), lbl))
        res["matched"] = result.get("matched", 0)
        res["varianceCount"] = result.get("varianceCount", 0)
        res["errorCount"] = result.get("errorCount", 0)
        res["_raw_rules"] = {rr["id"]: rr for rr in result.get("rules", [])}
        rule_ids = {r["id"] for r in rules}
        parsed_groups = []
        for gi, g in enumerate(data.get("groups") if isinstance(data.get("groups"), list) else []):
            gid = str(g.get("id") or "").strip() if isinstance(g, dict) else ""
            if gid not in OTHER_GROUPS:
                self.add_var("other_group_unknown", "fail", "other", "group-%d" % (gi + 1),
                             detail=("未知的其他数据账本组 %r（支持 %s）" % (gid, " / ".join(GROUP_IDS))) if zh
                             else ("unknown other-ledger group %r (supported: %s)" % (gid, " / ".join(GROUP_IDS))))
                continue
            smap = g.get("slots") if isinstance(g.get("slots"), dict) else {}
            clean = {}
            for slot, szh, sen, _col in OTHER_GROUPS[gid]["slots"]:
                pid = str(smap.get(slot) or "").strip()
                if not pid:
                    self.add_var("other_group_incomplete", "warn", "other", "%s:%s" % (gid, slot),
                                 detail=("账本组 %s 的槽位 %s（%s）未声明对账规则，记为 WARN，不伪造相符" % (gid, slot, szh)) if zh
                                 else ("other-ledger group %s has no pair for slot %s (%s) — WARN, never a fabricated PASS" % (gid, slot, sen)))
                    continue
                if pid not in rule_ids:
                    self.add_var("other_group_missing_pair", "fail", "other", "%s:%s" % (gid, slot),
                                 detail=("账本组 %s 的槽位 %s 指向不存在的 pairs[].id: %s" % (gid, slot, pid)) if zh
                                 else ("group %s slot %s references unknown pairs[].id: %s" % (gid, slot, pid)))
                clean[slot] = pid
            known_slots = {sl[0] for sl in OTHER_GROUPS[gid]["slots"]}
            for extra in smap:
                if str(extra) not in known_slots:
                    self.add_var("other_group_unknown_slot", "fail", "other", "%s:%s" % (gid, extra),
                                 detail=("账本组 %s 出现未知槽位 %r（支持 %s）" % (gid, extra, " / ".join(sorted(known_slots)))) if zh
                                 else ("group %s declares unknown slot %r (supported: %s)" % (gid, extra, " / ".join(sorted(known_slots)))))
            parsed_groups.append({"id": gid, "slots": clean})
        res["_raw_groups"] = parsed_groups
        self.finalize_other(res)
        return res

    def finalize_other(self, res):
        """Recompute other-ledger group + overall statuses from current variances
        (called again after t0_explanations.* has been applied)."""
        if not res.get("configured") or "_raw_rules" not in res:
            return
        raw_rules = res["_raw_rules"]
        unexplained = [v for v in self.vars if v["scope"] == "other" and v["severity"] == "fail" and not v["explained"]]
        explained = [v for v in self.vars if v["scope"] == "other" and v["severity"] == "fail" and v["explained"]]
        warned = [v for v in self.vars if v["scope"] == "other" and v["severity"] == "warn"]
        fail_ids = {str(v.get("key", "")).split(":", 1)[0] for v in unexplained if v["type"] == "other_ledger"}
        warn_ids = {str(v.get("key", "")).split(":", 1)[0] for v in explained if v["type"] == "other_ledger"}
        groups_out = []
        for g in res.get("_raw_groups") or []:
            gid = g["id"]
            meta = OTHER_GROUPS[gid]
            out_slots = []
            for slot, szh, sen, _col in meta["slots"]:
                pid = g["slots"].get(slot) or ""
                if not pid:
                    out_slots.append({"slot": slot, "name": szh, "nameEn": sen, "pair": "", "status": "WARN",
                                      "matched": 0, "varianceCount": 0})
                    continue
                rr = raw_rules.get(pid)
                if rr is None or rr.get("error"):
                    st = "FAIL"
                elif int(rr.get("varianceCount") or 0) == 0:
                    st = "PASS"
                elif pid in fail_ids:
                    st = "FAIL"
                elif pid in warn_ids:
                    st = "WARN"
                else:
                    st = "FAIL"
                out_slots.append({"slot": slot, "name": szh, "nameEn": sen, "pair": pid, "status": st,
                                  "matched": int(rr.get("matched") or 0) if rr else 0,
                                  "varianceCount": int(rr.get("varianceCount") or 0) if rr else 0})
            gst = ("FAIL" if any(x["status"] == "FAIL" for x in out_slots)
                   else ("WARN" if any(x["status"] == "WARN" for x in out_slots) else "PASS"))
            groups_out.append({"id": gid, "name": meta["zh"], "nameEn": meta["en"],
                               "stats": meta["stats"], "statsEn": meta["statsEn"], "status": gst,
                               "slots": out_slots,
                               "pass": sum(1 for x in out_slots if x["status"] == "PASS"),
                               "warn": sum(1 for x in out_slots if x["status"] == "WARN"),
                               "fail": sum(1 for x in out_slots if x["status"] == "FAIL")})
        res["groups"] = groups_out
        res["groupCount"] = len(groups_out)
        res["groupPass"] = sum(1 for g in groups_out if g["status"] == "PASS")
        res["groupWarn"] = sum(1 for g in groups_out if g["status"] == "WARN")
        res["groupFail"] = sum(1 for g in groups_out if g["status"] == "FAIL")
        if unexplained:
            res["status"] = "fail"
        elif explained or warned or any(g["status"] == "WARN" for g in groups_out):
            res["status"] = "warn"
        else:
            res["status"] = "pass"


# --------------------------------------------------------------------------- ledger status
L1_TYPES = {"invalid_event_id", "invalid_amount", "invalid_ts", "invalid_direction", "zero_amount",
            "duplicate_conflict", "orphan_reversal", "double_reversal", "reversal_mismatch"}
L2_TYPES = {"ledger_tie"}
L3_TYPES = {"settlement_invalid", "settlement_duplicate_conflict", "settlement_excess", "unsettled",
            "settlement_unverified", "t0_late_settlement"}
L4_TYPES = {"balance_invalid", "balance_duplicate_conflict", "balance_diff", "negative_balance",
            "position_unverified"}
L5_TYPES = {"voucher_chain_broken", "voucher_tie", "voucher_unverified"}


def status_for(vars_, types, extra_warn=False):
    rel = [v for v in vars_ if v["type"] in types]
    if any(v["severity"] == "fail" and not v["explained"] for v in rel):
        return "FAIL"
    if extra_warn or any(v["severity"] == "warn" or (v["severity"] == "fail" and v["explained"]) for v in rel):
        return "WARN"
    return "PASS"


# --------------------------------------------------------------------------- report
def render_md(d, locale):
    zh = locale != "en"
    L = []
    led = {x["id"]: x for x in d["ledgers"]}
    t0 = d["t0"]
    c = t0["clear"]
    s = t0["settle"]
    o = t0["other"]
    title = ("# T0清结 · 六本数据洞察账本相符报告" if zh else
             "# T0 Clearing & Settlement · Six Data-Insight Ledgers Reconciliation Report")
    L += [title, "",
          ("**理论升级**：银行「日清月结」 → **T0清（秒级清分）· T0结（当日结算）· T0六本数据洞察账本 · 其他数据六本账本相符**"
           if zh else
           "**Theory upgrade**: bank doctrine \u201cdaily clearing, monthly settlement, six-way tie-out\u201d → **T0 Clear (intraday) · T0 Settle (same-day) · six T0 data-insight ledgers · other data ledgers tied out**"),
          ""]
    if d.get("sample"):
        L += ["> **SAMPLE DATA** · " + ("样例数据，仅用于流程验证，不构成正式对账凭证。" if zh else "workflow sample only, not a formal reconciliation certificate."), ""]
    if d.get("redacted"):
        L += ["> **REDACTED** · " + ("账户、业务单号与结算单号已做哈希掩码。" if zh else "accounts, business ids and settlement ids are hash-masked."), ""]
    verdict = d["verdict"]
    L += [("## 结论：%s" if zh else "## Verdict: %s") % verdict, "",
          f"| {'项目' if zh else 'Item'} | {'值' if zh else 'Value'} |", "|---|---|",
          f"| {'六本账' if zh else 'Six ledgers'} | **{d['pass']} PASS / {d['warn']} WARN / {d['fail']} FAIL** |",
          f"| {'其他数据账本' if zh else 'Other ledgers'} | **{o['status'].upper()}** · {o['ruleCount']} {'组' if zh else 'pair(s)'} · {o['varianceCount']} {'差异' if zh else 'variance(s)'} |",
          f"| {'业务日期' if zh else 'Business date'} | {d.get('date') or '-'} |",
          f"| {'T0 清分批次' if zh else 'T0 clearing batch'} | `{c['clearBatch']}` |",
          f"| {'生成时间' if zh else 'Generated'} | {d['generated_at']} |",
          f"| {'耗时' if zh else 'Elapsed'} | {d['elapsed']} s |",
          f"| {'来源文件' if zh else 'Sources'} | {', '.join('`%s`' % v for v in d['files'].values() if v) or '-' } |", ""]

    L += [("## 一、T0清 · 清分" if zh else "## 1. T0 Clear"), "",
          f"| {'指标' if zh else 'Metric'} | {'值' if zh else 'Value'} |", "|---|---|",
          f"| {'输入行数' if zh else 'Input rows'} | {c['rows']} |",
          f"| {'唯一事件' if zh else 'Unique events'} | {c['unique']} |",
          f"| {'入账（一次）' if zh else 'Applied once'} | {c['applied']} |",
          f"| {'幂等重复（重复扣费拦截）' if zh else 'Idempotent duplicates blocked'} | {c['duplicates']} |",
          f"| {'冲突事件' if zh else 'Conflicting events'} | {c['conflicts']} |",
          f"| {'拒绝行' if zh else 'Rejected rows'} | {c['rejected']} |",
          f"| {'冲正（已冲正 / 冲正笔）' if zh else 'Reversals (reversed / reversal legs)'} | {c['reversed']} / {c['reversals']} |",
          f"| {'贷记合计' if zh else 'Gross credit'} | {c['grossIn']} |",
          f"| {'借记合计' if zh else 'Gross debit'} | {c['grossOut']} |",
          f"| {'清分净额' if zh else 'Net cleared'} | **{c['net']}** |", ""]

    L += [("## 二、T0结 · 结算" if zh else "## 2. T0 Settle"), "",
          f"| {'指标' if zh else 'Metric'} | {'值' if zh else 'Value'} |", "|---|---|",
          f"| {'结算明细行' if zh else 'Settlement lines'} | {s['lines']} |",
          f"| {'已结金额' if zh else 'Settled total'} | **{s['settled']}** |",
          f"| {'未结金额' if zh else 'Unsettled'} | {s['unsettled']} |",
          f"| {'超结金额' if zh else 'Excess'} | {s['excess']} |",
          f"| {'跨日结算（非 T0）' if zh else 'Late (not same-day T0)'} | {s['late']} |",
          f"| {'结算凭证' if zh else 'Vouchers'} | {s['vouchers']} · {'链校验通过' if (s['voucherChainOk'] and zh) else ('chain verified' if s['voucherChainOk'] else ('链校验失败' if zh else 'chain BROKEN'))} |", ""]

    L += [("## 三、T0 六本数据洞察账本（大模型 / Token 统计口径）" if zh else "## 3. Six T0 data-insight ledgers (LLM / Token statistics naming)"), "",
          ("命名口径：采用主流大模型厂商 Token 统计字段与 DSH 生态统计面板名称（Billion Context / DSH context / Better Sidebar / DSH market：Token 统计、耗时统计、调用统计、费用统计）；括号内为旧键别名，输出文件名保持不变。"
           if zh else
           "Naming: mainstream LLM-vendor Token usage fields and DSH-ecosystem stats panel names (Token stats, Latency stats, Invocation stats, Cost stats as in Billion Context / DSH context / Better Sidebar / DSH market); the bracketed key is the legacy alias; output file names stay stable."), "",
          f"| # | {'账本' if zh else 'Ledger'} | {'键 / Key' if zh else 'Key'} | {'银行相符口径' if zh else 'Bank tie-out'} | {'状态' if zh else 'Status'} | {'行数' if zh else 'Rows'} | {'相符口径' if zh else 'Tie-out'} |",
          "|---|---|---|---|---|---|---|"]
    for i, l in enumerate(d["ledgers"], 1):
        L.append(f"| {i} | {l['name'] if zh else l['nameEn']} | `{l['id']}` ({l.get('alias', '')}) | {l['bank'] if zh else l['bankEn']} | **{l['status']}** | {l['rows']} | {l['tie'] if zh else l['tieEn']} |")
    L += ["", ("## 四、其他数据六本账相符（内外账相符）" if zh else "## 4. Other data six-ledger tie-out (internal vs external)"), ""]
    groups = o.get("groups") or []
    if groups:
        L += [("### 4.1 统计组六本账" if zh else "### 4.1 Statistic groups — six ledgers each"), "",
              f"| {'统计组' if zh else 'Group'} | {'统计面板' if zh else 'Stats feature'} | {'状态' if zh else 'Status'} | {'六本账槽位（状态）' if zh else 'Six slots (status)'} |",
              "|---|---|---|---|"]
        for g in groups:
            chips = " · ".join("%s `%s`" % ((sg["name"] if zh else sg["nameEn"]), sg["status"]) for sg in g.get("slots", []))
            L.append(f"| {g['name'] if zh else g['nameEn']} | {g['stats'] if zh else g['statsEn']} | **{g['status']}** | {chips} |")
        L.append("")
    if o.get("rules"):
        L += [("### 4.2 对账规则明细" if zh else "### 4.2 Pair rules"), "",
              f"| {'规则' if zh else 'Rule'} | {'组 / 名称' if zh else 'Pair'} | {'匹配' if zh else 'Matched'} | {'差异' if zh else 'Variances'} | {'状态' if zh else 'Status'} |", "|---|---|---|---|---|"]
        for r in o["rules"]:
            rst = "error" if r.get("error") else ("PASS" if r.get("varianceCount", 0) == 0 else "FAIL")
            L.append(f"| `{r['id']}` | {r['name'] if zh else (r.get('nameEn') or r['name'])} | {r.get('matched', 0)} | {r.get('varianceCount', 0)} | **{rst}** |")
        L.append("")
    else:
        L += [("未声明其他数据账本（缺少 `t0_ledgers.json`）：该项记为 WARN，不伪造相符。" if zh else
               "No other data ledgers declared (no `t0_ledgers.json`): recorded as WARN, never a fabricated PASS."), ""]

    L += [("## 五、差异明细" if zh else "## 5. Variance detail"), ""]
    if d.get("variances"):
        L += [f"| ID | {'类型' if zh else 'Type'} | {'级别' if zh else 'Sev'} | {'键' if zh else 'Key'} | {'左' if zh else 'Left'} | {'右' if zh else 'Right'} | {'解释' if zh else 'Explained'} | {'说明' if zh else 'Detail'} |",
              "|---|---|---|---|---|---|---|---|"]
        for v in d["variances"][:50]:
            L.append(f"| `{v['variance_id']}` | {v['type']} | {v['severity'].upper()} | {v['key']} | {v['left']} | {v['right']} | {'是' if v['explained'] else '否' if zh else ('yes' if v['explained'] else 'no')} | {v['detail']} |")
        if len(d["variances"]) > 50:
            L.append(("| … | 另有 %d 条，见 `T0清结_差异账.csv` | | | | | | |" if zh else "| … | %d more, see `T0清结_差异账.csv` | | | | | | |") % (len(d["variances"]) - 50))
        L.append("")
    else:
        L += [("无差异：六本账 100% 相符，其他数据账本差异 0。" if zh else "No variances: all six ledgers tie 100%, other data ledgers show zero difference."), ""]

    L += [("## 六、边界与口径" if zh else "## 6. Boundaries"), ""]
    L += ([
        "1. 本地离线、纯标准库、只读输入；不连接任何平台接口、不移动资金、不产生真实清分或支付指令。",
        "2. 幂等键为 `event_id`：完全相同的重放只入账一次（`duplicates` 计数，重复扣费 = 0）；同一 `event_id` 内容不一致整组拒绝并计入差异账。",
        "3. 冲正必须与原事件同账户、反方向、等金额，且只能冲正一次；连冲、重复冲正、冲正不存在的事件均拒绝并计入差异账。",
        "4. 金额全程 Decimal 计算并保留两位小数；`T0C-` 批次号与 `T0V-` 凭证号由内容哈希确定，可复算。",
        "5. 凭证链为防篡改哈希链（SHA-256），不是法律发票或支付凭证；缺失结算、余额、其他账本证据时只记 WARN，绝不伪造 PASS。",
        "6. `t0_late_settlement` 表示结算日期晚于清分日，属于跨日结（T+），与 T0 结口径不符但保留入账。",
        "7. 已提供解释（`t0_explanations.*`：键 → 原因/证据）的差异记为已解释，不再作为阻断项，但仍保留在差异账中可审计。",
        "8. 账本名称为大模型 / Token 统计展示口径（旧键保留为别名）；`groups` 只把其他账本对组织成六本账槽位，勾稽仍由声明式规则完成，缺槽位只记 WARN。",
    ] if zh else [
        "1. Local, offline, stdlib only, read-only on inputs; no platform API, no money movement, no real clearing or payment instruction.",
        "2. Idempotency key is `event_id`: an identical replay is applied once (`duplicates` counted, double-charge = 0); conflicting payloads for one `event_id` reject the whole group into the variance ledger.",
        "3. A reversal must share the account, be opposite in direction and equal in amount, and may happen only once; chained, duplicate or orphan reversals are rejected into the variance ledger.",
        "4. All amounts use Decimal to the cent; `T0C-` batch ids and `T0V-` voucher ids are content-hashed and reproducible.",
        "5. The voucher chain is a tamper-evident SHA-256 chain, not a legal invoice or payment proof; missing settlement/balance/other-ledger evidence is WARN, never a fabricated PASS.",
        "6. `t0_late_settlement` marks settlement dated after the clearing date (T+, not same-day T0); it is still recorded.",
        "7. A variance with an explanation (`t0_explanations.*`: key -> reason/evidence) is kept in the variance ledger as explained and no longer blocks.",
        "8. Ledger names follow LLM / Token statistics naming (legacy keys remain as aliases); `groups` only organises pairs into six-ledger slots, the declared rules still do the tie-out, and a missing slot is WARN only.",
    ])
    L += ["", ("---" if zh else "---"), "",
          ("T0数据洞察 · `t0_ledger.py` 离线生成 · v%s · 本地数据 · 零网络 · 零凭据 · 零遥测" if zh else
           "T0 Data Insight · generated offline by `t0_ledger.py` · v%s · local data · zero network · zero credentials · zero telemetry") % d["plugin_version"], ""]
    return "\n".join(L)


# --------------------------------------------------------------------------- append audit
def append_audit(base, d, args):
    audit_p = os.path.join(base, "六相符_审计日志.jsonl")
    prev, seq = "0" * 64, 1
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
        "seq": seq, "event_id": str(uuid.uuid4()), "ts": d["generated_at"], "actor": "local-user",
        "tool": "t0_ledger.py", "plugin_version": d["plugin_version"], "policy_version": POLICY_VERSION,
        "input": {"workspace": base, "events": args.events, "settlements": args.settlements,
                  "balances": args.balances, "ledgers": args.ledgers, "explanations": args.explanations,
                  "locale": args.locale, "redact": bool(args.redact), "sample": bool(args.sample)},
        "output": {"verdict": d["verdict"], "pass": d["pass"], "warn": d["warn"], "fail": d["fail"],
                   "clearedNet": d["t0"]["clear"]["net"], "settled": d["t0"]["settle"]["settled"],
                   "varianceCount": len(d["variances"]),
                   "otherStatus": d["t0"]["other"]["status"],
                   "otherVariances": d["t0"]["other"]["varianceCount"]},
        "prev_hash": prev,
    }
    event["hash"] = hashlib.sha256(json.dumps(event, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    with open(audit_p, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


# --------------------------------------------------------------------------- main
def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="T0 clearing, T0 settlement & six data-insight ledgers")
    ap.add_argument("workspace", help="Workspace directory (inputs and outputs live here)")
    ap.add_argument("--events", default=None, help="Workspace-relative events file (default: auto-discover)")
    ap.add_argument("--settlements", default=None, help="Workspace-relative settlement file (default: auto-discover)")
    ap.add_argument("--balances", default=None, help="Workspace-relative balance file (default: auto-discover)")
    ap.add_argument("--ledgers", default=None, help="Workspace-relative other-ledger config JSON (default: auto-discover)")
    ap.add_argument("--explanations", default=None, help="Workspace-relative explanations CSV/JSON (default: auto-discover)")
    ap.add_argument("--locale", choices=("zh", "en"), default="zh")
    ap.add_argument("--redact", action="store_true", help="Mask accounts, biz ids and settlement ids")
    ap.add_argument("--sample", action="store_true", help="Mark outputs as sample data")
    ap.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as FAIL")
    ap.add_argument("--no-audit", action="store_true", help="Do not append to the chained audit log")
    ap.add_argument("--json", action="store_true", help="Print the summary JSON to stdout")
    ap.add_argument("--init-sample", action="store_true", help="Write deterministic T0 sample inputs if missing")
    ap.add_argument("--only-init", action="store_true", help="With --init-sample: stop after writing inputs")
    return ap.parse_args(argv)


def _resolve_input(base, explicit, patterns, label, allow_jsonl=False):
    if explicit:
        if not safe_rel(base, explicit):
            raise SystemExit("ERROR: %s path must be workspace-relative: %r" % (label, explicit))
        p = os.path.realpath(os.path.join(base, explicit))
        root = os.path.realpath(base)
        if not (p == root or p.startswith(root + os.sep)) or not os.path.isfile(p):
            raise SystemExit("ERROR: %s file not found inside workspace: %s" % (label, explicit))
        return p
    return discover(base, patterns)


def main(argv=None):
    t_start = time.perf_counter()
    args = parse_args(argv)
    base = os.path.abspath(args.workspace)
    if not os.path.isdir(base):
        print("ERROR: workspace is not a directory: %s" % base, file=sys.stderr)
        return 2
    zh = args.locale != "en"

    if args.init_sample:
        written, kept = init_sample(base)
        if not args.json:
            print("SAMPLE inputs written:", ", ".join(written) or "(none)")
            if kept:
                print("SAMPLE inputs kept (already existed):", ", ".join(kept))
        if args.only_init:
            return 0

    try:
        ev_p = _resolve_input(base, args.events, ["t0_events.*", "t0_event*.*", "事件流水*.*", "t0_流水*.*", "清分事件*.*"], "events")
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if not ev_p:
        print("ERROR: no T0 events file found (use --events or --init-sample)", file=sys.stderr)
        return 2
    try:
        st_p = _resolve_input(base, args.settlements, ["t0_settlements.*", "t0_settlement*.*", "t0_结算*.*", "结算流水*.*"], "settlements")
        bl_p = _resolve_input(base, args.balances, ["t0_balance*.*", "t0_balances.*", "t0_头寸*.*", "头寸余额*.*"], "balances")
        ld_p = _resolve_input(base, args.ledgers, ["t0_ledgers.json", "t0_other*.json", "other_ledgers*.json"], "ledgers")
        ex_p = _resolve_input(base, args.explanations, ["t0_explanations.*", "t0_说明*.*", "差异说明*.*"], "explanations")
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 2

    eng = Engine(base, args.locale, args.redact, args.sample)
    clear = eng.clear_events(ev_p)
    clear["l2"] = [dict(x, _batch=clear["batch"]) for x in clear["l2"]]
    settle = eng.settle(st_p, clear)
    clear["l2"] = [{k: v for k, v in x.items() if k != "_batch"} for x in clear["l2"]]
    pos = eng.position(bl_p, clear)
    vouchers = settle["vouchers"]
    chain_ok = eng.verify_vouchers(vouchers) if vouchers else True
    if not settle["present"]:
        for acct in sorted(set(clear["net"]) | set(pos["computed"])):
            eng.add_var("settlement_unverified", "warn", "settle", acct,
                        left=n2(clear["net"].get(acct, ZERO)), right="",
                        detail="缺少结算数据，未结金额待确认" if zh else "no settlement data; unsettled amount unverified")
        eng.add_var("voucher_unverified", "warn", "voucher", "vouchers",
                    detail="缺少结算数据，无凭证可校验" if zh else "no settlement data; no vouchers to verify")
    elif not vouchers:
        eng.add_var("voucher_unverified", "warn", "voucher", "vouchers",
                    detail="无有效结算行，无凭证可校验" if zh else "no valid settlement lines; no vouchers to verify")

    # voucher ↔ settlement tie, voucher ↔ clearing tie
    v_acct = {}
    for v in vouchers:
        v_acct[v["account"]] = v_acct.get(v["account"], ZERO) + dec(v["amount"])
    s_acct = {}
    for x in settle["valid"]:
        s_acct[x["account"]] = s_acct.get(x["account"], ZERO) + x["amount"]
    all_accts = sorted(set(v_acct) | set(s_acct))
    v_tie_ok = all(v_acct.get(a, ZERO) == s_acct.get(a, ZERO) for a in all_accts)
    if vouchers and not v_tie_ok:
        eng.add_var("voucher_tie", "fail", "voucher", "sum", left="", right="",
                    detail="凭证合计 ≠ 结算明细合计" if zh else "voucher total != settlement detail total")
    s_total = sum((x["amount"] for x in settle["valid"]), ZERO)
    c_total = sum(clear["net"].values(), ZERO)
    unsettled = max(ZERO, c_total - s_total)
    excess = max(ZERO, s_total - c_total)

    other = eng.other_ledgers(ld_p)
    if ex_p:
        mapping = {}
        try:
            if ex_p.lower().endswith(".json"):
                with open(ex_p, encoding="utf-8") as f:
                    raw = json.load(f)
                if isinstance(raw, dict):
                    mapping = {str(k): str(v) for k, v in raw.items() if str(v).strip()}
            else:
                cmap, rows = table_dicts(ex_p, EXPLANATION_ALIASES)
                for _, r in rows:
                    k = str(r.get("key") or "").strip()
                    if k:
                        mapping[k] = str(r.get("reason") or "").strip()
        except Exception:
            mapping = {}
        eng.apply_explanations(mapping)
    eng.finalize_other(other)

    # rebuild statuses after explanations
    vars_ = eng.vars
    l_status = {
        "token_consumption": status_for(vars_, L1_TYPES),
        "token_breakdown": status_for(vars_, L2_TYPES),
        "cost_settlement": status_for(vars_, L3_TYPES),
        "quota_position": status_for(vars_, L4_TYPES),
        "call_voucher": status_for(vars_, L5_TYPES),
    }
    unexp_fail = [v for v in vars_ if v["severity"] == "fail" and not v["explained"]]
    warnish = [v for v in vars_ if v["severity"] == "warn" or (v["severity"] == "fail" and v["explained"])]
    l_status["unattributed_variance"] = "FAIL" if unexp_fail else ("WARN" if warnish else "PASS")

    ledgers = []
    rows_by = {
        "token_consumption": len(clear["l1"]), "token_breakdown": len(clear["l2"]),
        "cost_settlement": len(settle["rows"]), "quota_position": len(pos["rows"]),
        "call_voucher": len(vouchers), "unattributed_variance": len(vars_),
    }
    for lid, alias, nzh, nen, bzh, ben, tzh, ten in LEDGER_META:
        ledgers.append({"id": lid, "alias": alias, "aliases": [alias], "name": nzh, "nameEn": nen,
                        "bank": bzh, "bankEn": ben, "status": l_status[lid], "rows": rows_by[lid],
                        "tie": tzh, "tieEn": ten})
    pass_n = sum(1 for x in ledgers if x["status"] == "PASS")
    warn_n = sum(1 for x in ledgers if x["status"] == "WARN")
    fail_n = sum(1 for x in ledgers if x["status"] == "FAIL")
    verdict = "FAIL" if fail_n or other["status"] == "fail" else ("WARN" if warn_n or other["status"] in ("not_configured", "warn") else "PASS")

    elapsed = round(time.perf_counter() - t_start, 3)
    m = eng.mask
    files = {
        "events": os.path.relpath(ev_p, base).replace(os.sep, "/"),
        "settlements": os.path.relpath(st_p, base).replace(os.sep, "/") if st_p else None,
        "balances": os.path.relpath(bl_p, base).replace(os.sep, "/") if bl_p else None,
        "ledgers": os.path.relpath(ld_p, base).replace(os.sep, "/") if ld_p else None,
        "explanations": os.path.relpath(ex_p, base).replace(os.sep, "/") if ex_p else None,
    }

    # ---------------- write CSVs (masked at output)
    write_csv(os.path.join(base, OUT["event"]),
              ["event_id", "ts", "account", "direction", "signed_amount", "occurrences", "decision", "reason",
               "reversal_of", "biz_id", "kind", "row"],
              [[x["event_id"], x["ts"], m(x["account"]), x.get("direction") or "",
                "" if x.get("signed") is None else n2(x["signed"]), x.get("occurrences", 1),
                x["decision"], x.get("reason") or "", x.get("reversal_of") or "", m(x.get("biz_id") or ""),
                x.get("kind") or "", x.get("row", "")] for x in clear["l1"]])
    write_csv(os.path.join(base, OUT["clear"]),
              ["event_id", "ts", "account", "direction", "cleared_amount", "status", "clear_batch", "biz_id", "kind", "currency"],
              [[x["event_id"], x["ts"], m(x["account"]), x["direction"], n2(x["signed"]), x["status"],
                clear["batch"], m(x["biz_id"]), x["kind"], x["currency"]] for x in clear["l2"]])
    write_csv(os.path.join(base, OUT["settle"]),
              ["scope", "account", "batch", "cleared_net", "settled_total", "difference", "status"],
              [[r["scope"], m(r["account"]), r["batch"] or clear["batch"] if r["scope"] == "batch" else "",
                r["cleared_net"], r["settled_total"], r["difference"], r["status"]] for r in settle["rows"]])
    write_csv(os.path.join(base, OUT["position"]),
              ["account", "opening", "cleared_net", "closing", "declared", "difference", "status"],
              [[m(r["account"]), r["opening"], r["cleared_net"], r["closing"], r["declared"], r["difference"], r["status"]]
               for r in pos["rows"]])
    write_csv(os.path.join(base, OUT["voucher"]),
              ["voucher_id", "seq", "ts", "settle_id", "account", "amount", "prev_hash", "hash"],
              [[v["voucher_id"], v["seq"], v["ts"], m(v["settle_id"]), m(v["account"]), v["amount"],
                v["prev_hash"], v["hash"]] for v in vouchers])
    write_csv(os.path.join(base, OUT["settle_detail"]),
              ["settle_id", "ts", "account", "batch", "amount", "status", "row", "reason"],
              [[m(d["settle_id"]), d["ts"], m(d["account"]), d["batch"], d["amount"], d["status"], d["row"], d["reason"]]
               for d in settle["detail"]])
    write_csv(os.path.join(base, OUT["variance"]),
              ["variance_id", "type", "severity", "scope", "key", "left", "right", "diff", "detail", "explained", "reason"],
              [[v["variance_id"], v["type"], v["severity"], v["scope"], v["key"], v["left"], v["right"], v["diff"],
                v["detail"], str(bool(v["explained"])).lower(), v["reason"]] for v in vars_])
    if other.get("result") and RR is not None:
        RR.write_variance_csv(other["result"], os.path.join(base, OUT["other_diff"]), args.locale)
    else:
        write_csv(os.path.join(base, OUT["other_diff"]),
                  ["rule", "name", "variance type", "key", "left", "right", "diff", "tolerance"], [])

    with open(os.path.join(base, OUT["vouchers"]), "w", encoding="utf-8") as f:
        for v in vouchers:
            f.write(json.dumps(dict(v, settle_id=m(v["settle_id"]), account=m(v["account"])), ensure_ascii=False) + "\n")

    summary = {
        "schema": SUMMARY_SCHEMA, "tool": "t0_ledger.py", "plugin": "AllWays Reconcile Board",
        "plugin_version": manifest_version(), "policy_version": POLICY_VERSION,
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "locale": args.locale, "workspace": os.path.basename(base.rstrip(os.sep)),
        "date": clear["info"]["date"], "verdict": verdict,
        "pass": pass_n, "warn": warn_n, "fail": fail_n,
        "summary": ("%s · 六本账 %d PASS / %d WARN / %d FAIL · 其他账本 %s%s" % (
                        verdict, pass_n, warn_n, fail_n, other["status"].upper(),
                        (" · 账本组 %d 组 %d PASS" % (other.get("groupCount", 0), other.get("groupPass", 0))) if other.get("groupCount") else "")) if zh else
                   ("%s · six ledgers %d PASS / %d WARN / %d FAIL · other ledgers %s%s" % (
                        verdict, pass_n, warn_n, fail_n, other["status"].upper(),
                        (" · groups %d, %d PASS" % (other.get("groupCount", 0), other.get("groupPass", 0))) if other.get("groupCount") else "")),
        "ledgers": ledgers, "variances": vars_,
        "files": files,
        "t0": {
            "clear": clear["info"],
            "settle": {
                "lines": settle["lines"], "settled": n2(s_total), "unsettled": n2(unsettled), "excess": n2(excess),
                "matched": sum(1 for r in settle["rows"] if r["status"] == "matched"),
                "unsettled_accounts": sum(1 for r in settle["rows"] if r["status"] == "unsettled"),
                "excess_accounts": sum(1 for r in settle["rows"] if r["status"] == "excess"),
                "duplicates": settle["duplicates"], "invalid": settle["invalid"], "late": settle["late"],
                "vouchers": len(vouchers), "voucherChainOk": bool(chain_ok and v_tie_ok),
                "byBatch": settle["byBatch"], "present": settle["present"],
                "scopes": [{"account": m(r["account"]), "batch": r["batch"], "clearedNet": r["cleared_net"],
                            "settled": r["settled_total"], "difference": r["difference"], "status": r["status"]}
                           for r in settle["rows"]],
            },
            "position": {"accounts": [{"account": m(r["account"]), "opening": r["opening"], "closing": r["closing"],
                                       "declared": r["declared"], "difference": r["difference"], "status": r["status"]}
                                      for r in pos["rows"]]},
            "other": {"configured": other["configured"], "ruleCount": other["ruleCount"],
                      "matched": other["matched"], "varianceCount": other["varianceCount"],
                      "errorCount": other["errorCount"], "status": other["status"],
                      "rules": other.get("rules", []),
                      "groups": other.get("groups", []),
                      "groupCount": other.get("groupCount", 0),
                      "groupPass": other.get("groupPass", 0),
                      "groupWarn": other.get("groupWarn", 0),
                      "groupFail": other.get("groupFail", 0)},
            "accounts": {m(k): n2(v) for k, v in sorted(clear["net"].items())},
        },
        "elapsed": elapsed, "sample": bool(args.sample), "redacted": bool(args.redact),
    }

    with open(os.path.join(base, OUT["json"]), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(os.path.join(base, OUT["md"]), "w", encoding="utf-8") as f:
        f.write(render_md(summary, args.locale))

    if not args.no_audit:
        try:
            append_audit(base, summary, args)
        except OSError:
            pass

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print("T0-LEDGER v" + summary["plugin_version"], verdict, "| 六本账", pass_n, "PASS", warn_n, "WARN", fail_n, "FAIL",
              "| 其他账本", other["status"], "|", "%.3fs" % elapsed)
        for l in ledgers:
            print(" ", l["status"], (l["name"] if zh else l["nameEn"]), "[" + l["alias"] + "]", "|", l["tie"] if zh else l["tieEn"])
        for g in other.get("groups") or []:
            print(" ", g["status"], (g["name"] if zh else g["nameEn"]), "| " + str(g["pass"]) + "/" + str(len(g["slots"])), "PASS")
        if vars_:
            print("VARIANCES", len(vars_))
            for v in vars_[:20]:
                print("  ", v["severity"].upper(), v["type"], "|", v["key"], "|", v["detail"])

    if fail_n or other["status"] == "fail":
        return 1
    if verdict == "WARN" and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
