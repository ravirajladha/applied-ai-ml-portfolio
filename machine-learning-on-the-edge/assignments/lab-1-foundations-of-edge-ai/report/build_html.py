"""
REPORT.md -> REPORT.html, print-ready (open in Chrome/Edge -> Ctrl+P -> Save as PDF, A4,
"Background graphics" on). Images are embedded as base64, so the HTML is a single file.
A missing Task-2 screenshot is drawn as a dashed placeholder box with its file name.

    pip install markdown && python build_html.py                       # REPORT.md -> REPORT.html
    python build_html.py ../explainer/ASSIGNMENT-EXPLAINED.md          # any other .md -> .html next to it
"""
import base64
import os
import re

import sys

import markdown

MD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'REPORT.md')
HERE = os.path.dirname(MD)                       # image paths are relative to the .md file
src = open(MD, encoding='utf-8').read()

# <!-- pagebreak --> -> real page break
src = src.replace('<!-- pagebreak -->', '<div class="pb"></div>')

html = markdown.markdown(src, extensions=['tables', 'fenced_code', 'attr_list', 'md_in_html', 'sane_lists'])


def embed(m):
    alt, path = m.group(1), m.group(2)
    full = os.path.join(HERE, path)
    if not os.path.exists(full):
        return (f'<div class="missing">✏️ screenshot to add: <code>{path}</code><br>'
                f'<span>{alt}</span></div>')
    b64 = base64.b64encode(open(full, 'rb').read()).decode()
    ext = os.path.splitext(path)[1].lstrip('.').lower().replace('jpg', 'jpeg')
    return f'<img alt="{alt}" src="data:image/{ext};base64,{b64}">'


html = re.sub(r'<img alt="([^"]*)" src="([^"]+)"\s*/?>', embed, html)

CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
* { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 10.5pt; line-height: 1.45;
       color: #191919; max-width: 180mm; margin: 0 auto; }
h1 { font-size: 20pt; margin: 0 0 6pt; padding: 10pt 14pt; color: #fff; border-radius: 6px;
     background: linear-gradient(90deg, #1757ac 0%, #257de0 55%, #00b894 100%); }
h1 + h2 { border: none; color: #1757ac; margin-top: 4pt; }
h2 { font-size: 14pt; color: #0f4a96; border-bottom: 3px solid; padding-bottom: 3pt; margin-top: 18pt;
     border-image: linear-gradient(90deg, #257de0, #00b894, #f47230) 1; }
h3 { font-size: 11.5pt; margin-top: 12pt; color: #1b64be; border-left: 4px solid #f47230; padding-left: 6pt; }
h2, h3 { page-break-after: avoid; }
table { border-collapse: collapse; margin: 6pt 0 10pt; width: 100%; font-size: 9.5pt;
        page-break-inside: avoid; }
th, td { border: 1px solid #c8d6e8; padding: 3pt 6pt; text-align: left; vertical-align: top; }
th { background: #1b64be; color: #fff; font-weight: 600; }
tr:nth-child(even) td { background: #f4f8fd; }
/* coloured call-out boxes */
.note, .obs, .warn { border-radius: 5px; padding: 6pt 10pt; margin: 6pt 0 10pt; }
li { page-break-inside: avoid; }
th code { background: rgba(255,255,255,0.22); color: #fff; }
.note { background: #eef5fd; border-left: 5px solid #257de0; }
.obs  { background: #e9f8f4; border-left: 5px solid #00b894; }
.warn { background: #fff1e9; border-left: 5px solid #f47230; }
.note > :first-child, .obs > :first-child, .warn > :first-child { margin-top: 0; }
.note > :last-child, .obs > :last-child, .warn > :last-child { margin-bottom: 0; }
/* headline number tiles */
.tiles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 7pt; margin: 8pt 0 12pt; }
.tile { border-radius: 6px; padding: 7pt 8pt; background: #f7f9fc; border-top: 5px solid #257de0;
        page-break-inside: avoid; }
.tile.cloud { border-top-color: #f47230; background: #fff6f1; }
.tile.fast { border-top-color: #00b894; background: #effaf7; }
.tile .v { font-size: 17pt; font-weight: 700; color: #191919; line-height: 1.1; }
.tile .l { font-size: 8.5pt; color: #555; margin-top: 2pt; }
/* flow diagrams: <div class="flow"><div>step</div><div class="arrow">→</div>... */
.flow { display: flex; align-items: stretch; gap: 4pt; margin: 8pt 0 10pt; page-break-inside: avoid; }
.flow > div { flex: 1; border-radius: 6px; padding: 6pt 6pt; font-size: 9pt; text-align: center;
              background: #eef5fd; border: 1.5px solid #257de0; }
.flow > div.c { background: #fff1e9; border-color: #f47230; }
.flow > div.g { background: #e9f8f4; border-color: #00b894; }
.flow > div.arrow { flex: 0 0 auto; background: none; border: none; font-size: 14pt; color: #888;
                    align-self: center; padding: 0; }
.flow b { display: block; font-size: 9.5pt; margin-bottom: 2pt; }
.edge { color: #1757ac; font-weight: 600; } .cloud-t { color: #b4501c; font-weight: 600; }
img { max-width: 100%; display: block; margin: 6pt auto 2pt; page-break-inside: avoid; }
p em:only-child { display: block; text-align: center; font-size: 9pt; color: #555; margin-bottom: 8pt; }
code { font-family: Consolas, 'DejaVu Sans Mono', monospace; font-size: 9pt; background: #f4f4f4;
       padding: 0 2pt; border-radius: 2px; }
pre { background: #f4f4f4; padding: 6pt 8pt; border-radius: 4px; font-size: 8.6pt; overflow-x: auto;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; }
blockquote { border-left: 3px solid #257de0; margin: 6pt 0; padding: 2pt 10pt; background: #f6f9fe; }
.pb { page-break-after: always; }
.missing { border: 2px dashed #f47230; color: #a04010; padding: 18pt; text-align: center;
           margin: 6pt 0; page-break-inside: avoid; }
.missing span { color: #666; font-size: 9pt; }
"""
out = os.path.splitext(MD)[0] + '.html'
open(out, 'w', encoding='utf-8').write(
    f'<!doctype html><html><head><meta charset="utf-8"><title>{os.path.splitext(os.path.basename(MD))[0]}</title>'
    f'<style>{CSS}</style></head><body>{html}</body></html>')
print('wrote', out, f'({os.path.getsize(out)/1024:,.0f} KB)')
