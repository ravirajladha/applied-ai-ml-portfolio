"""
Checks on the SUBMITTED notebook and the report, after the notebook has been executed:
  * every code cell ran, no error output, every script cell finished cleanly,
  * the report's numbers file is built from the same run as the notebook,
  * every image the report links to exists (Task 2 screenshots are allowed to be missing).
Run from module1-lab/:  python -m pytest -q tests/test_notebook.py
"""
import json
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NB = os.path.join(ROOT, 'notebook', 'Lab1_Edge_vs_Cloud.ipynb')
REPORT = os.path.join(ROOT, 'report')


@pytest.fixture(scope='module')
def nb():
    return json.load(open(NB, encoding='utf-8'))


def code_cells(nb):
    return [c for c in nb['cells'] if c['cell_type'] == 'code']


def test_every_code_cell_executed(nb):
    cells = code_cells(nb)
    assert all(c.get('execution_count') for c in cells), 'some code cells were never run'


def test_no_errors_or_tracebacks(nb):
    for c in code_cells(nb):
        for o in c.get('outputs', []):
            assert o['output_type'] != 'error', ''.join(c['source'])[:120]
            text = ''.join(o.get('text', ''))
            assert 'Traceback (most recent call last)' not in text, \
                f'traceback in: {"".join(c["source"])[:120]}'


def test_script_cells_produced_output(nb):
    """Every `!{PY} script.py` cell printed something (the one expected failure is R4's cloud client)."""
    runs = [c for c in code_cells(nb) if ''.join(c['source']).startswith('!{PY}')]
    assert len(runs) >= 14
    for c in runs:
        out = ''.join(''.join(o.get('text', '')) for o in c.get('outputs', []))
        assert out.strip(), ''.join(c['source'])


def test_report_numbers_come_from_this_notebook_run():
    nums = json.load(open(os.path.join(REPORT, 'figures', 'numbers.json')))
    cmp = json.load(open(os.path.join(ROOT, 'notebook', 'results', 'compare.json')))
    assert abs(nums['compare']['edge']['mean'] - cmp['edge']['mean']) < 1e-12
    assert abs(nums['compare']['cloud']['mean'] - cmp['cloud']['mean']) < 1e-12


def test_report_images_exist():
    md = open(os.path.join(REPORT, 'REPORT.md'), encoding='utf-8').read()
    missing = [p for p in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', md)
    if not p.startswith('screenshots/task2/') and not os.path.exists(os.path.join(REPORT, p))]
    assert not missing, missing
