"""Reproduce the LLM-UML benchmark statistical analysis and the original diagram plots.

Usage:
    python -m scripts.analyze_experiments \
        --experiments experiments \
        --output reproduced_analysis

Outputs:
    results/scenario_means.csv
    results/combined_case_results.csv
    results/model_level_results.csv
    results/descriptive_statistics_overall.csv
    results/means_by_diagram_type.csv
    results/means_by_complexity.csv
    results/friedman_tests.csv
    results/pairwise_wilcoxon_holm.csv
    results/table3_current_tests.csv
    results/pooled_block_pairs.csv
    results/table4_principal_tests.csv
    results/leaderboard.csv
    plots/figure5_overall_composite_uuaf_scores.(png|pdf)
    plots/figure6_uuaf_dimension_profile.(png|pdf)
    plots/figure7_performance_by_diagram_type.(png|pdf)
    plots/figure8_performance_by_complexity.(png|pdf)
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

if __package__:
    from .model_stats import signed_rank
else:
    from model_stats import signed_rank


MODEL_NAMES = {
    "claude-sonnet-5": "Claude Sonnet 5",
    "gemini-3.1-pro-preview": "Gemini 3.1 Pro Preview",
    "gpt-4.1": "GPT-4.1",
}
MODEL_ORDER = ["Claude Sonnet 5", "Gemini 3.1 Pro Preview", "GPT-4.1"]
DIAGRAM_ORDER = ["UseCase", "Class", "Sequence"]
COMPLEXITY_ORDER = ["Low", "Medium", "High"]

DIMENSION_METRICS = [
    "structural_understanding",
    "relationship_understanding",
    "behavioral_understanding",
    "functional_understanding",
    "representation_quality",
]
ALL_METRICS = DIMENSION_METRICS + ["uml_understanding_score"]

DISPLAY_LABELS = {
    "uml_understanding_score": "Overall score",
    "structural_understanding": "Structural",
    "relationship_understanding": "Relationship",
    "behavioral_understanding": "Behavioral (Sequence only)",
    "functional_understanding": "Functional",
    "representation_quality": "Representation",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiments", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def holm_adjust(p_values: list[float]) -> list[float]:
    """Return Holm step-down adjusted p-values in original order."""
    if not p_values:
        return []

    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    adjusted_sorted = np.maximum.accumulate(
        np.minimum(1.0, (len(p) - np.arange(len(p))) * p[order])
    )
    adjusted = np.empty_like(adjusted_sorted)
    adjusted[order] = adjusted_sorted
    return adjusted.tolist()


def rank_biserial(x: np.ndarray, y: np.ndarray) -> float:
    """Matched-pairs rank-biserial correlation, excluding zero differences."""
    differences = np.round(np.asarray(x, dtype=float) - np.asarray(y, dtype=float), 12)
    differences = differences[differences != 0.0]
    if len(differences) == 0:
        return 0.0

    ranks = stats.rankdata(np.abs(differences))
    positive = ranks[differences > 0].sum()
    negative = ranks[differences < 0].sum()
    denominator = positive + negative
    return float((positive - negative) / denominator) if denominator else 0.0


def load_results(experiments: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    frames: list[pd.DataFrame] = []
    model_rows: list[dict] = []

    runs = sorted(experiments.glob("*/*_task1_full_*"))
    if not runs:
        raise FileNotFoundError(f"No full Task 1 runs found under {experiments}")

    seen_models: set[str] = set()

    for run in runs:
        assessment_path = run / "assessment" / "case_assessment.csv"
        model_path = run / "assessment" / "model_assessment.json"
        if not assessment_path.exists() or not model_path.exists():
            raise FileNotFoundError(f"Missing assessment output in {run}")

        assessment = pd.read_csv(assessment_path, float_precision="round_trip")
        model = json.loads(model_path.read_text(encoding="utf-8"))
        model_id = model["model_id"]
        model_name = MODEL_NAMES.get(model_id, model_id)

        if model_name in seen_models:
            raise ValueError(
                f"Multiple full runs found for {model_name}. Keep one final run per model "
                "or modify the script to aggregate repeated runs explicitly."
            )
        seen_models.add(model_name)

        assessment["provider"] = model["provider"]
        assessment["model_id"] = model_id
        assessment["model"] = model_name
        assessment["run_id"] = model["run_id"]
        frames.append(assessment)

        model_rows.append(
            {
                "provider": model["provider"],
                "model": model_name,
                "model_id": model_id,
                "run_id": model["run_id"],
                "evaluated_cases": model["evaluated_cases"],
                **model["dimensions"],
            }
        )

    missing_models = set(MODEL_ORDER) - seen_models
    if missing_models:
        raise ValueError(f"Missing expected model runs: {sorted(missing_models)}")

    cases = pd.concat(frames, ignore_index=True)

    required = {
        "diagram_id", "diagram_type", "complexity", "model", *ALL_METRICS
    }
    missing_columns = required - set(cases.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    expected_rows = cases["diagram_id"].nunique() * len(MODEL_ORDER)
    if len(cases) != expected_rows:
        raise ValueError(
            f"Expected one row per diagram-model combination ({expected_rows}), "
            f"but found {len(cases)} rows."
        )

    cases["model"] = pd.Categorical(cases["model"], MODEL_ORDER, ordered=True)
    cases["diagram_type"] = pd.Categorical(
        cases["diagram_type"], DIAGRAM_ORDER, ordered=True
    )
    cases["complexity"] = pd.Categorical(
        cases["complexity"], COMPLEXITY_ORDER, ordered=True
    )

    models = pd.DataFrame(model_rows)
    models["model"] = pd.Categorical(models["model"], MODEL_ORDER, ordered=True)
    models = models.sort_values("model").reset_index(drop=True)
    return cases, models


SCENARIO_METRICS = [
    "uml_understanding_score", "structural_understanding",
    "relationship_understanding", "functional_understanding",
]


def scenario_means(cases: pd.DataFrame, metadata: pd.DataFrame) -> pd.DataFrame:
    """Match through the case index and average complete three-view blocks."""
    meta = metadata.set_index("diagram_id", verify_integrity=True)
    if set(cases["diagram_id"]) != set(meta.index):
        raise ValueError("Assessments do not cover the diagram index")
    if cases.duplicated(["model", "diagram_id"]).any():
        raise ValueError("Duplicate diagram and model")
    data = cases.copy()
    for label in ("diagram_type", "complexity", "domain", "common_case_id"):
        expected = data["diagram_id"].map(meta[label])
        if expected.isna().any() or (label in data and not data[label].eq(expected).all()):
            raise ValueError(f"Unexpected or missing {label}")
    data["common_case_id"] = data["diagram_id"].map(meta["common_case_id"])
    if data["model"].isna().any() or data[SCENARIO_METRICS].isna().any().any():
        raise ValueError("Missing model or score")
    if not data[SCENARIO_METRICS].apply(lambda s: s.between(0, 1)).all().all():
        raise ValueError("Scores must lie in [0,1]")
    grouped = data.groupby(["common_case_id", "model"], observed=True)
    if (set(data["model"]) != set(MODEL_ORDER)
            or grouped.ngroups != meta["common_case_id"].nunique() * len(MODEL_ORDER)
            or not grouped.size().eq(3).all()
            or not grouped["diagram_type"].apply(lambda v: set(v) == set(DIAGRAM_ORDER)).all()
            or not grouped[["complexity", "domain"]].nunique().eq(1).all().all()):
        raise ValueError("Expected one of each view for every model and scenario")
    return grouped[SCENARIO_METRICS].mean().reset_index()


def paired_tests(
    cases: pd.DataFrame,
    metric: str,
    subset: str,
) -> tuple[dict, list[dict]]:
    """Run a Friedman test and Holm-adjusted paired Wilcoxon tests."""
    unit = "common_case_id" if subset == "Scenario means" else "diagram_id"
    wide = cases.pivot(index=unit, columns="model", values=metric).reindex(
        columns=MODEL_ORDER
    ).round(12)
    if wide.isna().any().any():
        raise ValueError(f"Incomplete model triplet for {subset}: {metric}")

    if wide.empty:
        raise ValueError(f"No complete model triplets for {subset}: {metric}")

    arrays = [wide[model].to_numpy(dtype=float) for model in MODEL_ORDER]
    n = len(wide)
    k = len(MODEL_ORDER)

    # scipy returns NaN when every value is identical across all treatments.
    all_equal = np.all(np.column_stack(arrays) == arrays[0][:, None])
    if all_equal:
        chi_square, friedman_p, kendalls_w = 0.0, 1.0, 0.0
    else:
        test = stats.friedmanchisquare(*arrays)
        chi_square = float(test.statistic)
        friedman_p = float(test.pvalue)
        kendalls_w = float(chi_square / (n * (k - 1)))

    omnibus = {
        "subset": subset,
        "metric": metric,
        "n_complete_pairs": n,
        "friedman_chi_square": chi_square,
        "friedman_df": k - 1,
        "friedman_p": friedman_p,
        "p_method": "nominal chi-square, rows treated as independent",
        "kendalls_w": kendalls_w,
        "significant_0_05": friedman_p < 0.05,
    }

    rows: list[dict] = []
    raw_p_values: list[float] = []

    for model_a, model_b in combinations(MODEL_ORDER, 2):
        x = wide[model_a].to_numpy(dtype=float)
        y = wide[model_b].to_numpy(dtype=float)
        differences = np.round(x - y, 12)

        statistic, p_value, nonzero, method = signed_rank(differences)

        raw_p_values.append(p_value)
        rows.append(
            {
                "subset": subset,
                "metric": metric,
                "model_a": model_a,
                "model_b": model_b,
                "n_pairs": len(x),
                "nonzero": nonzero,
                "method": method,
                "mean_a": float(np.mean(x)),
                "mean_b": float(np.mean(y)),
                "mean_difference_a_minus_b": float(np.mean(differences)),
                "wilcoxon_statistic": statistic,
                "p_raw": p_value,
                "p_reference": "nominal, rows treated as independent",
                "rank_biserial_effect": rank_biserial(x, y),
            }
        )

    for row, adjusted in zip(rows, holm_adjust(raw_p_values)):
        row["p_holm"] = adjusted
        row["significant_0_05"] = adjusted < 0.05

    return omnibus, rows


def add_analysis(
    omnibus_rows: list[dict],
    pairwise_rows: list[dict],
    data: pd.DataFrame,
    metric: str,
    subset: str,
) -> None:
    omnibus, pairs = paired_tests(data, metric, subset)
    omnibus_rows.append(omnibus)
    pairwise_rows.extend(pairs)


def save_plot(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path.with_suffix(".png"), dpi=300, bbox_inches="tight")
    plt.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close()



def linked_tables(cases, metadata, friedman):
    """Table 3 and the pooled contrasts, using the full replay's exact tests."""
    # Both entry points require the checkout, including the benchmark index.
    if not __package__:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from replication.cluster_tests import adjust_holm, omnibus, paired

    frame = cases.copy()
    meta = metadata.set_index("diagram_id", verify_integrity=True)
    for key in ["common_case_id", "domain"]:
        frame[key] = frame.diagram_id.map(meta[key])
    frame = frame.rename(columns={"common_case_id": "scenario"})
    rows, contrasts = [], []
    for metric in [*SCENARIO_METRICS[:3], "behavioral_understanding", SCENARIO_METRICS[3]]:
        behavior = metric == "behavioral_understanding"
        group = frame[frame.diagram_type == "Sequence"] if behavior else frame
        scores = group.pivot(index=["domain", "scenario", "diagram_id"],
                             columns="model", values=metric).round(12)
        if scores.shape != (30 if behavior else 90, 3) or not np.isfinite(scores).all().all():
            raise ValueError(f"Missing scores for {metric}")
        for block in (["scenario"] if behavior else ["scenario", "domain"]):
            check = omnibus(scores, block)
            if block == "scenario":
                rows.append(dict(comparison=metric, n=len(scores), Q=check["chi2"],
                                 W=check["Kendall_W"], p=check["p_exact"],
                                 p_method="exact joint label permutations by scenario"))
            if behavior:
                continue
            family = []
            for a, b in combinations(scores.columns, 2):
                result = paired((scores[a] - scores[b]).round(12), block)
                family.append(dict(metric=metric, block=block, a=a, b=b, **result))
            adjust_holm(family)
            contrasts.extend(family)
    for row in friedman.dropna(subset=["p_across_views"]).itertuples(index=False):
        rows.append(dict(comparison=row.subset, n=row.n_complete_pairs,
                         Q=row.friedman_chi_square, W=row.kendalls_w,
                         p=row.p_across_views, p_method="chi-square, Holm across views"))
    if len(rows) != 8 or len(contrasts) != 24:
        raise ValueError("Expected eight comparisons and 24 pooled contrasts")
    return pd.DataFrame(rows), pd.DataFrame(contrasts)


def build_table4(friedman: pd.DataFrame) -> pd.DataFrame:
    """Create the legacy nominal summary. Use the full replay for pooled inference."""
    desired = [
        ("All diagrams", "uml_understanding_score", "Overall score"),
        ("All diagrams", "structural_understanding", "Structural"),
        ("All diagrams", "relationship_understanding", "Relationship"),
        ("Sequence diagrams", "behavioral_understanding",
         "Behavioral (Sequence only)"),
        ("All diagrams", "functional_understanding", "Functional"),
        ("Use Case diagrams", "uml_understanding_score", "Use Case overall"),
        ("Class diagrams", "uml_understanding_score", "Class overall"),
        ("Sequence diagrams", "uml_understanding_score", "Sequence overall"),
    ]

    rows = []
    for subset, metric, label in desired:
        match = friedman[
            (friedman["subset"] == subset) & (friedman["metric"] == metric)
        ]
        if len(match) != 1:
            raise ValueError(f"Expected one Table 4 result for {subset}/{metric}")

        row = match.iloc[0]
        rows.append(
            {
                "comparison": label,
                "p_method": "nominal chi-square, rows treated as independent",
                "n_complete_pairs": int(row["n_complete_pairs"]),
                "statistic": (
                    f"Friedman chi-square({int(row['friedman_df'])})="
                    f"{row['friedman_chi_square']:.3f}"
                ),
                "p": (
                    "<.001" if row["friedman_p"] < 0.001
                    else f"{row['friedman_p']:.3f}".lstrip("0")
                ),
                "effect_decision": (
                    f"W={row['kendalls_w']:.3f}; "
                    f"{'significant' if row['significant_0_05'] else 'not significant'}"
                ),
            }
        )
    return pd.DataFrame(rows)


def plot_figure5(cases: pd.DataFrame, plots: Path) -> None:
    """Figure 5: case-level distributions plus model means."""
    order = MODEL_ORDER
    data = [
        cases.loc[cases["model"] == model, "uml_understanding_score"]
        .dropna()
        .to_numpy()
        for model in order
    ]

    plt.figure(figsize=(9.5, 5.8))
    plt.boxplot(data, tick_labels=order, showmeans=True)
    plt.ylabel("Composite UUAF score")
    plt.xlabel("Model")
    plt.title("Descriptive Overall Composite UUAF Scores")
    plt.ylim(0, 1.05)
    plt.xticks(rotation=10, ha="right")
    save_plot(plots / "figure5_overall_composite_uuaf_scores")


def plot_figure6(models: pd.DataFrame, plots: Path) -> None:
    """Figure 6: complete UUAF dimension profile."""
    labels = [
        "Structural",
        "Relationship",
        "Behavioral*",
        "Functional",
        "Representation",
    ]
    x = np.arange(len(labels))
    width = 0.24

    indexed = models.set_index("model")
    plt.figure(figsize=(11, 6))
    for idx, model in enumerate(MODEL_ORDER):
        values = indexed.loc[model, DIMENSION_METRICS].astype(float).to_numpy()
        plt.bar(x + (idx - 1) * width, values, width, label=model)

    plt.xticks(x, labels)
    plt.ylabel("Mean UUAF dimension score")
    plt.xlabel("UUAF dimension")
    plt.title("Mean UUAF Dimension Scores by Model")
    plt.ylim(0, 1.05)
    plt.legend()
    plt.figtext(
        0.01,
        0.01,
        "* Behavioral Understanding applies only to Sequence diagrams.",
        ha="left",
        fontsize=9,
    )
    save_plot(plots / "figure6_uuaf_dimension_profile")


def plot_figure7(by_diagram: pd.DataFrame, plots: Path) -> None:
    """Figure 7: overall score by diagram type and model."""
    x = np.arange(len(DIAGRAM_ORDER))
    width = 0.24

    plt.figure(figsize=(10, 6))
    for idx, model in enumerate(MODEL_ORDER):
        plt.bar(
            x + (idx - 1) * width,
            by_diagram[model].to_numpy(dtype=float),
            width,
            label=model,
        )

    plt.xticks(x, ["Use Case", "Class", "Sequence"])
    plt.ylabel("Mean Composite UUAF score")
    plt.xlabel("UML diagram type")
    plt.title("Mean Composite UUAF Score by UML Diagram Type and Model")
    plt.ylim(0, 1.05)
    plt.legend()
    save_plot(plots / "figure7_performance_by_diagram_type")


def plot_figure8(by_complexity: pd.DataFrame, plots: Path) -> None:
    """Figure 8: overall score across benchmark complexity."""
    x = np.arange(len(COMPLEXITY_ORDER))

    plt.figure(figsize=(10, 6))
    for model in MODEL_ORDER:
        plt.plot(
            x,
            by_complexity[model].to_numpy(dtype=float),
            marker="o",
            linewidth=2,
            label=model,
        )

    plt.xticks(x, COMPLEXITY_ORDER)
    plt.ylabel("Mean Composite UUAF score")
    plt.xlabel("Benchmark complexity")
    plt.title("Mean Composite UUAF Score Across Benchmark Complexity")
    plt.ylim(0, 1.05)
    plt.legend()
    save_plot(plots / "figure8_performance_by_complexity")


def main() -> None:
    args = parse_args()
    results = args.output / "results"
    plots = args.output / "plots"
    results.mkdir(parents=True, exist_ok=True)
    plots.mkdir(parents=True, exist_ok=True)

    cases, models = load_results(args.experiments)
    metadata = pd.read_csv(Path(__file__).resolve().parents[1] /
                           "benchmark/metadata/task1_metadata.csv")
    scenarios = scenario_means(cases, metadata)
    scenarios.to_csv(results / "scenario_means.csv", index=False)
    cases.to_csv(results / "combined_case_results.csv", index=False)
    models.to_csv(results / "model_level_results.csv", index=False)

    descriptive = cases.groupby("model", observed=True)[ALL_METRICS].agg(
        ["count", "mean", "std", "median", "min", "max"]
    )
    descriptive.to_csv(results / "descriptive_statistics_overall.csv")

    by_diagram = (
        cases.groupby(["diagram_type", "model"], observed=True)[
            "uml_understanding_score"
        ]
        .mean()
        .unstack("model")
        .reindex(index=DIAGRAM_ORDER, columns=MODEL_ORDER)
    )
    by_diagram.to_csv(results / "means_by_diagram_type.csv")

    by_complexity = (
        cases.groupby(["complexity", "model"], observed=True)[
            "uml_understanding_score"
        ]
        .mean()
        .unstack("model")
        .reindex(index=COMPLEXITY_ORDER, columns=MODEL_ORDER)
    )
    by_complexity.to_csv(results / "means_by_complexity.csv")

    omnibus_rows: list[dict] = []
    pairwise_rows: list[dict] = []

    # Full-benchmark analyses (90 complete diagram-model triplets).
    for metric in [
        "uml_understanding_score",
        "structural_understanding",
        "relationship_understanding",
        "functional_understanding",
        "representation_quality",
    ]:
        add_analysis(
            omnibus_rows,
            pairwise_rows,
            cases,
            metric,
            "All diagrams",
        )

    # Behavioral Understanding is defined only for the 30 Sequence diagrams.
    sequence_cases = cases[cases["diagram_type"] == "Sequence"]
    add_analysis(
        omnibus_rows,
        pairwise_rows,
        sequence_cases,
        "behavioral_understanding",
        "Sequence diagrams",
    )

    # Diagram-specific overall-score analyses (30 paired cases per type).
    diagram_subset_labels = {
        "UseCase": "Use Case diagrams",
        "Class": "Class diagrams",
        "Sequence": "Sequence diagrams",
    }
    for diagram_type in DIAGRAM_ORDER:
        add_analysis(
            omnibus_rows,
            pairwise_rows,
            cases[cases["diagram_type"] == diagram_type],
            "uml_understanding_score",
            diagram_subset_labels[diagram_type],
        )

    # Between-model tests within Low, Medium, and High complexity (30 pairs each).
    for complexity in COMPLEXITY_ORDER:
        add_analysis(
            omnibus_rows,
            pairwise_rows,
            cases[cases["complexity"] == complexity],
            "uml_understanding_score",
            f"{complexity} complexity",
        )

    for metric in SCENARIO_METRICS:
        add_analysis(omnibus_rows, pairwise_rows, scenarios, metric, "Scenario means")

    friedman = pd.DataFrame(omnibus_rows)
    views = friedman["subset"].isin(diagram_subset_labels.values()) & (
        friedman["metric"] == "uml_understanding_score"
    )
    friedman.loc[views, "p_across_views"] = holm_adjust(
        friedman.loc[views, "friedman_p"].tolist()
    )
    pairwise = pd.DataFrame(pairwise_rows)
    friedman.to_csv(results / "friedman_tests.csv", index=False)
    pairwise.to_csv(results / "pairwise_wilcoxon_holm.csv", index=False)

    table3, blocked = linked_tables(cases, metadata, friedman)
    table3.to_csv(results / "table3_current_tests.csv", index=False)
    blocked.to_csv(results / "pooled_block_pairs.csv", index=False)
    table4 = build_table4(friedman)
    table4.to_csv(results / "table4_principal_tests.csv", index=False)

    leaderboard = models.sort_values(
        "uml_understanding_score", ascending=False
    ).copy()
    leaderboard.insert(0, "rank", range(1, len(leaderboard) + 1))
    leaderboard.to_csv(results / "leaderboard.csv", index=False)

    plot_figure5(cases, plots)
    plot_figure6(models, plots)
    plot_figure7(by_diagram, plots)
    plot_figure8(by_complexity, plots)

    print(f"Analysis complete: {args.output.resolve()}")
    print(f"Cases analyzed: {cases['diagram_id'].nunique()}")
    print(f"Model-case rows: {len(cases)}")
    print("\nTable 3 (current tests). Legacy nominal tests are in table4_principal_tests.csv.")
    print(table3.to_string(index=False))


if __name__ == "__main__":
    main()
