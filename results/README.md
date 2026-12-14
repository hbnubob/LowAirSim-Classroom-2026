# Result tables

`analysis/analyze.py` writes the four tables below from the CSV templates in `data/`. With header-only templates it writes `STATUS.md` and emits no numbers.

| Table | Contents | Statistics |
|---|---|---|
| `table_learning.csv` | Pre/post concept inventory | Paired mean difference, paired t, p, Hedges' g with 95% CI; `table_learning_by_domain.csv` breaks correctness down by concept domain |
| `table_process.csv` | Step completion, funnel, comparison quality, revision behaviour | Per-student step rate, six-stage conversion, high-quality contrasts per experiment, share of sessions with a `compare → config → run` sequence |
| `table_experience.csv` | SUS-10 and cognitive load | SUS-10 scored 0-100 (mean, SD, 95% CI); CL1-CL6 reported descriptively |
| `table_rater.csv` | Dual-rater agreement on 2-3 reports | Quadratically weighted Cohen's kappa, ICC(2,1), level distribution and ceiling check, adjudication count |

Decision rules and thresholds are fixed in `protocol.md` and the `instruments/` files; they are not parameters of the script. No record from the course facsimile (the structured replica of a semester used for pipeline rehearsal) or from developer workspaces enters any of these tables.
