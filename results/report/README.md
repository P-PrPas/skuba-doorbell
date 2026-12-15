# Report

[`SKUBA_Doorbell_Detection_Report.pdf`](SKUBA_Doorbell_Detection_Report.pdf) is the 7-page experiment report, in the SKUBA report design. It covers the data sources, the benchmark, the trials, the results and the deployed model.

To rebuild it from the saved scores (no inference):

```bash
DOORBELL_BENCH=v2 python results/report/compute_data.py   # -> data.json
python results/report/figures.py                          # -> fig/*.png (needs the doorbell clips under data/raw/)
uv run --with reportlab --with pillow python results/report/build_pdf.py
```

The scripts need the IBM Plex Sans Thai fonts. Set `PLEX_FONT_DIR` to the directory that holds them.
