# AI early warning and governance for dam safety (Pakistan)

Course project, AI Risk and Governance, MSCS, FAST-NUCES. Saifullah Khan (25K-7823).

A small prototype that reads dam sensor data (piezometer pressure, seepage, extensometer and inclinometer movement, rain, reservoir level), suggests a Green / Yellow / Red level, explains it with SHAP, and makes a named person confirm or reject it. The governance side (who decides, who is told, what gets logged) is in `governance/`.

> **Simulated data only.** Not tested on any real dam. Do not use it for real safety decisions.

## Layout

```
data/sim.py        simulated runs: normal, slow failure, and an unseen fast slide
features.py        despiking, 24 h change, deviation from a 14-day baseline
model.py           Isolation Forest, Random Forest, fixed-limit baseline, warning levels, SHAP
evaluate.py        train / test split by run, metrics, figures -> results/
app.py             Streamlit dashboard with decision form and audit log
governance/        RACI + human-in-the-loop rule, risk register, NIST AI RMF mapping,
                   incident response, public communication guideline
report/            IEEE-format report (LaTeX + PDF)
```

## Run

```
pip install -r requirements.txt
python evaluate.py          # ~1 min, writes data/sensors.csv, models/bundle.joblib, results/
streamlit run app.py
```

## Results (held-out runs, from `results/metrics.json`)

| | Random Forest | Isolation Forest | Fixed limits |
|---|---|---|---|
| Slow failures warned (Red) | 10/10 | 1/10 | 10/10 |
| Median Red lead time | 10.5 days | 2.8 days | 4.0 days |
| Unseen fast slides warned (Red) | 10/10 | 0/10 | 10/10 |
| Red false alarms per 30 days | 0 | 0.02 | 0 |

These numbers come from simulated data, so they are far cleaner than a real dam would give.
