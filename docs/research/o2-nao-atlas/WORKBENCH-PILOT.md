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

## Reproduction

Run from this directory with the provisioned local environment:

```sh
python run_workbench_pilot.py \
  --workbench-repo /path/to/Neural-Wokbench \
  --model-dir /path/to/local-model-directory \
  --out /tmp/nao-pilot-reproduction.json
```

The runner also accepts `--model`, `--tokenizer`, and `--frame` paths. It refuses to overwrite an existing result file. The pinned model and tokenizer hashes are `afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1` and `da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0`, respectively.
