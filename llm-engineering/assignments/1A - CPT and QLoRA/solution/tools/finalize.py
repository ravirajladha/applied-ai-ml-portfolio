"""Put the written inferences into an executed run and re-export its HTML.

The GPU run executes solution.ipynb as it was at upload time. The inference text is written afterwards, from that
run's outputs, in tools/build_notebook.py (and therefore in solution.ipynb). This script copies every
"#### Inference" cell and the title cell from solution.ipynb into the executed notebook, keeps all of the run's
code outputs untouched, and writes the HTML export next to it.

    python tools/finalize.py                      # runs/full/solution_full.ipynb (default)
    python tools/finalize.py runs/full/solution_full.ipynb
"""
import sys
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter

HERE = Path(__file__).resolve().parent.parent
SOURCE = HERE / 'solution.ipynb'
target = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'runs' / 'full' / 'solution_full.ipynb'

src = nbformat.read(SOURCE, as_version=4)
run = nbformat.read(target, as_version=4)


def heading(cell):
    return cell.source.splitlines()[0].strip() if cell.cell_type == 'markdown' and cell.source else ''


# inference cells are matched by their heading line, e.g. "#### Inference: Step 4"
written = {heading(c): c.source for c in src.cells if heading(c).startswith('#### Inference')}
replaced = 0
for c in run.cells:
    h = heading(c)
    if h in written:
        c.source = written[h]
        replaced += 1
# title cell (group names, model, domain) comes from the source as well
if run.cells and src.cells and run.cells[0].cell_type == 'markdown':
    run.cells[0].source = src.cells[0].source
# Every other markdown cell is text written in the builder too. When the run's code is exactly the source's code
# (same cells, same order), copy all markdown by position so corrections to explanatory cells also reach the run.
code_of = lambda nb: [c.source for c in nb.cells if c.cell_type == 'code']
kinds = lambda nb: [c.cell_type for c in nb.cells]
if kinds(src) == kinds(run) and code_of(src) == code_of(run):
    for a, b in zip(src.cells, run.cells):
        if a.cell_type == 'markdown':
            b.source = a.source
    print('code identical to the source: all markdown cells copied')

missing = sorted(set(written) - {heading(c) for c in run.cells})
assert not missing, f'inference cells not found in the executed notebook: {missing}'
assert replaced == len(written) == 8, f'expected 8 inference cells, replaced {replaced} of {len(written)}'
pending = [heading(c) for c in run.cells if heading(c).startswith('#### Inference') and '_pending run_' in c.source]
assert not pending, f'still pending: {pending}'

nbformat.write(run, target)
html = None
for template in ('lab', 'classic'):     # same fallback as run.py
    try:
        html, _ = HTMLExporter(template_name=template).from_notebook_node(run)
        break
    except Exception as e:  # a missing template must not stop the export
        print(f'HTML template {template!r} failed: {type(e).__name__}')
if html is None:
    sys.exit('HTML export failed with every template')
target.with_suffix('.html').write_text(html, encoding='utf-8')
print(f'{replaced} inference cells written into {target.name}; HTML exported to {target.with_suffix(".html").name}')
