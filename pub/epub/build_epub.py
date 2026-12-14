#!/usr/bin/env python3
"""Assemble the C3L EPUB 3 from the XHTML content documents in content/.

    python3 pub/epub/build_epub.py OUTPUT.epub

Uses only the standard library. The package document (content.opf) is generated
here from the files in content/. EPUB 3 requires a modification time in the
package document; it is taken from SOURCE_DATE_EPOCH when that is set and from
the clock otherwise, so no date is stored in the repository.
"""
import datetime
import os
import re
import sys
import uuid
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
CONTENT = HERE / "content"
TITLE = "C3L: The 350-Star Rating System"
CREATOR = "WPTK"
LANGUAGE = "en"
RIGHTS = "MIT License"
# A name-based UUID, so the identifier is stable across builds.
IDENTIFIER = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/WPTK/C3L/pub/epub"))
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)

CONTAINER = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""


def modified():
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        now = datetime.datetime.fromtimestamp(int(epoch), datetime.timezone.utc)
    else:
        now = datetime.datetime.now(datetime.timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%SZ")


def package(files):
    manifest = []
    spine = []
    for name in files:
        ident = re.sub(r"[^A-Za-z0-9]", "-", name.rsplit(".", 1)[0])
        ident = "i-" + ident
        props = ' properties="nav"' if name == "nav.xhtml" else ""
        manifest.append(
            '    <item id="%s" href="%s" media-type="application/xhtml+xml"%s/>' % (ident, name, props)
        )
        if name != "nav.xhtml":
            spine.append('    <itemref idref="%s"/>' % ident)
    return """<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id" xml:lang="%s">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="pub-id">%s</dc:identifier>
    <dc:title>%s</dc:title>
    <dc:creator>%s</dc:creator>
    <dc:language>%s</dc:language>
    <dc:rights>%s</dc:rights>
    <meta property="dcterms:modified">%s</meta>
  </metadata>
  <manifest>
%s
  </manifest>
  <spine>
%s
  </spine>
</package>
""" % (LANGUAGE, IDENTIFIER, escape(TITLE), escape(CREATOR), LANGUAGE, escape(RIGHTS), modified(),
       "\n".join(manifest), "\n".join(spine))


def add(zf, name, data, compress=True):
    info = zipfile.ZipInfo(name, FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED
    info.external_attr = 0o644 << 16
    zf.writestr(info, data)


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    out = Path(argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    names = sorted(p.name for p in CONTENT.glob("*.xhtml"))
    if "nav.xhtml" not in names:
        print("content/nav.xhtml is missing", file=sys.stderr)
        return 1
    # nav.xhtml sorts after the numbered files; the spine skips it anyway.
    with zipfile.ZipFile(out, "w") as zf:
        add(zf, "mimetype", "application/epub+zip", compress=False)
        add(zf, "META-INF/container.xml", CONTAINER)
        add(zf, "OEBPS/content.opf", package(names))
        for name in names:
            add(zf, "OEBPS/" + name, (CONTENT / name).read_bytes())
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
