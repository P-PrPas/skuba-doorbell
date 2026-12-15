"""Figures for the doorbell report (team style: IBM Plex Sans Thai, SKUBA greens)."""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parent / "fig"; OUT.mkdir(exist_ok=True)
REPO = Path(__file__).resolve().parents[2]
D = json.load(open(Path(__file__).resolve().parent / "data.json"))

import os
FONT_DIR = Path(os.environ.get("PLEX_FONT_DIR", "/usr/local/share/fonts/plex"))  # IBM Plex Sans Thai TTFs
for f in FONT_DIR.glob("*.ttf"):
    fm.fontManager.addfont(str(f))
plt.rcParams.update({
    "font.family": "IBM Plex Sans Thai", "font.size": 9, "axes.edgecolor": "#5B635B", "axes.labelcolor": "#111411",
    "xtick.color": "#5B635B", "ytick.color": "#5B635B", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#E2E6E2", "grid.linewidth": 0.7, "axes.axisbelow": True, "savefig.dpi": 220,
    "legend.frameon": False, "axes.titleweight": "bold", "axes.titlesize": 10, "axes.titlelocation": "left",
})
GREEN, DGREEN, INK, GREY, SLATE, BROWN, LIGHT = "#1EE826", "#0B8F15", "#111411", "#5B635B", "#6B7A88", "#B07B3E", "#BBC2BB"
CMAP = LinearSegmentedColormap.from_list("skuba", ["#0b0f0b", "#0c3b10", "#0B8F15", "#1EE826", "#eaffea"])
MODELS = ["CNN14 zero-shot", "BEATs + MLP", "T4 ensemble (teacher)", "doorbell_v1 student"]
MCOL = {"CNN14 zero-shot": LIGHT, "BEATs + MLP": SLATE, "T4 ensemble (teacher)": BROWN, "doorbell_v1 student": GREEN}
MLAB = {"CNN14 zero-shot": "CNN14 zero-shot (baseline)", "BEATs + MLP": "BEATs + MLP head", "T4 ensemble (teacher)": "T4 ensemble · 261M (teacher)", "doorbell_v1 student": "doorbell_v1 · 3M (ours)"}


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white"); plt.close(fig)


# ---------------------------------------------------------------- 1 progression
def progression():
    rows = [("CNN14\nzero-shot", .341, "81M", LIGHT), ("BEATs\nzero-shot", .438, "91M", LIGHT), ("BEATs\n+ MLP", .488, "91M", SLATE),
            ("fPaSST\nfine-tuned", .392, "89M", SLATE), ("T3 ens.\n2 models", .516, "180M", BROWN), ("T4 ens.\n3 models", .544, "261M", BROWN),
            ("T5 ens.\ncurated", .521, "261M", BROWN), ("doorbell_v1\nstudent", .516, "2.97M", GREEN)]
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    x = np.arange(len(rows))
    b = ax.bar(x, [r[1] for r in rows], color=[r[3] for r in rows], edgecolor=[DGREEN if r[3] == GREEN else "none" for r in rows], linewidth=1.4, width=0.66)
    for i, r in enumerate(rows):
        ax.text(i, r[1] + 0.012, f"{r[1]:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=DGREEN if r[3] == GREEN else INK)
        ax.text(i, 0.02, r[2], ha="center", va="bottom", fontsize=7.5, color="white" if r[3] in (SLATE, BROWN) else INK)
    ax.set_xticks(x, [r[0] for r in rows], fontsize=8); ax.set_ylim(0, 0.66); ax.set_ylabel("Doorbells found @ ≤1 false alarm/h")
    ax.axhline(.341, color=GREY, lw=0.8, ls=":"); ax.text(-0.45, .35, "baseline", fontsize=7, color=GREY, ha="left")
    ax.grid(axis="x", visible=False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=LIGHT, label="pre-trained, no training"), Patch(color=SLATE, label="single trained model"),
                       Patch(color=BROWN, label="ensemble (too big for robot)"), Patch(color=GREEN, label="deployed model")],
              ncol=4, fontsize=7.5, loc="upper left", bbox_to_anchor=(0, 1.13))
    save(fig, "progression")


# ---------------------------------------------------------------- 2 data sources
def data_sources():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.7), gridspec_kw=dict(width_ratios=[1, 1.1], wspace=0.75))
    ax = axs[0]
    pos = [("AudioSet (human strong labels)", 278, GREEN), ("FSD50K (human verified)", 139, GREEN), ("Freesound API harvest", 300, GREEN), ("Synthetic, 5 styles (bench)", 250, DGREEN)]
    y = np.arange(len(pos))[::-1]
    ax.barh(y, [p[1] for p in pos], color=[p[2] for p in pos], height=0.62)
    for yi, p in zip(y, pos):
        ax.text(p[1] + 6, yi, str(p[1]), va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(y, [p[0] for p in pos], fontsize=8); ax.set_xlim(0, 380); ax.set_title("Doorbell sounds (clips)"); ax.grid(axis="y", visible=False)
    ax = axs[1]
    neg = [("MUSAN speech", 60.4, SLATE), ("MUSAN music", 42.6, SLATE), ("DEMAND room noise", 22.7, SLATE), ("FSD50K everyday sounds", 99.0, SLATE),
           ("MUSAN + RIRS noise", 12.9, SLATE), ("Bell-like hard negatives", 20.8, BROWN), ("Room IRs (693 rooms)", 19.6, LIGHT)]
    y = np.arange(len(neg))[::-1]
    ax.barh(y, [n[1] for n in neg], color=[n[2] for n in neg], height=0.62)
    for yi, n in zip(y, neg):
        ax.text(n[1] + 1.5, yi, f"{n[1]:.0f} h", va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(y, [n[0] for n in neg], fontsize=8); ax.set_xlim(0, 125); ax.set_title("Background & negatives (hours)"); ax.grid(axis="y", visible=False)
    save(fig, "data_sources")


# ---------------------------------------------------------------- 3 gallery: every doorbell type we collected
def spectrograms():
    import soundfile as sf, torch, torchaudio
    from math import gcd
    from scipy.signal import resample_poly
    sys.path.insert(0, str(REPO / "src"))
    from doorbell.synth import synth_doorbell
    P = "data/raw/"
    clips = [("Chime / ding-dong", P + "freesound/flac/709948.flac", "86 clips"),
             ("Westminster chime", P + "freesound/flac/879803.flac", "chime family"),
             ("Electronic melody", P + "fsd50k/FSD50K.dev_audio/418867.wav", "46 clips"),
             ("Ringing electric bell", P + "fsd50k/FSD50K.dev_audio/70102.wav", "85 clips"),
             ("Buzzer", P + "fsd50k/FSD50K.dev_audio/407637.wav", "32 clips"),
             ("Mechanical hand bell", P + "fsd50k/FSD50K.dev_audio/123350.wav", "13 clips"),
             ("AudioSet, in the wild", P + "audioset/audio/bal_train/-9ek6eO0RtI.flac", "293 clips"),
             ("Synthetic (5 styles)", None, "generated")]
    mel = torchaudio.transforms.MelSpectrogram(16000, n_fft=1024, hop_length=160, n_mels=96, f_max=8000)
    fig, axs = plt.subplots(2, 4, figsize=(7.6, 4.3), gridspec_kw=dict(wspace=0.08, hspace=0.55))
    for k, (ax, (title, path, badge)) in enumerate(zip(axs.flat, clips)):
        if path is None:
            x = synth_doorbell("electronic", 3)[0]
        else:
            x, sr = sf.read(REPO / path, dtype="float32", always_2d=True); x = x.mean(1)
            if sr != 16000:
                g = gcd(sr, 16000); x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
        x = x[: int(5 * 16000)]
        m = 10 * torch.log10(mel(torch.from_numpy(np.ascontiguousarray(x))) + 1e-8).numpy()
        ax.imshow(m, origin="lower", aspect="auto", cmap=CMAP, vmin=m.max() - 75, vmax=m.max(), extent=[0, len(x) / 16000, 0, 8])
        ax.set_title(title, fontsize=8, loc="left", pad=3, color=DGREEN, fontweight="bold")
        ax.text(0.04, 0.95, badge, transform=ax.transAxes, fontsize=7.2, fontweight="bold", color=INK, va="top",
                bbox=dict(boxstyle="round,pad=0.25", fc=GREEN, ec="none"))
        ax.set_facecolor("#0b0f0b"); ax.set_xlim(0, len(x) / 16000); ax.tick_params(labelsize=6.8); ax.grid(False)
        ax.set_yticks([0, 4, 8] if k % 4 == 0 else [])
        ax.set_xlabel("s", fontsize=6.8, labelpad=1)
        for sp in ax.spines.values(): sp.set_visible(False)
        if k % 4 == 0: ax.set_ylabel("kHz", fontsize=7)
    save(fig, "spectrograms")


# ---------------------------------------------------------------- 4 stream timeline (real benchmark scores)
def timeline():
    T = D["timeline"]; s = np.array(T["scores"]); t = np.arange(1, len(s) + 1)
    fig, ax = plt.subplots(figsize=(7.4, 2.2))
    for a, b, role in T["distractors"]:
        ax.axvspan(a, b + 1, color=BROWN if role != "knock" else SLATE, alpha=0.28, lw=0)
    for a, b, q, snr in T["events"]:
        ax.axvspan(a - 1, b + 1, color=GREEN, alpha=0.45, lw=0)
        ax.text((a + b) / 2, 1.04, f"{'real' if q != 'synthetic' else 'synth'}\n{snr:+.0f} dB", ha="center", va="bottom", fontsize=6.5, color=DGREEN)
    ax.plot(t, s, color=INK, lw=0.9)
    thr = 0.3757746330408809
    ax.axhline(thr, color=DGREEN, ls="--", lw=0.9); ax.text(4, thr + 0.025, "balanced threshold", fontsize=7, color=DGREEN, ha="left")
    fired, last = [], -99
    for i in np.flatnonzero(s >= thr):
        if i >= last + 3: fired.append(i); last = i
    fired = np.array(fired)
    ax.scatter(t[fired], s[fired], s=46, marker="v", color=GREEN, edgecolor=INK, zorder=5, lw=0.7)
    for i in fired: ax.text(t[i] + 6, s[i], "detection", fontsize=6.5, color=DGREEN, va="center", fontweight="bold")
    ax.set_xlim(0, 600); ax.set_ylim(0, 1.22); ax.set_yticks([0, .5, 1]); ax.set_xlabel("time in a 10-minute test-stream chunk (s)"); ax.set_ylabel("model score")
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax.legend(handles=[Patch(color=GREEN, alpha=.45, label="doorbell event"), Patch(color=BROWN, alpha=.28, label="bell-like distractor"),
                       Patch(color=SLATE, alpha=.28, label="knock"), Line2D([], [], color=INK, lw=0.9, label="doorbell_v1 score (every 1 s)")],
              ncol=4, fontsize=7, loc="upper left", bbox_to_anchor=(0, 1.32))
    ax.grid(axis="x", visible=False)
    save(fig, "timeline")


# ---------------------------------------------------------------- 5 recall vs FA/h curves
def curves():
    fig, ax = plt.subplots(figsize=(3.7, 2.9))
    for m in MODELS:
        c = np.array(D[m]["curve"]); c = c[c[:, 0] > 0]
        ax.plot(c[:, 0], c[:, 1], color=MCOL[m] if m != "CNN14 zero-shot" else "#9AA39A", lw=2.2 if "student" in m else 1.4, label=MLAB[m], zorder=4 if "student" in m else 3)
    P = [("strict", .42, .470), ("balanced", .92, .516), ("sensitive", 1.71, .576), ("very_sensitive", 4.67, .641)]
    for n, f, r in P:
        ax.scatter(f, r, s=34, color=GREEN, edgecolor=INK, lw=0.8, zorder=6)
        ax.annotate(n, (f, r), xytext={"strict": (4, -12), "balanced": (5, -12), "sensitive": (5, -12), "very_sensitive": (-20, -14)}[n], textcoords="offset points", fontsize=7, color=DGREEN, fontweight="bold")
    ax.set_xscale("log"); ax.set_xlim(0.2, 12); ax.set_ylim(0.15, 0.85)
    ax.set_xticks([0.25, 0.5, 1, 2, 5, 10], ["0.25", "0.5", "1", "2", "5", "10"])
    ax.set_xlabel("false alarms per hour (log)"); ax.set_ylabel("doorbells found (test stream)")
    ax.legend(fontsize=6.6, loc="upper left")
    save(fig, "curves")


# ---------------------------------------------------------------- 6 recall by SNR
def by_snr():
    fig, ax = plt.subplots(figsize=(3.7, 2.9))
    labs = [b[0].replace("..", " to ") for b in D[MODELS[0]]["snr"]]
    x = np.arange(len(labs)); w = 0.2
    for i, m in enumerate(MODELS):
        v = [b[1] for b in D[m]["snr"]]
        ax.bar(x + (i - 1.5) * w, v, w, color=MCOL[m], edgecolor=DGREEN if "student" in m else "none", lw=1, label=MLAB[m])
    ax.set_xticks(x, labs, fontsize=7.5); ax.set_xlabel("signal-to-noise ratio of the doorbell (dB)"); ax.set_ylabel("doorbells found"); ax.set_ylim(0, 0.85)
    ax.grid(axis="x", visible=False); ax.legend(fontsize=6.6, loc="upper left", ncol=1)
    save(fig, "by_snr")


# ---------------------------------------------------------------- 7 subtype heatmap
def subtypes():
    st = [("chime_dingdong", "Chime / ding-dong"), ("electronic_melody", "Electronic melody"), ("audioset_strong", "AudioSet doorbells (mixed)"),
          ("mechanical_handbell", "Mechanical hand bell"), ("ringing_bell_electric", "Ringing electric bell"), ("buzzer", "Buzzer")]
    M = np.array([[D[m]["subtype"][k][0] for m in MODELS] for k, _ in st]) * 100
    n = [D[MODELS[0]]["subtype"][k][1] for k, _ in st]
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    cm = LinearSegmentedColormap.from_list("g", ["#f6faf6", "#c9f5cb", "#5fe066", "#0B8F15"])
    ax.imshow(M, cmap=cm, vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=8.5, fontweight="bold" if j == 3 else "normal", color="white" if M[i, j] > 70 else INK)
    ax.set_xticks(range(4), ["CNN14\nzero-shot", "BEATs\n+ MLP", "T4\nensemble", "doorbell_v1\n(ours)"], fontsize=7.5)
    ax.set_yticks(range(len(st)), [f"{l}  (n={k})" for (_, l), k in zip(st, n)], fontsize=7.8)
    ax.xaxis.tick_top(); ax.grid(False)
    for s in ax.spines.values(): s.set_visible(False)
    ax.add_patch(Rectangle((2.5, -0.5), 1, len(st), fill=False, ec=DGREEN, lw=1.6))
    save(fig, "subtypes")


# ---------------------------------------------------------------- 8 size vs recall
def size_vs_recall():
    pts = [("CNN14 zs", 81, .341, LIGHT), ("BEATs zs", 91, .438, LIGHT), ("BEATs + MLP", 91, .488, SLATE), ("fPaSST FT", 89, .392, SLATE),
           ("T3 ensemble", 180, .516, BROWN), ("T4 ensemble", 261, .544, BROWN), ("T5 ensemble", 261, .521, BROWN),
           ("student mn06", 1.10, .493, "#8fe894"), ("doorbell_v1 (mn10)", 2.97, .516, GREEN)]
    fig, ax = plt.subplots(figsize=(3.7, 2.8))
    ax.axvspan(0.5, 10, color="#DCFADD", alpha=0.7, lw=0); ax.text(0.6, 0.575, "fits robot budget\n(≤300 MB VRAM, CPU OK)", fontsize=6.8, color=DGREEN, va="top")
    for n, p, r, c in pts:
        star = "doorbell_v1" in n
        ax.scatter(p, r, s=150 if star else 40, marker="*" if star else "o", color=c, edgecolor=INK if star or c == LIGHT else "none", lw=0.7, zorder=4)
        off = {"T5 ensemble": (4, -9), "BEATs zs": (-46, 2), "fPaSST FT": (4, -8), "BEATs + MLP": (-58, 2), "CNN14 zs": (4, -3), "T3 ensemble": (-14, -13), "student mn06": (5, -11), "doorbell_v1 (mn10)": (7, 2)}.get(n, (5, 3))
        ax.annotate(n, (p, r), xytext=off, textcoords="offset points", fontsize=6.8, fontweight="bold" if star else "normal", color=DGREEN if star else INK)
    ax.set_xscale("log"); ax.set_xlim(0.5, 600); ax.set_ylim(0.3, 0.6)
    ax.set_xticks([1, 3, 10, 30, 100, 300], ["1M", "3M", "10M", "30M", "100M", "300M"])
    ax.set_xlabel("parameters (log)"); ax.set_ylabel("doorbells found @ ≤1 FA/h")
    save(fig, "size_vs_recall")


# ---------------------------------------------------------------- 9 window selection
def window():
    W = [2, 3, 4, 5, 6, 8, 10]; v = [.419, .436, .438, .433, .419, .384, .384]
    fig, ax = plt.subplots(figsize=(3.7, 2.4))
    ax.bar(range(len(W)), v, color=[GREEN if w == 4 else SLATE for w in W], width=0.62)
    for i, x in enumerate(v):
        ax.text(i, x + 0.004, f"{x:.3f}", ha="center", fontsize=7.5, fontweight="bold" if W[i] == 4 else "normal")
    ax.set_xticks(range(len(W)), [f"{w} s" for w in W]); ax.set_ylim(0.34, 0.46); ax.set_xlabel("audio context per decision"); ax.set_ylabel("val recall @ ≤1 FA/h")
    ax.grid(axis="x", visible=False)
    save(fig, "window")


# ---------------------------------------------------------------- 10 architecture flow
def architecture():
    fig, ax = plt.subplots(figsize=(7.6, 1.75)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 22)
    boxes = [("Mic audio", "16 kHz mono\nlast 4 s\n[1, 64000]", INK, "white"), ("Log-mel", "128 mel bins\n× 400 frames\n(10 ms)", "#2a332a", "white"),
             ("frame_mn10", "MobileNetV3 CNN\n2.97M params\n→ 960-d / 40 ms", DGREEN, "white"),
             ("2-class head", "Doorbell +\nDing-dong\n→ 1 logit / frame", "#5fe066", INK),
             ("Last second", "max of the\nlast 25 frames\n→ sigmoid", "#c9f5cb", INK), ("Decision", "score ≥ preset\nthreshold\n+ 3 s cooldown", GREEN, INK)]
    w, gap, x = 14.6, 2.3, 0.5
    for i, (t, sub, fc, tc) in enumerate(boxes):
        ax.add_patch(FancyBboxPatch((x, 2), w, 18, boxstyle="round,pad=0.2,rounding_size=1.4", fc=fc, ec="none"))
        ax.text(x + w / 2, 16.0, t, ha="center", va="center", fontsize=8.0, fontweight="bold", color=tc)
        ax.text(x + w / 2, 8.2, sub, ha="center", va="center", fontsize=6.3, color=tc, linespacing=1.25)
        if i < len(boxes) - 1:
            ax.annotate("", xy=(x + w + gap - 0.2, 11), xytext=(x + w + 0.2, 11), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
        x += w + gap
    save(fig, "architecture")


if __name__ == "__main__":
    for f in (progression, data_sources, spectrograms, timeline, curves, by_snr, subtypes, size_vs_recall, window, architecture):
        f(); print("ok", f.__name__)
