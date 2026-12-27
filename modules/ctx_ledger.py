#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Layered context ledger — extractive, provenance-preserving compression.

Capability class: long-session context compression (comparable to DSH ecosystem
plugins such as billion-context). Independent Python standard-library
implementation for AllWays Reconcile Board; no third-party code is bundled and
no affiliation is claimed.

Reads the input files the user names (never modifies them) and writes a layered
digest that fits a token budget:

  L3 digest    one line per source (unit counts, fact counts, key terms)
  L1 facts     sentences carrying hard signals (must / never / 结论 / 决定 /
               金额 / 截止 / IDs / dates / quantities), kept first
  L2 narrative highest-scoring remaining sentences

Every kept line carries `[source:line]` provenance. Duplicate lines are removed
across all sources (the first source in sorted path order wins) and counted in
`dropped.duplicates`. Extractive only: no generation, no network, no model.
Deterministic: identical inputs and budget produce identical JSON.

Usage:
    python3 ctx_ledger.py <inputs...> [--budget 100000] [--locale zh|en]
                          [--out 上下文账本] [--format md|json]

Exit codes: 0 ok; 2 bad path or no readable input.
"""
import argparse
import json
import os
import re
import sys

LEDGER_SCHEMA = "allways-context-ledger/1"
def _manifest_version():
    _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for _rel in (os.path.join(".codebuddy-plugin", "plugin.json"), "version.json"):
        try:
            with open(os.path.join(_root, _rel), encoding="utf-8") as _f:
                return str(json.load(_f).get("version", "0.0.0")).split("+")[0]
        except (OSError, ValueError):
            continue
    return "0.0.0"


PLUGIN_VERSION = _manifest_version()
DEFAULT_BUDGET = 100000
EXTS = (".md", ".txt", ".log", ".jsonl", ".csv", ".tsv")

CJK = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
ASCII_WORD = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./:%+\-]*")
SENT_SPLIT = re.compile(r"(?<=[。！？!?；;])")
FACT_CUE = re.compile(
    r"(必须|不可|禁止|不得|结论|决定|金额|预算|截止|风险|承诺|验收|冲正|差异|"
    r"\bmust\b|\bnever\b|\brequired\b|\bforbidden\b|\bdecision\b|\bdeadline\b|"
    r"\bbudget\b|\brisk\b|\bacceptance\b|\bverdict\b)", re.I)
ID_CUE = re.compile(
    r"([A-Za-z]{2,}[_-]?[0-9][A-Za-z0-9_-]{2,}|[0-9a-f]{12,}|[¥$€]\s?\d[\d,.]*|"
    r"\d+(?:\.\d+)?\s?(?:%|元|万元|亿元|MB|GB|KB|ms|秒|天|日|月|个|条|次))")
TERM_SPLIT = re.compile(r"[A-Za-z][A-Za-z0-9_-]{2,}|[\u4e00-\u9fff]{2,4}")
STOP = {"the", "and", "for", "with", "that", "this", "from", "are", "was", "not",
        "have", "has", "will", "into", "your", "you", "can", "all", "any", "but"}


def est_tokens(text):
    """Deterministic token estimate: 1 per CJK character + 1 per 4 ASCII chars."""
    if not text:
        return 0
    cjk = len(CJK.findall(text))
    rest = CJK.sub(" ", text)
    ascii_chars = sum(len(w) for w in ASCII_WORD.findall(rest))
    return cjk + (ascii_chars + 3) // 4


def collect_inputs(items):
    files = []
    for item in items:
        path = os.path.abspath(os.path.expanduser(item))
        if os.path.isdir(path):
            for root, dirs, names in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in (".git", "__pycache__", ".workbuddy", ".allways_ctx"))
                for name in sorted(names):
                    if name.lower().endswith(EXTS):
                        files.append(os.path.join(root, name))
        elif os.path.isfile(path):
            files.append(path)
        else:
            print(f"ERROR: input not found: {item}", file=sys.stderr)
            return None
    seen, unique = set(), []
    for path in files:
        real = os.path.realpath(path)
        if real not in seen:
            seen.add(real)
            unique.append(path)
    return sorted(unique)


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        raw = f.read()
    if path.lower().endswith(".jsonl"):
        out = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                out.append(line)
                continue
            if isinstance(obj, dict):
                for key in ("text", "content", "message", "summary", "measured", "item"):
                    val = obj.get(key)
                    if isinstance(val, str) and val.strip():
                        out.append(val.strip())
                        break
                else:
                    out.append(line)
            else:
                out.append(line)
        return "\n".join(out)
    return raw


def split_units(text):
    units = []
    for ln, line in enumerate(text.splitlines(), 1):
        for piece in SENT_SPLIT.split(line):
            s = piece.strip()
            if len(s) >= 4:
                units.append({"text": s, "line": ln})
    return units


def score_unit(text, first):
    score = 0.0
    is_fact = bool(FACT_CUE.search(text) or ID_CUE.search(text))
    if is_fact:
        score += 2.0
    if first:
        score += 0.8
    length = len(text)
    if 8 <= length <= 220:
        score += 0.5
    elif length > 400:
        score -= 0.5
    if text.endswith(("。", ".", "！", "!", "？", "?")):
        score += 0.2
    return round(score, 3), is_fact


def key_terms(units, limit=8):
    freq = {}
    for u in units:
        for term in TERM_SPLIT.findall(u["text"]):
            low = term.lower()
            if low in STOP or (CJK.match(term) is None and len(low) < 3):
                continue
            freq[low] = freq.get(low, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [term for term, _ in ranked[:limit]]


def parse_focus(raw):
    if not raw:
        return []
    terms = []
    for part in re.split(r"[,，;；\s]+", raw.strip()):
        t = part.strip().lower()
        if t and t not in terms:
            terms.append(t)
    return terms


def load_prior(path):
    with open(path, encoding="utf-8") as f:
        led = json.load(f)
    if not isinstance(led, dict) or led.get("schema") != LEDGER_SCHEMA:
        raise ValueError("merge input is not a context ledger")
    prior = []
    for bucket in ("facts", "narrative"):
        for u in (led.get("layers") or {}).get(bucket, []):
            if not isinstance(u, dict):
                continue
            text = str(u.get("text", "")).strip()
            if not text:
                continue
            prior.append({
                "text": text, "source": str(u.get("source", "merged")),
                "line": int(u.get("line", 0) or 0),
                "score": float(u.get("score", 0) or 0),
                "tokens": int(u.get("tokens") or est_tokens(text)),
                "fact": bucket == "facts", "carried": True,
            })
    return {"ledger": os.path.basename(path), "units": prior}


def build_ledger(inputs, budget, locale, focus=None, prior=None):
    focus = focus or []
    sources, all_units = [], []
    seen_texts = set()
    duplicates = 0
    prior_duplicates = 0

    # Carried-over units from a previous ledger share the same budget, capped at 35%.
    carried_facts, carried_narrative = [], []
    prior_norms = set()
    carried_tokens = 0
    if prior:
        carry_cap = int(budget * 0.35)
        for bucket, flag in (("facts", True), ("narrative", False)):
            pool = sorted((u for u in prior["units"] if u["fact"] == flag),
                          key=lambda u: (-u["score"], u["source"], u["line"]))
            for u in pool:
                if carried_tokens + u["tokens"] <= carry_cap:
                    (carried_facts if flag else carried_narrative).append(u)
                    carried_tokens += u["tokens"]
                    prior_norms.add(re.sub(r"\s+", " ", u["text"]).strip())
    seen_texts = set(prior_norms)

    for path in inputs:
        text = read_text(path)
        units = split_units(text)
        if not units:
            continue
        scored = []
        for idx, u in enumerate(units):
            norm = re.sub(r"\s+", " ", u["text"]).strip()
            if norm in seen_texts:
                duplicates += 1
                if norm in prior_norms:
                    prior_duplicates += 1
                continue
            seen_texts.add(norm)
            score, is_fact = score_unit(u["text"], idx == 0)
            if focus:
                low = u["text"].lower()
                hits = sum(1 for t in focus if t in low)
                if hits:
                    score = round(score + 3.0 * hits, 3)
            scored.append({"text": u["text"], "source": os.path.basename(path),
                           "line": u["line"], "score": score, "fact": is_fact,
                           "tokens": est_tokens(u["text"])})
        sources.append({"path": os.path.basename(path), "chars": len(text),
                        "units": len(scored), "facts": sum(1 for x in scored if x["fact"]),
                        "est_tokens": est_tokens(text), "keyTerms": key_terms(scored)})
        all_units.extend(scored)

    tokens_in = sum(s["est_tokens"] for s in sources)
    if prior:
        tokens_in += sum(u["tokens"] for u in prior["units"])
    digest = []
    for s in sources:
        terms = ", ".join(s["keyTerms"][:6])
        if locale == "zh":
            line = f"{s['path']}：{s['units']}条要点 / {s['facts']}条关键事实 / 关键词：{terms or '—'}"
        else:
            line = f"{s['path']}: {s['units']} units / {s['facts']} facts / terms: {terms or '—'}"
        digest.append({"text": line, "tokens": est_tokens(line)})

    # Budget: keep digest small, then fill facts, then narrative, strictly within budget.
    digest_limit = max(24, int(budget * 0.15))
    used = carried_tokens
    kept_digest = []
    digest_sum = 0
    for item in digest:
        if digest_sum + item["tokens"] > digest_limit and kept_digest:
            break
        if used + item["tokens"] > budget:
            break
        kept_digest.append(item)
        digest_sum += item["tokens"]
        used += item["tokens"]

    facts = sorted((u for u in all_units if u["fact"]), key=lambda u: (-u["score"], u["source"], u["line"]))
    narrative = sorted((u for u in all_units if not u["fact"]), key=lambda u: (-u["score"], u["source"], u["line"]))

    kept_facts, kept_narrative = [], []
    remaining = budget - used
    fact_budget = int(remaining * 0.6)
    fact_sum = 0
    for u in facts:
        if fact_sum + u["tokens"] <= fact_budget and used + u["tokens"] <= budget:
            kept_facts.append(u)
            fact_sum += u["tokens"]
    used += fact_sum
    for u in narrative:
        if used + u["tokens"] <= budget:
            kept_narrative.append(u)
            used += u["tokens"]
    # If facts were few and narrative is exhausted, remaining room takes further facts.
    kept_ids = {id(u) for u in kept_facts}
    for u in facts:
        if id(u) in kept_ids:
            continue
        if used + u["tokens"] <= budget:
            kept_facts.append(u)
            used += u["tokens"]

    out_facts = carried_facts + kept_facts
    out_narrative = carried_narrative + kept_narrative
    for bucket in (out_facts, out_narrative):
        bucket.sort(key=lambda u: (u["source"], u["line"]))

    def pub(items):
        rows = []
        for u in items:
            row = {"text": u["text"], "source": u["source"], "line": u["line"],
                   "score": u["score"], "tokens": u["tokens"]}
            if u.get("carried"):
                row["carried"] = True
            rows.append(row)
        return rows

    out_tokens = used
    ratio = round(tokens_in / out_tokens, 2) if out_tokens else 0.0
    merged = None
    if prior:
        merged = {"ledger": prior["ledger"], "carriedFacts": len(carried_facts),
                  "carriedNarrative": len(carried_narrative),
                  "carriedTokens": carried_tokens, "priorDuplicates": prior_duplicates}
    return {
        "schema": LEDGER_SCHEMA, "plugin_version": PLUGIN_VERSION,
        "method": "extractive-layered-v1", "budget": budget, "locale": locale,
        "est_tokens_in": tokens_in, "est_tokens_out": out_tokens,
        "compression_ratio": ratio,
        "focus": focus,
        "sources": sources,
        "layers": {"digest": [d["text"] for d in kept_digest],
                   "facts": pub(out_facts), "narrative": pub(out_narrative)},
        "dropped": {"facts": len(facts) - len(kept_facts),
                    "narrative": len(narrative) - len(kept_narrative),
                    "duplicates": duplicates,
                    "unitsTotal": len(all_units)},
        "merged": merged,
        "notes": "extractive only; original files untouched; no model, no network",
    }


def render_md(led, locale):
    zh = locale == "zh"

    def line_of(u):
        s = f"- {u['text']} `[{u['source']}:{u['line']}]`"
        if u.get("carried"):
            s += " · 承接上次" if zh else " · carried over"
        return s

    L = []
    if zh:
        L += ["# 上下文账本 · 分层压缩（" + LEDGER_SCHEMA + "）", "",
              f"> 预算 {led['budget']} tokens · 输入约 {led['est_tokens_in']} · 输出约 {led['est_tokens_out']} · 压缩比 {led['compression_ratio']}×",
              "> 抽取式压缩：只挑选与归并原文句子，不改写、不生成、不联网；原文件未修改。"]
        if led.get("focus"):
            L.append(f"> 聚焦词（仅用于排序加权，不改写原文）：{', '.join(led['focus'])}")
        L += ["", "## 来源", "", "| 来源 | 字符 | 要点 | 关键事实 | 估算 tokens | 关键词 |", "|---|---|---|---|---|---|"]
        for s in led["sources"]:
            L.append(f"| {s['path']} | {s['chars']} | {s['units']} | {s['facts']} | {s['est_tokens']} | {', '.join(s['keyTerms'][:6])} |")
        L += ["", "## L3 · 摘要", ""] + [f"- {d}" for d in led["layers"]["digest"]]
        L += ["", "## L1 · 关键事实（优先保留）", ""]
        L += [line_of(u) for u in led["layers"]["facts"]] or ["- （无）"]
        L += ["", "## L2 · 叙述要点", ""]
        L += [line_of(u) for u in led["layers"]["narrative"]] or ["- （无）"]
        L += ["", "## 丢弃与边界", "",
              f"- 跨来源重复行 {led['dropped'].get('duplicates', 0)} 条已去重（含与上次账本重复；保留路径序最先出现的一条）。",
              f"- 未纳入：事实 {led['dropped']['facts']} 条、叙述 {led['dropped']['narrative']} 条（共 {led['dropped']['unitsTotal']} 条要点，仅统计本次新输入）。"]
        if led.get("merged"):
            m = led["merged"]
            L.append(f"- 承接上次账本 `{m['ledger']}`：事实 {m['carriedFacts']} 条、叙述 {m['carriedNarrative']} 条（{m['carriedTokens']} tokens，上限为预算 35%）；与既有要点重复 {m['priorDuplicates']} 条已跳过。")
        L += ["- 被丢弃的只是压缩视图中的展示项，原文件保持完整，可按 `[来源:行号]` 回原文件核对。",
              "- 快速核验：`python3 modules/ctx_inspect.py <目录>` 可查看上下文构成与预算占用。", ""]
    else:
        L += ["# Context Ledger — Layered Compression (" + LEDGER_SCHEMA + ")", "",
              f"> Budget {led['budget']} tokens · input ~{led['est_tokens_in']} · output ~{led['est_tokens_out']} · ratio {led['compression_ratio']}x",
              "> Extractive only: selects and orders original sentences. No rewriting, no generation, no network; sources untouched."]
        if led.get("focus"):
            L.append(f"> Focus terms (ranking boost only, text is never rewritten): {', '.join(led['focus'])}")
        L += ["", "## Sources", "", "| Source | Chars | Units | Facts | Est. tokens | Key terms |", "|---|---|---|---|---|---|"]
        for s in led["sources"]:
            L.append(f"| {s['path']} | {s['chars']} | {s['units']} | {s['facts']} | {s['est_tokens']} | {', '.join(s['keyTerms'][:6])} |")
        L += ["", "## L3 · Digest", ""] + [f"- {d}" for d in led["layers"]["digest"]]
        L += ["", "## L1 · Facts (kept first)", ""]
        L += [line_of(u) for u in led["layers"]["facts"]] or ["- (none)"]
        L += ["", "## L2 · Narrative", ""]
        L += [line_of(u) for u in led["layers"]["narrative"]] or ["- (none)"]
        L += ["", "## Dropped and boundaries", "",
              f"- Duplicate lines removed across sources: {led['dropped'].get('duplicates', 0)} (including repeats of a merged ledger; first source in path order wins).",
              f"- Omitted from this view: {led['dropped']['facts']} facts, {led['dropped']['narrative']} narrative units (of {led['dropped']['unitsTotal']} total, new inputs only)."]
        if led.get("merged"):
            m = led["merged"]
            L.append(f"- Carried from previous ledger `{m['ledger']}`: {m['carriedFacts']} facts, {m['carriedNarrative']} narrative units ({m['carriedTokens']} tokens, capped at 35% of budget); {m['priorDuplicates']} repeated lines skipped.")
        L += ["- Omitted items are only left out of the compressed view; source files stay intact and every kept line keeps `[source:line]` provenance.",
              "- Inspect composition and budget usage with `python3 modules/ctx_inspect.py <dir>`.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="Layered extractive context ledger")
    ap.add_argument("inputs", nargs="+", help="Files or directories to compress")
    ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET, help="Token budget for the compressed view")
    ap.add_argument("--locale", choices=("zh", "en"), default="zh")
    ap.add_argument("--out", default="上下文账本", help="Output base path (writes <out>.md and <out>.json)")
    ap.add_argument("--focus", help="Comma-separated focus terms; matching sentences get a selection boost (no rewriting)")
    ap.add_argument("--merge", help="Prior ledger JSON to carry forward; new inputs are deduplicated against it")
    ap.add_argument("--format", choices=("md", "json", "both"), default="both")
    A = ap.parse_args()
    if A.budget < 60:
        print("ERROR: --budget must be at least 60 tokens", file=sys.stderr)
        return 2
    inputs = collect_inputs(A.inputs)
    if not inputs:
        print("ERROR: no readable input files", file=sys.stderr)
        return 2
    prior = None
    if A.merge:
        try:
            prior = load_prior(os.path.abspath(os.path.expanduser(A.merge)))
        except (OSError, ValueError) as exc:
            print(f"ERROR: cannot merge ledger: {exc}", file=sys.stderr)
            return 2
    ledger = build_ledger(inputs, A.budget, A.locale, parse_focus(A.focus), prior)
    if not ledger["sources"]:
        print("ERROR: inputs contain no usable sentences", file=sys.stderr)
        return 2
    out = os.path.abspath(A.out)
    if A.format in ("md", "both"):
        with open(out + ".md", "w", encoding="utf-8") as f:
            f.write(render_md(ledger, A.locale))
    if A.format in ("json", "both"):
        with open(out + ".json", "w", encoding="utf-8") as f:
            f.write(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n")
    merged_note = ""
    if ledger.get("merged"):
        merged_note = f" merged={ledger['merged']['ledger']}(f{ledger['merged']['carriedFacts']}/n{ledger['merged']['carriedNarrative']})"
    print(f"CTX-LEDGER {LEDGER_SCHEMA} in~{ledger['est_tokens_in']} out~{ledger['est_tokens_out']} "
          f"ratio={ledger['compression_ratio']}x facts={len(ledger['layers']['facts'])} "
          f"narrative={len(ledger['layers']['narrative'])} budget={ledger['budget']}{merged_note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
