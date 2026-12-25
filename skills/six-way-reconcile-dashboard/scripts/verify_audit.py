#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline verifier for the chained SHA-256 audit log (read-only)."""
import argparse
import hashlib
import json
import os
import sys

p = argparse.ArgumentParser()
p.add_argument("workspace", nargs="?", default=".")
A = p.parse_args()
BASE = os.path.abspath(A.workspace)
AUDIT = os.path.join(BASE, "六相符_审计日志.jsonl")
if not os.path.isfile(AUDIT):
    print("AUDIT: no log file found:", AUDIT, file=sys.stderr)
    sys.exit(1)

prev = "0" * 64
seq = 0
count = 0
first_ts = last_ts = ""
with open(AUDIT, encoding="utf-8") as f:
    for lineno, line in enumerate(f, 1):
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except ValueError as e:
            print(f"AUDIT FAIL: line {lineno} invalid JSON: {e}", file=sys.stderr)
            sys.exit(1)
        claimed = ev.get("hash", "")
        body = {k: v for k, v in ev.items() if k != "hash"}
        calc = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        if claimed != calc:
            print(f"AUDIT FAIL: line {lineno} hash mismatch (tampering detected)", file=sys.stderr)
            sys.exit(1)
        if ev.get("prev_hash") != prev:
            print(f"AUDIT FAIL: line {lineno} broken hash chain", file=sys.stderr)
            sys.exit(1)
        if int(ev.get("seq", -1)) != seq + 1:
            print(f"AUDIT FAIL: line {lineno} sequence discontinuity", file=sys.stderr)
            sys.exit(1)
        seq = int(ev["seq"])
        prev = claimed
        count += 1
        if not first_ts:
            first_ts = ev.get("ts", "")
        last_ts = ev.get("ts", "")

print(f"AUDIT OK: {count} chained events, seq 1..{seq}, {first_ts} -> {last_ts}")
