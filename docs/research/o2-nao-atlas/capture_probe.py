"""Capture a token vector from approved local files and print a compact receipt."""

import argparse
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path


MODEL_SHA = "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"
TOKENIZER_SHA = "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"
MAX_MODEL_BYTES = 128 * 1024 * 1024
CHOICES = (" A", " B", " C")
PROMPTS = tuple(
    f"Find the cup. The scene shows a red cup and a blue {object_name}. "
    "A: clarify. B: propose red cup. C: propose blue cup. Answer:"
    for object_name in ("bowl", "cup")
)


def sha_file(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def hash_json(value):
    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def encoder_fixture(model, tokenizer, *, include_vectors=False):
    if sha_file(model) != MODEL_SHA or sha_file(tokenizer) != TOKENIZER_SHA:
        raise ValueError(
            "Encoder fixture or tokenizer SHA-256 differs from the pinned source"
        )
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(
        str(model), options, providers=["CPUExecutionProvider"]
    )
    tok = Tokenizer.from_file(str(tokenizer))
    rows = []
    vectors = []
    for prompt in (*PROMPTS, PROMPTS[0]):
        encoded = tok.encode(prompt)
        inputs = {
            "input_ids": [encoded.ids],
            "attention_mask": [encoded.attention_mask],
            "token_type_ids": [encoded.type_ids],
        }
        # Exclude tokenizer-added boundary tokens from the text-token position.
        pos = max(
            i for i, special in enumerate(encoded.special_tokens_mask) if not special
        )
        hidden = session.run(
            ["last_hidden_state"],
            {name: np.asarray(value, dtype=np.int64) for name, value in inputs.items()},
        )[0]
        vector = hidden[0, pos]
        if vector.shape != (384,) or not np.isfinite(vector).all():
            raise ValueError("Unexpected or nonfinite encoder token vector")
        vectors.append(vector.copy())
        rows.append(
            {
                "input_ids_sha256": hash_json(encoded.ids),
                "padded_token_count": len(encoded.ids),
                "active_token_count": sum(encoded.attention_mask),
                "selected_token_index": pos,
                "selected_token_id": encoded.ids[pos],
                "native_dtype": str(vector.dtype),
                "vector_sha256": hashlib.sha256(
                    vector.astype("<f4").tobytes()
                ).hexdigest(),
            }
        )
        if include_vectors:
            rows[-1]["vector"] = vector.tolist()
    if rows[0] != rows[2] or rows[0]["vector_sha256"] == rows[1]["vector_sha256"]:
        raise ValueError("Encoder fixture repeat or contrast check failed")
    return {
        "kind": "catalog_encoder_fixture",
        "observation": "last_hidden_state at last non-special input token",
        "model_sha256": MODEL_SHA,
        "tokenizer_sha256": TOKENIZER_SHA,
        "onnxruntime": ort.__version__,
        "tokenizers": version("tokenizers"),
        "numpy": np.__version__,
        "width": 384,
        "rows": rows[:2],
        "repeat_equal": True,
        "contrast_l2": float(np.linalg.norm(vectors[0] - vectors[1])),
    }


def verify_checkpoint(directory, manifest):
    expected = json.loads(manifest.read_text(encoding="utf-8"))
    required = {
        "config.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "model.safetensors",
    }
    allowed = required | {
        "special_tokens_map.json",
        "generation_config.json",
        "vocab.json",
        "merges.txt",
        "added_tokens.json",
    }
    actual = {path.name: path for path in directory.iterdir()}
    if not required <= set(actual) <= allowed or set(expected) != set(actual):
        raise ValueError(
            "Provide a flat, complete GPT-2 snapshot and its exact filename/hash map"
        )
    if any(path.is_symlink() or not path.is_file() for path in actual.values()):
        raise ValueError("Checkpoint must contain regular files")
    if sum(path.stat().st_size for path in actual.values()) > MAX_MODEL_BYTES:
        raise ValueError("Tiny checkpoint limit is 128 MiB of local files")
    if any(sha_file(path) != expected[name] for name, path in actual.items()):
        raise ValueError("Local checkpoint file digest mismatch")
    config = json.loads(actual["config.json"].read_text(encoding="utf-8"))
    if config.get("model_type") != "gpt2" or config.get("auto_map"):
        raise ValueError("This capture smoke supports built-in GPT-2 only")
    if (
        not 1 <= config["n_layer"] <= 4
        or not 1 <= config["n_embd"] <= 256
        or config["n_positions"] > 1024
        or config["vocab_size"] > 60000
        or (config.get("n_inner") or 0) > 1024
    ):
        raise ValueError("Checkpoint exceeds the tiny architecture limits")
    return hash_json(expected)


def causal_checkpoint(directory, manifest, state_index, *, include_vectors=False):
    snapshot_sha = verify_checkpoint(directory, manifest)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    import transformers
    from transformers import AutoTokenizer, GPT2LMHeadModel

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    options = {"local_files_only": True, "trust_remote_code": False}
    tokenizer = AutoTokenizer.from_pretrained(directory, **options)
    model = GPT2LMHeadModel.from_pretrained(
        directory,
        local_files_only=True,
        use_safetensors=True,
        torch_dtype=torch.float32,
    ).eval()
    if not 0 <= state_index <= model.config.n_layer:
        raise ValueError("Hidden-state tuple index exceeds the configured layers")
    rows = []
    for prompt in PROMPTS:
        ids = tokenizer.encode(prompt, add_special_tokens=False)
        continuations = [
            tokenizer.encode(prompt + choice, add_special_tokens=False)
            for choice in CHOICES
        ]
        if not 1 <= len(ids) <= min(128, model.config.n_positions) or any(
            tokens[:-1] != ids for tokens in continuations
        ):
            raise ValueError(
                "Expected an unchanged prompt prefix and single-token choices"
            )
        choice_ids = [tokens[-1] for tokens in continuations]
        if len(set(choice_ids)) != len(CHOICES):
            raise ValueError("Expected distinct choice token IDs")
        inputs = torch.tensor([ids])
        with torch.inference_mode():
            baseline = model(inputs, use_cache=False, return_dict=True).logits[0, -1]
            captured = model(
                inputs, use_cache=False, output_hidden_states=True, return_dict=True
            )
            repeat = model(
                inputs, use_cache=False, output_hidden_states=True, return_dict=True
            )
        vector = captured.hidden_states[state_index][0, -1]
        if not torch.equal(baseline, captured.logits[0, -1]) or not torch.equal(
            vector, repeat.hidden_states[state_index][0, -1]
        ):
            raise ValueError("Capture parity or repeated-vector check failed")
        rows.append(
            {
                "input_ids_sha256": hash_json(ids),
                "token_count": len(ids),
                "selected_token_index": len(ids) - 1,
                "choice_token_ids": choice_ids,
                "choice_logits": baseline[choice_ids].tolist(),
                "native_dtype": str(vector.dtype),
                "width": vector.numel(),
                "vector_sha256": hashlib.sha256(
                    vector.numpy().astype("<f4").tobytes()
                ).hexdigest(),
            }
        )
        if include_vectors:
            rows[-1]["vector"] = vector.tolist()
    if any(rows[0][key] != rows[1][key] for key in ("token_count", "choice_token_ids")):
        raise ValueError(
            "Paired prompts must have matched token counts and choice identity"
        )
    return {
        "kind": "local_causal_checkpoint_smoke",
        "snapshot_sha256": snapshot_sha,
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "cpu_threads": 1,
        "hidden_state_tuple_index": state_index,
        "logit_parity": True,
        "repeat_equal": True,
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    encoder = modes.add_parser("encoder-fixture")
    encoder.add_argument("model", type=Path)
    encoder.add_argument("tokenizer", type=Path)
    causal = modes.add_parser("causal-checkpoint")
    causal.add_argument("directory", type=Path)
    causal.add_argument("manifest", type=Path)
    causal.add_argument("--state-index", type=int, required=True)
    for mode in (encoder, causal):
        mode.add_argument("--include-vectors", action="store_true",
                          help="Include the two synthetic prompts’ full vectors in the JSON receipt.")
    args = parser.parse_args()
    try:
        if args.mode == "encoder-fixture":
            result = encoder_fixture(args.model, args.tokenizer, include_vectors=args.include_vectors)
        else:
            result = causal_checkpoint(args.directory, args.manifest, args.state_index,
                                       include_vectors=args.include_vectors)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ImportError, KeyError, OSError, ValueError) as exc:
        parser.exit(2, f"Capture preflight failed: {exc}\n")


if __name__ == "__main__":
    main()
