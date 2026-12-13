#!/usr/bin/env bash
# One-shot environment setup for the BITS virtual lab (Kubeflow notebook server, image jupyter-pytorch-cuda-full,
# NVIDIA driver 535 = CUDA 12.2). Run it at the start of every session: packages live in /opt/conda, which is
# outside the workspace volume and is reset when the notebook server stops. Data, checkpoints and the
# Hugging Face cache live in the home folder (the volume) and survive.
#
#   cd ~/llm1a/solution && bash setup_kubeflow.sh
set -euo pipefail
cd "$(dirname "$0")"

# 1. torch 2.6 built for CUDA 12.4 (trl 1.19 needs torch >= 2.6; pip's default build targets CUDA 13, which this
#    driver cannot run). torchvision/torchaudio must match torch or transformers' imports break.
pip install --no-cache-dir torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0 \
    --index-url https://download.pytorch.org/whl/cu124

# 2. the notebook's libraries, with torch locked so pip cannot replace it
echo "torch==2.6.0" > keep_torch.txt
pip install --no-cache-dir -r requirements.txt -c keep_torch.txt

# 3. pyarrow 26 needs NumPy 2; the image ships NumPy 1.26 and a SciPy built for it
pip install --no-cache-dir --no-deps "numpy==2.2.6" "scipy==1.15.3"
pip install --no-cache-dir -U "jinja2>=3.1.6"

# 4. Triton (used by the optimizer step) compiles a small C helper on first use; the image has no C compiler
command -v gcc >/dev/null || conda install -y -c conda-forge gcc gxx
grep -q 'export CC=' ~/.bashrc || echo 'export CC=$(which gcc)' >> ~/.bashrc
grep -q USE_HUB_KERNELS ~/.bashrc || echo "export USE_HUB_KERNELS=NO" >> ~/.bashrc   # no Hub kernel downloads (rate limit)

# 5. Jupyter kernel used by run.py
python -m ipykernel install --user --name llm1a

# 6. check
CC=$(which gcc) python -c "import numpy, scipy.optimize, pyarrow, jinja2, torch, transformers, trl, peft, bitsandbytes; \
print('OK torch', torch.__version__, 'cuda', torch.version.cuda, torch.cuda.is_available(), \
'| transformers', transformers.__version__, '| trl', trl.__version__, '| numpy', numpy.__version__, '| jinja2', jinja2.__version__)"
echo "Next: export CC=\$(which gcc) && python run.py --profile debug --kernel llm1a"
