"""Compare text-only and one-hop frame-conditioned descriptors on the frozen O2 split."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from build_nao_view import checked, encode
from check_alignment import fit_similarity, rms


def compare(study, vectors):
    nodes = study["nodes"]
    row = {n["id"]: i for i, n in enumerate(nodes)}
    target = np.array([n["graph"] for n in nodes])
    levels = np.array([n["ab"] for n in nodes])
    train = np.flatnonzero([n["anchor"] for n in nodes])
    test = np.setdiff1d(np.arange(len(row)), train)
    children = {}
    for parent, child in study["edges"]:
        children.setdefault(row[parent], []).append(row[child])

    def compose(identity):
        mixed = vectors.copy()
        for parent, members in children.items():
            mixed[parent] = .75 * vectors[parent] + .25 * vectors[identity[members]].mean(axis=0)
            mixed[parent] /= np.linalg.norm(mixed[parent])
        return mixed

    def residuals(v):
        centered = v - v[train].mean(axis=0)
        _, _, basis = np.linalg.svd(centered[train], full_matrices=False)
        prediction, _ = fit_similarity(centered @ basis[:3].T, target, train)
        return prediction - target

    base = residuals(vectors)
    conditioned = residuals(compose(np.arange(len(row))))
    rng = np.random.default_rng(41)
    shams = []
    for _ in range(256):
        identity = np.arange(len(row))
        for level in np.unique(levels):
            group = np.flatnonzero(levels == level)
            identity[group] = rng.permutation(group)
        shams.append(rms(residuals(compose(identity))[test]))
    by_subset = {}
    for label, subset in (("calibration", train), ("held_out", test),
                          ("held_out_parents", [i for i in test if i in children]),
                          ("held_out_leaves", [i for i in test if i not in children])):
        by_subset[label] = {"n": len(subset), "text_rms": rms(base[subset]),
                            "with_children_rms": rms(conditioned[subset])}
    score = by_subset["held_out"]["with_children_rms"]
    return {"subsets": by_subset, "sham_median": float(np.median(shams)),
            "shams_at_or_below": int(np.count_nonzero(np.array(shams) <= score)),
            "shams": len(shams), "held_out_improved": sum(
                bool(np.linalg.norm(conditioned[i]) < np.linalg.norm(base[i])) for i in test)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("tokenizer", type=Path)
    args = parser.parse_args()
    blob = args.html.read_bytes().split(b'<script id="study" type="application/json">', 1)[1].split(b"</script>", 1)[0]
    if hashlib.sha256(blob).hexdigest() != "30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d":
        raise ValueError("Expected the frozen NAO study")
    study = json.loads(blob)
    vectors = encode([n["text"] for n in study["nodes"]],
                     checked(args.model, "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"),
                     checked(args.tokenizer, "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"))
    print(json.dumps(compare(study, vectors.astype(float)), indent=2))
