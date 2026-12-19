"""Simulated dam sensor data.

Hourly readings for a set of runs (one run = one monitored section over ~4 months).
Some runs end in a failure that is preceded by a slow drift in pressure, seepage
and movement. Normal runs get the usual nuisances: storms, a drifting gauge,
glitches and stuck sensors, so the models can't just flag anything that moves.
"""
import sys

import numpy as np
import pandas as pd
from scipy.signal import lfilter

SENSORS = ["pz", "seep", "ext", "inc"]  # piezometer kPa, seepage L/min, extensometer mm, inclinometer mm


def lag(x, tau):
    # first-order lag: rain and level changes reach pore pressure slowly
    a = 1 / tau
    return lfilter([a], [1, a - 1], x)


def storms(n, rng):
    r = np.zeros(n)
    for t0 in np.flatnonzero(rng.random(n) < rng.uniform(0.05, 0.15) / 24):
        r[t0:t0 + rng.integers(6, 48)] += rng.exponential(3)
    return r


def make_run(rid, fail, days=120, seed=0):
    rng = np.random.default_rng(seed)
    n = days * 24
    t = np.arange(n)

    level = 440 + 15 * np.sin(2 * np.pi * (t / 24 + rng.uniform(0, 365)) / 365)
    level += lag(rng.normal(0, 0.1, n).cumsum(), 100)
    rain = storms(n, rng)
    wet = lag(rain, 48)

    x = {
        "pz": 6 * (level - 400) + 6 * wet + rng.normal(0, 3, n),
        "seep": 15 + 0.9 * (level - 425) + 2 * wet + rng.normal(0, 1.5, n),
        "ext": 0.002 * t + 0.03 * (level - 440) + rng.normal(0, 0.05, n),
        "inc": 0.001 * t + 0.02 * (level - 440) + rng.normal(0, 0.05, n),
    }
    label = np.zeros(n, int)
    tf = n

    if fail:
        tf = int(rng.integers(60, 115)) * 24
        if fail == 1:  # slow internal erosion: pressure and seepage lead
            t0 = tf - int(rng.integers(10, 25)) * 24
            w = rng.uniform(0.3, 1.4, 4)  # not every failure shows on every sensor equally
        else:  # held-out mode the RF never sees: quick, movement-led slide
            t0 = tf - int(rng.integers(3, 7)) * 24
            w = np.r_[rng.uniform(0, 0.2, 2), rng.uniform(1, 2, 2)]
        s = np.clip((t - t0) / (tf - t0), 0, 1)
        x["pz"] += w[0] * 45 * s**2
        x["seep"] += w[1] * 30 * s**2
        x["ext"] += w[2] * 6 * s**3
        x["inc"] += w[3] * 5 * s**3
        label[t0:] = 1
    elif rng.random() < 0.3:
        # a gauge drifting on its own: looks like trouble, isn't
        k = SENSORS[rng.integers(2)]
        st = int(rng.integers(0, n - 600))
        x[k] += np.clip((t - st) / 360, 0, 1) * (30 if k == "pz" else 15)

    for k in SENSORS:
        if rng.random() < 0.5:
            idx = rng.integers(0, n, 3)
            x[k][idx] += rng.normal(0, 8, 3) * x[k].std()
        if rng.random() < 0.2:
            st = int(rng.integers(0, n - 72))
            x[k][st:st + rng.integers(24, 72)] = x[k][st]

    df = pd.DataFrame({"run": rid, "t": t, "level": level, "rain": rain, **x, "label": label})
    df["fail"] = int(fail)  # 0 normal, 1 slow failure, 2 unseen fast slide
    df["tf"] = tf if fail else -1
    return df.iloc[:tf].reset_index(drop=True)


def make_dataset(n_runs=60, frac_fail=0.5, n_unseen=0, seed=7):
    fails = [1] * int(n_runs * frac_fail) + [0] * (n_runs - int(n_runs * frac_fail)) + [2] * n_unseen
    return pd.concat([make_run(i, f, seed=seed * 1000 + i) for i, f in enumerate(fails)], ignore_index=True)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "data/sensors.csv"
    df = make_dataset()
    df.round(4).to_csv(out, index=False)
    print(f"{len(df)} rows, {df.run.nunique()} runs -> {out}")
