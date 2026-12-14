# Release presets (val_union-tuned; test = reporting only)

| preset | k, thr | val curated recall | val FA/h | test curated recall [CI] | test official recall [CI] | test FA/h [CI] | near-arena recall (SNR>=5) [CI] | near-arena FA/h excl. music | latency med |
|--|--|--|--|--|--|--|--|--|--|
| strict | 1, 0.4704 | 0.367 | 0.47 | 0.470 [0.37, 0.57] | 0.423 [0.33, 0.51] | 0.42 [0.20, 0.77] | 0.523 [0.40, 0.64] | 0.34 | 1.10 s |
| balanced | 1, 0.3758 | 0.438 | 1.00 | 0.516 [0.42, 0.62] | 0.468 [0.37, 0.56] | 0.92 [0.57, 1.39] | 0.564 [0.45, 0.68] | 0.57 | 1.05 s |
| sensitive | 1, 0.2877 | 0.460 | 1.83 | 0.576 [0.47, 0.68] | 0.520 [0.42, 0.61] | 1.71 [1.23, 2.32] | 0.597 [0.48, 0.71] | 1.37 | 1.04 s |
| very_sensitive | 1, 0.1829 | 0.534 | 4.94 | 0.641 [0.54, 0.73] | 0.589 [0.49, 0.68] | 4.67 [3.84, 5.62] | 0.651 [0.54, 0.76] | 4.11 | 1.00 s |
