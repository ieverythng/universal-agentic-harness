# Offline Workbench selector pilot

This bounded comparison exercised the candidate generator, structural verifier, and selector from Workbench commit `e76ba7eafbd90f9ed239a65f741d2598ecd033cb`. It used the local MiniLM ONNX encoder and the O2 NAO frame. The runner verifies the pinned model and tokenizer SHA-256 values before loading them, archives the exact Workbench commit into a temporary directory with the `data` extraction filter, and leaves the Workbench checkout unchanged.

For each of 12 manually specified prompts, the candidate programs were generated and verified once, then that frozen pool was scored by three arms: the existing symbolic scorer, the same scorer with a fixed-weight similarity to the operator's Atlas node description, and a shuffled-description sham. The same candidate pool and verifier outcomes were used in all arms. Candidate-pool hashes, per-candidate scores, selected programs, and tie sets are in [workbench-pilot-results.json](workbench-pilot-results.json). The encoder is MiniLM sentence-level text encoding with attention-mask mean pooling and L2 normalization. This is a text-description comparison, not a neuron intervention.

## Results

| Arm | Gold-operator selections | Valid-pool coverage | Tied minima |
| --- | ---: | ---: | ---: |
| Existing scorer | 8/12 | 8/12 | 0 |
| Atlas description hint | 8/12 | 8/12 | 0 |
| Shuffled-description sham | 8/12 | 8/12 | 0 |

All three arms selected the same program for every prompt. The hint produced no selection change over the incumbent and did not outperform the shuffled sham. These fixture outcomes provide no evidence of an incremental reranking benefit.

Verbalization coverage was 2/3 for scan prompts, 2/3 for find prompts, 2/2 for navigation, and 2/2 for walking. The unsupported scan paraphrase and find paraphrase had no valid candidate containing their expected operator. The compound delivery prompt and vague prompt also lacked their expected `ask_user` candidate. Workbench selected `navigate_to` for the compound prompt and `report_result` for the other three uncovered prompts. No arm produced an explicit clarification selection. Coverage here means the expected operator appeared in at least one structurally valid candidate; it does not mean the candidate would succeed in an environment.

The expected operators were assigned manually before the run. The 8/12 figure is therefore fixture agreement, not a measure of robot task success or a representative language benchmark. The verifier establishes structural eligibility only. No program was executed, no robot or provider was contacted, and no effect evidence was collected. The pilot cannot repair missing candidate coverage. Atlas group labels and runtime declarations remain descriptive and confer no authority or live-availability claim.

## Generation versus verification audit, 7 December 2026

The diagnostic reran the original three-arm pilot in a separate process and
compared the entire parsed result with the historical JSON. They were equal.
It then independently invoked the pinned generator and verifier, retaining each
full program, errors, warnings and candidate-pool hash in
[workbench-generation-diagnostic.json](workbench-generation-diagnostic.json).
The historical runner and result were not changed. This is an H3+ Workbench
research measurement, with no UAH admission or environment execution authority.

The stage partition tests the manually assigned expected operator. An operator
is `never_generated` when absent from every raw candidate, `rejected` when
present but absent from every valid candidate, `misranked` when present in a
valid candidate but absent from the selected program, and `selected` otherwise.
Occurrence in a program does not establish appropriate arguments, ordering,
goal satisfaction or effects. An eligible candidate with no selection is also
classified as `misranked`; that category locates the selection stage rather
than proving a scoring defect.

| Fixture | Expected operator | Generated operator sequences | Selected in all three arms | Stage |
| --- | --- | --- | --- | --- |
| scan-01 | scan | scan; perform_motion → wait_for_perception → perform_motion → read_scene_summary | scan | selected |
| scan-02 | scan | scan; perform_motion → wait_for_perception → perform_motion → read_scene_summary | scan | selected |
| scan-03 | scan | report_result | report_result | never_generated |
| find-01 | find_object | find_object; scan → find_object | find_object | selected |
| find-02 | find_object | find_object; scan → find_object | find_object | selected |
| find-03 | find_object | report_result | report_result | never_generated |
| navigate-01 | navigate_to | navigate_to | navigate_to | selected |
| navigate-02 | navigate_to | navigate_to | navigate_to | selected |
| walk-01 | walk_to | walk_to | walk_to | selected |
| walk-02 | walk_to | walk_to | walk_to | selected |
| compound-01 | ask_user | navigate_to | navigate_to | never_generated |
| clarify-01 | ask_user | report_result | report_result | never_generated |

All 16 candidates passed the pinned structural verifier. Each arm therefore
has eight selections agreeing with the expected operator, four generation
misses, zero expected-operator rejections and zero ranking misses. Eight
fixtures have only one candidate, leaving no reranking choice. The other four
are the two recognized scan and two recognized find prompts.

The four misses follow deterministic template rules. “Check the room for
people” does not match the scan triggers, and “identify the bottle on the desk”
does not match the find triggers. Both use the fallback. The compound delivery
prompt matches navigation through “table”. The vague prompt uses the fallback.
The pinned generator emits no `ask_user` pulse. Its method named
`_clarify_program` emits `report_result` with the sentence “I need a clearer
goal before I can plan that.” Thus the operator metric counts three
clarification-like sentences as misses and records no explicit `ask_user`
selection. The two notions must remain distinct.
[Pinned generator](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/src/neural_workbench/neural_workbench/candidate_generator.py).

The compact checks independently enumerate the 12 expected mappings and all
three arms, exercise all four classifier branches with synthetic rows, and
pass an actual generated find program through the verifier before and after
removing its required target. The latter is rejected. That counterfactual
checks the diagnostic's rejection branch; it is not a thirteenth pilot fixture
or a change to scoring. The native verifier checks structure and required
parameter presence. Its acceptance of these pools does not prove grounding,
semantic adequacy or safe execution.
[Pinned verifier](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/src/neural_workbench/neural_workbench/verifier.py).

These findings locate this pilot's limiting stage at candidate generation.
They do not establish that a larger generator would improve task outcomes or
that reranking is generally unnecessary. The next discriminating experiment
needs independently labeled tasks and competing eligible candidates with
different outcome quality. Generation coverage, structural rejection,
selection and owner-qualified effects should be scored separately. The present
development fixtures share the original inputs and manual labels; independent
enumeration and a separate replay process do not make them a blinded holdout.

## Reproduction

Run from this directory with the provisioned local environment:

```sh
python run_workbench_pilot.py \
  --workbench-repo /path/to/Neural-Wokbench \
  --model-dir /path/to/local-model-directory \
  --out /tmp/nao-pilot-reproduction.json
```

The runner also accepts `--model`, `--tokenizer`, and `--frame` paths. It refuses to overwrite an existing result file. The pinned model and tokenizer hashes are `afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1` and `da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0`, respectively.

Run the additional diagnostic from this directory with the same local CPU
environment. The first command regenerates all three arms and verifies the
historical result. The second checks the checked-in diagnostic mapping and
the actual verifier rejection control.

```sh
python diagnose_workbench_pilot.py \
  --workbench-repo /path/to/Neural-Wokbench \
  --model-dir /path/to/local-model-directory \
  --out /tmp/workbench-generation-diagnostic.json
python test_workbench_generation_diagnostic.py
```

The verifier control uses the original runner's local Workbench checkout path
and reports a skip if it is absent. The diagnostic itself requires the explicit
repository argument and fails if inputs are absent, hashes differ, or the
historical result changes. It refuses to overwrite its output. Existing model
weights are used locally; neither command downloads models or invokes a
provider.

## Held-out candidate-generation experiment

Before running, an independent evaluator freezes a previously unseen task
family, the allowed operator or explicit abstention per task, and how the
environment owner verifies the outcome. The writer receives the interface and
development cases. Each test arm gets the same task-visible inputs, registry,
candidate budget and verifier. Include cases with multiple eligible programs of
different quality, alongside missing-pool and structural-rejection controls.

Compare the pinned symbolic generator with an expanded generator at that
budget. Freeze each generated pool before scoring it with the existing scorer,
the local MiniLM text hint at weight 4, and the shuffled-description control.
Log whether the intended operator was generated, survived verification and was
selected. Report supported outcome, abstention, rejection and cost alongside
selection agreement. The ranker comparison is meaningful only on the eligible
pools shared by all ranking arms. Outcome verification comes from the
environment owner's evidence. Keep the fixed text encoder for this round.
Compare frame or encoder changes separately once candidate coverage is measured.
