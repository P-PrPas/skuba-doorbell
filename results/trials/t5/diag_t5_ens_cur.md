# Diagnostics: t5_ens_cur

curated-tuned op point k=1 thr=0.4524; test FA/h 0.50; curated recall 0.521 (113/217 events); official real recall 0.464

## Per-subtype recall (test events)

| subtype | hit/n events | recall | n sources | sources hit |
|--|--|--|--|--|
| chime_dingdong | 15/22 | 0.682 | 8 | 6 |
| electronic_melody | 10/13 | 0.769 | 4 | 3 |
| ringing_bell_electric | 7/26 | 0.269 | 6 | 1 |
| buzzer | 0/8 | 0.000 | 2 | 0 |
| mechanical_handbell | 7/14 | 0.500 | 4 | 2 |
| audioset_strong | 74/134 | 0.552 | 46 | 29 |
| not_doorbell | 2/31 | 0.065 | 10 | 1 |
| synthetic | 20/270 | 0.074 | 132 | 16 |

## Stream recall by SNR bucket (event-level)

| SNR dB | real n | real recall | curated n | curated recall | synthetic n | synthetic recall |
|--|--|--|--|--|--|--|
| [-5,0) | 51 | 0.353 | 46 | 0.391 | 58 | 0.017 |
| [0,5) | 48 | 0.333 | 44 | 0.364 | 53 | 0.019 |
| [5,10) | 52 | 0.481 | 44 | 0.568 | 42 | 0.143 |
| [10,15) | 42 | 0.548 | 36 | 0.611 | 49 | 0.082 |
| [15,20) | 55 | 0.600 | 47 | 0.681 | 68 | 0.118 |

## Curated test sources never detected: 29 of 70 curated sources (71 of 217 events)

| subtype | source | events | SNR range | name / tags |
|--|--|--|--|--|
| audioset_strong | 24Y8aIUFepo.flac | 1 | -4..-4 | ytid 24Y8aIUFepo |
| audioset_strong | 5frU7dK3VSw.flac | 1 | 20..20 | ytid 5frU7dK3VSw |
| audioset_strong | 9DJVHVONlao.flac | 3 | 2..6 | ytid 9DJVHVONlao |
| audioset_strong | FwlNz4gc9s0.flac | 1 | 17..17 | ytid FwlNz4gc9s0 |
| audioset_strong | PB3VhxPnYIQ.flac | 1 | 9..9 | ytid PB3VhxPnYIQ |
| audioset_strong | UCsiHG_4wkk.flac | 1 | -4..-4 | ytid UCsiHG_4wkk |
| audioset_strong | UbyMM3iddJA.flac | 2 | 7..8 | ytid UbyMM3iddJA |
| audioset_strong | WTyKu3_Fc0I.flac | 1 | 3..3 | ytid WTyKu3_Fc0I |
| audioset_strong | XJsXMIlnWJo.flac | 2 | 5..7 | ytid XJsXMIlnWJo |
| audioset_strong | _Uf47SnKl5Q.flac | 2 | 11..14 | ytid _Uf47SnKl5Q |
| audioset_strong | b5CyS0QqX3o.flac | 2 | 1..5 | ytid b5CyS0QqX3o |
| audioset_strong | gWWts-XQiTI.flac | 5 | -5..18 | ytid gWWts-XQiTI |
| audioset_strong | kDwLN8_XS4Y.flac | 2 | 2..13 | ytid kDwLN8_XS4Y |
| audioset_strong | kzB1fnjEX0I.flac | 3 | -1..9 | ytid kzB1fnjEX0I |
| audioset_strong | qCMCR45l55c.flac | 4 | -1..20 | ytid qCMCR45l55c |
| audioset_strong | tEFlN-xm9Rs.flac | 1 | 15..15 | ytid tEFlN-xm9Rs |
| audioset_strong | uA3bpAQV_hE.flac | 2 | 8..12 | ytid uA3bpAQV_hE |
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
