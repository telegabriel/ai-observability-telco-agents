#!/usr/bin/env python3
"""Build script shared by Gabriel Alcedo's telecom analysis projects.

What it does
  1. Data sync: for every data/<name>.csv, replaces the block
        /*DATA <name>*/ ... /*END <name>*/
     in index.html with `const <name>=[...rows];`, one array per CSV row
     (numbers become numbers, empty cells become null). Pages without such
     blocks are left alone.
  2. Embed: writes embed/framer-embed.html, a light-mode copy of index.html
     wrapped so it renders correctly inside a Framer (or any) HTML embed.

Usage
  python3 scripts/build.py          # sync data + write embed
  python3 scripts/build.py --check  # fail if index.html is out of date with data/

Standard library only (Python 3.8+).
"""
import csv, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
EMBED = ROOT / "embed" / "framer-embed.html"

EMBED_CSS = ("html,body{display:block!important;width:100%!important;height:auto!important;"
             "min-height:0!important;overflow:visible!important}"
             ".gx-root{display:block;width:100%}")


def cell(v):
    v = v.strip()
    if v == "":
        return None
    try:
        return int(v) if re.fullmatch(r"-?\d+", v) else float(v)
    except ValueError:
        return v


def sync(html):
    for f in sorted((ROOT / "data").glob("*.csv")):
        name = f.stem
        pat = re.compile(r"/\*DATA %s\*/.*?/\*END %s\*/" % (re.escape(name), re.escape(name)), re.S)
        if not pat.search(html):
            continue
        with f.open(newline="", encoding="utf-8") as fh:
            rows = [[cell(c) for c in r] for r in list(csv.reader(fh))[1:] if any(x.strip() for x in r)]
        js = "/*DATA %s*/const %s=%s;/*END %s*/" % (name, name, json.dumps(rows, ensure_ascii=False), name)
        html = pat.sub(lambda m: js, html)
    return html


def embed(html):
    html = html.replace("color-scheme:light dark;", "color-scheme:light;", 1)
    html = html.replace("</style>", EMBED_CSS + "</style>", 1)
    html = re.sub(r"<body([^>]*)>", r'<body\1><div class="gx-root">', html, count=1)
    return html.replace("</body>", "</div></body>", 1)


def main():
    src = PAGE.read_text(encoding="utf-8")
    out = sync(src)
    if "--check" in sys.argv:
        if out != src:
            sys.exit("index.html is out of date with data/*.csv: run python3 scripts/build.py")
        print("OK: index.html matches data/")
        return
    if out != src:
        PAGE.write_text(out, encoding="utf-8")
        print("Updated data blocks in index.html")
    EMBED.parent.mkdir(exist_ok=True)
    EMBED.write_text(embed(out), encoding="utf-8")
    print("Wrote", EMBED.relative_to(ROOT), f"({len(EMBED.read_text(encoding='utf-8')):,} chars)")


if __name__ == "__main__":
    main()
