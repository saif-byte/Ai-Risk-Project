import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import IsolationForest, RandomForestClassifier

from features import FEATS

HOLD = 6  # hours a score has to stay high before a level is raised; single spikes shouldn't page anyone
RF_CUT = (0.4, 0.7)  # yellow, red on RF probability
NAMES = ["Green", "Yellow", "Red"]


def train(df):
    normal = df[df.label == 0]
    iso = IsolationForest(n_estimators=200, random_state=0).fit(normal[FEATS])
    s = -iso.score_samples(normal[FEATS])
    rf = RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_leaf=20,
                                class_weight="balanced", n_jobs=-1, random_state=0).fit(df[FEATS], df.label)
    lim = normal[["pz", "seep", "ext", "inc"]].max()
    return {"rf": rf, "iso": iso, "iso_cut": tuple(np.quantile(s, [0.99, 0.999])), "limits": lim}


def levels(df, score, cut, hold=HOLD):
    s = pd.Series(np.asarray(score), index=df.index)
    lvl = 0
    for c in cut:
        lvl = lvl + s.ge(c).groupby(df.run).transform(lambda x: x.rolling(hold, min_periods=hold).min()).fillna(0)
    return lvl.astype(int).values


def score(df, m):
    res = pd.DataFrame(index=df.index)
    res["rf_p"] = m["rf"].predict_proba(df[FEATS])[:, 1]
    res["iso_s"] = -m["iso"].score_samples(df[FEATS])
    res["rf_lvl"] = levels(df, res.rf_p, RF_CUT)
    res["iso_lvl"] = levels(df, res.iso_s, m["iso_cut"])
    # old-school fixed limits: yellow at 90%, red at the highest value seen in normal operation
    ratio = (df[m["limits"].index] / m["limits"]).max(axis=1)
    res["fix_lvl"] = levels(df, ratio, (0.9, 1.0), hold=1)
    return res


def shap_vals(rf, X):
    sv = shap.TreeExplainer(rf).shap_values(X)
    # older shap gives a list per class, newer an (n, f, 2) array
    return sv[1] if isinstance(sv, list) else sv[..., 1]


def reasons(sv_row, x_row, k=3):
    top = np.argsort(-np.abs(sv_row))[:k]
    return [f"{FEATS[i]} = {x_row[i]:.2f} ({'+' if sv_row[i] > 0 else '-'}{abs(sv_row[i]):.2f})" for i in top]
