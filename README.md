# LowAirSim Classroom Cycle 2026 — Reproducibility Package

Public companion repository for the classroom cycle of *A three-chain framework for reproducible low-altitude simulation education*.

**Study window:** 2026-02-25 → 2026-07-10 (one semester, 20 weekly sessions)
**Design:** single natural class, N = 30–60, single-group pre/post with within-class process analytics
**Status:** protocol, instruments, empty data templates and the complete analysis pipeline are published here. **No measured classroom values are included in this repository.** Result tables are generated only when the anonymised real records are placed in `data/`.

## Why this repository exists

The title's claim of *reproducibility* has two parts, and they are deliberately separated:

| Claim | Where it is evidenced |
|---|---|
| Model / platform reproducibility | Fixed seed 42, 23 archived runs, 11 unit tests, `data/lowair_archived_runs.csv`, `make_fig7.py` in the manuscript submission |
| Pedagogical / analytic reproducibility | This repository: pre-registered instruments, decision rules, code and empty schemas |

The database shipped with the server (`SYNTHETIC_study.sqlite3`) is a **course facsimile** (课程赝本): a structured replica of one semester of course activity — coded participants, events, quiz responses, ratings and teacher logs — used for pipeline rehearsal, instrument calibration and a reproducible demonstration. It is **not** a record of a real classroom and is never used here as a student sample or as evidence of learning. It was previously labelled `SYNTHETIC_SOFTWARE_TEST_NOT_RESEARCH_EVIDENCE`; the facsimile designation keeps the same exclusion rule.

## Evidence map

| Contribution in the paper | Instrument in this repository | Output table |
|---|---|---|
| Three-chain (project / knowledge / assessment) operationalised with learners | `calendar.csv`, `instruments/process_metrics.md` | `results/table_process.csv` |
| Evidence-based assessment | `instruments/concept_test_12.md`, `instruments/rubric_O1-O4.md` | `results/table_learning.csv`, `results/table_rater.csv` |
| Learning analytics | `instruments/process_metrics.md`, `instruments/sus_cognitive_load.md` | `results/table_process.csv`, `results/table_experience.csv` |
| Usability / cognitive load | `instruments/sus_cognitive_load.md` | `results/table_experience.csv` |

## Directory layout

```
README.md                       this file
protocol.md                     one-semester implementation protocol (Chinese)
calendar.csv                    20-week schedule with instrument windows
instruments/
  concept_test_12.md            12-item concept test, identical pre/post
  process_metrics.md            step completion, comparison quality, revision behaviour
  sus_cognitive_load.md         SUS-10 + cognitive-load items
  rubric_O1-O4.md               4 criteria x 5 levels, dual-rating procedure
data/
  README.md                    schema, data-minimisation and ethics rules
  *.csv                        header-only templates (no participant data)
analysis/
  analyze.py                   single-command reproducible analysis
  requirements.txt
paper/
  classroom_cycle.tex          LaTeX section ready to insert into the manuscript
```

## Reproduce

```bash
pip install -r analysis/requirements.txt
python analysis/analyze.py --data data --out results
```

The script reads the five CSV templates, refuses to emit numbers when a template contains no rows, and writes four result tables plus `results/README.md` describing every statistic (paired t, Hedges' g, weighted Cohen's kappa, ICC, funnel rates). With header-only templates it produces a status report instead of fabricated results.

## Decision rules fixed in advance

1. Pre/post gain reported with Hedges' g and 95% CI; p-values are secondary.
2. Process evidence: >=80% of enrolled students complete >=6 of 8 experiments; >=3 genuine parameter contrasts per experiment; attrition <20%.
3. Comparison quality: a contrast counts only if all other parameters and the seed are held fixed.
4. Revision behaviour: a `compare → config → run` sequence within one session.
5. Rater agreement: weighted kappa / ICC >= 0.70 on 2–3 doubly rated reports; differences >1 level go to a third rater.
6. No ceiling effect: no rubric level holds >40% of ratings.

## Ethics

The study requires institutional ethics approval, informed consent with withdrawal without grade penalty, coded identifiers only (`course_code`, `student_code`), a separately held identity map, and a defined retention/deletion procedure. Templates contain no names, e-mail addresses, student numbers or precise locations.

## License

Code: MIT. Instruments: CC BY 4.0. Data templates: no data distributed.
