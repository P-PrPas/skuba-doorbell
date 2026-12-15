# Diagnostics: t6_s1_mn10

curated-tuned op point k=1 thr=0.4825; test FA/h 0.38; curated recall 0.502 (109/217 events); official real recall 0.444

## Per-subtype recall (test events)

| subtype | hit/n events | recall | n sources | sources hit |
|--|--|--|--|--|
| chime_dingdong | 16/22 | 0.727 | 8 | 6 |
| electronic_melody | 10/13 | 0.769 | 4 | 3 |
| ringing_bell_electric | 7/26 | 0.269 | 6 | 1 |
| buzzer | 0/8 | 0.000 | 2 | 0 |
| mechanical_handbell | 6/14 | 0.429 | 4 | 2 |
| audioset_strong | 70/134 | 0.522 | 46 | 29 |
| not_doorbell | 1/31 | 0.032 | 10 | 1 |
| synthetic | 12/270 | 0.044 | 132 | 7 |

## Stream recall by SNR bucket (event-level)

| SNR dB | real n | real recall | curated n | curated recall | synthetic n | synthetic recall |
|--|--|--|--|--|--|--|
| [-5,0) | 51 | 0.255 | 46 | 0.283 | 58 | 0.034 |
| [0,5) | 48 | 0.375 | 44 | 0.409 | 53 | 0.019 |
| [5,10) | 52 | 0.423 | 44 | 0.500 | 42 | 0.048 |
| [10,15) | 42 | 0.571 | 36 | 0.667 | 49 | 0.061 |
| [15,20) | 55 | 0.600 | 47 | 0.681 | 68 | 0.059 |

## Curated test sources never detected: 29 of 70 curated sources (73 of 217 events)

| subtype | source | events | SNR range | name / tags |
|--|--|--|--|--|
| audioset_strong | 24Y8aIUFepo.flac | 1 | -4..-4 | ytid 24Y8aIUFepo |
| audioset_strong | 5frU7dK3VSw.flac | 1 | 20..20 | ytid 5frU7dK3VSw |
| audioset_strong | 9DJVHVONlao.flac | 3 | 2..6 | ytid 9DJVHVONlao |
| audioset_strong | FwlNz4gc9s0.flac | 1 | 17..17 | ytid FwlNz4gc9s0 |
| audioset_strong | INZwiQGobsQ.flac | 2 | -2..6 | ytid INZwiQGobsQ |
| audioset_strong | PB3VhxPnYIQ.flac | 1 | 9..9 | ytid PB3VhxPnYIQ |
| audioset_strong | UCsiHG_4wkk.flac | 1 | -4..-4 | ytid UCsiHG_4wkk |
| audioset_strong | UbyMM3iddJA.flac | 2 | 7..8 | ytid UbyMM3iddJA |
| audioset_strong | WTyKu3_Fc0I.flac | 1 | 3..3 | ytid WTyKu3_Fc0I |
| audioset_strong | XJsXMIlnWJo.flac | 2 | 5..7 | ytid XJsXMIlnWJo |
| audioset_strong | b5CyS0QqX3o.flac | 2 | 1..5 | ytid b5CyS0QqX3o |
| audioset_strong | gWWts-XQiTI.flac | 5 | -5..18 | ytid gWWts-XQiTI |
| audioset_strong | kDwLN8_XS4Y.flac | 2 | 2..13 | ytid kDwLN8_XS4Y |
| audioset_strong | kzB1fnjEX0I.flac | 3 | -1..9 | ytid kzB1fnjEX0I |
| audioset_strong | qCMCR45l55c.flac | 4 | -1..20 | ytid qCMCR45l55c |
| audioset_strong | tBoyXW9_TwU.flac | 4 | -2..6 | ytid tBoyXW9_TwU |
| audioset_strong | tEFlN-xm9Rs.flac | 1 | 15..15 | ytid tEFlN-xm9Rs |
| buzzer | 332563.wav | 5 | 1..15 | buzzer.wav [332563] tags=bell|buzzer|door|doorbell|ring|ringing |
| buzzer | 131560.wav | 3 | 3..9 | door_bell_buzzer_long_vtkproductions.wav [131560] tags=bell|buzz|buzzer|buzzing|door|film|foley |
| chime_dingdong | 345275.wav | 2 | -4..16 | door bell.wav [345275] tags=bell|door|doorbell |
| chime_dingdong | 347400.wav | 1 | -0..-0 | doorbell.wav [347400] tags=bell|door|doorbell|house |
| electronic_melody | 317330.wav | 2 | 1..19 | electric_doorbel.wav [317330] tags=bell|ding-dong|doorbell|electronic |
| mechanical_handbell | 397621.wav | 3 | 1..12 | Old Style Door Bell.flac [397621] tags=Bell|Bells|Ding|Hand-Bell|Old-Fashion-Doorbell|Servant-Bell|Small |
| mechanical_handbell | 81065.wav | 4 | -5..9 | Tuerglocke4.mp3 [81065] tags=apartment|bell|continuum-4|doorbell|house|ring|signal|sound-museum |
| ringing_bell_electric | 106270.wav | 3 | 17..18 | Apartment doorbell x 2.wav [106270] tags=apartment|doorbell|rings|twice |
| ringing_bell_electric | 397919.wav | 5 | -5..18 | Door Bell [397919] tags=Alarm|Bell|Door |
| ringing_bell_electric | 263078.wav | 4 | -5..18 | Doorbell [263078] tags=bell|chime|doorbell|ring|ringing |
| ringing_bell_electric | 330400.wav | 1 | -1..-1 | Doorbell harsh [330400] tags=Antique|Bell|Doorbell|Harsh|Ringing|T|Telephone|rglocke |
| ringing_bell_electric | 2539.wav | 4 | 1..19 | bel1.aif [2539] tags=bell|doorbell |

## Source-level detection (any event hit) by subtype

| subtype | sources detected / total |
|--|--|
| audioset_strong | 29/46 |
| buzzer | 0/2 |
| chime_dingdong | 6/8 |
| electronic_melody | 3/4 |
| mechanical_handbell | 2/4 |
| ringing_bell_electric | 1/6 |
