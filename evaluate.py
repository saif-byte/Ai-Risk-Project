"""Train both models on simulated runs, score held-out runs, write metrics and figures."""
import json
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data.sim import make_dataset
from features import FEATS, add_features
from model import score, shap_vals, train

OUT = Path("results")


def step_metrics(y, lvl, at):
    a = lvl >= at
    tp, fp = (a & (y == 1)).sum(), (a & (y == 0)).sum()
    return {"precision": tp / max(tp + fp, 1), "recall": tp / max((y == 1).sum(), 1), "far": fp / max((y == 0).sum(), 1)}


def event_metrics(df, lvl, at=2):
    leads, false_eps = [], 0
    for rid, g in df.assign(lvl=lvl).groupby("run"):
        red = g.lvl.ge(at)
        starts = g[red & ~red.shift(fill_value=False)]
        false_eps += (starts.label == 0).sum()
        if g.fail.iat[0]:
            hit = g[red & (g.label == 1)]
            leads.append((g.tf.iat[0] - hit.t.iat[0]) / 24 if len(hit) else None)
    got = [x for x in leads if x is not None]
    normal_days = (df.label == 0).sum() / 24
    return {
        "detected": f"{len(got)}/{len(leads)}",
        "lead_days_median": float(np.median(got)) if got else None,
        "lead_days_min": float(min(got)) if got else None,
        "false_alarms_per_30d": false_eps / normal_days * 30,
        "leads": leads,
    }


def main():
    for d in (OUT, Path("models")):
        d.mkdir(exist_ok=True)
    raw = make_dataset(n_unseen=10)
    raw.to_csv("data/sensors.csv", index=False)
    df = add_features(raw)

    runs = raw.groupby("run").fail.first()  # unseen-mode runs (fail == 2) are kept out of training
    rng = np.random.default_rng(1)
    test_runs = np.concatenate([rng.choice(runs[runs == f].index, 10, replace=False) for f in (0, 1)])
    te = df.run.isin(test_runs)
    unseen = df.fail.eq(2)
    tr_df, te_df = df[~te & ~unseen], df[te].reset_index(drop=True)
    un_df = df[unseen].reset_index(drop=True)

    m = train(tr_df)
    demo = sorted(test_runs.tolist() + runs[runs == 2].index.tolist())
    joblib.dump({**m, "test_runs": demo}, "models/bundle.joblib")
    res = score(te_df, m)
    un_res = score(un_df, m)

    report = {"n_runs": int(raw.run.nunique()), "test_runs": len(test_runs),
              "train_rows": len(tr_df), "test_rows": len(te_df), "pos_share_test": float(te_df.label.mean())}
    for name in ("rf", "iso", "fix"):
        lvl = res[f"{name}_lvl"].values
        report[name] = {"red": step_metrics(te_df.label.values, lvl, 2),
                        "yellow_or_red": step_metrics(te_df.label.values, lvl, 1),
                        "event_red": event_metrics(te_df, lvl),
                        "event_yellow": event_metrics(te_df, lvl, 1),
                        "unseen_red": event_metrics(un_df, un_res[f"{name}_lvl"].values),
                        "unseen_yellow": event_metrics(un_df, un_res[f"{name}_lvl"].values, 1)}
    (OUT / "metrics.json").write_text(json.dumps(report, indent=2, default=float))
    print((OUT / "metrics.json").read_text())

    figs(te_df, res, m, report)


def figs(te, res, m, rep):
    plt.rcParams.update({"font.size": 8, "figure.dpi": 200})

    # 1: one failure run with the RF warning level underneath
    rid = te[te.fail == 1].groupby("run").size().idxmax()
    g, r = te[te.run == rid], res[te.run == rid]
    d = g.t / 24
    fig, ax = plt.subplots(4, 1, figsize=(3.5, 4.2), sharex=True)
    for a, (c, lab, col) in zip(ax, (("pz", "pz (kPa)", "tab:blue"), ("seep", "seep (L/min)", "tab:green"),
                                     ("ext", "ext (mm)", "tab:purple"))):
        a.plot(d, g[c], lw=0.6, c=col)
        a.set_ylabel(lab)
    ax[3].plot(d, r.rf_p, lw=0.6, c="k")
    for lv, col in ((1, "gold"), (2, "red")):
        ax[3].fill_between(d, 0, 1, where=r.rf_lvl == lv, color=col, alpha=0.4, lw=0)
    ax[3].set_ylabel("RF prob.")
    ax[3].set_xlabel("day")
    t0 = g[g.label == 1].t.min() / 24
    for a in ax:
        a.axvline(t0, ls="--", c="gray", lw=0.7)
    fig.tight_layout()
    fig.savefig(OUT / "fig_run.png")

    # 2: global SHAP importance on a sample of test rows
    X = te[FEATS].sample(3000, random_state=0)
    sv = shap_vals(m["rf"], X)
    imp = pd.Series(np.abs(sv).mean(0), index=FEATS).sort_values().tail(10)
    fig, ax = plt.subplots(figsize=(3.5, 2.4))
    imp.plot.barh(ax=ax, color="tab:blue")
    ax.set_xlabel("mean |SHAP| (failure class)")
    fig.tight_layout()
    fig.savefig(OUT / "fig_shap.png")
    imp.sort_values(ascending=False).to_csv(OUT / "shap_top10.csv")

    # 3: lead time of the first Red per failure run, missed ones drawn at 0
    fig, ax = plt.subplots(figsize=(3.5, 2.1))
    labels = {"rf": "Random Forest", "iso": "Isolation Forest", "fix": "Fixed limits"}
    for i, k in enumerate(labels):
        for j, (key, mk) in enumerate((("event_red", "o"), ("unseen_red", "^"))):
            v = [x if x is not None else 0 for x in rep[k][key]["leads"]]
            ax.scatter(i + (j - 0.5) * 0.3 + np.linspace(-0.08, 0.08, len(v)), v, s=7, marker=mk,
                       c="tab:blue" if j == 0 else "tab:orange", label=("slow failure", "unseen slide")[j] if i == 0 else None)
    ax.set_xticks(range(3), labels.values())
    ax.set_ylabel("Red lead time (days)")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "fig_lead.png")


if __name__ == "__main__":
    main()
