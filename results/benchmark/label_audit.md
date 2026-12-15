# Label audit (flag = all of ['beats', 'ast'] give max(Doorbell, Ding-dong) < 0.05 on the clean source clip)

|                      |   n_src |   n_flag |
|:---------------------|--------:|---------:|
| ('test', 'audioset') |      85 |       13 |
| ('test', 'fsd50k')   |      37 |       14 |
| ('val', 'audioset')  |      26 |        2 |
| ('val', 'fsd50k')    |      16 |        7 |

test real positive benchmark clip items: 976, belonging to flagged sources: 216 (22.1%)
test real stream events: 61, flagged: 9; unmatched source names: 0
beats: fraction of source clips with max score < 0.05: 0.26; <0.3: 0.44; median 0.43
ast: fraction of source clips with max score < 0.05: 0.30; <0.3: 0.52; median 0.25
panns: fraction of source clips with max score < 0.05: 0.27; <0.3: 0.46; median 0.40
results/scores/panns_cnn14_vl: real clip recall@val-FPR1% = 0.323 (n=976); excluding flagged: 0.409 (n=760); flagged-only recall 0.019
   clean only: all 0.418, excluding flagged 0.526

## Diagnostic: test real-positive clip recall (val FPR-1% threshold) with / without flagged sources (official metric unchanged)

| scores | recall all real (n=976) | excl. flagged (n=760) | flagged only | clean all | clean excl. flagged |
|--|--|--|--|--|--|
| panns_cnn14_vl | 0.323 | 0.409 | 0.019 | 0.418 | 0.526 |
| trial2_beats_w2_zs | 0.514 | 0.653 | 0.028 | 0.623 | 0.800 |
| trial2_beats_w2_mlp_0 | 0.448 | 0.572 | 0.009 | 0.533 | 0.684 |
| trial2_beats_w2_mlp_res_hn | 0.486 | 0.617 | 0.023 | 0.549 | 0.705 |

Top-3 AudioSet classes of the flagged test sources (BEATs): see `beats_top3` column in label_audit.csv. Flagged test sources:
| source_path                                   | corpus   |   beats_max |     ast_max |   panns_max | beats_top3                                                                 |
|:----------------------------------------------|:---------|------------:|------------:|------------:|:---------------------------------------------------------------------------|
| data/raw/audioset/audio/eval/1ghXWnSJibU.flac | audioset | 0.00910084  | 0.0173728   | 0.0112372   | Bicycle bell:0.95; Bell:0.82; Music:0.65                                   |
| data/raw/audioset/audio/eval/8KRQH9hHzxA.flac | audioset | 0.00470344  | 0.00042031  | 0.00217797  | Mains hum:0.89; Hum:0.88; Speech:0.56                                      |
| data/raw/audioset/audio/eval/Dcg9ssRwpfE.flac | audioset | 0.00660949  | 0.00562546  | 0.025185    | Music:0.90; Speech:0.81; Meow:0.72                                         |
| data/raw/audioset/audio/eval/H8akZoFrPvo.flac | audioset | 0.0479508   | 0.0252253   | 0.0251908   | Music:0.89; Speech:0.87; Power windows, electric windows:0.81              |
| data/raw/audioset/audio/eval/I-s0e_hwmjg.flac | audioset | 0.0206745   | 0.00832914  | 0.0133219   | Music:0.93; Speech:0.80; Single-lens reflex camera:0.44                    |
| data/raw/audioset/audio/eval/UbyMM3iddJA.flac | audioset | 0.000377949 | 0.00032294  | 0.00146036  | Bee, wasp, etc.:0.80; Train:0.77; Speech:0.77                              |
| data/raw/audioset/audio/eval/UnwjHckSTDo.flac | audioset | 0.0385751   | 0.0387679   | 0.030191    | Music:0.91; Speech:0.91; Speech synthesizer:0.15                           |
| data/raw/audioset/audio/eval/a4qJQUK3sDE.flac | audioset | 0.00794577  | 0.014997    | 0.00592119  | Ding:0.86; Mechanisms:0.65; Speech:0.64                                    |
| data/raw/audioset/audio/eval/bw8p8qW7gqE.flac | audioset | 3.17213e-05 | 0.00013609  | 0.000364741 | Tick-tock:0.62; Tick:0.38; Scissors:0.28                                   |
| data/raw/audioset/audio/eval/gWWts-XQiTI.flac | audioset | 0.0289987   | 0.00636988  | 0.00246133  | Alarm:0.18; Alarm clock:0.14; Vehicle:0.10                                 |
| data/raw/audioset/audio/eval/j5pSxfntn08.flac | audioset | 0.000191918 | 0.000267508 | 0.000764118 | Alarm:0.55; Train:0.43; Smoke detector, smoke alarm:0.39                   |
| data/raw/audioset/audio/eval/kzB1fnjEX0I.flac | audioset | 0.0049943   | 0.000639652 | 0.00050298  | Speech:0.86; Wheeze:0.77; Animal:0.76                                      |
| data/raw/audioset/audio/eval/lDCDayKyOQA.flac | audioset | 0.0016407   | 0.00291821  | 0.00681873  | Music:0.93; Television:0.13; Synthetic singing:0.12                        |
| data/raw/fsd50k/FSD50K.eval_audio/106270.wav  | fsd50k   | 0.0152525   | 0.0478099   | 0.0165766   | Telephone bell ringing:0.91; Sine wave:0.57; Bicycle bell:0.49             |
| data/raw/fsd50k/FSD50K.eval_audio/131560.wav  | fsd50k   | 0.000271346 | 0.000161837 | 0.00121349  | Buzzer:0.73; Fire alarm:0.46; Siren:0.24                                   |
| data/raw/fsd50k/FSD50K.eval_audio/2539.wav    | fsd50k   | 0.00482912  | 0.0312033   | 0.0325248   | Bell:0.88; Singing bowl:0.47; Tubular bells:0.35                           |
| data/raw/fsd50k/FSD50K.eval_audio/330400.wav  | fsd50k   | 0.0152429   | 0.000561732 | 0.00488466  | Drill:0.68; Buzzer:0.60; Fire alarm:0.43                                   |
| data/raw/fsd50k/FSD50K.eval_audio/331680.wav  | fsd50k   | 0.00155225  | 0.00913099  | 0.00478317  | Sine wave:0.73; Synthesizer:0.62; Music:0.52                               |
| data/raw/fsd50k/FSD50K.eval_audio/332563.wav  | fsd50k   | 0.000245119 | 8.29041e-05 | 0.000411489 | Electric shaver, electric razor:0.88; Speech:0.86; Inside, small room:0.54 |
| data/raw/fsd50k/FSD50K.eval_audio/342654.wav  | fsd50k   | 0.00230568  | 0.000536038 | 0.000262808 | Shuffle:0.41; Speech:0.24; Bird:0.21                                       |
| data/raw/fsd50k/FSD50K.eval_audio/345275.wav  | fsd50k   | 0.0168113   | 0.0104785   | 0.0192778   | Bicycle bell:0.55; Ding:0.48; Ping:0.27                                    |
| data/raw/fsd50k/FSD50K.eval_audio/347400.wav  | fsd50k   | 0.0223432   | 0.00252018  | 0.0456553   | Ringtone:0.81; Music:0.28; Silence:0.15                                    |
| data/raw/fsd50k/FSD50K.eval_audio/397621.wav  | fsd50k   | 0.0114256   | 0.00835248  | 0.070618    | Bicycle bell:0.97; Bell:0.64; Ding:0.41                                    |
| data/raw/fsd50k/FSD50K.eval_audio/397919.wav  | fsd50k   | 0.00236924  | 0.0184405   | 0.00298097  | Telephone bell ringing:0.73; Telephone:0.58; Inside, small room:0.13       |
| data/raw/fsd50k/FSD50K.eval_audio/399092.wav  | fsd50k   | 0.0161      | 0.00115422  | 0.192274    | Sine wave:0.42; Skateboard:0.38; Music:0.26                                |
| data/raw/fsd50k/FSD50K.eval_audio/426594.wav  | fsd50k   | 0.000423726 | 0.000814912 | 0.0114838   | Bicycle bell:0.99; Ding:0.07; Squeak:0.05                                  |
| data/raw/fsd50k/FSD50K.eval_audio/57771.wav   | fsd50k   | 0.00989952  | 0.000553814 | 0.00206337  | Speech:0.71; Subway, metro, underground:0.40; Train:0.30                   |
