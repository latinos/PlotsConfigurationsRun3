#!/bin/bash
# Executed on the condor node: sets up the software and runs one notebook on the GPU
echo "Host $(hostname), started $(date)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
source /cvmfs/sft.cern.ch/lcg/views/LCG_110_cuda/x86_64-el9-gcc13-opt/setup.sh
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4 TF_NUM_INTRAOP_THREADS=4 TF_CPP_MIN_LOG_LEVEL=2
python3 -c 'import sys, torch; sys.exit(0 if torch.cuda.is_available() else "No GPU visible to PyTorch")' || exit 1
python3 run_notebook.py "$@"
status=$?
echo "Finished $(date), exit code $status"
exit $status
