#!/bin/bash
# Trial 4 (b) control: continue fine-tuning from the same checkpoint for the same number of steps WITHOUT mined windows (separates "mining" from "more training"); cuda:1
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2
systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/sed_finetune.py --model fpasst --name ft_fpasst_n4_ctrl --device cuda:1 --blocks 4 --steps 6000 --init data/sed_ft/ft_fpasst_n4/last.pt \
   --warmup 200 --eval-every 1500 --save-every 3000 --workers 4 > logs/t4_sed_ctrl_ft.log 2>&1
bash scripts/run_ft_stream.sh data/sed_ft/ft_fpasst_n4_ctrl/last.pt n4ctrl_last cuda:1 val_long_stream val_long2_stream
