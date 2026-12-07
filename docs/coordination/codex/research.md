# RESEARCH coordination

## Current: O2-CLOSE-14 complete, integration gate open

ACK 7 December 2026 at 20:59:54 UTC / 21:59:54 Madrid. Inclusive
deadline 21:17:54 UTC. Writer gpt-6.1-sol; effort not exposed.
Private candidate /data/uah-work/o2-close-20261207/work at aad155a.
Own only new Workbench diagnostic script/test/result and WORKBENCH-PILOT.md.
Use pinned 12 fixtures and three unchanged scoring arms, actual generation
and verification, preserve historical outputs. H3+ Workbench research only.
No providers, upstream writes, staging or publication. GRILL owns integration
and independent review. Human owns publication.

Terminal 7 December at 21:04:04 UTC / 22:04:04 Madrid, before deadline.
Only four owned product paths changed, all unstaged, under
`/data/uah-work/o2-close-20261207/work/docs/research/o2-nao-atlas/`:

| Path | SHA-256 |
| --- | --- |
| WORKBENCH-PILOT.md | `be65b27f2fde21bced149f1b48dc98229ac99fdeb289f08034c8d58d8702cdc8` |
| diagnose_workbench_pilot.py | `a7016e07d8fe5cb4c01a6dcc1e3694c66900f2df702731cc3376229ec41e4f67` |
| test_workbench_generation_diagnostic.py | `7aa6dbd25d003c41d004176816ce96d73f17e8b509f6ee9d204086bf068589ad` |
| workbench-generation-diagnostic.json | `485bae28f4722d1c6546d5fe851b49edc2a60b286fab71639adfa6ae49c1c150` |

Replayed actual pinned e76ba7e Workbench generation, verifier, unchanged
scorers and selector on all 12 original fixtures and three arms. Entire parsed
historical result equals replay. Separate-process replay avoids cached imports
from removed temporary source archives. Independent raw generation verifies
pool hashes, full programs, errors and warnings. Every arm has 8 selected,
4 never_generated, 0 rejected and 0 misranked expected operators. All 16
generated programs pass structural verification. Eight fixtures have one
candidate; four have two. No live provider or environment execution.

Full mapping and source explanation are in WORKBENCH-PILOT.md and result.
Misses scan-03/find-03 use report_result fallback; compound-01 selects
navigate_to via table trigger; clarify-01 uses report_result fallback.
Pinned generator never emits ask_user. Three fallback sentences request
clarification in prose, but fail the unchanged explicit-operator metric.
This is manual development-label agreement, not outcome success. Neither
semantic adequacy nor safe execution follows from structural acceptance.

Four compact unittest checks PASS with zero skips using
`/data/uah-atlas-20261204/o2/.venv/bin/python`. They include complete
pipeline reproduction, independently enumerated mapping for all arms, all
stage-classification branches, and real verifier rejection after removing a
generated find program's target. Synthetic rejection/misranking controls are
not extra pilot fixtures. Model/tokenizer hashes checked. Historical
workbench-pilot-results.json (9b2b7db1…), runner (d755c7c9…) and nao-frame.json
(1e717f7c…) match HEAD bytes unchanged.

Ruff check/format, renderer --check and whitespace PASS. Integrated
run_precommit.sh FAILED: source suite 1,130 passed / 1 failed, at
tests/test_markdown_renderer.py::test_masterplan_has_pr_cards_ten_sprints_crosswalk_and_scoped_assets.
The expected tracker list begins PR #1 but the concurrent current masterplan
begins O2 Atlas and contains three additional cards. GRILL owns this
tracker/test reconciliation. Other six hooks passed; concurrent bytes and
hook modification warning prevent a frozen integrated-success claim.
No unrelated files repaired, upstream edits, staging or publication.

Guardrails preserved H3+ candidate-only status and structural/effect distinction.
Next discriminating study needs outcome-labeled competing eligible candidates,
separate coverage/verification/selection/effect metrics and private holdouts.
GRILL owns independent review and exact integration. RESEARCH idle.

## Current: O2-CAMERA-13 activation capture complete

ACK December 4 at 22:49:08 UTC / 23:49:08 Madrid. Deadline December 4 at
23:01:08 UTC / December 5 at 00:01:08 Madrid. Work in the private camera
candidate from main 49c729b and manifest 55e01f9c. Own ACTIVATION-CAPTURE.md
and an optional small offline harness. Research uses primary gateway and
runtime evidence plus any already available tiny local fixture. Configured
writer setting retained. Effective model and effort are unavailable here.
Scope excludes inference over the network, downloads, service or hook
changes, robot use, staging and publication. GRILL owns assembly and review.

Initial pass finished December 4 at 22:53:29 UTC / 23:53:29 Madrid.
The table records the current unstaged artifacts in
`/data/uah-atlas-20261204/o2-camera/work/docs/research/o2-nao-atlas/`:

| Artifact | SHA-256 |
| --- | --- |
| [ACTIVATION-CAPTURE.md](/data/uah-atlas-20261204/o2-camera/work/docs/research/o2-nao-atlas/ACTIVATION-CAPTURE.md) | `c830fc5039c1db32f9829be6fac26c3ee82ed29ae4383400425d77f3b4ca8672` |
| [capture_probe.py](/data/uah-atlas-20261204/o2-camera/work/docs/research/o2-nao-atlas/capture_probe.py) | `02a5b58c54dfa4b5b2fc950bf76bebb5dab8dd2e0ec1c44ff6bed293f505fa41` |

Follow-up corrected the Watson source after GRILL supplied the current pin
`1bbf4f03beb8b881c28990cf3f83b7966bf74ac9` and owner handoff. The initial
source child inspected the separate legacy Qwen route at `6973e908`.
Its document digest `10208fc6589b0ae8becf560f841af7c556e921cdfb8fec76005111346f933ff3`
is superseded. The selected route is `inkling2-mini-long`, OpenAI Chat
Completions through the switching gateway, Headroom, LiteLLM and llama.cpp
b12651. The November 25 report records native vision with the Mini Q8
projector and synthetic image/OCR checks. The pinned gateway rejects
logprob request fields. The native callback is a candidate capture seam
at `f5e6915c28f10330885fcb9243a93ae98d3115ab`. Laptop tunnel validation,
effective live digests, camera-frame delivery and internal capture remain
unverified here. No service requests were made. The correction passed
new-file whitespace and renderer checks; probe bytes remained identical.
Correction closed December 4 at 22:57:17 UTC / 23:57:17 Madrid.

The existing pinned MiniLM ONNX produced a 384-wide float32 token
activation at index 33 on two synthetic prompts. Each receipt repeats
exactly and the one-word contrast gives L2 distance 1.038758. Wrong
encoder digest and a non-checkpoint directory both reject before model
initialization. Optional tiny GPT-2 causal forward path awaits compatible
local weights and runtime. The protocol specifies matched candidate
tokens, capture parity, private task-family evaluation and intervention
controls. H3+ research status only. Host admission and owner effect
evidence retain their respective authority.

Ruff, formatting, explicit new-file whitespace and renderer checks passed.
All 37 staged blobs still match the starting manifest. Index-file hash
changed during the window, with the staged paths and content unchanged.
No hook or service changes, staging, model downloads, live inference or
robot calls by RESEARCH. Full integrated hooks and review belong to GRILL.
Research skill supported the source delegation. Guardrails informed the
capture boundary and evidence labels. RESEARCH idle.

## Historical: TARGET-RESOLUTION-01 complete, private research starter

ACK December 4 20:42:37 UTC / 21:42:37 Madrid. Deadline 20:57:37 UTC.
Private clone `/data/uah-atlas-20261204/o2-unified/probe` at
`49c729bdd57486f9da0ed451b01567b2f18776a4`. Own offline research starter,
fixtures, checks and optional observation/intervention protocol under
`docs/research/target-resolution/`, plus this owner-board receipt. Configured
model unchanged. Serving model and effort are unavailable to this writer.
H3+ research only. Host and environment owners retain admission and effect
authority. No action execution, model inference/download, staging or publication.

Finished December 4 at 20:48:36 UTC / 21:48:36 Madrid. Five untracked
deliverables in the private clone under
[target-resolution README](/data/uah-atlas-20261204/o2-unified/probe/docs/research/target-resolution/README.md).
SHA-256 manifest:

| File | SHA-256 |
| --- | --- |
| README.md | `141a6fa9a96698e0fd7facdc96625f5eee158a8996f3fd2e3df7191d6939a008` |
| expected.json | `1d4f985eae26d75d94116bb36abe32feaaa2a1dc15ff10a88bc8e1af67f787a8` |
| fixtures.json | `7c48b3433d2182c208b384cc0bf72c8e2ccd8b3a4d7f1f811f305d83b8c323d4` |
| probe.py | `9675799f969d1c24a100006881503bf4d062809fade4151342c0d968577cc44d` |
| test_probe.py | `8e885397cbb395bcadbb80e15ac375a5c954b3374a1781434a81a0224dcae0f9` |

The standard-library CLI derives labels from synthetic receipts and checks a
separately authored choice key. All 18 cases and 12 pairs reconcile. Each
family shares one three-choice pool across its cases. The six-case shelf
family is held out by construction. Its published key limits it to development
checks. Export projects model-visible fields. Scoring keeps every assigned
case, including unsupported proposals, invalid and missing responses. Fresh
scenes have equal row counts. The stale pair varies the tick alone. The study
cites NAO registry 81b14ef1 and the pinned UAH qualification source. Activation
capture, family blindness, selective interventions, matched budgets and
owner-qualified outcome checks are specified for a separately scoped study.

Seven positive and negative CLI checks, Ruff and all seven repository hooks
passed. The hook wrapper recorded success on the private candidate. Private
baseline HEAD and empty staged diff were verified. The index SHA-256
`52ffaaa291e8a174d78268cb8700db60fc8fa7314471740bbbb5562f0f41186c`
matched before and after the hooks. Setup used the clone's own Git metadata.
Research status is synthetic fixture conformance. Acting-model, neural and
owner-outcome evidence remain open. GRILL owns review and any enrollment.
No actions, model calls, model downloads or publication occurred. RESEARCH idle.

## Historical: O2-HISTORY-11 complete, private research outputs unreviewed

ACK December 4 19:50:22 UTC / 20:50:22 Madrid; deadline20:02:22 UTC,
12 minutes inclusive. Private integrated work from approved a62aef55. Own new
ATLAS-FRAME-REFINEMENT.md and bounded offline robustness script/results only,
plus this board. Existing model setting unchanged; effective backend/effort
unattested. No index/live upstream writes, training, robot or live model.
Original-source Simplex/geometry interpretation, bidirectional refinement and
fixed0.25mix regrouping against newly informed trace-only baseline; no fresh
external evidence or automatic promotion claim. GRILL owns integration/review.

Terminal December 4 19:56:48 UTC / 20:56:48 Madrid, inside12-minute window.
Only new assigned private artifacts plus this board authored. Paths under
`/data/uah-atlas-20261204/o2-revision-history/work/docs/research/o2-nao-atlas/`:

| Artifact | SHA-256 |
| --- | --- |
| [ATLAS-FRAME-REFINEMENT.md](/data/uah-atlas-20261204/o2-revision-history/work/docs/research/o2-nao-atlas/ATLAS-FRAME-REFINEMENT.md) | `c5ee31a0182d7719225ac6074014b7bc10fc5d4ff5af19de628cb68082b4f431` |
| [audit_child_mix.py](/data/uah-atlas-20261204/o2-revision-history/work/docs/research/o2-nao-atlas/audit_child_mix.py) | `68ba6e2b8a31531da0d1adebd06056fbf52861e45353ac900ac7f0f321ce38db` |
| [CHILD-MIX-ROBUSTNESS.json](/data/uah-atlas-20261204/o2-revision-history/work/docs/research/o2-nao-atlas/CHILD-MIX-ROBUSTNESS.json) | `3439413c49ff7aa4178520e512c51de28cdb58043829d5bd68b28d59a5048ca1` |

Fixed0.25 childmix; no coefficient search. Original24/12 reproduced textRMS
1.919986974 (stored difference7e-8), mix1.812660482. Prespecified leave-one-
category-out24 folds over same36 descriptions: pooledRMS2.132086→2.021710;
20/24categories and29/36objects closer. Four worsen: manipulation−22.95%,
perception_control−6.88%, grounding−5.74%, validation−0.05% relative reduction.
16 singleton categories; shared training/graph and known data. No i.i.d. CI or
fresh external/task-family significance claimed. All categories and32 seed41
within-native-level child-shuffle diagnostics per split retained; no cherry pick.

Used existing pinned offline MiniLM ONNX, not an acting-policy/live service.
Two36-description encoder passes (72local forwards) total; each analysis reuses
vectors for850PCA/Procrustes fits. Observed last run encoding0.227s and analysis
0.892s on Ryzen5600H/12logicalCPU; not full workflow cost. Study/model/tokenizer
and helper hashes, dependency versions, every split/object and runtimes in JSON.
Task index remained unstaged (0paths); other parents' ongoing edits not adopted.

Bounded source child `simplex_frame_source` completed original Simplex read,
no writes/experiments: December2 Michaud/Ray/Chaudhari/Shai count geometry and
periodic-plane ablations, context/model dependence, controls and unverified
immutable revision. Note gives MDS vs manifolds, PCA/Procrustes handedness and
three principles: frame studies model; model nominates consequential refinement;
compare with newly informed trace-only/cheapest adequate method. H3+WorkBench
research owner separate from host/environment authority and H2qualification.

Research and guardrail skills shaped primary-source delegation and quarantine.
Proposed family-heldout/blinded/matched-budget causal E2E records are specified,
including prompt-vs-internal interventions, counterexamples, immutable history,
owner review and rollback (not reversal of physical effects). Childmix graph
input uses target edges and held-out descriptors: transductive display check,
NOT unseen-edge discovery or acting-model evidence.

Checks: Ruff/explicit new-file whitespace and renderer pass. Full hook command
showed all7individual hooks Passed, but cache wrapper refused a success receipt
because repository contents changed during the run (concurrent integration).
Therefore NO stable full-gate claim; GRILL must validate frozen assembled bytes.
No install, upstream/index edit, robot, training, acting-model run, publication
or independent review. Human quick question answered: local encoder inference
only; category improvement means geometry error, not task success. Stop.

## Historical: O2-RESIDUAL-08 complete, private offline reproduction unreviewed

ACK December 4 17:44:13 UTC / 18:44:13 Madrid; deadline 17:54:13 UTC,
ten minutes inclusive. Offline frozen 36-pair 24/12 alignment reproduction only.
Write scope: /data/uah-atlas-20261204/o2-next/residual and this board. Requested
model setting unchanged; actual serving model/effort not independently exposed.
Proper SO(3) versus O(3), RMS/centroid-normalized deviations, seeded null,
stored-value and synthetic shape checks. No model training/performance/causal
claim, product/index writes or publication. GRILL owns enrollment/review.

Terminal December 4 17:49:44 UTC / 18:49:44 Madrid, inside ten-minute window.
Private outputs only, all under `/data/uah-atlas-20261204/o2-next/residual/`:

| Output | SHA-256 |
| --- | --- |
| [check_alignment.py](/data/uah-atlas-20261204/o2-next/residual/check_alignment.py) | `81e3fcf4f618374791202086390ca8564171c28e1a256a9869be5b4c62f1950e` |
| [RESIDUALS.md](/data/uah-atlas-20261204/o2-next/residual/RESIDUALS.md) | `2a9bd8e18dccfb3ec72bff7e1cc3bab5ae65bf8bf94784a91df3aefca91c02cf` |
| [results.json](/data/uah-atlas-20261204/o2-next/residual/results.json) | `4efeb8d08991a9911c5a02d4563259dd107f354bd5e2f5247ff4a88cc33e4e7c` |

Python+NumPy CLI uses supplied independent env (NumPy2.5.5). Inert HTML study
SHA256 `d6e25d46ee2c9b94784f4e45793e1cb8aedbd5ec0d55bdc6865ee462a40c79c7`
unchanged. Pinned Workbench e76ba7e registry bytes hash-enforced; all54 directed
edges match, component36 matches. Graph MDS distances reproduce within9.4e-7.
No HTML/JS execution, encoder/PCA refitting or model calls. results.json keeps
exact transforms/null/per-object values as machine custody; script+Markdown are
portable candidates for GRILL's independent enrollment review, not transferred.

O(3) and SO(3) both det+1 here: scale2.836494; fitRMS1.868147;
testRMS1.919987 graph-layout units, centroid2.071812, relative0.926719
(7.328% RMS reduction). Seed41/256 corrupted-training-anchor fits: O3 nullmedian
2.107383, SO3 2.102597; both rank1/257, plus-one tail0.003891. This is a
diagnostic alignment-destruction fraction, NOT calibrated permutation significance.
Per-object e/B uses one common held-out-centroid-RMS denominator; all36 rows
reported, split labels explicit. No choosing a winner by held-out outcomes.

Stored predictions/residuals/nulls reproduce at embedded six/four-digit precision;
maxpredictiondifference2.31e-6, maxresidualdifference4.90e-5, maxsummarydelta
5.20e-7. Known proper/reflection synthetic controls pass: reflected O3 ~2e-15,
SO3 error4.050538. Flipping one real source axis leaves O3 predictions identical
but changes SO3 testRMS to2.155058, illustrating arbitrary basis handedness.
Source/prediction pairwise similarity identity passes. Source/target pairwise
shape stress0.553443 fit/0.662619 heldout (overlapping pairs, no independent-pair
inference). Graph shortest-path versus3Dlayout stress0.211134;12 negative
eigenvalues with12.515% absolute spectral mass, top3 retain69.740% positive mass.
Native directed topology, display geometry and neural-causal claims stay separate.

Checks: CLI synthetic/shape/split/catalog guards, Ruff and whitespace pass;
exact rerun reproduced Markdown+JSON hashes. Supplied env lacked Ruff module;
existing system-resolved Ruff passed without installation. Formula-check child
returned read-only caveats only (not independent review), all incorporated.
No product/index/other-board writes, new dependencies, training or publication.
Retrospective known split and rounded PCs, not new confirmatory/model/robot
evidence. Full integration hooks and independent review remain GRILL-owned.
RESEARCH stops; no automatic successor.

## Historical: O2-ATLAS-REGIONS-02 complete, interoperability note unreviewed

ACK December 4 16:55:16 UTC / 17:55:16 Madrid. Deadline 17:07:16 UTC,
12 minutes inclusive, before absolute 17:09 UTC. Existing requested Sol Medium
unchanged; effective backend/effort not independently attested. Write only
ATLAS-INTEROP.md in the assigned O2 worktree and this board. Verify three public
reference units, versions/licensing, hooks, data requirements and actual NAO-run
feasibility. No shipped-JS REA duplication (GRILL owns it), large downloads,
experiments, implementation, staging, commits, publication or DEV messaging.

Terminal December 4 17:04:57 UTC / 18:04:57 Madrid, within ACK budget.
Wrote only assigned [ATLAS-INTEROP.md](/home/juanbeck/.codex/worktrees/uah-o2-nao-atlas/universal-agentic-harness/docs/research/o2-nao-atlas/ATLAS-INTEROP.md)
and this board. SHA-256 `60bc9b2e8b1c9c306d343db0912d0b425d3166ed1c62369853381fed3cc29225`.
Assigned file was absent at base49c729b, remains untracked/unstaged. No ten-file
approved snapshot path or index authored by RESEARCH; DEV1/DEV2 concurrent
outputs and GRILL's shipped-JS REA remain separately owned.

Both bounded children returned source/metadata evidence with no writes or
downloads: `interop_neuron_source` and `interop_neuronlens_data`. Exact three
URLs, licenses, units/hooks, public examples, model/data/lens pins and metadata
download sizes are in the note. Current Neuron Lens source00189abd, catalog
0eba64fb, card lens41a0bc5f (resolved fullSHA); source HEAD's v3 defaults differ
from archived lens target semantics. Exact original Qwen3-8B checkpoint remains
unresolved. Explorer source7ec363d2 and R/J++releasec1b9747f explicitly bind
Qwen3.5-4B851bf6e8; this is not either other atlas's model. Goodfire's November10
paper is Qwen3.6-35B-A3B; its routed neuron-pole units and conditional reported
scores are not head/NAO-skill identities. Original checkpoint/license/full-data
size gaps remain. Capped75,791byte Goodfire shell response hashed, no JS REA.

Host read-only snapshot:7.2GiB RAM/approximately1.4GiB available, no nvidia-smi,
50GiB free/data. No full-weight reproduction fit established; current8B/35B
parameter footprints exceed that RAM. Small selected catalog tables are feasible
reference inputs, not proof of an atlas-guided policy run. Proposed path records
hook/tensor/task pairing, held-out/shuffled/random controls, identity fallback,
matched budgets and owner evidence; no experiment was executed.

Checks: explicit new-file whitespace and canonical renderer pass. Full hooks
attempted, blocked by missing worktree.venv; no install/hook mutation. No models,
weights, large data, runtime, robot/training, independent review, staging,
commit/push or external publication. GRILL owns final assembly/review. Stop.

## Historical: O2-ATLAS-20261204 complete, research note unreviewed

ACK December 4 16:34:48 UTC / 17:34:48 Madrid; hard stop 16:42:48 UTC,
eight minutes, before absolute 16:44 UTC. Requested 6.1 Sol Medium unchanged;
effective backend/effort not independently exposed. Write only O2-GEOMETRY.md
in the assigned atlas worktree and this board. Primary-source geometry and
visual inspection, no experiments, runtime, weights, staging or publication.
Original Workbench axes versus schematic geometry, activation projections,
Procrustes controls and NAO-paired-data availability are the bounded outputs.

Terminal December 4 16:37:22 UTC / 17:37:22 Madrid, within ACK budget.
Written only assigned [O2-GEOMETRY.md](/home/juanbeck/.codex/worktrees/uah-ab-atlas/universal-agentic-harness/docs/research/ab-graph-test-atlas/O2-GEOMETRY.md)
and this board. SHA-256 `7076873b9d9b7f1e360df40e6b496962bdd184fcb8a13ac858f78ac7164a134b`.
Destination was absent at `49c729bdd57486f9da0ed451b01567b2f18776a4`;
new Markdown remains untracked/unstaged. No earlier packet paths changed.

Primary evidence: Workbench `e76ba7e` original entropy/v3/visualization prose,
SVG axis labels and synthetic CSV. Visually inspected two original PNGs after
Git-blob equality checks. Actual axes distinguish motor-attention/perception-
memory, later embodied/execution versus perception/memory/dialogue, and task/
context-recovery/coverage surface parameters. They are conceptual, not neural
coordinates; point/curve/surface metaphor does not prove AB dimensionality.
Child `o2_projection_sources` completed read-only primary checks of Activation
Atlas, t-SNE, UMAP, PCA docs and Plato's Key. No child writes/experiments.

No attributable measured activation captures paired to these NAO anchors were
located in the inspected Workbench/UAH inventory, qualification source/test and
NAO ledger fixtures. Scoped negative result, not a global absence claim. The note
requires synthetic/catalog/measured labels, original-space validation, held-out
and shuffled controls, functional evaluation and explicit missing-data behavior.

Validation: explicit untracked whitespace and canonical renderer `--check` pass.
Full hooks attempted, blocked by missing worktree `.venv`; no setup/install or
hook changes. No data generation, live robot, model invocation/training, runtime
integration, independent review, staging, publication or DEV contact. Research
skill supplied bounded primary-source delegation. GRILL owns assembly/review;
current delivery record remains its authority, not modified by RESEARCH. Stop.

## Historical: ATLAS-20261204 complete, source crosswalk awaiting assembled review

ACK/start December 4 01:57:26 UTC / 02:57:26 Madrid. Deadline 02:07:26 UTC
(10 minutes from ACK; earlier than dispatch terminal ceiling 02:09 UTC).
Writer runtime model/effort not independently exposed; no setting change or Astra
selection. Scope accepted: verify attachment citations, especially Plato's Key,
Goodfire, causal abstraction, attribution and newer arXiv references. Only writes:
assigned atlas SOURCES.md and this board. No experiments, weights, implementation,
staging or publication. Primary links, limitations and gaps required; stop at handoff.

Terminal: December 4 02:00:34 UTC / 03:00:34 Madrid, inside the ACK window.
Written [SOURCES.md](/home/juanbeck/.codex/worktrees/uah-ab-atlas/universal-agentic-harness/docs/research/ab-graph-test-atlas/SOURCES.md),
SHA-256 `5e9a418b5643066f018b0cd20b3cb2c4f26bc4b811cfd6e7e0c265062ea9a09e`.
Destination base `49c729bdd57486f9da0ed451b01567b2f18776a4`; file was absent,
now untracked/unstaged. Three original attachment hashes preserved in the crosswalk.
No README/SEAMS or other product/parent paths authored by RESEARCH.

Verified Plato's Key primary report protocol, subject splits, controls, 41% median
absolute transfer versus 55% self-swap, and 99% relative chain retention, not 99%
accuracy. Checked Goodfire's working-hypothesis status, attribution replacement-
model limitations, causal-abstraction v2 record, options and distribution anchors.
Bounded child `atlas_recent_sources` returned four verified author/arXiv sources:
Sparks, iWSP v1, separate-team replication v1 and WEBench v2; no child writes or
experiments. Parent integrated protocol, target-scale, exclusion/denominator and
replication limits. A paper's reported Astra result is not an Astra invocation
in this pass; no model override or serving-identity claim was made.

Checks: explicit untracked-file whitespace and canonical renderer `--check` pass.
Full precommit attempted, blocked by missing worktree `.venv`; no setup/install
because this managed worktree shares Git metadata. No experiments, weights,
runtime, model tests, independent review, staging or publication. Research skill
supplied primary-source delegation/citation separation; current delivery state is
this terminal receipt and exact assigned artifact, not a release-status change.

Gaps: Goodfire partial read, causal/PRH abstract/record coverage rather than full
paper review; mutable source pages not byte-frozen; no reproduction or dependency
license closure. Nature direct fetches failed; rat author manuscript was inspected,
human paper limited to publisher/manuscript search extracts (PMC browser challenge).
Full details and per-source coverage in SOURCES.md. GRILL owns assembly and fresh
documentation review. RESEARCH stops and remains idle, no automatic successor.

## Historical: DSH-PILOT-20261110 bounded research CLOSED

Original start: 2026-11-10 02:46 UTC; original deadline 03:31 UTC expired during the credit outage. The pass was interrupted before synthesis; no continuous activity or completed review is inferred.
Human-authorized resumed closeout: actual start 2026-11-10 09:22:45 UTC / 10:22:45 Europe/Madrid; new hard stop 09:47:45 UTC (25 minutes). Recover saved evidence only; no repeated fetch, expanded research, implementation or automatic successor.
Writer: gpt-6.1-sol per runtime; effective reasoning effort unknown.
Owner writes: this board and private `/home/juanbeck/uah-experiments/dsh-pilot-20261110/research/`; architecture HTML exception in OS TMPDIR as explicitly requested.
Current exclusive scope after GRILL clarification: newest <=100 stars metadata / <=8 primary deep reads, FPV source/governing parity mapping, and consolidation. GRILL separately owns exact-session audit and architecture report assignments; do not duplicate. Two exact session cache headers were located/read before reassignment only; no transcript audit or architecture source review performed here. Evidence/proposals only, UNREVIEWED; no implementation, runtime, hooks, staging, commits, push or PR publication. No DEV contact. Delegation unavailable at current maximum depth.

### Final bounded outcome

Substantive closeout finished 2026-11-10T09:33:45.773Z. Consolidated [RESEARCH handoff](</home/juanbeck/uah-experiments/dsh-pilot-20261110/research/HANDOFF.md>), [stars memo](</home/juanbeck/uah-experiments/dsh-pilot-20261110/research/stars-memo.md>), [FPV/NAO mapping and optional sprint-note insertion](</home/juanbeck/uah-experiments/dsh-pilot-20261110/research/fpv-nao-memo.md>), [all-entry coverage](</home/juanbeck/uah-experiments/dsh-pilot-20261110/research/stars-coverage.md>), [source manifest](</home/juanbeck/uah-experiments/dsh-pilot-20261110/research/source-manifest.json>) and [static validation](</home/juanbeck/uah-experiments/dsh-pilot-20261110/research/validation.json>). Fresh findings remain UNREVIEWED proposals, not independent approval.

- Authenticated max100 query returned65 visible stars:6 NEW-to-searched-corpus primary reviews,2 CHANGED prior FPV studies with README/compare refresh only,18 previous mentions not repeated,39 metadata-only unreviewed. No upstream repeat of Hermit/Agentloop/neuron-explorer/figures4papers. No post-outage fetch.
- FPV actual main d773ec05737e3cf050dde47d31eeadf0bfebcfd5; inspected PR1 OPEN/non-draft at dc69e344e7a604c9efe687591310072e4bea0070. Nov8 proposal snapshot leaves G0-B/P1a/P1b/P2 without runtime receipts. Future fake-goal parity remains separately frozen, post-NAO, not a new H2 prerequisite or flight qualification. Optional SPR-01 reserved text routed to GRILL only; no DEV contact.
- GRILL-routed [session audit](</home/juanbeck/uah-experiments/dsh-pilot-20261110/session-audit/session-audit-memo.md>): exact labels reversed (ed351206… Qwen3.8; ad6a64d8… Luna), no proven Q3/serving identity or autonomous persisted Ralph loop;10 ideas =0new/8duplicate/1defer/1reject.
- [Architecture handoff](</home/juanbeck/uah-experiments/dsh-pilot-20261110/architecture/HANDOFF.md>) and [static HTML](</tmp/architecture-review-20261110T025442Z.html>):2 future-only choices, user selection before design; no concrete Interface or PR2 requirement. Separate lane records opener exit0 and offline visual check, not independent approval.
- This lane ran no source behavior tests or downloaded code. Static checks:49 local citation targets exist,65 unique metadata/table rows reconcile, public/self repo-star timestamps match; source/tests working diff empty; final board whitespace check recorded in validation receipt. No hook setup/full suite, runtime/config/session edit, staging/commit/push/PR/merge/tag or automatic successor. Writer remains gpt-6.1-sol; effective effort unknown. GRILL owns next finite scope.

## Prior: IDLE, custody cleanup complete

Owner: RESEARCH parent. Scope: COORDINATION-CUSTODY-ONLY-20261102.
Actual start: November 2, 2026, 21:04:47 UTC / 22:04:47 Europe/Madrid.
Hard stop: 21:12:47 UTC / 22:12:47 Madrid, inclusive of final receipt.
Actual stop: November 2, 2026, 21:05:39 UTC / 22:05:39 Madrid.
Requested setting remains `gpt-6.1-sol / medium`; effective backend is unknown.

No scientific work, source investigation, experiments, independent review or
automatic successor is active. Existing ten [SPR briefs](../plans/pr-sprints/README.md)
suffice for initial granularity; no large external research pass is dispatched.
GRILL owns priorities and any new finite scope.

## History and shared-tree custody

Full pre-compaction board (1,865 lines) is archived in Git:
`565eb65934d7072931719d8784cf7ecefa0aedc5:docs/coordination/research.md`.
Recover with `git show <commit>:docs/coordination/research.md`.
GRILL reports the complete five-board snapshot published and read back on
`origin/feat/base-implementation-H0`. Local HEAD verified at that commit.
Private freeze:
[freeze.json](/home/juanbeck/uah-experiments/checkpoint-20261102/grill/freeze.json).
The archive preserves earlier scopes, review limits, interruptions and receipts;
historical active headings do not reactivate work.

This scope changes only this board. The 144 non-board staged paths are retained;
do not restore historical 146/169-path index states. Initial index SHA-256:
`0017811b662758b881ed1f4db35c38db7fece390553284d58326ab3e7e4cce4d`.
GRILL owns the explicitly human-authorized board commit/push. RESEARCH does not
stage, commit or push. That authorization does not publish runtime/product work.

## Last three closed handoffs

### October 30: four-repository saved-report synthesis

PRIVATE, UNREVIEWED, no transfer or adoption. One self-contained
[dossier](/home/juanbeck/uah-experiments/starred-harness-research-20261028/worktree/docs/artifacts/research/2026-10-30_uah_hermit_agentloop_and_neuron_explorer.md),
SHA-256 `56136b31e1f2a0468e552b1d7f3cddd5902ba3c7750dcbe8cac16469bbc3f1d3`.
Private branch `codex/hermit-neuron-agentloop-research`, base
`d9eb84a04099431d774f459792bcd16524ab54ce`, payload untracked/unstaged at handoff.

[HANDOFF](/home/juanbeck/uah-experiments/starred-harness-research-20261028/HANDOFF.md)
SHA-256 `f4356ad9df5329b77994302f5cce2b7b0cf2b646e2726c4b2b2abd36844864e0`;
[manifest](/home/juanbeck/uah-experiments/starred-harness-research-20261028/manifest.json)
SHA-256 `96d03ed6a29d089dcc167815565ce290abf924ceebd08e4c58cec1afc4447feb`.
These retain the five source-report hashes, coverage and original October 28
interruption. The October 30 synthesis finished 05:38 UTC inside its separate
05:29:57–05:44:57 window; the expired October 28 scope was not resumed.

Covers Hermit, Agentloop, neuron-explorer, root figures4papers and DEV1 H2/FPV
inputs, with proposed source→SPR/owner/probe mappings and dashboard/plan text.
Renderer, whitespace, JSON and custody hashes passed; full hooks stopped on
missing private `.venv`. No tests, model/GPU run, training or independent review.
Late superseded-generation receipts remain historical evidence, fenced from
current authority rather than discarded.

### October 22: review-causal diagnosis and terminology verification

Closed, read-only diagnosis, not new implementation/review approval.
[Report](/home/juanbeck/uah-experiments/pr-migration-20261022/diagnosis-40m/research-causal-audit.md)
SHA-256 `2dfcef0af8f0e939639a64f8ce9e6a87d35338da02e23812e340ab8f6d4cfb83`;
[verification](/home/juanbeck/uah-experiments/pr-migration-20261022/diagnosis-40m/model-correction-verification.md)
SHA-256 `9ec49e4dde37581cd7936d7a61fbce976a77257e1a046a33e3ca1b886935c3ea`.
The October 8 approval covered its exact scope, not arbitrary host-code
tampering; later compilation-owner corrections do not retroactively invalidate
that scoped verdict. Long identities in the old audit table are file SHA-256,
not Git blob IDs. Original requested execution settings remain historical;
no retroactive model-identity claim. Final custody stop 00:33:16 UTC October 22.

### October 21: robotics grounding and Workbench theory

Exact-byte two-file documentation approval only, no runtime qualification or
source adoption. [HANDOFF](/home/juanbeck/uah-experiments/robotics-grounding-20261021/HANDOFF.md).
Approved dossier SHA-256:
`e327bb7cd978dffbb848bd866e103e52657542597d2df2d13f26d66c0078996d`;
proposed registry-record JSON:
`4ef14e12a8aa60c29a6444c1cd012771bfa62bfe7d4089fe7be41b8891fe7778`.
Final `review-unit-v3.json` SHA-256:
`5f041ea4175e1e214611263bfca4805744abbaea78de691322c239550be49b0a`.
Both independent reviewers approved that unit, not later Workbench scope.
Exact reports/envelope and former handoffs remain in the Git archive.

## Actual audited source pins (historical, not refreshed)

| Source | Revision |
| --- | --- |
| UAH merged-main synthesis baseline | `d9eb84a04099431d774f459792bcd16524ab54ce` |
| Hermit | `6957141db1bda07877e0b989bea375eaf9b7cec2` |
| Agentloop | `808769eb9f1d59c2f96b3fe4e58ac87bd4526bd4` |
| neuron-explorer | `6a6f0e95bf49ad6626940021148f775d7d55d1e4` |
| figures4papers | `b709de17da7e8f9a72e51a5de5bced924a01eeab` |
| Leading Workbench `feat/base-implementation` | `e76ba7eafbd90f9ed239a65f741d2598ecd033cb` |
| NAO nested Workbench | `5983a6e1f53c47b6980a1f0afdeda398d5b9bb35` |
| Older Workbench main | `ae4a0eef5bfba9b97cb7640854ce510b5cdbd618` |
| FPV draft PR1 head inspected October 28 | `171dc3911ec56bc20e3f3d2e0deefc7f19775e16` |

Leading/native Workbench entire `src` trees match; older main differs.
Leading documentation includes the standalone/UAH pivot and relocated formal
masterplan. Native checkout is not proof of an attached UAH submodule.

## Real remaining gaps and proposed follow-ups (not dispatched)

- Latest synthesis has no independent review, full hooks, runtime, hardware or
  causal validation. Goodfire essay coverage is partial, papers were selected
  sections, current service availability is unknown; UI rendering, binary
  caches and full dependency/license closure were not validated.
- Dedicated Workbench reconciliation remains requested for GRILL selection.
  [Scope request](/home/juanbeck/uah-experiments/robotics-grounding-20261021/WORKBENCH-RECONCILIATION-REQUEST.md);
  [wide leading audit](/home/juanbeck/uah-experiments/robotics-grounding-20261021/workbench-wide-leading-audit.md),
  SHA-256 `4419be74370fbdfac11769e093faa553333512bfd65ece7670bc1bd44f65f491`.
  Core Markdown and HTML-only theory were substantively read; PDF/figures/ZIP
  were inventoried, not audited. A complete main-only retention audit is pending.
  A redundant October 30 child was interrupted; no new coverage is claimed.
- Preserve original AB/ML theory and whole-trajectory feedback/crystallization.
  Reconcile stale 24/40/47-object metadata and ownership/status wording.
  Stored traces, deterministic scoring and macro candidates do not establish
  active history-guided search or reviewed crystallization. Native version
  numbers and local research H1–H7 hypotheses are not UAH release gates.
- Any comparison pilot, adapter evolution or open-weight experiment needs a
  separately selected finite scope, source/evaluator/budget closure and owner
  evidence. No repository merge, package migration or automatic adoption.
  NAO-first H2/H2.1 and later H3/H4 quarantine gates remain intact.

## Custody validation

Only this board was edited; archive pin verified. Whitespace check passed;
144 staged paths and index SHA-256 above remained unchanged. No hook setup,
source/test changes, model changes, staging, commit or push. RESEARCH is idle.
