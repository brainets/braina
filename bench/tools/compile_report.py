# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown", "weasyprint"]
# ///
"""Compile a bench report folder into one HTML file and a PDF.

    uv run bench/tools/compile_report.py bench/reports/2026-12-09 [--no-pdf]

Reads report.md (and tables.md, or each data subfolder's tables.md, appended
as appendices), embeds every
figure in the HTML so the file stands alone, and prints the PDF from it.
"""
import argparse
import base64
import re
from pathlib import Path

import markdown

CSS = """
:root { --ink: #191919; --ink2: #666; --rule: #d9d9d9; --accent: #1757ac; --tint: #f4f7fb; }
* { box-sizing: border-box; }
body { font: 15px/1.55 "Helvetica Neue", Helvetica, Arial, sans-serif; color: var(--ink);
       max-width: 980px; margin: 2.5rem auto; padding: 0 1.5rem; }
h1 { font-size: 1.9rem; line-height: 1.2; margin: 0 0 .4rem; }
h2 { font-size: 1.35rem; margin: 2.4rem 0 .6rem; padding-bottom: .25rem;
     border-bottom: 2px solid var(--accent); }
h3 { font-size: 1.1rem; margin: 1.8rem 0 .5rem; }
p, li { max-width: 46em; }
li { margin: .2rem 0; }
code { font: .88em/1.3 Menlo, Consolas, monospace; background: var(--tint);
       padding: .05em .3em; border-radius: 3px; }
em { color: var(--ink2); }
img { display: block; max-width: 100%; height: auto; margin: 1.2rem auto .3rem; }
img + em, p > em:only-child { display: block; font-size: .9rem; }
.table-wrap { overflow-x: auto; margin: .8rem 0 1.2rem; }
table { border-collapse: collapse; font-size: .82rem; font-variant-numeric: tabular-nums; }
th, td { padding: .3rem .55rem; border-bottom: 1px solid var(--rule); text-align: left;
         vertical-align: top; }
th { border-bottom: 2px solid var(--ink2); font-weight: 600; background: var(--tint); }
td.num, th.num { text-align: right; }
tr:hover td { background: #fafafa; }
.meta { color: var(--ink2); font-size: .9rem; margin-bottom: 1.5rem; }
.appendix h2 { border-bottom-color: var(--rule); }
@page { size: A4; margin: 16mm 14mm 18mm;
        @bottom-center { content: counter(page) " / " counter(pages); font-size: 8pt; color: #888; } }
@media print {
  body { font-size: 10pt; max-width: none; margin: 0; padding: 0; }
  h2 { break-after: avoid; } h3 { break-after: avoid; }
  img { max-height: 210mm; break-inside: avoid; }
  table { font-size: 7.2pt; } th, td { padding: 2px 4px; }
  .table-wrap { overflow: visible; }
  tr { break-inside: avoid; }
}
"""


def embed_images(html, folder):
    def sub(m):
        src = m.group(1)
        f = folder / src
        if not f.exists():
            return m.group(0)
        data = base64.b64encode(f.read_bytes()).decode()
        return m.group(0).replace(src, f"data:image/png;base64,{data}")
    return re.sub(r'<img[^>]*src="([^"]+\.png)"', sub, html)


def polish_tables(html):
    html = re.sub(r"<table>", '<div class="table-wrap"><table>', html)
    html = html.replace("</table>", "</table></div>")
    # right-align cells that hold numbers, percentages or fractions
    num = re.compile(r"<td>(\s*[-+]?[\d.,]+\s*(%|/\s*\d+)?\s*)</td>")
    return num.sub(r'<td class="num">\1</td>', html)


def nest_lists(md):
    """Python-Markdown nests lists at 4 spaces; the reports indent by 2 or 3."""
    # 2 spaces (under "- ") and 3 (under "1. ") are one level; 4-6 are two
    return re.sub(r"^( {2,})(?=[-*] |\d+\. )",
                  lambda m: " " * 4 * -(-len(m.group(1)) // 3), md, flags=re.M)


NAMES = {"opencode": "OpenCode", "hermes": "Hermes Agent", "claude": "Claude Code"}  # also the appendix order


def appendix(tables, report):
    """Sections of tables.md whose table is not already shown in the report."""
    keep = []
    for sec in re.split(r"\n(?=## )", tables.strip()):
        rows = [l for l in sec.splitlines() if l.startswith("|")]
        if rows and rows[0] in report:
            continue
        keep.append(sec.replace("## ", "### ", 1))
    return "\n\n".join(keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()
    folder = a.folder.resolve()
    md = (folder / "report.md").read_text()
    title = md.splitlines()[0].lstrip("# ").strip()
    ext = ["tables", "sane_lists", "attr_list"]
    body = markdown.markdown(nest_lists(md), extensions=ext)
    # tables.md in the folder, or else one per data subfolder (opencode/, hermes/)
    top = folder / "tables.md"
    sources = [(top, "")] if top.exists() else [
        (t, f": {NAMES.get(t.parent.name, t.parent.name)}")
        for t in sorted(folder.glob("*/tables.md"), key=lambda t: (
            list(NAMES).index(t.parent.name) if t.parent.name in NAMES else len(NAMES), t))]
    used = re.findall(r"^## Appendix ([A-Z])\b", md, flags=re.M)
    letter = ord(max(used)) + 1 if used else ord("A")
    for path, suffix in sources:
        extra = appendix(path.read_text(), md)
        if extra:
            body += (f'<div class="appendix"><h2>Appendix {chr(letter)}. Other tables{suffix}</h2>'
                     + markdown.markdown(extra, extensions=ext) + "</div>")
            letter += 1
    body = polish_tables(embed_images(body, folder))
    html = (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>\n")
    out = folder / "report.html"
    out.write_text(html)
    print(f"wrote {out} ({out.stat().st_size / 1e3:.0f} kB)")
    if not a.no_pdf:
        from weasyprint import HTML
        pdf = folder / "report.pdf"
        HTML(string=html, base_url=str(folder)).write_pdf(pdf)
        print(f"wrote {pdf} ({pdf.stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    main()
