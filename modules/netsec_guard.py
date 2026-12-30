#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Network-security & data-leak posture guard (stdlib only, offline).

Two independent audits, both local and read-only on sources:

1. Source baseline (`scan_source`): parses every bundled .py file with `ast`
   and confirms the runtime code contains no network client imports
   (socket/urllib/http/requests/...; the single reviewed opt-in exception is
   `modules/updater.py`, see `NETWORK_ALLOW`), no dynamic code execution
   (eval/exec/__import__), and uses `subprocess` only in the documented
   allowlist (`mcp/server.py`, fixed argv, no shell). Also flags hard-coded
   credential literals and sensitive filenames in the package tree.

2. Workspace data scan (`scan_workspace`): walks text files inside the chosen
   workspace (bounded by file count and bytes, skipping VCS/cache folders) and
   looks for private keys, cloud/API tokens, JWTs, password assignments,
   Chinese resident ID numbers, bank card numbers, mobile numbers and e-mail
   addresses. Every hit is reported masked — the raw value is never printed,
   written or stored.

`audit()` combines both into a single `allways-netsec/1` record with a
risk level (high / medium / low), recommendations mapped to the PRC
Cybersecurity Law, Data Security Law and Personal Information Protection Law
plus common overseas expectations (data minimisation, encryption, retention),
and an explicit boundary statement: this is a hygiene checklist, not a
certified penetration test, not legal advice and not a compliance certificate.

Usage:
    python3 netsec_guard.py [WORKSPACE] [--plugin ROOT] [--json]
                            [--locale zh|en] [--report FILE]
                            [--max-files N] [--max-bytes N] [--strict]

Exit codes: 0 clean (or only low/medium without --strict); 1 high-severity
finding (or medium with --strict); 2 bad arguments.
"""
import argparse
import ast
import datetime
import json
import os
import re
import sys

SCHEMA = "allways-netsec/1"
SOURCE_SCHEMA = "allways-netsec-source/1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

IGNORE_DIRS = {".git", ".workbuddy", ".codebuddy-plugin", "__pycache__",
               ".allways_ctx", "node_modules", ".venv", "venv", "dist", "release"}
SOURCE_DIRS = ("modules", "mcp", "skills")
SUBPROCESS_ALLOW = {
    "mcp/server.py": "fixed-argv launcher for bundled scripts, shell=False",
    "modules/workbench.py": "read-only git queries with fixed argv",
    "skills/six-way-reconcile-dashboard/scripts/run_checks.py": "CI gate running tests and builds",
    "modules/updater.py": "post-swap self-check: fixed-argv python -I six_check.py --help with timeout, shell=False",
}
# Reviewed, explicit opt-in exception to the zero-network baseline: the
# self-updater only runs when the user asks for it (--check-update / --update /
# --rollback-update, or the board's one-click update button through the
# 127.0.0.1-only bridge). Fixed HTTPS host allowlist, checksum verified, no
# telemetry, no credentials. Every other runtime script stays zero-network.
NETWORK_ALLOW = {
    "modules/updater.py": ("opt-in self-updater: explicit user action only; fixed HTTPS allowlist "
                           "(registry.npmjs.org, api.github.com, github.com release assets); "
                           "checksum verified before any file is written; no telemetry, no credentials"),
}
NETWORK_MODULES = {"socket", "urllib", "urllib2", "urllib3", "http", "httpx",
                   "requests", "aiohttp", "ftplib", "smtplib", "telnetlib",
                   "xmlrpc", "paramiko", "ssl", "websocket", "grpc", "poplib",
                   "imaplib", "nntplib", "socketserver"}
DYNAMIC_NAMES = {"eval", "exec", "__import__", "compile", "breakpoint"}
DANGEROUS_ATTRS = {"system", "popen", "spawnl", "spawnv", "call", "check_call",
                   "check_output", "Popen", "run"}

TEXT_EXTS = {".md", ".markdown", ".txt", ".csv", ".tsv", ".json", ".jsonl",
             ".html", ".htm", ".xml", ".eml", ".yaml", ".yml", ".ini", ".cfg",
             ".conf", ".log", ".env", ".sql", ".ndjson"}
SENSITIVE_NAME = re.compile(
    r"(^|/)(\.env(\.[^/]+)?|id_rsa|id_dsa|id_ecdsa|id_ed25519|"
    r"[^/]+\.(pem|key|p12|pfx|jks|keystore|kdbx)|"
    r"(credentials|secrets?)(\.[^/]+)?)$", re.I)

# (type, severity, compiled regex, masker kind)
PATTERNS = [
    ("private_key", "high",
     re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "block"),
    ("cloud_key", "high",
     re.compile(r"\b(AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|"
                r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
                r"xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,}|"
                r"glpat-[A-Za-z0-9_-]{16,}|npm_[A-Za-z0-9]{20,})\b"), "token"),
    ("jwt", "high",
     re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}\b"), "token"),
    ("secret_assignment", "high",
     re.compile(r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?token|"
                r"auth[_-]?token|client[_-]?secret|token)\s*[:=：]\s*[\"']?([^\s\"',;]{6,})"),
     "assignment"),
    ("cn_id", "medium",
     re.compile(r"(?<![0-9A-Za-z])[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])"
                r"(?:0[1-9]|[12]\d|3[01])\d{3}[0-9Xx](?![0-9A-Za-z])"), "token"),
    ("bank_card", "medium",
     re.compile(r"(?<![0-9A-Za-z])(?:62|4\d|5[1-5])\d{14,17}(?![0-9A-Za-z])"), "token"),
    ("phone_cn", "medium",
     re.compile(r"(?<![0-9A-Za-z])1[3-9]\d{9}(?![0-9A-Za-z])"), "token"),
    ("email", "low",
     re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "token"),
]
PLACEHOLDER = re.compile(r"^(\*+|x+|X+|-+|_+|\.+|<[^>]*>|\{[^}]*\}|changeme|"
                         r"example|redacted|none|null|true|false|password|secret)$", re.I)

FINDING_LABELS = {
    "network_import": ("网络客户端导入", "network client import"),
    "dynamic_code": ("动态代码执行", "dynamic code execution"),
    "subprocess_use": ("子进程调用（不在白名单）", "subprocess use outside allowlist"),
    "secret_literal": ("源码内硬编码凭据字面量", "hard-coded credential literal"),
    "sensitive_file": ("包内敏感文件名", "sensitive filename in package"),
    "private_key": ("私钥块", "private key block"),
    "cloud_key": ("云/API 令牌", "cloud / API token"),
    "jwt": ("JWT 令牌", "JWT token"),
    "secret_assignment": ("口令/密钥赋值", "password / secret assignment"),
    "cn_id": ("居民身份证号", "resident ID number"),
    "bank_card": ("银行卡号", "bank card number"),
    "phone_cn": ("手机号码", "mobile number"),
    "email": ("电子邮箱", "e-mail address"),
}
SEV_ORDER = {"high": 0, "medium": 1, "low": 2}

RECOMMENDATIONS = [
    ("netseg", "保持零网络与零凭据", "Keep zero-network and zero-credential posture",
     "不新增出站连接、遥测或内置令牌；如需联网能力，单独评审并显式开关",
     "No outbound calls, telemetry or embedded tokens; any online capability needs separate review and an explicit opt-in",
     "《网络安全法》第二十一条；最小权限原则"),
    ("minimize", "数据最小必要", "Data minimisation",
     "核对前先删除或排除与对账无关的个人信息文件；只读工作区内必要数据",
     "Remove or exclude personal data not needed for reconciliation; read only what the workspace needs",
     "《个人信息保护法》第六条、第五十一条"),
    ("redact", "共享前脱敏与样例标识", "Redact and sample-mark before sharing",
     "对外分享报告时使用 --redact 掩码主键/昵称/差异表，并以 --sample 标注样例数据；掩码为哈希前缀，非匿名化保证",
     "Use --redact for keys/nicknames/variances and --sample for sample data; masking is hash-prefix masking, not anonymisation",
     "《个人信息保护法》第七十三条（去标识化）；GDPR Art.5/25"),
    ("secrets", "密钥与口令零落盘", "No secrets at rest",
     "工作区出现私钥、云令牌、口令赋值时先轮换密钥再清理，不能只删文件；不要将 .env/密钥文件纳入对账目录",
     "Rotate any exposed key/password before cleaning up; keep .env and key files out of reconciliation folders",
     "《数据安全法》第二十七条；等保 2.0 访问控制"),
    ("pii", "个人敏感信息分级", "Classify personal data",
     "身份证号、银行卡号、手机号、邮箱建议分库分级管理，报告与差异 CSV 仅保留必要字段",
     "Classify ID numbers, bank cards, phones and e-mails; keep only necessary fields in reports and variance CSVs",
     "《数据安全法》第二十一条（分类分级）；《个人信息保护法》第二十八条"),
    ("audit", "审计日志完整性", "Audit-log integrity",
     "定期运行 verify_audit.py 校验链式 SHA-256 审计日志，按内控要求留存不少于六个月",
     "Run verify_audit.py regularly on the chained audit log and retain it for the required period (>= 6 months under PRC law)",
     "《网络安全法》第二十一条（网络日志留存不少于六个月）"),
    ("rules", "规则文件只作数据", "Rules are data only",
     "勾稽规则 JSON 不执行任何代码；不要接受来源不明的规则文件，越界路径一律拒绝",
     "Reconciliation rule JSON is never executed; reject untrusted rule files and escaping paths",
     "《数据安全法》第二十七条；输入校验（OWASP ASVS 5.1）"),
    ("mcp", "MCP 最小暴露面", "Least-exposed MCP surface",
     "MCP 服务器保持零鉴权的本地 stdio、固定 argv、无 shell；仅在有隔离要求的本机启用，不暴露公网端口",
     "MCP server stays local stdio, zero-auth, fixed argv, no shell; never expose it on a public port",
     "《网络安全法》第二十一条（边界防护）；等保 2.0"),
    ("backup", "备份与可恢复", "Backup and recovery",
     "对账报告、审计日志与基线定期离线备份，确保基线漂移对比可追溯",
     "Back up reports, audit log and baselines offline so drift comparisons remain traceable",
     "《网络安全法》第二十一条（数据备份）；等保 2.0"),
    ("review", "海外数据合规复核", "Overseas data-transfer review",
     "面向海外市场上架或跨境使用时，先做数据出境与本地隐私法评估（如 GDPR、CCPA），不要把真实客户数据带入样例包",
     "Before overseas listing or cross-border use, assess data-transfer duties (GDPR/CCPA) and keep real customer data out of sample packages",
     "《数据安全法》第三十六条、第五十六条；《个人信息保护法》第三十八条"),
]

BOUNDARIES = {
    "zh": [
        "本体检是本地静态与文本扫描清单，不是渗透测试、不是法律意见、不构成等保测评或任何合规认证。",
        "源码扫描仅覆盖随包运行时脚本（modules/mcp/skills），不覆盖解释器、第三方操作系统或用户自装脚本。",
        "零网络基线唯一经评审的例外是 modules/updater.py：仅当用户主动执行 --check-update / --update / --rollback-update 或点击看板「一键更新」时，才访问固定 HTTPS 白名单主机，校验和验证通过后才写文件，无遥测、无凭据。",
        "工作区扫描有文件数/字节上限，跳过二进制、压缩包与加密文件；未命中不等于不存在泄露。",
        "所有命中只保留类型、文件、行号与掩码占位（••••[长度]），不保留原始敏感值。",
        "合规条目为工程建议对照，具体适用与留存期限请以法务/合规部门意见为准。",
    ],
    "en": [
        "This audit is a local static and text-scan checklist: not a penetration test, not legal advice and not a certified compliance assessment.",
        "Source scanning covers bundled runtime scripts (modules/mcp/skills) only, not the interpreter, OS, or user-installed scripts.",
        "The only reviewed exception to the zero-network baseline is modules/updater.py: it reaches fixed HTTPS allowlisted hosts only when the user explicitly runs --check-update / --update / --rollback-update or clicks the board's one-click update button, verifies checksums before writing any file, and has no telemetry or credentials.",
        "Workspace scanning is bounded by file count and bytes and skips binaries, archives and encrypted files; no hit does not prove absence of a leak.",
        "Every hit keeps only type, file, line and a masked placeholder (••••[length]); raw sensitive values are never retained.",
        "Compliance references are engineering suggestions; applicability and retention periods must be confirmed by legal/compliance owners.",
    ],
}

RUN_MARKERS = set()  # prevents scanning the same tree twice in one process


def _now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _mask(value, kind="token"):
    if kind == "block":
        return "••••[PRIVATE KEY]"
    if kind == "assignment":
        return "••••[" + str(len(value)) + "]"
    return "••••[" + str(len(value)) + "]"


def _iter_source_files(root):
    for sub in SOURCE_DIRS:
        base = os.path.join(root, sub)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, names in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
            for name in sorted(names):
                if name.endswith(".py"):
                    yield os.path.join(dirpath, name)


def _call_name(node):
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def scan_source(root=None):
    """AST-based baseline check of bundled runtime scripts."""
    root = os.path.abspath(root or ROOT)
    findings = []
    files = 0
    subprocess_files = []
    credential_literals = 0
    reviewed_net = 0
    for path in _iter_source_files(root):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        files += 1
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            tree = ast.parse(text, filename=rel)
        except (OSError, SyntaxError, ValueError) as exc:
            findings.append({"kind": "parse_error", "severity": "low", "file": rel,
                             "line": 0, "detail": type(exc).__name__})
            continue
        lines = text.splitlines()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = (alias.name or "").split(".")[0]
                    if top in NETWORK_MODULES:
                        if rel in NETWORK_ALLOW:
                            reviewed_net += 1
                        else:
                            findings.append({"kind": "network_import", "severity": "high",
                                             "file": rel, "line": getattr(node, "lineno", 0),
                                             "detail": alias.name})
            elif isinstance(node, ast.ImportFrom):
                top = (node.module or "").split(".")[0]
                if top in NETWORK_MODULES:
                    if rel in NETWORK_ALLOW:
                        reviewed_net += 1
                    else:
                        findings.append({"kind": "network_import", "severity": "high",
                                         "file": rel, "line": getattr(node, "lineno", 0),
                                         "detail": node.module or ""})
            elif isinstance(node, ast.Call):
                name = _call_name(node)
                if isinstance(node.func, ast.Name) and name in DYNAMIC_NAMES:
                    findings.append({"kind": "dynamic_code", "severity": "high",
                                     "file": rel, "line": getattr(node, "lineno", 0),
                                     "detail": name})
                elif isinstance(node.func, ast.Attribute) and name in ("system", "popen"):
                    findings.append({"kind": "dynamic_code", "severity": "high",
                                     "file": rel, "line": getattr(node, "lineno", 0),
                                     "detail": name})
        if re.search(r"^\s*(import|from)\s+subprocess\b", text, re.M):
            subprocess_files.append(rel)
            if rel not in SUBPROCESS_ALLOW:
                findings.append({"kind": "subprocess_use", "severity": "medium",
                                 "file": rel, "line": 1, "detail": "subprocess"})
        # hard-coded credential literals in source (masked, never echoed)
        for i, line in enumerate(lines, 1):
            if line.lstrip().startswith("#"):
                continue
            for typ, sev, rx, kind in PATTERNS:
                for m in rx.finditer(line):
                    raw = m.group(1) if kind == "assignment" else m.group(0)
                    if kind == "assignment" and PLACEHOLDER.match(raw or ""):
                        continue
                    if typ == "email":
                        continue
                    credential_literals += 1
                    findings.append({"kind": "secret_literal", "severity": sev,
                                     "file": rel, "line": i,
                                     "detail": typ + " " + _mask(raw or "", kind)})
                    break
        # sensitive filenames inside the package
    for dirpath, dirnames, names in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for name in sorted(names):
            rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
            if rel.split("/")[0] in ("tests", "profiles"):
                continue
            if SENSITIVE_NAME.search("/" + rel):
                findings.append({"kind": "sensitive_file", "severity": "high",
                                 "file": rel, "line": 0, "detail": name})
    net_n = sum(1 for f in findings if f["kind"] == "network_import")
    dyn_n = sum(1 for f in findings if f["kind"] == "dynamic_code")
    sub_bad = sum(1 for f in findings if f["kind"] == "subprocess_use")
    return {
        "schema": SOURCE_SCHEMA, "root": root, "filesScanned": files,
        "networkImports": net_n, "dynamicCalls": dyn_n,
        "reviewedNetworkImports": reviewed_net,
        "networkAllowlist": sorted(NETWORK_ALLOW),
        "networkAllowReasons": dict(NETWORK_ALLOW),
        "subprocessFiles": sorted(subprocess_files),
        "subprocessAllowlist": sorted(SUBPROCESS_ALLOW),
        "subprocessAllowReasons": dict(SUBPROCESS_ALLOW),
        "subprocessOutsideAllowlist": sub_bad,
        "secretLiterals": credential_literals,
        "sensitiveFiles": sum(1 for f in findings if f["kind"] == "sensitive_file"),
        "findings": findings,
        "ok": not any(f["severity"] in ("high", "medium") for f in findings),
    }


def _iter_workspace_files(base, max_files):
    out = []
    skipped = 0
    for dirpath, dirnames, names in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for name in sorted(names):
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, base).replace(os.sep, "/")
            ext = os.path.splitext(name)[1].lower()
            if name.lower() == ".env" or name.lower().startswith(".env."):
                ext = ".env"
            if ext not in TEXT_EXTS:
                skipped += 1
                continue
            if len(out) >= max_files:
                skipped += 1
                continue
            out.append((path, rel))
    return out, skipped


def scan_workspace(base, max_files=400, max_bytes=200_000):
    """Scan text files in a workspace for secrets and personal data (masked)."""
    base = os.path.abspath(base)
    findings = []
    files, skipped = _iter_workspace_files(base, max_files)
    scanned = 0
    bytes_read = 0
    for path, rel in files:
        try:
            size = os.path.getsize(path)
            if size > max_bytes:
                skipped += 1
                continue
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            skipped += 1
            continue
        scanned += 1
        bytes_read += size
        if SENSITIVE_NAME.search("/" + rel):
            findings.append({"type": "sensitive_file", "severity": "high",
                             "file": rel, "line": 0, "masked": os.path.basename(rel)})
        per_type = {}
        for i, line in enumerate(text.splitlines(), 1):
            if len(line) > 4000:
                line = line[:4000]
            for typ, sev, rx, kind in PATTERNS:
                if per_type.get(typ, 0) >= 3:
                    continue
                for m in rx.finditer(line):
                    raw = m.group(1) if kind == "assignment" else m.group(0)
                    if kind == "assignment" and PLACEHOLDER.match(raw or ""):
                        continue
                    per_type[typ] = per_type.get(typ, 0) + 1
                    findings.append({"type": typ, "severity": sev, "file": rel,
                                     "line": i, "masked": _mask(raw or "", kind)})
                    if per_type[typ] >= 3:
                        break
    # de-duplicate and order by severity then file/line
    seen = set()
    uniq = []
    for f in findings:
        key = (f["file"], f["line"], f["type"], f["masked"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(f)
    uniq.sort(key=lambda f: (SEV_ORDER.get(f["severity"], 9), f["file"], f["line"], f["type"]))
    by_sev = {"high": 0, "medium": 0, "low": 0}
    by_type = {}
    for f in uniq:
        by_sev[f["severity"]] = by_sev.get(f["severity"], 0) + 1
        by_type[f["type"]] = by_type.get(f["type"], 0) + 1
    risk = "high" if by_sev["high"] else ("medium" if by_sev["medium"] else "low")
    return {
        "base": base, "filesScanned": scanned, "filesSkipped": skipped,
        "bytesScanned": bytes_read, "findings": uniq, "findingCount": len(uniq),
        "bySeverity": by_sev, "byType": by_type, "riskLevel": risk,
    }


def audit(workspace=None, plugin_root=None, max_files=400, max_bytes=200_000):
    """Run the source baseline and (when given) a workspace data scan."""
    src = scan_source(plugin_root)
    out = {"schema": SCHEMA, "generatedAt": _now(), "source": src,
           "workspace": None, "riskLevel": "low",
           "recommendations": [
               {"id": rid, "title": tzh, "titleEn": ten, "advice": azh,
                "adviceEn": aen, "basis": basis}
               for rid, tzh, ten, azh, aen, basis in RECOMMENDATIONS
           ],
           "engine": {"tool": "netsec_guard.py", "network": False, "stdlibOnly": True},
           "boundaries": BOUNDARIES}
    if workspace is not None:
        ws = scan_workspace(workspace, max_files=max_files, max_bytes=max_bytes)
        out["workspace"] = ws
    levels = [src["ok"] and "low" or "high"]
    if out["workspace"]:
        levels.append(out["workspace"]["riskLevel"])
    for lv in levels:
        if lv == "high":
            out["riskLevel"] = "high"
            break
        if lv == "medium":
            out["riskLevel"] = "medium"
    return out


def _label(typ, zh):
    pair = FINDING_LABELS.get(typ, (typ, typ))
    return pair[0] if zh else pair[1]


def render_markdown(result, zh=True):
    src = result["source"]
    ws = result.get("workspace")
    L = []
    L.append("# 网络与数据安全体检报告" if zh else "# Network & Data Security Audit")
    L.append("")
    L.append(("- 生成时间：" if zh else "- Generated: ") + result.get("generatedAt", ""))
    L.append(("- 风险等级：**" if zh else "- Risk level: **") + result.get("riskLevel", "low").upper() +
             ("**" if zh else "**"))
    L.append(("- 体检口径：" if zh else "- Scope: ") + result.get("schema", SCHEMA))
    L.append("")
    L.append("## 一、源码安全基线" if zh else "## 1. Source Baseline")
    L.append("")
    L.append("| " + ("检查项" if zh else "Check") + " | " + ("结果" if zh else "Result") + " |")
    L.append("|---|---|")
    rows = [
        (("已扫描运行时脚本" if zh else "Runtime scripts scanned"), str(src["filesScanned"])),
        (("网络客户端导入" if zh else "Network client imports"), str(src["networkImports"])),
        (("经评审联网例外（仅用户主动更新）" if zh else "Reviewed network exception (explicit update only)"),
         (", ".join(src.get("networkAllowlist") or []) or ("无" if zh else "none"))),
        (("动态代码执行" if zh else "Dynamic code execution"), str(src["dynamicCalls"])),
        (("subprocess 文件（白名单）" if zh else "subprocess files (allowlisted)"),
         ", ".join(src["subprocessFiles"]) or ("无" if zh else "none")),
        (("白名单外 subprocess" if zh else "subprocess outside allowlist"), str(src["subprocessOutsideAllowlist"])),
        (("源码硬编码凭据字面量" if zh else "Hard-coded credential literals"), str(src["secretLiterals"])),
        (("包内敏感文件名" if zh else "Sensitive filenames in package"), str(src["sensitiveFiles"])),
    ]
    for k, v in rows:
        L.append(f"| {k} | {v} |")
    if src["findings"]:
        L.append("")
        L.append("| " + ("类型" if zh else "Type") + " | " + ("级别" if zh else "Severity") + " | "
                 + ("文件" if zh else "File") + " | " + ("行" if zh else "Line") + " | "
                 + ("说明" if zh else "Detail") + " |")
        L.append("|---|---|---|---|---|")
        for f in src["findings"][:40]:
            L.append(f"| {_label(f['kind'], zh)} | {f['severity']} | `{f['file']}` | {f['line']} | {f['detail']} |")
    L.append("")
    if ws:
        L.append("## 二、工作区数据面扫描" if zh else "## 2. Workspace Data Scan")
        L.append("")
        L.append(("- 扫描文件：" if zh else "- Files scanned: ") + f"{ws['filesScanned']}" +
                 (("（跳过 " if zh else " (skipped ") + f"{ws['filesSkipped']}" + ("）" if zh else ")")))
        L.append(("- 扫描字节：" if zh else "- Bytes scanned: ") + f"{ws['bytesScanned']}")
        sev = ws["bySeverity"]
        L.append(("- 命中：" if zh else "- Findings: ") +
                 f"{ws['findingCount']}（high {sev.get('high', 0)} / medium {sev.get('medium', 0)} / low {sev.get('low', 0)}）"
                 if zh else
                 f"{ws['findingCount']} (high {sev.get('high', 0)} / medium {sev.get('medium', 0)} / low {sev.get('low', 0)})")
        L.append("")
        if ws["findings"]:
            L.append("| " + ("类型" if zh else "Type") + " | " + ("级别" if zh else "Severity") + " | "
                     + ("文件" if zh else "File") + " | " + ("行" if zh else "Line") + " | "
                     + ("掩码预览" if zh else "Masked preview") + " |")
            L.append("|---|---|---|---|---|")
            for f in ws["findings"][:60]:
                L.append(f"| {_label(f['type'], zh)} | {f['severity']} | `{f['file']}` | {f['line']} | {f['masked']} |")
            if ws["findingCount"] > 60:
                L.append("")
                L.append(("仅显示前 60 条；完整列表见 JSON 输出。" if zh else "First 60 shown; see JSON output for the full list."))
        else:
            L.append(("未发现私钥、云令牌、口令赋值、身份证号、银行卡号、手机号或邮箱。" if zh else
                      "No private key, cloud token, password assignment, ID number, bank card, mobile number or e-mail found."))
        L.append("")
    L.append("## 三、安全建议" if zh else "## 3. Recommendations")
    L.append("")
    for r in result["recommendations"]:
        title = r["title"] if zh else r["titleEn"]
        advice = r["advice"] if zh else r["adviceEn"]
        L.append(f"- **{title}**：{advice}（{r['basis']}）" if zh else
                 f"- **{title}**: {advice} ({r['basis']})")
    L.append("")
    L.append("## 四、边界声明" if zh else "## 4. Boundaries")
    L.append("")
    for b in (result.get("boundaries", {}).get("zh" if zh else "en") or []):
        L.append("- " + b)
    L.append("")
    return "\n".join(L)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline network-security & data-leak posture guard")
    parser.add_argument("workspace", nargs="?", default=None, help="Workspace directory to scan")
    parser.add_argument("--plugin", default=ROOT, help="Plugin root for the source baseline")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of Markdown")
    parser.add_argument("--locale", choices=("zh", "en"), default="zh")
    parser.add_argument("--report", default=None, help="Write Markdown report to this workspace-relative file")
    parser.add_argument("--max-files", type=int, default=400)
    parser.add_argument("--max-bytes", type=int, default=200000)
    parser.add_argument("--strict", action="store_true", help="Exit 1 on medium findings too")
    a = parser.parse_args(argv)
    if a.max_files < 1 or a.max_bytes < 1024:
        print("ERROR: --max-files must be >= 1 and --max-bytes >= 1024", file=sys.stderr)
        return 2
    ws = None
    if a.workspace:
        ws = os.path.abspath(a.workspace)
        if not os.path.isdir(ws):
            print("ERROR: workspace does not exist: " + ws, file=sys.stderr)
            return 2
    result = audit(ws, a.plugin, max_files=a.max_files, max_bytes=a.max_bytes)
    md = render_markdown(result, zh=a.locale == "zh")
    if a.report:
        if not ws:
            print("ERROR: --report needs a workspace", file=sys.stderr)
            return 2
        rel = a.report.replace("\\", "/")
        if os.path.isabs(rel) or rel.startswith("../") or "/../" in rel or rel in ("..", "."):
            print("ERROR: --report must be a workspace-relative file", file=sys.stderr)
            return 2
        target = os.path.abspath(os.path.join(ws, rel))
        if not target.startswith(ws + os.sep):
            print("ERROR: --report escapes the workspace", file=sys.stderr)
            return 2
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(md)
        result["reportFile"] = rel
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(md)
    risk = result["riskLevel"]
    if risk == "high" or (a.strict and risk == "medium"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
