"""Builds solution/solution.ipynb for LLM Assignment 1A from the cell list below.

The notebook is the deliverable; this script is its source. Edit the cells here, then rebuild.
Rebuild:  python tools/build_notebook.py
Inference cells: the text written here is the source of truth. An inference cell that is still '_pending run_' here
but already written in the target notebook (typed straight into it) is kept, matched by its '#### ✍️' heading,
so no written analysis is lost on a rebuild; copy such text into this file afterwards.
"""
import sys
from pathlib import Path
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

OUT = Path(__file__).resolve().parent.parent / "solution.ipynb"

CELLS = []
def md(s):   CELLS.append(new_markdown_cell(s.strip("\n")))
def code(s): CELLS.append(new_code_cell(s.strip("\n")))

# =====================================================================================
md(r"""
# Assignment 1A: a domain-specific LLM for IT helpdesk work

**End-to-end pipeline: raw PDFs → Continual Pre-Training (CPT) → QLoRA instruction fine-tuning · 15 marks**

| | |
|---|---|
| **Domain** | Enterprise Variant 5: IT Helpdesk & Incident Resolution, using 24 Red Hat Enterprise Linux 9 guides + the Ubuntu Server guide |
| **Model** | `Qwen/Qwen2.5-0.5B` (base, 494M parameters, ungated, ships a chat template) |
| **Tokenizer** | the model's own tokenizer, used in every step (never mixed) |
| **Group** | Ravi Raj Ladha (2025AA05974) · Pankaj Tiwari (2025AA05300) · Sihaam S (2025AA05354) · Thatikonda P Chander Rao (2025AA05783) |

### How this notebook runs
One notebook, two **run profiles**, chosen automatically in the setup cell:

| Profile | Where | What it does |
|---|---|---|
| `full` | any NVIDIA GPU (institute GPU server, Colab T4/A100) | The real run: one full CPT epoch, QLoRA in 4-bit NF4, full evaluation |
| `smoke` | a CPU-only laptop | The same code end to end, with fewer training steps and smaller evaluation samples, to prove the pipeline works before GPU time is spent |

The data steps (1, 2 and B1) are identical in both profiles. Only training length and evaluation sample sizes change.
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

Every step ends with a **✍️ Inference** cell. The assignment marks these as mandatory.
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
pd.set_option('display.max_colwidth', 220)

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
        max_pairs=2000, sft_batch=8, sft_accum=2, sft_epochs=2, sft_max_steps=-1, sft_lr=2e-4,
        sft_max_len=512, sft_eval_limit=None, sft_logging_steps=5, quant_4bit=True, n_gen_eval=100),
    'smoke': dict(
        block_size=512, cpt_batch_accum=(1, 2), cpt_max_steps=30, cpt_lr=2e-5,
        cpt_optim='adafactor',          # CPU laptop: AdamW states would need ~4 GB extra RAM
        cpt_eval_blocks=6, cpt_eval_points=3,
        ppl_max_blocks=20, ppl_batch=2, general_ppl_blocks=10, gen_tokens=120,
        max_pairs=2000, sft_batch=2, sft_accum=1, sft_epochs=1, sft_max_steps=30, sft_lr=2e-4,
        sft_max_len=512, sft_eval_limit=16, sft_logging_steps=1, quant_4bit=False, n_gen_eval=5),
}
# 'debug' = a few-minute pass through every code path (2 steps each), used before any long run.
PROFILES['debug'] = {**PROFILES['smoke'], 'cpt_max_steps': 2, 'cpt_eval_blocks': 2, 'cpt_eval_points': 1,
                     'ppl_max_blocks': 2, 'general_ppl_blocks': 2, 'gen_tokens': 16,
                     'sft_max_steps': 2, 'sft_eval_limit': 2, 'n_gen_eval': 1}
P = PROFILES[RUN_PROFILE]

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
boilerplate and removed. Lines that the PDF wrapped mid-sentence are joined back together.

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
BOILER_LINE = [re.compile(p) for p in [r'^\d{1,4}$', r'^CHAPTER \d+\. ', r'^APPENDIX [A-Z]\. ']]

def normalise_doc(pages_):
    lines_per_page = [[l.strip() for l in p.splitlines() if l.strip()] for p in pages_]
    counts = collections.Counter(l for ls in lines_per_page for l in set(ls))   # on how many pages a line appears
    threshold = max(3, 0.3 * len(pages_))
    cleaned = []
    for ls in lines_per_page:
        keep = [l for l in ls if counts[l] < threshold and not any(b.match(l) for b in BOILER_LINE)]
        merged = []
        for l in keep:   # re-join lines the PDF wrapped mid-sentence
            if merged and not re.search(r'[.:;!?]$', merged[-1]) and re.match(r'[a-z(]', l):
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
assert stats_df['pages'].is_monotonic_decreasing and stats_df['pages'].iloc[-1] > 0
stats_df.to_csv(REPORT_DIR / 'cleaning_stats.csv', index=False)

biggest = stats_df.iloc[1:].sort_values('pages_removed', ascending=False).iloc[0]
RESULTS.update(raw_pages=int(stats_df.pages.iloc[0]), clean_pages=int(stats_df.pages.iloc[-1]),
               clean_words=int(stats_df.words.iloc[-1]), biggest_filter=biggest.step)
print(f'cleaning took {time.time() - t0:.0f} s; biggest impact: {biggest.step} ({biggest.pages_removed:,} pages)')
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
#### ✍️ Inference: Step 1

**What we collected.** 25 official PDFs (24 RHEL 9 guides and the Ubuntu Server guide), 39.2 MB and 4,864 pages.
The cleaning funnel kept 4,457 pages (91.6%) and 1,077,143 words. No document was dropped.
Variant 5 lists five sources (ITIL 4, Microsoft Endpoint Manager, ServiceNow, the RHEL admin guides and the Ubuntu
Server guide). We used the last two: they are complete, freely downloadable PDFs with real commands and procedures,
while the ITIL, Intune and ServiceNow material is web-only, partly paywalled, or overview-level. That makes our
model a Linux-server helpdesk assistant.

**Which filter removed the most, and why.** The **length filter** removed 223 pages (4.6% of the raw pages), the largest cut.
Product manuals carry many pages with almost no text: cover and title pages, blank pages, part dividers and pages that are
only a figure or a short table. The audit shows exactly this (an empty page and the title page of the system-roles guide).
Next was the **boilerplate/TOC filter** (−131), which caught the legal notice and dot-leader table-of-contents pages
(". . . . . ."). These are repeated in every guide, so the model would otherwise learn them by heart.
The per-document table shows the effect. The short *Managing and monitoring security updates* guide kept only 46% of
its pages, because its front matter is large compared with its 13 pages. The Ubuntu guide kept 99%, since it has
little front matter for its size.

**Why MIN_WORDS = 50.** 50 words is about 3–4 sentences, the smallest amount that is real content. At 5 the title
pages, part dividers and figure-only pages would stay in. At 300 we would lose many short but useful pages, such as the
end of a procedure or a page that is mostly one command with its explanation. The average cleaned page is about 240
words, so a 300 threshold would remove a large part of the corpus.

**Near-duplicates.** Exact hashing found 51 identical pages, of two kinds. Some are **shared between guides**,
because Red Hat reuses the same documentation modules: the Stratis encryption page of the storage guide is identical
to one in the file-systems guide. Others repeat **inside one guide**, such as a warning box about USB devices that
appears twice in the virtualization guide. Exact hashing misses pages that are *almost* the same:
the same procedure written for `nmcli` and for `nmtui`, or a page that differs only in a version number, a device
name or a running header. **MinHash with locality-sensitive hashing** over 5-word shingles finds pairs with a
Jaccard similarity above a threshold (e.g. 0.8) without comparing every pair. We note this as a limitation.

**Language filter.** We used **`langdetect`** (a port of Google's n-gram language detector) with a fixed seed, so
the result is the same on every run. It removed only 2 pages, because the guides are written in English. The two
pages it removed were not in another language. They had almost no prose: a table of device paths
(`/dev/disk/by-id/...`) and a leftover dot-leader page. So on this corpus the filter mainly removes non-prose pages.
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
#### ✍️ Inference: Step 2

**Numbers.** The cleaned corpus has **1,848,761 tokens**. The average document is **73,838 tokens**, and the sizes
range from 1,571 (the security-updates guide) to 553,477 (the Ubuntu guide, 30% of all tokens). Packing gives
**3,238 training sequences and 372 held-out sequences** of 512 tokens, and only 441 tokens are dropped as leftovers.
The corpus has 1.72 tokens per word, more than plain English prose (about 1.3), because commands, paths and option
names such as `/etc/NetworkManager/system-connections` split into many sub-word pieces.

**Why reuse the pretrained tokenizer.** The embedding matrix is indexed by the token IDs of this tokenizer. Row 12,345
is the meaning of one specific string. A new tokenizer would assign different strings to those rows, so every learned
embedding, and therefore all pretrained knowledge, would point at the wrong text. CPT is meant to *continue* the
model's training, so the input must be in the same vocabulary it was trained on.

**Packing vs padding.** With padding, each page would be filled up to 512 tokens with pad tokens. Those positions are
still computed, but they are masked out of the loss. Our average cleaned page is 414 tokens, and padding every page
(long pages take several blocks) would have **wasted 31.5% of the compute**. Packing joins all documents into one
stream and cuts it into full blocks, so every computed token is real text and every block trains the model.

**Same token for BOS and EOS.** This is not a problem. At a boundary the model only needs a marker that says
"one document ended, an unrelated one begins". Qwen2.5 was pre-trained with `<|endoftext|>` as exactly this
separator, so it already treats it as a reset point. The direction (start or end) is clear from the position. One
limitation of simple packing remains: attention is not masked at the boundary, so a block can attend across two
documents. This is the standard practice for CPT, and the separator teaches the model to ignore the earlier text.

**Why 512 when the model supports 32K.** Attention memory and compute grow with the square of the sequence length, so
2,048 tokens would cost 16 times more attention than 512, and 32K would not fit a 16 GB T4 at all for training.
512 tokens is still longer than our average page, so most blocks hold a whole page or more of continuous text.
The domain knowledge we want (commands, options, procedures) is local, so long context adds little here.

**Train/eval split.** We first held out 10% of the *documents*, but that gave only 2 small guides: 27 blocks,
0.75% of the tokens, and only 2 of 25 topics. A perplexity on that set would be noisy and would not represent the
domain. Instead we held out one **contiguous window of pages worth about 10% of each document's tokens**, at a
seeded random position. Result: 372 eval blocks, **10.3% of the tokens**, and every guide represented (10.0–13.0% of
each guide). The split is made on whole pages before packing, so no block mixes training and held-out text. Because
each window is contiguous, it touches training text only at its two edges. The eval blocks are shuffled with seed 42,
so the smaller samples used during training and in the smoke profile still cover all guides.
""")

# =====================================================================================
md(r"""
---
## Step 3: Model loading and architecture inspection [2 marks]

**Precision.** The assignment suggests bfloat16 on a T4. Two facts change that choice: a T4 has no native bf16, and if the
*stored weights* are bf16, tiny updates at a 2e-5 learning rate are rounded away. A 0.5B model fits comfortably in fp32
(2 GB), so the weights stay fp32 everywhere. On an Ampere-or-newer GPU, Step 4 adds `bf16=True` **mixed precision**, which
computes in bf16 but keeps fp32 master weights: fast *and* numerically safe.
**Gradient checkpointing** (on in Step 4) recomputes activations during the backward pass instead of storing them,
trading roughly 30% more compute for far less memory.
""")

code(r"""
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float32).to(DEVICE)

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
print(f'lm_head weight shape {tuple(model.lm_head.weight.shape)}: {lm_head_out:,} scores = config.vocab_size ✓ '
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
#### ✍️ Inference: Step 3
**Parameters and architecture.** Qwen2.5-0.5B has **494,032,768 parameters, all trainable**, since CPT updates every
weight. From the config: **24 decoder layers**, **14 attention heads** but only **2 key/value heads** (grouped-query
attention: each KV head is shared by 7 query heads, which makes the KV cache 7 times smaller during generation),
**hidden size 896**, **head dimension 64** (896 / 14), FFN size 4,864 and a 32,768-token context.

**lm_head check.** The prediction head has shape (151,936 × 896), so it outputs one score per entry of
`config.vocab_size` = 151,936 ✓. The tokenizer only uses 151,665 IDs, so 271 rows are never a target. Models pad the
vocabulary like this because 151,936 = 128 × 1,187: the largest matrix multiply in the model (hidden → vocabulary) then
has a dimension divisible by 128, which is how GPU tensor-core kernels tile their work. It also leaves room to add
special tokens later without resizing the model. The cost is small: 271 × 896 unused weights.

**Tied embeddings.** The input embedding and lm_head share one matrix (same memory address). That matrix holds
136,134,656 parameters, **27.6% of the whole model**. Untied, it would add another 136M parameters: 545 MB of fp32
weights, and about 2.2 GB in full training once gradients and the two AdamW states are counted. Small models gain the
most from tying, because the vocabulary matrix is such a large share of their size.

**Precision.** We kept the weights in fp32 (2.0 GB) and used bf16 *mixed precision* on the A100. The brief suggests
bf16 weights on a T4, but a T4 has no native bf16, and bf16-stored weights would round away updates as small as a
2e-5 learning rate produces. Full fine-tuning needs about 7.9 GB before activations (weights + gradients + AdamW),
which a 16 GB T4 also holds with gradient checkpointing.

**Baseline outputs (before CPT).** The base model mostly **continues the text instead of answering**. For prompts 1
and 3 it first writes the rest of a forum post as if it were the person asking ("I have tried the following commands
… What am I doing wrong?", "For example, if I want to know the package that provides `libmysqlclient.so.18` …") and
only then gives an answer. Its commands are a mix of right and wrong:
- firewalld: `firewall-cmd --permanent --add-port=8080/tcp` followed by `firewall-cmd --reload` is **correct**, but it
  then tells the user to edit `/etc/firewalld/fw.rules`, a file that does not exist.
- nmcli: `nmcli device ipv4 address <interface> <address>` is **not valid nmcli syntax**. The real way is
  `nmcli connection modify <profile> ipv4.addresses 192.0.2.1/24 ipv4.method manual`, then `nmcli connection up <profile>`.
- dnf: `dnf list installed | grep <file>` matches package *names*, and only of installed packages, so it **does not
  answer the question**. The right command is `dnf provides <file>`. It also explains a `-g` option that is not in its
  own command.

So the base model knows general Linux and writes in a Stack Overflow style, but its specific commands cannot be
trusted. These three outputs are saved in `baseline_outputs.csv` as the comparison point for Step 5.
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
tokens_seen = total_steps * BATCH * ACCUM * BLOCK_SIZE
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
    print('⚠ the starting loss is close to ln(vocab) ≈ 11.9: the weights look randomly initialised. Re-check Step 3.')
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
#### ✍️ Inference: Step 4
**Starting loss.** The first training loss was **2.353**, and the held-out loss before any update was **2.322**.
A model with random weights spreads its probability evenly over the vocabulary, so its loss is
ln(151,936) ≈ **11.9**. A loss of 2.35 means the model already gives the correct next token a probability of about
e^−2.35 ≈ 9.5% (geometric mean), so the pretrained weights loaded correctly and the model already reads technical
English well.

**Curve and plateau.** The per-step training loss is noisy (1.56–2.44), because every step sees 16 blocks from
different manuals. The moving average falls from about 2.3 to **1.842** (mean of the last 10 steps). The held-out loss
on 64 blocks from every manual, measured every 20 steps, fell steadily: 2.322 → 2.129 (step 20) → 2.020 (60) → 1.958
(100) → 1.927 (140) → 1.912 (180) → **1.910** (203). The moving average is within 5% of its final value from
**step 121**. After step 120 the held-out loss improved by only 0.03, against 0.38 before it. A plateau means one pass
at this learning rate has taught most of what it can: the remaining loss is mostly text that cannot be predicted
(names, numbers, values), and the cosine schedule has by then lowered the learning rate to about 40% of its peak.
Training loss (1.84) and held-out loss (1.91) stay close, and the held-out loss was still falling at the end, so there
is **no overfitting**.

**Hyperparameters.**
- **Peak learning rate 2e-5.** CPT updates all 494M weights, so a large learning rate would overwrite general
  knowledge. 2e-5 still cut the domain loss by 0.4 in one epoch while general-English perplexity rose by only 10.7%
  (Step 5).
- **Warmup 10 steps (5%), then cosine decay to zero.** AdamW starts with zero moment estimates, and the original
  pre-training optimizer state is not available, so the first updates would be badly scaled. Ramping up from zero
  avoids an early spike.
- **203 steps = one epoch** over 3,238 blocks at 16 blocks (8,192 tokens) per step: 1.66M tokens, each seen once,
  which keeps memorisation of the manuals low. The plateau shows that a second epoch would add little and would raise
  forgetting. Weight decay was 0.01 and gradients were clipped at norm 1.0.
- **Clipping was active on every step.** The gradient norm stayed between 4 and 7, above the 1.0 limit, so every
  update was rescaled. That is an extra brake on the step size, and one reason the curve has no spikes.

**If the loss had spiked**, we would first lower the peak learning rate (1e-5) and lengthen the warmup to about 10% of
the steps, then look at the per-block losses for a bad block (for example a page of numbers or a dump of tables).

**Time and hardware.** Training took **86.3 s (1.4 min)** on an **NVIDIA A100-SXM4-80GB** (BITS virtual lab,
Kubeflow notebook server): bf16 mixed precision, gradient checkpointing, micro-batch 8 × accumulation 2, about
19,100 tokens/s. The final CPT model and its tokenizer are saved in `runs/full/cpt_model/` (1.99 GB) for Step 5 and Part B.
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
#### ✍️ Inference: Step 5
**Perplexity.** On all **372 held-out blocks** (190,464 tokens from pages the model never trained on, all 25 manuals)
the base model scores **PPL 10.57** (95% CI 10.10–11.06) and the CPT model **6.96** (95% CI 6.62–7.30): a **34.2%
reduction**, inside the expected 10–40% and towards its upper end. The confidence intervals do not overlap, and the
CPT model has a lower loss on **99.5% of the blocks** (370 of 372), so the gain is spread over every manual rather than
coming from a few. The reduction is large because the corpus is narrow and regular: one vendor's writing style,
recurring command patterns, the documentation IP ranges (192.0.2.x, 2001:db8::), and the same Prerequisites /
Procedure / Verification layout everywhere. The held-out pages come from the same manuals as the training pages, so
part of the gain is learning that style.

**Base vs CPT on the 3 domain prompts.** The CPT model now writes like Red Hat documentation. It answers prompts 1 and
2 directly instead of first writing a forum question, and uses `#` root prompts and a "Verification" step. For nmcli
it gives a correct sequence of real commands: `nmcli connection modify <connection_name> ipv4.addresses
"192.0.2.1/30"`, then `ipv6.addresses` and `ipv4.gateway`, all valid nmcli properties, where the base model invented
`nmcli device ipv4 address`. It still leaves out `ipv4.method manual` and activating the profile. Other facts are only
partly better:
- for firewalld it tells the user to edit `/etc/firewall.conf` with `vi` and write a `firewall-cmd` line into it
  (firewalld has no such file), although the two real commands it then gives are right;
- for dnf it invents `--list-contents` / `dnf list-contents` together with made-up output (the right command is
  `dnf provides <file>`).

CPT taught the vocabulary and the form strongly, and the facts only partly.

**Forgetting.** All three general facts were **Retained**: Paris, 100 °C (the CPT model even dropped the base
model's wrong "ice melts at −30 °F") and 300,000 km/s. The quantitative check shows a small, real cost:
general-English (WikiText-2, 200 blocks) perplexity rose from **16.86 to 18.67 (+10.8%)**. There is also a visible sign
of domain drift: after "Paris." the CPT model goes on with "1. Open the terminal in your browser: `$ open
http://localhost:8080`". Forgetting stayed mild because the learning rate was low (2e-5), training was one epoch of
203 steps (1.66M tokens, tiny next to the trillions of tokens of pre-training), the learning rate decayed to zero, and
every update was clipped.

**If it had degraded**, two fixes: (1) lower the learning rate 10× (2e-6) or halve the number of steps; (2) **replay**:
mix 5–20% general text (for example WikiText or web text) into the CPT blocks so the general distribution keeps being
rehearsed. Training CPT through LoRA, which freezes the base weights, is a third option.

**Why lower domain PPL does not mean better answers.** Perplexity measures how well the model predicts the next token
of manual text, so it rewards writing *like* the manual. Answering a question needs more: recognising a question,
replying in an assistant turn, choosing the right procedure and stopping. Given a question, the CPT model still just
continues a document. A fluent but wrong option such as `--list-contents` costs almost nothing in perplexity, because
it looks exactly like a Red Hat option, and the few tokens that decide correctness are a tiny share of all the tokens
averaged. That is why Part B adds instruction tuning and judges the model on answers.
""")

# =====================================================================================
md(r"""
---
# PART B: Instruction fine-tuning with QLoRA

## B1: Instruction dataset creation [2 marks]

**Method: heuristic template conversion** from the cleaned Step 1 corpus. The RHEL guides are organised as numbered
sections such as `1.7.3. Assigning a network interface to a zone`, so every section is a ready-made Q&A pair:
- **instruction** = a helpdesk-style question built from the section title (*"Walk me through assigning a network interface to a zone on RHEL 9."*);
- **response** = the opening ~160 words of that section, cut at a sentence end. It is taken verbatim from the manual,
  so it is **grounded by construction**: no outside facts.

This is free, fully reproducible (seeded) and needs no API key. Its known costs (stiff phrasing, answers that stop
mid-procedure) are measured and discussed below. The LLM-based alternative and its exact prompt template follow the code.
""")

code(r"""
SECTION = re.compile(r'^(\d+(?:\.\d+)+)\.?\s+([A-Z][^\n]{3,100})$')
SKIP_TITLES = ('additional resources', 'prerequisites', 'verification', 'next steps', 'procedure', 'troubleshooting')

def sections(text):
    # Split a cleaned manual into (title, body lines) at numbered headings like "4.2. Configuring zones".
    secs, cur = [], None
    for line in text.splitlines():
        line = line.strip()
        m = SECTION.match(line)
        if m:
            cur = [m.group(2), []]; secs.append(cur)
        elif cur and not cur[1] and cur[0].isupper() and line.isupper():
            cur[0] += ' ' + line            # an ALL-CAPS title that wrapped onto a second line
        elif cur:
            cur[1].append(line)
    return secs

WORD = re.compile(r'[A-Za-z][A-Za-z0-9_-]*')

def case_map(text):
    # RHEL headings are ALL CAPS in the PDFs. Recover each word's real spelling from the running text
    # (NetworkManager, SELinux, BIND, nmcli), skipping headings and sentence starts, whose capitals say nothing.
    counts = collections.defaultdict(collections.Counter)
    for line in text.splitlines():
        if line.isupper():
            continue
        toks = line.split()
        for i, tk in enumerate(toks):
            if i == 0 or toks[i - 1].endswith(('.', ':', '?', '!')):
                continue
            for w in WORD.findall(tk):
                counts[w.lower()][w] += 1
    cmap = {}
    for low, c in counts.items():
        form, n = c.most_common(1)[0]
        if form != low and form[1:] == form[1:].lower() and not form.isupper() and n < 0.8 * sum(c.values()):
            form = low                    # plain "Capitalised" only counts as a proper noun if it nearly always is
        cmap[low] = form
    return cmap

def restore_case(title, cmap):
    return WORD.sub(lambda m: cmap.get(m.group().lower(), m.group().lower()), title)

def make_pair(title, body_words, product, cmap):
    if title.isupper():
        title = restore_case(title, cmap)
    first = title.split()[0]
    proper = first[1:] != first[1:].lower() or first.lower() in ('linux', 'ubuntu', 'red')   # RHEL, NetworkManager...
    t = title if proper else title[0].lower() + title[1:]
    rng = random.Random(title)            # same title -> same template, so the dataset is reproducible
    if title.split()[0].lower().endswith('ing'):
        q = rng.choice([f'Walk me through {t} on {product}.', f'What are the steps for {t} on {product}?',
                        f'How do I go about {t} on {product}?'])
    else:
        q = rng.choice([f'Explain {t} in {product}.', f'What should an admin know about {t} on {product}?'])
    resp = ' '.join(body_words[:160])
    cut = resp.rfind('. ')
    if cut > 200:
        resp = resp[:cut + 1]             # end on a full sentence
    return q, resp

pairs, skipped = [], collections.Counter()
for f in sorted(CORPUS_DIR.glob('*.txt')):
    product = 'Ubuntu Server' if 'ubuntu' in f.stem else 'RHEL 9'
    doc_text = f.read_text(encoding='utf-8')
    cmap = case_map(doc_text)
    for title, body in sections(doc_text):
        words_ = ' '.join(body).split()
        if title.lower().startswith(SKIP_TITLES):
            skipped['generic title'] += 1; continue
        if len(words_) < 40:
            skipped['section under 40 words'] += 1; continue
        if sum(w.isalpha() for w in words_[:160]) < 0.5 * min(160, len(words_)):
            skipped['mostly code/table, little prose'] += 1; continue
        q, a = make_pair(title, words_, product, cmap)
        pairs.append({'instruction': q, 'response': a, 'source': f.stem})

seen_q = set()                            # drop repeated questions, keep the first one
n_before = len(pairs)
pairs = [p for p in pairs if not (p['instruction'] in seen_q or seen_q.add(p['instruction']))]
skipped['duplicate question'] = n_before - len(pairs)
print(f'{len(pairs):,} candidate pairs · skipped: {dict(skipped)}')
""")

code(r"""
MAX_PAIRS = P['max_pairs']        # 2000: about 0.5M tokens, which a T4 trains on in about 20 minutes
random.Random(SEED).shuffle(pairs)
pairs = pairs[:MAX_PAIRS]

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
assert len(train_pairs) + len(eval_pairs) == len(pairs) and abs(len(train_pairs) / len(pairs) - 0.8) < 0.01

# Grounding check: every response must appear verbatim (whitespace-normalised) in its source document.
norm_docs = {k: ' '.join(v.split()) for k, v in texts.items()}
grounded = np.mean([' '.join(p['response'].split()) in norm_docs[p['source']] for p in pairs]) * 100

tok_lens = np.array([len(tok(p['instruction'] + ' ' + p['response'])['input_ids']) for p in pairs])
by_source = collections.Counter('Ubuntu Server' if 'ubuntu' in p['source'] else 'RHEL 9' for p in pairs)
b1 = pd.DataFrame([['pairs written', len(pairs)], ['train / eval (seed 42)', f'{len(train_pairs)} / {len(eval_pairs)}'],
                   ['avg / max tokens per pair', f'{tok_lens.mean():.0f} / {tok_lens.max()}'],
                   ['total tokens', f'{tok_lens.sum():,}'], ['pairs by product', dict(by_source)],
                   ['responses found verbatim in the corpus', f'{grounded:.1f}%']], columns=['B1 dataset', 'value'])
RESULTS.update(pairs=len(pairs), train_pairs=len(train_pairs), eval_pairs=len(eval_pairs),
               avg_pair_tokens=round(float(tok_lens.mean())), grounded_pct=round(grounded, 1))
display(b1)

fig, ax = plt.subplots(figsize=(8, 2.8))
ax.hist(tok_lens, bins=40, color='#8b5cf6'); ax.axvline(P['sft_max_len'], color='#ef4444', ls='--', label='max_length')
ax.set_xlabel('tokens per instruction + response'); ax.set_ylabel('pairs'); ax.legend(); ax.set_title('Instruction pair lengths')
plt.tight_layout(); plt.savefig(REPORT_DIR / 'instruction_lengths.png', dpi=120); plt.show()
pd.DataFrame(pairs[:5])[['instruction', 'response']]
""")

md(r"""
<details><summary><b>Alternative: synthetic generation with an external LLM (exact prompt template)</b></summary>

Not used in this run. If an LLM generates the pairs instead, the assignment requires the exact prompt. This one would be
sent once per ~800-word chunk of a `domain_corpus/*.txt` file:

```
Read the text below and generate 10 instruction-response pairs in JSON format based ONLY on this text.
Each entry must have "instruction" and "response" keys. Instructions should read like real helpdesk
questions from a Linux administrator. Responses must use only facts, commands and file paths that
appear in the text. Return a JSON list and nothing else.

TEXT:
<chunk>
```
The JSON would then be parsed, and entries whose commands or paths do not occur in the chunk dropped before the split.
</details>
""")

md(r"""
#### ✍️ Inference: B1
**Method: heuristic template conversion.** The RHEL guides are split at their numbered headings (`4.2. Configuring
zones`). Each heading becomes a question through seeded templates ("Walk me through …", "How do I go about …", "What
should an admin know about … on RHEL 9?", "Explain …"), and the answer is the first ~160 words of that section, cut at
a sentence end. We chose this because it is free, fully reproducible (seed 42), needs no API key, sends no data
outside, and is **grounded by construction**. From 2,460 candidate pairs we skipped 55 generic titles
(Prerequisites, Verification…), 103 sections under 40 words, 27 sections that are mostly code or tables, and 268
repeated questions.

**Weaknesses visible in the samples.**
1. **Answers are the opening of a section, not a full answer.** For *"Walk me through creating virtual machines by
   using the command line"* the answer is the Prerequisites list flattened into sentences ("Virtualization is enabled
   on your host system. You have a sufficient amount of system resources…"), and it stops before the actual
   `virt-install` command. The model learns to start with prerequisites and to stop before the procedure.
2. **Lists lose their structure.** Bullets and numbered steps are joined into running text.
3. **Phrasing is stiff and repetitive**, and some casing is still wrong ("Explain remote system Manager in the web console").
4. **The sources are unbalanced: 1,973 RHEL pairs vs 27 Ubuntu pairs.** The Ubuntu guide is 30% of the tokens, but it
   does not use numbered `1.2.3.` headings, so the splitter finds few sections in it.
5. **Questions come from titles, not from real problems.** There are no troubleshooting-style questions like "port
   8080 is still closed after I added it".

**Size.** We capped the set at **2,000 pairs**, averaging **203 tokens** (max 610), 406,962 tokens in total. Over 2
epochs that is about 0.81M training tokens: roughly 20 minutes on a T4, and 2.1 minutes on the A100 we used. A few
thousand pairs is enough for LoRA to learn an answer format and style, which is the goal here, and more templated text
of the same kind would mostly repeat the same patterns. The few pairs longer than 512 tokens (with the system prompt)
are truncated by the trainer.

**Split.** Shuffled with **seed 42**, then **1,600 train / 400 eval (80/20)**: `instruction_train.jsonl`,
`instruction_eval.jsonl`, plus the full `instruction_dataset.jsonl` (deliverable 3).

**Grounding.** Every response is copied word for word from the cleaned manual, and we checked it: **100% of the
responses appear verbatim** (whitespace-normalised) in their source document. Questions use only the heading's own
words inside a fixed template. Sections that are mostly code are skipped so that answers are explanations, and no
external model writes any text, so no outside facts can enter. The prompt we would use for the LLM alternative is
documented above.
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
answering, not on re-typing the question.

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
def to_prompt_completion(p):
    return {'prompt': [{'role': 'system', 'content': SYSTEM_PROMPT}, {'role': 'user', 'content': p['instruction']}],
            'completion': [{'role': 'assistant', 'content': p['response']}]}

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
#### ✍️ Inference: B2
**Adapter: B (Balanced).** r = 16, α = 32 (scaling α/r = 2), on `q_proj` and `v_proj`, dropout 0.05.
`print_trainable_parameters` reports **1,081,344 trainable of 495,114,112 = 0.218%**. That matches the hand count:
24 layers × (q: 16 × (896 + 896) + v: 16 × (896 + 128)) = 1,081,344. We chose B because the training set is 1,600
pairs of procedural text. Adapter A (r = 8) halves the capacity and risks underfitting multi-step procedures. Adapter C
(r = 32 + `o_proj`) has about 2.7× the parameters, which on this little data mainly adds overfitting risk, memory and
time. B is the stated quality/cost balance. The CPT model is frozen in **4-bit NF4 with double quantization**: 0.72 GB
instead of 1.98 GB in fp32, and peak GPU memory during training was only **2.27 GB**.

**Hyperparameters.** Micro-batch 8 × accumulation 2 = **16 pairs per step**, **LR 2e-4** with cosine decay and 10
warmup steps, **2 epochs = 200 steps**, **max length 512**, no weight decay, bf16 compute, gradient checkpointing, the
model's chat template with a fixed system prompt, and **loss on the answer tokens only**. Training took 2.1 min on the A100.

**Why the LR is 10× higher than in CPT.** LoRA's B matrix starts at zero, so the adapter begins as an exact no-op,
and about 1M parameters have to grow from zero into a useful low-rank update within 200 steps. That needs larger
steps. The 494M base weights are frozen and quantized, so even a high learning rate cannot overwrite the pretrained
knowledge. In CPT, 2e-4 on every weight would have damaged general knowledge badly. 1e-4 to 2e-4 is the usual QLoRA range.

**Train vs eval: no overfitting.** The held-out answer loss on all 400 eval pairs went **2.159 (no adapter) → 1.918
(0.5 epoch) → 1.887 (1 epoch) → 1.880 (1.5) → 1.880 (2 epochs)**, and mean token accuracy went from 55.9% to 59.8%.
The training loss ended in the same range (1.82–1.98 at the last logs, 1.967 averaged over training). The eval loss
never rose and stayed at or below the training loss, so the adapter did not overfit. Almost all of the gain (0.24 of
0.28) came in the first half epoch, so a third epoch would add little. The limit is the data quality (B1), not the
amount of training.

**Adapter size.** The saved adapter is **2.2 MB**, about **0.11% of the 1.98 GB** CPT model. In production that means
the large base model is loaded once and many small adapters (per team, task or customer) are swapped onto it, with
`set_adapter` or a multi-LoRA server. Each adapter is cheap to store, version, ship, A/B-test and roll back, and
training a new one takes minutes. For a single adapter, it can be merged into the base weights for the lowest latency.
""")

# =====================================================================================
md(r"""
## B3: Evaluation analysis [1 mark]

**Qualitative:** the same 3 domain prompts through four configurations, so each change is isolated:
base (raw) → CPT (raw) → CPT + chat template *without* adapter → CPT + chat template + **Adapter B**.

**Quantitative** (on held-out instruction pairs the adapter never saw):
- **ROUGE-L F1** against the manual's own answer: word-level overlap of the longest common subsequence;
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
def unsupported_rate(answer):
    found = OPTION.findall(answer)
    return (sum(t not in corpus_terms for t in found) / len(found), len(found)) if found else (0.0, 0)

sample_pairs = eval_pairs[:P['n_gen_eval']]
t0 = time.time()
scores = []
# every answer is kept, so each score (and every flagged option) can be checked by reading the answer itself
answers = pd.DataFrame({'instruction': [p['instruction'] for p in sample_pairs],
                        'reference (manual)': [p['response'] for p in sample_pairs]})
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
    scores.append({'model': label, 'ROUGE-L F1 (mean)': round(float(np.mean(r)), 3),
                   'answer length (words)': round(float(np.mean([len(o.split()) for o in outs])), 1),
                   'options/commands used': n_terms,
                   'unsupported by corpus (%)': round(100 * sum(rt * n for rt, n in u) / n_terms, 1) if n_terms else 0.0})
    if use_adapter:
        examples = pd.DataFrame({'instruction': [p['instruction'] for p in sample_pairs[:3]],
                                 'reference (manual)': [p['response'][:300] for p in sample_pairs[:3]],
                                 'adapter B answer': [o[:300] for o in outs[:3]]})
score_df = pd.DataFrame(scores)
score_df.to_csv(REPORT_DIR / 'b3_scores.csv', index=False)
answers.to_csv(REPORT_DIR / 'b3_answers.csv', index=False)
RESULTS['b3_scores'] = score_df.to_dict('records')
RESULTS['b3_pairs_scored'] = len(sample_pairs)
print(f'{len(sample_pairs)} held-out questions × 2 configurations in {(time.time() - t0) / 60:.1f} min')
display(score_df)
examples
""")

md(r"""
#### ✍️ Inference: B3
**The 3 domain prompts, four configurations.**

| Prompt | CPT + chat, no adapter | CPT + Adapter B |
|---|---|---|
| firewalld, port 8080 | invents `--add-rule='type=tcp priority=51 port=8080'` and `--list-all-ports`, then loops on the junk token "ITIVE" | answers directly in the manual's voice with the **correct** `firewall-cmd --permanent --add-port=8080/tcp`, but **leaves out `firewall-cmd --reload`**, which the permanent rule needs before it takes effect; then drifts into closing the port (`--remove-port`, also correct) |
| nmcli, static IPv4 | does not answer: generates more questions ("How do I configure a static IPv6 address…") followed by the junk token "eniable" | **correct commands**: `nmcli connection modify enp1s0 ipv4.addresses '192.0.2.1/30'` and `… ipv4.gateway '198.51.100.2'`, but the prose around them wrongly says "use the ip command", and `ipv4.method manual` and `nmcli connection up` are missing |
| dnf, file → package | does not answer: it writes a fake manual section ("10.2. THE DNF COMMANDS FOR FILE INFORMATION") with an invented `dnf -i` option | `dnf --listfiles <file>`: `--listfiles` exists, but on `dnf repoquery`, and it lists the files *of* a package (the reverse direction); the right answer is `dnf provides <file>`. It then makes up an output table with fake URLs |

**None of the configurations produced `dnf provides`.** The adapter clearly improved the **form** (it answers, in
the manual's style, with the right utilities), and on two of the three prompts its core command is right, but every
answer is incomplete or wrapped in wrong details. One more observation: between two identical runs some of these
greedy answers changed, because GPU arithmetic is not bit-identical from run to run. A single answer is fragile
evidence, which is why we also scored 100 questions.

**Held-out questions (100 pairs the adapter never saw; every answer is in `reports/b3_answers.csv`).**

| | no adapter | Adapter B |
|---|---|---|
| ROUGE-L F1 vs the manual's answer (mean / median) | 0.114 / 0.106 | **0.175 / 0.169** |
| questions where this configuration scores higher | 19% | **81%** |
| answers stuck in a junk-token loop ("eniable", "ITIVE"…) | **62 of 100** | **0 of 100** |
| option/command terms used · share not in the corpus | 205 · 21.5% | 255 · **26.3%** |
| answers with at least one term not in the corpus | 9 | **22** |

The adapter's answers are much closer to the manual (ROUGE-L +54%), and it never falls into the loops that ruin 62% of
the answers without it. Our hallucination proxy points the other way. The adapter writes more options, and a larger
share of them **appear nowhere in the manuals**: `--convert` (10 times), `--enable-block-discard`,
`dnf-update-plugin`, `--remove-dns`, `--listupdates`, `--list-repositories`. They look exactly like real RHEL options:
style without grounding. (The 50-question sample of our first run showed the same direction, 27.8% → 39.1%; the
larger sample gives the more reliable size.) Both measures have limits. ROUGE rewards overlapping wording, not correct
commands, and the proxy only checks that a term exists in the corpus, not that it is used correctly (so the misused
`--listfiles` counts as supported).

**Does the adapter answer where the base model only continued text?** Yes, and that is its main effect. Without the
adapter, the CPT model given the chat template mostly did not answer. It produced more questions, fake manual
sections or junk-token loops (62 of 100 held-out answers), because the base Qwen2.5-0.5B (not the -Instruct version)
was never trained to fill an assistant turn: the chat-template tokens are in its vocabulary but never learned that
role. 200 steps of instruction tuning taught the turn structure (read the user's question, reply in the assistant
turn, start with the answer). That is what instruction tuning is for: it changes the *behaviour* and format, while the
*knowledge* still comes from pre-training and CPT. That is why the adapter cannot fix commands the model never knew well.

**One concrete improvement: better training answers.** Build each answer from the section's **Procedure** (the
numbered steps with their exact commands) instead of its opening lines. Write task-style questions from the text with
an external LLM, but keep our grounding check (drop any pair whose commands or paths do not occur in the source page),
and add enough Ubuntu pairs to balance the sources. Only then is Adapter C (more capacity) worth trying. At inference
time, retrieving the matching manual page (RAG) would ground the exact options that the model alone gets wrong.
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
    ['B1', 'pairs · train / eval · grounded', f"{RESULTS['pairs']:,} · {RESULTS['train_pairs']:,} / {RESULTS['eval_pairs']:,} · {RESULTS['grounded_pct']}%"],
    ['B2', 'trainable % · held-out answer loss', f"{RESULTS['lora_trainable_pct']}% · {RESULTS['sft_eval_loss_no_adapter']} → {RESULTS['sft_eval_loss_adapter']}"],
    ['B3', 'ROUGE-L no adapter → adapter B', ' → '.join(str(s['ROUGE-L F1 (mean)']) for s in RESULTS['b3_scores'])],
], columns=['step', 'measure', f'result ({RUN_PROFILE} profile)'])
display(summary)

deliverables = [('notebook with outputs', 'this file (exported by run.py, or File → Download)'),
                ('HTML export', 'jupyter nbconvert --to html solution.ipynb'),
                ('instruction_dataset.jsonl', DATA_DIR / 'instruction_dataset.jsonl'),
                ('domain_corpus/*.txt (zipped)', WORKDIR / 'domain_corpus.zip')]
pd.DataFrame(deliverables, columns=['deliverable', 'location'])
""")

md(r"""
### Submission checklist
1. This notebook **with outputs** from one clean run of the `full` profile.
2. Its **HTML export** (`run.py` writes it automatically).
3. `instruction_dataset.jsonl` from `WORKDIR/data/`.
4. `domain_corpus.zip` from `WORKDIR/` (the cleaned `.txt` files).
""")

# =====================================================================================
def build():
    nb = new_notebook(cells=CELLS)
    nb.metadata['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
    nb.metadata['language_info'] = {'name': 'python'}
    if OUT.exists():   # keep any inference text already written
        old = nbformat.read(OUT, as_version=4)
        written = {c.source.splitlines()[0]: c.source for c in old.cells
                   if c.cell_type == 'markdown' and c.source.startswith('#### ✍️') and '_pending run_' not in c.source}
        for c in nb.cells:
            # the text in this file wins; notebook text is only kept where this file still says '_pending run_'
            # (an inference typed straight into the notebook and not yet copied here)
            if c.cell_type == 'markdown' and c.source.startswith('#### ✍️') and '_pending run_' in c.source:
                c.source = written.get(c.source.splitlines()[0], c.source)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, OUT)
    n_code = sum(c.cell_type == 'code' for c in nb.cells)
    print(f'wrote {OUT} ({len(nb.cells)} cells, {n_code} code)')

if __name__ == '__main__':
    build()
