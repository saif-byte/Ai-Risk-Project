import pandas as pd

BASE = 14 * 24  # two-week baseline
COLS = ["pz", "seep", "ext", "inc", "pz_ratio", "seep_ratio"]
FEATS = [f"{c}_{k}" for c in COLS for k in ("d24", "dev")] + ["rain24", "level", "level_d24"]


def despike(s):
    # trailing median so it works live; one-hour glitches get replaced, slow drift passes through
    med = s.rolling(5, min_periods=1).median()
    return s.where((s - med).abs() < 10 * s.diff().abs().median(), med)


def add_features(df):
    out = []
    for _, g in df.groupby("run", sort=False):
        g = g.copy()
        for c in ("pz", "seep", "ext", "inc"):
            g[c] = despike(g[c])
        # pressure and seepage per metre of head, so a full reservoir alone doesn't look alarming
        head = g.level - 400
        g["pz_ratio"] = g.pz / head
        g["seep_ratio"] = g.seep / head
        for c in COLS:
            g[c + "_d24"] = g[c].diff(24)
            g[c + "_dev"] = g[c] - g[c].rolling(BASE, min_periods=24).mean()
        g["rain24"] = g.rain.rolling(24, min_periods=1).sum()
        g["level_d24"] = g.level.diff(24)
        out.append(g.iloc[24:])
    return pd.concat(out, ignore_index=True)
