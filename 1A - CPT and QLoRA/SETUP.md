# Assignment 1A: setup and run steps

The full solution notebook is `submission/assignment_1a.ipynb`. It runs top to bottom on the BITS Prayogshala Kubeflow
server (A100 or L40S) with the course venv and `labkit.py`. Read `docs/1A-explained.pdf` first for the ideas.

## Files

| File | What it is |
|---|---|
| `submission/assignment_1a.ipynb` | The complete notebook to run and submit (first-person inferences drafted, `⟨…⟩` = fill from the run) |
| `docs/1A-explained.pdf` (+ `.html` source) | Detailed, simple explanation of every step, numbers and viva questions |
| `docs/1A-team-brief.pdf` (+ `.html` source) | One-page plan for the team: who owns what, how to run, checklist |
| `practice.ipynb`, `explainer.html`, `guide.md` | The earlier learning version with `# TODO` blanks (practice only, not for submission) |
| `../../../Prayogshala/` | `setup_env.sh`, `check_env.py`, `labkit.py` from the course |

## 0. Download the 24 RHEL 9 guides in your browser (once, ~10 minutes)

Red Hat's site refuses scripted downloads (HTTP 403), so the notebook cannot fetch these. Open each link below in a
browser; the PDF downloads with its original name (`Red_Hat_Enterprise_Linux-9-...-en-US.pdf`). Keep the names: the
notebook renames them itself. Upload all 24 into `~/data/llm_assignment_1a/domain_pdfs/` on Prayogshala (create the
folder in the JupyterLab file browser). The other 7 PDFs (Ubuntu, Debian, TLDP) download automatically.

If you skip this, the notebook still runs on the 7 automatic PDFs, but the corpus is smaller and the three evaluation
prompts (firewalld, nmcli, dnf) come from the RHEL guides, so the results are weaker.

1. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_basic_system_settings/Red_Hat_Enterprise_Linux-9-Configuring_basic_system_settings-en-US.pdf>
2. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_firewalls_and_packet_filters/Red_Hat_Enterprise_Linux-9-Configuring_firewalls_and_packet_filters-en-US.pdf>
3. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_and_managing_networking/Red_Hat_Enterprise_Linux-9-Configuring_and_managing_networking-en-US.pdf>
4. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_storage_devices/Red_Hat_Enterprise_Linux-9-Managing_storage_devices-en-US.pdf>
5. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_file_systems/Red_Hat_Enterprise_Linux-9-Managing_file_systems-en-US.pdf>
6. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_and_managing_logical_volumes/Red_Hat_Enterprise_Linux-9-Configuring_and_managing_logical_volumes-en-US.pdf>
7. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_software_with_the_dnf_tool/Red_Hat_Enterprise_Linux-9-Managing_software_with_the_dnf_tool-en-US.pdf>
8. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/securing_networks/Red_Hat_Enterprise_Linux-9-Securing_networks-en-US.pdf>
9. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/security_hardening/Red_Hat_Enterprise_Linux-9-Security_hardening-en-US.pdf>
10. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/using_selinux/Red_Hat_Enterprise_Linux-9-Using_selinux-en-US.pdf>
11. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_authentication_and_authorization_in_rhel/Red_Hat_Enterprise_Linux-9-Configuring_authentication_and_authorization_in_rhel-en-US.pdf>
12. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_monitoring_and_updating_the_kernel/Red_Hat_Enterprise_Linux-9-Managing_monitoring_and_updating_the_kernel-en-US.pdf>
13. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/monitoring_and_managing_system_status_and_performance/Red_Hat_Enterprise_Linux-9-Monitoring_and_managing_system_status_and_performance-en-US.pdf>
14. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/deploying_web_servers_and_reverse_proxies/Red_Hat_Enterprise_Linux-9-Deploying_web_servers_and_reverse_proxies-en-US.pdf>
15. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_networking_infrastructure_services/Red_Hat_Enterprise_Linux-9-Managing_networking_infrastructure_services-en-US.pdf>
16. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_and_using_network_file_services/Red_Hat_Enterprise_Linux-9-Configuring_and_using_network_file_services-en-US.pdf>
17. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/automating_system_administration_by_using_rhel_system_roles/Red_Hat_Enterprise_Linux-9-Automating_system_administration_by_using_rhel_system_roles-en-US.pdf>
18. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_systems_using_the_rhel_9_web_console/Red_Hat_Enterprise_Linux-9-Managing_systems_using_the_rhel_9_web_console-en-US.pdf>
19. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/building_running_and_managing_containers/Red_Hat_Enterprise_Linux-9-Building_running_and_managing_containers-en-US.pdf>
20. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_and_managing_virtualization/Red_Hat_Enterprise_Linux-9-Configuring_and_managing_virtualization-en-US.pdf>
21. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/managing_and_monitoring_security_updates/Red_Hat_Enterprise_Linux-9-Managing_and_monitoring_security_updates-en-US.pdf>
22. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/upgrading_from_rhel_8_to_rhel_9/Red_Hat_Enterprise_Linux-9-Upgrading_from_rhel_8_to_rhel_9-en-US.pdf>
23. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/deploying_mail_servers/Red_Hat_Enterprise_Linux-9-Deploying_mail_servers-en-US.pdf>
24. <https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/pdf/configuring_and_using_database_servers/Red_Hat_Enterprise_Linux-9-Configuring_and_using_database_servers-en-US.pdf>

## 1. Prayogshala session (once per slot)

1. Sign in at <https://prayogshala.bits-pilani.ac.in/auth/login> with the BITS ID → **Launch Lab** → book a slot → **Start Session** → sign in again on the dex page.
2. Kubeflow dashboard → **Volumes**: create a 15 GB volume on `nfs-client` named **`data`** (labkit detects `/home/jovyan/data`). Only once; it persists.
3. **Notebooks → New notebook**: JupyterLab, image `10.152.183.210:5000/bits-sudo-jupyter-pytorch-cuda-full`, workspace volume 6 GB, attach the `data` volume, *Advanced options → Toleration group* → **A100** or **L40S**.
4. Connect. In the JupyterLab file browser go into `data/` and upload: `setup_env.sh`, `check_env.py`, `labkit.py` (from `C:\dev\ai-ml\Prayogshala\`) and `assignment_1a.ipynb`. Then create `llm_assignment_1a/domain_pdfs/` and upload the 24 RHEL PDFs into it (step 0).

## 2. Environment (first session only)

In a JupyterLab terminal:

```bash
cd ~/data            # the NFS data volume; never work in the pod home
bash ./setup_env.sh  # ~2-4 min: builds ./venv (inherits the image's torch + CUDA), registers kernel "Python (LLM venv)"
./venv/bin/python ./check_env.py   # must end with "All checks passed"
```

The notebook's first cell installs only what the venv lacks (`pymupdf`, `langdetect`); it never upgrades pinned packages.

## 3. Run

1. Open `assignment_1a.ipynb` → **Kernel → Change Kernel → Python (LLM venv)**.
2. **Run → Run All Cells.** The first cell prints the GPU; it must say `device=cuda` and the GPU name.
3. Model choice is automatic: `Qwen/Qwen2.5-1.5B` with 1024-token blocks on a GPU with ≥ 24 GB, otherwise `Qwen/Qwen2.5-0.5B` with 512.

Expected time on an A100 (rough; the L40S is a little slower):

| Part | Time |
|---|---|
| Step 1 download + extract + clean (~31 PDFs) | 5-10 min (CPU bound; langdetect is the slow bit) |
| Step 2 tokenise + pack | 2-4 min |
| Step 3 load + baseline | 1-2 min |
| Step 4 CPT, one epoch | see `SMOKE-RESULTS` below for the token count; roughly 15-30 min |
| Step 5 perplexity + forgetting | 2-4 min |
| B1 + B2 QLoRA (2 epochs, ≤ 2,400 train pairs) | 10-20 min |
| B3 + zip | 1-2 min |

**If the slot ends mid-run:** start a new session, open the notebook, Run All again. PDFs already on disk are not
downloaded again, and Step 4 / B2 skip training when `cpt_model/` / `qlora_adapter_B/` already exist
(`RETRAIN = True` in Step 4 forces a fresh run). Steps 1-2 are cheap and simply recompute.

## 4. Outputs (all under `~/data/llm_assignment_1a/`)

| Path | Deliverable? |
|---|---|
| `domain_corpus/*.txt` and `domain_corpus.zip` | yes: cleaned corpus |
| `data/instruction_dataset.jsonl` | yes |
| `data/cpt_loss_curve.png`, `data/perplexity.csv`, `data/forgetting_check.csv`, `data/final_comparison.csv` | evidence for the inferences |
| `cpt_model/` (~3.1 GB) | needed by Step 5 and Part B; delete after submission |
| `qlora_adapter_B/` (~20 MB) | the trained adapter |

## 5. Submit

1. In JupyterLab: right-click the notebook → **Download** (it has all outputs).
2. HTML export, on the server terminal or locally: `jupyter nbconvert --to html assignment_1a.ipynb`.
3. Download `domain_corpus.zip` and `data/instruction_dataset.jsonl`.
4. Replace every `⟨…⟩` in the inference cells with the real numbers and observations (search the notebook for `⟨`).

## 6. Disk budget (15 GB volume)

venv 2-4 GB · HF cache for Qwen2.5-1.5B 3.1 GB · CPT model 3.1 GB · PDFs/text/parquet < 1 GB · adapter 20 MB.
No intermediate checkpoints are written (`save_strategy="no"`). `labkit.disk_report()` (last cell) prints usage.
If space runs out: `labkit.cleanup()` or delete `~/data/lab-work/`.

## 7. Local dry run (already done, for reference)

Before using GPU time, the whole notebook was executed on a laptop CPU in **smoke mode**: real data pipeline
(all 25 PDFs, cleaning, tokenisation, packing, instruction pairs) but a tiny random Qwen2 model and 3-4 training steps,
with the same pinned library versions as the Prayogshala venv (transformers 4.46.3, trl 0.12.1, peft 0.13.2).

```bash
# WSL Ubuntu, venv with the pinned versions + torch CPU
export A1A_SMOKE=1
jupyter nbconvert --to notebook --execute --output executed.ipynb assignment_1a.ipynb
```

Smoke mode only skips 4-bit loading (bitsandbytes needs CUDA); everything else is the same code path.
