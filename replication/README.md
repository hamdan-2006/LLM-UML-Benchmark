# Offline analysis 1.4.0

Run the full command in the [root README](../README.md) from a checkout. This directory mirrors the analysis scripts in the separate 1.4.0 distribution. That distribution supplies inputs, proposed errata, comparison tables and figures. The public source tree excludes responses, individual ratings and private links. For a smaller core replay use scripts.replay_task1 and scripts.analyze_experiments. No step in either replay calls a provider.

The full runner checks the extracted manifest, validates the source and errata, recomputes 270 archived and corrected scores, verifies 15 Friedman and 45 signed-rank comparisons, checks 14 alternative or baseline conditions with 42 paired comparisons, and rebuilds 43 tables and 28 graphics in two formats. It runs scripts from this checkout on a new copy of the input data. Keep assertions enabled. To inspect individual steps, run the self-contained copy inside the separate distribution following its README.

## Reading the results

- Use one view per scenario for each notation. For scenario results, rank three model means within each of 30 scenarios. Pooled results reuse three views. Each of ten domains recurs at three levels.
- The primary key restores ten source-visible replies. The original ordered endpoints, visibility markers, guard punctuation and many-to-many .70 threshold stay in the primary analysis. Check scenario_sensitivity.csv, sensitivity_tests.csv and sensitivity_pairs.csv for individual rule changes and adjusted contrasts. We use Holm correction within each condition. Treat comparisons across conditions as exploratory.
- The historical prompts request visible content. The schemas allow empty requirement arrays. Generic Class targets recur across domains and some reference details exceed the evidence in one image. A diagnostic scores the same outputs against 566 provisional, AI-assisted statements with image-specific evidence. No independent expert has validated this candidate set. The proposed prompts and reorganized Sequence branches need fresh runs and cannot be used to describe the original experiment.
- The two diagram rating records are separate from the model scores. The second incorporates human edits to an AI-assisted worksheet. For differences we use paired scenario totals, sign enumeration with Pratt ranks and Holm adjustment across criteria. We compare views within scenarios and complexity across scenario totals with a second check matched by domain. Bootstrap intervals resample whole scenarios. Descriptive diagram agreement cannot establish independent expert validation.

## Interpreting the replay

In scripts/analyze_experiments.py, table3_current_tests.csv shows the current omnibus tests and pooled_block_pairs.csv reports the exact paired comparisons. The legacy table4_principal_tests.csv uses a chi-square reference for the omnibus statistic. It treats pooled diagrams as independent. In the full runner use cluster_omnibus.csv and cluster_paired.csv for pooled inference. We permute model labels jointly across the three diagrams of each scenario, then check robustness using nine diagrams per domain. For pairs we flip all signed diagram ranks in a block together. We adjust the three pairs per outcome and blocking unit by Holm's method. These conditional tests assume label exchangeability under the null within independently permuted blocks. Ranking scenario averages is a separate analysis.

The pooled composite yields Q = 4.738 and W = .026. Its nominal p = .094 becomes .00664 by scenario and .00136 by domain with the same ranks. For behavior the exact probability changes from .00347 to .11111 when we strip outer guard brackets. See sequence_diagnostics.csv for the endpoint and visible punctuation checks and usecase_role_errors.csv for links that pass the schema despite naming an actor in a use case field. The proposed source files for CL001 and CL030 are in the separate bundle under errata/sequence_alignment/. No outputs use those images.

The without_function condition re-averages the remaining dimensions per diagram. The unique_messages check distributes 60% of the Sequence score equally across participant, message, typed-message and fragment F1 and leaves the other two dimensions at 20% each. On these responses the original order term repeats the message score. The separate review_levels.csv reports agreement within each assigned level and the fraction of pooled covariance due to differences in level means. Interpret the two rating records descriptively.

### Parser recovery and the score comparison

We score format after parser recovery in the baseline. For the exploratory `strict_format` condition in Appendix C, we give zero format credit to all 46 responses that needed recovery. We keep the recovered content and the original denominators of four dimensions for Use Case and Class and five for Sequence. The 224 directly parsed responses keep their original scores, including four schema failures. This check isolates format credit. It does not simulate discarding unusable responses.

We average each model's three scores per scenario before ranking. The rows below use the same 30 scenarios. We adjust the three two-sided signed-rank comparisons within each condition using Holm's method.

| Format scoring | Gemini | Claude | GPT-4.1 | Gemini vs. GPT-4.1 adjusted p |
|---|---:|---:|---:|---:|
| After recovery | .804 | .782 | .766 | < .001 |
| Direct parsing required for format credit | .769 | .694 | .766 | .600 |

Under the stricter condition both Gemini and GPT-4.1 exceed Claude (both adjusted p < .001). Check `parse_method` and `strict_format` in sensitivity_cases.csv, then filter scenario_sensitivity.csv, sensitivity_tests.csv and sensitivity_pairs.csv by rule. The pooled rank tests in cluster_omnibus.csv are separate, exploratory analyses.

### Reading the diagram and rating diagnostics

- In sequence_diagnostics.csv, `async_type_correct` compares type alone at matching positions and labels. Of 26 reference asynchronous messages, Gemini classified 24 correctly and labeled two other messages asynchronous. Claude and GPT-4.1 each classified zero of the 26 correctly. Typed-link F1 also requires correct endpoints. Behavior scores use order and fragments. The ten low diagrams give full fragment credit for paired absences.
- In usecase_roles.csv, `both_empty_fields` lists relationship categories absent from both the reference and the response. Each model earned full credit for 51 of 120 categories this way. Each low diagram had three such categories. The models also recovered every low association.
- In agreement_items.csv, `adjusted` uses a separate sign per scenario. For `domain_adjusted` we keep the same 30 scenario Pratt ranks and reverse all three scenario signs together within each domain. Under joint sign symmetry in each independent domain we enumerate all 1,024 assignments. Each analysis uses a separate Holm adjustment across 12 criteria. The layout and arrow clarity comparisons cross .05 only with scenario signs. Answer-key interpretability crosses .05 only with domain signs. We treat these comparisons as exploratory. The criteria c1 through c12 follow the order in Table E2 and Figure E11. Within one point means an absolute rating difference of at most one on the five-point scale.
