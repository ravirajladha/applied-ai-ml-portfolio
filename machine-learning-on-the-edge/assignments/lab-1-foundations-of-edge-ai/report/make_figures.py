"""
Builds the report's figures from the EXECUTED notebook, so the report and the
.ipynb always show the same run:

  * console figures — the output of every `!{PY} <script>.py` cell, drawn as a
    terminal window (report/figures/console_<NN>_<script>.png),
  * chart figures — copied from notebook/figures/,
  * report/figures/numbers.json — every number the report quotes.

    python make_figures.py        (needs matplotlib; run after executing the notebook)
"""
import json
import os
import re
import shutil

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
NB_DIR = os.path.join(HERE, '..', 'notebook')
OUT = os.path.join(HERE, 'figures')
os.makedirs(OUT, exist_ok=True)

NOISE = re.compile(r'(UserWarning|warnings\.warn|tf\.lite\.Interpreter is deprecated|LiteRT interpreter'
                   r'|migration guide|for details\.|XNNPACK|TensorSpec|Saved artifact|Endpoint \'serve\''
                   r'|Args:|Returns:|Captures:|Output Type:|Input Type:|^\s*$|inference_type'
                   r'|Statistics for quantized|absl::|WARNING: All log messages|E0000|W0000|I0000'
                   r'|^\s*\d+: TensorSpec|^\s+- |^\s+\w+ \(POSITIONAL)')


def clean(text):
    text = re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', text)                 # ANSI colour codes
    lines = [l.rstrip() for l in text.replace('\r', '').split('\n')]
    lines = [l for l in lines if not NOISE.search(l)]
    lines = [l for l in lines if not re.match(r'^\s*\d+/\d+ .*━', l)]   # keras progress bars
    return lines


def terminal_png(cmd, lines, path, title):
    lines = [f'$ python {cmd}'] + lines
    width = max(len(l) for l in lines)
    fig_w = max(6.5, min(13, 0.0755 * width + 0.6))
    fig_h = 0.42 + 0.168 * len(lines) + 0.3
    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, color='#1e1e1e', transform=ax.transAxes))
    bar = 0.3 / fig_h
    ax.add_patch(plt.Rectangle((0, 1 - bar), 1, bar, color='#3a3a3a', transform=ax.transAxes))
    for i, c in enumerate(['#ff5f57', '#febc2e', '#28c840']):
        ax.add_patch(plt.Circle((0.018 + i * 0.022 * 6.5 / fig_w, 1 - bar / 2), 0.0065 * 6.5 / fig_w * 1.6,
                                color=c, transform=ax.transAxes))
    ax.text(0.5, 1 - bar / 2, title, color='#cccccc', ha='center', va='center',
            fontsize=8.5, family='DejaVu Sans', transform=ax.transAxes)
    y = 1 - bar - 0.12 / fig_h
    for i, l in enumerate(lines):
        color = '#7ec7ff' if i == 0 else ('#ff7b72' if 'ERROR' in l or 'FAILED' in l or 'failed' in l
                                          else '#e6e6e6')
        ax.text(0.012, y, l, color=color, family='DejaVu Sans Mono', fontsize=8.2, va='top',
                transform=ax.transAxes)
        y -= 0.168 / fig_h
    fig.savefig(path, dpi=170, facecolor='#1e1e1e')
    plt.close(fig)


nb = json.load(open(os.path.join(NB_DIR, 'Lab1_Edge_vs_Cloud.ipynb'), encoding='utf-8'))
n = 0
for cell in nb['cells']:
    if cell['cell_type'] != 'code':
        continue
    src = ''.join(cell['source']).strip()
    m = re.match(r'^!\{PY\} (\S+\.py)(.*)$', src)
    if not m:
        continue
    text = ''.join(''.join(o.get('text', '')) for o in cell.get('outputs', []) if o.get('output_type') == 'stream')
    n += 1
    cmd = (m.group(1) + m.group(2)).strip()
    name = f'console_{n:02d}_{m.group(1)[:-3]}{"_" + m.group(2).split()[1] if "--tag" in m.group(2) else ""}.png'
    terminal_png(cmd, clean(text), os.path.join(OUT, name), f'Terminal — {m.group(1)}')
    print('console figure:', name)

for f in sorted(os.listdir(os.path.join(NB_DIR, 'figures'))):
    shutil.copy(os.path.join(NB_DIR, 'figures', f), os.path.join(OUT, f))
    print('chart figure  :', f)

# every number the report quotes, in one place
R = os.path.join(NB_DIR, 'results')
load = lambda k: json.load(open(os.path.join(R, f'{k}.json')))
nums = {k: load(k) for k in ['build', 'convert', 'compare', 'extension_a', 'extension_c',
                              'extension_b_lock', 'extension_b_nolock']}
for k in ['extension_b_lock', 'extension_b_nolock']:
    for s in ['baseline', 'concurrent']:
        nums[k][s].pop('latencies_ms')
for s in ['edge', 'cloud']:
    for t in ['times_ms', 'server_ms']:
        nums['compare'][s].pop(t, None)
nums['build'].pop('history')
ee = load('extension_e')
for s in ee['steps']:
    s.pop('times_ms', None)
nums['extension_e'] = ee
json.dump(nums, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=2)
print(json.dumps(nums, indent=1)[:4000])
