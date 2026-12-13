# Trial 2 summary (test; thresholds from val)

| model                           |   stream_recall |   test_FA_h |   lat_med |   rec_at_le1FAh_oracle |   rec_at_le2FAh_oracle |   stream_real |   stream_synth_unseen |   clip_auprc_hard |   rec1fpr_hard |   rec_snr0 |   clip_real |   clip_synth_unseen |   real_clean |
|:--------------------------------|----------------:|------------:|----------:|-----------------------:|-----------------------:|--------------:|----------------------:|------------------:|---------------:|-----------:|------------:|--------------------:|-------------:|
| CNN14 zero-shot (baseline)      |           0.321 |        1    |      1.1  |                  0.321 |                  0.381 |        0.459  |                0.2055 |             0.749 |          0.187 |     0.2059 |      0.3227 |              0.1458 |       0.418  |
| CNN14 emb LR (trial1)           |           0.254 |        1    |      1.71 |                  0.239 |                  0.343 |        0.3934 |                0.137  |             0.76  |          0.178 |     0.1838 |      0.3535 |              0.1483 |       0.5164 |
| BEATs zero-shot (2s/1s)         |           0.276 |        2.5  |      1.66 |                  0.187 |                  0.254 |        0.4754 |                0.1096 |             0.772 |          0.257 |     0.25   |      0.5143 |              0.1325 |       0.623  |
| BEATs w2 + mlp_res_hn           |           0.381 |        3.17 |      1.39 |                  0.172 |                  0.299 |        0.5738 |                0.2192 |             0.825 |          0.278 |     0.2794 |      0.4857 |              0.26   |       0.5492 |
| BEATs w2 + mlp_0                |           0.373 |        1.83 |      1.56 |                  0.246 |                  0.396 |        0.6557 |                0.137  |             0.823 |          0.268 |     0.25   |      0.4477 |              0.1767 |       0.5328 |
| ens CNN14 zs + BEATs mlp_0      |           0.351 |        1.33 |      2.09 |                  0.328 |                  0.373 |        0.5738 |                0.1644 |             0.813 |          0.286 |     0.2279 |      0.4344 |              0.1542 |       0.5246 |
| ens CNN14 zs + BEATs mlp_res_hn |           0.403 |        1.5  |      2.04 |                  0.291 |                  0.418 |        0.6066 |                0.2329 |             0.805 |          0.268 |     0.2169 |      0.416  |              0.165  |       0.5328 |

## Clip recall by condition (FPR 1% threshold from val)

| model                           |   cheapmic |   clean |   reverb |   snr-5 |   snr0 |   snr10 |   snr20 |   snr5 |
|:--------------------------------|-----------:|--------:|---------:|--------:|-------:|--------:|--------:|-------:|
| CNN14 zero-shot (baseline)      |      0.257 |   0.213 |    0.265 |   0.107 |  0.206 |   0.254 |   0.29  |  0.21  |
| CNN14 emb LR (trial1)           |      0.268 |   0.298 |    0.25  |   0.125 |  0.184 |   0.272 |   0.309 |  0.217 |
| BEATs zero-shot (2s/1s)         |      0.364 |   0.338 |    0.316 |   0.191 |  0.25  |   0.312 |   0.357 |  0.301 |
| BEATs w2 + mlp_res_hn           |      0.434 |   0.456 |    0.346 |   0.221 |  0.279 |   0.382 |   0.423 |  0.349 |
| BEATs w2 + mlp_0                |      0.338 |   0.404 |    0.268 |   0.184 |  0.25  |   0.324 |   0.331 |  0.287 |
| ens CNN14 zs + BEATs mlp_0      |      0.316 |   0.324 |    0.309 |   0.147 |  0.228 |   0.312 |   0.327 |  0.276 |
| ens CNN14 zs + BEATs mlp_res_hn |      0.331 |   0.312 |    0.327 |   0.136 |  0.217 |   0.312 |   0.309 |  0.276 |

## Worst negative classes (clip FPR at that threshold)

| model                           | worst_neg                                                                                                                                                        |   hard_neg_fpr |
|:--------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------:|
| CNN14 zero-shot (baseline)      | {"Marimba, xylophone": 0.096, "Glockenspiel": 0.088, "Car alarm": 0.06, "Screaming": 0.059, "Accordion": 0.056, "Harp": 0.053}                                   |         0.0164 |
| CNN14 emb LR (trial1)           | {"Marimba, xylophone": 0.173, "Glockenspiel": 0.15, "Wind chime": 0.064, "Mechanisms": 0.059, "Door": 0.059, "Alarm clock": 0.058}                               |         0.0215 |
| BEATs zero-shot (2s/1s)         | {"Marimba, xylophone": 0.096, "Glockenspiel": 0.075, "Bicycle bell": 0.073, "Musical_instrument": 0.062, "Bowed_string_instrument": 0.059, "Piano": 0.059}       |         0.0234 |
| BEATs w2 + mlp_res_hn           | {"Marimba, xylophone": 0.135, "Ding": 0.074, "Keyboard_(musical)": 0.065, "Wind_instrument_and_woodwind_instrument": 0.059, "Piano": 0.059, "Church_bell": 0.05} |         0.0199 |
| BEATs w2 + mlp_0                | {"Door": 0.059, "Tubular bells": 0.059, "Piano": 0.059, "Marimba, xylophone": 0.058, "Church_bell": 0.05, "Telephone bell ringing": 0.048}                       |         0.0144 |
| ens CNN14 zs + BEATs mlp_0      | {"Marimba, xylophone": 0.096, "Alarm clock": 0.038, "Glockenspiel": 0.038, "Ringtone": 0.026, "Bicycle bell": 0.024, "Jingle, tinkle": 0.024}                    |         0.0101 |
| ens CNN14 zs + BEATs mlp_res_hn | {"Marimba, xylophone": 0.115, "Glockenspiel": 0.075, "Accordion": 0.056, "Chink_and_clink": 0.053, "Harp": 0.053, "Vibraphone": 0.043}                           |         0.0133 |
