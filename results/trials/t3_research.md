# Research for Trial 3 (literature + resources), 2026-12-13

Scope: literature and resource research only; no training and no change to code/data. "Verified" means I fetched the page, file or number myself during this session. "Unverified" means it comes from a search-result summary, memory or inference. Numbers that I computed from the project data or the downloaded AudioSet TSVs are marked "(computed)". CPU-time estimates are my own back-of-envelope figures, not measurements.

---------------------------------------------------------------------------------------------------

## 0. Executive summary: top 5 actions, ranked by expected gain / cost

Context. Zero-shot CNN14 reaches stream recall 0.32 at 1 FA/h. The BEATs heads reach 0.37-0.38 at 1.8-3.2 FA/h. Heads on frozen embeddings trained on trainmix v1 gain little. About 22% of test real positives look mislabelled. Three findings from this research change the picture.

1. **AudioSet Strong labels do contain Doorbell and Ding-dong with timestamps, and they are free (CC BY 4.0). Use them to fix labels and to crop positives.** (Verified, computed.)
   - Doorbell (/m/03wwcy) appears in 267 strong-labelled clips (15.0 min of annotated events). Ding-dong (/m/07r67yg) appears in 151 clips (6.6 min). Together that is 330 train excerpts and 61 eval excerpts.
   - 295 of those 391 excerpts are already in `data/raw/audioset` (244 train and 51 eval).
   - Cross-check with our test set. Of the 85 AudioSet-eval "doorbell" clips, 80 are in the strong set, but only **48 carry a Doorbell or Ding-dong strong label. 32 (40%) do not.**
   - Of the 15 label-audit-flagged AudioSet sources that are in the strong set, 12 have no doorbell label there. Their strong labels are mostly Music, speech, Mechanisms, Tap, Tick and Ding.
   - So a large share of the weak-label noise can be removed or cropped automatically.
   - Cost: about 0 compute. Expected gain: high (cleaner benchmark v2 and cleaner train positives).
2. **Evaluate the AudioSet-Strong-trained frame-level SED checkpoints zero-shot (inference only).** `fschmid56/PretrainedSED` ships BEATs, ATST-F, M2D, ASiT and fPaSST strong checkpoints, plus tiny `frame_mn06`/`frame_mn10`.
   - Its class list includes Doorbell and Ding-dong (verified in `data_util/audioset_classes.py`). Licence: MIT for the repo; checkpoint licences unverified.
   - Strong-label pre-training is reported to give high-quality frame-wise predictions, and PaSST needs the step ([2407.12997](https://arxiv.org/abs/2407.12997)).
   - It is a cheap new zero-shot baseline family with proper temporal outputs. The tiny `frame_mn10` (3.83M parameters) is a CPU-friendly candidate for the stage-1 detector.
   - Cost: hours of inference. Expected gain: medium-high. The downside risk is the same marimba/glockenspiel false alarms, because strong labels have no instrument classes (see Q5).
3. **Harvest far more real doorbell positives from Freesound (free API key).** A `tag:doorbell` search page showed 3,095 sounds, of which about 1,420 are CC0 and about 1,516 are CC-BY (page facets, unverified exactness). We currently hold 144 FSD50K doorbell clips. The previews need only the API token.
   - Real clips are the scarce resource: about 560 train clips, of which 84% are AudioSet weak labels. A 5-10x increase in verified real, diverse doorbells attacks the "unseen doorbell" failure directly.
   - Cost: a day of scripting, no training. Expected gain: high, provided labels are verified (tags are noisy). Dedupe against FSD50K/benchmark by Freesound id and keep uploader-group splits.
4. **Fix evaluation first (benchmark v2).** The numbers in the leaderboard cannot separate the candidate methods. Computed exact Poisson 95% intervals:
   - At 1 FA/h, 6 h of test gives 6 FAs, so the interval is 2.2-13.1 per 6 h (0.37-2.2 /h). 12 h gives 6.2-21 per 12 h.
   - 61 real stream events at recall 0.4 give a 95% CI of 0.28-0.53. 122 clips give 0.31-0.49.
   - Plan for 48 h or more of real continuous negative audio (alarm-verification labelling, not full annotation), plus 300 or more human-verified distinct real-positive sources, bootstrapped by source. See Q6.
   - Cost: low-medium. Expected gain: very high, because it decides what is real progress.
5. **Cheap adaptation of the strongest backbone on top of cached intermediate tokens, with mined hard negatives and a short-context verifier.**
   - Cache BEATs/PretrainedSED tokens from a middle layer and train a small attention head, or the top 1-2 blocks (optionally with LoRA or adapters), on cached tokens.
   - Mine hard negatives from about 900 h of music (FMA large) and long real streams, using class-agnostic mining and the KWS-style confusable-negative weighting.
   - Add synthetic negatives made with the same synthesiser as the synthetic positives, so "pure synthetic tone" is not a shortcut.
   - Cost: 1-3 days of CPU. Expected gain: medium, and likely larger once actions 1-4 are in place.

Also relevant to the project premise: the RoboCup@Home rulebook (HRI Challenge) has the doorbell played from a sound source, "any traditional doorbell sound", not provided beforehand. A knock is an allowed alternative, and the robot only needs to react while waiting at the start position. See Q7. Our PLAN treats knocking as a negative; that should be revisited.

---------------------------------------------------------------------------------------------------

## Q1. Backbones usable on CPU (AudioSet mAP, frame-level suitability, doorbell AP, cost)

AudioSet-2M mAP, with source of each number:

| Model | Params | AS-2M mAP | Source and notes |
|--|--|--|--|
| AST | 86M | 45.9 | EAT Table 1, via [arXiv 2401.03497](https://arxiv.org/html/2401.03497v1) (verified) |
| HTS-AT | 31M | 47.1 | same |
| PaSST | 86M | 47.1 | same; supervised, clip-level |
| Audio-MAE | 86M | 47.3 | same |
| BEATs iter3 | 90M | 48.0 | same; iter3+ is 48.6 (pseudo-label KD; grey in EAT's table) |
| EAT-base | 88M | 48.6 (48.9 with 30 pretrain epochs) | [EAT repo](https://github.com/cwx-worst-one/EAT) (verified), MIT; EAT-large 309M, 49.5 |
| Dasheng-base | 86M | 49.7 (AudioSet-finetuned) | [XiaoMi/dasheng](https://github.com/XiaoMi/dasheng) (verified), Apache-2.0; 0.6B and 1.2B exist. Token rate unverified |
| M2D2 | n/a | 49.0 (authors' claim) | [arXiv 2503.22104](https://arxiv.org/abs/2503.22104), not independently verified |
| CED-Tiny/Mini/Small/Base | 5.5/9.6/22/86M | 48.1/49.0/49.6/50.0 | [RicherMans/CED](https://github.com/RicherMans/CED) (verified), GPL-3.0; HF `mispeech/ced-*`, ONNX supported; the README claims CED-Tiny is faster than MobileNets on one x86 CPU but gives no numbers |
| EfficientAT mn10 | 4.9M, 0.54 GMACs | 47.1 | [EfficientAT](https://github.com/fschmid56/EfficientAT) (verified), MIT |
| EfficientAT dymn04/10/20 | 2.0/10.6/40M, 0.12/0.58/2.2 GMACs | 45.0/47.7/49.1 | same |
| EfficientAT mn40_as_ext | 68M, 8.0 GMACs | 48.7 | same; the 9-model ensemble reaches 49.8 |
| PANNs CNN14 | 80M | about 43.1 (unverified here) | the PANNs paper reports 0.439 as its best system ([1912.10211](https://arxiv.org/abs/1912.10211)) |

Frame-level suitability:
- BEATs outputs patch tokens at about 160 ms resolution; ATST-Frame is about 40 ms ([2309.08153](https://arxiv.org/abs/2309.08153), per a search summary). A doorbell event is 0.5-3 s long, so 160 ms is adequate. Temporal resolution is not our bottleneck; semantics and hard negatives are.
- Clip-level models (PaSST, CED, EfficientAT, AST) give only clip-level outputs. PaSST in particular needs strong-label training to give good frame predictions.
- **Best option for frame-level doorbell outputs: [PretrainedSED](https://github.com/fschmid56/PretrainedSED)** (verified). Checkpoints trained on AudioSet Strong with PSDS1 (paper): BEATs 46.5, M2D 46.3, ASiT 46.2, ATST-F 45.8, fPaSST 45.4. `frame_mn06` (1.62M parameters) and `frame_mn10` (3.83M) are the low-complexity options (their PSDS1 is not reported). Arbitrary-length audio is supported. Pseudo-label resolution is 40 ms. Companion paper: [2409.09546](https://arxiv.org/abs/2409.09546).
- The 2024 DCASE task-4 winners fine-tuned ATST-F, PaSST and BEATs, and used the ensemble for pseudo-labels ([2407.12997](https://arxiv.org/abs/2407.12997)).

Doorbell-class AP:
- I found no published per-class AP for Doorbell or Ding-dong for PANNs, AST or BEATs (search found only aggregate numbers). **Unverified/unavailable.**
- Compute it ourselves from the zero-shot scores. The project already has the 85 eval doorbell clips and the label-audit CSV; with the strong labels these can be re-scored on the doorbell segment only.
- Project data point (`results/benchmark/label_audit.md`): median max(Doorbell, Ding-dong) on test source clips is 0.43 (BEATs), 0.25 (AST), 0.40 (PANNs). 26-30% of source clips score under 0.05, which is itself a symptom of the label noise.

CPU inference cost (my estimate, not measured): ViT-B models (BEATs, EAT, Dasheng-base) on a 2 s window have about 100-200 tokens, roughly 15-30 GFLOPs. That is on the order of 0.1-0.3 s per window on 8 cores. Real-time streaming is therefore easy, and about 100k windows take a few hours. The MobileNet/CED-Tiny family is roughly 10-50x cheaper (unverified). The project already tried EfficientAT mn10 and dymn10: `effat_mn10` gave 4.67 FA/h at recall 0.12, so a small tagger alone is not enough here.

Recommendation: keep BEATs as the main backbone and add three cheap comparisons: (a) the PretrainedSED strong checkpoints, (b) Dasheng-base AS-finetuned, (c) EAT-base AS-2M finetuned. Each is a separate frozen-feature family for the ensemble. None needs training to start.

---------------------------------------------------------------------------------------------------

## Q2. Efficient fine-tuning on CPU

Evidence from the literature:
- Parameter-efficient transfer for AST ([2312.03694](https://arxiv.org/abs/2312.03694), code: [PETL_AST](https://github.com/umbertocappellazzo/PETL_AST)): adapters and LoRA outperform the other PETL methods; adapters are more efficient in few-shot settings and LoRA scales better with parameter count (search-result summary).
- LoRA on BEATs-like audio models for anomalous sound detection: [2409.07016](https://arxiv.org/abs/2409.07016) and [2508.12230](https://arxiv.org/abs/2508.12230). The latter reports that frozen weights plus LoRA beat full fine-tuning in most cases. Different task; indirect evidence only. I found no direct BEATs-LoRA few-shot classification study.
- Intermediate layers carry useful information: a learned weighted sum over all layers improved results for PaSST and BEATs ([2312.14005](https://arxiv.org/abs/2312.14005)). Our heads currently use the final (AS2M-finetuned, task-specialised) embedding or logits; lower layers are less specialised to the 527 classes and may separate "doorbell vs marimba" differently. This is a hypothesis to test, not a result.
- Distillation: [EfficientAT](https://arxiv.org/abs/2211.04772) (PaSST ensemble teacher, MobileNet student; KD raised a pre-trained MobileNet from .417 to .470 mAP) and [CED](https://arxiv.org/abs/2308.11957) (stores teacher logits and augmentation seeds on disk; 0.3% extra disk on AS). Both need AudioSet-scale data; we do not have it. A task-specific variant is feasible: teachers = BEATs + PANNs + (PretrainedSED/EAT/Dasheng) scored on our 100k mixtures, student = small MLP or `frame_mn`. Soft targets from an ensemble also soften the label noise. Expected gain is modest unless we also deploy the student on a weak robot CPU, which is outside our scope.

Feasibility on our CPU:
- Training the whole BEATs-base on 100k windows is not realistic (forward plus backward about 3x the forward cost, many epochs). Estimate: weeks.
- **Cache-then-finetune** is realistic. Run the frozen lower N blocks once over the 100k windows and store fp16 tokens. A 2 s window is about 100 tokens x 768 dims x 2 B, about 150 KB per window per layer, so about 15 GB per cached layer for 100k windows. Cache 2-3 layers (for example 6, 9, 12): 30-50 GB of the 800 GB free disk. Then train (a) an attention-pooling probe, (b) the last 2-3 transformer blocks with or without LoRA, or (c) a small temporal head. Cost per epoch is about 1/6 to 1/4 of the full forward. On 8 cores this is hours, not days (estimate).
- Limitation: augmentation is baked into the cached mixtures. Online augmentation (fresh noise, SNR and RIR each epoch) is lost, so the cache must be built from enough different mixtures (it is: 100k, but only one mixing per source). Consider 2-3 independent mixtures per positive source.
- Prompt tuning and VPT are cheap, but I found no audio-specific evidence for them that beats adapters; skip.

---------------------------------------------------------------------------------------------------

## Q3. Few-shot, open-set and KWS-style robustness

Few-shot bioacoustic SED (DCASE task 5):
- 2023 overview ([2306.09223](https://arxiv.org/abs/2306.09223)): the top system (NERCSLIP, F-score 63.78) used a prototypical network with frame-level embeddings, multitask learning and a VAD. A BEATs-encoder prototypical system (SINTEF) also participated, and Jung_KT used a negative-based loss.
- 2024 baseline ([2403.18638](https://arxiv.org/abs/2403.18638)) uses **negative hard sampling** as its domain-adaptation component and beats the vanilla prototypical network (no numbers in the page I read).
- Lessons for us: (a) frame-level embedding + prototype/negative-prototype heads; (b) explicitly sampling hard negatives; (c) a VAD or onset gate before the classifier. Our situation is not true few-shot (we have hundreds of positives), but the "unseen doorbell family" failure is.
- [ProtoSound](https://arxiv.org/abs/2202.11134) is a personalised, few-shot sound recognition system for deaf and hard-of-hearing users. At the competition the doorbell is not provided beforehand, so on-site enrolment is not possible; relevant only if the rules change.
- A directly relevant dataset: Zenodo "Open-set recognition and few-shot learning dataset for audio event classification in domestic environments" (see the data list). It was built for exactly "recognise the pattern sound, reject unwanted sounds".

Keyword-spotting practice for under 1 FA/h (all from search summaries of the papers, so verify before quoting numbers):
- Report false-reject rate at a fixed FA/h; typical operating points are 0.5-1 FA/h ([CRNN KWS 1703.05390](https://arxiv.org/abs/1703.05390), [max-pooling loss 1705.02411](https://arxiv.org/abs/1705.02411)).
- Posterior smoothing, a lockout period after a firing, and a latency window are standard, and our harness already does smoothing plus 3 s cooldown.
- Hard-example mining on long negative audio: regional hard-example mining reported 45-58% relative FRR reduction at about 1 FA/h (summary, unverified). A [2020 Interspeech paper](https://www1.se.cuhk.edu.hk/~hccl/publications/pub/202010_INTERSPEECH_KunZHANG.pdf) argues that FAs come from a small set of confusable negatives and up-weights them (34% relative FRR reduction at 0.5 FA/h on Hey Snips, per the summary).
- Cascades: a small always-on detector followed by a bigger verifier with more context ([Hey Siri](https://machinelearning.apple.com/research/hey-siri): a first pass of 5x32 units and a second pass of 5x192 units; a lower "second-chance" threshold). A [2022 latency-control paper](https://arxiv.org/abs/2206.07261) reports 25% fewer false accepts at a fixed latency.
- Applied to us: stage 1 = cheap frame model (`frame_mn10` or BEATs head) at a loose threshold. Stage 2 = BEATs-based verifier on a 3-5 s window around the trigger, trained on the stage-1 false alarms (this is mining plus a cascade in one step). Our harness allows latency up to event end + 1 s, so about 1-2 s of look-ahead is affordable.

One-class and OOD rejection of tonal music:
- Deep kNN is a strong simple audio OOD baseline ([2210.15283](https://arxiv.org/abs/2210.15283)); energy-based scores ([2010.03759](https://arxiv.org/abs/2010.03759)) are cheap. One 2025 audio study reports that logit-based scores (MSP, energy) beat Mahalanobis and kNN ([2507.06470](https://arxiv.org/abs/2507.06470), summary only). Using intermediate layers helps OOD ([2502.12849](https://arxiv.org/abs/2502.12849), summary only).
- Caveat: these detect "far from training data", while marimba and glockenspiel are close to doorbells in embedding space. Expect small gains; the better lever is training on those negatives (Q5). A cheap experiment: kNN distance to a bank of mined hard-negative embeddings as an additional veto feature in stage 2.

---------------------------------------------------------------------------------------------------

## Q4. Data

### (a) Verified downloadable doorbell sources

| # | Source | URL | Size | Licence | Approx. doorbell clips | Needs key? |
|--|--|--|--|--|--|--|
| 1 | **AudioSet Strong labels** (timestamps) | https://research.google.com/audioset/download_strong.html ; `https://storage.googleapis.com/us_audioset/youtube_corpus/strong/audioset_train_strong.tsv` (37.7 MB), `..._eval_strong.tsv` (5.6 MB), `mid_to_display_name.tsv`, `audioset_eval_strong_framed_posneg.tsv` | labels only (I downloaded and parsed all) | labels CC BY 4.0; audio is YouTube | Doorbell 267 clips / 15.0 min; Ding-dong 151 clips / 6.6 min; union 330 train + 61 eval excerpts (computed). 295 already local | no key; audio via yt-dlp, availability decays |
| 2 | AudioSet weak (class CSVs) | https://research.google.com/audioset/download.html | n/a | labels CC BY 4.0 | segment lines with either MID: balanced 110, unbalanced 541, eval 112 (grep count, computed); 607 clips already local | no |
| 3 | **Freesound API** | https://freesound.org/docs/api/overview.html ; search `GET /apiv2/search/?filter=tag:doorbell license:"Creative Commons 0"`, `page_size` max 150 | previews are small mp3/ogg | per-sound: CC0 / CC-BY / CC-BY-NC / Sampling+ | `tag:doorbell` search page showed **3,095** sounds: CC0 1,420, CC-BY 1,516, CC-BY-NC 142, Sampling+ 17 (page facets; exactness unverified). A plain `q=doorbell` with a CC0 filter showed 173, so the count depends on the query; the API count is the real check | **yes, free API key**. Rate limit 60 req/min, 2,000/day. Previews need only the key; original files need OAuth2 (30/min, 500/day) |
| 4 | FSD50K (already used) | https://zenodo.org/records/4060432 | already local | CC (per clip) | 144 doorbell clips local | no |
| 5 | Zenodo open-set / few-shot domestic dataset | https://zenodo.org/record/3689288 | 142 MB zip (downloaded and listed) | CC BY 4.0 | 24 pattern classes x 40 + 10 unwanted classes x 40 = 1,630 clips at 16 kHz mono (the page says 1,360). Classes are anonymous (`pattern_01..24`). A doorbell class is likely among them but **unverified**, so at most 40 clips | no |
| 6 | Mixkit | https://mixkit.co/free-sound-effects/doorbell/ | 22 clips | Mixkit licence (https://mixkit.co/license/#sfxFree); ML-training terms unverified | 22 | no, manual download |
| 7 | BigSoundBank | https://bigsoundbank.com/search?q=doorbell | 54 results | footer says "Free, royalty-free sounds (CC0)"; check each file page | 54 | no; per-page bulk download only |
| 8 | WavCaps (captions that link FreeSound, BBC, SoundBible, AudioSet-SL) | https://huggingface.co/datasets/cvssp/WavCaps | about 400k clips | HF card says CC-BY-4.0, README says academic use only; BBC part is RemArc | count of "doorbell" captions not checked | no; some FreeSound zips reported missing |
| 9 | BBC Sound Effects | https://sound-effects.bbcrewind.co.uk/ (could not fetch the site) | 33k | RemArc: personal, educational, research. Commentary says research does not cover AI training (search result, unverified) | unknown | no. **Avoid** |

### Negative/hard-negative sources (not doorbell)
- **FMA** (https://github.com/mdeff/fma, verified): fma_large is 106,574 x 30 s clips (about 888 h, 93 GiB); fma_full 879 GiB. Licence is per artist, meant for research. A large pool of real tonal music for class-agnostic hard-negative mining and long FA-rate estimation.
- ESC-50 door_wood_knock and AudioSet Knock (already local) are the only knock data; AudioSet Strong has Knock 166 clips / 3.5 min (computed).
- Not found or not checked (from memory, **unverified**): DESED has no dedicated doorbell class; SINS, CHiME-home, SONYC-UST, DCASE 2016 task 2 and Nonspeech7k have no doorbell class. I found no Kaggle or Hugging Face dataset dedicated to doorbells (searches on those domains returned only general sets). YouTube Creative-Commons doorbell videos are possible but I did not verify an extraction route or the licence status of the clips.

### (b) Better synthetic doorbells
- I found no paper on physical or modal synthesis of chimes as SED training data (searches returned only general synthetic SED work: Scaper-style mixing, [SynSonic](https://arxiv.org/abs/2509.18603) with a diffusion ControlNet on DESED).
- Reasonable approach (engineering, not literature): modal synthesis of the electromechanical "ding-dong" (2-4 inharmonic partials, exponential decays with different T60 per partial, strike transient, bar/tube modes), plus the electronic types (piezo buzzers, polyphonic melodies from ringtone lists, Westminster, "Für Elise"-style jingles, sample-rate-crushed). Randomise interval sets, tempo, partial ratios, decay, timbre filters, speaker/phone-speaker EQ. Real doorbell melodies are short (2-8 notes, usually under 4 s), which is the discriminative property versus music.
- Make **synthetic negatives with the same synthesiser** (random melodies, longer sequences, arpeggios, glockenspiel-like bar modes with many notes). The v1 benchmark notes that synthetic positives have no synthetic negatives, which opens a "synthetic tone" shortcut.
- Text-to-audio generation: [Synthio](https://arxiv.org/abs/2410.02056) (ICLR 2025) aligns a T2A model to a small dataset with preference optimisation and LLM-written captions. Open T2A models on CPU are slow (no timing verified). Low priority; if tried, generate a few hundred clips and check them with a tagger.

### (c) AudioSet strong labels (answering the question directly)
- **Yes**: both Doorbell (/m/03wwcy) and Ding-dong (/m/07r67yg) are in the strong label set (computed from the TSVs; both are also in the PretrainedSED class list).
  - Train: Doorbell 304 events in 226 clips (752 s); Ding-dong 129 events in 116 clips (289 s).
  - Eval: Doorbell 62 events in 41 clips (149 s); Ding-dong 49 events in 35 clips (110 s).
- The eval "framed posneg" file has 270 PRESENT and 2,529 NOT_PRESENT 960 ms frames for these two classes. The NOT_PRESENT frames were chosen to prefer confusable clips, so they are annotator-confirmed hard negatives. Useful for benchmark v2.
- Strong labels have 456 distinct labels but **no instrument-level music labels** ("such sounds were simply labeled as music"). So they cannot supply confirmed "marimba/glockenspiel" negatives; they do have Bell (1,245 clips), Church bell (423), Bicycle bell (189), Chime (93), Wind chime (239), Ding (365), Telephone bell ringing (548), Alarm clock (447), Knock (166) (computed).
- Local cross-check (computed, `results/benchmark/label_audit.csv` against the strong TSVs):

  | Local AudioSet doorbell clips | n | in strong set | have Doorbell/Ding-dong strong label |
  |--|--|--|--|
  | test (eval) | 85 | 80 | 48 |
  | val (bal_train) | 26 | 24 | 15 |

  Of the 15 audit-flagged clips that are in the strong set, 12 lack a doorbell label; for the 41 local clips in the strong set without a doorbell label, the most common strong labels are Music (33), male speech (15), Mechanisms (9), Tap, Generic impact and Tick (5 each); only 3 have Ding and 2 have Bell. Caveat: the strong annotators may have used other labels for a faint or ambiguous event, so listen to a sample before deleting.
- How to get the audio: yt-dlp by the `ytid_startms` id (same route the project used for weak AudioSet). The strong TSVs are tied to the 10 s excerpt, so the segment ids match the local file names (ytid).
- Also: the strong labels cover 5% of the AudioSet train set, so the PretrainedSED strong checkpoints saw some of our *train/val* AudioSet clips; **AudioSet eval clips (our test) are not in strong-train**. Other leakage checks are still needed for `bal_train`-derived val items.

---------------------------------------------------------------------------------------------------

## Q5. Hard negatives for tonal instruments vs chimes

Evidence in the project: worst negatives for all models are Marimba/xylophone, Glockenspiel, Ding, Keyboard, Piano, Church bell, Bicycle bell, Alarm clock. Heads trained on weak labels sometimes made marimba worse (BEATs mlp_res_hn: marimba 0.135 vs 0.096 zero-shot).

What the literature supports (no paper directly on marimba vs doorbell was found; the rest is my reasoning and should be tested):
1. **KWS-style confusable-negative weighting** (Interspeech 2020, above) and hard-example mining on long negative audio. For us: mine windows from FMA, the music-heavy AudioSet negatives and long streams, with the zero-shot ensemble as the miner. Bioacoustics has a similar idea, Cross-Model Confusion Mapping (a fixed pretrained classifier excludes the target class and finds segments that trigger false positives); I only saw the abstract summary.
2. **Temporal structure.** A doorbell is 1-8 isolated notes in a stereotyped pattern followed by silence or room tone. Marimba/glockenspiel/piano in music are long, rhythmic and usually overlaid on other instruments. Longer context (3-5 s) and a tiny sequence model on token features can use "number of onsets", regularity and what follows. The 2 s window used for BEATs w2 cannot see the end of a melody. This is a hypothesis; the 2023-24 DCASE systems show that frame-level context helps SED generally.
3. **Synthetic hard negatives matched to synthetic positives** (see Q4b), and **doorbell mixed over music** as a positive (so the head learns the event, not "no music"). Check that trainmix v1 contains both.
4. **Loss and sampling**: focal or class-weighted loss on the mined hard negatives, balanced per-class sampling for the top-N confusable AudioSet classes, label smoothing is already tried (`mlp_hn_ls`), mixup of positives with negatives is already tried.
5. **Multi-class heads**: a softmax or sigmoid head over {doorbell, ding-dong, bell family, mallet percussion, music, alarm family, knock, other} instead of a binary head lets the model learn the decision boundary between bell-like classes explicitly. Weak AudioSet labels for these classes are already in `data/raw/audioset` (about 100 clips each).
6. **Verification stage** (cascade) trained only on stage-1 false alarms, see Q3.

Expected gain is uncertain because the confusion may also come from label noise in the AudioSet hard-negative clips themselves (weak labels; a clip tagged Marimba may well contain a doorbell-like ding). Audit the top-FA negatives by listening before training on them.

---------------------------------------------------------------------------------------------------

## Q6. Evaluation

- **PSDS**: Bilen et al., [arXiv 1910.08440](https://arxiv.org/abs/1910.08440) defines the PSD-ROC and its normalised area up to a maximum effective FP rate `e_max` (events/hour), where effective FP rate adds a penalty for cross-triggers. Implementation: `psds_eval` on PyPI. [2306.15440](https://arxiv.org/abs/2306.15440) discusses post-processing-independent evaluation. For a single-class detector, cross-triggers are not defined, so PSDS reduces to the area under the TPR-vs-FA/h curve up to `e_max`. A reasonable choice is `e_max` = 2-5 FA/h, reported next to our recall@1FA/h. It gives a threshold-free summary that is less sensitive to which exact threshold the val stream picks. Parameters that I did not verify: default values of `alpha_CT`, `alpha_ST` and the intersection criteria.
- **Counting FA/h with confidence** (computed, exact Poisson 95% CI for the count):

  | observed FAs | 95% CI of the true count |
  |--|--|
  | 0 | 0-3.7 (rule of three: 0-3 one-sided) |
  | 3 | 0.6-8.8 |
  | 6 | 2.2-13.1 |
  | 12 | 6.2-21.0 |
  | 24 | 15.4-35.7 |
  | 48 | 35.4-63.6 |
  | 60 | 45.8-77.2 |

  The relative half-width is about 50% at 12 events and about 25% at 48-60 events. At 1 FA/h that means 12 h gives roughly +/-50% and 50-60 h gives roughly +/-25%. Our current val (12 h; 66 events) and test (6 h; 61 events) cannot rank methods that differ by less than a factor of about 1.5-2 in FA/h.
- **Recall (binomial, computed)**: n=61 events at recall 0.4 gives 0.28-0.53; n=122 gives 0.31-0.49; n=300 gives 0.34-0.46 (0.86-0.93 at 0.9). To resolve a 5-point improvement you need roughly 300+ independent events, and sources should be the resampling unit (bootstrap over source clips, because the 8 conditions of one source clip are not independent).
- **Cheap long negative streams**: you do not need to label every second. Run the candidate detectors over many hours of real audio (FMA, podcasts, TV, home recordings), and have a human verify only the alarms (listen to the top alerts, as in the label audit). Doorbells in such audio are rare, and the unverified remaining audio is treated as negative. Caveat: this biases against methods that fire where a doorbell actually occurred; real doorbells found in the alarms are removed from the FA count and added to the positives.
- **Benchmark v2 recommendations**:
  1. Positives: at least 300 distinct verified real sources, coming from AudioSet-strong-verified segments, new Freesound clips and clips we record ourselves (phone/laptop speaker playback in a room, as the rulebook describes). Cut each at the strong-label or human-labelled boundaries so that the "active region" is the doorbell.
  2. Stream: at least 24 h (preferably 48-60 h) of continuous negatives with real-world sources and hard-negative-heavy segments, plus at least 300 inserted doorbell events at random SNRs. Report FA/h with the Poisson CI, recall with a source-level bootstrap CI, and PSDS with `e_max` 2-5.
  3. Report on an operating point appropriate to the real use (Q7): FA probability per waiting window (see below), not only FA/h.
  4. Keep two splits of a "clean-label" subset and an "all labels" subset so progress is comparable to v1.
  5. Freeze the human-verified labels, with the listening protocol written in the manifest.

---------------------------------------------------------------------------------------------------

## Q7. RoboCup@Home specifics

- **Rulebook** (verified by cloning https://github.com/RoboCupAtHome/RuleBook, draft dated 2026-12-07; the change "Added doorbell/knock recognition" is in the 2026.1 section of `CHANGELOG.md`, 2025-12-01). In `tasks/HumanRobotInteractionChallenge.tex` (the former Receptionist):
  - Additional goal: "Detect doorbell sound as a signal that a guest has arrived."
  - "A doorbell sound will be played when a guest is by the door ready to be met. The doorbell sound will not be provided beforehand and may be any traditional doorbell sound. As an alternative, if no doorbell sound is available, the guest can knock on the door. Waiting for the doorbell is optional, robots can bypass it and directly meet the guest at the door. ... the robot must be waiting at the starting position and react instantly to the sound."
  - "The doorbell will only ring if the robot is waiting for a new guest at the starting position."
- **Implications for the project**:
  1. The positive is a *played* sound, so it comes through a loudspeaker (phone, laptop or PA) and a room. Our reverb and cheap-mic conditions are the right idea; adding "loudspeaker playback" (band-limited, nonlinear, close or distant) is a good augmentation and should be in benchmark v2.
  2. The doorbell is unknown, "any traditional doorbell sound". The unseen-family generalisation test is exactly right, but "traditional" suggests real ding-dong or chime sounds from sound libraries (Freesound, YouTube) rather than exotic electronic melodies, so real-library coverage matters more than synthetic families.
  3. Detection is needed only while the robot is waiting at the start position. This allows gating (listen only then) and a different FA budget: the relevant error rate is the chance of a FA during the waiting window (typically a few minutes per run), not per hour. At 1 FA/h, a 3-minute window gives about 5% FA probability. Recall in the same window can also use temporal accumulation (a second ring, or a second detection within seconds). I do not know the real wait durations; this is inference.
  4. **A knock is an explicit allowed alternative. PLAN.md treats knocking as a negative.** If the team wants the robot to handle the knock path, make knock a second positive class ("door-arrival event") and keep a separate binary doorbell score; ask the lead.
  5. Robot ego-noise (fans, motors) and arena noise matter more than music in the actual arena. Music with bells is probably rare there; the realistic false alarms are phones, kitchen noises, speech, laughter and other robots' sounds. The current hard-negative emphasis on mallet instruments is a benchmark choice, not necessarily the arena distribution.
- **Team reports**: I found no RoboCup@Home team description paper that describes doorbell detection (searches of TDPs from 2013-2024 returned only sound-source localisation, speech recognition and audio-detection tests as generic categories: Hibikino-Musashi 2018, b-it-bots 2013, UNSW 2019, Fbot 2024). So there is no published baseline to compare against. **Unverified: whether any team has used a pretrained tagger such as YAMNet or PANNs for it**; likely, but unpublished.

---------------------------------------------------------------------------------------------------

## Proposed Trial 3 plan (about 3-5 days, CPU-only; training steps are small)

Trial 3 theme: fix labels and data first, then a stronger zero-shot/frame-level family, then a cheap adaptation with mined hard negatives.

**Step 0 (half day, no training): label repair with AudioSet Strong.**
- Download the strong TSVs (done in scratch; re-download is 43 MB). Build `data/audit/strong_doorbell.csv` with per-clip event intervals. Mark every local AudioSet doorbell source as {strong-confirmed, strong-no-doorbell, not in strong}.
- Listen to 30-40 clips of "strong-no-doorbell" and all audit-flagged ones. Drop or relabel the clearly wrong. Crop the confirmed ones to the event interval (plus context).
- Report v1 metrics on the confirmed-only subset as a diagnostic (the official v1 number stays).

**Step 1 (1 day, inference only): new zero-shot families on benchmark v1.**
- PretrainedSED: BEATs_strong, M2D_strong, ATST-F_strong, `frame_mn10`; also Dasheng-base AS-finetuned and EAT-base AS-2M. Score Doorbell + Ding-dong at frame level, run the harness (val-tuned smoothing, cooldown 3 s). Add rows to the leaderboard.
- Ensemble the best 2-3 with CNN14 by logit mean (the BEATs+CNN14 ensemble already helped FA).

**Step 2 (1-2 days, mostly download and verification): data expansion.**
- Freesound API harvest of `tag:doorbell` (and `ding dong`, `door chime`, `door bell`, `buzzer door`, `intercom`): CC0 and CC-BY first. Fetch previews only. Remove duplicates by Freesound id against FSD50K and the bench; fingerprint-dedup; split by uploader. Score with BEATs and PretrainedSED; listen to a stratified sample (high score, low score) and discard the junk; target 800-2,000 verified clips.
- AudioSet: add the 391 strong-labelled doorbell excerpts (download the missing ~96), cropped to event intervals.
- Mine 1,000-3,000 hard-negative windows from FMA-large (random 100-200 h subset) and from the AudioSet negatives using the zero-shot ensemble; keep only after listening to the top 100-200 by score to discard actual doorbells.
- Build synthetic negatives with the same synthesiser as the synthetic positives (random melodies and arpeggios, longer phrases), and add loudspeaker-playback augmentation.

**Step 3 (1-2 days, CPU): cached-token adaptation.**
- Cache BEATs (and PretrainedSED-BEATs) fp16 tokens at layers 6, 9, 12 for the new trainmix v2 (about 100-150k windows, 40-60 GB).
- Train (a) attention-pool probe on a learned layer-weighted sum, (b) top 2 blocks with LoRA or full, (c) optionally a 3-5 s context verifier (small temporal conv/GRU over token sequences). Use the grouped-CV protocol from Trial 2 with a stronger selection set (confirmed real positives only; unseen-family synthetic).
- Hard-negative weighting (KWS-style) and focal loss; multi-class head over the bell/percussion/alarm family as an alternative; compare to binary.

**Step 4: benchmark v2 and final comparison.**
- Build the v2 long-stream FA set (24-60 h of real audio with alarm verification), the human-verified positives, and the loudspeaker condition. Re-run baselines (CNN14 zero-shot, BEATs zero-shot, PretrainedSED best, Trial 2 best, Trial 3 best) with CIs.

Success criteria: stream recall at 1 FA/h with CI that excludes the Trial 2 value; PSDS (`e_max` 2-5); recall on the "unseen real doorbell" subset (Freesound held-out uploaders).

## Trial 4 alternative (if Trial 3 stalls, or if data expansion shows the labels are the limit)

- **Distillation into a fast frame model.** Use an ensemble teacher (BEATs + PretrainedSED best + Dasheng + EAT + CNN14, calibrated) to produce soft frame-level targets on a large unlabelled and mined corpus (FMA, AudioSet, Freesound), then train `frame_mn10` or CED-Tiny-style student with the CED recipe (store teacher logits and augmentation seeds; [2308.11957](https://arxiv.org/abs/2308.11957)). Targets: CPU-realtime on a robot, with the ensemble's FA behaviour.
- **Active-learning loop**: use the cascaded detector on 100+ h of arena-like audio (own recordings with a robot, if available), label the top alarms, retrain; this is the standard KWS route to sub-1 FA/h, and the only one that targets the true deployment noise.
- **Few-shot style prototypes** (DCASE task 5 approach) over frame embeddings with explicit negative prototypes, if many different doorbells have to be accepted.
- Cheaper add-ons: kNN/energy OOD veto against the hard-negative bank, a temporal onset-count feature, and a second-chance lower threshold when two weak detections occur within a few seconds.

---------------------------------------------------------------------------------------------------

## Source list (main links)

- AudioSet strong: https://research.google.com/audioset/download_strong.html ; paper https://arxiv.org/abs/2105.07031
- PretrainedSED: https://github.com/fschmid56/PretrainedSED ; https://arxiv.org/abs/2409.09546 ; DCASE 2024 task 4 fine-tuning https://arxiv.org/abs/2407.12997
- EfficientAT: https://github.com/fschmid56/EfficientAT ; https://arxiv.org/abs/2211.04772 ; DyMN https://arxiv.org/abs/2310.15648
- CED: https://github.com/RicherMans/CED ; https://arxiv.org/abs/2308.11957
- EAT: https://github.com/cwx-worst-one/EAT ; https://arxiv.org/abs/2401.03497
- Dasheng: https://github.com/XiaoMi/dasheng ; https://arxiv.org/abs/2406.06992
- BEATs: https://arxiv.org/abs/2212.09058 ; M2D2: https://arxiv.org/abs/2503.22104 ; ATST-SED: https://arxiv.org/abs/2309.08153
- PETL for AST: https://arxiv.org/abs/2312.03694 ; LoRA for ASD: https://arxiv.org/abs/2409.07016, https://arxiv.org/abs/2508.12230 ; layer weighting: https://arxiv.org/abs/2312.14005
- Few-shot SED: https://arxiv.org/abs/2306.09223 ; https://arxiv.org/abs/2403.18638 ; ProtoSound https://arxiv.org/abs/2202.11134
- KWS: https://arxiv.org/abs/1703.05390 ; https://arxiv.org/abs/1705.02411 ; https://arxiv.org/abs/2206.07261 ; Hey Siri https://machinelearning.apple.com/research/hey-siri
- OOD for audio: https://arxiv.org/abs/2210.15283 ; https://arxiv.org/abs/2010.03759
- PSDS: https://arxiv.org/abs/1910.08440 ; https://arxiv.org/abs/2306.15440
- Synthio: https://arxiv.org/abs/2410.02056 ; SynSonic: https://arxiv.org/abs/2509.18603
- Data: https://freesound.org/docs/api/overview.html ; https://zenodo.org/record/3689288 ; https://mixkit.co/free-sound-effects/doorbell/ ; https://bigsoundbank.com/search?q=doorbell ; https://github.com/mdeff/fma ; https://huggingface.co/datasets/cvssp/WavCaps
- RoboCup@Home rulebook: https://github.com/RoboCupAtHome/RuleBook (`tasks/HumanRobotInteractionChallenge.tex`)
