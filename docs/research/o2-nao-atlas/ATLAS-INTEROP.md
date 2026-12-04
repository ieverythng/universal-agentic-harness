# Reference-atlas interoperability and a bounded NAO feasibility path

Checked 4 December 2026, O2-ATLAS-REGIONS-02. Research proposal, not an
instrumented NAO result, runtime integration or execution authorization.
Input: approved ten-path O2 snapshot on base
`49c729bdd57486f9da0ed451b01567b2f18776a4`. The comparisons below use the observation units and releases identified in the source table.

## Exact references and observation units

| Requested reference | What it identifies | What it does not identify |
| --- | --- | --- |
| [Neuron Lens, Qwen3-8B L14 heads](https://neuron-lens.com/qwen3-8b/L14/heads) | A zero-based layer's attention-head catalog. A query head has QK attention selection and OV writes; query and KV head indices differ. | A neuron pole, a NAO skill, an activation-space coordinate or an exact model checkpoint digest. |
| [Goodfire dated public neuron atlas, middle filter](https://static.goodfire.ai/neuron-atlas/2026-11-09-082204/public_neuron_atlas-sample-3000-v2.html?l=middle) | A dated Qwen3.6 neuron-atlas viewer. Its paper studies routed MoE neuron-poles, subcircuits, firing examples and intervention effects. | An attention-head atlas, a Qwen3-8B catalog, an AB level or proof that a text description predicts NAO task success. |
| [lyramakesmusic/neuron-explorer](https://github.com/lyramakesmusic/neuron-explorer) | Qwen3.5-4B dense-MLP-channel steering and rollout inspection, with optional lenses and separate corpus artifacts. | A shared checkpoint with either reference above, persistent weight editing or a ready UAH adapter. |

A behavior such as retrying or choosing `scan` is an outcome under a task and
history. A head/neuron can contribute to many behaviors, and a behavior can
depend on many units. Atlas search matches are candidate hypotheses, not a
one-to-one behavior-to-component dictionary. Display coordinates, lens token
rankings, signed activations and owner-verified outcomes need separate fields.

## 1. Neuron Lens: useful public tables, unresolved model identity

The [source README](https://github.com/stdlogits/neuron-lens/blob/00189abd72ca15e15392a6ba7d372a683ffa7579/README.md)
describes native neuron/head reads from weights, corpus activations and token
drivers. Its Qwen3-8B has 36 layers, 32 query heads per layer, eight KV heads,
128 channels per head and a 4,096-wide residual. Signed MLP poles are distinct
from heads. Lens directions are not themselves calibrated intervention magnitudes.
Code is [MIT](https://github.com/stdlogits/neuron-lens/blob/00189abd72ca15e15392a6ba7d372a683ffa7579/LICENSE);
the catalog and lens cards separately declare CC BY 4.0. Source excerpts/media
can retain additional corpus rights. No blanket redistribution clearance follows.

### Pins and small-data access

- Source observed HEAD: `00189abd72ca15e15392a6ba7d372a683ffa7579`.
- [Catalog](https://huggingface.co/datasets/stdlogits/neuron-lens/tree/0eba64fbe5a2b6948ccca662aca284cfeee04627):
  `0eba64fbe5a2b6948ccca662aca284cfeee04627`.
- Its [dataset card](https://huggingface.co/datasets/stdlogits/neuron-lens/blob/0eba64fbe5a2b6948ccca662aca284cfeee04627/README.md)
  names lens revision `41a0bc5f98`, resolved to
  `41a0bc5f988d4a5f738b26cc44c4d002c602b887`. Observed lens HEAD is
  `02b456f384469d61b35de4ec7cb987295f41b0c1`; five Qwen3-8B lens files have
  equal size and LFS hashes at the two lens revisions.
- No exact original Qwen3-8B weight/tokenizer revision was established from the
  inspected cards/loaders. `revision=None` defaults are not a reproducibility pin.
  The live site's backing revision was not verified by this source inspection.

The L14 head data are not a separate layer shard. Filter `layer == 14` from
`qwen3-8b/heads/*.parquet`, preserving `head` and `kv_head` (`head // 4`).
At the pinned catalog, `labels.parquet` is 217,644 bytes; labels+acts+reads total
12,702,563 bytes; adding drivers, sources, edges and firings totals 37,291,488
bytes. These are public artifact sizes, not downloaded files or peak RAM.
The whole dataset API reports 571,460,621,390 bytes of storage, so downloading
the repository indiscriminately is inappropriate.
[Size metadata](https://huggingface.co/api/datasets/stdlogits/neuron-lens?blobs=true).

The [guide](https://neuron-lens.com/guide) supplies example addresses and separates
direct wiring, contributions where a unit fires and co-firing. Its public
read-only MCP interface is an optional access path, not installed or exercised
here. At L14, the card qualifies the middle/workspace band's OV/QK reads as
weak. Labels are hypotheses produced from evidence, not verified behavior names.

### Hook and lens contract

For the inspected native implementation, a prospective capture point is the
input to `model.layers[14].self_attn.o_proj`; head `h` occupies
`[128*h:128*(h+1)]`. Its residual write uses the matching output-projection
columns. This is a source-derived integration proposal, not a tested host hook.
[Activation source](https://github.com/stdlogits/neuron-lens/blob/00189abd72ca15e15392a6ba7d372a683ffa7579/scripts/06_activations.py),
[head operators](https://github.com/stdlogits/neuron-lens/blob/00189abd72ca15e15392a6ba7d372a683ffa7579/neuron_lens/heads.py).

The [pinned lens card](https://huggingface.co/stdlogits/rs-lenses/blob/41a0bc5f988d4a5f738b26cc44c4d002c602b887/README.md)
distinguishes layer-output `out` from post-attention/MLP-input `mid`. Head writes
use R `mid.pt["J"][14]` and S `mid.pt["K"][14]`; input footprints use S
`out.pt["K"][13]`. Each full Qwen lens file is approximately 2.416 GB,
covering all layers; `scale.pt` is 1,198,485 bytes. Reads through R are scale-free,
and scale corrections matter when covectors/read rows are treated as vectors.

**Version conflict to resolve before replay:** source HEAD is preparing v3.
Its [arch loader](https://github.com/stdlogits/neuron-lens/blob/00189abd72ca15e15392a6ba7d372a683ffa7579/neuron_lens/arch.py)
can default R to branch `v3`, targeting a penultimate residual, while archived
public lens cards describe whole-model maps. Do not combine source HEAD defaults
with an archived catalog and assume the same readout. Freeze explicit artifacts,
target point and tokenizer, then verify a known released example.

## 2. Goodfire: a substantive paper, not just the earlier essay

[Tigges, Kowal, McGrath, Lewis and Cammarata, Neurons as an Interpretable Basis](https://www.goodfire.com/research/neurons-as-an-interpretable-basis),
10 November 2026, studies Qwen3.6-35B-A3B. A unit's signed SwiGLU gate-times-up
activation is weighted by expert routing; a neuron address needs layer, expert,
channel and pole. The study reports 95% description-based firing discrimination
against random text and 73% recovery relative to a perfect-reader damage
ceiling in strong-activation regimes. Neither is general prediction accuracy.
Its 2,734 representative neurons and low-effort labels have different coverage;
the `sample-3000-v2` filename is not proof of identical sample membership.
Thresholds, routed experts, token position and context matter. Example neurons
concerning retry or uncertainty are discovery leads, not NAO effect evidence.
[Paper PDF](https://www.goodfire.com/research/neurons-as-an-interpretable-basis/paper.pdf).

The exact requested shell returned HTTP 200 through a capped static fetch:
75,791 bytes, Last-Modified 10 November 2026 16:50:06 GMT, shell SHA-256
`45decf911e62fbbeb5c7a634be45f7eaf8621a5f28de38e213588da10553171c`.
This checksum covers the HTML response, not all linked data or its model.
The `l=middle` query is a viewer selection, not a model layer/hook definition.
No explicit redistribution license, exact original model digest or complete
dataset download size was established for this public release. Link to it;
do not assume another repository's MIT/CC license covers it. Shipped-JavaScript
behavior and payload reconstruction are GRILL's separate inspection.

The official [Qwen model metadata](https://huggingface.co/api/models/Qwen/Qwen3.6-35B-A3B)
currently identifies SHA `345d467b117d1fd5eda9b879a5988de9ae5f47a7`, Apache 2.0,
and 35,951,822,704 bf16 parameters. That current SHA does not prove the paper
used it. Parameter storage alone is approximately 71.9 GB decimal; the active
parameter count does not mean all inactive experts disappear from storage.

## 3. Neuron Explorer: an actionable pinned lens release, but not native UAH work

Observed source is [7ec363d2d9686802a1b4aa7c6d8a2627b1759159](https://github.com/lyramakesmusic/neuron-explorer/tree/7ec363d2d9686802a1b4aa7c6d8a2627b1759159),
dated 1 November 2026. The [README](https://github.com/lyramakesmusic/neuron-explorer/blob/7ec363d2d9686802a1b4aa7c6d8a2627b1759159/README.md)
describes signed neuron sweeps, rollout UMAP, live chat, lens reads and corpus
examples. Public sweep prompts concern identity, a snake game, orange and free
generation, not NAO tasks. Explorer code is MIT; model, lens and corpus rights
are separate. Corpus example files are not all shipped with source.

The [runtime](https://github.com/lyramakesmusic/neuron-explorer/blob/7ec363d2d9686802a1b4aa7c6d8a2627b1759159/explorer/runtime.py)
hooks dense MLP `down_proj` inputs, `silu(gate)*up`, and edits activations rather
than weights. Additive relative dose depends on median residual norm and down-
column norm; multiplicative dose scales a channel. Raw scalars, extrema-relative
display scores and token-lens probabilities are different scales. Defaults load
`Qwen/Qwen3.5-4B` without an exact revision; cache identity must be checked.

The separate [R/J++ release](https://huggingface.co/bubskee/qwen3.5-4b-r-jpp-lenses/tree/c1b9747f3861977df31482adc142eb3b38811546)
provides a stronger compatibility anchor: release
`c1b9747f3861977df31482adc142eb3b38811546` pins model
`851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`, width 2560, source block outputs
0–30, target block 31 before final RMSNorm. Its raw-residual FP32 maps account
for Qwen's `1 + weight` norm offset. Apache 2.0 and NOTICE apply. The release
evaluates 265 held-out items across five tasks using best-over-layer concept
recovery, not generated-answer accuracy or causal intervention success.
[Release contract](https://huggingface.co/bubskee/qwen3.5-4b-r-jpp-lenses/blob/c1b9747f3861977df31482adc142eb3b38811546/release.json),
[release README](https://huggingface.co/bubskee/qwen3.5-4b-r-jpp-lenses/blob/c1b9747f3861977df31482adc142eb3b38811546/README.md).

Small-metadata inventories report shipped Explorer caches at 205,244,094 bytes,
R/J++ release at 1,629,960,737 bytes and model shards at 9,319,828,096 bytes,
excluding dependencies/tokenizer overhead. These are download sizes, not peak
resident memory. The [lens API](https://huggingface.co/api/models/bubskee/qwen3.5-4b-r-jpp-lenses?blobs=true)
and [model API](https://huggingface.co/api/models/Qwen/Qwen3.5-4B?blobs=true)
were checked without downloading weights. Quantized compatibility is not
established by the release. Cache-only mode blocks model loading but is not a
verified wholly offline configuration; config/tokenizer/CDN dependencies require
separate inspection. Do not start the server or install its embedded agent.

## 4. What is feasible on this host?

Read-only observation during this pass: x86-64 Ryzen 5 5600H, 12 logical CPUs,
7.2 GiB total RAM, approximately 1.4 GiB available, 19 GiB swap with 3.3 GiB
used; `nvidia-smi` unavailable. `/data` is mounted with about 50 GiB free.
These are a momentary resource snapshot, not a complete accelerator inventory
or a benchmark. No fit, offload or quantized inference test ran.

| Activity | Feasibility judgment, not execution authorization |
| --- | --- |
| Read selected catalog labels/evidence and display external references | Plausible now using small selected tables or linked views; retain attribution and version/rights checks. |
| Reuse the current O2 MiniLM catalog embeddings | Existing demonstration only; these are catalog-text encoder activations, not the acting policy or any of the three reference checkpoints. |
| Full Qwen3-8B bf16 replay | Current official metadata lists 8,190,735,360 parameters, about 16.4 GB parameter storage before activations/lenses; not a supported fit on this snapshot. |
| Full Qwen3.5-4B Explorer replay | Model download alone exceeds total RAM; initial model load plus caches/lenses needs separate capacity planning. CPU fallback code does not establish practical performance. |
| Full Goodfire MoE reproduction | Roughly 71.9 GB bf16 parameter storage exceeds both current RAM and reported free `/data` space, before datasets. Requires another approved resource plan. |
| Quantized/offloaded or remote instrumented run | Possible research alternatives, not proven compatible or available. Numerical/backend changes require fresh anchor conformance. A text API without hooks cannot supply these measurements. |

Model-size arithmetic uses current [Qwen3-8B metadata](https://huggingface.co/api/models/Qwen/Qwen3-8B),
observed SHA `b968826d9c46dd6066d109eabc6255188de91218`, not a verified original
catalog checkpoint. No new dependencies or data were installed. Absence in one
standard cache glob is not a complete host-model inventory.

## 5. A defensible reference-atlas-guided NAO study

This is a proposed staged experiment. The separate [Workbench pilot](WORKBENCH-PILOT.md) uses text embeddings on a local candidate set.

1. **Start from qualified task traces.** Freeze a harmless recorded/sandbox NAO
   task set, frame, available effects, model profile, prompt/schema, independent
   verifier and cost budget. Retain baseline errors and abstentions. The current
   catalog geometry cannot establish policy improvement.
2. **Select one compatible reference route.** Qwen3-8B head tables are a small
   reference source, but exact original checkpoint identity remains unresolved.
   The Explorer lens release provides an explicit Qwen3.5-4B pin, but it is a
   different atlas and lacks NAO-task evidence. Goodfire addresses cannot be
   copied into either model. If identity cannot be established, mark the reused
   signal newly calibrated rather than exactly replicated.
3. **Pre-register a narrow signal.** For example, nominate a reference-derived
   retry/uncertainty hypothesis, then test it against matched lexical decoys and
   same-task counterexamples at a fixed pre-decision hook. Searching descriptions
   alone is not measurement. Freeze unit selection, pole, aggregation and token
   timing on discovery data before held-out task families.
4. **Pair captures to host decisions.** Store task/trace/invocation IDs, tensor
   hash, effective checkpoint/tokenizer/adapter/precision, hook and token offset,
   atlas/lens revision, preprocessing and decision/effect labels. Track routing
   fallback. Do not silently substitute MiniLM labels for policy activations.
5. **Compare equal-budget advice arms.** Use trace-only, correct reference-derived
   hints, shuffled/mismatched hints and cheap behavioral telemetry; compare
   selective within-model interventions separately from observational prediction.
   Include no-op and matched random-unit controls, correct non-use and collateral
   task failures. Holdout scores must include every assigned case, not only
   activated neurons, selected macros or successfully parsed model outputs.
6. **Keep authority outside the atlas.** A signal may advise bounded search or
   whether to verify further. It does not admit an operation, issue a lease,
   prove a robot effect or register an AB macro. Cross-model functional transfer
   needs its own paired intervention/holdout study, not a shared vocabulary label
   or a low Procrustes residual between unrelated display coordinates.

## Coverage and unresolved gates

Parent read primary paper sections and public metadata/cards, inspected capped
HTML response metadata, checked host resources and integrated two bounded source
children. Children inspected pinned repository text and metadata only. GRILL's
shipped-JS REA and DEV1/DEV2 outputs are separately owned; no verdict on them is
implied here. HTTP fetch success is not complete viewer/rendering validation.

Gaps include exact original checkpoint identity for Neuron Lens and Goodfire,
Goodfire artifact redistribution terms and full payload size, head/lens v3
version reconciliation, quantized/remote execution compatibility, and any
measured policy activation paired to these specific NAO tasks. No weights,
large datasets, model inference, interventions, live robot, training or external
publication occurred.
