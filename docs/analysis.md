# Statistical Analysis and Reporting

## Overview

The LLM-UML Benchmark includes a reproducible statistical analysis pipeline
that summarizes benchmark performance after Task 1 experiments have been
completed and evaluated.

The analysis pipeline reads the evaluated benchmark outputs, computes
descriptive statistics and inferential tests, generates publication-quality
figures, produces the benchmark leaderboard, and exports both current and legacy
tables. The full offline runner also checks changes to scoring conventions. For corrected assessments supply the output of scripts.replay_task1.

The replay reads inputs/records.json, inputs/reported.csv, inputs/sequence_additions.json, per-view prompt and schema snapshots and the inputs/diagrams tree. It checks both score versions against results/key_comparison.csv. We preserve the original keys. A separate file supplies missing final returns for the affected sequence diagrams. The tracked metadata describes corrected keys. For new runs supply the corrected keys directly.

The analysis script is located at:

```text
scripts/analyze_experiments.py
```

---

# Input Requirements

The analyzer expects one completed **full Task 1 experiment** for each
supported model.

Each experiment directory must contain:

```text
assessment/
├── case_assessment.csv
└── model_assessment.json
```

The experiment directory must follow the naming pattern

```text
*_task1_full_*
```

The benchmark currently expects one completed run for each supported model:

- GPT-4.1
- Claude Sonnet 5
- Gemini 3.1 Pro Preview

---

# Running the Analysis

From the repository root:

```bash
python -m scripts.analyze_experiments \
    --experiments experiments \
    --output reproduced_analysis
```

Windows PowerShell:

```powershell
python -m scripts.analyze_experiments --experiments experiments --output reproduced_analysis
```

---

# Benchmark Structure

Task 1 contains

- 30 Use Case diagrams
- 30 Class diagrams
- 30 Sequence diagrams

for a total of

```text
90 benchmark cases
```

Each benchmark case is evaluated by every model.

For three models this produces

```text
90 diagrams × 3 models = 270 model-case observations
```

The three diagrams from one scenario share the same problem and complexity. The pooled comparison ranks models per diagram and is a secondary summary. The scenario analysis averages each model's three scores within a scenario before ranking using common_case_id from benchmark/metadata/task1_metadata.csv. It rejects incomplete sets and mismatched labels. Each diagram type also gives one observation per model in each scenario.

We round score inputs and paired differences to 12 decimal places for ranking. We use tie-corrected Friedman tests and two-sided Wilcoxon signed-rank tests. We omit zero differences. Through 12 nonzero pairs we enumerate all sign assignments conditional on the absolute midranks. All ties give p = 1. For larger samples we use the normal approximation without continuity correction. Each pairwise row reports the method and the number of informative differences. Holm adjustment covers the three pairs per outcome. A separate adjustment covers the three omnibus composite tests by diagram type. The representation test has few informative blocks, so treat its asymptotic result as a diagnostic.

---

# UML Understanding Assessment Framework (UUAF)

Task 1 evaluates six benchmark measures.

## Structural Understanding

Measures recognition of UML entities and structural elements.

Examples include

- actors
- classes
- objects
- attributes
- operations
- messages

---

## Relationship Understanding

Measures correctness of UML relationships.

Examples include

- associations
- inheritance
- include
- extend
- dependencies
- message participants

---

## Behavioral Understanding

Measures preservation of interaction behavior.

Examples include

- message ordering
- activation flow
- combined fragments
- loops
- alternatives
- interaction semantics

Behavioral Understanding is defined only for UML Sequence diagrams.

Consequently, Behavioral analyses use the 30 Sequence diagrams rather than
the complete 90-case benchmark.

---

## Functional Understanding

Measures agreement between generated functional requirements and the
expert-developed gold standard.

We apply a character similarity threshold of 0.70 to normalized requirements. See [matching rules](METRICS.md).

---

## Representation Quality

Measures whether generated outputs are suitable for automated evaluation.

Representation Quality consists of

- JSON validity
- schema validity
- required-field completeness

---

## Overall UML Understanding Score

The Overall Composite UUAF Score is computed as the arithmetic mean of applicable dimensions. Class and use case diagrams have four. Sequence diagrams have five.

---

# Statistical Analysis

## Descriptive Statistics

The analyzer computes

- mean
- standard deviation
- median
- minimum
- maximum

for every UUAF dimension and model.

---

## Friedman Test

The primary inferential analysis uses the Friedman test because every UML
diagram is evaluated by every model.

The Friedman test evaluates whether statistically significant differences
exist among the models while accounting for the paired benchmark design.

The benchmark reports

- chi-square statistic
- degrees of freedom
- p-value

---

## Effect Size

Kendall's W is reported as the omnibus effect-size measure.

The effect size is computed as

\[
W=\frac{\chi^2}{N(k-1)}
\]

where

- \(N\) is the number of paired benchmark cases
- \(k\) is the number of evaluated models

---

## Replication diagnostics

Use the separate [offline replay](../replication/README.md) to check all 14 scoring conditions and the two diagram rating records. Preserve historical outputs. The corrected reference restores one final reply in each of SQ011–SQ020. It leaves the original alternative branches in place. The guard-order revisions and explicit prompts are proposals for a future run.

## Pairwise Comparisons

When appropriate, pairwise comparisons are performed using the Wilcoxon
signed-rank test.

Because three pairwise comparisons are conducted, Holm correction is applied
to control the familywise error rate.

The analyzer reports

- raw p-value
- Holm-adjusted p-value
- matched-pairs rank-biserial correlation

---

# Analysis Subsets

The analyzer performs Friedman analyses for

- Overall Composite UUAF Score
- Structural Understanding
- Relationship Understanding
- Behavioral Understanding
- Functional Understanding
- Representation Quality

Behavioral Understanding is evaluated using the 30 Sequence diagrams.

The remaining UUAF dimensions are evaluated across all 90 benchmark cases.

The analyzer additionally computes Overall Composite UUAF analyses for

- Use Case diagrams
- Class diagrams
- Sequence diagrams

and separately for

- Low complexity
- Medium complexity
- High complexity

---

# Generated Results

The analysis creates

```reproduced_analysis
results/
├── combined_case_results.csv
├── model_level_results.csv
├── descriptive_statistics_overall.csv
├── means_by_diagram_type.csv
├── means_by_complexity.csv
├── scenario_means.csv
├── friedman_tests.csv
├── pairwise_wilcoxon_holm.csv
├── table3_current_tests.csv
├── pooled_block_pairs.csv
├── table4_principal_tests.csv
└── leaderboard.csv
```

---

# Generated Figures

Publication-quality figures are generated in PNG and PDF formats.

```reproduced_analysis
plots/
├── figure5_overall_composite_uuaf_scores
├── figure6_uuaf_dimension_profile
├── figure7_performance_by_diagram_type
└── figure8_performance_by_complexity
```

These figures correspond directly to the figures presented in the benchmark
paper.

---

# Benchmark Leaderboard

The leaderboard ranks models according to the Overall Composite UUAF Score.

The leaderboard is automatically generated after every completed benchmark
analysis.

---

# Reproducibility

The benchmark analysis is deterministic.

Given identical

- benchmark cases
- gold standards
- model outputs
- evaluation results

the analysis pipeline will reproduce identical

- descriptive statistics
- statistical tests
- effect sizes
- leaderboard
- manuscript tables
- publication figures

This design ensures that benchmark evaluation remains transparent,
reproducible, and directly comparable across future benchmark releases.

---

# Current Scope

Version 1.0 implements the complete analysis pipeline for

**Task 1 — Diagram-to-Structured UML.**

Future benchmark releases will extend the analysis framework to additional
benchmark tasks while maintaining the same reproducible statistical
methodology.
## Interpreting the replay

In scripts/analyze_experiments.py, table3_current_tests.csv shows the current omnibus tests and pooled_block_pairs.csv reports the exact paired comparisons. The legacy table4_principal_tests.csv uses a chi-square reference for the omnibus statistic. It treats pooled diagrams as independent. In the full runner use cluster_omnibus.csv and cluster_paired.csv for pooled inference. We permute model labels jointly across the three diagrams of each scenario, then check robustness using nine diagrams per domain. For pairs we flip all signed diagram ranks in a block together. We adjust the three pairs per outcome and blocking unit by Holm's method. These conditional tests assume label exchangeability under the null within independently permuted blocks. Ranking scenario averages is a separate analysis.

The pooled composite yields Q = 4.738 and W = .026. Its nominal p = .094 becomes .00664 by scenario and .00136 by domain with the same ranks. For behavior the exact probability changes from .00347 to .11111 when we strip outer guard brackets. See sequence_diagnostics.csv for the endpoint and visible punctuation checks and usecase_role_errors.csv for links that pass the schema despite naming an actor in a use case field. The proposed source files for CL001 and CL030 are in the separate bundle under errata/sequence_alignment/. No outputs use those images.

The without_function condition re-averages the remaining dimensions per diagram. The unique_messages check distributes 60% of the Sequence score equally across participant, message, typed-message and fragment F1 and leaves the other two dimensions at 20% each. On these responses the original order term repeats the message score. The separate review_levels.csv reports agreement within each assigned level and the fraction of pooled covariance due to differences in level means. Interpret the two rating records descriptively.

## Sensitivity to parser recovery and recurring domains

Table C2 compares 14 conditions, including the baseline. For strict_format, the replay withholds format credit when direct parsing fails, keeping content scores and weights fixed. The Gemini versus GPT-4.1 mean difference declines from .038 to .003 (adjusted p = .600 under the stricter rule). The exact pooled test in Table C3 is exploratory. For Table E4, compare adjusted and domain_adjusted in agreement_items.csv. Each controls 12 criterion comparisons under one choice of grouping. The [replay guide](../replication/README.md) gives the exact rules and file names.
