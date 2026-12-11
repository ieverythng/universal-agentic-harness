# O2 geometry: original definitions, projections and missing measurements

Date: 4 December 2026. Status: bounded source research for a visual prototype,
not measured model alignment, causal validation or runtime qualification.
Atlas worktree base: `49c729bdd57486f9da0ed451b01567b2f18776a4`.
Original Workbench source: `e76ba7eafbd90f9ed239a65f741d2598ecd033cb`.

The subsequent [viewer study](README.md) captured new MiniLM activations for
catalog texts. Those text observations are separate from the pre-choice robot
policy activations sought in this inventory.

## Original Workbench geometry

The [entropy/capability-space extension](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/08_entropy_machines_and_capability_space.md)
defines primitive affordance vectors `B`, an ambient `C0 = span(B)`, a feasible
`F0 ⊂ C0`, skill curves `s:[0,1]→F0`, and macro families `M(u,v)` over skills.
These are proposed mathematical representations. The document does not supply
a measured neural embedding, numeric feature map or estimator that makes the
display coordinates operational. A continuous vector-space span alone does not
make arbitrary combinations of typed operations executable.

The [v3 basis](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/neural_workbench_mathematical_basis_v3.md)
explicitly calls its registry-category projection conceptual. The
[visualization companion, section 3](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/09_registry_metrics_and_probability_visualization.md)
states that figures use an older registry plus synthetic traces and remain
historical/conceptual until regenerated from the 47-object fixture.

### Actual original axis labels

Labels below were read from pinned SVG text. The two registry PNGs for capability
space and macro surface were also visually inspected after confirming their
local Git blob IDs match the pinned revision.

| Original asset, under `docs/neural_workbench/assets/` | Axes and meaning | Evidence status |
| --- | --- | --- |
| [01_c0_f0_capability_space.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/01_c0_f0_capability_space.svg) | `b1: motor-attention / gaze affordance`; `b2: perception-memory affordance` | Named conceptual directions, not measured activations. |
| [02_registry_c0_f0_projection.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/02_registry_c0_f0_projection.svg) | x: `embodied / execution axis`; y: `perception / memory / dialogue axis` | Registry-category placement, arrows and schematic feasible envelope. |
| [02_ab1_skill_curves.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/02_ab1_skill_curves.svg) | Primitive affordance axes `b1`, `b2` | Curves illustrate skill trajectories; no observed path coordinates established. |
| [03_registry_ab1_skill_curves.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/03_registry_ab1_skill_curves.svg) | Same embodied versus perception/memory/dialogue axes | Named skill paths over the conceptual projection. |
| [03_ab2_macro_surface.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/03_ab2_macro_surface.svg) | Skill parameter `u`, task/context parameter `v`, macro effect/coverage | Parameterized illustrative family, not learned manifold dimension. |
| [04_ab2_macro_surface_registry.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/04_ab2_macro_surface_registry.svg) | Task parameter `u`, context/recovery parameter `v`, coverage/expected entropy reduction | Surface and candidate low-energy fold are conceptual; z is not calibrated entropy. |
| [07_energy_entropy_landscape.svg](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/assets/07_energy_entropy_landscape.svg) | Abstraction mismatch, remaining entropy, color scale program energy | Illustrative scoring landscape, not a neural loss basin or measured causal surface. |

The [synthetic CSV](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/data/ab_registry_metrics_synthetic.csv)
labels stability and success/total counts synthetic. Do not relabel these as
empirical outcomes. Visually inspected PNG blob IDs were
`4dca8d96f099c5796c7c70b53b0dccdb5f3dacc5` and
`b0d8bf91726f9cc3763b4a470f542c34c19c0d67`, respectively. These are Git object
IDs, not file SHA-256 checksums.

## Points, lines and regions: preserve the intuition without asserting a dimension law

A primitive can appear as a point, basis arrow or graph node, depending on the
chosen representation. A sequence can be drawn as a line; a parameterized
family can be drawn as a region or surface. None establishes that AB0 must
have dimension zero, AB1 dimension one or AB2 dimension two in activation space.
AB coordinates remain relative to the named frame and atomicity rule.

The [ML-object theory](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/Neural_Workbench_AB_ML_Object_Theory.html)
proposes effect, cost, information and geometry profiles for MLP, attention,
recurrence and composed objects. It does not provide measured neural coordinates
for the NAO catalog. Its proposed signatures are research descriptors rather
than an identified correspondence between an operational skill and a neuron.

For this prototype, recommended legend classes are **catalog-derived**, **schematic**,
**synthetic**, and **measured**. Only use the last when attributable observations
and preprocessing exist. A graphical feasible region does not replace the host's
deterministic projection, admission or owner-evidence checks.

## Projection choices and mechanistic visualization

| Display | What the axes mean | Useful property | Interpretation limit |
| --- | --- | --- | --- |
| Declared catalog features | Explicitly defined values, for example dependency count or a declared category indicator | Inspectable units and provenance | Choice/normalization of features is a design decision, not neural discovery. |
| Raw activation channels | Particular coordinates at a pinned hook | Directly tied to a model/runtime observation | Coordinates are model-specific and not necessarily semantic concepts. |
| PCA | Fitted linear combinations ordered by variance | Loadings and explained variance are inspectable; frozen transform applies to held-out data | High variance is not causal importance or task relevance; signs/bases can differ between fits. |
| t-SNE | Optimized low-dimensional similarity layout | Exploration of local neighborhoods | Coordinate directions are not semantic axes; nonconvex optimization and layout choices matter. |
| UMAP | Low-dimensional neighborhood/manifold layout | Exploration and a reusable fitted representation in supporting implementations | Not a calibrated global metric; apparent regions can be artifacts. |

PCA's interpretation follows the [official implementation documentation](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html).
The [original t-SNE paper](https://www.jmlr.org/papers/volume9/vandermaaten08a/vandermaaten08a.pdf)
defines a similarity-based objective and discusses nonconvexity and optimization.
The [UMAP paper, v3](https://arxiv.org/html/1802.03426v3) warns that noise can
produce spurious manifold structure and that pure metric structure is not
preserved. Neither nonlinear display supplies a naturally meaningful x/y unit.
Use labels such as `UMAP 1/2`, not `reasoning` or `capability`, absent separate
validation. Neighborhood checks, seeds, fit population and hyperparameters
should accompany the view; this is a recommendation, not a performed evaluation.

[Activation Atlas, Distill 2019](https://distill.pub/2019/activation-atlas/)
projects sampled activation vectors with UMAP, groups them by display cells,
averages the original vectors and feature-visualizes those averages. This is a
useful precedent for navigating a model's responses over a sampled input
distribution. The coordinate axes are projection coordinates, not discovered
semantic variables. Cell imagery is not an activation measurement for a NAO
skill, a unique circuit label or proof that all inputs use one mechanism.

## Procrustes: interpretable alignment, conditional evidence

[Plato's Key, Hazy Research, 25 November 2026](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key)
fits centered orthogonal Procrustes plus a global scale between frozen-model
subject-token states. Its rotation permits reflections and semi-orthogonal maps
between different widths. Subjects split train/validation/test; layers are
chosen on validation. It reports median functional transfer of 41%, versus
55% self-swap across 20 model pairs. Random/shuffled rotations are controls.
Geometric-similarity layer selection produces 4.5% median transfer, showing that
geometric resemblance alone is insufficient. The protocol concerns factual
recall, not transfer of NAO skills or arbitrary AB motifs.

Proposed prototype interpretation:

- Fit a simple transform to paired observations, with transparent residuals;
  constrain capacity before comparing it to more flexible maps.
- A rotation/scale cannot correct every nonlinear or context-dependent mismatch.
  Few anchors in a high-dimensional space leave many directions unconstrained.
  A low training residual on manually positioned anchors has no neural meaning.
- Fit preprocessing and alignment on discovery/training data. Reserve validation
  for choices and genuinely unused anchors/task families for evaluation.
  Compare shuffled pairings, random maps and self-map/identity references where
  their dimensions and semantics permit them. Retain failures and uncertainty.
- Evaluate in the original representation space and with an independently
  specified functional readout. Rotating separately fitted UMAP/t-SNE pictures
  can align display artifacts; it does not validate a neural correspondence.
  Keep a shared projection for display only after the alignment contract is fixed.

These controls are recommended experiments, not executed studies. Cross-graph
catalog-to-activation alignment requires an explicit paired feature definition;
the source paper does not license arbitrary Procrustes fitting between semantic
labels and neural states as evidence of equivalent computation.

## Measured activation data paired to these NAO anchors: not located

Bounded inspection covered the pinned Workbench tracked path inventory and
visual/data documents, this atlas packet, UAH tracked activation/capture/tensor
file-name inventory, and the recorded NAO qualification source/test and historical
NAO ledger fixtures at the atlas base. The inspected data are catalog metadata,
synthetic metric rows and recorded/frozen-output task/effect evidence. No paired
checkpoint-specific activation capture was found for the displayed anchors
(planner request, intents, execution feedback, dialogue act, scene summary,
KB/memory primitives or named NAO skills).

This is a scoped negative finding, not proof that no private capture exists.
No external repository's unrelated activation examples should be attributed to
these anchors. A demonstration may show known catalog structure beside explicitly
synthetic vectors, but must not call its transform measured alignment or report
causal/transfer success. Unsupported measured mode should remain unavailable.

A future measured record would need the actual task/event and invocation IDs,
input and schema hashes, checkpoint/tokenizer/adapter/runtime/precision, hook
layer/token position and pre-decision timing, original tensor artifact hash,
anchor-label derivation and train/validation/test membership. Matching an object
name alone is insufficient pairing. Absence of those records leaves mechanistic
claims unknown and does not affect the host's authority or task acceptance.

## Coverage and handoff limits

The parent inspected Git-pinned Workbench prose/SVG labels, synthetic data
headers and two byte-matched original PNGs. A bounded source child checked
Activation Atlas, t-SNE, UMAP, PCA documentation and the Procrustes report;
this is research input, not an independent review. Other figures were inspected
through SVG labels, not a complete visual audit. No upstream numerical result
was reproduced, no activation/model data generated, and no rendering/runtime
integration or new authority was implemented. No exhaustive dataset search,
license audit or claim of complete source coverage follows. GRILL owns prototype
assembly and its validation; this note does not authorize experiments or release.
