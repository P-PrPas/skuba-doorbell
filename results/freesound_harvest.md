# Freesound harvest (training data only)

Scripts: `scripts/freesound_{search,candidates,download,score,dupcheck,finalize}.py`, rules `configs/freesound_rules.yaml`. Data under `data/raw/freesound/` (gitignored). Everything harvested is assigned to **train only**; benchmark v2 untouched.


## Leakage and filter funnel: Doorbell queries

unique ids returned (CC0/CC-BY, <=30 s): 910

| status                |   n |
|:----------------------|----:|
| ok                    | 659 |
| drop_fsd50k_id        | 173 |
| drop_uploader_valtest |  78 |


## Leakage and filter funnel: Hard-negative queries

unique ids returned (CC0/CC-BY, <=30 s): 4244

| status                |    n |
|:----------------------|-----:|
| ok                    | 2450 |
| drop_fsd50k_id        | 1266 |
| drop_uploader_valtest |  528 |


Near-duplicate fingerprint (>=0.90) vs v2 val+test positive sources (116 refs): dropped 133 of 433 downloaded doorbell candidates (>=0.95: 58; >=0.80: 249). Note: two reference clips attract most matches; see below.

Top matched references: `data/raw/fsd50k/FSD50K.eval_audio/57771.wav` x53; `data/raw/audioset/audio/eval/kzB1fnjEX0I.flac` x48; `data/raw/fsd50k/FSD50K.eval_audio/342654.wav` x6; `data/raw/fsd50k/FSD50K.dev_audio/407637.wav` x4; `data/raw/fsd50k/FSD50K.eval_audio/330400.wav` x3. Top uploaders among dropped: MinhSais x37, kevp888 x17, Sadiquecat x9, craigsmith x8, v23 x4. Dropped list kept in `freesound_doorbells_dropped_dup.csv` (with max_sim) in case the lead wants a stricter threshold.


## Per query (unique ids hit / after leakage+license filters / kept in final doorbell CSV)

| query                |   hits |   after_filters |   kept_final |
|:---------------------|-------:|----------------:|-------------:|
| ding dong bell       |    182 |             130 |           96 |
| ding-dong            |     36 |              11 |            9 |
| dingdong             |     10 |               2 |            1 |
| door bell            |    292 |             182 |           63 |
| door buzzer          |     29 |              17 |            4 |
| door chime           |    157 |             119 |           48 |
| door-bell            |     37 |              16 |           11 |
| doorbell             |    318 |             208 |           96 |
| doorbell chime       |     79 |              51 |           37 |
| doorbell ring        |    123 |              61 |           37 |
| electronic doorbell  |     35 |              32 |            8 |
| intercom             |    122 |              95 |           57 |
| intercom buzzer door |      1 |               1 |            1 |
| wireless doorbell    |      1 |               0 |            0 |


## Final doorbell set (train)

clips: 300; minutes: 33.5; unique uploaders: 141

| class              |   CC-BY |   CC0 |   All |
|:-------------------|--------:|------:|------:|
| doorbell_confident |      42 |   113 |   155 |
| doorbell_maybe     |      29 |   116 |   145 |
| All                |      71 |   229 |   300 |


per train_quality (high = confident and (score>=0.10 or 'doorbell' in name); medium = other confident; low = maybe):

| train_quality   |   CC-BY |   CC0 |   All |
|:----------------|--------:|------:|------:|
| high            |      23 |    59 |    82 |
| low             |      29 |   116 |   145 |
| medium          |      19 |    54 |    73 |
| All             |      71 |   229 |   300 |


## PANNs CNN14 zero-shot score (max of Doorbell/Ding-dong over 2 s windows)

| group          |    n |   p10 |   p25 |   median |   p75 |   p90 |   frac>=0.1 |   frac>=0.5 |
|:---------------|-----:|------:|------:|---------:|------:|------:|------------:|------------:|
| confident      |  155 | 0.001 | 0.006 |    0.025 | 0.216 | 0.819 |       0.355 |       0.168 |
| maybe          |  145 | 0     | 0.001 |    0.003 | 0.026 | 0.121 |       0.117 |       0.014 |
| hard negatives | 1500 | 0     | 0.001 |    0.006 | 0.034 | 0.146 |       0.137 |       0.015 |


Scores are for training-side sanity only; no clip was dropped on score.


## Hard negatives (train only)

clips: 1500; minutes: 239.3; unique uploaders: 654; licences: {'CC0': 918, 'CC-BY': 582}. `elevator_ambiguous` clips are flagged `ambiguous=True` in the CSV. Capped at <=40 clips per uploader and 1500 total (random with seed 0, round-robin over categories).


| class              |   n |   median_score |   frac_ge_0_5 |   uploaders |
|:-------------------|----:|---------------:|--------------:|------------:|
| alarm_clock        | 155 |          0.001 |         0     |          88 |
| bicycle_bell       |  82 |          0.014 |         0     |          37 |
| church_bell        | 155 |          0.006 |         0.006 |          78 |
| desk_bell          |  48 |          0.024 |         0     |          25 |
| elevator_ambiguous |  38 |          0.016 |         0.053 |          31 |
| glockenspiel       | 116 |          0.047 |         0.026 |          35 |
| hand_bell          |  98 |          0.019 |         0.01  |          35 |
| knock              | 155 |          0.001 |         0     |         109 |
| marimba            | 155 |          0.008 |         0.013 |          64 |
| microwave_beep     |  61 |          0.003 |         0     |          47 |
| music_box          | 155 |          0.014 |         0.084 |          63 |
| phone_ring         | 155 |          0.002 |         0     |          82 |
| wind_chime         | 127 |          0.019 |         0.008 |          72 |


## Uploaders (doorbell set): 15 largest

| uploader          |   n |   minutes |   weight |
|:------------------|----:|----------:|---------:|
| Lyubomir_Ikonomov |  32 |       1.3 |        1 |
| Qvantor           |  15 |       0.6 |        1 |
| Sadiquecat        |  14 |       0.4 |        1 |
| tec_studio        |  14 |       3.7 |        1 |
| lakewoodsound     |  12 |       1.7 |        1 |
| craigsmith        |   9 |       2.3 |        1 |
| chungus43A        |   9 |       0.6 |        1 |
| Danielito123      |   8 |       1.3 |        1 |
| LilMati           |   6 |       0.3 |        1 |
| MattRuthSound     |   6 |       0.2 |        1 |
| Qleq              |   5 |       1.3 |        1 |
| Mihacappy         |   5 |       0.9 |        1 |
| 1jmorrisoncafe291 |   4 |       0.2 |        1 |
| Khrinx            |   4 |       0.1 |        1 |
| MinhSais          |   3 |       0.3 |        1 |

Training weight per clip = min(1, 40 / n_uploader_clips), column `weight` in the CSV.


Totals (doorbell + hard negatives): 272.8 minutes, 756 unique uploaders, CC-BY attributions: 653.


Other excluded doorbell-query hits kept as possible hard negatives (not downloaded): 226 in `freesound_excluded_possible_hardnegs.csv`, by reason: {'no_door_context': 83, 'music_loop': 76, 'knock_slam_openclose_only': 52, 'non_door_bell': 15}.
