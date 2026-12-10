"""Retrospective fixed-0.25 child-mix robustness; no acting-policy inference."""

import argparse
from collections import Counter
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import re
import time

import numpy as np

from check_alignment import fit_similarity, rms


STUDY_SHA = "30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d"
MODEL_SHA = "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"
TOKENIZER_SHA = "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"


def compose(vectors, children, identity):
    mixed = vectors.copy()
    for parent, members in children.items():
        mixed[parent] = 0.75 * vectors[parent] + 0.25 * vectors[identity[members]].mean(0)
        mixed[parent] /= np.linalg.norm(mixed[parent])
    return mixed


def score(vectors, target, train):
    centered = vectors - vectors[train].mean(0)
    _, _, basis = np.linalg.svd(centered[train], full_matrices=False)
    prediction, _ = fit_similarity(centered @ basis[:3].T, target, train)
    return np.linalg.norm(prediction - target, axis=1)


def audit(study, vectors, null_count):
    nodes = study["nodes"]
    if len(nodes) != 36 or vectors.shape != (36, 384):
        raise ValueError("Expected fixed 36-by-384 source")
    ids = [n["id"] for n in nodes]
    row = {key: i for i, key in enumerate(ids)}
    target = np.array([n["graph"] for n in nodes])
    levels = np.array([n["ab"] for n in nodes])
    categories = np.array([n["category"] for n in nodes])
    children = {}
    for parent, child in study["edges"]:
        children.setdefault(row[parent], []).append(row[child])
    mixed = compose(vectors, children, np.arange(36))
    original_test = np.flatnonzero([not n["anchor"] for n in nodes])
    groups = [("original", original_test)] + [
        (str(category), np.flatnonzero(categories == category))
        for category in sorted(set(categories))
    ]
    results = []
    base_pooled = np.empty(36)
    mix_pooled = np.empty(36)
    for label, test in groups:
        started = time.perf_counter()
        train = np.setdiff1d(np.arange(36), test)
        base, conditioned = score(vectors, target, train), score(mixed, target, train)
        baseline = rms(target[test] - target[train].mean(0))
        b = float(np.sqrt(np.mean(base[test]**2)))
        c = float(np.sqrt(np.mean(conditioned[test]**2)))
        rng = np.random.default_rng(41)
        shams = []
        for _ in range(null_count):
            identity = np.arange(36)
            for level in sorted(set(levels)):
                group = np.flatnonzero(levels == level)
                identity[group] = rng.permutation(group)
            sham = score(compose(vectors, children, identity), target, train)
            shams.append(float(np.sqrt(np.mean(sham[test]**2))))
        results.append({
            "group": label, "test_n": len(test), "train_n": len(train),
            "text_rms": b, "child_mix_rms": c, "centroid_rms": baseline,
            "rms_change": c - b, "relative_rms_reduction": 1 - c / b,
            "improved_objects": int(np.sum(conditioned[test] < base[test])),
            "text_over_centroid": b / baseline,
            "mix_over_centroid": c / baseline,
            "sham_n": null_count, "sham_median_rms": float(np.median(shams)),
            "sham_at_most_mix": int(np.sum(np.array(shams) <= c)),
            "plus_one_diagnostic_fraction": float((1 + np.sum(np.array(shams) <= c))/(null_count+1)),
            "elapsed_seconds": time.perf_counter() - started,
            "objects": [{"id": ids[i], "text_error": float(base[i]),
                         "mix_error": float(conditioned[i])} for i in test],
        })
        if label != "original":
            base_pooled[test], mix_pooled[test] = base[test], conditioned[test]
    original = results[0]
    if abs(original["text_rms"]-study["heldout"]) >= 1e-5:
        raise ValueError("Original text-only split failed stored RMS reproduction")
    categories_only = results[1:]
    return {
        "coefficient": 0.25, "seed": 41, "null_count": null_count,
        "category_counts": dict(Counter(str(c) for c in categories)),
        "original_stored_text_rms": study["heldout"],
        "original_stored_text_difference": original["text_rms"]-study["heldout"],
        "category_pooled_text_rms": float(np.sqrt(np.mean(base_pooled**2))),
        "category_pooled_mix_rms": float(np.sqrt(np.mean(mix_pooled**2))),
        "category_improved_count": sum(r["child_mix_rms"] < r["text_rms"] for r in categories_only),
        "category_count": len(categories_only),
        "pooled_improved_objects": int(np.sum(mix_pooled < base_pooled)),
        "macro_mean_relative_reduction": float(np.mean([r["relative_rms_reduction"] for r in categories_only])),
        "macro_median_relative_reduction": float(np.median([r["relative_rms_reduction"] for r in categories_only])),
        "category_relative_reduction_range": [float(min(r["relative_rms_reduction"] for r in categories_only)),
                                              float(max(r["relative_rms_reduction"] for r in categories_only))],
        "splits": results,
    }


def main():
    from build_nao_view import checked, encode

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("tokenizer", type=Path)
    parser.add_argument("--nulls", type=int, default=32)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.nulls < 1:
        parser.error("--nulls must be positive")
    html = args.html.read_bytes()
    match = re.search(rb'<script id="study" type="application/json">(.*?)</script>', html, re.S)
    if match is None or hashlib.sha256(match[1]).hexdigest() != STUDY_SHA:
        raise ValueError("Expected frozen O2 study JSON")
    study = json.loads(match[1])
    started = time.perf_counter()
    vectors = encode([n["text"] for n in study["nodes"]],
                     checked(args.model, MODEL_SHA), checked(args.tokenizer, TOKENIZER_SHA))
    encode_seconds = time.perf_counter() - started
    result = audit(study, vectors.astype(float), args.nulls)
    result["provenance"] = {
        "study_sha256": STUDY_SHA, "html_sha256": hashlib.sha256(html).hexdigest(),
        "model_sha256": MODEL_SHA, "tokenizer_sha256": TOKENIZER_SHA,
        "numpy": np.__version__, "encode_seconds": encode_seconds,
        "onnxruntime": version("onnxruntime"), "tokenizers": version("tokenizers"),
        "analysis_seconds": time.perf_counter()-started-encode_seconds,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "encoder_helper_sha256": hashlib.sha256(Path(__file__).with_name("build_nao_view.py").read_bytes()).hexdigest(),
        "fit_helper_sha256": hashlib.sha256(Path(__file__).with_name("check_alignment.py").read_bytes()).hexdigest(),
    }
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps({key: value for key, value in result.items() if key != "splits"}, indent=2))


if __name__ == "__main__":
    main()
