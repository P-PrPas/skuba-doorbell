#!/bin/bash
# Part 2 screening: PretrainedSED strong models, single 10 s pass per v2 clip (clip10), cheap models first.
cd "$(dirname "$0")/.."
export DOORBELL_BENCH=v2
for k in frame_mn06 frame_mn10 atstf fpasst m2d asit beats; do
  systemd-run --user --scope -p MemoryMax=20G -q .venv/bin/python scripts/sed_extract.py --model $k --sets val_clips test_clips --mode clip10 --procs 7 > logs/v2_sed_clips_$k.log 2>&1
done
echo ALLDONE > logs/v2_sed_clips_done.txt
