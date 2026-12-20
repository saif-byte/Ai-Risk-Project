"""Streamlit dashboard: sensor graphs, AI-suggested warnings with SHAP reasons,
and a human decision step that writes to an audit log.

Run: streamlit run app.py   (after python evaluate.py has built models/bundle.joblib)
"""
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from features import FEATS, add_features
from model import NAMES, reasons, score, shap_vals

LOG = Path("audit_log.csv")
ROLES = ["Dam safety engineer (WAPDA)", "Resident engineer (consultant)", "Site manager (contractor)"]

st.set_page_config("Dam early warning", layout="wide")


@st.cache_resource
def load():
    m = joblib.load("models/bundle.joblib")
    raw = pd.read_csv("data/sensors.csv")
    return m, raw[raw.run.isin(m["test_runs"])]


@st.cache_data
def scored(rid):
    g = add_features(raw[raw.run == rid]).reset_index(drop=True)
    return pd.concat([g, score(g, m)], axis=1)


def episodes(g):
    on = g.rf_lvl > 0
    ep = (on != on.shift()).cumsum()[on]
    return [g.loc[idx] for _, idx in ep.groupby(ep).groups.items()]


m, raw = load()
st.title("Dam safety early warning (prototype, simulated data)")
st.caption("The AI only suggests a level. A named person confirms or rejects it. "
           "Nothing here stops work, evacuates people or releases water.")

rid = st.sidebar.selectbox("Monitored section (run)", m["test_runs"])
last = int(raw[raw.run == rid].t.max() // 24)
upto = st.sidebar.slider("Replay up to day", 2, last, last)
g = scored(rid)
g = g[g.t <= upto * 24]
now = g.iloc[-1]

c1, c2, c3 = st.columns(3)
c1.metric("AI suggestion now", NAMES[int(now.rf_lvl)])
c2.metric("RF failure probability", f"{now.rf_p:.2f}")
c3.metric("Isolation Forest level", NAMES[int(now.iso_lvl)])

day = g.t / 24
st.subheader("Sensors")
st.line_chart(g.assign(day=day).set_index("day")[["pz", "seep"]], height=220)
st.line_chart(g.assign(day=day).set_index("day")[["ext", "inc"]], height=180)
st.subheader("AI score")
st.line_chart(g.assign(day=day).set_index("day")[["rf_p"]], height=150)

st.subheader("Warnings")
eps = episodes(g)
if not eps:
    st.success("No warnings in this window.")
log = pd.read_csv(LOG) if LOG.exists() else pd.DataFrame()

for e in reversed(eps[-5:]):
    lvl = int(e.rf_lvl.max())
    peak = e.rf_p.idxmax()
    sv = shap_vals(m["rf"], g.loc[[peak], FEATS])[0]
    key = f"{rid}-{int(e.t.iat[0])}"
    done = not log.empty and key in log.warning_id.values
    with st.expander(f"{'🔴' if lvl == 2 else '🟡'} {NAMES[lvl]} from day {e.t.iat[0] / 24:.1f} "
                     f"({len(e)} h, peak p={e.rf_p.max():.2f}){' - reviewed' if done else ''}", expanded=not done):
        st.write("Why the model raised it (top SHAP contributions at the peak hour):")
        for r in reasons(sv, g.loc[peak, FEATS].values):
            st.write("- " + r)
        if done:
            st.dataframe(log[log.warning_id == key], hide_index=True)
            continue
        with st.form(key):
            who = st.text_input("Your name")
            role = st.selectbox("Role", ROLES)
            dec = st.radio("Decision", ["Confirm", "Downgrade to Yellow", "Reject (false alarm)"], horizontal=True)
            why = st.text_area("Reason (required)")
            if st.form_submit_button("Record decision"):
                if not who.strip() or not why.strip():
                    st.error("Name and reason are both required. The log must show who decided and why.")
                else:
                    row = {"time": datetime.now().isoformat(timespec="seconds"), "warning_id": key, "run": rid,
                           "ai_level": NAMES[lvl], "peak_p": round(e.rf_p.max(), 3), "decision": dec,
                           "name": who.strip(), "role": role, "reason": why.strip()}
                    pd.DataFrame([row]).to_csv(LOG, mode="a", header=not LOG.exists(), index=False)
                    st.rerun()

st.subheader("Audit log")
if log.empty:
    st.write("Empty.")
else:
    st.dataframe(log, hide_index=True)