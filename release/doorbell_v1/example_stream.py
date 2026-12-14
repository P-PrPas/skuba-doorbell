#!/usr/bin/env python
"""Minimal streaming example: read a wav/flac file in 0.25 s chunks (as a microphone callback would deliver them) and print detections.
usage: python example_stream.py recording.wav [--preset balanced] [--model student_frame_mn10_W4.onnx] [--cpu]"""
import argparse
from pathlib import Path
import soundfile as sf
from doorbell_detector import DoorbellDetector

ap = argparse.ArgumentParser(); ap.add_argument("wav"); ap.add_argument("--preset", default="balanced"); ap.add_argument("--cpu", action="store_true")
ap.add_argument("--model", default=str(Path(__file__).with_name("student_frame_mn10_W4.onnx"))); a = ap.parse_args()
det = DoorbellDetector(a.model, preset=a.preset, providers=["CPUExecutionProvider"] if a.cpu else None)
print(f"providers={det.providers} preset={det.preset} thr={det.thr:.3f} k={det.k} cooldown={det.cooldown_s:g}s")
audio, sr = sf.read(a.wav, dtype="float32")
chunk = int(0.25 * sr)
for i in range(0, len(audio), chunk):
    for d in det.push(audio[i:i + chunk], sr):
        print(f"DOORBELL at t={d.time:6.1f} s  score={d.score:.3f}")
print(f"done: {len(audio) / sr:.0f} s of audio")
