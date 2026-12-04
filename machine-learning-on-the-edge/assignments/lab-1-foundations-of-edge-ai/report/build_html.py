"""
REPORT.md -> REPORT.html, print-ready (open in Chrome/Edge -> Ctrl+P -> Save as PDF, A4,
"Background graphics" on). Images are embedded as base64, so the HTML is a single file.
A missing Task-2 screenshot is drawn as a dashed placeholder box with its file name.

    pip install markdown && python build_html.py
"""
import base64
import os
import re

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'REPORT.md'), encoding='utf-8').read()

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
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 10.5pt; line-height: 1.45;
       color: #191919; max-width: 180mm; margin: 0 auto; }
h1 { font-size: 18pt; margin: 0 0 4pt; } h2 { font-size: 14pt; border-bottom: 1.5px solid #257de0;
     padding-bottom: 2pt; margin-top: 18pt; } h3 { font-size: 11.5pt; margin-top: 12pt; }
h2, h3 { page-break-after: avoid; }
table { border-collapse: collapse; margin: 6pt 0 10pt; width: 100%; font-size: 9.5pt;
        page-break-inside: avoid; }
th, td { border: 1px solid #c8c8c8; padding: 3pt 6pt; text-align: left; vertical-align: top; }
th { background: #eef4fc; }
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
out = os.path.join(HERE, 'REPORT.html')
open(out, 'w', encoding='utf-8').write(
    f'<!doctype html><html><head><meta charset="utf-8"><title>Lab Experiment 1 — Edge AI</title>'
    f'<style>{CSS}</style></head><body>{html}</body></html>')
print('wrote', out, f'({os.path.getsize(out)/1024:,.0f} KB)')
