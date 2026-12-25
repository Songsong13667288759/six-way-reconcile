#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xlsx_lite — dependency-free .xlsx reader (Python standard library only).

Reads the first worksheet of an Office Open XML workbook (`xl/workbook.xml`
sheet order + relationship target, falling back to ``xl/worksheets/sheet1.xml``
and then to the first sorted worksheet XML). Cell types handled: shared
strings (``t="s"``), inline strings (``t="inlineStr"``), formula string results
(``t="str"``), booleans (``t="b"``), errors (``t="e"``) and numbers (raw text,
with integral floats rendered without a trailing ``.0``).

Boundaries (stated, not hidden):
  * first worksheet only; other sheets are ignored;
  * cached cell values only — formulas are never evaluated;
  * no date serial conversion, no merged-cell filling, no style handling;
  * a malformed zip/XML raises XlsxError instead of guessing.

Usage:
    python3 xlsx_lite.py <file.xlsx> [--json]

Exit codes: 0 ok; 1 unreadable workbook; 2 bad usage.
"""
import argparse
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PKG_REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
CELL_REF = re.compile(r"^([A-Z]+)")


class XlsxError(ValueError):
    """Raised when a workbook cannot be read with the standard library."""


def _col_index(ref):
    m = CELL_REF.match(str(ref or "").upper())
    if not m:
        return None
    n = 0
    for ch in m.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _shared_strings(z):
    name = "xl/sharedStrings.xml"
    if name not in z.namelist():
        return []
    try:
        root = ET.fromstring(z.read(name))
    except ET.ParseError as exc:
        raise XlsxError("invalid sharedStrings.xml: %s" % exc)
    out = []
    for si in root.findall(NS + "si"):
        out.append("".join(t.text or "" for t in si.iter(NS + "t")))
    return out


def _first_sheet(z):
    names = z.namelist()
    try:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        sheets = wb.find(NS + "sheets")
        first = sheets.find(NS + "sheet") if sheets is not None else None
        rid = first.get(REL_NS + "id") if first is not None else None
        if rid and "xl/_rels/workbook.xml.rels" in names:
            rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            for rel in rels:
                if rel.get("Id") != rid:
                    continue
                target = (rel.get("Target") or "").replace("\\", "/")
                if target.startswith("/"):
                    target = target.lstrip("/")
                elif not target.startswith("xl/"):
                    target = "xl/" + target.lstrip("./")
                target = os.path.normpath(target).replace("\\", "/")
                if target in names:
                    return target
    except (KeyError, ET.ParseError):
        pass
    if "xl/worksheets/sheet1.xml" in names:
        return "xl/worksheets/sheet1.xml"
    sheets = sorted(n for n in names if n.startswith("xl/worksheets/") and n.endswith(".xml"))
    if not sheets:
        raise XlsxError("no worksheet found in workbook")
    return sheets[0]


def _cell_value(cell, shared):
    ctype = cell.get("t")
    if ctype == "inlineStr":
        return "".join(t.text or "" for t in cell.iter(NS + "t"))
    node = cell.find(NS + "v")
    if node is None:
        return ""
    text = node.text or ""
    if ctype == "s":
        try:
            idx = int(text.strip())
        except ValueError:
            return ""
        return shared[idx] if 0 <= idx < len(shared) else ""
    if ctype == "b":
        return "TRUE" if text.strip() == "1" else "FALSE"
    if ctype in ("str", "e"):
        return text
    try:
        val = float(text)
    except ValueError:
        return text
    if val.is_integer() and abs(val) < 1e15:
        return str(int(val))
    return text


def read_sheet(path):
    """Return the first worksheet as a list of rows (each a list of strings)."""
    if not os.path.isfile(path):
        raise XlsxError("file not found: %s" % path)
    if not zipfile.is_zipfile(path):
        raise XlsxError("not a zip container (xlsx): %s" % os.path.basename(path))
    try:
        with zipfile.ZipFile(path) as z:
            shared = _shared_strings(z)
            sheet = _first_sheet(z)
            root = ET.fromstring(z.read(sheet))
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise XlsxError("unreadable workbook: %s" % exc)
    data = root.find(NS + "sheetData")
    if data is None:
        return []
    rows = []
    for row in data.findall(NS + "row"):
        cells, max_col = {}, -1
        for cell in row.findall(NS + "c"):
            ci = _col_index(cell.get("r"))
            if ci is None:
                ci = max_col + 1
            cells[ci] = _cell_value(cell, shared)
            max_col = max(max_col, ci)
        rows.append([cells.get(i, "") for i in range(max_col + 1)])
    return rows


def read_table(path):
    """Return (header, rows) where rows are dicts keyed by header names."""
    rows = read_sheet(path)
    if not rows:
        return [], []
    header = [str(h).strip() for h in rows[0]]
    out = []
    for r in rows[1:]:
        if not any(str(x).strip() for x in r):
            continue
        out.append({header[i]: (r[i] if i < len(r) else "") for i in range(len(header))})
    return header, out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dependency-free .xlsx reader (first worksheet only)")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        header, rows = read_table(args.file)
    except XlsxError as exc:
        print("XLSX ERROR: %s" % exc, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps({"schema": "allways-xlsx-table/1", "header": header, "rows": rows,
                          "rowCount": len(rows),
                          "note": "first worksheet, cached values only; formulas not evaluated"},
                         ensure_ascii=False, indent=2))
    else:
        print("XLSX %s: %d column(s), %d row(s)" % (os.path.basename(args.file), len(header), len(rows)))
        for name in header:
            print("  -", name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
