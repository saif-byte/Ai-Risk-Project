# Mapping to NIST AI RMF 1.0, ISO/IEC 42001 and the EU AI Act

| NIST function | What it means here | Where in this project |
|---|---|---|
| **Govern** | Roles, policies, accountability | `raci.md`, human-in-the-loop rule, audit log in `app.py` |
| **Map** | Where the AI is used and what can go wrong | `risk_register.md`, scope note in README (simulated data only) |
| **Measure** | Track errors and trustworthiness | `evaluate.py`: precision, recall, false alarm rate, lead time, unseen-mode test, SHAP |
| **Manage** | Respond, monitor, update | `incident_response.md`, `public_comms.md`, retraining rule in `raci.md` |

ISO/IEC 42001 links: AI policy and roles (clause 5), risk assessment (6.1), operation and monitoring (8, 9), improvement after incidents (10).

EU AI Act: AI used as a safety component in the supply of water or electricity is high-risk (Annex III, point 2). The matching duties used here are risk management (Art. 9), record keeping (Art. 12), transparency to users (Art. 13) and human oversight (Art. 14).
