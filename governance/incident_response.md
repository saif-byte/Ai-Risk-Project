# Incident response plan

**Trigger:** a Red suggestion, two Yellows on the same section within 48 h, or any sign of model or data failure (feed down, impossible readings).

| Time | Action | Who |
|---|---|---|
| 0-1 h | Engineer on duty opens the warning, reads the SHAP reasons, checks the instruments (is it a faulty gauge?) and records a decision in the log | Consultant resident engineer |
| 1-2 h | If confirmed: site inspection, inform WAPDA dam safety head; contractor pauses work in the affected area if the engineer asks | WAPDA, contractor |
| 2-6 h | WAPDA decides on reservoir operation or downstream warning; PDMA informed | WAPDA, PDMA |
| within 6 h | First public update through the official channel (see `public_comms.md`) | PDMA / WAPDA |
| 7 days | Review: was the AI right, early, late or wrong? Update the risk register and, if needed, thresholds or the model | AI team, consultant |

**If the AI itself fails** (no data, model crash, scores stuck): mark it "AI offline" on the dashboard, fall back to manual readings and fixed limits, and inform WAPDA within 1 h. Safety monitoring does not depend on the AI being up.

**Missed failure:** keep all logs and data, freeze the model version, review within 7 days. The review looks at the process, not at blaming one person or "the AI".
