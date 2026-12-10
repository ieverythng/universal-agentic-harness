# Observatory O2 · NAO Frame Atlas

[Open the Atlas](index.html) to explore graph alignment and dimensional geometry in one canvas. Set **Frame revision** once, toggle AB levels and geometry, and select an object for its composition and revision history. Switch **Coordinates** to inspect the original encoder PCs or the schematic sheets. Drag to orbit and scroll over a feature to zoom toward it. Front, Side and Top restore familiar orientations. The lower-right triad follows the active coordinate system. The HTML uses local data and its adjacent JavaScript files.

[Trace inspection](traces.html) opens a synthetic trace fixture with agent and environment filters. A recorded ledger can be exported separately through the canonical O1 renderer. [Other frames](frames.html) loads an exported catalog. See the [coverage record](OBSERVATORY-COVERAGE.md) for the boundary between the research viewer and SPR-04 qualification.

[Check the held-out Procrustes residuals](RESIDUAL-CHECK.md). For a paired selection, the inspector reports the signed offset from its aligned text point to its graph site on G1–G3. The relative distance divides its length by the held-out centroid baseline RMS, using the same denominator for every object.

[Child coverage](CHILD-COVERAGE.md) follows the source declarations behind the navigation and placement residuals. [Activation capture](ACTIVATION-CAPTURE.md) distinguishes the measured catalog encoder from an acting model at a particular decision. The [FPV preview](fpv-archive-preview/index.html) opens a separate proposed frame for reading archived evidence.

### Does declared composition reduce the residual?

For this exploratory check we froze the encoder and set the child contribution to 25% before running it. Each parent receives 75% of its own normalized text vector plus 25% of the mean of its declared children's text vectors. The mixture is normalized. A leaf keeps its original vector. Both arms refit PCA and the similarity transform on the same 24 calibration IDs. The previous 12 evaluation objects remain visible in the reference graph, and their scores have already been inspected.

| Held-out measure | Text alone | With declared children |
| --- | ---: | ---: |
| RMS, all 12 | 1.920 | 1.813 |
| RMS, eight parents | 1.614 | 1.485 |
| RMS, four leaves | 2.419 | 2.334 |

Ten of 12 objects moved closer. Leaves can change position because the calibration axes and transform change. In 256 controls we reassigned child identities within native AB level, preserving each parent's number of member slots at each level. The median control RMS was 1.957. None scored as low as the declared-child mix. These descriptive comparisons share the same objects.

The composed descriptor uses edges from the graph whose layout it predicts. It can help visualize a known frame. Using it to discover or validate those same edges would be circular. The viewer keeps text-only residuals as the independent comparison. A test of a proposed new edge should hide that edge from every input and evaluate it against new owner-labeled decompositions or task outcomes. Admission of a new skill or policy requires independent replay and effect evidence.

In the [category audit](ATLAS-FRAME-REFINEMENT.md), navigation improves and manipulation worsens. The largest manipulation change is `place_object`. Three of its four child IDs lack declarations in the pinned catalog: `verify_object_held`, `resolve_destination_reference` and `dispatch_place_control`. The entire child contribution therefore comes from `verify_evidence_payload`. Holding the original category fold’s PCA and Procrustes fit fixed, mixing in that child increases the error from 0.257 to 0.615. Recalibrating on the mixed training descriptors takes it to 0.711. With the same fixed-map comparison in the navigation fold, `navigate_to` falls from 1.408 to 1.182, then to 1.066 after recalibration. These contrasts locate where the representation changed. They leave open what would happen if the missing children were supplied.

The geometry audit encodes object IDs and expected effects. The separate [selector pilot](WORKBENCH-PILOT.md) uses twelve manually labeled prompts drawn from scan, find, navigation, walking and clarification cases. Its Atlas hint compares a goal with a description that includes the operator label, AB level and region. The [fixture list](run_workbench_pilot.py) is independent of the questionnaire. Workbench generates structurally checked candidates from each prompt. A fake action server would be needed to measure execution or settlement. At the recorded 8/12 valid-pool coverage, every available expected operator was already selected.

Run the [composition comparison](compare_composition.py) with the Python environment and pinned files from the reproduction section:

```sh
PYTHONPATH=src python docs/research/o2-nao-atlas/compare_composition.py docs/research/o2-nao-atlas/index.html model_quantized.onnx tokenizer.json
```

## What the layers measure

The reference is the 47-record NAO research manifest (29 AB0, 16 AB1, two proposal-only AB2, zero AB3). The [NAO revision](https://github.com/ieverythng/nao-ros4hri-bridge/blob/81b14ef1fa5fc795f46aad90f022e8fbd38e2472/docs/architecture/ab_registry_input.json) and [Workbench research copy](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/data/ab_registry_input.json) have the same manifest bytes. The [owner crosswalk](nao-frame.json) retains all 47 declarations and five undeclared target IDs. Reachability, implementation status and verified robot effects are different questions. This source cannot certify H2 parity.

- **Registry graph.** G1–G3 come from classical multidimensional scaling on undirected, unweighted shortest-path distances for the largest connected component, 36 declarations and 54 declared links between them. Links retain their declared direction in the data. The graph geometry is a display approximation. Distances can coincide for structurally similar objects. Inspect the named object to resolve overlap.
- **Activation PCs.** Each text combines the human-readable object ID and its declared expected effects. A frozen, quantized MiniLM sentence encoder produces a token-by-384 last-hidden-state array. Masked mean pooling including special tokens and L2 normalization yield one vector per text. The first three PCs explain **32.5%** of variance on the 24 calibration objects. There are no universal action, memory or intent axes. Orientation and variance depend on the checkpoint, layer, pooling, corpus and preprocessing. [Model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) · [Pinned ONNX export](https://huggingface.co/Xenova/all-MiniLM-L6-v2/tree/751bff37182d3f1213fa05d7196b954e230abad9)
- **Alignment.** Pair by exact object ID. Fit PCA, then a single orthogonal Procrustes map with uniform scale and translation on calibration pairs. Reflection is allowed to absorb arbitrary basis handedness. The other 12 pairings are held out from fitting. The reference graph is known in its entirety. Error measures descriptive layout fit on these objects. The setup does not measure an acting policy, cognitive state, causal mechanism or decision improvement.
- **Pulse sketch.** In the proposed planner frame, native skills form points. Compare the routes scan → find → report and scan → look → find → report. Their shared suffix is drawn once with both line styles. A triangular patch marks the alternative prefixes. The patch is an illustrative higher-order family. Its interior does not enumerate executable programs. The original Workbench figure uses a different reference frame: AB0 primitives, AB1 curves and families of curves at AB2. [Original geometry and source figures](O2-GEOMETRY.md)

## What changes when a frame changes

The encoder reads each object's name and declared effects. If a revision changes only the AB level or a membership link, its raw text vector can stay identical. The declared graph, its geometry and any child-conditioned descriptor can still change. The Atlas therefore follows the selected frame revision and labels the basis of the displayed measurements. The placement overlay adds new texts in the original fitted coordinate system. Its separately recomputed graph coordinates belong to the proposal's own layout.

For the [geometric comparison](CHILD-COVERAGE.md), each parent contributes 75% of its own vector and 25% of the mean of its measured direct children, followed by normalization. For the [Workbench selector](WORKBENCH-PILOT.md), the generator first proposes programs. The hint compares the goal text to each pulse operator's catalog description, averages the cosine similarities and supplies the result to the program scorer with weight 4. These are separate experiments with different inputs and outcomes.

## Inspect from Node.js

From this directory, run `node inspect.mjs --object bring_object`. The command prints the selected AB level alongside the pinned declaration, its original measured point when available and the changes through that revision. The default is the latest level correction. Use `--revision ab_nao_frame_v1.0` for the original or `--revision ab_nao_frame_v1.2+placement-proposal` for the three additional AB0 descriptions. With no object argument it lists that frame in AB-level order. Use `node inspect.mjs --catalog /path/to/export/frame.json --object OBJECT_ID` to inspect an owner-supplied export. The graphical entry point is `index.html`; its adjacent JavaScript files implement interaction and SVG rendering. The terminal command requires Node.js 22 (tested) and uses built-in modules.

## Binding and evidence boundary

MiniLM is a pretrained sentence encoder. The input here is the object label and declared expected effects. It receives no `WorkbenchRequest`, robot observation, binding lease or task history. The offline study data retain adapter locators where the source declares them. That string is distinct from a binding resolved for a particular runtime mode. This viewer draws declared decomposition links from a registry snapshot; it does not issue kernel `OperationEdge` records. A Workbench pulse program proposes a sequence. The curves in the Atlas use catalog order. UAH has separate [binding-resolution tests](../../../tests/test_implementation_bindings.py) and [recorded NAO owner-evidence tests](../../../tests/test_recorded_nao_qualification.py). Running those controls does not qualify an Atlas point as a proven effect.

## Reading a selection

Select `wave_at` in the Atlas. The inspector gives its native NAO level and identifies the macro as a proposal. Its arrows lead to three declared children. Select `look_at` or `wave_greet` to follow another level. The source lists a greeting wave as an expected effect and names `look_at.status` and `wave_greet.status` as success signals. The catalog also records failure modes and planner guidance. These fields describe what a future run should check. The source supplies no observed run or transition table for this macro.

Circles mark native AB0 graph positions, squares mark AB1 and hexagons mark AB2. Diamonds mark their aligned text embeddings. Native levels have distinct colors. The dashed segment measures their separation. Compare the selected object's distance with its median shuffled-fit distance, then inspect its neighbors by cosine similarity in 384 dimensions and their shortest-path distances in the catalog. The region selector narrows the plotted neighborhood. A pink surface identifies a local correction in the selected revision. A missing declaration retains an unknown level. Search can select catalog entries outside the connected plot.

`inspect_frame_object(task, object_id)` exposes the kernel's declared facets and effect obligations within a host-bound compiled task. A caller can follow the returned visible child IDs recursively. The full human catalog also displays source-only descriptive fields. They carry no execution permissions.

The same frozen encoder can embed descriptions in another frame. For that frame, compute a fresh graph layout and fit the alignment on its own calibration pairs. Comparing different checkpoints also requires fresh calibration. See the [comparison of the three public atlases](ATLAS-INTEROP.md) for the checkpoint and observation unit each reference requires.

### Which transition happens next?

Select `find_object` and open **Lifecycle** in the inspector. Ten named fake-server skills share this action lifecycle. The knowledge-base guard can abort before the fake engine runs. After the engine returns, a pending cancellation yields a canceled goal. Otherwise the server reaches completion and succeeds only when the normalized result status is `succeeded`; other statuses abort. The diagram depicts normal return paths in the pinned fake server. A specific run would need its own trace. [Registered endpoints and transition code](https://github.com/ieverythng/nao-ros4hri-bridge/blob/81b14ef1fa5fc795f46aad90f022e8fbd38e2472/src/fake_skills/fake_skills/action_server.py#L137-L242)

**Composition** answers a different question for the same object. For `find_object` it shows links to reference resolution, scene reading, visibility confirmation and evidence validation. Following a child selects that declaration. The manifest does not specify their execution order. For `wave_at`, **Suggested order** shows the documented planner guidance from `look_at` to `wave_greet`. An AB level alone supplies no temporal ordering.

## Frame revisions in the combined inspector

In the Atlas, choose a frame revision and inspect an object’s history. The [revision record](frame-history.json) starts at the pinned NAO study, `ab_nao_frame_v1.0`. The first local preview promotes `bring_object` from AB1 to AB2. The second also promotes `inspect_area`. Both retain their members, bindings and declared effects. `find_object` stays AB1 throughout. Fresh encodings of the 36 paired descriptions are identical across all three revisions. The level changes retain the text used by MiniLM. At v1.2 the optional placement overlay adds three separately measured AB0 descriptions on the original calibration axes. [Per-revision measurements](revision-encodings.json) record the encoder hashes and source registry. The [placement comparison](CHILD-COVERAGE.md) reports their effect on the parent descriptor.

Within the NAO frame, the two level corrections explicitly name the four AB1 members and retain each macro's direct AB0 dependency. A count of children alone cannot assign an AB level. The frame owner records the decomposition, expected effect and level in that frame. For delivery, the declared AB1 members are `find_object`, `pick_object`, `navigate_to` and `place_object`. The direct AB0 member is `verify_evidence_payload`. The pinned `find_object` record refers to target resolution, scene summary, visibility and evidence checking. A search program can generate `scan → find_object`; the operator sequence belongs to that program. A ledger trace is required to establish which sequence ran.

The patches apply in order, [v1.1 delivery](bring-object-ab2.patch) followed by [v1.2 area inspection](inspect-area-ab2.patch). A new revision appends a parent-linked entry. Regenerate the offline HTML history with `python sync_frame_history.py --write` from this directory and use `--check` to verify it. Add `--owner-registry /path/to/original/ab_registry.json` to replay every patch and verify the resulting registry hashes. The [research protocol](ATLAS-FRAME-REFINEMENT.md) explains how to test whether a future frame change improves decisions.

The [one-object frame patch](bring-object-ab2.patch) targets the [owning Workbench registry](https://github.com/juanbendek-aily/Neural-Wokbench/blob/5983a6e1f53c47b6980a1f0afdeda398d5b9bb35/src/skill_common/skill_common/defaults/ab_registry.json). It updates the numeric level and the two AB1 labels in that object's decomposition metadata. Its adapter, callable flag, kind and evidence dependency retain their source values. From the Workbench checkout, `git apply --check /path/to/bring-object-ab2.patch` checks applicability. For integration, the NAO owner applies the patch there and runs `python scripts/sync_skill_registry_views.py --write`, then `--check`, from the NAO root with that Workbench revision mounted at `src/Neural-Wokbench`. The [pinned NAO synchronizer](https://github.com/ieverythng/nao-ros4hri-bridge/blob/81b14ef1fa5fc795f46aad90f022e8fbd38e2472/scripts/sync_skill_registry_views.py) updates the planner, registry and interactive documentation views.

For v1.1, an isolated reconstruction of those revisions passed the sync check before and after the correction. The owner JSON SHA-256 changed from `d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460` to `640fb85861f9e03eb2e52d7d94bda9580641fa3a3b65498c975d452597f1c2fa`. UAH ingested the corrected 47-object snapshot. The preview uses the original layout and encoder measurements; those frozen observations remain independently reproducible.

The **Object diagram** shows each selected object's declared children. At AB2, expand a member skill to inspect its primitives in place, or select it to see its own diagram and any sourced fake-server lifecycle. Decomposition alone supplies no transition order.

## When a native AB1 skill becomes a planner AB2 composition

In the pinned NAO registry, `bring_object` is a callable AB1 skill. It declares four AB1 children (`find_object`, `pick_object`, `navigate_to`, `place_object`) and an AB0 evidence check (`verify_evidence_payload`). A planner that treats those four skills as its atomic moves can represent the delivery as an AB2 composition. The evidence check remains visible as a native dependency. The kernel continues to use the declared NAO coordinates.

In the Atlas select `wave_at` to see its native AB2 surface. One boundary follows the AB0 primitives declared by `look_at`. The other follows those declared by `wave_greet`. The fill spans the two AB1 paths. Catalog order supplies a drawing convention. An observed traversal would require a timed trace. The second native AB2 proposal, `navigate_with_recovery`, uses the same construction.

In the original study, `bring_object` and `inspect_area` are native AB1 skills with proposed planner AB2 groupings. Select either in the Atlas and use **Frame revision** to compare its original level with its local correction. A pink member surface connects the four positioned skill sites. Its perimeter and interior describe composition in display coordinates. The optional AB3 envelope bounds the currently eligible AB2 surfaces in the selected view. For the full graph-layout view, v1.0 includes two surfaces, v1.1 three, and v1.2 four. The closed convex hull occupies approximately 5.265, 8.133 and 9.572 cubic graph-layout units, respectively. The additional volume describes a drawing of registry membership. Establishing a policy over that region requires task-conditioned transitions and outcomes.

## Dimensional geometry

Use schematic sheet coordinates to see one geometric realization of the original Workbench analogy. An AB0 primitive is a point. A native AB1 skill is drawn as a polyline through its declared primitives. Each of the two native AB2 proposals is a ribbon spanning its two AB1 members. The illustrative AB3 envelope takes the convex hull of the eligible surfaces. The viewer omits the volume when fewer than two surfaces are eligible or when their vertices cannot bound a stable three-dimensional volume. No such policy is declared in this catalog. The two macros also have directly declared AB0 children, which are listed separately from the ribbon members.

For two member curves parameterized by fractional arc length, a ribbon joins corresponding samples with straight segments. Its interior is an interpolation chosen for inspection. Different skill families can share a primitive, fold onto each other, or occupy disconnected regions. AB level alone does not fix a topological dimension.

The axes are display conventions. One runs along catalog order within a skill, one separates the two skills, and one separates the two macro sheets. When a primitive belongs to several skills, it appears once at the mean of its proposed positions. Thus switching views does not add a dimension to MiniLM or change the kernel's object levels. A runtime activation path would require time-ordered event IDs linked to these primitives. A learned region would additionally require evidence about which behaviors belong in its interior.

### Putting the two views into the same coordinates

Use the registry-coordinate overlay for a direct visual comparison with the encoder. Each positioned primitive and native graph node retains its graph-layout coordinates. Skill paths and macro ribbons are redrawn from those points; the shared model layer displays the same 36 aligned MiniLM description embeddings used in the original fit. A residual connects each measured object to its own graph site. Graph axes G1–G3 come from distances in the connected component. PC1–PC3 in encoder coordinates belong to the calibration texts. The schematic sheet axes encode list position and member and macro lanes. Axis labels identify the selected convention.

The full-frame catalog contains 47 declared objects and five unresolved child references. Eleven declarations lack measured coordinates in this study. They and the five unresolved references occupy a separate display band for navigation. Distances involving this band have no geometric interpretation. Of the native AB1 records, eight have a complete list of at least two declared AB0 children and can be shown as illustrative paths. Other objects retain their declared membership edges. A missing primitive never receives an embedding by interpolation.

### Reading islands in the combined view

The initial canvas uses registry coordinates. The coordinates menu also offers schematic sheets and unaligned encoder PCs. Selection emphasis and foreground links follow the interaction pattern used in [Neuron Explorer’s pinned 3D map](https://github.com/lyramakesmusic/neuron-explorer/blob/7ec363d2d9686802a1b4aa7c6d8a2627b1759159/explorer/static/map3d.js). With encoder neighbors enabled, the links identify that object's three nearest descriptions by cosine similarity in the original 384 dimensions. **Encoder groups** uses a more selective rule: a link requires reciprocal top-three membership and cosine similarity of at least 0.50. Groups are connected components of these links. A chain can join endpoints that do not meet the cutoff with each other. The cutoff is an exploratory display choice.

This catalog gives six groups with two or more members, covering 25 of the 36 measured objects. One contains `bring_object`, `pick_object` and `place_object`. Another contains scanning, visibility and evidence validation. Waving and locomotion share a group under this rule. Each case invites inspection of the underlying descriptions and graph hops. Eleven measured objects are singletons at this cutoff.

The graph supplies declared membership. The embedding supplies text similarities. To investigate a behavioral manifold, Workbench would need repeated task-conditioned observations, locally similar transitions and reproducible neighborhoods under paraphrase or task resampling. Graph shortest paths can approximate distances along a manifold when sampling and neighborhood assumptions hold; an edge in this registry instead declares composition. For an AB3 policy proposal, define the conditions under which it selects each AB2 zone, then replay choices and check owner-verified outcomes on held-out cases. [Geodesic embedding and sampling assumptions](https://doi.org/10.1126/science.290.5500.2319)

## Result and frame refinement

| Fit evaluated on 12 held-out object pairs | RMS distance in graph-layout units |
| --- | ---: |
| Correct calibration correspondences | 1.920 |
| Calibration target centroid only | 2.072 |
| Shuffled calibration correspondences, median of 256 fits | 2.107 |

Fit-set RMS was 1.868. This single descriptive split places true pairings somewhat closer than these controls. The reduction can come from shared naming or category structure. The PC view also discards most of the encoder variance. A high residual such as that of `dispatch_scan_motion` identifies a pair to inspect. The experiment does not determine whether its frame needs a new object. No concave boundary is estimated from these sparse object centroids.

**Proposed onboarding experiment.** Let the environment owner specify observable effects, allowed operations and a minimal provisional frame. On a new checkpoint, preflight can propose additional splits, merges or decompositions, including ones absent from a template. Record the checkpoint, input, contrast, model observation and proposed change separately. Match tasks where the current frame predicts equivalent outcomes. Test whether a proposed split predicts distinct owner-verified outcomes on unseen cases after controlling for wording and cost. Compare the owner-authored frame, Atlas-assisted proposals and shuffled hints at the same budget. If a refinement survives independent owner review, version the common environment frame. If only one checkpoint benefits, retain an advisory model-specific projection. A repeated program in an established frame and a revised definition of that frame require different evidence. The [domain onboarding design](../../plans/domain_initialization_and_ab_coupling.md) describes candidate authoring; H0–H2 retains reviewed reference contracts.

A local [Workbench pilot](WORKBENCH-PILOT.md) evaluated twelve fixed goal descriptions. Baseline selection, MiniLM hints and shuffled hints each selected the expected operator in eight cases. The candidate sets contained a valid gold operator in eight cases. The result supports investigating candidate coverage before a larger reranking study.

## Using another environment

Export a pinned canonical registry for human review. Supplying an optional closed UAH JSONL ledger also generates the complete existing O1 report from a private copy. An owner must establish the association between the supplied frame and ledger. Run from the Atlas checkout with the project installed:

```sh
python docs/research/o2-nao-atlas/export_frame.py registry.json --frame-id library --out library-atlas --ledger events.jsonl
```

Open the generated `index.html`. The exported packet carries the frame ID, registry hash, AB declarations and resolved or unresolved membership. Each measured encoder overlay needs its own pinned checkpoint, paired observations and calibration. The general catalog browser works without measurements. See the [FPV owner intake](FPV-OBSERVATION-HANDOFF.md) for the evidence required for a second robotics frame.

A host can expose `inspect_frame_object` alongside the active domain. Bind the verified task before accepting an object ID. For actor activity, bind the compiled task, validated ledger and authorized actor to `inspect_actor_task_activity`; the model supplies no identifiers. The result contains only event IDs, event types and recording times with explicit matching actor and task attribution. Agent-lifetime events and unattributed v1 events remain available to a human through O1.

## Local encoding cost

Encoding all 36 catalog descriptions took a median of 0.189 seconds over seven calls on this workstation (range 0.185 to 0.214 seconds). Each call recreated the tokenizer and one-thread ONNX CPU session with the 22,972,370-byte model. Python was already running and the weights were local. This measures the existing `build_nao_view.encode` path. Capturing the acting planner’s pre-choice activations has a different cost. The viewer reads the frozen coordinates without loading MiniLM.

## Reproduce

Use Python with NumPy 2.5.5, ONNX Runtime 1.32.0 and tokenizers 0.23.3. Download `onnx/model_quantized.onnx` and `tokenizer.json` from the pinned export above. Run from the repository root. Supply the pinned manifest and a **copy** of the viewer as the output. The script checks all three input hashes. The viewer requires none of these packages.

```sh
PYTHONPATH=src python docs/research/o2-nao-atlas/build_nao_view.py ab_registry_input.json model_quantized.onnx tokenizer.json index.html
```

The split sorts object IDs by SHA-256 and reserves every third object, starting at zero. Shuffling uses seed 41. The generated layer holds only the display coordinates, input texts and declared metadata. Changing registry, encoder or reference layout defines a different study. The [Observatory contract](../../architecture/observatory_contract.md#8-o2-atlas-and-live-integration) describes the O1 interfaces used for snapshot inspection and the remaining host registration work for live sessions.
