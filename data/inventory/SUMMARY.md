# Data inventory summary

Total files: 120474, total hours: 279.7

## Files / minutes by corpus and role

|                                  |   files |   minutes |   groups |
|:---------------------------------|--------:|----------:|---------:|
| ('audioset', 'doorbell')         |     607 |      97.8 |      607 |
| ('audioset', 'general_negative') |     159 |      25.8 |      159 |
| ('audioset', 'hard_negative')    |    2866 |     470.1 |     2866 |
| ('audioset', 'knock')            |      97 |      14.9 |       97 |
| ('demand', 'noise_bg')           |     272 |    1360   |      272 |
| ('esc50', 'general_negative')    |    1840 |     153.3 |     1390 |
| ('esc50', 'hard_negative')       |     120 |      10   |      100 |
| ('esc50', 'knock')               |      40 |       3.3 |       36 |
| ('fsd50k', 'doorbell')           |     144 |      17.7 |       83 |
| ('fsd50k', 'general_negative')   |   47081 |    5937.2 |     6828 |
| ('fsd50k', 'hard_negative')      |    3599 |     528.5 |     1313 |
| ('fsd50k', 'knock')              |     373 |      32.2 |      188 |
| ('musan', 'music_bg')            |     660 |    2556.9 |      660 |
| ('musan', 'noise_bg')            |     930 |     373.6 |      930 |
| ('musan', 'speech_bg')           |     426 |    3626.9 |      426 |
| ('rirs_noises', 'noise_bg')      |     935 |     400.1 |      853 |
| ('rirs_noises', 'rir')           |   60325 |    1174.9 |      693 |

## Doorbell clips by corpus and original split

|                             |   clips |   minutes |   unique_source_groups |   median_dur_s |   max_dur_s |
|:----------------------------|--------:|----------:|-----------------------:|---------------:|------------:|
| ('audioset', 'bal_train')   |      85 |     13.63 |                     85 |          10    |       10    |
| ('audioset', 'eval')        |      85 |     13.48 |                     85 |          10    |       10    |
| ('audioset', 'unbal_train') |     437 |     70.72 |                    437 |          10    |       10    |
| ('fsd50k', 'dev_train')     |      90 |      8.85 |                     36 |           4.36 |       23    |
| ('fsd50k', 'dev_val')       |      17 |      2.31 |                     15 |           4.22 |       27.61 |
| ('fsd50k', 'eval')          |      37 |      6.48 |                     32 |           7.72 |       29.28 |

Unique doorbell source groups per corpus: audioset=607, fsd50k=83

## Hard-negative / knock classes (clip counts; a clip counts once per matching class; clips that are also doorbells are excluded)

|                                              |   clips |   source_groups |
|:---------------------------------------------|--------:|----------------:|
| ('audioset', 'Siren')                        |     353 |             353 |
| ('audioset', 'Marimba, xylophone')           |     125 |             125 |
| ('audioset', 'Change ringing (campanology)') |     113 |             113 |
| ('audioset', 'Church bell')                  |     112 |             112 |
| ('audioset', 'Cowbell')                      |     110 |             110 |
| ('audioset', 'Car alarm')                    |     107 |             107 |
| ('audioset', 'Steelpan')                     |     107 |             107 |
| ('audioset', 'Tubular bells')                |     107 |             107 |
| ('audioset', 'Vibraphone')                   |     106 |             106 |
| ('audioset', 'Fire alarm')                   |     105 |             105 |
| ('audioset', 'Buzzer')                       |     104 |             104 |
| ('audioset', 'Gong')                         |     103 |             103 |
| ('audioset', 'Chime')                        |     103 |             103 |
| ('audioset', 'Alarm clock')                  |     103 |             103 |
| ('audioset', 'Alarm')                        |     103 |             103 |
| ('audioset', 'Smoke detector, smoke alarm')  |     102 |             102 |
| ('audioset', 'Ping')                         |     102 |             102 |
| ('audioset', 'Reversing beeps')              |     102 |             102 |
| ('audioset', 'Glockenspiel')                 |     102 |             102 |
| ('audioset', 'Jingle bell')                  |     102 |             102 |
| ('audioset', 'Ding')                         |     101 |             101 |
| ('audioset', 'Microwave oven')               |     101 |             101 |
| ('audioset', 'Bell')                         |     100 |             100 |
| ('audioset', 'Beep, bleep')                  |      99 |              99 |
| ('audioset', 'Mallet percussion')            |      98 |              98 |
| ('audioset', 'Knock')                        |      97 |              97 |
| ('audioset', 'Ringtone')                     |      96 |              96 |
| ('audioset', 'Wind chime')                   |      95 |              95 |
| ('audioset', 'Telephone')                    |      94 |              94 |
| ('audioset', 'Bicycle bell')                 |      93 |              93 |
| ('audioset', 'Jingle, tinkle')               |      92 |              92 |
| ('audioset', 'Telephone bell ringing')       |      92 |              92 |
| ('esc50', 'door_wood_knock')                 |      40 |              36 |
| ('esc50', 'church_bells')                    |      40 |              36 |
| ('esc50', 'clock_alarm')                     |      40 |              36 |
| ('esc50', 'siren')                           |      40 |              28 |
| ('fsd50k', 'Alarm')                          |    1720 |             839 |
| ('fsd50k', 'Bell')                           |    1163 |             478 |
| ('fsd50k', 'Telephone')                      |     685 |             345 |
| ('fsd50k', 'Mallet percussion')              |     427 |              83 |
| ('fsd50k', 'Knock')                          |     373 |             188 |
| ('fsd50k', 'Gong')                           |     278 |              70 |
| ('fsd50k', 'Chime')                          |     268 |             137 |
| ('fsd50k', 'Cowbell')                        |     235 |              42 |
| ('fsd50k', 'Marimba, xylophone')             |     210 |              41 |
| ('fsd50k', 'Microwave oven')                 |     206 |             132 |
| ('fsd50k', 'Ringtone')                       |     169 |              76 |
| ('fsd50k', 'Glockenspiel')                   |     143 |              30 |
| ('fsd50k', 'Church bell')                    |     141 |              91 |
| ('fsd50k', 'Siren')                          |     132 |              89 |
| ('fsd50k', 'Bicycle bell')                   |     127 |              56 |
| ('fsd50k', 'Wind chime')                     |     119 |              72 |

## Backgrounds and RIRs

|                             |   files |   hours |   groups |
|:----------------------------|--------:|--------:|---------:|
| ('demand', 'noise_bg')      |     272 |   22.67 |      272 |
| ('musan', 'music_bg')       |     660 |   42.61 |      660 |
| ('musan', 'noise_bg')       |     930 |    6.23 |      930 |
| ('musan', 'speech_bg')      |     426 |   60.45 |      426 |
| ('rirs_noises', 'noise_bg') |     935 |    6.67 |      853 |
| ('rirs_noises', 'rir')      |   60325 |   19.58 |      693 |

Unreadable/unprobed files: 0
