"""Run solution.ipynb end to end without a browser, then export it to HTML.

Meant for long runs: a GPU server session (inside tmux / nohup) or a CPU laptop. Each cell's start, finish
and duration is printed, so the log shows exactly where a run is. If a cell fails, the notebook is still
saved with every output up to the failure.

Usage
    python run.py                      # profile picked automatically: 'full' on a GPU, 'smoke' on CPU
    python run.py --profile full       # force a profile
    python run.py --workdir /data/1a   # put PDFs, checkpoints and reports somewhere else
    python run.py --kernel llm1a       # Jupyter kernel to use (default: python3)

Output (next to this file)
    runs/<profile>/solution_<profile>.ipynb   executed notebook, with outputs (deliverable 1)
    runs/<profile>/solution_<profile>.html    HTML export (deliverable 2)
    runs/<profile>/reports/                    copy of the plots, tables and metrics.json
    runs/<profile>/run_info.json               timing and settings of this run
"""
import argparse
import json
import os
import platform
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter

# Windows consoles and redirected logs default to cp1252, which cannot print arrows or en dashes.
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, 'reconfigure'):
        stream.reconfigure(encoding='utf-8', errors='replace')

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--profile', choices=['full', 'smoke', 'debug'], help="default: 'full' if a CUDA GPU is visible")
    ap.add_argument('--workdir', help='where data, checkpoints and reports go (default: ~/llm_assignment_1a)')
    ap.add_argument('--kernel', default='python3', help='Jupyter kernel name')
    ap.add_argument('--notebook', default=str(HERE / 'solution.ipynb'))
    args = ap.parse_args()

    if args.profile is None:
        try:
            import torch
            args.profile = 'full' if torch.cuda.is_available() else 'smoke'
        except ImportError:
            args.profile = 'smoke'
    # The kernel is a child process, so it inherits these and the setup cell reads them.
    os.environ['RUN_PROFILE'] = args.profile
    if args.workdir:
        os.environ['LLM1A_WORKDIR'] = str(Path(args.workdir).resolve())
    workdir = Path(os.environ.get('LLM1A_WORKDIR') or Path.home() / 'llm_assignment_1a')

    out_dir = HERE / 'runs' / args.profile
    out_dir.mkdir(parents=True, exist_ok=True)
    out_nb = out_dir / f'solution_{args.profile}.ipynb'

    nb = nbformat.read(args.notebook, as_version=4)
    n_code = sum(c.cell_type == 'code' for c in nb.cells)
    started = time.time()
    clock = {}

    def log(msg):
        print(f'[{datetime.now():%H:%M:%S}] {msg}', flush=True)

    def first_line(cell):
        return next((l for l in cell.source.splitlines() if l.strip() and not l.startswith('#')), '')[:70]

    def on_start(cell, cell_index):
        if cell.cell_type == 'code':
            clock[cell_index] = time.time()
            done = sum(1 for c in nb.cells[:cell_index] if c.cell_type == 'code')
            log(f'cell {cell_index:>2} ({done + 1}/{n_code}) start  · {first_line(cell)}')

    def on_executed(cell, cell_index, execute_reply):
        if cell.cell_type == 'code':
            log(f'cell {cell_index:>2} done in {time.time() - clock.get(cell_index, time.time()):7.1f} s')
            nbformat.write(nb, out_nb)      # save progress after every cell

    log(f'profile={args.profile} kernel={args.kernel} workdir={workdir}')
    client = NotebookClient(nb, timeout=None, kernel_name=args.kernel,
                            resources={'metadata': {'path': str(HERE)}},
                            on_cell_start=on_start, on_cell_executed=on_executed)
    status = 'ok'
    try:
        client.execute()
    except Exception as e:                     # CellExecutionError, or DeadKernelError if the kernel crashed
        status = 'failed'
        log(f'{type(e).__name__}: the notebook is saved with outputs up to the failure')
        print(str(e)[-3000:], file=sys.stderr)
    finally:
        nbformat.write(nb, out_nb)

    # HTML export must never lose a finished run: try the default 'lab' template, then 'classic'.
    for template in ('lab', 'classic'):
        try:
            html, _ = HTMLExporter(template_name=template).from_notebook_node(nb)
            (out_dir / f'solution_{args.profile}.html').write_text(html, encoding='utf-8')
            break
        except Exception as e:
            log(f'HTML export with the {template!r} template failed: {type(e).__name__}: {e}'[:300])
    else:
        log(f'no HTML written; export later with: jupyter nbconvert --to html "{out_nb}"')

    reports = workdir / 'reports' / args.profile
    if reports.exists():
        shutil.copytree(reports, out_dir / 'reports', dirs_exist_ok=True)

    info = {'status': status, 'profile': args.profile, 'minutes': round((time.time() - started) / 60, 1),
            'finished': datetime.now().isoformat(timespec='seconds'), 'host': platform.node(),
            'python': platform.python_version(), 'workdir': str(workdir)}
    (out_dir / 'run_info.json').write_text(json.dumps(info, indent=2), encoding='utf-8')
    log(f'{status} in {info["minutes"]} min → {out_nb.name} + HTML in {out_dir}')
    sys.exit(0 if status == 'ok' else 1)


if __name__ == '__main__':
    main()
