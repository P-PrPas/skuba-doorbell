# SKUBA doorbell_v1 — ตัวตรวจจับเสียงกริ่งประตู (streaming, CPU/GPU)

โมเดลขนาดเล็ก (2.97 M parameters, ONNX 12 MB) สำหรับตอบคำถามว่า "ตอนนี้มีเสียงกริ่งประตู (doorbell) ดังอยู่หรือไม่" จากเสียงไมโครโฟนแบบต่อเนื่อง
ออกแบบสำหรับหุ่นยนต์ RoboCup@Home (robot laptop RTX 3050 4 GB ที่โหลดคู่กับ speech model) ใช้งานผ่าน Python API ที่พึ่งพาแค่ `onnxruntime` + `numpy`
(ส่วน ROS 2 wrapper เป็นหน้าที่ของผู้ใช้)

- โมเดล: `student_frame_mn10_W4.onnx` (distilled student, MobileNetV3 `frame_mn10`, PretrainedSED AudioSet-strong init) — `.pt` (PyTorch checkpoint) เก็บไว้เพื่อ reproducibility
- Streaming: window 4 s, hop 1 s, causal (ไม่มี look-ahead), score = sigmoid ของ logit วินาทีสุดท้ายของ window
- Post-processing (เหมือน benchmark harness ทุกประการ): trailing-mean smoothing k hop → threshold → cooldown 3 s

## สิ่งที่ตรวจจับ / ไม่ตรวจจับ

ตรวจจับ: เสียงกริ่งบ้านทั่วไป — ding-dong / chime, กริ่งอิเล็กทรอนิกส์แบบมีทำนอง, กริ่งไฟฟ้าแบบระฆัง, กริ่งมือ/ระฆังเล็กแบบกล
**ไม่ถือเป็นกริ่ง (negative):** เสียงเคาะประตู (knock), ริงโทนโทรศัพท์, นาฬิกาปลุก/alarm, ไมโครเวฟ, ระฆังโบสถ์, wind chime, ดนตรีที่มีระฆัง/glockenspiel, กระดิ่งจักรยาน
(เป็น hard negatives ในการ train/ประเมิน; ยังเกิด false alarm ได้บ้าง เช่น Tubular bells, alarm clock, ringtone)

## Input / Output

| | |
|--|--|
| ONNX input `wav` | `float32 [1, 64000]` = เสียง mono 16 kHz ล่าสุด 4 s, ช่วงค่า [-1, 1] (ไม่ normalize ระดับเสียง) |
| ONNX output `logit` | `float32 [1]` = logit ของวินาทีสุดท้ายใน window (max ของ 25 frames ของ logsumexp(Doorbell, Ding-dong)); `score = sigmoid(logit)` |
| `DoorbellDetector.push(chunk, sr)` | chunk ความยาวเท่าไรก็ได้, mono `(n,)` หรือ `(n, ch)` (เฉลี่ยเป็น mono), float หรือ int16, sample rate เท่าไรก็ได้ (≠ 16 kHz → polyphase resample ด้วย scipy ภายใน) |
| Detection | `Detection(time, score, raw_score)` — `time` = วินาทีนับจาก `reset()` ณ ปลาย hop ที่ตรวจเจอ (เสียงกริ่งดังอยู่ในราว 1 s ก่อนหน้า); latency เฉลี่ยจาก onset ≈ 1.0–1.1 s |
| ช่วงเริ่มต้น | ก่อนมีเสียงครบ 4 s จะเติม 0 ทางซ้าย (causal) ใช้งานได้ตั้งแต่ hop แรก; ต่างจาก harness (reflect padding อ่านล่วงหน้า) เฉพาะ 3 hop แรกของ stream |

## ติดตั้ง

```bash
pip install onnxruntime-gpu numpy scipy soundfile      # CPU only: onnxruntime แทน onnxruntime-gpu
```
- `scipy` ใช้เฉพาะเมื่อ sample rate ≠ 16 kHz; `soundfile` ใช้เฉพาะ `score_file()` / example / calibrate
- **หมายเหตุ onnxruntime-gpu:** ทดสอบกับ `onnxruntime-gpu==1.22.0` (CUDA 12 + cuDNN 9) ซึ่งทำงานได้ทั้งบน V100 (เครื่องพัฒนา) และเป็น build ที่แนะนำสำหรับ RTX 3050 (sm_86).
  รุ่นล่าสุดบน PyPI (1.32 ตอนทดสอบ) เป็น build CUDA 13 ซึ่ง **สร้าง session บน V100 ไม่ได้** (cuBLAS "architectural feature absent"); บน RTX 3050 ควรใช้ได้ แต่ยังไม่ได้ทดสอบ → pin เวอร์ชัน CUDA 12 ไว้เพื่อความปลอดภัย
- ถ้า CUDA provider โหลดไม่ได้ detector จะ fallback เป็น CPU เอง (ดู `det.providers`)

## Quickstart

```python
from doorbell_detector import DoorbellDetector

det = DoorbellDetector("student_frame_mn10_W4.onnx", preset="balanced")   # providers=None -> CUDA ถ้ามี ไม่งั้น CPU
# det.set_preset("very_sensitive")               # เปลี่ยน preset ระหว่างทำงาน
# det.set_threshold(0.30)                        # หรือกำหนด threshold เอง (k=..., cooldown_s=... เลือกได้)

def on_audio(chunk, sr):                         # เรียกจาก mic callback / ROS topic ได้เลย ขนาด chunk ใดก็ได้
    for d in det.push(chunk, sr):
        print(f"doorbell at {d.time:.0f} s, score {d.score:.2f}")

# offline: det.score_file("rec.wav") -> dict(times, raw_scores, smoothed, detections, sr)
# det.reset()   # เริ่ม stream ใหม่ (ล้าง buffer/smoothing/cooldown, เวลานับ 0 ใหม่)
```
API: `push(audio_chunk, sr) -> list[Detection]`, `reset()`, `score_file(path, pad="zeros"|"reflect")`, `set_threshold(thr, k=None, cooldown_s=None)`, `set_preset(name|dict)`, `det.last_hops` (raw/smoothed score ของทุก hop ใน `push` ล่าสุด — เอาไปแสดงผล/log ได้),
`det.presets`. โมเดลถูกเรียก 1 ครั้งต่อ 1 s ของเสียง; `push` ที่ยังไม่ครบ hop จะแค่เก็บเสียง (ไม่ block)

หมายเหตุสำหรับ wrapper: เสียงกริ่งที่ดังยาว (เช่น 8 s) จะได้ detection ซ้ำทุก ~3 s (cooldown) — benchmark นับเป็น event เดียว; ใน wrapper ควร debounce เอง หรือเพิ่ม `cooldown_s` ผ่าน `set_threshold(thr, cooldown_s=8)`.
ควรเรียก `push` จาก thread เดียว (session ถูกแชร์ state); ถ้า audio callback ต้องไม่ถูกบล็อก ให้ใส่ queue + worker thread (inference บน GPU ≈ 3 ms).

ตัวอย่างอ่านไฟล์ทีละ 0.25 s: `python example_stream.py recording.wav --preset balanced`

```
$ python example_stream.py data/bench_v2/test/stream/chunk_100.flac        # test-stream chunk 600 s (มีกริ่งจริง AudioSet ที่ 531.5–539.6 s)
providers=['CUDAExecutionProvider', 'CPUExecutionProvider'] preset=balanced thr=0.376 k=1 cooldown=3s
DOORBELL at t= 533.0 s  score=0.825
DOORBELL at t= 536.0 s  score=0.913
DOORBELL at t= 539.0 s  score=0.935
done: 600 s of audio
```
(3 detection ของกริ่งเดียวที่ดัง 8 s; ไม่มี false alarm ใน 10 นาทีนี้)

## Presets (threshold)

เลือก (k, threshold) จาก **val_union 36 ชม. ด้วย curated events** (131 real / 122 curated events) โดย harness grid search → recall สูงสุดภายใต้งบ FA/h ของ preset นั้น; cooldown 3 s ทุก preset.
ค่า TEST (24 ชม., 248 real / 217 curated events, frozen benchmark) ใช้ **รายงานเท่านั้น** ไม่ได้ใช้เลือก; CI = bootstrap ตาม source (recall), Poisson (FA/h).
Near-arena = real events ที่ SNR ≥ 5 dB. ข้อมูลทั้งหมดอยู่ใน `presets.json` (รายละเอียดมากขึ้น: `results/trials/t7/presets.json`)

| preset | k, thr | val curated recall | val FA/h | TEST curated recall [CI] | TEST official recall [CI] | TEST FA/h [CI] | near-arena recall [CI] | FA/h นอกฉากดนตรี |
|--|--|--|--|--|--|--|--|--|
| `strict` (≤0.5) | 1, 0.4704 | 0.367 | 0.47 | 0.470 [0.37, 0.57] | 0.423 [0.33, 0.51] | 0.42 [0.20, 0.77] | 0.523 [0.40, 0.64] | 0.34 |
| `balanced` (≤1, default) | 1, 0.3758 | 0.438 | 1.00 | 0.516 [0.42, 0.62] | 0.468 [0.37, 0.56] | 0.92 [0.57, 1.39] | 0.564 [0.45, 0.68] | 0.57 |
| `sensitive` (≤2) | 1, 0.2877 | 0.460 | 1.83 | 0.576 [0.47, 0.68] | 0.520 [0.42, 0.61] | 1.71 [1.23, 2.32] | 0.597 [0.48, 0.71] | 1.37 |
| `very_sensitive` (≤5) | 1, 0.1829 | 0.534 | 4.94 | 0.641 [0.54, 0.73] | 0.589 [0.49, 0.68] | 4.67 [3.84, 5.62] | 0.651 [0.54, 0.76] | 4.11 |

- "official" = real events ทั้งหมด (รวมที่ label ไม่แน่ใจ, ใช้ตัวเลขนี้เทียบ leaderboard เดิม); "curated" = ตัด event ที่ไม่ใช่กริ่งจริงออก (`not_doorbell`) — ตัวเลขหลักของเรา
- ที่ RoboCup หุ่นฟังเฉพาะช่วงรอสั้น ๆ → `sensitive` / `very_sensitive` อาจรับได้ (FA 5/h = เฉลี่ยผิด 1 ครั้งต่อ 12 นาที; หน้าต่างรอ 3 นาที ≈ 0.25 ครั้ง) แต่ preset เหล่านี้ใช้ k=1 เหมือนกันหมด จึงเป็นการเลื่อน threshold อย่างเดียว
- ความไม่แน่นอน: val มีแค่ 122 curated events → recall ต่างกัน ~0.02–0.03 ระหว่าง preset ข้างเคียงอยู่ในระดับ noise; FA/h บน test (0.4 / 0.9 / 1.7 / 4.7) ใกล้งบที่ตั้งบน val ทุก preset

## Latency / VRAM

batch 1, 1 hop = 1 inference ของ window 4 s (`bench_latency.py`, median / p95 ของ 200 ครั้งหลัง warm-up 50; `bench_latency.json`). เครื่องทดสอบ: **V100 (32 GB) + 8 CPU cores (เครื่องใช้ร่วมกับงานอื่น, load ~4–7)**, onnxruntime-gpu 1.22.0

| setup | median ms | p95 ms | GPU memory ทั้ง process (รวม CUDA context) |
|--|--|--|--|
| CPU, 1 thread | 29.3 | 35.7 | – |
| CPU, 4 threads | 14.3 | 16.0 | – |
| CUDA EP, ค่า default (numpy in/out) | 3.8 | 4.0 | 366 MiB |
| CUDA EP + `arena_extend_strategy=kSameAsRequested`, `cudnn_conv_algo_search=HEURISTIC` | 3.6 | 4.1 | 366 MiB |
| CUDA EP + IO binding (input บน GPU) | 3.0 | 3.8 | 368 MiB |
| **CUDA EP + CUDA graph + IO binding** | **2.65** | **2.67** | 394 MiB |
| end-to-end `DoorbellDetector.push()` 1 s @16 kHz, CPU | 18.1 | 24.0 | – |
| end-to-end `push()` 1 s @16 kHz, CUDA | 3.1 | 4.0 | 366 MiB |
| end-to-end `push()` 1 s @**48 kHz** (รวม resample), CUDA | 11.6 | 19.3 | 366 MiB |

- **ประมาณการสำหรับ RTX 3050 (ไม่ได้วัดจริง):** ใช้สมมติฐานเดิมของ Trial 6 ว่า GPU ช้ากว่า V100 3–4 เท่า → CUDA EP ≈ 9–15 ms, CUDA graph ≈ 8–11 ms ต่อ hop; ทั้งหมดต่ำกว่างบ 15 ms และห่างจาก hop 1 s มาก (<2 % ของเวลา).
  ตัวเลข ORT ที่วัดได้ยัง **โดน CPU launch overhead ครอบ** (GPU time จริงของ student ≈ 1.6 ms บน V100 ตาม Trial 6) จึงอาจดีกว่า 3–4× บน laptop ที่ CPU เร็ว แต่ไม่ควรนับ
- **VRAM:** weights + activations ≈ 21 MB (วัดด้วย torch fp16, Trial 6; ONNX fp32 weights 12 MB); ที่ต้องจองจริงต่อ process คือ CUDA context + cuDNN/cuBLAS ≈ 0.37–0.39 GB (ตัวเลขข้างบน) → พอสำหรับ budget ร่วมกับ speech model บน 4 GB.
  ถ้าต้องประหยัดมากกว่านี้: ใช้ CPU provider (4 thread ≈ 14 ms/hop ต่อเครื่องนี้, CPU ของ laptop ต้องวัดเอง)
- **Setup ที่แนะนำสำหรับหุ่น:** `CUDAExecutionProvider` + `provider_options={"arena_extend_strategy":"kSameAsRequested","cudnn_conv_algo_search":"HEURISTIC"}` (ลดการจอง memory ของ ORT; latency ไม่ต่างอย่างมีนัยสำคัญ). CUDA graph (+IO binding) ลดได้อีก ~1 ms และ p95 นิ่งขึ้น — ทำได้จริงกับโมเดลนี้ (ดูโค้ดใน `bench_latency.py`, variant `cuda_graph`) แต่ไม่จำเป็นเมื่อ hop = 1 s;
  ถ้ารับเสียง ≠ 16 kHz ให้ตั้ง mic เป็น 16 kHz ถ้าทำได้ (resample 4 s ต่อ hop ใช้ CPU ~6–8 ms; คงที่ ไม่กระทบความถูกต้อง)

## ผลการประเมิน (SKUBA-DB-Bench v2 test, frozen, 24 ชม. synthetic-scene stream)

Operating point = `balanced` (thr จาก val_union; ยืนยันตรงกับ `results/leaderboards/v2_curated.md` แถว "[RELEASE CANDIDATE]"). ตัวเลขทั้งหมดเป็น event-level recall ใน stream, tolerance ตาม harness (detection ใน [onset, offset+1 s]).

| metric | ค่า |
|--|--|
| curated recall @0.92 FA/h | **0.516** [0.42, 0.62] (112/217 events, 70 sources) |
| official (real) recall @0.92 FA/h | **0.468** [0.37, 0.56] (116/248 events) |
| FA/h | 0.92 [0.57, 1.39] (22 FA / 24 ชม.); 0.57/h ถ้าไม่นับฉาก tonal/crowd music |
| near-arena (SNR ≥ 5 dB) recall | 0.564 [0.45, 0.68] (real, n=149); curated 0.630 (n=127) |
| latency median / p90 จาก onset | 1.05 s / 2.2 s |
| ครู (T4 ensemble 261 M params) | curated 0.544 [0.44, 0.65], official 0.488 [0.39, 0.58] @0.88 FA/h — CI ซ้อนกันทั้งหมด |
| clip-level (threshold FPR 1 % บน val) | AUPRC (hard negatives) 0.822 [0.795, 0.847]; recall@FPR1 % (hard) 0.252; knock FPR 0.000 (clip) / 0.0125 (stream trigger) |

**แยกตาม subtype (curated, hit/n events, balanced):** chime_dingdong 15/22 (0.68; 8 sources), electronic_melody 11/13 (0.85; 4), mechanical_handbell 5/14 (0.36; 4), ringing_bell_electric 7/26 (0.27; 6), **buzzer 0/8 (0; 2)**, audioset_strong 74/134 (0.55; 46).
(อีก preset: strict 15/10/4/7/0/66, sensitive 17/11/6/7/0/84, very_sensitive 19/11/7/9/0/93 ตามลำดับ subtype ข้างต้น)

**แยกตาม condition (stream, balanced; real [curated] recall):**

| condition | n real (curated) | real recall | curated recall |
|--|--|--|--|
| plain (ไม่ degrade เพิ่ม) | 94 (79) | 0.479 | 0.557 |
| reverb (RIR จริง) | 68 (60) | 0.515 | 0.550 |
| cheapmic (band-limit/EQ/clipping) | 31 (27) | 0.548 | 0.593 |
| **speaker** (เล่นผ่านลำโพงแล้วอัดใหม่) | 55 (51) | **0.345** | 0.373 |

| SNR (dB) | [-5,0) | [0,5) | [5,10) | [10,15) | [15,20] |
|--|--|--|--|--|--|
| real recall (n) | 0.294 (51) | 0.354 (48) | 0.462 (52) | 0.619 (42) | 0.618 (55) |

ตัวเลข condition/SNR ของ preset อื่นอยู่ใน `results/trials/t7/presets.json`. CI ของตัวเลขย่อย (n ต่ำ) กว้างมาก อ่านเป็นแนวโน้มเท่านั้น.

## ข้อจำกัดที่ทราบ (Known limitations)

- **Buzzer (กริ่งแบบ "บึ้ด" ยาว): 0/8 events ทุก preset** — โมเดลไม่เห็นเป็น doorbell (ครูเป็นเหมือนกัน)
- **Ringing-bell แบบกระดิ่งไฟฟ้า (กริ่งรัวยาว): ~27 %** (7/26, 1 จาก 6 sources) ที่ balanced; mechanical handbell 36 %. กริ่งแบบ ding-dong/chime และ melody ดีที่สุด (68–85 %)
- recall ลดลงชัดที่ **SNR ต่ำ** (≈0.3 ที่ < 5 dB) และเมื่อเสียงมาจาก **ลำโพง (0.35)**; ที่ระดับ near-arena (SNR ≥ 5) ≈ 0.56 — แปลว่า **ภายใต้ operating point 1 FA/h โมเดลนี้ยังพลาดกริ่งมากกว่าครึ่ง** ในสถานการณ์จริงอาจได้ดีกว่า/แย่กว่านี้ ต้อง calibrate หน้างาน ใช้ preset ไวขึ้นถ้ารับ FA ได้
- **เคาะประตู (knock) ถือเป็น non-doorbell** — โมเดลถูก train ให้ปฏิเสธ (trigger rate ~1 % ใน stream); ถ้างานต้องการให้เคาะ = กริ่ง โมเดลนี้ไม่เหมาะ
- ถูก train/ประเมินที่ **16 kHz mono เท่านั้น**; sample rate อื่นถูก resample ก่อน (ผลต่างจาก native 16 kHz ≤ 0.001 ใน test ของเรา แต่ไม่ได้ประเมิน recall ที่ mic/สัญญาณต่างกัน). ระดับสัญญาณไม่ถูก normalize → ถ้า gain ของ mic ต่ำมาก recall ลดลง (ตรวจด้วย calibrate.py)
- **threshold ปรับบน benchmark แบบ synthetic scene** (ผสมเสียงกริ่งจริง + noise/babble/ดนตรี/echo จริง แต่ไม่ใช่ห้องแข่งจริง) → FA/h จริงอาจต่างจาก 0.9/h มากทั้งสองทาง; **ต้อง calibrate บนสถานที่จริง** (ด้านล่าง)
- false alarm หลักจาก: ดนตรี tonal (11 จาก 22 FA ใน test), ระฆัง/chime ในดนตรี (Tubular bells, glockenspiel), alarm clock, ringtone, เสียงตะโกน
- Benchmark มี positive sources จำกัด (curated 70 sources) → CI กว้าง (±0.1); checkpoint/W เลือกจากหลายสิบ candidate บน val จึงมี optimism เล็กน้อย; ตัวเลข "≈ 90–95 % ของครู" เป็นการประมาณ
- ไม่ได้ทดสอบบน RTX 3050 จริง และ ROS 2 wrapper ไม่รวมอยู่ใน release นี้

## Field calibration (วันติดตั้งหน้างาน)

เป้าหมาย: วัด false alarm จริงของ arena ผ่านไมค์ของหุ่น แล้วเลือก preset ที่ไวที่สุดภายในงบ FA ของช่วงรอ

1. อัดเสียงบรรยากาศสนาม **ไม่มีเสียงกริ่ง** ผ่านไมค์/สายสัญญาณ/gain เดียวกับที่หุ่นใช้จริง นาน 10–30 นาที (ยิ่งนานยิ่งดี) ให้มีเสียงจริง: ฝูงชน พิธีกร ดนตรี มอเตอร์หุ่น (เปิดตามที่จะเกิดจริง) และกริ่ง/ระฆังอื่น ๆ
2. (แนะนำ) อัดเสียงกริ่งจริงของสนามผ่านไมค์หุ่น 3–10 ครั้ง ระยะ/มุมที่จะเจอในงาน (ไฟล์ละ 1 ครั้งขึ้นไป)
3. รัน:
   ```bash
   python calibrate.py --ambient arena_10min.wav arena_20min.wav --doorbell bell1.wav bell2.wav bell3.wav \
                       --window-min 5 --budget 0.5 --write-preset venue_presets.json
   ```
   `--window-min` = ความยาวช่วงที่หุ่นฟังรอกริ่ง, `--budget` = จำนวน false alarm ที่คาดหวังสูงสุดต่อช่วงรอ (0.5 = ผิดครึ่งครั้งต่อช่วง)
4. สคริปต์รายงาน: เปอร์เซ็นไทล์ของ score บน ambience, จำนวน detection (= FA) / FA/h / คาดต่อช่วงรอ + upper bound 95 % (Poisson) / สัดส่วนช่วงรอที่มี FA อย่างน้อย 1 ครั้ง ต่อ preset, ผล hit ของไฟล์กริ่ง, แล้ว **แนะนำ preset ที่ไวที่สุดที่ FA อยู่ในงบ**
   (แยกแบบ point estimate และแบบ conservative ใช้ upper bound) พร้อม threshold เฉพาะสนาม (0.9 × max score ของไฟล์กริ่งที่อ่อนที่สุด) ซึ่ง `--write-preset` จะบันทึกเป็นไฟล์ที่โหลดได้ด้วย
   `DoorbellDetector(model, preset="venue", presets_path="venue_presets.json")`
5. ข้อควรระวัง: ambience สั้น พิสูจน์อัตรา FA ต่ำไม่ได้ (0 detection ใน T นาที → upper bound 95 % = 3/T ต่อชั่วโมง); ถ้าไม่มี preset ไหนอยู่ในงบ แปลว่ามีเสียงรบกวนเฉพาะที่ทำให้หลอน — ดู `--json` เพื่อหาช่วงเวลา แล้วลดต้นเหตุ/เพิ่มงบ/ยอมใช้ strict
   ทำซ้ำเมื่อเปลี่ยน mic, gain, ตำแหน่งติดตั้ง หรือสถานที่

## ทดสอบ

```bash
pip install pytest soundfile scipy onnxruntime-gpu
pytest -v release/doorbell_v1/tests          # ต้องมี data/bench_v2 + results/scores_v2 (ไม่มีจะ skip ส่วนที่ต้องใช้ benchmark)
python release/doorbell_v1/bench_latency.py  # latency / GPU memory
```
`tests/test_parity.py`: (a) score ของ detector เทียบ score ที่ harness บันทึกไว้บน test-stream 4 chunk (2, 60, 100, 143; 600 hop ต่อ chunk), และ detection ของทุก preset ตรงกับ harness;
(b) chunk-size invariance (0.1 s / 1 s / 7 s / ขนาดแปลก ๆ ที่ 16 kHz และ 44.1 kHz ได้ score เหมือนกันทุก bit และ detection เท่ากัน) + int16/stereo; (c) CPU vs CUDA provider.
ผลล่าสุด (V100, onnxruntime-gpu 1.22.0): **11 passed** — max |Δscore| เทียบ harness = 3.0e-4 / 7.1e-4 / 8.1e-4 / 5.3e-4 (chunk 2/60/100/143; ต่างเพราะ harness ใช้ fp16 autocast, ORT ใช้ fp32); CPU vs CUDA max |Δscore| = 3e-7; 44.1 kHz→16 kHz vs native ≤ 1e-3.
CPU-only: 10 passed, 1 skipped (CUDA).

## สร้างมาอย่างไร (how it was built)

1. Benchmark: SKUBA-DB-Bench v2 (แยก split ตาม source group, test frozen, threshold เลือกบน val เท่านั้น) — `docs/PLAN.md`, `results/benchmark/bench_v2.md`, `results/curation/summary.md` (นิยาม curated / subtype)
2. Teacher ensemble T4 (261 M params): 0.6 × BEATs+MLP head (mined hard negatives) + 0.2 × fPaSST SED fine-tuned + 0.2 × PANNs CNN14 zero-shot — `results/trials/t4/summary.md`, `results/leaderboards/v2_curated.md`
3. Distillation เข้า student `frame_mn10` (PretrainedSED AudioSet-strong init): ข้อมูล train split เท่านั้น — curated SedMix mixtures 110 k windows + 18 k windows ที่ mine จาก 48 ชม. negative stream + 11 k windows ที่ mine จาก student เอง,
   target = GT frame labels + soft/logit ของ teacher; เลือก checkpoint (s4 step 8000) และ window W = 4 s จาก val เท่านั้น — `results/trials/t6/summary.md`, `results/trials/t6/select_*.json`, `src/doorbell/student.py`, `scripts/t6_*.py`
4. Export ONNX (mel front end เขียนใหม่ด้วย conv1d/matmul, ตรวจ parity กับ torch max |Δ| 2.4e-6) — `scripts/t6_onnx.py`, `student_frame_mn10_W4.parity.json`; presets — `scripts/t7_presets.py`, `results/trials/t7/presets.md`

## ข้อมูล / ลิขสิทธิ์ / attribution

- Freesound clips ที่เราดึงเอง (train) เป็น CC0 หรือ CC BY — รายการ attribution ของ CC BY: `results/benchmark/freesound_attribution.md`
- AudioSet: annotation ภายใต้ CC BY 4.0 (เสียงมาจาก YouTube); FSD50K: license แยกรายคลิป (CC0 / CC BY / CC BY-NC / CC Sampling+) ตามไฟล์ metadata ของ FSD50K
- PretrainedSED (weights เริ่มต้นของ student): MIT. ครู (BEATs, fPaSST, PANNs) ใช้เพื่อสร้าง soft target ตอน train เท่านั้น ไม่รวมอยู่ใน release; ตรวจ license ของแต่ละ repo ต้นทางก่อนใช้เชิงพาณิชย์
- weights ใน release นี้ได้มาจากข้อมูลที่มี license ผสม (FSD50K มีคลิป CC BY-NC / Sampling+ ปนอยู่ได้) → ตรวจสอบเงื่อนไขก่อนนำไปใช้เชิงพาณิชย์ นอกงานแข่ง/วิจัย

## ไฟล์

`doorbell_detector.py` (API), `student_frame_mn10_W4.onnx` / `.pt` / `.parity.json`, `presets.json`, `postproc.json` (ค่าเดิมของ release candidate), `calibrate.py`, `bench_latency.py` + `bench_latency.json`, `example_stream.py`, `tests/test_parity.py`
