#!/usr/bin/env python3
"""Check the XML instances in examples/ against c3l.sch with lxml's ISO Schematron.

A file named valid-*.xml has to pass and a file named invalid-*.xml has to fail.
Needs lxml (pip install lxml). Run from any directory:

    python lang/schematron/validate.py
"""

import sys
from pathlib import Path

from lxml import etree, isoschematron

HERE = Path(__file__).resolve().parent


def main() -> int:
    schematron = isoschematron.Schematron(
        etree.parse(str(HERE / "c3l.sch")), store_report=True, error_finder=isoschematron.Schematron.ASSERTS_ONLY
    )
    problems = 0
    files = sorted((HERE / "examples").glob("*.xml"))
    if not files:
        print("no examples found")
        return 1
    for path in files:
        accepted = schematron.validate(etree.parse(str(path)))
        expected = path.name.startswith("valid-")
        status = "ok" if accepted == expected else "WRONG"
        if accepted != expected:
            problems += 1
        reason = ""
        if not accepted:
            texts = schematron.validation_report.xpath(
                "//svrl:failed-assert/svrl:text", namespaces={"svrl": "http://purl.oclc.org/dsdl/svrl"}
            )
            reason = " (" + "; ".join(" ".join(t.text.split()) for t in texts) + ")" if texts else ""
        print(f"{status} {path.name}: {'accepted' if accepted else 'rejected'}{reason}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
