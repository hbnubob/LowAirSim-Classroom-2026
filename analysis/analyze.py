#!/usr/bin/env python3
"""Reproducible analysis for the LowAirSim 2026 classroom cycle.

Reads the six header-only CSV templates in --data and writes four result tables
to --out. With empty templates it writes only STATUS.md: no numbers are invented.

Decision rules are fixed in protocol.md and instruments/*.md and are not
parameterised here (no post-hoc threshold tuning).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

STAGES = ["launch", "config", "run", "compare", "replay", "report"]
OBJECTIVES = ["O1", "O2", "O3", "O4"]
DOMAINS = {1: "C", 2: "C", 3: "C", 4: "B", 5: "B", 6: "S", 7: "C",
           8: "C", 9: "C", 10: "M", 11: "O", 12: "M"}


def load(data: Path, name: str) -> pd.DataFrame:
    p = data / name
    if not p.exists():
        raise SystemExit(f"missing template: {p}")
    return pd.read_csv(p)


def hedges_g(diff: np.ndarray):
    """Paired effect size with small-sample correction and 95% CI."""
    n = len(diff)
    d = float(np.mean(diff))
    sd = float(np.std(diff, ddof=1))
    if sd == 0 or n < 2:
        return (np.nan, np.nan, np.nan, np.nan, np.nan, np.nan)
    t, p = stats.ttest_1samp(diff, 0.0)
    j = 1.0 - 3.0 / (4.0 * n - 9.0)          # Hedges correction
    g = j * d / sd
    se = np.sqrt(1.0 / n + g ** 2 / (2.0 * n))  # approximate SE of g
    return (d, sd, float(t), float(p), g, (g - 1.96 * se, g + 1.96 * se))


def quadratic_weighted_kappa(a: np.ndarray, b: np.ndarray, levels=5) -> float:
    a, b = np.asarray(a, int), np.asarray(b, int)
    if len(a) < 2:
        return float("nan")
    w = np.zeros((levels, levels))
    for i in range(levels):
        for j in range(levels):
            w[i, j] = (i - j) ** 2 / (levels - 1) ** 2
    o = np.zeros((levels, levels))
    for x, y in zip(a, b):
        o[x - 1, y - 1] += 1
    o /= o.sum()
    e = np.outer(o.sum(axis=1), o.sum(axis=0))
    return float(1 - (w * o).sum() / (w * e).sum()) if (w * e).sum() else float("nan")


def icc_2_1(x: pd.DataFrame) -> float:
    """ICC(2,1) from a target-by-rater matrix (two-way random, absolute agreement)."""
    m = x.to_numpy(float)
    n, k = m.shape
    if n < 2 or k < 2:
        return float("nan")
    grand = m.mean()
    ms_r = k * ((m.mean(axis=1) - grand) ** 2).sum() / (n - 1)
    ms_c = n * ((m.mean(axis=0) - grand) ** 2).sum() / (k - 1)
    ms_e = ((m - m.mean(axis=1)[:, None] - m.mean(axis=0)[None, :] + grand) ** 2).sum() / ((n - 1) * (k - 1))
    denom = ms_r + (k - 1) * ms_e + k * (ms_c - ms_e) / n
    return float((ms_r - ms_e) / denom) if denom else float("nan")


def learning(concept: pd.DataFrame, roster: pd.DataFrame, out: Path):
    rows = []
    if concept.empty:
        return False
    df = concept[concept["phase"].isin(["pre", "post"])].copy()
    df["correct"] = (df["chosen"] == df["answer_key"]).astype(int)
    score = df.groupby(["student_code", "phase"])["correct"].sum().unstack()
    complete = score.dropna() if {"pre", "post"}.issubset(score.columns) else score.iloc[0:0]
    enrolled = set(roster["student_code"]) if not roster.empty else set(score.index)
    diff = (complete["post"] - complete["pre"]).to_numpy(float) if len(complete) else np.array([])
    d, sd, t, p, g, ci = hedges_g(diff) if len(diff) else (np.nan,) * 6
    rows.append(dict(metric="pre_post_concept_test", enrolled=len(enrolled),
                     complete_pairs=len(complete), excluded=len(enrolled) - len(complete),
                     pre_mean=complete["pre"].mean() if len(complete) else np.nan,
                     post_mean=complete["post"].mean() if len(complete) else np.nan,
                     mean_diff=d, sd_diff=sd, t=t, p=p, hedges_g=g,
                     g_ci_low=ci[0] if isinstance(ci, tuple) else np.nan,
                     g_ci_high=ci[1] if isinstance(ci, tuple) else np.nan))
    dom = df.copy()
    dom["domain"] = dom["item_no"].map(DOMAINS)
    detail = dom.groupby(["domain", "phase"])["correct"].mean().unstack().reset_index()
    detail.to_csv(out / "table_learning_by_domain.csv", index=False)
    pd.DataFrame(rows).to_csv(out / "table_learning.csv", index=False)
    return True


def process(proc: pd.DataFrame, funnel: pd.DataFrame, out: Path):
    rows = []
    if not proc.empty:
        students = proc["student_code"].nunique()
        steps = proc[(proc["action"] != "launch")].drop_duplicates(
            subset=["student_code", "experiment_no", "step_no"])
        per_student = steps.groupby("student_code").size()
        rows.append(dict(metric="step_completion", students=students,
                         mean_steps=per_student.mean(), median_steps=per_student.median(),
                         mean_rate=per_student.mean() / 24,
                         ge_6_experiments=float((steps.groupby("student_code")["experiment_no"].nunique() >= 6).mean())))
        q = proc[proc["quality_flag"] == 1]
        rows.append(dict(metric="comparison_quality", students=students,
                         high_quality_contrasts=len(q),
                         per_student=q.groupby("student_code").size().mean() if len(q) else 0,
                         min_per_experiment=q.groupby("experiment_no").size().min() if len(q) else 0))
        r = proc[proc["revision_flag"] == 1]
        sessions = proc.groupby("session_id")
        rows.append(dict(metric="revision_behaviour", students=students,
                         sessions=len(sessions),
                         revision_sessions=r["session_id"].nunique(),
                         session_ratio=r["session_id"].nunique() / len(sessions) if len(sessions) else np.nan))
        f = proc.groupby("action")["student_code"].nunique()
        for s in STAGES:
            rows.append(dict(metric="funnel", stage=s, students=int(f.get(s, 0)),
                             conversion=float(f.get(s, 0) / f.get("launch", 1))))
    if not funnel.empty:
        funnel.to_csv(out / "table_funnel.csv", index=False)
    if rows:
        pd.DataFrame(rows).to_csv(out / "table_process.csv", index=False)
    return bool(rows)


def experience(sl: pd.DataFrame, out: Path):
    if sl.empty:
        return False
    rows = []
    sus = sl[sl["instrument"] == "SUS"].copy()
    if not sus.empty:
        sus["adj"] = np.where(sus["item_no"] % 2 == 1, sus["response"] - 1, 5 - sus["response"])
        total = sus.groupby("student_code")["adj"].sum() * 2.5
        rows.append(dict(instrument="SUS", item="total_0_100", n=len(total),
                         mean=total.mean(), sd=total.std(ddof=1) if len(total) > 1 else np.nan,
                         ci_low=total.mean() - 1.96 * total.sem() if len(total) > 1 else np.nan,
                         ci_high=total.mean() + 1.96 * total.sem() if len(total) > 1 else np.nan))
    cl = sl[sl["instrument"] == "CL"]
    for item, grp in cl.groupby("item_no"):
        rows.append(dict(instrument="CL", item=f"CL{item}", n=grp["student_code"].nunique(),
                         mean=grp["response"].mean(),
                         sd=grp["response"].std(ddof=1) if len(grp) > 1 else np.nan,
                         ci_low=np.nan, ci_high=np.nan))
    pd.DataFrame(rows).to_csv(out / "table_experience.csv", index=False)
    return True


def rater(rub: pd.DataFrame, out: Path):
    if rub.empty:
        return False
    prim = rub[rub["round"] == "primary"].copy()
    piv = prim.pivot_table(index=["report_id", "objective"], columns="rater_code",
                           values="score", aggfunc="first")
    rows = []
    if {"R1", "R2"}.issubset(piv.columns):
        pair = piv[["R1", "R2"]].dropna()
        k = quadratic_weighted_kappa(pair["R1"], pair["R2"])
        icc = icc_2_1(pair)
        rows.append(dict(metric="agreement", reports=prim["report_id"].nunique(),
                         rated_items=len(pair), quadratic_weighted_kappa=k, ICC_2_1=icc,
                         kappa_ge_070=bool(k >= 0.70) if np.isfinite(k) else False))
    dist = prim.groupby("score").size()
    for level, n in dist.items():
        rows.append(dict(metric="level_distribution", level=level, n=n,
                         share=n / len(prim), ceiling_violation=bool(n / len(prim) > 0.40)))
    adj = rub[rub["round"] == "adjudication"]
    rows.append(dict(metric="adjudications", n=len(adj)))
    pd.DataFrame(rows).to_csv(out / "table_rater.csv", index=False)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data", type=Path)
    ap.add_argument("--out", default="results", type=Path)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    roster = load(args.data, "roster.csv")
    concept = load(args.data, "concept_test.csv")
    proc = load(args.data, "process_metrics.csv")
    funnel = load(args.data, "funnel.csv")
    sl = load(args.data, "sus_load.csv")
    rub = load(args.data, "rubric_ratings.csv")
    got = {"table_learning.csv": learning(concept, roster, args.out),
           "table_process.csv": process(proc, funnel, args.out),
           "table_experience.csv": experience(sl, args.out),
           "table_rater.csv": rater(rub, args.out)}
    lines = ["# Analysis status", "",
             "Generated by `analysis/analyze.py`. Only real records in `data/` are used;",
             "the course facsimile (synthetic replica) is never read.", ""]
    for name, ok in got.items():
        lines.append(f"- `{name}`: {'written' if ok else 'NO DATA — template is header-only, no values emitted'}")
    lines += ["", "Statistics: paired t and Hedges' g (small-sample corrected, 95% CI);",
              "quadratic-weighted Cohen's kappa and ICC(2,1) for the 2-3 doubly rated reports;",
              "six-stage funnel conversion; SUS-10 scored 0-100; cognitive-load items descriptive only.", ""]
    (args.out / "STATUS.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
