# Risk register: AI in dam safety monitoring

Likelihood (L) and impact (I) on a 1-5 scale. Score = L x I.

| # | Risk | L | I | Score | Control | Owner |
|---|---|---|---|---|---|---|
| R1 | Missed warning: model says Green before a failure | 2 | 5 | 10 | Fixed limits and manual checks stay; recall tracked monthly; unseen-mode tests | AI team / WAPDA |
| R2 | False alarm stops work or causes panic | 3 | 3 | 9 | Red needs human confirmation; false alarm rate reported each month | Consultant |
| R3 | Black box: engineers can't see why | 3 | 3 | 9 | SHAP reasons shown with every warning | AI team |
| R4 | Unclear responsibility after an incident | 3 | 5 | 15 | RACI matrix; named person on every decision in the audit log | WAPDA |
| R5 | Data drift: model trained on simulated or old data | 4 | 4 | 16 | Retrain on site data; drift check on feature ranges; re-validate after any sensor change | AI team |
| R6 | Too much trust in AI, people stop checking instruments | 3 | 4 | 12 | Training; inspection schedule unchanged; periodic drills with injected test alarms | WAPDA |
| R7 | Sensor fault looks like danger (drifting or stuck gauge) | 4 | 2 | 8 | Despiking; engineer checks the instrument before acting; fault flag in log | Contractor |
| R8 | Cyber attack or faked sensor data | 2 | 5 | 10 | Access control, signed data, alert on impossible jumps, offline backup | WAPDA IT |
| R9 | False news during an emergency | 3 | 4 | 12 | One official channel, fixed update times (see public_comms.md) | PDMA |
| R10 | Audit log edited after the fact | 2 | 4 | 8 | Append-only log, daily hash/backup | AI team |
