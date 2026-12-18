"""Builds solution/solution.ipynb for LLM Assignment 1A from the cell list below.

The notebook is the deliverable; this script is its source. Edit the cells here, then rebuild.
Rebuild:  python tools/build_notebook.py
Inference cells: the text written here is the source of truth. An inference cell that is still '_pending run_' here
but already written in the target notebook (typed straight into it) is kept, matched by its '#### Inference' heading,
so no written analysis is lost on a rebuild; copy such text into this file afterwards.
"""
import re, sys
from pathlib import Path
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

OUT = Path(__file__).resolve().parent.parent / "solution.ipynb"

CELLS = []
def md(s):   CELLS.append(new_markdown_cell(s.strip("\n")))
def _untodo(s):
    # The solution keeps the template's code layout, but not its "# TODO n" markers.
    s = re.sub(r"# TODO \d+:? ?", "# ", s)
    return re.sub(r"[ \t]*# *$", "", s, flags=re.M)
def code(s): CELLS.append(new_code_cell(_untodo(s.strip("\n"))))

# =====================================================================================
md(r"""
# Assignment 1A: a domain-specific LLM for IT helpdesk work

**End-to-end pipeline: raw PDFs → Continual Pre-Training (CPT) → QLoRA instruction fine-tuning · 15 marks**

| | |
|---|---|
| **Domain** | Enterprise Variant 5: IT Helpdesk & Incident Resolution, using 24 Red Hat Enterprise Linux 9 guides + the Ubuntu Server guide |
| **Model** | `Qwen/Qwen2.5-0.5B` (base, 494M parameters, ungated, ships a chat template) |
| **Tokenizer** | the model's own tokenizer, used in every step (never mixed) |
| **Group** | **Group 102**: Ravi Raj Ladha (2025AA05974) · Pankaj Tiwari (2025AA05300) · Sihaam S (2025AA05354) · Thatikonda P Chander Rao (2025AA05783) |
| **Hardware** | Google Colab, NVIDIA Tesla T4 (16 GB). The institute GPU server (Kubeflow notebook `llm1a`, 1 GPU) could not be scheduled on 19-Dec (*"Unschedulable: Insufficient nvidia.com/gpu"*); screenshots are in `lab_gpu_unavailable/` in the submission. |

### How this notebook runs
One notebook, two **run profiles**, chosen automatically in the setup cell:

| Profile | Where | What it does |
|---|---|---|
| `full` | any NVIDIA GPU (institute GPU server, Colab T4/A100) | The real run: one full CPT epoch, QLoRA in 4-bit NF4, full evaluation |
| `smoke` | a CPU-only laptop | The same code end to end, with fewer training steps and smaller evaluation samples, to prove the pipeline works before GPU time is spent |

The data steps (1 and 2) are identical in both profiles. B1 uses a large generator model on the GPU and a small one on
the laptop; training length and evaluation sample sizes also change.
Force a profile with the environment variable `RUN_PROFILE=full` or `RUN_PROFILE=smoke`.

| Part | Step | Marks |
|---|---|---|
| A | 1 Data collection, extraction, cleaning | 2 |
| A | 2 Tokenization and packed dataset | 2 |
| A | 3 Model loading and architecture inspection | 2 |
| A | 4 CPT training loop and loss analysis | 2 |
| A | 5 Perplexity and catastrophic forgetting | 2 |
| B | B1 Instruction dataset | 2 |
| B | B2 QLoRA fine-tuning (Adapter B) | 2 |
| B | B3 Evaluation analysis | 1 |

Every step ends with an **Inference** cell. The assignment marks these as mandatory.
""")

md(r"""
---
## Setup

Installs anything missing, picks the run profile, and fixes every path and random seed in one place.
Every headline number is collected in `RESULTS` and written to `reports/<profile>/metrics.json` at the end, so runs can be compared.
""")

code(r"""
# Install only what is missing. Colab has most of these already; a fresh GPU server gets the versions in
# requirements.txt. bitsandbytes (4-bit quantization) is only installed when a CUDA GPU is present.
import importlib.util, subprocess, sys

NEEDED = {'transformers': 'transformers>=4.56', 'peft': 'peft>=0.17', 'trl': 'trl>=0.21',
          'datasets': 'datasets>=3.0', 'accelerate': 'accelerate>=1.0', 'pymupdf': 'pymupdf>=1.24',
          'langdetect': 'langdetect==1.0.9', 'pyarrow': 'pyarrow>=15', 'matplotlib': 'matplotlib'}
missing = [spec for module, spec in NEEDED.items() if importlib.util.find_spec(module) is None]
import torch
if torch.cuda.is_available() and importlib.util.find_spec('bitsandbytes') is None:
    missing.append('bitsandbytes>=0.45')
if missing:
    print('installing:', missing)
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-q', *missing])
else:
    print('all required libraries are already installed')
""")

code(r"""
import os, re, gc, json, math, time, random, hashlib, collections, platform, shutil, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import torch
import transformers, peft, trl, datasets

warnings.filterwarnings('ignore', category=FutureWarning)
transformers.logging.set_verbosity_error()          # keep notebook output readable; errors still show
pd.set_option('display.max_colwidth', None)   # show generated answers in full

# ---------- where we are running ---------------------------------------------------------------
try:
    import google.colab  # noqa: F401
    IN_COLAB = True
except ImportError:
    IN_COLAB = False
if IN_COLAB:
    from google.colab import drive
    drive.mount('/content/drive')                     # Colab wipes its disk; Drive survives disconnects

# transformers 5 downloads optimised "hub kernels" (fused RMSNorm/activations) from the Hugging Face Hub when a model
# is loaded on a GPU. Switched off: every run uses the same plain PyTorch layers on CPU and GPU, and the run does not
# depend on Hub API calls (a shared lab IP hits the Hub's rate limit, HTTP 429).
os.environ.setdefault('USE_HUB_KERNELS', 'NO')

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
GPU_NAME = torch.cuda.get_device_name(0) if DEVICE == 'cuda' else 'none'
VRAM_GB = torch.cuda.get_device_properties(0).total_memory / 1e9 if DEVICE == 'cuda' else 0.0
# bf16 mixed precision needs compute capability >= 8 (A100, L4, H100). A T4 (7.5) falls back to fp32/fp16.
BF16_OK = DEVICE == 'cuda' and torch.cuda.get_device_capability()[0] >= 8

# ---------- run profile ------------------------------------------------------------------------
RUN_PROFILE = os.environ.get('RUN_PROFILE') or ('full' if DEVICE == 'cuda' else 'smoke')

def auto_cpt_batch():
    # Keep the effective batch at 16 sequences (8,192 tokens) and let bigger GPUs take bigger micro-batches.
    if VRAM_GB >= 40: return 8, 2
    if VRAM_GB >= 20: return 4, 4
    return 2, 8

PROFILES = {
    'full': dict(
        block_size=512, cpt_batch_accum=auto_cpt_batch(), cpt_max_steps=-1, cpt_lr=2e-5,
        cpt_optim='adamw_torch', cpt_eval_blocks=64, cpt_eval_points=10,
        ppl_max_blocks=None, ppl_batch=8 if VRAM_GB >= 40 else 4, general_ppl_blocks=200, gen_tokens=150,   # None = all held-out blocks
        max_pairs=600, sft_batch=8, sft_accum=2, sft_epochs=3, sft_max_steps=-1, sft_lr=2e-4,
        sft_max_len=512, sft_eval_limit=None, sft_logging_steps=5, quant_4bit=True, n_gen_eval=100,
        gen_model='Qwen/Qwen2.5-7B-Instruct', gen_passages_rhel=14, gen_passages_ubuntu=30, gen_max_jobs=None,
        gen_batch=24, gen_max_new=700),
    'smoke': dict(
        block_size=512, cpt_batch_accum=(1, 2), cpt_max_steps=30, cpt_lr=2e-5,
        cpt_optim='adafactor',          # CPU laptop: AdamW states would need ~4 GB extra RAM
        cpt_eval_blocks=6, cpt_eval_points=3,
        ppl_max_blocks=20, ppl_batch=2, general_ppl_blocks=10, gen_tokens=120,
        max_pairs=2000, sft_batch=2, sft_accum=1, sft_epochs=1, sft_max_steps=30, sft_lr=2e-4,
        sft_max_len=512, sft_eval_limit=16, sft_logging_steps=1, quant_4bit=False, n_gen_eval=5,
        gen_model='Qwen/Qwen2.5-0.5B-Instruct', gen_passages_rhel=1, gen_passages_ubuntu=2, gen_max_jobs=None,
        gen_batch=4, gen_max_new=500),
}
# 'debug' = a few-minute pass through every code path (2 steps each), used before any long run.
PROFILES['debug'] = {**PROFILES['smoke'], 'cpt_max_steps': 2, 'cpt_eval_blocks': 2, 'cpt_eval_points': 1,
                     'ppl_max_blocks': 2, 'general_ppl_blocks': 2, 'gen_tokens': 16,
                     'sft_max_steps': 2, 'sft_eval_limit': 2, 'n_gen_eval': 1,
                     'gen_max_jobs': 3, 'gen_batch': 3}
P = PROFILES[RUN_PROFILE]
if DEVICE == 'cuda' and VRAM_GB < 20 and RUN_PROFILE == 'full':
    P.update(gen_model='Qwen/Qwen2.5-3B-Instruct', gen_batch=16)   # a 16 GB GPU (T4) cannot hold the 7B generator
P['gen_model'] = os.environ.get('GEN_MODEL', P['gen_model'])   # B1 generator; can be overridden

# ---------- paths ------------------------------------------------------------------------------
if os.environ.get('LLM1A_WORKDIR'):
    WORKDIR = Path(os.environ['LLM1A_WORKDIR'])
elif IN_COLAB:
    WORKDIR = Path('/content/drive/MyDrive/llm_assignment_1a')
else:
    WORKDIR = Path.home() / 'llm_assignment_1a'

PDF_DIR     = WORKDIR / 'domain_pdfs'                    # downloaded PDFs (shared by both profiles)
RAW_DIR     = WORKDIR / 'raw_txt'                        # text straight out of the PDFs
CORPUS_DIR  = WORKDIR / 'domain_corpus'                  # cleaned text (deliverable 4)
DATA_DIR    = WORKDIR / 'data'                           # parquet blocks + instruction JSONL (deliverable 3)
RUN_DIR     = WORKDIR / 'runs' / RUN_PROFILE             # everything a training run produces
CPT_DIR     = RUN_DIR / 'cpt_model'                      # checkpoint after Step 4
ADAPTER_DIR = RUN_DIR / 'qlora_adapter_B'                # adapter after B2
REPORT_DIR  = WORKDIR / 'reports' / RUN_PROFILE          # plots, tables, metrics.json
for d in [PDF_DIR, RAW_DIR, CORPUS_DIR, DATA_DIR, RUN_DIR, REPORT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ---------- shared settings --------------------------------------------------------------------
MODEL_ID   = 'Qwen/Qwen2.5-0.5B'
BLOCK_SIZE = P['block_size']
SEED       = 42
def seed_everything(seed=SEED):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
seed_everything()

# The same 3 domain prompts are used in Step 3 (baseline), Step 5 (CPT) and B3 (adapter).
DOMAIN_PROMPTS = [
    'How do I permanently open TCP port 8080 in firewalld on RHEL 9?',
    'How do I configure a static IPv4 address on a network interface using nmcli?',
    'How can I find out which package provides a specific file using dnf?',
]
# Three general-knowledge prompts for the catastrophic-forgetting check (Step 5B).
GENERAL_PROMPTS = ['The capital of France is', 'Water boils at', 'The speed of light is approximately']
# One system prompt, used identically in instruction training (B2) and in chat inference (B3).
SYSTEM_PROMPT = ('You are an IT helpdesk assistant for Linux servers (RHEL 9 and Ubuntu Server). '
                 'Answer clearly and accurately, using the exact commands and file paths from the documentation.')

RESULTS = {'profile': RUN_PROFILE}                       # every headline number ends up here
def save_json(obj, path):
    Path(path).write_text(json.dumps(obj, indent=2, default=str), encoding='utf-8')

env = {
    'run profile': RUN_PROFILE, 'device': DEVICE, 'GPU': GPU_NAME, 'VRAM (GB)': round(VRAM_GB, 1),
    'bf16 supported': BF16_OK, 'python': platform.python_version(), 'torch': torch.__version__,
    'transformers': transformers.__version__, 'peft': peft.__version__, 'trl': trl.__version__,
    'datasets': datasets.__version__, 'CPU threads': torch.get_num_threads(), 'work dir': str(WORKDIR),
}
save_json({'environment': env, 'profile_settings': P}, REPORT_DIR / 'run_config.json')
pd.DataFrame(env.items(), columns=['setting', 'value'])
""")

# =====================================================================================
md(r"""
---
# PART A: Continual Pre-Training (CPT) for domain adaptation

## Step 1: Data collection, extraction and cleaning [2 marks]

### 1a. Collect the PDFs
24 public Red Hat Enterprise Linux 9 guides and the Ubuntu Server guide. Together they cover networking, firewalls,
storage, packages, security, containers and services: the everyday topics of an IT helpdesk.
Downloads are idempotent (already-present files are skipped), retried on network errors, and checked to really be PDFs.
A manifest with sizes and MD5 checksums makes the corpus reproducible.
""")

code(r"""
import subprocess, urllib.request

RHEL = ('https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/{s}/'
        'Red_Hat_Enterprise_Linux-9-{S}-en-US.pdf')
RHEL_GUIDES = [
    'configuring_basic_system_settings', 'configuring_firewalls_and_packet_filters',
    'configuring_and_managing_networking', 'managing_storage_devices', 'managing_file_systems',
    'configuring_and_managing_logical_volumes', 'managing_software_with_the_dnf_tool',
    'securing_networks', 'security_hardening', 'using_selinux',
    'configuring_authentication_and_authorization_in_rhel', 'managing_monitoring_and_updating_the_kernel',
    'monitoring_and_managing_system_status_and_performance', 'deploying_web_servers_and_reverse_proxies',
    'managing_networking_infrastructure_services', 'configuring_and_using_network_file_services',
    'automating_system_administration_by_using_rhel_system_roles', 'managing_systems_using_the_rhel_9_web_console',
    'building_running_and_managing_containers', 'configuring_and_managing_virtualization',
    'managing_and_monitoring_security_updates', 'upgrading_from_rhel_8_to_rhel_9',
    'deploying_mail_servers', 'configuring_and_using_database_servers',
]
SOURCES = {f'rhel9_{s}': RHEL.format(s=s, S=s[0].upper() + s[1:]) for s in RHEL_GUIDES}
SOURCES['ubuntu_server_guide'] = 'https://documentation.ubuntu.com/server/_/downloads/en/latest/pdf/'

def download(url, out, tries=3):
    # docs.redhat.com answers Python's HTTP client (and browser-like headers without a browser session) with
    # HTTP 403, but serves curl. So curl is used when it exists (Windows 10+, Linux, Colab), urllib otherwise.
    # A response that is not a PDF (an HTML error page) is rejected and retried.
    err = None
    for attempt in range(tries):
        try:
            if shutil.which('curl'):
                subprocess.run(['curl', '-sSL', '--fail', '--max-time', '300', '-o', str(out), url],
                               check=True, capture_output=True)
                data = out.read_bytes()
            else:
                with urllib.request.urlopen(urllib.request.Request(url), timeout=300) as r:
                    data = r.read()
                out.write_bytes(data)
            if not data.startswith(b'%PDF'):
                raise ValueError('response is not a PDF')
            return True
        except Exception as e:
            err = e
            out.unlink(missing_ok=True)
            time.sleep(3 * (attempt + 1))
    print(f'FAILED {out.name}: {err}')
    return False

t0 = time.time()
for name, url in SOURCES.items():
    out = PDF_DIR / f'{name}.pdf'
    if not (out.exists() and out.stat().st_size > 10_000):
        download(url, out)

pdfs = sorted(PDF_DIR.glob('*.pdf'))
manifest = pd.DataFrame([{'document': p.stem, 'MB': round(p.stat().st_size / 1e6, 2),
                          'md5': hashlib.md5(p.read_bytes()).hexdigest()[:12]} for p in pdfs])
manifest.to_csv(REPORT_DIR / 'pdf_manifest.csv', index=False)
RESULTS['pdfs'] = len(pdfs)
print(f'{len(pdfs)} of {len(SOURCES)} PDFs available, {manifest.MB.sum():.1f} MB, in {time.time() - t0:.0f} s')
""")

md(r"""
### 1b. Extract text page by page
`PyMuPDF` is a fast, standard PDF text extractor. Each PDF becomes one `.txt` in `raw_txt/`, with pages separated by a
form-feed character (`\f`) so the page structure is kept for page-level cleaning.
""")

code(r"""
try:
    import pymupdf as fitz        # current package name
except ImportError:
    import fitz                   # older PyMuPDF versions

def extract_pages(pdf_path):
    # One string per page, in reading order.
    with fitz.open(pdf_path) as doc:
        return [page.get_text() for page in doc]                     # TODO 1

t0 = time.time()
raw_docs = {}
for p in pdfs:
    pages_ = extract_pages(p)
    raw_docs[p.stem] = pages_
    (RAW_DIR / f'{p.stem}.txt').write_text('\f'.join(pages_), encoding='utf-8')

assert all(isinstance(v, list) and len(v) > 0 for v in raw_docs.values())
manifest['pages'] = manifest['document'].map({k: len(v) for k, v in raw_docs.items()})
manifest.to_csv(REPORT_DIR / 'pdf_manifest.csv', index=False)
print(f'{len(raw_docs)} documents, {manifest.pages.sum():,} pages extracted in {time.time() - t0:.0f} s')
manifest.sort_values('pages', ascending=False).reset_index(drop=True)
""")

md(r"""
### 1c. Clean: normalise, then four filters

**Normalise.** Manuals repeat running headers and footers on every page (*"Red Hat Enterprise Linux 9 Configuring
firewalls…"*, page numbers, *"CHAPTER 3. …"*). A line that appears on at least 30% of a document's pages is treated as
boilerplate and removed. Footers that change on every page are removed by pattern: page counters (*"57 of 1178"* in
the Ubuntu guide), contents lines with dot leaders, section numbers standing alone, and empty *"Work in Progress"*
glossary stubs. Lines that the PDF wrapped mid-sentence are joined back together. A word broken at a line-end hyphen
is re-joined without the hyphen when the whole word appears elsewhere in the same document (*"configura-" + "tion"* →
*configuration*), and keeps its hyphen otherwise (*rhel-system*, *subscription-manager*).

**Filter at page level.** One PDF is one large document, so dropping whole PDFs would throw away hundreds of good pages
because of a few bad ones. A document survives as long as at least one of its pages survives.

| # | Filter | Removes | Why it matters for CPT |
|---|---|---|---|
| 1 | Length (< 50 words) | title pages, dividers, "this page intentionally left blank" | no sentences to learn from |
| 2 | Boilerplate / TOC | tables of contents, legal notices, "providing feedback" pages | lists of headings teach nothing; repeated legal text gets memorised |
| 3 | Exact deduplication (MD5) | identical pages across guides | duplicates are over-weighted and encourage memorisation |
| 4 | Language (`langdetect`, keep `en`) | non-English pages | an English helpdesk model needs English text |

Each filter keeps a few of the pages it removed, so the cleaning can be audited by eye below.
""")

code(r"""
BOILER_LINE = [re.compile(p) for p in [
    r'^\d{1,4}$', r'^CHAPTER \d+\. ', r'^APPENDIX [A-Z]\. ',   # page numbers, running chapter headers
    r'^\d{1,4} of \d{1,4}$',                                    # page counters ("57 of 1178", Ubuntu guide footer)
    r'^\d+(\.\d+)+$',                                           # a section number alone on a line (contents pages)
    r'(\. ){4,}',                                               # dot leaders of a contents page
    r'^Work in Progress$']]                                     # empty glossary stubs in the Ubuntu guide
WORD = re.compile(r'[A-Za-z]+')

def normalise_doc(pages_):
    lines_per_page = [[l.strip() for l in p.splitlines() if l.strip()] for p in pages_]
    counts = collections.Counter(l for ls in lines_per_page for l in set(ls))   # on how many pages a line appears
    threshold = max(3, 0.3 * len(pages_))
    vocab = {w.lower() for p in pages_ for w in WORD.findall(p)}                 # every word the document uses
    cleaned = []
    for ls in lines_per_page:
        keep = [re.sub(r'^Work in Progress\s+', '', l) for l in ls
                if counts[l] < threshold and not any(b.search(l) for b in BOILER_LINE)]
        merged = []
        for l in keep:   # re-join lines the PDF wrapped mid-sentence
            if merged and re.search(r'[A-Za-z]-$', merged[-1]) and re.match(r'[a-z]', l):
                # A word broken at a line-end hyphen: "configura-" + "tion". If the joined word is used elsewhere in
                # the document it was a soft hyphen ("configuration"); otherwise the hyphen is real ("rhel-system").
                head = merged[-1][:-1]
                joined = WORD.findall(head)[-1] + WORD.match(l).group()
                merged[-1] = head + (l if joined.lower() in vocab else '-' + l)
            elif merged and not re.search(r'[.:;!?]$', merged[-1]) and re.match(r'[a-z(]', l):
                merged[-1] += ' ' + l
            else:
                merged.append(l)
        cleaned.append(re.sub(r'[ \t]+', ' ', '\n'.join(merged)))
    return cleaned

# one row per page: (document name, page number, text)
pages = [(doc, i, t) for doc, ps in raw_docs.items() for i, t in enumerate(normalise_doc(ps))]

stats, removed_examples = [], {}
def record(step, rows):
    stats.append({'step': step, 'documents': len({r[0] for r in rows}), 'pages': len(rows),
                  'words': sum(len(r[2].split()) for r in rows)})

def apply_filter(step, rows, keep_fn):
    # Run one filter, record the counts, and keep three removed pages for the audit table.
    kept, dropped = [], []
    for r in rows:
        (kept if keep_fn(r[2]) else dropped).append(r)
    removed_examples[step] = dropped[:3]
    record(step, kept)
    return kept

record('0 raw extracted (after normalising)', pages)
print(f'{len(pages):,} pages before filtering')
""")

code(r"""
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0                     # langdetect is random by default; this makes it repeatable

# ---- Filter 1: length ----------------------------------------------------------------------
MIN_WORDS = 50                               # about 3-4 sentences of real content
def long_enough(text):
    return len(text.split()) >= MIN_WORDS                             # TODO 2

# ---- Filter 2: boilerplate / table of contents -------------------------------------------------
HEADING = re.compile(r'^\d+(?:\.\d+)+\.?\s+[A-Za-z]')
BOILER_PHRASES = ('PROVIDING FEEDBACK ON', 'Legal Notice', 'MAKING OPEN SOURCE MORE INCLUSIVE', 'Table of Contents')
def not_boilerplate(text):
    lines = text.splitlines()
    toc_ratio = sum(bool(HEADING.match(l)) for l in lines) / max(1, len(lines))
    return not (toc_ratio > 0.3 or any(b in text for b in BOILER_PHRASES))

# ---- Filter 3: exact deduplication -------------------------------------------------------------
def fingerprint(text):
    norm = re.sub(r'\W+', ' ', text.lower()).strip()                 # ignore case, punctuation, spacing
    return hashlib.md5(norm.encode()).hexdigest()                     # TODO 3

def make_dedup():
    seen = set()
    def first_time(text):
        h = fingerprint(text)
        if h in seen:
            return False
        seen.add(h)
        return True
    return first_time

# ---- Filter 4: language ------------------------------------------------------------------------
def is_english(text):
    try:
        return detect(text[:2000]) == 'en'                            # TODO 4
    except Exception:                        # detect() raises on pages with no letters at all
        return False

t0 = time.time()
pages = apply_filter('1 length filter', pages, long_enough)
pages = apply_filter('2 boilerplate/TOC filter', pages, not_boilerplate)
pages = apply_filter('3 exact deduplication', pages, make_dedup())
pages = apply_filter('4 language filter (en)', pages, is_english)

stats_df = pd.DataFrame(stats)
stats_df['pages_removed'] = (-stats_df['pages'].diff()).fillna(0).astype(int)
stats_df['% of raw pages removed'] = (100 * stats_df['pages_removed'] / stats_df['pages'].iloc[0]).round(1)
stats_df['words_removed'] = (-stats_df['words'].diff()).fillna(0).astype(int)
stats_df['% of raw words removed'] = (100 * stats_df['words_removed'] / stats_df['words'].iloc[0]).round(1)
assert stats_df['pages'].is_monotonic_decreasing and stats_df['pages'].iloc[-1] > 0
stats_df.to_csv(REPORT_DIR / 'cleaning_stats.csv', index=False)

# Corpus size = the text the model trains on, so the biggest impact is measured in words removed.
biggest = stats_df.iloc[1:].sort_values('words_removed', ascending=False).iloc[0]
most_pages = stats_df.iloc[1:].sort_values('pages_removed', ascending=False).iloc[0]
RESULTS.update(raw_pages=int(stats_df.pages.iloc[0]), clean_pages=int(stats_df.pages.iloc[-1]),
               clean_words=int(stats_df.words.iloc[-1]), biggest_filter=biggest.step)
print(f'cleaning took {time.time() - t0:.0f} s')
print(f'greatest impact on corpus size: {biggest.step}: {biggest.words_removed:,} words '
      f'({biggest["% of raw words removed"]}% of the raw words), {biggest.pages_removed:,} pages')
print(f'most pages removed: {most_pages.step} ({most_pages.pages_removed:,} pages, but only {most_pages.words_removed:,} words)')
stats_df
""")

code(r"""
# Audit: what did each filter actually remove? (first 160 characters of up to 3 removed pages per filter)
audit = [{'filter': step, 'document': d, 'page': i, 'start of removed page': ' '.join(t.split())[:160]}
         for step, rows in removed_examples.items() for d, i, t in rows]
display(pd.DataFrame(audit))

fig, ax = plt.subplots(figsize=(9, 3.2))
ax.barh(stats_df['step'][::-1], stats_df['pages'][::-1], color=['#10b981', '#8b5cf6', '#06b6d4', '#3b82f6', '#94a3b8'])
for y, v in enumerate(stats_df['pages'][::-1]):
    ax.text(v, y, f' {v:,}', va='center')
ax.set_xlabel('pages remaining'); ax.set_title('Corpus size after each cleaning step')
plt.tight_layout(); plt.savefig(REPORT_DIR / 'cleaning_funnel.png', dpi=120); plt.show()
""")

code(r"""
# Save the cleaned corpus: one .txt per surviving document (deliverable 4)
corpus = collections.defaultdict(list)
for doc, i, t in pages:
    corpus[doc].append(t)
for f in CORPUS_DIR.glob('*.txt'):
    f.unlink()
for doc, ps in corpus.items():
    (CORPUS_DIR / f'{doc}.txt').write_text('\n\n'.join(ps), encoding='utf-8')

per_doc = pd.DataFrame({'raw pages': {k: len(v) for k, v in raw_docs.items()},
                        'clean pages': {k: len(v) for k, v in corpus.items()}}).fillna(0).astype(int)
per_doc['kept %'] = (100 * per_doc['clean pages'] / per_doc['raw pages']).round(0)
RESULTS['clean_documents'] = len(corpus)
print(len(corpus), 'cleaned documents saved to', CORPUS_DIR)
per_doc.sort_values('kept %')
""")

md(r"""
#### Inference: Step 1
**What we collected.** 25 official PDFs: 24 RHEL 9 guides and the Ubuntu Server guide, 39.2 MB and 4,864 pages in
total. After cleaning we kept 4,457 pages (91.6%) and about 1.08 million words, and no document was lost.
Variant 5 lists five possible sources (ITIL 4, Microsoft Endpoint Manager, ServiceNow, the RHEL admin guides and the
Ubuntu Server guide). We picked the last two because they are complete, free PDFs full of real commands and
procedures. The other three are web pages, partly behind logins, or high-level overviews. So our model is really a
Linux-server helpdesk assistant.

**Document counts.** All 25 documents survive every step (table above), because we filter pages, not whole PDFs: one
PDF is one long document, and a document stays as long as one of its pages does. So the change shows up in pages and
words, not in documents.

**Which step had the greatest impact.** The **length filter**: it removed the most pages, 223 (4.6% of the raw
pages), as the output above reports. It catches covers, blank pages, part dividers and pages that are just a figure
(the audit table shows the title page and an empty page of the system-roles guide). Measured in words the
boilerplate/TOC filter is larger (77,621 words, 6.6%, against 3,889), because the pages it drops (the legal notice and
the dot-leader contents pages in every guide) are full of text the model would otherwise learn by heart, while the
pages the length filter drops are nearly empty. Deduplication removed 51 pages and the language filter 2. The small
*Managing and monitoring security updates* guide kept only 6 of its 13 pages, because its front matter is large
compared with its content; the Ubuntu guide kept 99%.

**Residual noise and how to remove it.** Two kinds of noise are below the level these filters target. The Ubuntu
guide's footer is a page counter (*"57 of 1178"*) that differs on every page, so the repeated-line rule does not see
it, and its glossary has empty *"Work in Progress"* stubs; together about 4,900 words (0.45% of the corpus). Words
hyphenated at a line end are joined with a space ("configura- tion"), about 2,400 cases. Both are short and
infrequent next to 1.08 million words of procedures, so their effect on CPT is small. The fix is a pattern rule for
page counters and stubs, and re-joining a hyphenated word only when the whole word appears elsewhere in the same
guide (so "configuration" is joined but "rhel-system" keeps its hyphen).

**Why MIN_WORDS = 50.** 50 words is roughly three or four sentences, about the smallest amount that is real content.
With 5, title pages and figure-only pages would get through. With 300 we would throw away short but useful pages,
like the last page of a procedure or a page that is one command plus its explanation (the average cleaned page is
about 240 words).

**Near-duplicates.** Exact hashing removed 51 identical pages. Red Hat reuses the same documentation modules across
guides (the Stratis encryption page appears in both the storage and the file-systems guide), and some warning boxes
repeat inside one guide. Exact hashing misses pages that are *almost* the same, for example the same procedure for
`nmcli` and for `nmtui`, or a page that differs only in a version number. MinHash with locality-sensitive hashing on
5-word shingles would catch those (pairs above a Jaccard similarity of about 0.8) without comparing every pair. We
did not add it and list it as a limitation.

**Language filter.** We used `langdetect` with a fixed seed so the result is repeatable. It removed only 2 pages,
since the guides are all in English. The audit shows the removed pages were not another language but pages with very
little prose (mostly commands, paths or table cells), which confuse the detector. On this corpus the language filter
mostly acts as one more junk filter.
""")

# =====================================================================================
md(r"""
---
## Step 2: Tokenization and packed dataset [2 marks]

- **The model's own tokenizer is reused.** The embedding table is indexed by these exact token IDs; a new tokenizer
  would map *"firewall"* to a different number and the pretrained knowledge would no longer line up.
- **BOS / EOS** wrap every document, so document boundaries stay visible inside the packed stream.
- **Packing** concatenates all documents into one stream and cuts it into equal `BLOCK_SIZE` blocks: no padding, so every
  computed token is real text.
- **Train / eval split before packing: a contiguous 10% window of pages from every document.** Step 5 needs text the
  model never trained on. Holding out 10% of *documents* sounds natural, but the manuals differ a lot in size (the Ubuntu
  guide alone is 30% of all tokens), so 2 of 25 documents would be only ~1% of the tokens and would cover only two topics.
  Instead, each document gives up one **contiguous** run of pages worth ~10% of its tokens, at a seeded random position.
  The eval set is then ~10% of the tokens and covers every manual. The window is contiguous, so it touches training text
  only at its two edges. The split is made on whole pages before packing, so no block contains both train and eval text.
""")

code(r"""
from transformers import AutoTokenizer, AutoConfig

tok = AutoTokenizer.from_pretrained(MODEL_ID)
cfg = AutoConfig.from_pretrained(MODEL_ID)
tok.model_max_length = 10**9        # we tokenize whole manuals and chunk them ourselves; silences a length warning

# Qwen2.5's tokenizer defines no separate BOS token (tok.bos_token is None). The model config names
# <|endoftext|> as BOS, which is also the EOS token, so the same ID marks both ends of a document.
BOS_ID = tok.bos_token_id if tok.bos_token_id is not None else cfg.bos_token_id
EOS_ID = tok.eos_token_id
print('BOS:', BOS_ID, repr(tok.convert_ids_to_tokens(BOS_ID)), '| EOS:', EOS_ID, repr(tok.eos_token))
print('tokenizer vocabulary:', len(tok), '| config.vocab_size:', cfg.vocab_size)

texts = {p.stem: p.read_text(encoding='utf-8') for p in sorted(CORPUS_DIR.glob('*.txt'))}
names = sorted(texts)

# Hold out one contiguous window of pages worth ~EVAL_FRAC of each document's tokens, at a seeded position.
EVAL_FRAC = 0.10
rng = random.Random(SEED)
train_parts, eval_parts, split_rows = [], [], []
for name in names:
    doc_pages = corpus[name]                                          # the cleaned pages, in reading order
    lens = [len(x) for x in tok(doc_pages, add_special_tokens=False)['input_ids']]
    cum = np.concatenate([[0], np.cumsum(lens)])
    target = EVAL_FRAC * cum[-1]
    starts = [s for s in range(len(doc_pages)) if cum[-1] - cum[s] >= target]
    s = rng.choice(starts)
    e = int(np.searchsorted(cum, cum[s] + target))                    # first page end that reaches the target
    e = max(e, s + 1)
    before, window, after = doc_pages[:s], doc_pages[s:e], doc_pages[e:]
    eval_parts.append('\n\n'.join(window))
    train_parts += ['\n\n'.join(part) for part in (before, after) if part]   # two separate training segments
    split_rows.append({'document': name, 'pages': len(doc_pages), 'tokens': int(cum[-1]), 'eval pages': f'{s + 1}–{e}',
                       'eval % of tokens': round(100 * (cum[e] - cum[s]) / cum[-1], 1)})
split_df = pd.DataFrame(split_rows)
print(f'{len(names)} documents · {len(train_parts)} training segments · {len(eval_parts)} held-out windows '
      f'(one per document) · eval share per document {split_df["eval % of tokens"].min()}–'
      f'{split_df["eval % of tokens"].max()}% of its tokens')
split_df
""")

code(r"""
def doc_to_ids(text):
    ids = tok(text, add_special_tokens=False)['input_ids']            # TODO 5: no automatic special tokens...
    return [BOS_ID] + ids + [EOS_ID]                                  # ...we add BOS/EOS ourselves

def pack(id_lists, block_size):
    stream = [t for ids in id_lists for t in ids]                     # TODO 6: one flat token stream
    blocks = [stream[i:i + block_size]                                # TODO 7: equal blocks, leftover dropped
              for i in range(0, len(stream) - block_size + 1, block_size)]
    return blocks, len(stream)

t0 = time.time()
train_ids = [doc_to_ids(t) for t in train_parts]                     # each segment gets its own BOS ... EOS
eval_ids  = [doc_to_ids(t) for t in eval_parts]
train_blocks, train_tokens = pack(train_ids, BLOCK_SIZE)
eval_blocks,  eval_tokens  = pack(eval_ids,  BLOCK_SIZE)
# The eval windows are packed in document order; shuffle the blocks (seeded) so that the first N blocks, which the
# smaller profiles and the in-training evaluation use, still sample every manual.
random.Random(SEED).shuffle(eval_blocks)

assert train_ids[0][0] == BOS_ID and train_ids[0][-1] == EOS_ID
assert all(len(b) == BLOCK_SIZE for b in train_blocks + eval_blocks)
assert train_tokens // BLOCK_SIZE == len(train_blocks)
eval_share = 100 * eval_tokens / (train_tokens + eval_tokens)
assert 8 <= eval_share <= 12, eval_share                              # the held-out set really is ~10% of the tokens

pd.DataFrame({'input_ids': train_blocks}).to_parquet(DATA_DIR / f'cpt_train_{BLOCK_SIZE}.parquet')
pd.DataFrame({'input_ids': eval_blocks}).to_parquet(DATA_DIR / f'cpt_eval_{BLOCK_SIZE}.parquet')

# How much compute would padding have wasted? Pad every cleaned page to BLOCK_SIZE (long pages take several blocks).
page_lens = [len(x) for x in tok([t for _, _, t in pages], add_special_tokens=False)['input_ids']]
padded_slots = sum(math.ceil(n / BLOCK_SIZE) * BLOCK_SIZE for n in page_lens)
padding_waste = 100 * (1 - sum(page_lens) / padded_slots)

all_lens = split_df['tokens'].tolist()                               # whole documents (pages' tokens, without BOS/EOS)
words = sum(len(t.split()) for t in texts.values())
tok_stats = pd.DataFrame([
    ['total tokens (train + eval)', f'{train_tokens + eval_tokens:,}'],
    ['  of which train / eval', f'{train_tokens:,} / {eval_tokens:,}'],
    ['average document length (tokens)', f'{np.mean(all_lens):,.0f}'],
    ['shortest / longest document (tokens)', f'{min(all_lens):,} / {max(all_lens):,}'],
    ['tokens per word', f'{(train_tokens + eval_tokens) / words:.2f}'],
    [f'packed train sequences ({BLOCK_SIZE} tokens)', f'{len(train_blocks):,}'],
    [f'packed eval sequences ({BLOCK_SIZE} tokens)', f'{len(eval_blocks):,}'],
    ['held-out share of tokens', f'{eval_share:.1f}%'],
    ['tokens dropped as leftover', (train_tokens % BLOCK_SIZE) + (eval_tokens % BLOCK_SIZE)],
    ['average cleaned page length (tokens)', f'{np.mean(page_lens):.0f}'],
    ['compute wasted if each page were padded instead', f'{padding_waste:.1f}%'],
], columns=['metric', 'value'])
tok_stats.to_csv(REPORT_DIR / 'tokenization_stats.csv', index=False)
RESULTS.update(total_tokens=train_tokens + eval_tokens, train_tokens=train_tokens, eval_tokens=eval_tokens,
               avg_doc_tokens=round(float(np.mean(all_lens))), train_blocks=len(train_blocks),
               eval_blocks=len(eval_blocks), eval_token_pct=round(eval_share, 1), padding_waste_pct=round(padding_waste, 1))
print(f'tokenized and packed in {time.time() - t0:.0f} s')

# Free about 1 GB of Python lists before the model is loaded: training reads its blocks back from Parquet,
# and B1/B3 only need the cleaned texts in `texts`.
del train_ids, eval_ids, train_blocks, eval_blocks, train_parts, eval_parts, page_lens, pages, raw_docs, corpus
gc.collect()
tok_stats
""")

md(r"""
#### Inference: Step 2
**Numbers.** The cleaned corpus has 1,848,761 tokens. The average document is 73,838 tokens, from 1,571 (the
security-updates guide) up to 553,477 (the Ubuntu guide, about 30% of everything). Packing gives 3,238 training
blocks and 372 held-out blocks of 512 tokens, with only 441 tokens left over. We get 1.72 tokens per word, more than
normal English (around 1.3), because paths and option names like `/etc/NetworkManager/system-connections` break into
many small pieces.

**Why we reuse the model's tokenizer.** The embedding table is indexed by this tokenizer's IDs: row 12,345 means one
particular string. A new tokenizer would give those rows to different strings, and everything the model learned in
pre-training would point at the wrong text. CPT continues the original training, so the input has to use the same
vocabulary.

**Packing vs padding.** With padding, every page would be filled up to 512 tokens with pad tokens. Those positions
still cost compute but are masked out of the loss. Our average page is 414 tokens, so padding would have wasted
about 31.5% of the compute. Packing puts all documents into one stream and cuts it into full blocks, so every token
we compute is real text.

**BOS and EOS are the same token.** That is fine. At a boundary the model only needs a marker that says "one document
ended, another starts", and Qwen2.5 was pre-trained with `<|endoftext|>` as exactly that marker. One limitation of
simple packing: attention is not blocked at the boundary, so a block can look across two documents. This is normal
for CPT, and the separator teaches the model to ignore the text before it.

**Why 512 when the model supports 32K.** Attention cost grows with the square of the length: 2,048 tokens costs 16
times more attention than 512, and 32K would not fit on a 16 GB T4 for training at all. 512 is already longer than our
average page, and the knowledge we care about (commands, options, steps) is local, so a longer context would add
little. At 32,768 tokens per block the whole corpus would also make only about 56 training blocks (1.85M ÷ 32,768),
so one epoch would be only a handful of optimizer steps.

**Train/eval split.** Holding out 10% of whole documents gave only 2 small guides (under 1% of the tokens), which is
too noisy and covers 2 of 25 topics. So we held out one contiguous window of pages worth about 10% of each document,
at a seeded random position. Result: 372 eval blocks, 10.3% of the tokens, and every guide represented (10.0–13.0% of
each). The split is done on whole pages before packing, so no block mixes training and held-out text.
""")

# =====================================================================================
md(r"""
---
## Step 3: Model loading and architecture inspection [2 marks]

**Precision.** The assignment suggests bfloat16 on a T4. Two facts change that choice: a T4 has no native bf16, and if the
*stored weights* are bf16, tiny updates at a 2e-5 learning rate are rounded away. A 0.5B model fits comfortably in fp32
(2 GB), so the weights stay fp32 everywhere. On an Ampere-or-newer GPU, Step 4 adds `bf16=True` **mixed precision**, which
computes in bf16 but keeps fp32 master weights: fast *and* numerically safe.
**Gradient checkpointing** (switched on right after loading) recomputes activations during the backward pass instead of storing them,
trading roughly 30% more compute for far less memory.
""")

code(r"""
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32).to(DEVICE)
model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})   # saves activation memory in Step 4
print('gradient checkpointing enabled:', model.is_gradient_checkpointing)

trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)      # TODO 8
total = sum(p.numel() for p in model.parameters())                             # parameters() counts tied weights once
emb = model.get_input_embeddings().weight
print(f'trainable parameters: {trainable:,} (of {total:,} total)')

c = model.config
arch = {
    'decoder layers (num_hidden_layers)': c.num_hidden_layers,
    'attention heads (num_attention_heads)': c.num_attention_heads,
    'key/value heads (num_key_value_heads, GQA)': c.num_key_value_heads,
    'hidden size (hidden_size)': c.hidden_size,
    'head dimension (hidden_size / heads)': c.hidden_size // c.num_attention_heads,
    'FFN size (intermediate_size)': c.intermediate_size,
    'max context (max_position_embeddings)': c.max_position_embeddings,
    'vocab size (config.vocab_size)': c.vocab_size,
    'tied input/output embeddings': c.tie_word_embeddings,
    'embedding parameters (share of total)': f'{emb.numel():,} ({100 * emb.numel() / total:.1f}%)',
}
display(pd.DataFrame(arch.items(), columns=['property', 'value']))

lm_head_out = model.lm_head.weight.shape[0]                                    # TODO 9: rows = output scores
assert lm_head_out == c.vocab_size, 'lm_head must output one score per vocabulary entry'
tied = model.lm_head.weight.data_ptr() == emb.data_ptr()
print(f'lm_head weight shape {tuple(model.lm_head.weight.shape)}: {lm_head_out:,} scores = config.vocab_size (matches) '
      f'(tokenizer uses {len(tok):,}; {lm_head_out - len(tok):,} padded rows) · shares memory with the input embedding: {tied}')
assert trainable > 400_000_000

# What full fine-tuning costs in memory (fp32 weights + fp32 gradients + two AdamW moment buffers)
gb = lambda n_bytes: f'{n_bytes / 1e9:.1f} GB'
display(pd.DataFrame([['weights (fp32)', gb(4 * total)], ['gradients (fp32)', gb(4 * trainable)],
                      ['AdamW states (2 × fp32)', gb(8 * trainable)], ['total before activations', gb(16 * trainable)]],
                     columns=['full fine-tuning memory', 'size']))
RESULTS.update(trainable_params=trainable, layers=c.num_hidden_layers, heads=c.num_attention_heads,
               kv_heads=c.num_key_value_heads, hidden=c.hidden_size, head_dim=c.hidden_size // c.num_attention_heads,
               vocab=c.vocab_size, lm_head_out=lm_head_out)
""")

code(r"""
IM_END = tok.convert_tokens_to_ids('<|im_end|>')

@torch.no_grad()
def generate(m, prompt, max_new_tokens=None, chat=False, tokenizer=None):
    # chat=False: raw continuation (base and CPT models). chat=True: wrap in the chat template (Part B).
    # Greedy decoding (do_sample=False) makes every comparison in this notebook repeatable.
    t = tokenizer or tok
    m.eval()
    if chat:
        msgs = [{'role': 'system', 'content': SYSTEM_PROMPT}, {'role': 'user', 'content': prompt}]
        text = t.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    else:
        text = prompt
    enc = t(text, return_tensors='pt').to(m.device)
    out = m.generate(**enc, max_new_tokens=max_new_tokens or P['gen_tokens'], do_sample=False,
                     repetition_penalty=1.1, eos_token_id=[t.eos_token_id, IM_END], pad_token_id=t.eos_token_id)
    return t.decode(out[0, enc['input_ids'].shape[1]:], skip_special_tokens=True).strip()

t0 = time.time()
baseline = pd.DataFrame({'prompt': DOMAIN_PROMPTS, 'base_model_output': [generate(model, p) for p in DOMAIN_PROMPTS]})
baseline.to_csv(REPORT_DIR / 'baseline_outputs.csv', index=False)
print(f'3 baseline generations in {time.time() - t0:.0f} s')
baseline
""")

md(r"""
#### Inference: Step 3
**Parameters and architecture.** Qwen2.5-0.5B has 494,032,768 parameters, all trainable, because CPT updates every
weight. From the config: 24 decoder layers, 14 attention heads but only 2 key/value heads (grouped-query attention:
7 query heads share each KV head, which makes the KV cache 7 times smaller), hidden size 896, head dimension 64
(896 / 14), FFN size 4,864 and a 32,768-token context.

**lm_head check.** The output layer has shape (151,936 × 896), one score per entry of `config.vocab_size` = 151,936,
so it matches. The tokenizer only uses 151,665 IDs; the other 271 rows are padding. 151,936 = 128 × 1,187, which keeps
the biggest matrix multiply in the model aligned to how GPU kernels split work, and leaves room for new special tokens.
The cost is tiny (271 × 896 weights).

**Tied embeddings.** The input embedding and the lm_head share one matrix of 136,134,656 parameters, 27.6% of the
model. Untied it would add another 545 MB of fp32 weights, and roughly 2.2 GB more during full training once gradients
and AdamW states are counted. Small models gain the most from tying because the vocabulary matrix is such a big part
of them.

**Precision.** This run used a **Tesla T4** (16 GB), so the weights stay in **fp32** (2.0 GB) and training runs in
fp32 too. The brief suggests bf16 on a T4, but a T4 has no native bf16 (the setup cell shows `bf16 supported: False`),
and weights stored in bf16 would round away the very small updates a 2e-5 learning rate makes. On a GPU with bf16
(A100) the notebook switches to bf16 *mixed precision* automatically and keeps fp32 weights. Full fine-tuning needs
about 7.9 GB before activations (weights, gradients and two AdamW states), which fits on the T4 with gradient
checkpointing and a micro-batch of 2.

**Baseline answers (before CPT).** The base model mostly continues the text instead of answering. For prompts 1 and 3
it first writes the rest of a forum post as if it were the person asking ("I have tried the following commands ...
What am I doing wrong?"). Its commands are a mix of right and wrong:
- firewalld: `firewall-cmd --permanent --add-port=8080/tcp` and then `firewall-cmd --reload` is correct, but it then
  says to edit a file that does not exist.
- nmcli: `nmcli device ipv4 address <interface> <address>` is not valid syntax. The real way is
  `nmcli connection modify <profile> ipv4.addresses 192.0.2.1/24 ipv4.method manual`, then `nmcli connection up <profile>`.
- dnf: `dnf list installed | grep <file>` only searches package names of installed packages, so it does not answer
  the question. The right command is `dnf provides <file>`.

So the base model knows general Linux and writes like a Q&A forum, but its specific commands cannot be trusted. These
outputs are saved in `baseline_outputs.csv` and compared again in Step 5.
""")

# =====================================================================================
md(r"""
---
## Step 4: CPT training loop and loss analysis [2 marks]

The CPT objective is plain next-token prediction, the same objective the model was pre-trained with (teacher forcing).
So **the labels are the input IDs**; the model shifts them internally so that position *t* is scored on token *t+1*.

**Hyperparameters.** Peak learning rate **2e-5** with a short **warmup** and **cosine decay** (re-warm, then re-decay):
small enough to adapt to the domain without erasing general knowledge. Effective batch = 16 sequences
(8,192 tokens) per optimizer step, reached with gradient accumulation. Weight decay 0.01 and gradient clipping at 1.0
guard against spikes. A slice of the held-out blocks (drawn from every manual) is evaluated during training to watch generalisation, not only the training loss.
""")

code(r"""
from transformers import Trainer, TrainingArguments, TrainerCallback, default_data_collator

class PackedDataset(torch.utils.data.Dataset):
    # Serves fixed-length packed blocks. Labels equal the inputs: next-token prediction.
    def __init__(self, parquet_path, limit=None):
        self.blocks = pd.read_parquet(parquet_path)['input_ids'].tolist()[:limit]
    def __len__(self):
        return len(self.blocks)
    def __getitem__(self, i):
        ids = torch.tensor(self.blocks[i], dtype=torch.long)
        return {'input_ids': ids,                                     # TODO 10
                'attention_mask': torch.ones_like(ids),               # packed blocks contain no padding
                'labels': ids.clone()}

class LossRecorder(TrainerCallback):
    # The Trainer calls on_log after every logging step and after every evaluation.
    def __init__(self):
        self.steps, self.losses, self.lrs = [], [], []
        self.eval_steps, self.eval_losses = [], []
    def on_log(self, args, state, control, logs=None, **kwargs):
        logs = logs or {}
        if 'loss' in logs:                                            # TODO 11
            self.steps.append(state.global_step)
            self.losses.append(logs['loss'])
            self.lrs.append(logs.get('learning_rate'))
        if 'eval_loss' in logs:
            self.eval_steps.append(state.global_step)
            self.eval_losses.append(logs['eval_loss'])

train_ds = PackedDataset(DATA_DIR / f'cpt_train_{BLOCK_SIZE}.parquet')
eval_ds = PackedDataset(DATA_DIR / f'cpt_eval_{BLOCK_SIZE}.parquet', limit=P['cpt_eval_blocks'])
sample = train_ds[0]
assert set(sample) == {'input_ids', 'attention_mask', 'labels'} and torch.equal(sample['labels'], sample['input_ids'])
print(f'{len(train_ds):,} training sequences · {len(eval_ds)} held-out sequences monitored during training')
""")

code(r"""
BATCH, ACCUM = P['cpt_batch_accum']
steps_per_epoch = math.ceil(len(train_ds) / (BATCH * ACCUM))
MAX_STEPS = P['cpt_max_steps']                       # -1 = one full epoch (full profile)
total_steps = steps_per_epoch if MAX_STEPS < 0 else min(MAX_STEPS, steps_per_epoch)
eval_every = max(1, total_steps // P['cpt_eval_points'])
warmup = max(1, round(0.05 * total_steps))
print(f'{steps_per_epoch} steps per epoch · running {total_steps} steps · micro-batch {BATCH} × accumulation {ACCUM} '
      f'= {BATCH * ACCUM} sequences/step · warmup {warmup} · evaluation every {eval_every} steps · optimizer {P["cpt_optim"]}')

seed_everything()
model.config.use_cache = False                       # the KV cache is for generation, not training
args = TrainingArguments(
    output_dir=str(RUN_DIR / 'cpt_trainer'),
    per_device_train_batch_size=BATCH, per_device_eval_batch_size=BATCH,
    gradient_accumulation_steps=ACCUM,
    num_train_epochs=1, max_steps=total_steps,
    learning_rate=P['cpt_lr'], lr_scheduler_type='cosine', warmup_steps=warmup,
    weight_decay=0.01, max_grad_norm=1.0, optim=P['cpt_optim'],
    logging_steps=1,                                  # loss at every optimizer step for the curve
    eval_strategy='steps', eval_steps=eval_every, prediction_loss_only=True,
    save_strategy='no',
    bf16=BF16_OK,                                     # mixed precision only where the GPU supports it
    gradient_checkpointing=True, gradient_checkpointing_kwargs={'use_reentrant': False},
    dataloader_pin_memory=DEVICE == 'cuda',
    report_to='none', seed=SEED,
)
recorder = LossRecorder()
trainer = Trainer(model=model, args=args, train_dataset=train_ds, eval_dataset=eval_ds,
                  data_collator=default_data_collator, callbacks=[recorder])

trainer.evaluate()                                    # step-0 held-out loss = the pretrained starting point
t0 = time.time()
trainer.train()
train_minutes = (time.time() - t0) / 60
tokens_seen = min(total_steps * BATCH * ACCUM, len(train_ds)) * BLOCK_SIZE   # the epoch's last step is partial
print(f'training time: {train_minutes:.1f} min on {GPU_NAME if DEVICE == "cuda" else "CPU"} · '
      f'{tokens_seen:,} tokens · {tokens_seen / (train_minutes * 60):,.0f} tokens/s')
pd.DataFrame(trainer.state.log_history).to_csv(REPORT_DIR / 'cpt_log_history.csv', index=False)
assert len(recorder.losses) > 0
""")

code(r"""
losses = np.array(recorder.losses)
smooth = pd.Series(losses).rolling(min(10, max(2, len(losses) // 5)), min_periods=1).mean()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4), gridspec_kw={'width_ratios': [2.2, 1]})
ax1.plot(recorder.steps, losses, alpha=.35, label='training loss per step')
ax1.plot(recorder.steps, smooth, lw=2, label='moving average')
ax1.plot(recorder.eval_steps, recorder.eval_losses, 'o-', color='#ef4444', label='held-out loss')
ax1.set_xlabel('optimizer step'); ax1.set_ylabel('cross-entropy loss'); ax1.set_title('CPT loss')
ax1.grid(alpha=.3); ax1.legend()
ax2.plot(recorder.steps, recorder.lrs, color='#8b5cf6')
ax2.set_xlabel('optimizer step'); ax2.set_title('learning rate (warmup + cosine)'); ax2.grid(alpha=.3)
plt.tight_layout(); plt.savefig(REPORT_DIR / 'cpt_loss_curve.png', dpi=120); plt.show()

# plateau marker: first step where the moving average is within 5% of its final value
plateau = next(s for s, v in zip(recorder.steps, smooth) if v <= smooth.iloc[-1] * 1.05)
cpt_summary = {
    'first training loss': round(float(losses[0]), 3),
    'last 10-step mean training loss': round(float(losses[-10:].mean()), 3),
    'held-out loss before → after': f'{recorder.eval_losses[0]:.3f} → {recorder.eval_losses[-1]:.3f}',
    'plateau (within 5% of final) from step': plateau, 'steps': total_steps,
    'training minutes': round(train_minutes, 1), 'tokens seen': tokens_seen,
}
if losses[0] > 8:
    print('Warning: the starting loss is close to ln(vocab) ≈ 11.9: the weights look randomly initialised. Re-check Step 3.')
RESULTS.update(cpt_first_loss=cpt_summary['first training loss'], cpt_last_loss=cpt_summary['last 10-step mean training loss'],
               cpt_eval_loss_before=round(recorder.eval_losses[0], 3), cpt_eval_loss_after=round(recorder.eval_losses[-1], 3),
               cpt_plateau_step=plateau, cpt_steps=total_steps, cpt_minutes=round(train_minutes, 1))
pd.DataFrame(cpt_summary.items(), columns=['CPT run', 'value'])
""")

code(r"""
# Save the CPT checkpoint and tokenizer for Step 5 and Part B, then free the training memory.
model.config.use_cache = True
model.save_pretrained(CPT_DIR)
tok.save_pretrained(CPT_DIR)
save_json(cpt_summary, CPT_DIR / 'cpt_training_summary.json')
print('saved CPT model to', CPT_DIR, '-', round(sum(f.stat().st_size for f in CPT_DIR.glob('*')) / 1e9, 2), 'GB')

del trainer, model
gc.collect()
if DEVICE == 'cuda':
    torch.cuda.empty_cache()
""")

md(r"""
#### Inference: Step 4
**Starting loss.** The first training loss was 2.352, and the held-out loss before any update was 2.322. A model with
random weights would start near ln(151,936) ≈ 11.9, because it spreads its guesses evenly over the whole vocabulary.
Starting at about 2.35 means the pretrained weights loaded correctly: the model already gives the right next token
roughly a 9.5% chance on average.

**Curve and plateau.** The per-step training loss is noisy (between 1.56 and 2.41), because every step mixes 16 blocks
from different manuals. The smoothed curve falls to 1.841 (mean of the last 10 steps). The held-out loss on 64 blocks,
checked every 20 steps, went down steadily: 2.322 → 2.120 (step 20) → 2.017 (60) → 1.956 (100) → 1.924 (140) →
1.910 (180) → 1.909 (203). The smoothed training loss is within 5% of its final value from step 121. After step 120 the
held-out loss improved by only 0.03, against 0.38 before it. That is the plateau: one pass at this learning rate has
taught most of what it can, and what remains is mostly text nobody can predict (names, numbers, values). Training loss
(1.84) and held-out loss (1.91) stay close and the held-out loss never went up, so we saw no sign of overfitting during this one epoch.

**Hyperparameters.**
- Peak learning rate 2e-5. CPT changes all 494M weights, so a large rate would overwrite general knowledge. 2e-5 still
  cut the held-out loss by 0.41 in one epoch, while general-English perplexity went up by about 11% (Step 5).
- 10 warmup steps (5%), then cosine decay to zero. AdamW starts with empty moment estimates, so the first updates are
  badly scaled; ramping up avoids an early spike.
- 203 steps = one epoch over 3,238 blocks at 16 blocks (8,192 tokens) per step, about 1.66M tokens, each seen once.
  The plateau shows a second epoch would add little and would increase forgetting. Weight decay 0.01, gradient
  clipping at 1.0.
- Clipping was active on every step: the gradient norm stayed between 4.0 and 7.0, above the limit of 1.0, so every
  update was scaled down. That works as an extra brake and is one reason the curve has no spikes.

**If the loss had spiked**, we would lower the peak learning rate to 1e-5, make the warmup longer (about 10% of the
steps), and look at the per-block losses for a bad block such as a page of numbers.

**Time and hardware.** 35.1 minutes on a **Tesla T4** (Google Colab), fp32, gradient checkpointing, micro-batch 2 ×
gradient accumulation 8 (the same 16 blocks per step), about 790 tokens per second. The CPT model and its tokenizer are saved in
`runs/full/cpt_model/` (1.99 GB).
""")

# =====================================================================================
md(r"""
---
## Step 5: Evaluation: perplexity and catastrophic forgetting [2 marks]

### 5A. Domain perplexity
**Perplexity (PPL) = e^(mean cross-entropy loss)**: the model is as unsure as if it were choosing uniformly among PPL
tokens. Lower is better. It is computed on the held-out ~10% of tokens (one contiguous window per manual) with no gradients and no training.

Two additions make the comparison trustworthy:
- a **95% bootstrap confidence interval**, computed by resampling the held-out blocks, so a difference can be judged against noise;
- a **general-English perplexity** on WikiText-2, which measures forgetting quantitatively alongside the three prompts in 5B.

The models are loaded **one at a time**, so this step fits a 16 GB T4 or a laptop.
""")

code(r"""
@torch.no_grad()
def block_losses(m, blocks, batch_size):
    # Mean next-token cross-entropy for every block (all blocks have equal length, so the mean of these = token mean).
    m.eval()
    out = []
    for i in range(0, len(blocks), batch_size):
        x = torch.tensor(blocks[i:i + batch_size], device=m.device)
        logits = m(input_ids=x).logits[:, :-1].float()
        target = x[:, 1:]
        ce = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.size(-1)), target.reshape(-1),
                                               reduction='none').view(target.shape)
        out.extend(ce.mean(dim=1).tolist())
    return np.array(out)

def perplexity(losses):
    mean_loss = float(np.mean(losses))                                # TODO 12
    ppl = math.exp(mean_loss)
    return ppl, mean_loss

def bootstrap_ppl_ci(losses, n=2000, seed=SEED):
    rng = np.random.default_rng(seed)
    means = rng.choice(losses, size=(n, len(losses)), replace=True).mean(axis=1)
    return math.exp(np.percentile(means, 2.5)), math.exp(np.percentile(means, 97.5))

def general_blocks(n_blocks):
    # WikiText-2 test split = general encyclopaedic English, packed exactly like the domain data.
    try:
        ds = datasets.load_dataset('Salesforce/wikitext', 'wikitext-2-raw-v1', split='test')
    except Exception as e:
        print('WikiText-2 unavailable, skipping the general-English perplexity:', e)
        return []
    ids = tok('\n'.join(t for t in ds['text'] if t.strip()), add_special_tokens=False)['input_ids']
    return [ids[i:i + BLOCK_SIZE] for i in range(0, len(ids) - BLOCK_SIZE + 1, BLOCK_SIZE)][:n_blocks]

def load_lm(path):
    return AutoModelForCausalLM.from_pretrained(path, dtype=torch.float32).to(DEVICE)

def release_memory():
    # Call after `del model`: returns freed memory to the OS / GPU before the next model loads.
    gc.collect()
    if DEVICE == 'cuda':
        torch.cuda.empty_cache()

eval_blocks = pd.read_parquet(DATA_DIR / f'cpt_eval_{BLOCK_SIZE}.parquet')['input_ids'].tolist()[:P['ppl_max_blocks']]
gen_blocks = general_blocks(P['general_ppl_blocks'])
print(f'{len(eval_blocks)} held-out domain blocks · {len(gen_blocks)} general-English blocks')

t0 = time.time()
evals = {}
for name, path in [('base', MODEL_ID), ('cpt', CPT_DIR)]:
    m = load_lm(path)
    evals[name] = {
        'domain': block_losses(m, eval_blocks, P['ppl_batch']),
        'general': block_losses(m, gen_blocks, P['ppl_batch']) if gen_blocks else np.array([]),
        'general_out': [generate(m, p, max_new_tokens=30) for p in GENERAL_PROMPTS],
        # the base model's domain answers were already generated in Step 3 (greedy, so identical)
        'domain_out': baseline['base_model_output'].tolist() if name == 'base' else [generate(m, p) for p in DOMAIN_PROMPTS],
    }
    del m
    release_memory()
print(f'evaluation took {(time.time() - t0) / 60:.1f} min')

base_ppl, base_loss = perplexity(evals['base']['domain'])
cpt_ppl,  cpt_loss  = perplexity(evals['cpt']['domain'])
ppl_drop = 100 * (base_ppl - cpt_ppl) / base_ppl                       # TODO 13
assert abs(base_ppl - math.exp(base_loss)) < 1e-6

rows = []
for name in ['base', 'cpt']:
    ppl, loss = perplexity(evals[name]['domain'])
    lo, hi = bootstrap_ppl_ci(evals[name]['domain'])
    g = perplexity(evals[name]['general'])[0] if len(evals[name]['general']) else float('nan')
    rows.append([{'base': 'base model', 'cpt': 'CPT model'}[name], round(loss, 3), round(ppl, 2), f'{lo:.2f} – {hi:.2f}', round(g, 2)])
ppl_table = pd.DataFrame(rows, columns=['model', 'domain eval loss', 'domain PPL', 'domain PPL 95% CI', 'general-English PPL (WikiText-2)'])
ppl_table.to_csv(REPORT_DIR / 'perplexity.csv', index=False)

improved = float(np.mean(evals['cpt']['domain'] < evals['base']['domain']) * 100)
gen_change = (100 * (perplexity(evals['cpt']['general'])[0] / perplexity(evals['base']['general'])[0] - 1)
              if gen_blocks else float('nan'))
RESULTS.update(base_ppl=round(base_ppl, 3), cpt_ppl=round(cpt_ppl, 3), ppl_drop_pct=round(ppl_drop, 1),
               blocks_improved_pct=round(improved, 1), general_ppl_change_pct=round(gen_change, 1))
print(f'Domain perplexity: {base_ppl:.2f} → {cpt_ppl:.2f} = {ppl_drop:.1f}% reduction (typical successful CPT: 10–40%)')
print(f'CPT has lower loss on {improved:.0f}% of held-out blocks · general-English perplexity change: {gen_change:+.1f}%')
ppl_table
""")

code(r"""
# The 3 domain prompts: base vs CPT, side by side (raw continuation, no chat template yet)
baseline['cpt_model_output'] = evals['cpt']['domain_out']
baseline.to_csv(REPORT_DIR / 'baseline_vs_cpt_outputs.csv', index=False)
baseline
""")

md(r"""
### 5B. Catastrophic forgetting check
Three general prompts unrelated to Linux, answered by both models. A small rule checks whether each answer still
contains the expected fact; the outputs are printed in full so the verdict can be confirmed by reading them.
A prompt is **Degraded** only if the base model got the fact and the CPT model lost it.
""")

code(r"""
EXPECTED = {
    GENERAL_PROMPTS[0]: ['paris'],
    GENERAL_PROMPTS[1]: ['100', '212'],                                    # °C or °F
    GENERAL_PROMPTS[2]: ['299', '300,000', '300 000', '3 x 10', '3×10', '3 × 10', '186,'],
}
has_fact = lambda prompt, text: any(k in text.lower() for k in EXPECTED[prompt])

forget = pd.DataFrame({'prompt': GENERAL_PROMPTS,
                       'base_model': evals['base']['general_out'],
                       'cpt_model': evals['cpt']['general_out']})
forget['base has fact'] = [has_fact(p, o) for p, o in zip(forget.prompt, forget.base_model)]
forget['cpt has fact'] = [has_fact(p, o) for p, o in zip(forget.prompt, forget.cpt_model)]
forget['verdict'] = ['Degraded' if b and not c else 'Retained'          # TODO 14
                     for b, c in zip(forget['base has fact'], forget['cpt has fact'])]
assert set(forget['verdict']) <= {'Retained', 'Degraded'}
forget.to_csv(REPORT_DIR / 'forgetting_check.csv', index=False)
RESULTS['forgetting_verdicts'] = dict(zip(forget.prompt, forget.verdict))
forget
""")

md(r"""
#### Inference: Step 5
**Perplexity.** On all 372 held-out blocks (pages the model never trained on, from all 25 guides) the base model scores
**10.57** (95% CI 10.10–11.06) and the CPT model **6.95** (95% CI 6.61–7.29): a **34.2% reduction**, inside the expected
10–40% range and towards the top of it. The confidence intervals do not overlap, and the CPT model has a lower loss on
99% of the blocks, so the gain is spread across all guides. The drop is large because the corpus is
narrow and regular: one vendor's writing style, the same Prerequisites / Procedure / Verification layout everywhere,
repeated command patterns and example IP ranges (192.0.2.x). The held-out pages come from the same manuals, so part
of the gain is simply learning that style.

**Base vs CPT on the 3 domain prompts.** The CPT model now writes like Red Hat documentation: it answers prompts 1 and 2
directly instead of first writing a forum question, and uses `#` root prompts and a "Verification" step.
- nmcli: real syntax this time, `nmcli connection modify <connection_name> ipv4.addresses "192.0.2.1/30"`, then
  `ipv6.addresses` and `ipv4.gateway`, all valid properties, where the base model invented `nmcli device ipv4 address`.
  It still leaves out `ipv4.method manual` and `nmcli connection up`.
- firewalld: the two real commands are right (`firewall-cmd --permanent --add-port=8080/tcp`, then `firewall-cmd
  --reload`), but it first tells the user to edit `/etc/firewall.conf` with `vi`, a file firewalld does not have.
- dnf: it invents a `--list-contents` option (`sudo dnf --list-contents /etc/passwd`), with made-up output. The right
  command is `dnf provides <file>`.

CPT clearly taught the style and the vocabulary, and the facts only partly.

**Forgetting.** All three general facts were **Retained**: Paris, 100 °C (the CPT model even dropped the base model's
wrong "ice melts at −30 °F") and 300,000 km/s. The numbers show a small, real cost: WikiText-2 perplexity (200 blocks)
went from 16.86 to 18.65 (**+10.6%**). There is also visible domain drift: after "Paris." the CPT model continues with
"1. Open the terminal in your browser". Forgetting stayed mild because the learning rate was low (2e-5), we trained one
epoch of 203 steps (about 1.7M tokens, tiny next to pre-training), the learning rate decayed to zero, and every update
was clipped.

**If it had degraded**, we would (1) lower the learning rate or train fewer steps, or (2) use replay: mix 5–20% general
text (for example WikiText) into the CPT data so general English keeps being practised. Training CPT through LoRA,
which freezes the base weights, is a third option.

**Why lower perplexity does not mean better answers.** Perplexity measures how well the model predicts the next token
of manual text, so it rewards writing like the manual. Answering a question needs more: noticing it is a question,
replying as an assistant, picking the right procedure and stopping. A fluent but invented option such as
`--list-contents` costs almost nothing in perplexity, because it looks exactly like manual text. Teaching the
answering behaviour is what Part B is for.
""")

# =====================================================================================
md(r"""
---
# PART B: Instruction fine-tuning with QLoRA

## B1: Instruction dataset creation [2 marks]

**Method: synthetic generation with an open instruct model, then rule-based quality filters.**

1. **Passages.** Each of the 25 cleaned documents is cut into ~300-word passages at paragraph breaks. Passages that are
   mostly code, tables or lists are skipped. We take evenly spaced passages from every document (more from the
   Ubuntu guide, which is 30% of the corpus), so the questions cover all sources.
2. **Generation.** `Qwen/Qwen2.5-7B-Instruct` (or `Qwen2.5-3B-Instruct` on a 16 GB GPU such as a T4; open weights,
   runs on our own GPU, no API key, no data leaves the notebook) reads one passage at a time and writes 3 pairs: one **factual**, one **procedural** and one **comparative**
   question. The exact prompt is printed below the code. It contains the required line *"Each response must be a
   concise 1–3 sentence answer in your own words. Do not copy text verbatim."*
3. **Filters (in code, every rule counted).** Valid JSON and question type; response **at least 30 words** and at most
   3 sentences; **not lifted**: no run of 10 or more words copied from the passage; **grounded**: every file path and
   command option in the response appears in the passage; no duplicate questions; **no question type above 40%**, so
   the three types stay balanced; and **no question opening (first two words) above 20%** of the dataset. Openings
   over the limit are flagged and trimmed.
4. **Spot-check.** 15 random pairs are printed for the team to review by hand.

Model `Qwen2.5-0.5B` (the one we fine-tune) never writes its own training data. The generator is a separate, larger model.
""")

code(r"""
GEN_PROMPT = '''Read the documentation passage below from the {doc}. Write exactly 3 question-answer pairs based ONLY on this passage:
1. a factual question (what something is, or what it does),
2. a procedural question (how to do a task, with the exact command or file from the passage),
3. a comparative question (the difference between two options, commands, tools or approaches in the passage).
Write each question the way a system administrator would ask an IT helpdesk, in your own words. Do not start two questions with the same words.
Each response must be a concise 1–3 sentence answer in your own words. Do not copy text verbatim.
Each response must be 2 or 3 sentences and 35 to 60 words long: first answer the question directly, then add one sentence of useful detail from the passage (why it matters, a related option, or what to check).
Use only commands, options and file paths that appear in the passage.
Return only a JSON list of 3 objects with the keys "type", "instruction" and "response".

PASSAGE:
{passage}'''

def doc_title(stem):
    if stem.startswith('ubuntu'):
        return 'Ubuntu Server guide'
    return 'Red Hat Enterprise Linux 9 guide "' + stem.replace('rhel9_', '').replace('_', ' ').capitalize() + '"'

def passages(text, target=300):
    # Cut a document into ~300-word passages at line breaks, keeping only prose-heavy ones.
    out, cur = [], []
    for line in text.splitlines():
        cur += line.split()
        if len(cur) >= target:
            out.append(' '.join(cur)); cur = []
    alpha = lambda p: sum(w.isalpha() for w in p.split()) / len(p.split())
    return [p for p in out if alpha(p) >= 0.6]

jobs = []
for stem in names:
    cands = passages(texts[stem])
    k = P['gen_passages_ubuntu'] if stem.startswith('ubuntu') else P['gen_passages_rhel']
    picks = sorted(set(np.linspace(0, len(cands) - 1, num=min(k, len(cands))).round().astype(int))) if cands else []
    jobs += [{'source': stem, 'passage': cands[i]} for i in picks]
jobs = jobs[:P['gen_max_jobs']] if P['gen_max_jobs'] else jobs
print(f'{len(jobs)} passages from {len({j["source"] for j in jobs})} documents')
print('\nThe exact prompt sent for every passage ({doc} and {passage} are filled in):\n')
print(GEN_PROMPT)
""")

code(r"""
# Generation is sampled (temperature 0.7), so a second run would give a different dataset, and every pair below was
# checked by hand. So when the generation run's outputs are saved (passage + raw answer + generator name), we reuse
# them: the dataset then only changes when the parsing or filter rules below change. The saved passages are the text
# the generator actually read; they were cut before the last cleaning rules (page counters, hyphen re-joining) were
# added in Step 1, so a few differ slightly from today's cut. They are used exactly as saved, for generation and for
# every check that compares a response with its passage.
# (Test profiles keep their own file, so a debug pass never overwrites the full run's generations.)
RAW_STEM = 'instruction_raw_generations' + ('' if RUN_PROFILE == 'full' else f'_{RUN_PROFILE}')
RAW_FILE, RAW_META = DATA_DIR / f'{RAW_STEM}.jsonl', DATA_DIR / f'{RAW_STEM}.meta.json'
# A test profile reads the full run's saved outputs when they exist (it never writes them), so it runs the real B1 path.
FULL_FILE, FULL_META = DATA_DIR / 'instruction_raw_generations.jsonl', DATA_DIR / 'instruction_raw_generations.meta.json'
read_file, read_meta = (FULL_FILE, FULL_META) if FULL_META.exists() else (RAW_FILE, RAW_META)
saved = [json.loads(l) for l in open(read_file, encoding='utf-8')] if read_file.exists() else []
meta = json.loads(read_meta.read_text()) if read_meta.exists() else {}
REUSE_RAW = bool(meta) and len(saved) > 0 and {j['source'] for j in jobs} <= {r['source'] for r in saved}
if REUSE_RAW:
    raw, gen_minutes = saved, meta['gen_minutes']
    jobs = [{'source': r['source'], 'passage': r['passage']} for r in saved]
    P['gen_model'] = meta['gen_model']        # report the model that actually wrote these outputs
    print(f'reusing {len(raw)} saved passages and generator outputs from {len({r["source"] for r in raw})} documents '
          f'(generator {P["gen_model"]}, generated in {gen_minutes:.1f} min, {meta.get("generated_on", "")})')
else:
    print('generator:', P['gen_model'])

# Otherwise: 3 pairs per passage from the open instruct model, in batches (left padding for decoder-only generation).
def generate_raw(jobs):
    gen_tok = AutoTokenizer.from_pretrained(P['gen_model'])
    gen_tok.padding_side = 'left'
    gen_dtype = torch.bfloat16 if BF16_OK else (torch.float16 if DEVICE == 'cuda' else torch.float32)
    # device_map loads the weights straight onto the GPU: the 7B model (15 GB) never passes through the server's 8 GB of RAM
    gen_model = AutoModelForCausalLM.from_pretrained(P['gen_model'], dtype=gen_dtype, low_cpu_mem_usage=True,
                                                     device_map={'': 0} if DEVICE == 'cuda' else None).eval()
    torch.manual_seed(SEED)
    out_rows = []
    for i in range(0, len(jobs), P['gen_batch']):
        batch = jobs[i:i + P['gen_batch']]
        chats = [gen_tok.apply_chat_template([{'role': 'user', 'content': GEN_PROMPT.format(doc=doc_title(j['source']), passage=j['passage'])}],
                                             tokenize=False, add_generation_prompt=True) for j in batch]
        enc = gen_tok(chats, return_tensors='pt', padding=True).to(DEVICE)
        with torch.inference_mode():
            out = gen_model.generate(**enc, max_new_tokens=P['gen_max_new'], do_sample=True, temperature=0.7, top_p=0.9,
                                     pad_token_id=gen_tok.pad_token_id)
        for j, o in zip(batch, out[:, enc['input_ids'].shape[1]:]):
            out_rows.append({**j, 'output': gen_tok.decode(o, skip_special_tokens=True)})
    del gen_model
    release_memory()
    return out_rows

if not REUSE_RAW:
    t0 = time.time()
    raw = generate_raw(jobs)
    gen_minutes = (time.time() - t0) / 60
    with open(RAW_FILE, 'w', encoding='utf-8') as f:
        for r in raw:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    RAW_META.write_text(json.dumps({'gen_model': P['gen_model'], 'gen_minutes': round(gen_minutes, 2),
                                    'generated_on': time.strftime('%d-%b-%Y')}))
    print(f'{len(raw)} passages answered in {gen_minutes:.1f} min · raw outputs saved to {RAW_FILE.name}')
""")

code(r"""
TYPES = ('factual', 'procedural', 'comparative')
PATHLIKE = re.compile(r'(?<![\w.])(/[\w.\-/]+|--?[A-Za-z][\w-]*)')
SENT_END = re.compile(r'[.!?](?=\s+[A-Z(`"]|\s*$)')

# The generator sometimes writes slightly broken JSON (a missing quote in "instruction: ", a trailing comma, a "[" where
# "{" belongs). We repair those two common slips, and otherwise read the three fields with a regular expression.
# The answer ends at the closing quote that is followed by "}", "]" or the next pair's "type" key. Without that last
# case, an object with a missing "}" would swallow the pairs after it into its answer.
OBJ = re.compile(r'"type"\s*:\s*"([^"]*)"\s*,\s*"instruction:?"?\s*:?\s*"(.*?)"\s*,\s*"response:?"?\s*:?\s*"(.*?)"'
                 r'\s*(?=,?\s*[}\]]|,\s*\{|,\s*"type")', re.S)
LEFTOVER_JSON = re.compile(r'"\s*(type|instruction|response)"?\s*:')
# Answers that send the user elsewhere instead of answering ("refer to the documentation", "see page 662").
NON_ANSWER = re.compile(r"\b(refer to|see (the )?(page|section|guide|documentation)|consult the|page \d+|"
                        r"not (mentioned|specified|provided|covered|described)|the passage (does not|doesn't))\b", re.I)

def parse_pairs(text):
    m = re.search(r'\[.*\]', text, re.S)
    if m:
        fixed = re.sub(r'"(type|instruction|response):\s*"', r'"\1": "', m.group())
        fixed = re.sub(r',\s*([}\]])', r'\1', fixed)
        try:
            items = json.loads(fixed)
            if isinstance(items, list):
                return [x for x in items if isinstance(x, dict)]
        except json.JSONDecodeError:
            pass
    found = [{'type': t, 'instruction': q, 'response': a} for t, q, a in OBJ.findall(text)]
    return found or None

def longest_copied_run(resp, passage):
    # Longest run of consecutive words (lower-cased) that appears word for word in the passage.
    a, src = resp.lower().split(), ' ' + ' '.join(passage.lower().split()) + ' '
    best, i = 0, 0
    while i < len(a):
        j = i + best + 1
        while j <= len(a) and ' ' + ' '.join(a[i:j]) + ' ' in src:
            best = j - i; j += 1
        i += 1
    return best

stats, pairs = collections.Counter(), []
for r in raw:
    items = parse_pairs(r['output'])
    if items is None:
        stats['output not valid JSON'] += 1; continue
    for x in items:
        stats['pairs generated'] += 1
        q, a, t = str(x.get('instruction', '')).strip(), str(x.get('response', '')).strip(), str(x.get('type', '')).lower().strip()
        t = t.replace('_', ' ').split()[0] if t else t     # "factual_question" / "factual question" -> "factual"
        if t not in TYPES or not q or not a:
            stats['missing field or unknown type'] += 1; continue
        if LEFTOVER_JSON.search(q + ' ' + a):
            stats['leftover JSON in the pair'] += 1; continue
        if NON_ANSWER.search(a):
            stats['answer points elsewhere instead of answering'] += 1; continue
        if len(a.split()) < 30:
            stats['response under 30 words'] += 1; continue
        if len(SENT_END.findall(a)) > 3:
            stats['response over 3 sentences'] += 1; continue
        if longest_copied_run(a, r['passage']) >= 10:
            stats['10+ words copied from the passage'] += 1; continue
        if any(term not in r['passage'] for term in PATHLIKE.findall(a)):
            stats['path or option not in the passage'] += 1; continue
        pairs.append({'instruction': q, 'response': a, 'type': t, 'source': r['source'],
                      'copied_run': longest_copied_run(a, r['passage'])})

seen_q, n_before = set(), len(pairs)
pairs = [p for p in pairs if not (p['instruction'].lower() in seen_q or seen_q.add(p['instruction'].lower()))]
stats['duplicate question'] = n_before - len(pairs)

# Two balance limits, applied together until both hold (trimming one can push the other back over its limit):
# - no question type above 40%, so factual, procedural and comparative questions all stay well represented;
# - no question opening (its first two words, e.g. "how do") above 20% of the dataset. Openings over 20% are flagged.
opening = lambda p: ' '.join(p['instruction'].lower().split()[:2])
random.Random(SEED).shuffle(pairs)
types_before_cap = dict(collections.Counter(p['type'] for p in pairs))
flagged = {o: c for o, c in collections.Counter(map(opening, pairs)).items() if c > 0.2 * len(pairs)}

def cap_share(items, key, share):
    cap, kept, cnt = max(1, int(share * len(items))), [], collections.Counter()
    for p in items:
        cnt[key(p)] += 1
        if cnt[key(p)] <= cap:
            kept.append(p)
    return kept

while True:
    n0 = len(pairs)
    after_type = cap_share(pairs, lambda p: p['type'], 0.4)
    stats['trimmed: question type above 40%'] += len(pairs) - len(after_type)
    pairs = cap_share(after_type, opening, 0.2)
    stats['trimmed: opening above 20%'] += len(after_type) - len(pairs)
    if len(pairs) == n0:
        break
pairs = pairs[:P['max_pairs']]

funnel = pd.DataFrame(stats.items(), columns=['filter step', 'pairs'])
display(funnel)
print('question types before the 40% cap:', types_before_cap)
print('openings flagged above 20% before trimming:', flagged or 'none')
""")

md(r"""
### B1 review: every pair read by hand
The filters above check form (length, copying, paths, balance), not truth. So we read **all** the pairs that passed,
each next to its source passage, and removed the ones that are wrong (a false statement, a wrong or misspelled command
or option, a mix-up between two things) or that do not really answer the question. They are listed below with the
reason. A second, independent read of the kept pairs added 10 more removals (3 wrong, 3 broken by formatting or wording, 4
near-duplicates of a question already in the set); they are at the end of the list. The balance limits are applied
again afterwards. That step can only remove pairs, so every pair left in the dataset was read and checked against its
passage.
""")

code(r"""
REVIEW_REJECTED = [   # (question, why it was removed)
    ("What is the difference between setting a password with passwd and smbpasswd?",
     "wrong: Claims only smbpasswd is needed for Samba access; passage says the OS account also needs a passwd password or Samba denies the disabled account."),
    ("What is the difference between using NTP and the Chrony suite for time synchronization?",
     "wrong: Treats NTP and chrony as alternatives; chrony is an NTP implementation, and 'resilience against network partitions' is invented (passage is about web-console NTP server setting)."),
    ("What is the difference between the mssql_ad_join and ad_integration_rhel_system_role options in the playbook?",
     "wrong: Treats them as alternatives; mssql_ad_join itself invokes the ad_integration role to join AD, and SQL AD auth is enabled by mssql_ad_configure, not ad_integration."),
    ("What is the difference between using the 'debug-level' command with a value of 0 and fetching SSSD logs?",
     "wrong: Command name garbled: tool is 'sssctl' (sssctl debug-level 0), not 'sssdctl'."),
    ("What are the differences between using Clevis and Tang/TPM protection for encryption?",
     "non-answer: Vague ('Clevis uses a different approach'); never states that Clevis is the framework and Tang/TPM2 are its pins."),
    ("What is the difference between using a deny policy and allowing only specific traffic with xdp-filter?",
     "wrong: Invents a distinction: a deny policy plus allow rules IS how xdp-filter allows only specific traffic; there is no separate 'more secure' mode."),
    ("What is the difference between Ubuntu 20.04 LTS and 22.04 LTS regarding the snapshot service?",
     "wrong: Passage table: both 20.04 (apt >= 2.0.10) and 22.04 (apt >= 2.4.11) need sources configured; answer implies only 20.04 needs it and omits 20.04's apt requirement."),
    ("What is the difference between setting a dummy interface's IPv4 and IPv6 methods to manual versus disabled?",
     "wrong: Reversed: 'disabled' is what keeps an address-less dummy interface up; NM deactivates/removes the device when methods are NOT disabled and auto-config fails."),
    ("What is the difference between configuring RHEL as a client in an IdM domain and as an 802.1X authenticator?",
     "wrong: 'Client in an IdM domain' means enrolled in IdM for identity/auth (prerequisite for FreeRADIUS), not 'connecting through an existing network'."),
    ("What is the difference between creating shares via Samba and system logins?",
     "wrong: No such thing as 'shares for system logins'; passage says pam_mkhomedir creates home dirs only for ssh/console logins, not Samba logins."),
    ("What does setting the 'server min protocol' to NT1 ensure?",
     "wrong: server min protocol = NT1 only allows SMB1 as the minimum; it does not ensure SMB1 is used (client must mount with -o vers=1.0)."),
    ("How do I replace a failed RAID1 device in a logical volume using lvconvert?",
     "wrong: Says --replace is followed by the PV to use for replacement; --replace takes the PV to remove, the replacement PV is the trailing argument (/dev/sdd1)."),
    ("How do I create a self-signed certificate using the RHEL system role's certificate playbook?",
     "wrong: ca: ipa requests the cert from the IdM CA; a self-signed cert uses ca: self-sign. Answer claims ca: ipa generates it without a CA."),
    ("What are the advantages and disadvantages of using the rid back end compared to the tdb back end?",
     "wrong: tdb (default) back end allocates IDs automatically; it does not require manual ID assignment. Exclusion of individual users is a rid drawback, not a tdb feature."),
    ("What's the difference between 'dnf module install module_name:stream' and 'dnf module install module_name:stream/profile'?",
     "wrong: Installing module:stream/profile also enables the stream; claim that it installs 'without enabling the stream' is false."),
    ("What are the differences between starting and force stopping a container in the Red Hat Enterprise Linux 9 web console?",
     "wrong: Force stop kills the container immediately and risks data loss; it does not 'avoid data loss'."),
    ("What are the differences between online and offline virtual machine migration in terms of storage requirements?",
     "wrong: Reversed: shared storage accessible to both hosts is optional for offline migration but required for live (online) migration."),
    ("What ports need to be open for connecting to a destination host using the web console in Red Hat Enterprise Linux 9?",
     "wrong: Incomplete port list: also needs 16509 (TCP libvirt) and 49152-49215 (QEMU migration data) per passage."),
    ("What does the 'lvs' command show when listing logical volumes?",
     "wrong: Plain 'lvs' does not show LV paths; passage uses 'lvs -o lv_name,vg_name,lv_path' to add the path column."),
    ("How do you stop an encrypted Stratis pool using a specific unlock method?",
     "wrong: --unlock-method belongs to 'stratis pool start', not 'stop'; stopping takes only --name."),
    ("What happens if I use the same image ID to tag multiple images?",
     "wrong: Tags are just names for one immutable image ID; 'changes made to one tag affect the others' is false."),
    ("How can I switch my RHEL system into FIPS mode?",
     "wrong: Missing '--': the command is 'fips-mode-setup --enable' (plus reboot)."),
    ("What happens when a dummy interface is created without specifying IPv4 and IPv6 methods?",
     "wrong: NM does not set methods to disabled by default; without 'disabled', auto-config fails and NM deactivates the connection and removes the device."),
    ("How can I temporarily switch to permissive mode for SELinux debugging?",
     "wrong: selinux=0 disables SELinux entirely; permissive mode is 'enforcing=0' (or setenforce 0), and the passage warns against selinux=0 for debugging."),
    ("How should I proceed with an in-place upgrade of RHEL?",
     "wrong: No 'subscription-manager ... upgradeprepare' command; in-place upgrade uses 'leapp preupgrade' then 'leapp upgrade'."),
    ("What packages are installed along with their dependencies when setting up a MariaDB Galera Cluster?",
     "wrong: Omits the 'galera' package; passage lists mariadb-server-galera, mariadb-server and galera."),
    ("How do I install and configure Bacula on an Ubuntu system to manage multiple systems over a network?",
     "wrong: There is no 'bacula-server' package; the guide installs 'bacula' ('bacula-server' is a host name in its example)."),
    ("What command should I use to add a base chain to the 'filter' table in a Red Hat Enterprise Linux 9 environment using native syntax?",
     "wrong: Not a runnable command: the 'nft add chain ...' (or nft -f file) part is missing, and 'priority 0' needs a ';' after it."),
    ("What is the difference between creating a regular logical volume and a striped logical volume?",
     "wrong: A regular (linear) logical volume is not limited to one physical volume; it can span several, filled one after another."),
    ("What command is used to list the modules available in nginx?",
     "broken: The '\\n' in \"tr -- - '\\n'\" became a real line break, so the command cannot be pasted as written."),
    ("What are the two ways to log dropped packets mentioned in the passage?",
     "broken: The question refers to 'the passage', which a helpdesk user never sees (generator wording leaked into the question)."),
    ("What does the storage RHEL system role do when mounting a file system?",
     "broken: Spelling error in the answer ('persistsently')."),
    ("What does specifying a domain as the identity provider in SSSD do?",
     "duplicate topic: Same fact as 'How do you specify a domain as the identity provider in SSSD?', which is more useful; the answer is also circular."),
    ("What does the kernel version string tell us about the Red Hat Enterprise Linux kernel?",
     "duplicate topic: Same fact as the kernel version string comparison question; the answer also contains a garbled character."),
    ("What does the -S or --select option allow you to do when working with logical volumes?",
     "duplicate topic: Four questions on the LVM -S option; the two with a concrete command (pvs, lvs) are kept."),
    ("What types of commands can the -S option be used with besides pvs and lvs?",
     "duplicate topic: Four questions on the LVM -S option; the two with a concrete command (pvs, lvs) are kept."),
]
rejected = {q for q, _ in REVIEW_REJECTED}
n_before_review = len(pairs)
removed = [p for p in pairs if p['instruction'] in rejected]
pairs = [p for p in pairs if p['instruction'] not in rejected]
stats['removed after reading (wrong or non-answer)'] = len(removed)
# Balance limits again, on the reviewed set. A third limit is added here: the first two words do not see longer
# templates, and "What is/are the (main) difference(s) between ..." was the generator's favourite comparative question.
TEMPLATE = re.compile(r'^what (is|are) the (\w+ )?differences? between', re.I)
template = lambda p: 'difference-between template' if TEMPLATE.match(p['instruction']) else id(p)
print('"difference between" template before the limit:', sum(bool(TEMPLATE.match(p['instruction'])) for p in pairs), 'of', len(pairs))
while True:
    n0 = len(pairs)
    after_type = cap_share(pairs, lambda p: p['type'], 0.4)
    stats['trimmed: question type above 40%'] += len(pairs) - len(after_type)
    after_open = cap_share(after_type, opening, 0.2)
    stats['trimmed: opening above 20%'] += len(after_type) - len(after_open)
    pairs = cap_share(after_open, template, 0.2)
    stats['trimmed: "difference between" template above 20%'] += len(after_open) - len(pairs)
    if len(pairs) == n0:
        break
if RUN_PROFILE == 'full':                          # the list was made by reading this run's pairs
    assert len(removed) == len(REVIEW_REJECTED), 'a reviewed question is missing from the generated pairs'
print(f'{n_before_review} pairs read · {len(removed)} removed as wrong or not answering · {len(pairs)} kept after the balance limits')
pd.DataFrame([(q, why) for q, why in REVIEW_REJECTED], columns=['removed question', 'why'])
""")

code(r"""
with open(DATA_DIR / 'instruction_dataset.jsonl', 'w', encoding='utf-8') as f:     # TODO 15 (deliverable 3)
    for p in pairs:
        f.write(json.dumps({'instruction': p['instruction'], 'response': p['response']}, ensure_ascii=False) + '\n')

n_train = int(0.8 * len(pairs))                                                    # TODO 16: 80/20 split
train_pairs, eval_pairs = pairs[:n_train], pairs[n_train:]
for name, part in [('train', train_pairs), ('eval', eval_pairs)]:
    with open(DATA_DIR / f'instruction_{name}.jsonl', 'w', encoding='utf-8') as f:
        for p in part:
            f.write(json.dumps({'instruction': p['instruction'], 'response': p['response']}, ensure_ascii=False) + '\n')

rows_ = [json.loads(l) for l in open(DATA_DIR / 'instruction_dataset.jsonl', encoding='utf-8')]
assert len(rows_) == len(pairs) and set(rows_[0]) == {'instruction', 'response'}
assert len(train_pairs) + len(eval_pairs) == len(pairs) and (len(pairs) < 20 or abs(len(train_pairs) / len(pairs) - 0.8) < 0.02)
assert all(len(p['response'].split()) >= 30 for p in pairs)
openings = collections.Counter(map(opening, pairs))
top_open, top_n = openings.most_common(1)[0]
assert top_n <= 0.2 * len(pairs) + 1, 'a question opening is above 20%'
n_template = sum(bool(TEMPLATE.match(p['instruction'])) for p in pairs)
assert n_template <= 0.2 * len(pairs), 'the "difference between" template is above 20%'

resp_words = np.array([len(p['response'].split()) for p in pairs])
tok_lens = np.array([len(tok(p['instruction'] + ' ' + p['response'])['input_ids']) for p in pairs])
by_type = collections.Counter(p['type'] for p in pairs)
docs_covered = len({p['source'] for p in pairs})
b1 = pd.DataFrame([
    ['pairs kept', len(pairs)], ['train / eval (seed 42)', f'{len(train_pairs)} / {len(eval_pairs)}'],
    ['question types', dict(by_type)], ['documents covered', f'{docs_covered} of {len(names)}'],
    ['response words: min / median / max', f'{resp_words.min()} / {int(np.median(resp_words))} / {resp_words.max()}'],
    ['longest copied word run (max over all pairs)', max(p['copied_run'] for p in pairs)],
    ['most common question opening', f'"{top_open}" = {100 * top_n / len(pairs):.1f}%'],
    ['"what is/are the difference(s) between" template', f'{n_template} = {100 * n_template / len(pairs):.1f}%'],
    ['avg tokens per pair', f'{tok_lens.mean():.0f}']], columns=['B1 dataset', 'value'])
RESULTS.update(pairs=len(pairs), train_pairs=len(train_pairs), eval_pairs=len(eval_pairs), pair_types=dict(by_type),
               docs_covered=docs_covered, gen_model=P['gen_model'], gen_minutes=round(gen_minutes, 1),
               b1_funnel=dict(stats), top_opening_pct=round(100 * top_n / len(pairs), 1),
               avg_pair_tokens=round(float(tok_lens.mean())), median_response_words=int(np.median(resp_words)))
display(b1)
display(pd.DataFrame(openings.most_common(8), columns=['question opening', 'pairs']).assign(
    share=lambda d: (100 * d['pairs'] / len(pairs)).round(1).astype(str) + '%'))

fig, ax = plt.subplots(figsize=(8, 2.8))
ax.hist(resp_words, bins=30, color='#8b5cf6'); ax.axvline(30, color='#ef4444', ls='--', label='30-word minimum')
ax.set_xlabel('words per response'); ax.set_ylabel('pairs'); ax.legend(); ax.set_title('Response lengths')
plt.tight_layout(); plt.savefig(REPORT_DIR / 'instruction_lengths.png', dpi=120); plt.show()
""")

code(r"""
# Spot-check: 15 random pairs (seeded) for the team to read and judge by hand.
spot = pd.DataFrame(random.Random(7).sample(pairs, min(15, len(pairs))))[['type', 'source', 'instruction', 'response']]
spot.to_csv(REPORT_DIR / 'b1_spot_check.csv', index=False)
spot
""")

md(r"""
#### Inference: B1
**Method.** Our first version of this dataset turned section headings into questions and used the first ~160 words of
each section as the answer. After the instructor's note on dataset quality we dropped it: the answers were copied
straight from the manuals, a few question templates dominated, and there were no comparative questions. This version
generates the pairs with an open instruct model, checks every rule in code, and then we read every pair that passed.

- **Generator:** `Qwen/Qwen2.5-7B-Instruct`, run locally on a GPU (no API, nothing leaves the notebook). Its sampled
  outputs for these exact 355 passages were saved once and are reused here (cell above: *"reusing 355 saved generator
  outputs"*), so the dataset is reproducible. The line *"generator: Qwen/Qwen2.5-3B-Instruct"* printed before it is
  only the default this T4 profile would use if no saved outputs existed.
- **Input:** 355 passages of about 300 words, taken evenly from all 25 cleaned documents (more from the Ubuntu guide).
- **Prompt:** printed in full above. It asks for one factual, one procedural and one comparative question per passage,
  and includes the required line *"Each response must be a concise 1–3 sentence answer in your own words. Do not copy
  text verbatim."* It also asks for 2–3 sentences of 35–60 words: that sits inside the required 1–3 sentences and
  pushes the model above our 30-word minimum.

**Filter results (1,046 generated pairs → 232 → 195 kept).**

| Check | Pairs removed |
|---|---|
| response under 30 words | 448 |
| 10 or more words copied from the passage | 55 |
| missing field or unknown question type | 26 |
| a file path or option not found in the passage | 23 |
| answer points elsewhere ("refer to the documentation", "page 662") | 5 |
| leftover JSON keys in the pair (a broken generation) | 5 |
| question type above 40% (comparative was 261 of 484) | 68 |
| question opening above 20% ("what is" was flagged at 274) | 184 |
| **read by hand and found wrong or not answering** | **26** |
| balance limits applied again after the hand review | 11 |

The 30-word rule removed the most: even when asked for 35–60 words, the model often writes one short sentence. The
opening limit is second, because "What is ..." was by far the model's favourite start. The JSON reader repairs small
slips (a missing quote, a trailing comma) and stops an answer at the next pair's `"type"` key, so no passage was lost;
the 5 pairs whose boundaries could not be trusted were dropped instead of being glued together.

**Reading every pair.** The code checks form, not truth, so we read all 232 pairs that passed, each next to its source
passage. 26 were wrong or did not answer; they are listed with the reason in the review cell above. Typical errors: a
misspelled tool (`sssdctl` for `sssctl`), a missing `--` (`fips-mode-setup enable`), `selinux=0` given for permissive
mode (it disables SELinux), `ca: ipa` for a self-signed certificate (`ca: self-sign`), and offline vs live migration the
wrong way round. The balance limits are then applied again (11 more pairs trimmed), which can only remove pairs.

**What we ended up with.** 195 pairs: 77 factual, 70 procedural, 48 comparative, from **all 25 documents**. Responses
are 30–57 words (median 34), no pair copies 10 or more words from its passage (longest copied run: 9), and the top
openings are "what does" and "how do" at exactly 20.0% and "what is" at 19.0%. Split with seed 42: **156 train / 39
eval** (80/20).

**Spot-check (15 random pairs, table above).** All 15 are correct, which is expected after the full read. Most are
specific and useful: `inet_interfaces = all` in Postfix's `main.cf`, `ansible-vault create`, the firewalld rich rules
that limit the LMTP port to the SMTP server, `virt-xml --device=?`, `/etc/dnf/automatic.conf`. Two comparative answers
are correct but generic (POSIX vs Windows ACLs, NGINX per-domain vs default configuration).

**Second quality check.** A second, independent read of the 195 kept pairs marked 6 rows for correction: 4 with a
command detail wrong or not directly runnable (row 14 `bacula-server` should be `bacula`; row 28 lacks the `nft`
prefix; row 48 says a linear LV sits on one PV, but it can span several; row 181 has a line break inside `'\n'`) and
2 with wording slips (row 124 mentions "the passage", row 125 has a typo). That is 3% of the set; the other 189 were
confirmed correct. A few questions overlap on the same topic (SSSD identity provider, kernel version string, the LVM
`-S` option). The file is kept exactly as the adapter was trained on it, so the training and the deliverable match.

**Template check (instructor's 20% rule).** The opening check (first two words) keeps every opening at or below 20%:
"what does" and "how do" are at exactly 20.0%, "what is" at 19.0%. Looking at longer templates, we **flag** one:
"What is/are the (main) difference(s) between ..." covers 41 of 195 questions (**21.0%**), just over the limit. It is
the natural wording for comparative questions; trimming it to 20% would remove 2 pairs, and a 4–5-word template check
is the rule we would add.

**What could be better.** About half the responses (99 of 195) are 30–34 words, just above the minimum, and 42 add a
short follow-up sentence ("This ensures ...", "This allows ..."). Both come from the generator's habits; more passages,
or a second generation round with a different prompt, would give more variety.
""")

# =====================================================================================
md(r"""
## B2: QLoRA fine-tuning with one adapter [2 marks]

**QLoRA** = the CPT model stored **frozen in 4-bit NF4** (`bitsandbytes`) + small trainable **LoRA** matrices (`peft`).
For a frozen weight *W*, LoRA learns *ΔW = B·A* (rank *r*), scaled by *α/r*. *B* starts at zero, so training begins
exactly at the CPT model.

We train **Adapter B (Balanced)**: `r = 16`, `lora_alpha = 32`, `target_modules = q_proj, v_proj`. A (r=8) risks
underfitting multi-step procedures, and C (r=32 + `o_proj`) costs more memory and time for a dataset of this size.
B is the stated quality/cost balance, and the assignment asks for any one.

**Training format.** `SFTTrainer` formats each pair with the model's **chat template** (system + user + assistant). The
data is given as *prompt / completion*, so the **loss is computed only on the answer tokens**: the model is graded on
answering, not on re-typing the question. Each answer ends with `<|endoftext|>`, so the model also learns where an
answer stops (the reason is in the code comment below).

**On a CPU-only machine** (smoke profile) 4-bit kernels are not practical (one step took ~226 s vs ~14 s), so the
same Adapter B trains on the unquantized fp32 CPT model, and the 4-bit memory footprint is still measured. On a GPU (full
profile) this cell runs true QLoRA.
""")

code(r"""
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTConfig, SFTTrainer
from datasets import Dataset

USE_4BIT = P['quant_4bit'] and DEVICE == 'cuda'
COMPUTE_DTYPE = torch.bfloat16 if BF16_OK else (torch.float16 if DEVICE == 'cuda' else torch.float32)
sft_tok = AutoTokenizer.from_pretrained(CPT_DIR)

def bnb_config():
    from transformers import BitsAndBytesConfig
    return BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True,
                              bnb_4bit_compute_dtype=COMPUTE_DTYPE)

fp32_gb = sum(f.stat().st_size for f in CPT_DIR.glob('*.safetensors')) / 1e9
if USE_4BIT:
    qmodel = AutoModelForCausalLM.from_pretrained(CPT_DIR, quantization_config=bnb_config(), device_map={'': 0})
    qmodel = prepare_model_for_kbit_training(qmodel, use_gradient_checkpointing=True,
                                             gradient_checkpointing_kwargs={'use_reentrant': False})
    nf4_gb = qmodel.get_memory_footprint() / 1e9
else:
    nf4_gb = None
    try:   # measure what the 4-bit model would occupy, even though we train unquantized here
        probe = AutoModelForCausalLM.from_pretrained(CPT_DIR, quantization_config=bnb_config(), device_map={'': 'cpu'})
        nf4_gb = probe.get_memory_footprint() / 1e9
        del probe
        release_memory()
    except Exception as e:
        print('4-bit probe skipped:', type(e).__name__)
    qmodel = AutoModelForCausalLM.from_pretrained(CPT_DIR, dtype=torch.float32).to(DEVICE)
    qmodel.enable_input_require_grads()      # needed for gradient checkpointing with frozen embeddings

lora_cfg = LoraConfig(                                                  # TODO 17: Adapter B
    r=16, lora_alpha=32, target_modules=['q_proj', 'v_proj'],
    lora_dropout=0.05, bias='none', task_type='CAUSAL_LM',
)
qmodel = get_peft_model(qmodel, lora_cfg)
n_trainable, n_all = qmodel.get_nb_trainable_parameters()
print(f'mode: {"QLoRA (4-bit NF4 base)" if USE_4BIT else "LoRA on fp32 base (CPU fallback)"} · '
      f'trainable {n_trainable:,} of {n_all:,} = {100 * n_trainable / n_all:.3f}%')
print(f'CPT model on disk (fp32): {fp32_gb:.2f} GB · in 4-bit NF4: ' + (f'{nf4_gb:.2f} GB' if nf4_gb else 'not measured'))
RESULTS.update(adapter='B (r=16, alpha=32, q_proj+v_proj)', lora_trainable=n_trainable,
               lora_trainable_pct=round(100 * n_trainable / n_all, 3), quantized_4bit=USE_4BIT,
               nf4_footprint_gb=round(nf4_gb, 3) if nf4_gb else None, fp32_model_gb=round(fp32_gb, 2))
""")

code(r"""
# Every answer ends with <|endoftext|>. The chat template closes a turn with <|im_end|>, but in the *base* Qwen2.5-0.5B
# that token was never trained (its embedding row looks like the unused padding rows), and a q/v LoRA cannot change the
# output row that predicts it, so the model would not learn to stop. <|endoftext|> is the end-of-document token the
# base model and our CPT run were trained on, so the adapter only has to learn *when* to emit it. Generation stops on it.
def to_prompt_completion(p):
    return {'prompt': [{'role': 'system', 'content': SYSTEM_PROMPT}, {'role': 'user', 'content': p['instruction']}],
            'completion': [{'role': 'assistant', 'content': p['response'] + sft_tok.eos_token}]}

train_sft = Dataset.from_list([to_prompt_completion(p) for p in train_pairs])
eval_src = eval_pairs[:P['sft_eval_limit']] if P['sft_eval_limit'] else eval_pairs
eval_sft = Dataset.from_list([to_prompt_completion(p) for p in eval_src])
print('what the model sees for one training example:\n')
print(sft_tok.apply_chat_template(train_sft[0]['prompt'] + train_sft[0]['completion'], tokenize=False))

spe = math.ceil(len(train_sft) / (P['sft_batch'] * P['sft_accum']))
sft_total = P['sft_max_steps'] if P['sft_max_steps'] > 0 else P['sft_epochs'] * spe
seed_everything()
sft_args = SFTConfig(
    output_dir=str(RUN_DIR / 'sft_trainer'),
    per_device_train_batch_size=P['sft_batch'], per_device_eval_batch_size=P['sft_batch'],
    gradient_accumulation_steps=P['sft_accum'],
    num_train_epochs=P['sft_epochs'], max_steps=P['sft_max_steps'],
    learning_rate=P['sft_lr'],            # LoRA matrices start at zero, so they need a far larger LR than CPT
    lr_scheduler_type='cosine', warmup_steps=max(1, round(0.05 * sft_total)), weight_decay=0.0,
    logging_steps=P['sft_logging_steps'],
    eval_strategy='steps', eval_steps=max(1, sft_total // 4),
    save_strategy='no',
    max_length=P['sft_max_len'],
    completion_only_loss=True,            # loss on the answer tokens only
    bf16=BF16_OK, fp16=DEVICE == 'cuda' and not BF16_OK,
    gradient_checkpointing=True, gradient_checkpointing_kwargs={'use_reentrant': False},
    report_to='none', seed=SEED,
)
sft_trainer = SFTTrainer(model=qmodel, args=sft_args, train_dataset=train_sft, eval_dataset=eval_sft,
                         processing_class=sft_tok)

with qmodel.disable_adapter():            # the same held-out answers, scored by the CPT model without the adapter
    pre = sft_trainer.evaluate()
if DEVICE == 'cuda':
    torch.cuda.reset_peak_memory_stats()
t0 = time.time()
sft_trainer.train()
sft_minutes = (time.time() - t0) / 60
post = sft_trainer.evaluate()
peak = f'{torch.cuda.max_memory_allocated() / 1e9:.2f} GB GPU' if DEVICE == 'cuda' else 'n/a (CPU)'
print(f'training: {sft_total} steps in {sft_minutes:.1f} min · peak memory: {peak}')
print(f'held-out answer loss: CPT without adapter {pre["eval_loss"]:.3f} → with adapter B {post["eval_loss"]:.3f}')

hist = pd.DataFrame(sft_trainer.state.log_history)
hist.to_csv(REPORT_DIR / 'sft_log_history.csv', index=False)
tr = hist.dropna(subset=['loss']) if 'loss' in hist else hist.iloc[0:0]
ev = hist.dropna(subset=['eval_loss'])
fig, ax = plt.subplots(figsize=(9, 3.5))
ax.plot(tr['step'], tr['loss'], alpha=.6, label='training loss (answer tokens)')
ax.plot(ev['step'], ev['eval_loss'], 'o-', color='#ef4444', label='held-out loss')
ax.set_xlabel('optimizer step'); ax.set_ylabel('loss'); ax.set_title('Adapter B training'); ax.grid(alpha=.3); ax.legend()
plt.tight_layout(); plt.savefig(REPORT_DIR / 'sft_loss_curve.png', dpi=120); plt.show()

qmodel.save_pretrained(ADAPTER_DIR)
adapter_mb = sum(f.stat().st_size for f in ADAPTER_DIR.glob('*')) / 1e6
print(f'adapter saved to {ADAPTER_DIR}: {adapter_mb:.1f} MB = {100 * adapter_mb / 1e3 / fp32_gb:.2f}% of the full model')
RESULTS.update(sft_steps=sft_total, sft_minutes=round(sft_minutes, 1), sft_eval_loss_no_adapter=round(pre['eval_loss'], 3),
               sft_eval_loss_adapter=round(post['eval_loss'], 3), sft_final_train_loss=round(float(tr['loss'].iloc[-1]), 3) if len(tr) else None,
               adapter_mb=round(adapter_mb, 1), sft_eval_pairs_scored=len(eval_sft))
""")

md(r"""
#### Inference: B2
**Adapter: B (Balanced).** r = 16, alpha = 32 (scaling alpha / r = 2), on `q_proj` and `v_proj`, dropout 0.05. That is
**1,081,344 trainable parameters out of 495,114,112 (0.218%)**, which matches a hand count: 24 layers × (q: 16 × (896 +
896) + v: 16 × (896 + 128)). We picked B as the middle option: A (r = 8) has half the capacity and may underfit
multi-step procedures, and C (r = 32 plus `o_proj`) has about 3.3 times the parameters (3,538,944 vs 1,081,344), which on 156 training pairs
mostly adds overfitting risk. The CPT model is frozen in **4-bit NF4 with double quantization**: 0.72 GB instead of
1.98 GB in fp32, and peak GPU memory during training was only 1.58 GB.

**Hyperparameters.** Micro-batch 8 × gradient accumulation 2 = 16 pairs per step, learning rate 2e-4 with cosine decay,
3 epochs = **30 steps**, max length 512, fp16 compute (the T4 has no bf16), the model's chat template with a fixed
system prompt, and loss on the answer tokens only. Training took 0.5 minutes on the T4.

**Why the learning rate is 10 times higher than in CPT.** LoRA's B matrix starts at zero, so the adapter starts as an
exact no-op and about one million new parameters have to grow into a useful update in a few steps. The 494M base
weights are frozen and quantized, so a high learning rate cannot damage the pretrained knowledge. In CPT, 2e-4 on
every weight would have caused serious forgetting.

**Train vs eval.** Held-out answer loss on all 39 eval pairs: **2.266 without the adapter → 2.035 (step 7) → 1.927
(14) → 1.886 (21) → 1.877 (28) → 1.877 (30)**. Token accuracy on the eval answers went from 51.8% to 58.9%. The
training loss ended at 1.98, close to the eval loss, and the eval loss never went up, so we saw no sign of overfitting in these steps. The
curve flattens in the third epoch, so more epochs on the same data would add little; more data would help more.

**Adapter size.** The saved adapter is 4.3 MB, about 0.22% of the 1.98 GB CPT model. In practice that means the big
model is loaded once and small adapters (per team, task or customer) are swapped on top of it. Each one is cheap to
store, version and roll back, and training a new one takes minutes. For a single adapter it can also be merged into
the base weights so inference has no extra cost.
""")

# =====================================================================================
md(r"""
## B3: Evaluation analysis [1 mark]

**Qualitative:** the same 3 domain prompts through four configurations, so each change is isolated:
base (raw) → CPT (raw) → CPT + chat template *without* adapter → CPT + chat template + **Adapter B**.

**Quantitative** (on held-out instruction pairs the adapter never saw):
- **ROUGE-L F1** against the reference answer of the held-out pair: word-level overlap of the longest common subsequence;
- a **hallucination proxy**: the share of command-line options and hyphenated command names (`--permanent`,
  `firewall-cmd`) in the answer that **do not appear anywhere in the corpus**.
""")

code(r"""
t0 = time.time()
with qmodel.disable_adapter():
    cpt_chat = [generate(qmodel, p, chat=True, tokenizer=sft_tok) for p in DOMAIN_PROMPTS]
adapter_out = [generate(qmodel, p, chat=True, tokenizer=sft_tok) for p in DOMAIN_PROMPTS]

final = pd.DataFrame({'prompt': DOMAIN_PROMPTS,
                      'base (raw)': baseline['base_model_output'],
                      'CPT (raw)': baseline['cpt_model_output'],
                      'CPT + chat, no adapter': cpt_chat,
                      'CPT + adapter B': adapter_out})
final.to_csv(REPORT_DIR / 'final_comparison.csv', index=False)
print(f'{len(DOMAIN_PROMPTS) * 2} generations in {time.time() - t0:.0f} s')
final
""")

code(r"""
def rouge_l_f1(pred, ref):
    # ROUGE-L F1 on lower-cased words: longest common subsequence, by dynamic programming.
    a, b = pred.lower().split(), ref.lower().split()
    if not a or not b:
        return 0.0
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    lcs = prev[-1]
    if lcs == 0:
        return 0.0
    p, r = lcs / len(a), lcs / len(b)
    return 2 * p * r / (p + r)

OPTION = re.compile(r'(?<![\w-])(--?[A-Za-z][\w-]*|[a-z][a-z0-9]*-[a-z][\w-]*)')
corpus_terms = set(OPTION.findall('\n'.join(texts.values())))
def loops(answer):
    # Degenerate output: some 3-word sequence occurs 3 or more times ("orda orda orda", a question repeated over and over).
    w = answer.lower().split()
    return max(collections.Counter(zip(w, w[1:], w[2:])).values(), default=0) >= 3

def unsupported_rate(answer):
    found = OPTION.findall(answer)
    return (sum(t not in corpus_terms for t in found) / len(found), len(found)) if found else (0.0, 0)

sample_pairs = eval_pairs[:P['n_gen_eval']]
t0 = time.time()
scores = []
# every answer is kept, so each score (and every flagged option) can be checked by reading the answer itself
answers = pd.DataFrame({'instruction': [p['instruction'] for p in sample_pairs],
                        'reference answer': [p['response'] for p in sample_pairs]})
for label, use_adapter in [('CPT + chat, no adapter', False), ('CPT + adapter B', True)]:
    outs = []
    for p in sample_pairs:
        if use_adapter:
            outs.append(generate(qmodel, p['instruction'], chat=True, tokenizer=sft_tok))
        else:
            with qmodel.disable_adapter():
                outs.append(generate(qmodel, p['instruction'], chat=True, tokenizer=sft_tok))
    r = [rouge_l_f1(o, p['response']) for o, p in zip(outs, sample_pairs)]
    u = [unsupported_rate(o) for o in outs]
    answers[label] = outs
    answers[f'{label}: ROUGE-L'] = [round(x, 3) for x in r]
    answers[f'{label}: unsupported terms'] = [', '.join(t for t in OPTION.findall(o) if t not in corpus_terms) for o in outs]
    n_terms = sum(n for _, n in u)
    answers[f'{label}: loops'] = [loops(o) for o in outs]
    scores.append({'model': label, 'ROUGE-L F1 (mean)': round(float(np.mean(r)), 3),
                   'ROUGE-L F1 (median)': round(float(np.median(r)), 3),
                   'answers that loop': f'{sum(map(loops, outs))} of {len(outs)}',
                   'answer length (words)': round(float(np.mean([len(o.split()) for o in outs])), 1),
                   'options/commands used': n_terms,
                   'unsupported by corpus (%)': round(100 * sum(rt * n for rt, n in u) / n_terms, 1) if n_terms else 0.0})
    if use_adapter:
        examples = pd.DataFrame({'instruction': [p['instruction'] for p in sample_pairs[:3]],
                                 'reference answer': [p['response'] for p in sample_pairs[:3]],
                                 'adapter B answer': outs[:3]})
score_df = pd.DataFrame(scores)
score_df.to_csv(REPORT_DIR / 'b3_scores.csv', index=False)
answers.to_csv(REPORT_DIR / 'b3_answers.csv', index=False)
RESULTS['b3_scores'] = score_df.to_dict('records')
RESULTS['b3_pairs_scored'] = len(sample_pairs)
print(f'{len(sample_pairs)} held-out questions × 2 configurations in {(time.time() - t0) / 60:.1f} min')
display(score_df)
a_r, n_r = answers['CPT + adapter B: ROUGE-L'], answers['CPT + chat, no adapter: ROUGE-L']
print(f'per question, ROUGE-L with the adapter is higher on {(a_r > n_r).sum()}, equal on {(a_r == n_r).sum()} and '
      f'lower on {(a_r < n_r).sum()} of {len(answers)} held-out questions')
RESULTS['b3_adapter_wins'] = int((a_r > n_r).sum())
examples
""")

md(r"""
#### Inference: B3
**The same 3 domain prompts, four ways** (base, CPT, CPT + chat template without adapter, CPT + adapter B; full text in
the table above):

| Prompt | CPT + chat, no adapter | CPT + adapter B |
|---|---|---|
| firewalld, port 8080 | a numbered list with an invented rule syntax (`firewall-cmd --add-rule='type=tcp;...'`), `--add-port=8080/tcp` without `--permanent`, an invented `--list-all-ports`, then a loop of the junk token "ITIVE" | answers directly but wrongly: talks about `systemctl` with a `-o force=permanent` option and gives an invalid command (`--runtime-ports=8080/tcp --add-port=8080/8080/tcp --force=permanent`); no `--reload` |
| nmcli, static IPv4 | does not answer: repeats variants of the question, each ending in the junk word "eniable" | **correct**: `nmcli connection modify <connection_name> ipv4.method manual ipv4.addresses '192.0.2.1/30' ipv4.gateway 192.0.2.254 ipv4.dns '192.0.2.200'`; only `nmcli connection up` is missing. Then it drifts into a new question with junk words ("Ivanka") |
| dnf, file → package | a numbered list of wrong commands (`dnf list \| grep <file>`, `dnf info <file>`), then "ITIVE" | the right shape of answer but the wrong command (`dnf info passwd \| grep ...`); the right one is `dnf provides <file>` |

**Held-out questions (all 39 eval pairs, scored in the cell above).**

| | no adapter | adapter B |
|---|---|---|
| ROUGE-L F1 vs the reference answer (mean / median) | 0.092 / 0.085 | **0.162 / 0.158** |
| questions where this version scores higher | 7 of 39 | **32 of 39** |
| answers that loop (a 3-word sequence repeated 3+ times) | 32 of 39 | 19 of 39 |
| option/command terms used · share not found in the corpus | 93 · 10.8% | 71 · 14.1% |
| answer length (words) | 87.5 | 111.7 |

**What changed.** The adapter's main effect is behaviour: it makes the model **answer**. Without it, the CPT model given
a question mostly lists steps or repeats the question and then loops on a junk token, because the base Qwen2.5-0.5B
(not the Instruct version) never learned to fill an assistant turn. With the adapter it opens with a direct answer in
a helpdesk tone, mean ROUGE-L rises from 0.092 to 0.162 (+76%), it scores higher on 32 of 39 questions, and looping
answers drop from 32 to 19.

**Where the adapter is still limited: factual precision.** On the three test prompts the adapter gets one answer right (nmcli, now with
`ipv4.method manual`; only `nmcli connection up` is missing) and two wrong. Of the three held-out examples shown above, one is fine (`-S` with `pvs`, `vgs`,
`lvs`), one is vague (`auditd_purge_rules`) and one is wrong (`buildah inspect` "creates a new image"). A larger share
of its options and commands are not in the manuals (14.1% vs 10.8%), so the adapter makes the model more confident, not
more correct. And 19 of 39 adapter answers still do not stop cleanly: after the answer they start a new question with
junk words. The most likely reason is the end-of-turn token: the chat template ends every answer with `<|im_end|>`,
but in the *base* Qwen2.5-0.5B checkpoint that token was never trained (its embedding row has the same norm, 0.301, as
the 271 unused padding rows, against a median of 0.461 for ordinary tokens). Input and output embeddings are tied and
our adapter only touches `q_proj` and `v_proj`, so 30 steps cannot teach the model to predict that token reliably. It
learned how to start an answer but not how to end one.

**Both metrics have limits.** ROUGE-L counts overlapping words, not correct commands, and the "not in the corpus" check
only asks whether a term exists in the manuals, not whether it is used correctly (`dnf info` counts as supported even
though it is the wrong answer here). With 39 eval questions the numbers are also somewhat noisy.

**Next improvements, in order of expected effect.** Make the model learn to stop: also train the embedding and output rows
(`modules_to_save=['embed_tokens', 'lm_head']` in the LoRA config), or end each training answer with the
`<|endoftext|>` token, which the base model does know. Then more good pairs. Only about one generated pair in five passes the rules, so generating
over more passages (or two rounds per passage) should give 500–1,000 clean pairs, enough for the adapter to also learn
when to stop. After that, retrieval (giving the model the matching manual page at answer time, i.e. RAG) is the best
way to fix wrong option names, because the model alone does not know them reliably.
""")

# =====================================================================================
md(r"""
---
## Results summary and deliverables
""")

code(r"""
save_json(RESULTS, REPORT_DIR / 'metrics.json')
shutil.make_archive(str(WORKDIR / 'domain_corpus'), 'zip', CORPUS_DIR)

summary = pd.DataFrame([
    ['Step 1', 'raw → clean pages', f"{RESULTS['raw_pages']:,} → {RESULTS['clean_pages']:,} (biggest cut: {RESULTS['biggest_filter']})"],
    ['Step 2', 'tokens · packed train/eval blocks', f"{RESULTS['total_tokens']:,} · {RESULTS['train_blocks']:,} / {RESULTS['eval_blocks']:,}"],
    ['Step 3', 'parameters · layers · heads (KV) · hidden · head dim', f"{RESULTS['trainable_params']:,} · {RESULTS['layers']} · {RESULTS['heads']} ({RESULTS['kv_heads']}) · {RESULTS['hidden']} · {RESULTS['head_dim']}"],
    ['Step 4', 'training loss first → last · steps · minutes', f"{RESULTS['cpt_first_loss']} → {RESULTS['cpt_last_loss']} · {RESULTS['cpt_steps']} · {RESULTS['cpt_minutes']}"],
    ['Step 5A', 'domain PPL base → CPT', f"{RESULTS['base_ppl']:.2f} → {RESULTS['cpt_ppl']:.2f} ({RESULTS['ppl_drop_pct']}% lower)"],
    ['Step 5B', 'forgetting · general PPL change', f"{list(RESULTS['forgetting_verdicts'].values())} · {RESULTS['general_ppl_change_pct']:+}%"],
    ['B1', 'pairs · train / eval · types · top opening', f"{RESULTS['pairs']:,} · {RESULTS['train_pairs']:,} / {RESULTS['eval_pairs']:,} · {RESULTS['pair_types']} · {RESULTS['top_opening_pct']}%"],
    ['B2', 'trainable % · held-out answer loss', f"{RESULTS['lora_trainable_pct']}% · {RESULTS['sft_eval_loss_no_adapter']} → {RESULTS['sft_eval_loss_adapter']}"],
    ['B3', 'ROUGE-L no adapter → adapter B', ' → '.join(str(s['ROUGE-L F1 (mean)']) for s in RESULTS['b3_scores'])],
], columns=['step', 'measure', f'result ({RUN_PROFILE} profile)'])
display(summary)

deliverables = [('notebook with outputs', 'Assignment_1A_CPT_QLoRA.ipynb'),
                ('HTML export', 'Assignment_1A_CPT_QLoRA.html'),
                ('instruction_dataset.jsonl', f"instruction_dataset.jsonl ({RESULTS['pairs']} pairs)"),
                ('domain_corpus/*.txt', f'domain_corpus/ ({len(names)} cleaned .txt files)')]
pd.DataFrame(deliverables, columns=['deliverable', 'file in the submission'])
""")

md(r"""
### Submission checklist
1. This notebook **with outputs** from one clean run of the `full` profile (`Assignment_1A_CPT_QLoRA.ipynb`).
2. Its **HTML export** (`Assignment_1A_CPT_QLoRA.html`).
3. `instruction_dataset.jsonl`, written by B1.
4. `domain_corpus/*.txt`, the cleaned text files written by Step 1.
""")

# =====================================================================================
def build():
    nb = new_notebook(cells=CELLS)
    nb.metadata['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
    nb.metadata['language_info'] = {'name': 'python'}
    if OUT.exists():   # keep any inference text already written
        old = nbformat.read(OUT, as_version=4)
        written = {c.source.splitlines()[0]: c.source for c in old.cells
                   if c.cell_type == 'markdown' and c.source.startswith('#### Inference') and '_pending run_' not in c.source}
        for c in nb.cells:
            # the text in this file wins; notebook text is only kept where this file still says '_pending run_'
            # (an inference typed straight into the notebook and not yet copied here)
            if c.cell_type == 'markdown' and c.source.startswith('#### Inference') and '_pending run_' in c.source:
                c.source = written.get(c.source.splitlines()[0], c.source)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, OUT)
    n_code = sum(c.cell_type == 'code' for c in nb.cells)
    print(f'wrote {OUT} ({len(nb.cells)} cells, {n_code} code)')

if __name__ == '__main__':
    build()
