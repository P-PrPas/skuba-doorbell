# Trial 2 model-selection protocol (scripts/cv_select.py, src/doorbell/headtrain.py)

1. **Grouped 5-fold CV over source groups of the training mixture.** Each trainmix window gets a group id: main source clip's `source_group`
   (FSD uploader / AudioSet-YouTube group from split_assignment.csv) prefixed with the corpus; synthetic positives = `synth:family:seed`;
   background-only windows = their noise file. Fold = crc32(group) % 5. For each fold a head is trained on the other 4 folds (fixed epoch
   budget, no early stopping on held-out data) and scored on the held-out windows: **AUPRC of real full-event positives (FSD/AudioSet,
   partial windows excluded) vs hard-negative + knock windows**, averaged over folds (also recall@1%FPR). 19,592 groups, ~2.2-3.7k real-positive windows per fold.
   Caveat: background/noise/RIR files are not group-split inside train (only the main source is).
2. **Val clips, real + unseen-family positives only.** Head trained on all windows; val-clip AUPRC (clip max) vs hard negatives with positives =
   336 real doorbells + 160 `electronic` synthetic clips. The other 640 val synthetic clips are training families (new seeds) and inflated
   val AUPRC of trained heads by ~+0.1 (all-positive val AUPRC 0.87-0.94 vs 0.75-0.82 on the selection positives) - this, not only the 42-source
   real set, is why Trial-1 val did not predict test.
3. **selection_score = mean(CV AUPRC_real, val AUPRC_sel).** `orig` (zero-shot classifier, no training) is always included as the reference.

## Sanity check on Trial 1 (CNN14 embeddings, same trainmix v1) - results/trials/t2_cv_panns.csv

| config | CV AUPRC real (sd over folds) | val AUPRC old (all pos) | val AUPRC sel | selection | test clip AUPRC hard | test stream recall@val-tuned |
|--|--|--|--|--|--|--|
| orig (zero-shot) | 0.777 (0.039) | 0.770 | 0.748 | 0.762 | 0.749 | 0.321 |
| lr_emb_logit | 0.767 | 0.861 | 0.759 | 0.763 | - | - |
| lr_emb (= trial1 lr_emb_2) | 0.766 (0.040) | 0.865 | 0.757 | 0.762 | 0.760 | 0.254 |
| mlp_1 (trial1 best val) | 0.772 (0.041) | 0.905 | 0.743 | 0.758 | 0.749 | 0.246 |

Old val protocol ranked mlp_1 >> lr_emb >> baseline (0.905 / 0.865 / 0.770). The new protocol ranks all three within noise (0.758-0.763; fold sd 0.04),
with the baseline not worse than the heads - consistent with test (stream recall baseline 0.321 > heads 0.25; clip AUPRC all within 0.011) and it ranks mlp_1 last,
like the stream test. It cannot resolve differences < ~0.01-0.02 AUPRC.

## BEATs (win 2 s, trainmix v1 windows) grid - results/trials/t2_cv_beats_w2.csv
Top: mlp_res_hn 0.8227, mlp_res_hn2 0.8220, mlp_0 0.8212, mlp_hn_ls 0.8208 ... orig 0.7963; residual/low-lr linear variants and `lr_res*` fall below zero-shot (0.75-0.78).
Evaluated on the full benchmark: mlp_res_hn (protocol winner) and mlp_0 (best CV real AUPRC 0.837 vs zero-shot 0.821).
