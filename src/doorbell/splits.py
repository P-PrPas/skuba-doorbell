"""Split assignment by source group (never by clip). See data/splits/SPLITS.md."""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPORA = ["fsd50k", "audioset", "esc50", "demand", "musan", "rirs_noises"]
SEED = 20240611
DEMAND_TEST = ["DLIVING", "OMEETING", "PCAFETER", "STRAFFIC"]  # domestic / office / public / traffic
DEMAND_VAL = ["DKITCHEN", "OHALLWAY", "PSTATION"]
POSITIVE = ["doorbell"]
NEGATIVE = ["hard_negative", "knock", "general_negative"]


def load_inventory():
    df = pd.concat([pd.read_csv(ROOT / "data/inventory" / f"{c}.csv") for c in CORPORA], ignore_index=True)
    df["row_id"] = np.arange(len(df))
    df["split"] = ""
    df["drop_reason"] = ""
    return df


def _rand_split(keys, rng, fr=(0.7, 0.1, 0.2)):
    keys = sorted(keys)
    rng.shuffle(keys)
    n = len(keys)
    nv, nt = int(round(fr[1] * n)), int(round(fr[2] * n))
    out = {k: "test" for k in keys[:nt]}
    out.update({k: "val" for k in keys[nt:nt + nv]})
    out.update({k: "train" for k in keys[nt + nv:]})
    return out


def _resolve_crossing(df, mask, rng, p_val):
    """Enforce group disjointness among rows in mask.
    - group touching test: non-test rows dropped ('group_in_test').
    - group split between train and val: whole group moved to val with prob p_val else train."""
    sub = df[mask & (df.split != "")]
    gs = sub.groupby("source_group").split.agg(lambda s: set(s))
    n_cross = 0
    for g, sp in gs.items():
        if len(sp) < 2:
            continue
        n_cross += 1
        idx = sub.index[sub.source_group == g]
        if "test" in sp:
            nt = idx[df.loc[idx, "split"] != "test"]
            df.loc[nt, "split"] = "drop"
            df.loc[nt, "drop_reason"] = "group_in_test"
        else:
            tgt = "val" if rng.random() < p_val else "train"
            df.loc[idx, "split"] = tgt
    return n_cross


def assign(df, seed=SEED):
    rng = np.random.default_rng(seed)
    m_pos = df.role.isin(POSITIVE)
    m_neg = df.role.isin(NEGATIVE)
    smap = {"eval": "test", "dev_val": "val", "dev_train": "train"}

    # --- FSD50K (pos and neg): official split, then group-disjointness fix
    f = df.corpus == "fsd50k"
    df.loc[f, "split"] = df.loc[f, "original_split"].map(smap)
    # --- AudioSet
    a = df.corpus == "audioset"
    df.loc[a & (df.original_split == "eval"), "split"] = "test"
    df.loc[a & (df.original_split == "unbal_train"), "split"] = "train"
    for roles, frac in ((POSITIVE, 0.30), (NEGATIVE, 0.50)):
        b = a & (df.original_split == "bal_train") & df.role.isin(roles)
        gs = sorted(df.loc[b, "source_group"].unique())
        rng.shuffle(gs)
        val_g = set(gs[: int(round(frac * len(gs)))])
        df.loc[b, "split"] = np.where(df.loc[b, "source_group"].isin(val_g), "val", "train")
    # --- ESC-50: fold5 test, fold4 val
    e = df.corpus == "esc50"
    df.loc[e, "split"] = df.loc[e, "original_split"].map({"fold5": "test", "fold4": "val"}).fillna("train")

    stats = {}
    for name, m in (("positives", m_pos), ("negatives", m_neg)):
        # p_val ~ share of val in FSD dev so val size stays about the same
        stats[name + "_crossing_groups"] = _resolve_crossing(df, m & df.corpus.isin(["fsd50k", "esc50"]), rng, p_val=0.10)

    # --- backgrounds
    d = df.corpus == "demand"
    env = df.loc[d, "labels"]
    df.loc[d, "split"] = np.where(env.isin(DEMAND_TEST), "test", np.where(env.isin(DEMAND_VAL), "val", "train"))
    mu = df.corpus == "musan"
    for lab, g in df[mu].groupby("labels"):  # stratify by MUSAN sub-corpus
        mp = _rand_split(list(g.source_group), rng)
        df.loc[g.index, "split"] = g.source_group.map(mp)
    r = df.corpus == "rirs_noises"
    # point-source noises are byte-identical copies of MUSAN noise/free-sound -> drop (avoid duplicates)
    ps = r & df.labels.str.startswith("pointsource")
    df.loc[ps, "split"] = "drop"
    df.loc[ps, "drop_reason"] = "dup_of_musan_free_sound"
    rest = r & ~ps
    rooms = sorted(df.loc[rest, "source_group"].unique())
    real_rooms = [g for g in rooms if not g.startswith("rirroom/small-") and not g.startswith("rirroom/medium-") and not g.startswith("rirroom/large-")]
    sim_rooms = [g for g in rooms if g not in set(real_rooms)]
    mp = _rand_split(real_rooms, rng)
    mp.update(_rand_split(sim_rooms, rng))
    df.loc[rest, "split"] = df.loc[rest, "source_group"].map(mp)  # isotropic noise follows its room's split
    assert (df.split != "").all()
    return stats


def drop_ids(df, ids, reason):
    m = df.row_id.isin(ids) & (df.split != "drop")
    df.loc[m, "split"] = "drop"
    df.loc[m, "drop_reason"] = reason
    return int(m.sum())


def summary_table(df):
    d = df[df.split != "drop"]
    t = d.groupby(["role", "split"]).agg(clips=("row_id", "size"), minutes=("duration_s", lambda s: round(s.sum() / 60, 1)),
                                         groups=("source_group", "nunique")).reset_index()
    return t.pivot(index="role", columns="split", values=["clips", "minutes", "groups"]).fillna(0)
