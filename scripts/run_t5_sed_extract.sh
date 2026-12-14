#!/bin/bash
# Trial 5 (b): stream/clip extraction for the curated SED checkpoint (training done by run_t5_sed.sh). cuda:0.
cd "$(dirname "$0")/.."; source scripts/gpu_env.sh; export DOORBELL_BENCH=v2
C=data/sed_ft/ft_fpasst_n4_cur/last.pt; T=n4cur_last
bash scripts/run_ft_stream.sh $C $T cuda:0 val_long_stream val_long2_stream
bash scripts/run_ft_full.sh $C $T cuda:0
echo T5EXTRDONE >> logs/t5_sed_run.log
