"""SKUBA doorbell report -> PDF (team design: black band, SKUBA greens, IBM Plex Sans Thai)."""
import os
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, Flowable)
from reportlab.lib.utils import ImageReader

HERE = Path(__file__).resolve().parent
FIG = HERE / "fig"
OUT = HERE / "SKUBA_Doorbell_Detection_Report.pdf"
LOGO = str(HERE / "skuba_logo.png")

for name, f in (("Plex", "Regular"), ("Plex-SemiBold", "SemiBold"), ("Plex-Bold", "Bold")):
    pdfmetrics.registerFont(TTFont(name, os.path.join(os.environ.get("PLEX_FONT_DIR", "/usr/local/share/fonts/plex"), f"IBMPlexSansThai-{f}.ttf")))
pdfmetrics.registerFontFamily("Plex", normal="Plex", bold="Plex-Bold", italic="Plex", boldItalic="Plex-Bold")

GREEN, DGREEN, INK, GREY = colors.HexColor("#1EE826"), colors.HexColor("#0B8F15"), colors.HexColor("#111411"), colors.HexColor("#5B635B")
ROW, BORDER, HILITE, CALLOUT = colors.HexColor("#F4F6F4"), colors.HexColor("#E2E6E2"), colors.HexColor("#DCFADD"), colors.HexColor("#EEFDEE")
W, H = A4
M = 18 * mm
CW = W - 2 * M

body = ParagraphStyle("body", fontName="Plex", fontSize=9.6, leading=14, textColor=INK, spaceAfter=5)
small = ParagraphStyle("small", parent=body, fontSize=8, leading=11, textColor=GREY)
cap = ParagraphStyle("cap", parent=body, fontSize=8, leading=11, textColor=GREY, spaceBefore=2, spaceAfter=10)
sub = ParagraphStyle("sub", parent=body, fontName="Plex-SemiBold", fontSize=11.5, leading=15, textColor=DGREEN, spaceBefore=6, spaceAfter=5)
cell = ParagraphStyle("cell", parent=body, fontSize=8.2, leading=10.6, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Plex-Bold")
head = ParagraphStyle("head", parent=cell, fontName="Plex-SemiBold", textColor=colors.white)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=10, bulletIndent=0, spaceAfter=3)


class Section(Flowable):
    """Bold heading with the green bar on the left (as in the team reports)."""

    def __init__(self, text):
        super().__init__(); self.text = text

    def wrap(self, aw, ah):
        return aw, 30

    def draw(self):
        c = self.canv
        c.setFillColor(GREEN); c.rect(0, 4, 4.2 * mm, 20, stroke=0, fill=1)
        c.setFillColor(INK); c.setFont("Plex-Bold", 15); c.drawString(7.5 * mm, 9, self.text)


def section(t):
    return [Spacer(1, 4), Section(t), Spacer(1, 4)]


def img(name, width=CW):
    p = FIG / f"{name}.png"; iw, ih = ImageReader(str(p)).getSize()
    return Image(str(p), width=width, height=width * ih / iw)


def table(rows, widths, hilite=(), bold_first=False, align_right_from=None):
    data = [[Paragraph(str(x), head) for x in rows[0]]]
    for i, r in enumerate(rows[1:], 1):
        st = cellb if i in hilite else cell
        data.append([Paragraph(str(x), st) for x in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [("BACKGROUND", (0, 0), (-1, 0), INK), ("LINEBELOW", (0, 0), (-1, 0), 2, GREEN),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("LINEBELOW", (0, 1), (-1, -1), 0.4, BORDER)]
    for i in range(1, len(data)):
        if i in hilite:
            style += [("BACKGROUND", (0, i), (-1, i), HILITE), ("LINEBEFORE", (0, i), (0, i), 3, GREEN)]
        elif i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), ROW))
    t.setStyle(TableStyle(style))
    return t


def callout(html):
    t = Table([[Paragraph(html, ParagraphStyle("co", parent=body, spaceAfter=0))]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CALLOUT), ("LINEBEFORE", (0, 0), (0, -1), 3.5, GREEN),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


def side_by_side(a, b, wa=0.5):
    t = Table([[a, b]], colWidths=[CW * wa, CW * (1 - wa)])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    return t


# ---------------------------------------------------------------- page decorations
def footer(c, doc):
    c.setFont("Plex", 8); c.setFillColor(GREY)
    c.drawString(M, 11 * mm, "SKUBA · Kasetsart University · RoboCup@Home")
    c.drawRightString(W - M, 11 * mm, f"Page {doc.page}")


def first_page(c, doc):
    band = 82 * mm
    c.setFillColor(colors.black); c.rect(0, H - band, W, band, stroke=0, fill=1)
    c.setFillColor(GREEN); c.rect(0, H - band - 2.2 * mm, W, 2.2 * mm, stroke=0, fill=1)
    c.drawImage(LOGO, W - M - 46 * mm, H - band + 18 * mm, 46 * mm, 46 * mm, mask="auto")
    c.setFillColor(GREEN); c.setFont("Plex-SemiBold", 10.5); c.drawString(M, H - 22 * mm, "SKUBA · Kasetsart University · RoboCup@Home")
    c.setFillColor(colors.white); c.setFont("Plex-Bold", 21)
    c.setFont("Plex-Bold", 26); c.drawString(M, H - 40 * mm, "Doorbell Detection")
    c.setFillColor(colors.HexColor("#D9DFD9")); c.setFont("Plex", 10.5)
    c.drawString(M, H - 56 * mm, "Streaming sound event detection · 7 trials · 24 h frozen test stream")
    c.drawString(M, H - 62 * mm, "RoboCup@Home Receptionist · 15 December 2026")
    footer(c, doc)


def later_pages(c, doc):
    band = 15 * mm
    c.setFillColor(colors.black); c.rect(0, H - band, W, band, stroke=0, fill=1)
    c.setFillColor(GREEN); c.rect(0, H - band - 0.9 * mm, W, 0.9 * mm, stroke=0, fill=1)
    c.drawImage(LOGO, M, H - band + 2 * mm, 11 * mm, 11 * mm, mask="auto")
    c.setFillColor(colors.white); c.setFont("Plex-Bold", 10); c.drawString(M + 13 * mm, H - band + 5.6 * mm, "SKUBA")
    c.setFont("Plex", 9); c.setFillColor(colors.HexColor("#D9DFD9")); c.drawRightString(W - M, H - band + 5.6 * mm, "Doorbell Detection")
    footer(c, doc)


doc = BaseDocTemplate(str(OUT), pagesize=A4, title="Doorbell Detection — SKUBA", author="SKUBA",
                      subject="Doorbell sound detection for RoboCup@Home: data, benchmark, experiments, results")
doc.addPageTemplates([
    PageTemplate("first", [Frame(M, 18 * mm, CW, H - 18 * mm - 92 * mm, id="f1", leftPadding=0, rightPadding=0)], onPage=first_page),
    PageTemplate("later", [Frame(M, 18 * mm, CW, H - 18 * mm - 24 * mm, id="f2", leftPadding=0, rightPadding=0)], onPage=later_pages),
])

S = []
S += [NextPageTemplate("later")]
S += section("Executive Summary")
S.append(Paragraph(
    "We built a doorbell detector for the RoboCup@Home Receptionist task, and a hard benchmark to measure it: "
    "<b>24 hours</b> of noisy home and arena sound with <b>217 real doorbells</b> hidden inside. "
    "After 7 trials, the deployed model <b>doorbell_v1</b> finds <b>51.6%</b> of the doorbells at <b>0.92 false alarms per hour</b>. "
    "The best model overall, a 261M-parameter ensemble, finds 54.4%, and the CNN14 baseline finds 34.1%. "
    "doorbell_v1 is that ensemble distilled into <b>2.97M parameters</b> (88× smaller). "
    "It runs on the robot's CPU in about <b>15–20 ms</b> per second of audio, so it needs <b>no GPU memory</b>.", body))
S.append(Paragraph("Leaderboard", sub))
S.append(table([
    ["#", "Model", "Type", "Params", "Doorbells found [95% CI]", "False alarms / h", "CPU ms / 1 s"],
    ["1", "T4 ensemble (BEATs + fPaSST + CNN14)", "Ensemble", "261M", "54.4% [44–65]", "0.88", "489"],
    ["2", "T5 ensemble, curated labels", "Ensemble", "261M", "52.1% [42–62]", "0.50", "489"],
    ["3", "<b>doorbell_v1</b> (distilled frame_mn10)", "<b>Deployed</b>", "<b>2.97M</b>", "<b>51.6% [42–62]</b>", "<b>0.92</b>", "<b>14</b> (ONNX)"],
    ["4", "T3 ensemble (BEATs-MLP + fPaSST)", "Ensemble", "180M", "51.6% [42–62]", "1.54", "420"],
    ["5", "student frame_mn06", "Distilled", "1.10M", "49.3% [40–59]", "0.71", "37"],
    ["6", "BEATs + MLP head", "Trained head", "91M", "48.8% [39–59]", "1.38", "148"],
    ["7", "BEATs zero-shot", "Pre-trained", "91M", "43.8% [34–53]", "0.50", "148"],
    ["8", "fPaSST fine-tuned (frame-level)", "Fine-tuned", "89M", "39.2% [30–49]", "0.21", "271"],
    ["9", "PANNs CNN14 zero-shot (baseline)", "Pre-trained", "81M", "34.1% [26–43]", "0.92", "70"],
], [8 * mm, 58 * mm, 22 * mm, 16 * mm, 32 * mm, 22 * mm, CW - 158 * mm], hilite=(3,)))
S.append(Paragraph("Test stream, 24 h, 217 real doorbells. Thresholds are chosen on a separate 36 h validation stream; the test set is never used for tuning. "
                   "CI = bootstrap over doorbell sources. CPU time = one decision per second of audio, 4 threads.", cap))
S.append(callout("<b>Reading this:</b> the ensemble is the most accurate, but it is 88× bigger and about 35× slower on a CPU. Distillation keeps 95% of its accuracy, "
                 "and the confidence intervals overlap almost completely, in a model small enough to run next to the speech models on the robot's RTX 3050 laptop."))
S.append(PageBreak())

# ---------------------------------------------------------------- 1 data
S += section("1. Where the Data Comes From")
S.append(img("data_sources"))
S.append(Paragraph("Figure 1. All public, human-labelled data. Synthetic doorbells come from 5 sound styles; one style (<i>electronic</i>) is held out for testing only.", cap))
S.append(Paragraph("Every Doorbell Type We Collected", sub))
S.append(img("spectrograms"))
S.append(Paragraph("Figure 2. One real recording of each doorbell type (mel spectrogram, up to 5 s). Badges = how many human-checked clips of that type we have "
                   "from FSD50K and Freesound, sorted by their metadata. AudioSet clips come from real home videos and are not sorted by type. "
                   "Synthetic doorbells come from 5 generated styles (ding-dong, Westminster, electronic, buzzer, intercom).", cap))
S.append(PageBreak())
S.append(table([
    ["Source", "What we used", "Role"],
    ["AudioSet + AudioSet Strong", "Doorbell / Ding-dong clips, cropped to the human-labelled time span; 32 bell-like classes", "Doorbells, hard negatives"],
    ["FSD50K", "Human-verified Doorbell clips; 47k everyday sounds", "Doorbells, negatives"],
    ["Freesound API (our harvest)", "300 doorbells + 1,500 hard negatives (phones, alarms, music boxes, bells)", "Training only"],
    ["MUSAN · DEMAND · ESC-50", "Speech, music, household and room noise", "Backgrounds"],
    ["RIRS_NOISES", "Real and simulated room impulse responses (693 rooms)", "Reverb"],
], [48 * mm, 92 * mm, CW - 140 * mm]))
S.append(Spacer(1, 6))

# ---------------------------------------------------------------- 2 benchmark
S += section("2. The Benchmark: SKUBA-DB-Bench v2")
S.append(Paragraph("A model only counts as good if it finds doorbells in a long, realistic stream <b>without</b> raising false alarms. "
                   "Everything in the test set is kept apart from training: splits are made by source (uploader, YouTube video, synthetic style, noise file, room), "
                   "near-duplicates are removed by audio fingerprint, and the test set is used only for the final report.", body))
S.append(table([
    ["Item", "Validation", "Test (frozen)"],
    ["Continuous stream", "36 h", "24 h"],
    ["Doorbell events (real / all)", "131 / 784", "248 / 518 (217 real after label curation)"],
    ["Background scenes", "speech, babble, music, household, quiet, crowd + music, bell-heavy music", "same kinds, different files; 47% of time is music"],
    ["Distractors", "bell-like sounds and knocks about once per minute", "1,431 distractors (80 knocks)"],
    ["Doorbell SNR", "−5 to +20 dB", "−5 to +20 dB"],
    ["Doorbell condition", "plain 40% · reverb 25% · cheap mic 15% · loudspeaker 20%", "same mix"],
    ["Clip set (diagnostic)", "3,925 clips, 9 conditions", "8,334 clips, 9 conditions"],
], [42 * mm, 62 * mm, CW - 104 * mm]))
S.append(Spacer(1, 6))
S.append(Paragraph("Headline metric: <b>doorbells found at ≤ 1 false alarm per hour</b>. A detection counts if it falls inside the ring (or ≤ 1 s after it). "
                   "Threshold and smoothing are picked on validation, then applied once to test.", body))
S.append(img("timeline"))
S.append(Paragraph("Figure 3. Ten real minutes of the test stream with doorbell_v1's score. It finds the +19 dB and one of the +5 dB doorbells, misses a quiet +5 dB one, "
                   "and ignores every bell-like distractor. The synthetic event uses the held-out style.", cap))
S.append(PageBreak())

# ---------------------------------------------------------------- 3 experiments
S += section("3. Experiments")
S.append(img("progression"))
S.append(Paragraph("Figure 4. Doorbells found at ≤ 1 false alarm / h on the test stream for the key model of each step (parameters in the bars).", cap))
S.append(table([
    ["Trial", "What we tried", "Best result", "Outcome"],
    ["T1", "Pre-trained taggers (YAMNet, CNN14, EfficientAT, BEATs) + small heads", "—", "Validation did not predict test → rebuilt benchmark (v2)"],
    ["T2", "BEATs embeddings + MLP head, grouped cross-validation", "48.8%", "+14.7 pp over baseline"],
    ["T3", "Research: frame-level SED models (fPaSST, ATST-F, M2D), fine-tuning, ensembles", "51.6%", "Fine-tuning alone lost; ensembles won"],
    ["T4", "Mine false alarms from 48 h of non-doorbell audio, retrain, 3-model ensemble", "<b>54.4%</b>", "Best accuracy (teacher)"],
    ["T5", "Fix noisy labels from Freesound metadata; doorbell sub-types", "52.1%", "No gain; showed buzzer / bell gaps"],
    ["T6", "Distil the T4 ensemble into frame_mn10 / frame_mn06", "<b>51.6%</b> @ 2.97M", "95% of teacher, 88× smaller"],
    ["T7", "ONNX export, presets, field-calibration tool", "—", "Released as doorbell_v1"],
], [12 * mm, 78 * mm, 26 * mm, CW - 116 * mm], hilite=(6,)))
S.append(Spacer(1, 8))
S.append(callout("<b>Cut-off:</b> from T4 on, gains were within the confidence intervals. "
                 "The remaining errors come from missing data (buzzers, ringing bells), not from the model. More trials were stopped in favour of a deployable model."))
S.append(PageBreak())

# ---------------------------------------------------------------- 4 results
S += section("4. Results")
S.append(side_by_side(img("curves", CW * 0.5 - 4), img("by_snr", CW * 0.5 - 4)))
S.append(Paragraph("Figure 5. Left: doorbells found vs false alarms per hour on the test stream (dots = the four deployed presets). doorbell_v1 follows the teacher's curve. "
                   "Right: by doorbell loudness. Everything improves with SNR; the gap to the baseline is largest for quiet doorbells.", cap))
S.append(Paragraph("By recording condition", sub))
S.append(table([
    ["Model", "Plain (n=79)", "Reverb (n=60)", "Cheap mic (n=27)", "Loudspeaker (n=51)", "All (n=217)"],
    ["CNN14 zero-shot", "38%", "28%", "44%", "29%", "34.1%"],
    ["BEATs + MLP", "53%", "58%", "48%", "31%", "48.8%"],
    ["T4 ensemble (teacher)", "57%", "58%", "56%", "45%", "54.4%"],
    ["<b>doorbell_v1</b>", "<b>56%</b>", "<b>55%</b>", "<b>59%</b>", "<b>37%</b>", "<b>51.6%</b>"],
], [48 * mm] + [(CW - 48 * mm) / 5] * 5, hilite=(4,)))
S.append(Paragraph("A doorbell played through a loudspeaker (band-limited, resonant, clipped) is the hardest condition for every model.", cap))
S.append(Paragraph("By doorbell type", sub))
S.append(side_by_side(img("subtypes", CW * 0.6 - 4), Paragraph(
    "Chimes and electronic melodies are found most often. <b>Buzzers are never found</b> by any model, and ringing electric bells only about 1 in 4 times. "
    "The teacher has the same gaps, so distillation cannot fix them: they need more real recordings.", body), 0.6))
S.append(Paragraph("Figure 6. Doorbells found (%) per type, test stream.", cap))
S.append(PageBreak())

# ---------------------------------------------------------------- 5 model
S += section("5. The Deployed Model")
S.append(img("architecture"))
S.append(Paragraph("Figure 7. doorbell_v1 makes one decision per second from the last 4 s of audio. The CNN keeps the time axis (one feature every 40 ms), so it can say <i>when</i> in the window the bell rang.", cap))
S.append(side_by_side(img("size_vs_recall", CW * 0.5 - 4), img("window", CW * 0.5 - 4)))
S.append(Paragraph("Figure 8. Left: accuracy vs model size; only the distilled students fit the robot budget. Right: choosing how much audio context the student sees "
                   "(validation only). 4 s is best; a longer context adds false alarms from distant music.", cap))
S.append(table([
    ["Training detail", "Setting"],
    ["Start point", "frame_mn10 pre-trained on AudioSet-Strong (PretrainedSED, MIT licence)"],
    ["Teacher", "T4 ensemble: 0.6 BEATs-MLP + 0.2 fine-tuned fPaSST + 0.2 CNN14"],
    ["Training data", "110k mixed windows + 18k mined false-alarm windows + 11k student-mined windows (train split only)"],
    ["Loss", "0.2 × label BCE (40 ms frames) + 1.0 × match-the-teacher (soft BCE + Huber) + 0.02 × keep other AudioSet classes"],
    ["Selection", "Checkpoint (step 8k) and window (4 s) chosen on validation"],
], [36 * mm, CW - 36 * mm]))
S.append(PageBreak())

# ---------------------------------------------------------------- 6 deployment
S += section("6. Operating Points and Speed")
S.append(Paragraph("Presets", sub))
S.append(table([
    ["Preset", "Threshold", "Doorbells found [95% CI]", "False alarms / h", "Found at SNR ≥ 5 dB"],
    ["strict", "0.470", "47.0% [37–57]", "0.42", "52%"],
    ["<b>balanced</b> (default)", "<b>0.376</b>", "<b>51.6% [42–62]</b>", "<b>0.92</b>", "<b>56%</b>"],
    ["sensitive", "0.288", "57.6% [47–68]", "1.71", "60%"],
    ["very_sensitive", "0.183", "64.1% [54–73]", "4.67", "65%"],
], [40 * mm, 24 * mm, 44 * mm, 32 * mm, CW - 140 * mm], hilite=(2,)))
S.append(Paragraph("The robot listens for a doorbell for a few minutes per task, so a few false alarms per hour can be worth more doorbells found. "
                   "Presets can be switched at run time.", cap))
S.append(Paragraph("Speed and memory", sub))
S.append(table([
    ["Where", "ms per 1 s of audio", "Memory", "Status"],
    ["CPU, 2 threads, onnxruntime 1.19.2 (default)", "~21", "0 MB VRAM, ~21 MB model", "measured (shared dev box)"],
    ["CPU, 4 threads", "14.3", "0 MB VRAM", "measured"],
    ["V100, onnxruntime CUDA", "3.8 (2.65 with CUDA graph)", "~366 MB process (mostly CUDA context)", "measured"],
    ["RTX 3050 laptop", "~8–15", "—", "estimate, not measured"],
], [62 * mm, 36 * mm, 50 * mm, CW - 148 * mm], hilite=(1,)))
S.append(Paragraph("Limits and Next Steps", sub))
for t in ["<b>Buzzers and ringing bells:</b> record the team's own buzzers and wireless doorbells and fine-tune briefly. This is the biggest gain left.",
          "<b>Venue calibration:</b> record 10–30 min of the arena (and its doorbell) through the robot's mic and pick the threshold with calibrate.py.",
          "<b>Loudspeaker doorbells</b> and loud bell-like music remain the hardest cases.",
          "<b>Not yet measured:</b> latency on the robot's RTX 3050 laptop GPU.",
          "<b>Knocking</b> is treated as not-a-doorbell. Detecting it needs a separate class if the team wants it."]:
    S.append(Paragraph(t, bullet, bulletText="•"))

doc.build(S)
print(OUT)
