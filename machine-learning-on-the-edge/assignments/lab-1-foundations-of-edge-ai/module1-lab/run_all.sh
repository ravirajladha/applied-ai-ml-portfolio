#!/usr/bin/env bash
# Runs Task 1 end to end in the brief's execution order and keeps every console
# output in results/logs/<step>.txt (the evidence used in the report).
#
#   source ~/venvs/edgeai_lab1/bin/activate
#   cd module1-lab && bash run_all.sh
set -uo pipefail
cd "$(dirname "$0")"
mkdir -p results/logs
export PYTHONUNBUFFERED=1 TF_CPP_MIN_LOG_LEVEL=2 PYTHONIOENCODING=utf-8
LOG=results/logs

step() {  # step <name> <cmd...>   — echo the command like a terminal, then run it
  local name=$1; shift
  { echo "\$ $*"; "$@"; echo "[exit code $?]"; } 2>&1 | tee "$LOG/$name.txt"
}

wait_server() {
  for _ in $(seq 1 60); do curl -fs localhost:8000/ >/dev/null && return 0; sleep 0.5; done
  echo "server did not start"; return 1
}

{ echo "\$ python --version && uname -m && nproc"; python --version; uname -m; nproc
  python -c "import tensorflow as tf, fastapi, numpy; print('TF', tf.__version__, '| FastAPI', fastapi.__version__, '| NumPy', numpy.__version__)"
  lscpu | grep -E 'Model name|Architecture' ; } 2>&1 | tee $LOG/00_environment.txt

step 01_build_model        python build_model.py
step 02_convert_to_tflite  python convert_to_tflite.py
step 03_local_inference    python local_inference.py

# Step 4: server in "terminal 1" (background), client in "terminal 2"
python cloud_server.py > $LOG/04a_cloud_server.txt 2>&1 &
SERVER=$!
wait_server && curl -s localhost:8000/ | tee $LOG/04a_health.txt; echo
step 04b_cloud_client      python cloud_client.py
step 05_compare_results    python compare_results.py

# Extensions (server still up)
step 06_extension_a        python extension_a_full_int8.py
step 07b_extension_b_lock  python extension_b_concurrent.py --tag lock
step 08_extension_c        python extension_c_fp32_vs_int8.py
step 09_extension_d_up     python extension_d_fallback.py --tag server_up
kill $SERVER; wait $SERVER 2>/dev/null

# Extension E starts and stops its own servers (one configuration at a time)
step 09b_extension_e       python extension_e_latency.py

# Extension B again against the brief's original server (no interpreter lock)
INFER_LOCK=0 python cloud_server.py > $LOG/07a_cloud_server_nolock.txt 2>&1 &
SERVER=$!
wait_server
step 07a_extension_b_nolock python extension_b_concurrent.py --tag nolock

# R4 / Extension D: connectivity failure
kill $SERVER; wait $SERVER 2>/dev/null
echo "(cloud server stopped)" | tee $LOG/10_server_stopped.txt
step 10a_r4_cloud_client_down    python cloud_client.py
cp results/edge.json results/edge_step3.json          # keep Step 3's numbers
step 10b_r4_local_inference_down python local_inference.py
mv results/edge_step3.json results/edge.json
step 11_extension_d_down          python extension_d_fallback.py --tag server_down

# Tests: unit-level checks + the full end-to-end run in a fresh folder (~1-2 min).
# (tests/test_notebook.py checks the executed notebook; run it after the notebook.)
step 12_tests python -m pytest -q -p no:cacheprovider tests/test_lab.py tests/test_e2e.py
