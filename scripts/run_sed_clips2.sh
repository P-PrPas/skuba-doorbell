#!/bin/bash
# Screening continuation: m2d (full clips), beats (val full; test every 2nd clip).
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
G="systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/sed_extract.py"
$G --model m2d --sets val_clips test_clips --mode clip10 --procs 7 > logs/v2_sed_clips_m2d.log 2>&1
$G --model beats --sets val_clips --mode clip10 --procs 7 > logs/v2_sed_clips_beats_val.log 2>&1
$G --model beats --sets test_clips --mode clip10 --procs 7 --stride 2 > logs/v2_sed_clips_beats_test.log 2>&1
echo CLIPS_DONE > logs/v2_sed_clips_done.txt
