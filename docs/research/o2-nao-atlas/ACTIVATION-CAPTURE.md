# Capturing activations before a target choice

4 December 2026. O2-CAMERA-13 research note. UAH source base
`49c729bdd57486f9da0ed451b01567b2f18776a4`. This scope verified source
configuration and an offline encoder fixture. Acting-model observation,
intervention and owner-qualified behavior are separate study outcomes.

## What the Watson gateway exposes

The owner handoff selects `inkling2-mini-long` through authenticated OpenAI
Chat Completions. The pinned Watson source routes requests from the local
switching gateway through Headroom and LiteLLM to llama.cpp. The named
profile uses b12651, a 150,016-token allocation shared by text, images and
output, a 10,000-token output cap and a 4,096-token default. The image
projector runs on the CPU and the decoder KV cache resides on the GPU. The
separate legacy Qwen route is outside this capture study.
[Watson route and limits](https://github.com/ieverythng/zerotier-llm-proxy/blob/1bbf4f03beb8b881c28990cf3f83b7966bf74ac9/README.md#L90-L106),
[model profile](https://github.com/ieverythng/zerotier-llm-proxy/blob/1bbf4f03beb8b881c28990cf3f83b7966bf74ac9/config/models.json#L61-L86).

The November qualification reports native image/OCR checks with synthetic
inputs and a separate exact text reply through the complete route. It used
the official Mini Q8 projector. The owner handoff records host-side alias
and text checks and leaves the laptop tunnel check outstanding. This pass
made no request to the service. The effective binary and weight digests,
laptop access, and delivery of an actual camera frame to the model remain
unverified here.
[Native vision qualification](https://github.com/ieverythng/zerotier-llm-proxy/blob/1bbf4f03beb8b881c28990cf3f83b7966bf74ac9/docs/reports/watson-inkling-150k-2026-11-25.md#L138-L153).

| Observation | Meaning and current evidence |
| --- | --- |
| Completion text, parsed tool calls, timing, usage | Gateway-visible behavior. The historical Inkling evidence cited above covers text and synthetic image responses. |
| Logits, probabilities and log probabilities | Output-vocabulary scores, possibly truncated or transformed by sampling. The pinned llama.cpp server documents top-token probabilities. The pinned Watson Chat Completions allowlist rejects `logprobs`, `top_logprobs` and `n_probs`. |
| Returned embedding | A representation with its own pooling, normalization and invocation provenance. This study establishes no embeddings route for the selected profile. |
| Internal pre-choice activation | A recorded tensor slice at a named layer/hook and token in the actual acting-model invocation. Requires owner-approved access inside the inference process. The inspected Watson routes establish no such observation. |

The b12651 C header separates its logits and embeddings getters and exposes
an evaluation callback in the native context. An isolated owner-instrumented
reproduction would need to pin the decoder and projector GGUFs and runtime
build, identify the graph tensor and its loop pass, resolve token/batch axes
and the projected image positions, and verify device readback and parity with
capture disabled. Graph activation coverage and parity remain untested.
[Watson request allowlist](https://github.com/ieverythng/zerotier-llm-proxy/blob/1bbf4f03beb8b881c28990cf3f83b7966bf74ac9/local_stack/gateway.py#L66-L103),
[b12651 server protocol](https://github.com/ggml-org/llama.cpp/blob/f5e6915c28f10330885fcb9243a93ae98d3115ab/tools/server/README.md#L595-L615),
[b12651 native callback](https://github.com/ggml-org/llama.cpp/blob/f5e6915c28f10330885fcb9243a93ae98d3115ab/include/llama.h#L403-L404).

## What ran on this host

Bounded inventory found the existing Atlas MiniLM ONNX and tokenizer and its
independent CPU runtime. The inspected Python environment lacks PyTorch and
Transformers. The inspected model/cache locations yielded no compatible local
causal checkpoint. The host reported 7.2 GiB total RAM, roughly 1.3 GiB available,
and an AMD Cezanne integrated adapter. This snapshot establishes an available
CPU fixture. Other runtimes and accelerator fit remain open.

The following command uses the separately provisioned Atlas Python. It checks
the exact model and tokenizer bytes before loading them. It takes the last
non-special token from the 384-wide `last_hidden_state` output of the original
quantized MiniLM encoder. ONNX Runtime 1.32.0, tokenizers 0.23.3 and NumPy 2.5.5
ran three local forwards across two synthetic prompts and one repeated input.
[Pinned MiniLM export](https://huggingface.co/Xenova/all-MiniLM-L6-v2/tree/751bff37182d3f1213fa05d7196b954e230abad9).

```sh
python docs/research/o2-nao-atlas/capture_probe.py encoder-fixture \
  /path/to/approved/model.onnx /path/to/approved/tokenizer.json
```

Both inputs had 35 active tokens in a padded context of 128. The observed
position was index 33 with token ID 1024. Vectors were finite float32. An
identical input reproduced its SHA-256 exactly. Changing `bowl` to `cup`
changed the vector with L2 distance 1.038758. An incorrect model path pointing
to tokenizer bytes exited with code 2 before runtime initialization. This
checks a local, bidirectional encoder output. The experiment includes no
choice logits or policy-layer measurement. The CLI prints hashes and summary
statistics to standard output. Pass `--include-vectors` to either mode to retain both vectors in the JSON receipt for subsequent analysis. Reconstruct each row as little-endian float32 to verify its vector digest. The default receipt contains only summaries.

## Opt-in smoke for a local causal checkpoint

Run this only in an owner-approved offline environment with an existing tiny
GPT-2-compatible safetensors snapshot, PyTorch and Transformers. The JSON
manifest maps every flat snapshot filename to its expected SHA-256. Verify
it against the owner's freeze. The smoke caps the snapshot at 128 MiB and
the prompt at 128 tokens. It restricts local loading to the built-in GPT-2
architecture and enables the libraries' offline controls. The causal
forward path awaits a compatible local fixture.
[Transformers causal model outputs](https://huggingface.co/docs/transformers/v5.2.0/en/main_classes/output#transformers.modeling_outputs.CausalLMOutputWithPast).

```sh
python docs/research/o2-nao-atlas/capture_probe.py causal-checkpoint \
  /path/to/approved/tiny-gpt2 /path/to/owner-file-hashes.json --state-index 1
```

The script runs two frozen text prompts with the same answer menu. For each
prompt it verifies that each candidate is a distinct single-token continuation
and that tokenizing the continuation preserves the original prefix. The two
prefix lengths and candidate token IDs must agree. The script captures the
selected hidden-state tuple index at the final prefix position, then reads
candidate logits at the same position. No choice token has been supplied or
sampled at capture time. The hidden-state tuple index follows the specific
model output convention, including any embedding state and final normalization.
It requires exact same-runtime logits with capture off versus on, and a
repeated tensor match. Use a fixed CPU runtime and dtype for this identity
control. Reports contain an aggregate snapshot digest, dependency versions,
prefix hashes, position, vector digests and candidate logits.

## Study design after capture conformance

1. **Bind the capture to the task.** Use the separately maintained
   target-resolution fixtures and their owner-derived labels. Store the
   effective checkpoint and adapter digests, tokenizer/template/runtime
   versions, exact rendered token-prefix and projected candidate-set hashes,
   input-evidence reference, task/trace/invocation IDs, capture hook, dtype and
   token offset. Record padding, attention mask, position IDs and cache policy.
   Observe after prompt compilation and before sampling the first choice token.
   The model-facing input excludes scorer fields. Keep tensor artifacts
   bounded and access-controlled. Observatory can consume evidence references
   in a later read-only projection.
2. **Separate discovery from confirmation.** Freeze private held-out task
   families, scene-label ownership and scoring before viewing their traces.
   Give each arm the same candidate pool and prompt, and include stale, missing,
   ambiguous and unique cases. Counterbalance label/choice tokens and
   candidate order across paired templates. Keep prompt text, owner evidence,
   gold label and decision separately versioned. Fit layer, feature, threshold
   and stopping rules on discovery/calibration only.
3. **Compare matched observations.** Measure exact target choice, unsupported
   proposals, abstention, family-wide uncertainty and total cost. Compare
   trace-only, informed trace-only, direct structured owner-evidence matching,
   and the activation signal against shuffled labels and mismatched signals.
   Freeze prompts, resource caps and allowed alternatives for all arms.
4. **Test selective intervention separately.** In the trusted offline backend,
   prespecify one hook and one fitted subspace. Verify a no-op hook first, then
   test unique↔ambiguous donor swaps while retaining the receiver prefix,
   position and candidate pool. Compare within-state donors and matched
   random subspaces, and report target identity and collateral effects as
   well as the directional logit margin. A larger proposal margin for an
   ambiguous scene can support a mechanism hypothesis while worsening decision
   quality. Account for every assigned pair, including absent captures or
   invalid responses. [PyTorch module hook API](https://docs.pytorch.org/docs/stable/generated/torch.nn.Module).

Workbench may use a qualified signal to advise search. UAH owns semantic
admission and the execution lease. Environment owners own effect evidence.
Frame refinements and learned structures remain quarantined until replay,
counterexample, holdout, provenance, owner-review and rollback gates pass.
An encoder smoke, a causal-checkpoint smoke and a task outcome each answer
a different question. This study adds no runtime dependency or release claim.
