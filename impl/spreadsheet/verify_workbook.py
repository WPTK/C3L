#!/usr/bin/env python3
"""Recalculate the C3L workbook in headless LibreOffice and compare it with the vectors.

Usage:
    python impl/spreadsheet/verify_workbook.py

Builds the workbook with build_workbook.py, has LibreOffice Calc load it (which
calculates every formula) and save it as .xlsx, reads the calculated values with
the standard library, and compares each computed column with the expected result
taken from vectors/c3l-vectors.json. Prints the number of vectors replayed and
failed; exit status 1 on any mismatch. The soffice command is taken from the
environment variable SOFFICE, then from the PATH, then from the usual Windows path.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def load_builder():
    spec = importlib.util.spec_from_file_location("build_workbook", HERE / "build_workbook.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def find_soffice() -> str:
    candidates = [os.environ.get("SOFFICE"), shutil.which("soffice"), shutil.which("libreoffice")]
    candidates.append(r"C:\Program Files\LibreOffice\program\soffice.exe")
    for c in candidates:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    raise SystemExit("soffice not found; set SOFFICE")


def col_index(ref: str) -> int:
    n = 0
    for ch in ref:
        if not ch.isalpha():
            break
        n = n * 26 + ord(ch) - 64
    return n


def read_workbook(path: Path) -> dict[str, list[list[str]]]:
    """Sheet name -> rows of cell values as strings ('' for an empty cell)."""
    with zipfile.ZipFile(path) as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        targets = {r.get("Id"): r.get("Target") for r in rels}
        sheets: dict[str, list[list[str]]] = {}
        rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        for sheet in wb.find("m:sheets", NS):
            target = targets[sheet.get(rid)].lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            root = ET.fromstring(zf.read(target))
            rows: list[list[str]] = []
            for row in root.iter(f"{{{NS['m']}}}row"):
                r = int(row.get("r"))
                while len(rows) < r:
                    rows.append([])
                cells = rows[r - 1]
                for c in row.findall("m:c", NS):
                    idx = col_index(c.get("r"))
                    while len(cells) < idx:
                        cells.append("")
                    v = c.find("m:v", NS)
                    t = c.get("t")
                    if t == "s" and v is not None:
                        cells[idx - 1] = shared[int(v.text)]
                    elif t == "inlineStr":
                        cells[idx - 1] = "".join(x.text or "" for x in c.iter(f"{{{NS['m']}}}t"))
                    elif v is not None and v.text is not None:
                        text = v.text
                        if t in (None, "n"):
                            f = float(text)
                            text = str(int(f)) if f == int(f) else text
                        cells[idx - 1] = text
            sheets[sheet.get("name")] = rows
    return sheets


def expected_columns(data: dict) -> dict[str, list[tuple[int, list[str]]]]:
    """Sheet name -> list of (first column index, expected strings) per row."""
    out: dict[str, list] = {}
    out["validate"] = [(3, [str(1 if c["valid"] else 0)]) for c in data["validate"]]
    out["band"] = [(2, [c["band"]]) for c in data["band"]]
    out["parse"] = [(6, ["ERR" if c.get("error") else str(c["score"])]) for c in data["parse"]]
    out["serialize"] = [(3, ["ERR" if c.get("error") else c["text"]]) for c in data["serialize"]]
    out["aggregate"] = [(5, ["ERR" if c.get("error") else str(c["score"])]) for c in data["aggregate"]]
    out["from_scale"] = [(None, ["ERR" if c.get("error") else str(c["score"])]) for c in data["from_scale"]]
    out["rounded"] = [
        (5, [c["half_stars"], c["quarter_stars"], c["ten_point"], c["hundred_point"]])
        for c in data["rounded"]
    ]
    return out


def main() -> int:
    builder = load_builder()
    data = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_bytes().decode("utf-8"))
    soffice = find_soffice()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        source = tmp_path / "c3l.xlsx"
        source.write_bytes(builder.build())
        out_dir = tmp_path / "out"
        out_dir.mkdir()
        profile = (tmp_path / "profile").as_uri()
        cmd = [
            soffice, f"-env:UserInstallation={profile}", "--headless", "--norestore",
            "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", str(out_dir), str(source),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        calculated = out_dir / "c3l.xlsx"
        if result.returncode != 0 or not calculated.exists():
            print(result.stdout, result.stderr, file=sys.stderr)
            print("LibreOffice did not produce the recalculated workbook", file=sys.stderr)
            return 2
        sheets = read_workbook(calculated)

    total = failed = 0
    names = builder.build_sheets(data)
    from_scale_result_col = None
    for sh in names:
        if sh.name == "from_scale":
            from_scale_result_col = len(sh.rows[0]) - 2  # 0-based index of "result"
    for name, rows in expected_columns(data).items():
        got_rows = sheets[name][1:]
        if len(got_rows) != len(rows):
            print(f"FAIL {name}: {len(got_rows)} rows, expected {len(rows)}")
            failed += len(rows)
            total += len(rows)
            continue
        for k, (first, want) in enumerate(rows):
            row = got_rows[k]
            start = from_scale_result_col if first is None else first
            got = [(row[start + j] if start + j < len(row) else "") for j in range(len(want))]
            total += len(want)
            if got != want:
                failed += sum(1 for g, w in zip(got, want) if g != w)
                print(f"FAIL {name} row {k + 2}: got {got}, want {want}")
    summary = sheets["Summary"]
    last = summary[-1]
    if last[:1] != ["total"] or int(float(last[2])) != int(float(last[1])):
        failed += 1
        print(f"FAIL Summary: {last}")
    print(f"c3l spreadsheet: replayed {total} vectors, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
