# Studying the model, revising the frame, and testing whether either helps

4 December 2026, O2-HISTORY-11. Research note and retrospective offline audit.
Input is the approved `a62aef55…` staged research snapshot supplied to this
private checkout, not a published runtime release. No owner registry is changed.
H3+ research remains Workbench-owned; frame semantics, execution admission and
effect truth remain with their existing host/environment owners.

## Three working principles

1. **The frame studies the model.** A versioned frame supplies testable variables,
   admissible alternatives and observable effects. It helps ask whether an
   effective model distinguishes a relevant state, predicts a needed clarification
   or selects an eligible plan. It does not establish that its objects coincide
   with the model's components.
2. **The model nominates consequential frame refinements.** A reproducible model
   distinction can suggest splitting an object, merging redundant descriptions,
   changing a decomposition or adding an applicability condition. The owner
   tests whether the distinction predicts different verified outcomes. A useful
   checkpoint-specific preference may remain an advisory overlay rather than a
   change to the common frame.
3. **Compare with the newly informed trace-only Workbench and the cheapest
   adequate method.** Once a mechanism study suggests a rule, give the baseline
   the same permissible verbalized insight and new trace evidence. Freeze that
   stronger comparator before evaluation. Test whether retaining expensive
   instrumentation adds value beyond the extracted rule, ordinary telemetry,
   direct checks or a simpler selector. Otherwise retain the cheaper method.

These are proposed research principles, not a claim of implemented adaptation.
The complete trajectory, including rejected paths and recovery, remains the unit
for assessing reusable techniques. AB/ML object theory is a search language;
neither a component label nor a short successful sequence proves crystallization.

## What the Simplex character-count study actually establishes

[Michaud, Ray, Chaudhari and Shai, What does it take to find a feature manifold?](https://simplex.pub/character-counts/),
2 December 2026, studies character-count representations, chiefly in Gemma-2-9B.
On fixed-width hexadecimal documents it averages residual activations by count
and uses PCA/Fourier analysis. Periodic modulo-8/4 structure can occupy nearly
prose-orthogonal planes; PCA can mix those subspaces. Qwen3-8B combines a linear
count component with modulo structure rather than sharing identical geometry.
In Gemma, ablating period-8/4 planes across layers 6–36 reduces periodic newline
predictions on variable-width hex. Controls retain a top-ten-PC prose subspace
and compare ten random four-dimensional subspaces; single-character-tokenized
alphabetic strings probe positional explanations. Fixed-width effects are weaker.
This is layer/distribution-dependent targeted evidence, not universal geometry.
[Periodic structure](https://simplex.pub/character-counts/#sec:hex-periodic-structure),
[interventions](https://simplex.pub/character-counts/#sec:periodic-ablations).

Our inference: a similar UAH study needs an independently labeled task variable,
matched contexts and a prediction under intervention. Plotting average vectors
for skill names would not reproduce the paper's measurement. Changes in wording,
tokenization, position or document family can alter apparent geometry; near-miss
contrasts must vary those without changing the target task variable. The live
primary page was inspected through a bounded source child; immutable page/code
revision and numerical reproduction were not established. Simplex is the
publication's name, not evidence that the present AB regions are simplices.

## Graph distances and neural geometry are different objects

The current reference graph uses **undirected, unit-weight shortest paths** over
the 36-object connected component of a 47-record catalog. Declared edges retain
their semantic direction in the registry; the display distance discards it.
Classical MDS forms `B = -0.5 J D² J`, with `J` centering the distance matrix,
then uses three leading eigenvectors scaled by square roots of positive
eigenvalues. This is a spectral Euclidean approximation, not a learned neural
manifold, geodesic measurement on an activation surface or graph-Laplacian mode.

The [existing residual check](RESIDUAL-CHECK.md) finds 12 negative eigenvalues,
12.515% absolute spectral mass there, 69.740% of positive mass in three axes,
and graph-distance/layout stress 0.211134. A smooth fill between displayed points
does not validate feasible intermediate programs. Missing declarations remain
missing; a display-only band is not a measured embedding.

PCA in this study summarizes 384-dimensional normalized MiniLM **catalog-text**
vectors. It does not observe the acting planner's internal state. Its leading
variance directions need not be causally relevant to any decision. PCA/MDS
eigenvector signs, and bases in degenerate subspaces, are arbitrary. In the
row-vector similarity `x @ R * s + t`, allowing `det(R)=-1` absorbs basis
handedness. Requiring `det(R)=+1` is a coordinate convention absent an external
orientation. A basis flip can change a proper-fit residual without changing the
underlying geometry. Low Procrustes error is descriptive correspondence, not
semantic equivalence, task competence or a promotion threshold.

The local note [O2-GEOMETRY](O2-GEOMETRY.md) preserves the original Workbench
point/curve/surface definitions. Those are frame-relative modelling proposals,
not a dimensional law assigning every AB1 one neural dimension and every AB2 two.
The original source is [Workbench e76ba7e](https://github.com/juanbendek-aily/Neural-Wokbench/tree/e76ba7eafbd90f9ed239a65f741d2598ecd033cb).

## Retrospective numerical audit: fixed 0.25 child contribution

### Frozen rule and grouping

The existing rule replaces a parent's normalized text vector by the normalized
sum of 0.75 times that vector and 0.25 times the mean of its declared children's
vectors. Leaves retain their vectors. We did not search weights or choose a
coefficient after this audit. Each arm fits its PCA and O(3) similarity only on
its calibration objects. Graph layout remains fixed and contains all objects.

The new grouping was fixed before this run: **leave each of the 24 existing
catalog categories out**, without filtering small or unfavorable categories.
Each of 36 objects is scored once out-of-category. The original 24/12 split is
also reproduced, not replaced. For each split, 32 seed-41 controls permute child
identities within native AB level, preserving the parent's level-specific slot
counts. No new encoder/model or dataset was selected.

This is transductive layout analysis: a calibration parent's features can include
a held-out child's known description, and the target graph contains the edges
used to construct the mixed descriptor. It does not test unseen edges, new
task families, real outcomes or discovery. Using these scores to validate those
same composition edges would be circular.

### Results

Distances are RMS Euclidean errors in graph-layout units, not coordinatewise
RMSE or task-effect error. Positive percentages mean lower RMS with the mix.

| Evaluation | Text only | Fixed child mix | Interpretation |
| --- | ---: | ---: | --- |
| Original 12 held-out objects | 1.919987 | 1.812660 | 5.59% reduction; 10/12 objects closer. Original text RMS reproduced within 7e-8. |
| Category-held-out predictions pooled over 36 objects | 2.132086 | 2.021710 | About 5.18% reduction; 29/36 objects closer. |
| Categories with lower RMS | | 20/24 | Four categories worsen; this is not a success-rate estimate. |
| Category-relative reduction, median | | 5.57% | Category-unweighted; range −22.95% to +25.03%. |

| Held-out category | n | Text RMS | Mix RMS | Relative reduction | Shuffled-child median RMS |
| --- | ---: | ---: | ---: | ---: | ---: |
| attention | 1 | 2.827832 | 2.456089 | +13.15% | 2.638676 |
| attention_dispatch | 1 | 3.587976 | 3.247950 | +9.48% | 3.593461 |
| attention_grounding | 1 | 3.795580 | 3.578086 | +5.73% | 3.703623 |
| attention_validation | 1 | 3.579214 | 3.258832 | +8.95% | 3.483561 |
| communication | 1 | 1.698913 | 1.585953 | +6.65% | 1.700814 |
| communication_grounding | 1 | 2.897693 | 2.740926 | +5.41% | 2.868931 |
| embodiment | 1 | 0.391448 | 0.297213 | +24.07% | 0.341490 |
| grounding | 1 | 1.943386 | 2.054965 | −5.74% | 1.941371 |
| manipulation | 3 | 0.533756 | 0.656246 | −22.95% | 0.643381 |
| motion_dispatch | 1 | 1.040274 | 0.780055 | +25.01% | 0.986137 |
| motion_validation | 2 | 1.944336 | 1.884103 | +3.10% | 2.017612 |
| navigation | 3 | 1.565366 | 1.349818 | +13.77% | 1.602648 |
| navigation_dispatch | 2 | 1.985377 | 1.897222 | +4.44% | 1.864012 |
| navigation_grounding | 1 | 1.400414 | 1.361277 | +2.79% | 1.389404 |
| navigation_planning | 1 | 1.808846 | 1.493368 | +17.44% | 1.722149 |
| navigation_validation | 1 | 2.306998 | 2.272902 | +1.48% | 2.319886 |
| perception | 4 | 1.366712 | 1.339861 | +1.96% | 1.387231 |
| perception_control | 2 | 2.378873 | 2.542469 | −6.88% | 2.442669 |
| perception_state | 2 | 2.509787 | 2.286759 | +8.89% | 2.575584 |
| perception_validation | 1 | 1.328515 | 1.040597 | +21.67% | 1.406412 |
| planner_dialogue | 2 | 3.624958 | 3.528082 | +2.67% | 3.619092 |
| social_hri | 1 | 2.050524 | 2.021749 | +1.40% | 1.841864 |
| social_motion | 1 | 0.624817 | 0.468455 | +25.03% | 0.492925 |
| validation | 1 | 1.015955 | 1.016497 | −0.05% | 1.094421 |

**Uncertainty and dependence:** 16 categories are singletons. Calibration sets
overlap, graph sites share edges, and the same 36 descriptions informed earlier
analyses. The range above describes sensitivity, not a confidence interval. No
i.i.d. object bootstrap or calibrated significance claim is supplied. Shuffled
child controls are diagnostics; with 32 samples, a plus-one tail floor is 1/33.
Correct membership does not beat every sham/category comparison. New task-family
holdouts and owner-labeled outcomes are still required.

### Reproduction, cost and provenance

[audit_child_mix.py](audit_child_mix.py) reuses the existing pinned encoder and
alignment helpers. [CHILD-MIX-ROBUSTNESS.json](CHILD-MIX-ROBUSTNESS.json) contains
all splits, IDs, errors, control summaries, timing and dependency hashes.

```sh
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 python \
  docs/research/o2-nao-atlas/audit_child_mix.py \
  docs/research/o2-nao-atlas/index.html model.onnx tokenizer.json \
  --nulls 32 --output docs/research/o2-nao-atlas/CHILD-MIX-ROBUSTNESS.json
```

Use NumPy 2.5.5, ONNX Runtime 1.32.0 and tokenizers 0.23.3. The script enforces
the frozen study JSON, model and tokenizer hashes. The MiniLM export revision is
`751bff37182d3f1213fa05d7196b954e230abad9`; this is offline encoder inference,
not a live acting-model/provider call or training. The inspected host is a Ryzen
5 5600H, 12 logical CPUs. One observed run encoded 36 descriptions in 0.227 s
and completed analysis in 0.892 s (25 split evaluations, 32 controls each).
Timings are process-local wall times on this host, not a benchmark, GPU estimate
or full workflow cost. No dollar charge is inferred. Reproduction varies timing
fields; numerical comparisons remain deterministic under the pinned environment.

Two local encoder passes were performed during this audit (36 descriptions each,
72 single-description forward passes total). The category and shuffled controls
reuse those vectors: each run performs 850 small PCA/alignment fits, not 850
language-model generations. No candidate tool program or NAO task was executed.

The immutable embedded-study SHA-256 is
`30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d`.
It retains the original frame revision despite later local correction previews.
Re-encoding corrected labels would define a new study and must not be silently
mixed into this result.

## A proposed causal end-to-end study

1. **Freeze families and blindness.** An environment owner defines task effects,
   unsafe outcomes and distinguishable states before mechanism discovery. Split
   by task/source/template family and temporal cutoff, not random paraphrase
   alone. Keep the final evaluator and withheld examples inaccessible to the
   miner, prompt author and candidate selector. An independently owned evaluator
   scores anonymized arms; known impossibility of blinding is disclosed.
2. **Trace-only first.** Establish a fixed candidate portfolio, a strong selector,
   independent acceptance and recovery. Compare the original trace-only system,
   the newly informed trace-only system, an atlas signal and shuffled/mismatched
   signals. Include the cheapest adequate rules/telemetry baseline. Match allowed
   effects and end-to-end resource caps; count failed probes, tuning/discovery,
   prompt tokens, tool calls, retries, verification and latency separately.
3. **Separate prompt-time and internal interventions.** Changing descriptions or
   schema wording tests presentation; it is not a neural intervention. Capture
   the acting policy at a prespecified layer/token and time before selection,
   with matched history and state. Prediction on held-out contexts tests a local
   signal; targeted ablation, interchange or rescue with no-op/random controls
   tests a proposed mechanism. Match subspace dimension and intervention norm;
   retain off-target effects. A decoder/candidate pool change is a separate arm.
4. **Track the full chain.** Record task/frame/registry/binding and model lease,
   prompt/schema hashes, effective checkpoint/tokenizer/adapter/runtime/precision,
   hook, token offsets, tensor hash, split, RNG policy, candidate validity and
   admitted/selected/executed status. Join actual owner receipts and deterministic
   acceptance, including rejection, timeout, cancellation and unknown settlement.
   An activation or a model's claimed reasoning never substitutes for this join.
5. **Test refinement consequences.** Compare an owner-authored frame and a
   quarantined nominated change. Hide the candidate edge/label from discovery
   targets when testing edge discovery. Refit local profiles only on discovery;
   do not revise an immutable compiled task mid-run. If the new distinction does
   not change valid owner-verified outcomes or useful choices beyond wording and
   cost controls, do not promote it into the common environment ontology.

No fixed effect size, noninferiority margin or final sample size is invented
here. Owners must preregister them, the failure ceiling and stop rules before
confirmatory data. A null should retain the cheaper method and its counterevidence.

## Promotion, history and irreversible effects

Frame-level corrections and model-specific advisory overlays are different
artifacts. Record each candidate's source revision, preconditions, intended
effects, failure/cancellation behavior, counterexamples and expiry. Replay,
adversarial/counterexample checks, disjoint holdout, provenance, independent
owner review and rollback must pass before an authorized future version becomes
eligible. The model cannot register its own object or grant itself wider control.

An owner can revoke a promoted mapping for future tasks and restore a prior
version. That does not erase historical traces, retroactively change prior
acceptance, or undo an irreversible physical effect. Tests for irreversible
effects belong in sandbox/replay until separately authorized. Terminal settlement
and fresh admission precede any eligible successor operation; a timeout or ACK
alone is not settlement. No new runtime state machine or publication is proposed
by this note. NAO H2 qualification and later H3/H4 gates remain distinct.

## Status and next discriminating result

This pass produced a source-linked note, one offline fixed-coefficient audit and
its results. It did not observe acting-policy NAO activations, run a robot, train
a model, alter an owner registry or demonstrate autonomous frame refinement.
The next useful result is whether a versioned, owner-reviewed distinction
improves held-out task outcomes relative to the newly informed, equally budgeted
trace-only comparator, with its causal interpretation assessed separately.
