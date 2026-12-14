#!/usr/bin/env python3
"""Build impl/spreadsheet/c3l.xlsx, a workbook of C3L formulas and the test vectors.

Usage:
    python impl/spreadsheet/build_workbook.py [output.xlsx]

Standard library only. The output is deterministic: the same vectors give the
same bytes (stored, not compressed, with fixed timestamps). Every sheet holds one
operation: the vector inputs and expected results as values, then the formulas
that compute the result, then a column that is 1 where the computed result equals
the expected one. The `Summary` sheet counts the vectors and the passes. The
workbook has no stored results; a spreadsheet application calculates it on load.
`verify_workbook.py` recalculates it in headless LibreOffice and checks it.

The formulas are documented in FORMULAS.md. They use only functions that exist,
with the same meaning, in Excel and LibreOffice Calc.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent.parent
VECTORS = ROOT / "vectors" / "c3l-vectors.json"
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "c3l.xlsx"

DIGITS = '"0123456789"'

# ---------------------------------------------------------------- formulas


def jscore(cell: str) -> str:
    """Score of the JSON text in `cell`, or 0: a JSON integer from 1 to 350."""
    return (
        f'IF(AND(LEN({cell})>=1,LEN({cell})<=3,'
        f'ISNUMBER(FIND(MID({cell},1,1),"123456789")),'
        f'OR(LEN({cell})<2,ISNUMBER(FIND(MID({cell},2,1),{DIGITS}))),'
        f'OR(LEN({cell})<3,ISNUMBER(FIND(MID({cell},3,1),{DIGITS})))),'
        f'IF(VALUE({cell})<=350,VALUE({cell}),0),0)'
    )


def band(cell: str) -> str:
    return f'CHOOSE(QUOTIENT({cell}+69,70),"Poor","Fair","Average","Good","Excellent")'


def decimal_columns(cell: str, c: dict[str, str]) -> list[tuple[str, str]]:
    """Helper columns that read a decimal string in `cell`.

    `c` maps a helper name to its own cell address. Returns (name, formula)
    pairs in dependency order.
    """
    return [
        ("neg", f'IF(LEFT({cell},1)="-",1,0)'),
        ("u", f'IF({c["neg"]}=1,MID({cell},2,99),{cell})'),
        ("d", f'SUBSTITUTE({c["u"]},".","")'),
        ("dots", f'LEN({c["u"]})-LEN({c["d"]})'),
        (
            "ok",
            f'IF(AND(LEN({c["d"]})>=1,{c["dots"]}<=1,'
            f'OR({c["dots"]}=0,AND(LEFT({c["u"]},1)<>".",RIGHT({c["u"]},1)<>".")),'
            f'SUMPRODUCT(--ISNUMBER(FIND(MID({c["d"]},ROW(INDIRECT("1:"&MAX(1,LEN({c["d"]})))),1),'
            f'{DIGITS})))=LEN({c["d"]})),1,0)',
        ),
        ("places", f'IF({c["dots"]}=1,LEN({c["u"]})-FIND(".",{c["u"]}),0)'),
        ("mant", f'IF({c["ok"]}=1,VALUE({c["d"]}),0)'),
    ]


# ------------------------------------------------------------- xlsx writing


def col(n: int) -> str:
    """Column letters for a 1-based column number."""
    out = ""
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def text_xml(s: str) -> str:
    return escape(s).replace("\r", "&#13;")


class Sheet:
    def __init__(self, name: str):
        self.name = name
        self.rows: list[list[tuple[str, object]]] = []
        # Shared string table, filled in by the workbook; text -> index.
        self.strings: dict[str, int] | None = None

    def add(self, *cells: tuple[str, object]) -> int:
        """Append a row. A cell is ('s', text), ('n', number) or ('f', formula)."""
        self.rows.append(list(cells))
        return len(self.rows)

    def xml(self) -> str:
        out = [
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            "<sheetData>"
        ]
        for r, cells in enumerate(self.rows, start=1):
            out.append(f'<row r="{r}">')
            for c, (kind, value) in enumerate(cells, start=1):
                ref = f"{col(c)}{r}"
                if kind == "s":
                    if value == "":
                        continue
                    index = self.strings[str(value)]
                    out.append(f'<c r="{ref}" t="s"><v>{index}</v></c>')
                elif kind == "n":
                    out.append(f'<c r="{ref}"><v>{value}</v></c>')
                elif kind == "f":
                    out.append(f'<c r="{ref}"><f>{escape(str(value))}</f></c>')
                else:
                    raise ValueError(kind)
            out.append("</row>")
        out.append("</sheetData></worksheet>")
        return "".join(out)


def literal(text: str) -> tuple[str, object]:
    """A cell holding `text`. A control character cannot be stored in a text cell
    and survive every application (LibreOffice drops line feeds from text cells
    when a formula reads them), so such a string is built with CHAR()."""
    if not any(ord(c) < 32 for c in text):
        return ("s", text)
    parts, run = [], ""
    for c in text:
        if ord(c) < 32:
            if run:
                parts.append('"' + run.replace('"', '""') + '"')
                run = ""
            parts.append(f"CHAR({ord(c)})")
        else:
            run += c
    if run:
        parts.append('"' + run.replace('"', '""') + '"')
    return ("f", "&".join(parts))


def jtext(value: object) -> str:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))


def build_sheets(data: dict) -> list[Sheet]:
    sheets: list[Sheet] = []

    # validate: A input, B expected, C score, D result, E ok
    s = Sheet("validate")
    s.add(("s", "input (JSON text)"), ("s", "expected"), ("s", "score or 0"), ("s", "result"), ("s", "ok"))
    for i, case in enumerate(data["validate"], start=2):
        s.add(
            ("s", jtext(case["input"])),
            ("n", 1 if case["valid"] else 0),
            ("f", jscore(f"A{i}")),
            ("f", f"IF(C{i}>0,1,0)"),
            ("f", f"IF(D{i}=B{i},1,0)"),
        )
    sheets.append(s)

    # band: A score, B expected, C result, D ok
    s = Sheet("band")
    s.add(("s", "score"), ("s", "expected"), ("s", "result"), ("s", "ok"))
    for i, case in enumerate(data["band"], start=2):
        s.add(
            ("n", case["score"]),
            ("s", case["band"]),
            ("f", band(f"A{i}")),
            ("f", f"IF(C{i}=B{i},1,0)"),
        )
    sheets.append(s)

    # parse: A input, B expected, C slashes, D ends in /350, E numerator, F score, G result, H ok
    s = Sheet("parse")
    s.add(
        ("s", "input"), ("s", "expected"), ("s", "slashes"), ("s", "ends in /350"),
        ("s", "numerator"), ("s", "score or 0"), ("s", "result"), ("s", "ok"),
    )
    for i, case in enumerate(data["parse"], start=2):
        s.add(
            literal(case["input"]),
            ("s", "ERR" if case.get("error") else str(case["score"])),
            ("f", f'LEN(A{i})-LEN(SUBSTITUTE(A{i},"/",""))'),
            ("f", f'IF(RIGHT(A{i},4)="/350",1,0)'),
            ("f", f'IF(AND(C{i}=1,D{i}=1),LEFT(A{i},LEN(A{i})-4),"")'),
            ("f", jscore(f"E{i}")),
            ("f", f'IF(F{i}>0,F{i}&"","ERR")'),
            ("f", f"IF(G{i}=B{i},1,0)"),
        )
    sheets.append(s)

    # serialize: A input, B expected, C score, D result, E ok
    s = Sheet("serialize")
    s.add(("s", "score (JSON text)"), ("s", "expected"), ("s", "score or 0"), ("s", "result"), ("s", "ok"))
    for i, case in enumerate(data["serialize"], start=2):
        s.add(
            ("s", jtext(case["score"])),
            ("s", "ERR" if case.get("error") else case["text"]),
            ("f", jscore(f"A{i}")),
            ("f", f'IF(C{i}>0,C{i}&"/350","ERR")'),
            ("f", f"IF(D{i}=B{i},1,0)"),
        )
    sheets.append(s)

    # aggregate_items: one row per list element. aggregate: one row per case.
    items = Sheet("aggregate_items")
    items.add(("s", "case"), ("s", "element (JSON text)"), ("s", "score or 0"))
    for case_no, case in enumerate(data["aggregate"], start=1):
        for element in case["scores"]:
            r = len(items.rows) + 1
            items.add(("n", case_no), ("s", jtext(element)), ("f", jscore(f"B{r}")))
    last = max(len(items.rows), 2)
    s = Sheet("aggregate")
    s.add(
        ("s", "case"), ("s", "expected"), ("s", "elements"), ("s", "invalid elements"),
        ("s", "sum"), ("s", "result"), ("s", "ok"),
    )
    rng = lambda c: f"aggregate_items!${c}$2:${c}${last}"  # noqa: E731
    for i, case in enumerate(data["aggregate"], start=2):
        s.add(
            ("n", i - 1),
            ("s", "ERR" if case.get("error") else str(case["score"])),
            ("f", f"COUNTIF({rng('A')},A{i})"),
            ("f", f"COUNTIFS({rng('A')},A{i},{rng('C')},0)"),
            ("f", f"SUMIFS({rng('C')},{rng('A')},A{i})"),
            ("f", f'IF(OR(C{i}=0,D{i}>0),"ERR",QUOTIENT(2*E{i}+C{i},2*C{i})&"")'),
            ("f", f"IF(F{i}=B{i},1,0)"),
        )
    sheets.append(s)
    sheets.append(items)

    # from_scale: A value, B max, C expected, then helpers for each, then result and ok.
    names = ["neg", "u", "d", "dots", "ok", "places", "mant"]
    s = Sheet("from_scale")
    header = [("s", "value"), ("s", "max"), ("s", "expected")]
    header += [("s", f"value {n}") for n in names] + [("s", f"max {n}") for n in names]
    header += [("s", "result"), ("s", "ok")]
    s.add(*header)
    first_v = 4  # column D
    first_m = first_v + len(names)
    for i, case in enumerate(data["from_scale"], start=2):
        vcells = {n: f"{col(first_v + k)}{i}" for k, n in enumerate(names)}
        mcells = {n: f"{col(first_m + k)}{i}" for k, n in enumerate(names)}
        row = [
            ("s", case["value"]),
            ("s", case["max"]),
            ("s", "ERR" if case.get("error") else str(case["score"])),
        ]
        row += [("f", f) for _, f in decimal_columns(f"A{i}", vcells)]
        row += [("f", f) for _, f in decimal_columns(f"B{i}", mcells)]
        sneg, sd, sp, sm, sok = (vcells[k] for k in ("neg", "d", "places", "mant", "ok"))
        mneg, md, mp, mm, mok = (mcells[k] for k in ("neg", "d", "places", "mant", "ok"))
        num = f"{sm}*10^{mp}"
        den = f"{mm}*10^{sp}"
        result = (
            f'IF(OR({sok}=0,{mok}=0),"ERR",'
            f'IF(OR(LEN({sd})>9,LEN({md})>9,{sp}>4,{mp}>4),"RANGE",'
            f'IF(OR({mm}=0,{mneg}=1,AND({sneg}=1,{sm}<>0)),"ERR",'
            f'IF({num}>{den},"ERR",'
            f'MAX(1,QUOTIENT(2*350*{num}+{den},2*{den}))&""))))'
        )
        rc = col(first_m + len(names))
        row.append(("f", result))
        row.append(("f", f"IF({rc}{i}=C{i},1,0)"))
        s.add(*row)
    sheets.append(s)

    # rounded: A score, B..E expected, F..I results, J ok
    s = Sheet("rounded")
    s.add(
        ("s", "score"), ("s", "half_stars"), ("s", "quarter_stars"), ("s", "ten_point"),
        ("s", "hundred_point"), ("s", "half result"), ("s", "quarter result"),
        ("s", "ten result"), ("s", "hundred result"), ("s", "ok"),
    )
    for i, case in enumerate(data["rounded"], start=2):
        k2 = f"QUOTIENT(4*A{i}+70,140)"
        k4 = f"MAX(1,MIN(20,QUOTIENT(8*A{i}+70,140)))"
        k10 = f"QUOTIENT(20*A{i}+35,70)"
        s.add(
            ("n", case["score"]),
            ("s", case["half_stars"]),
            ("s", case["quarter_stars"]),
            ("s", case["ten_point"]),
            ("s", case["hundred_point"]),
            ("f", f'QUOTIENT({k2},2)&"."&MOD({k2},2)*5'),
            ("f", f'QUOTIENT({k4},4)&"."&TEXT(MOD({k4},4)*25,"00")'),
            ("f", f'QUOTIENT({k10},10)&"."&MOD({k10},10)'),
            ("f", f'QUOTIENT(4*A{i}+7,14)&""'),
            ("f", f"IF(AND(F{i}=B{i},G{i}=C{i},H{i}=D{i},I{i}=E{i}),1,0)"),
        )
    sheets.append(s)

    # Summary first.
    ok_col = {
        "validate": "E", "band": "D", "parse": "H", "serialize": "E", "aggregate": "G",
        "from_scale": col(first_m + len(names) + 1), "rounded": "J",
    }
    summary = Sheet("Summary")
    summary.add(("s", "operation"), ("s", "vectors"), ("s", "passed"))
    by_name = {sh.name: sh for sh in sheets}
    for name, c in ok_col.items():
        n = len(by_name[name].rows) - 1
        summary.add(
            ("s", name),
            ("f", f"COUNTA({name}!{c}2:{c}{n + 1})"),
            ("f", f"SUM({name}!{c}2:{c}{n + 1})"),
        )
    last_row = len(summary.rows)
    summary.add(
        ("s", "total"),
        ("f", f"SUM(B2:B{last_row})"),
        ("f", f"SUM(C2:C{last_row})"),
    )
    return [summary] + sheets


def package(sheets: list[Sheet]) -> bytes:
    import io

    def part(zf: zipfile.ZipFile, name: str, text: str) -> None:
        info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_STORED
        info.external_attr = 0o644 << 16
        zf.writestr(info, text.encode("utf-8"))

    ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        + "".join(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        + "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{ns}/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{ns}">'
        "<sheets>"
        + "".join(
            f'<sheet name="{sh.name}" sheetId="{i}" r:id="rId{i}"/>'
            for i, sh in enumerate(sheets, start=1)
        )
        + '</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>'
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(
            f'<Relationship Id="rId{i}" Type="{ns}/worksheet" Target="worksheets/sheet{i}.xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        + f'<Relationship Id="rId{len(sheets) + 1}" Type="{ns}/styles" Target="styles.xml"/>'
        + f'<Relationship Id="rId{len(sheets) + 2}" Type="{ns}/sharedStrings" Target="sharedStrings.xml"/>'
        "</Relationships>"
    )
    styles = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="2"><fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
        "</styleSheet>"
    )

    # One shared string table for the workbook, in first-use order. Spreadsheet
    # applications keep line feeds in a shared string but may drop them in an
    # inline one.
    table: dict[str, int] = {}
    for sh in sheets:
        for cells in sh.rows:
            for kind, value in cells:
                if kind == "s" and value != "":
                    table.setdefault(str(value), len(table))
        sh.strings = table
    shared = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(table)}" uniqueCount="{len(table)}">'
        + "".join(
            f'<si><t xml:space="preserve">{text_xml(text)}</t></si>' for text in table
        )
        + "</sst>"
    )

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        part(zf, "[Content_Types].xml", content_types)
        part(zf, "_rels/.rels", root_rels)
        part(zf, "xl/workbook.xml", workbook)
        part(zf, "xl/_rels/workbook.xml.rels", workbook_rels)
        part(zf, "xl/styles.xml", styles)
        part(zf, "xl/sharedStrings.xml", shared)
        for i, sh in enumerate(sheets, start=1):
            part(zf, f"xl/worksheets/sheet{i}.xml", sh.xml())
    return buffer.getvalue()


def build(vectors_path: Path = VECTORS) -> bytes:
    data = json.loads(vectors_path.read_bytes().decode("utf-8"))
    return package(build_sheets(data))


def main(argv: list[str]) -> int:
    out = Path(argv[0]) if argv else DEFAULT_OUTPUT
    out.write_bytes(build())
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
