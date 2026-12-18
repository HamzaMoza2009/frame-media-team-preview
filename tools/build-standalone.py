#!/usr/bin/env python3
"""Build a single-file version of Media Hub (standalone.html).

Inlines both stylesheets, the three scripts, the fonts and the images as data URIs,
so the prototype can be opened straight from disk or dropped into any host as one file.
The folder build (index.html + css/ + js/ + assets/) stays the canonical version.

Usage: python3 tools/build-standalone.py
"""
import base64
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "standalone.html"


def data_uri(path: pathlib.Path) -> str:
    mime = {
        ".woff2": "font/woff2",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".svg": "image/svg+xml",
    }.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def css_with_assets(css: str) -> str:
    def repl(match):
        rel = match.group(1)
        target = (ROOT / "assets" / "fonts" / rel.split("/")[-1]).resolve()
        return f"url('{data_uri(target)}')" if target.exists() else match.group(0)

    return re.sub(r"url\('([^']*fonts/[^']+)'\)", repl, css)


def main() -> None:
    html = (ROOT / "index.html").read_text()

    for href in re.findall(r'<link rel="stylesheet" href="([^"]+)" />', html):
        css = css_with_assets((ROOT / href).read_text())
        html = html.replace(
            f'<link rel="stylesheet" href="{href}" />', f"<style>\n{css}\n</style>"
        )

    for src in re.findall(r'<script src="([^"]+)"></script>', html):
        js = (ROOT / src).read_text()
        # image references inside the scripts become data URIs too
        for img in sorted((ROOT / "assets" / "img").iterdir()):
            js = js.replace(f"assets/img/{img.name}", data_uri(img))
        html = html.replace(f'<script src="{src}"></script>', f"<script>\n{js}\n</script>")

    OUT.write_text(html)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
