# RACI matrix and human-in-the-loop rule

R = Responsible (does it), A = Accountable (owns the decision, one per row), C = Consulted, I = Informed.

| Step | WAPDA dam safety unit | Contractor | Consultant (resident engineer) | AI team | PDMA |
|---|---|---|---|---|---|
| Keep sensors and data feed working | A | R (during construction) | C | C | - |
| Run the model and watch its health | I | - | C | R/A | - |
| Review a **Yellow** suggestion (within 24 h) | A | I | R | C | - |
| Review a **Red** suggestion (within 1 h) | A/R | C | R | C | I |
| Stop work / clear a construction area | A | R | C | I | I |
| Reservoir release or downstream evacuation | A/R | I | C | I | R (evacuation) |
| Public update | A | I | I | - | R |
| Retrain / change thresholds | A | - | C | R | - |
| Post-incident review | A | C | R | R | C |

The AI system is never R or A for a safety decision. "AI team" means the people who run it.

## Human-in-the-loop rule

1. The model only *suggests* Green, Yellow or Red. A named person from the R column confirms, downgrades or rejects it.
2. Work is never stopped, people are never evacuated and water is never released only because the AI said so.
3. Every suggestion and every human decision goes into the audit log with name, role, time and reason. A decision without a reason is not accepted by the dashboard.
4. A rejected Red needs a second engineer to sign it off within 24 h.
5. Normal manual inspections and fixed alarm limits stay in place. The AI is an extra layer, not a replacement.
