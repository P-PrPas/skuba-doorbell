# Doorbell subtype curation (rules: configs/doorbell_curation.yaml; metadata only)

Counts per source x split x subtype

|                                  |   audioset_strong |   buzzer |   chime_dingdong |   electronic_melody |   mechanical_handbell |   not_doorbell |   ringing_bell_electric |   unknown |   total |
|:---------------------------------|------------------:|---------:|-----------------:|--------------------:|----------------------:|---------------:|------------------------:|----------:|--------:|
| ('audioset', 'test')             |                48 |        0 |                0 |                   0 |                     0 |              0 |                       0 |         0 |      48 |
| ('audioset', 'train')            |               230 |        0 |                0 |                   0 |                     0 |              0 |                       0 |         0 |     230 |
| ('audioset', 'val')              |                15 |        0 |                0 |                   0 |                     0 |              0 |                       0 |         0 |      15 |
| ('freesound_harvest', 'train')   |                 0 |       27 |               59 |                  20 |                     5 |            138 |                      48 |         3 |     300 |
| ('fsd50k', 'drop')               |                 0 |        0 |                0 |                   1 |                     0 |              2 |                       2 |         0 |       5 |
| ('fsd50k', 'test')               |                 0 |        2 |                9 |                   4 |                     4 |             10 |                       8 |         0 |      37 |
| ('fsd50k', 'train')              |                 0 |        0 |               14 |                  21 |                     2 |             25 |                      24 |         0 |      86 |
| ('fsd50k', 'val')                |                 0 |        3 |                4 |                   0 |                     2 |              2 |                       3 |         2 |      16 |
| ('harvest_excluded', 'excluded') |                 0 |       11 |                0 |                   3 |                     1 |            196 |                       1 |        14 |     226 |
