"""Offline NumPy-only check of a frozen O2 JSON study; never executes HTML."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np


REGISTRY_SHA256 = "d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460"
REGISTRY_REVISION = "e76ba7eafbd90f9ed239a65f741d2598ecd033cb"
REGISTRY_PATH = "docs/neural_workbench/data/ab_registry_input.json"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rms(delta):
    return float(np.sqrt(np.mean(np.sum(delta**2, axis=1))))


def fit_similarity(x, y, train, target_indices=None, proper=False):
    """Least squares row-vector fit, nonnegative scale, no held-out fitting."""
    target_indices = train if target_indices is None else target_indices
    mx, my = x[train].mean(0), y[target_indices].mean(0)
    xc, yc = x[train] - mx, y[target_indices] - my
    denominator = float(np.sum(xc**2))
    if denominator <= 0 or np.linalg.matrix_rank(xc) < 3:
        raise ValueError("Training source must have nonzero full-rank 3D spread")
    u, singular, vt = np.linalg.svd(xc.T @ yc)
    signs = np.ones(3)
    if proper:
        signs[-1] = 1.0 if np.linalg.det(u @ vt) >= 0 else -1.0
    rotation = (u * signs) @ vt
    scale = max(0.0, float(singular @ signs) / denominator)
    translation = my - mx @ rotation * scale
    prediction = x @ rotation * scale + translation
    return prediction, {
        "R": rotation.tolist(), "scale": scale, "translation": translation.tolist(),
        "determinant": float(np.linalg.det(rotation)),
    }


def pairwise(x):
    return np.linalg.norm(x[:, None, :] - x[None, :, :], axis=2)


def graph_from_registry(raw):
    rows = json.loads(raw)["objects"]
    objects = {row["object_id"]: row for row in rows}
    ids = sorted(objects)
    lookup = {key: i for i, key in enumerate(ids)}
    distances = np.full((len(ids), len(ids)), np.inf)
    np.fill_diagonal(distances, 0)
    for key, row in objects.items():
        for child in row.get("decomposes_to", []):
            if child in lookup:
                i, j = lookup[key], lookup[child]
                distances[i, j] = distances[j, i] = 1
    for k in range(len(ids)):
        distances = np.minimum(distances, distances[:, [k]] + distances[[k], :])
    finite = np.isfinite(distances)
    keep = finite[np.argmax(finite.sum(1))]
    selected = [key for key, present in zip(ids, keep) if present]
    distances = distances[np.ix_(keep, keep)]
    center = np.eye(len(selected)) - np.ones((len(selected), len(selected))) / len(selected)
    values, vectors = np.linalg.eigh(-0.5 * center @ distances**2 @ center)
    coords = vectors[:, -3:][:, ::-1] * np.sqrt(np.maximum(values[-3:][::-1], 0))
    spectrum = {
        "negative_eigenvalue_count": int(np.sum(values < -1e-10)),
        "negative_absolute_mass_fraction": float(np.sum(abs(values[values < 0])) / np.sum(abs(values))),
        "top_three_positive_mass_fraction": float(np.sum(values[-3:]) / np.sum(values[values > 0])),
    }
    edges = sorted((key, child) for key in selected
                   for child in objects[key].get("decomposes_to", []) if child in selected)
    return selected, coords, distances, spectrum, edges


def synthetic_controls():
    rng = np.random.default_rng(1708)
    x = rng.normal(size=(36, 3))
    train, test = np.arange(24), np.arange(24, 36)
    q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    q[:, -1] *= np.linalg.det(q)
    results = {}
    for name, rotation in (("proper", q), ("reflection", q @ np.diag([-1, 1, 1]))):
        y = x @ rotation * 2.5 + np.array([1.0, -2.0, 0.5])
        results[name] = {}
        for proper in (False, True):
            pred, transform = fit_similarity(x, y, train, proper=proper)
            results[name]["SO3" if proper else "O3"] = {
                "test_rms": rms((pred - y)[test]),
                "determinant": transform["determinant"],
            }
    assert results["proper"]["O3"]["test_rms"] < 1e-12
    assert results["proper"]["SO3"]["test_rms"] < 1e-12
    assert results["reflection"]["O3"]["test_rms"] < 1e-12
    assert results["reflection"]["SO3"]["test_rms"] > 0.1
    return results


def analyze(html, registry_raw, seed, shuffles):
    match = re.search(rb'<script\s+id="study"\s+type="application/json">(.*?)</script>', html, re.S)
    if match is None:
        raise ValueError("Expected exactly identified inert study JSON")
    data = json.loads(match[1])
    nodes = data["nodes"]
    ids = [n["id"] for n in nodes]
    if len(set(ids)) != 36 or len(ids) != 36:
        raise ValueError("Expected 36 unique paired objects")
    x = np.array([n["pc"] for n in nodes], dtype=float)
    y = np.array([n["graph"] for n in nodes], dtype=float)
    if x.shape != (36, 3) or y.shape != x.shape or not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Expected finite 36 by 3 arrays")
    if not all(type(n["anchor"]) is bool for n in nodes):
        raise ValueError("Split labels must be booleans")
    train = np.array([i for i, n in enumerate(nodes) if n["anchor"]])
    test = np.array([i for i, n in enumerate(nodes) if not n["anchor"]])
    assert (len(train), len(test)) == (24, 12)
    order = sorted(range(36), key=lambda i: hashlib.sha256(ids[i].encode()).digest())
    assert set(test) == set(order[::3]), "Split differs from frozen ID-hash rule"
    graph_ids, graph_coords, distances, spectrum, edges = graph_from_registry(registry_raw)
    assert set(graph_ids) == set(ids), "Pinned catalog component differs"
    assert sorted(map(tuple, data["edges"])) == edges, "Declared directed edge list differs"
    reorder = [graph_ids.index(key) for key in ids]
    graph_coords = graph_coords[reorder]
    distances = distances[np.ix_(reorder, reorder)]
    pd_graph = pairwise(y)
    pd_recomputed = pairwise(graph_coords)
    graph_difference = float(np.max(abs(pd_graph - pd_recomputed)))
    assert graph_difference < 3e-6, "Graph sites do not reproduce up to rigid basis changes"
    upper = np.triu_indices(36, 1)
    native = distances[upper]
    layout = pd_graph[upper]
    stress = float(np.sqrt(np.sum((layout - native)**2) / np.sum(native**2)))
    centroid = y[train].mean(0)
    baseline_test = rms(y[test] - centroid)
    if baseline_test <= 0:
        raise ValueError("Cannot normalize by a zero held-out centroid RMS")
    baseline_train = rms(y[train] - centroid)
    rng = np.random.default_rng(seed)
    permutations = [rng.permutation(train) for _ in range(shuffles)]
    out = {
        "html_sha256": digest(html), "study_json_sha256": digest(match[1]),
        "registry_sha256": digest(registry_raw), "numpy_version": np.__version__,
        "n": 36, "train_n": 24, "test_n": 12, "seed": seed,
        "shuffles": shuffles, "units": "graph-layout coordinate units",
        "centroid": {"train_rms": baseline_train, "test_rms": baseline_test},
        "graph_check": {"max_pairwise_difference": graph_difference,
                        "directed_catalog_edges_match": True, "directed_edge_count": len(edges),
                        "layout_vs_native_shortest_path_stress": stress,
                        "mds_spectrum": spectrum},
        "synthetic_controls": synthetic_controls(), "models": {},
    }
    for proper in (False, True):
        name = "SO3" if proper else "O3"
        pred, transform = fit_similarity(x, y, train, proper=proper)
        errors = np.linalg.norm(pred - y, axis=1)
        null_errors = np.array([
            np.linalg.norm(fit_similarity(x, y, train, perm, proper)[0] - y, axis=1)
            for perm in permutations
        ])
        null_rms = np.sqrt(np.mean(null_errors[:, test]**2, axis=1))
        test_rms = rms((pred-y)[test])
        count = int(np.sum(null_rms <= test_rms))
        shape_error = float(np.max(abs(pairwise(pred) - pairwise(x)*transform["scale"])))
        assert shape_error < 1e-10
        pair_stress = {}
        for split_name, indices in (("train", train), ("test", test)):
            tri = np.triu_indices(len(indices), 1)
            source_distances = pairwise(x[indices])[tri] * transform["scale"]
            target_distances = pairwise(y[indices])[tri]
            pair_stress[split_name] = float(np.sqrt(
                np.sum((source_distances-target_distances)**2) / np.sum(target_distances**2)))
        out["models"][name] = {
            **transform, "train_rms": rms((pred-y)[train]), "test_rms": test_rms,
            "relative_test_rms": test_rms / baseline_test,
            "relative_rms_reduction": 1 - test_rms / baseline_test,
            "shape_max_error": shape_error,
            "source_vs_target_pairwise_stress": pair_stress,
            "null_median_rms": float(np.median(null_rms)),
            "null_min_rms": float(np.min(null_rms)),
            "null_max_rms": float(np.max(null_rms)),
            "null_count_at_most_observed": count,
            "null_empirical_rank": count + 1,
            "null_lower_tail_fraction_plus_one": (count + 1)/(shuffles + 1),
            "per_object": [
                {"id": key, "split": "train" if i in train else "test",
                 "error": float(errors[i]), "error_over_test_centroid_rms": float(errors[i]/baseline_test),
                 "centroid_error": float(np.linalg.norm(y[i]-centroid)),
                 "shuffled_median_error": float(np.median(null_errors[:, i]))}
                for i, key in enumerate(ids)
            ],
        }
        if not proper:
            stored_pred = np.array([n["aligned"] for n in nodes])
            stored_errors = np.array([n["error"] for n in nodes])
            out["stored_check"] = {
                "max_prediction_difference": float(np.max(abs(pred-stored_pred))),
                "max_error_difference": float(np.max(abs(errors-stored_errors))),
                "summary_differences": {key: float(value-data[key]) for key, value in (
                    ("heldout", test_rms), ("fit", rms((pred-y)[train])),
                    ("centroid", baseline_test), ("sham", float(np.median(null_rms))))},
                "max_sham_median_difference": float(np.max(abs(
                    np.median(null_errors, axis=0) - np.array([n["shamMedian"] for n in nodes])))),
            }
    checks = out["stored_check"]
    checks["reproduces_at_embedded_precision"] = bool(
        checks["max_prediction_difference"] < 1e-5
        and checks["max_error_difference"] < 6e-5
        and checks["max_sham_median_difference"] < 6e-5
        and max(abs(v) for v in checks["summary_differences"].values()) < 1e-5)
    flipped = x @ np.diag([-1.0, 1.0, 1.0])
    original_pred = fit_similarity(x, y, train)[0]
    flipped_o3 = fit_similarity(flipped, y, train)[0]
    flipped_so3 = fit_similarity(flipped, y, train, proper=True)[0]
    out["basis_sign_control"] = {
        "O3_max_prediction_difference": float(np.max(abs(flipped_o3-original_pred))),
        "SO3_test_rms_after_source_axis_flip": rms((flipped_so3-y)[test]),
    }
    assert out["basis_sign_control"]["O3_max_prediction_difference"] < 1e-10
    return out


def markdown(result):
    lines = ["# Frozen O2 alignment residual check", "",
             "This study measures how closely a single similarity transform maps MiniLM text positions to a three-dimensional layout of the NAO composition graph.", "",
             "## Provenance and reproduction", "",
             f"Input HTML SHA-256: `{result['html_sha256']}`.",
             f"Embedded JSON SHA-256: `{result['study_json_sha256']}`.",
             f"Catalog SHA-256: `{result['registry_sha256']}`.",
             f"Workbench source: [{REGISTRY_REVISION[:7]} catalog](https://github.com/juanbendek-aily/Neural-Wokbench/blob/{REGISTRY_REVISION}/{REGISTRY_PATH}).",
             f"NumPy {result['numpy_version']}; 36 pairs; fixed 24/12 split; seed {result['seed']}; {result['shuffles']} null fits per convention.", "",
             "```sh", "python check_alignment.py index.html --registry ab_registry_input.json --markdown RESIDUAL-CHECK.md", "```", "",
             "Alternatively pass `--registry-repo PATH` to read the pinned catalog with Git; no checkout or ref is changed. The catalog hash is enforced. Only the inert study JSON is read; HTML/JS never executes. This script does not rerun the encoder or fit PCA.", "",
             "## Fit convention", "",
             "Rows are observations: `prediction = x @ R * s + t`. All means, covariance, scale and translation use calibration pairs only. O(3) allows reflection; SO(3) constrains determinant +1. Scale is nonnegative. RMS is sqrt(mean squared Euclidean point error), not coordinatewise RMSE.", "",
             "A calibration-target-centroid prediction is the baseline. Relative held-out RMS is model test RMS divided by that baseline's test RMS. The reference graph includes the full component: this is held-out correspondence evaluation, not a new-node or unseen-graph experiment.", "",
             "## Aggregate results", "",
             "| Fit | det(R) | scale | Calibration RMS | Held-out RMS | Relative held-out RMS | RMS reduction vs centroid | Null median RMS | Diagnostic lower-tail fraction |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for key in ("O3", "SO3"):
        v = result["models"][key]
        lines.append(f"| {key} | {v['determinant']:.6f} | {v['scale']:.6f} | {v['train_rms']:.6f} | {v['test_rms']:.6f} | {v['relative_test_rms']:.6f} | {100*v['relative_rms_reduction']:.3f}% | {v['null_median_rms']:.6f} | {v['null_lower_tail_fraction_plus_one']:.6f} |")
    lines += ["", f"Centroid calibration/test RMS: {result['centroid']['train_rms']:.6f} / {result['centroid']['test_rms']:.6f} graph-layout units.", "",
             "On this frozen basis the O(3) solution already has determinant +1, so the SO(3) constraint adds no error. The reflection control below confirms that the implementations do differ when reflection is required.", "",
              "Both constrained fits are predeclared comparisons, not selection of a winner after viewing holdout outcomes. No unaligned-coordinate baseline is interpreted because the two bases have arbitrary origin, sign and scale.", "",
              "## Null interpretation", "",
              "Shuffle calibration target IDs only, refit on those corrupted training correspondences, and score against unchanged held-out pairs. The rank is `1 + count(null_RMS <= observed_RMS)`; the diagnostic plus-one tail fraction is rank/(B+1). These are alignment-destruction controls, not an exact/calibrated permutation significance test without an exchangeability argument. No multiplicity or confirmatory inference is claimed.", ""]
    for key, v in result["models"].items():
        lines.append(f"{key}: rank {v['null_empirical_rank']}/{result['shuffles']+1}; {v['null_count_at_most_observed']} null fits at most observed; null range {v['null_min_rms']:.6f}–{v['null_max_rms']:.6f}.")
        lines.append(f"Source-vs-target pairwise shape stress using the SAME training-fitted scale: calibration {v['source_vs_target_pairwise_stress']['train']:.6f}; held-out {v['source_vs_target_pairwise_stress']['test']:.6f}. Pairwise comparisons overlap and are not independent samples.")
    lines += ["", "## Stored values and controls", "", "```json", json.dumps({"stored": result["stored_check"], "graph": result["graph_check"], "synthetic": result["synthetic_controls"], "basis_sign": result["basis_sign_control"]}, indent=2), "```", "",
              "Stored PCs/graph/predictions are rounded to six decimals, residuals/null medians to four; tolerances are 1e-5 and 6e-5 respectively. This reproduces the rounded embedded study, not original hidden-state tensors. Both known proper-transform and reflection cases are tested on separate synthetic points; SO(3) must fail the reflection-only control. Both real fitted predictions preserve source pairwise distances up to their fitted uniform scale (max discrepancy <1e-10).", "",
              "Graph reproduction compares pairwise distances rather than exact eigenvector signs. Catalog edges are undirected/unweighted for shortest paths and classical 3D MDS. Native directed composition/topology is not changed by that display. Negative eigenvalues mean the graph distances are not exactly Euclidean; three-axis truncation adds further distortion. The spectrum fractions and normalized stress above make these limits explicit. A visual region is not an empirical neural boundary.", "",
              "PCA/MDS axis sign ambiguity makes the determinant basis-dependent. Flipping one display basis can interchange proper/reflected conventions without changing its intrinsic geometry. O(3) fitting is invariant to such basis sign changes; forcing SO(3) is a declared display restriction, not evidence of physical chirality or neural mismatch. Degenerate eigenspaces can also rotate without changing distances.", "",
              "## Per-object deviations", "",
              "Every distance below is in graph-layout coordinate units; normalized e/B is dimensionless with the SAME held-out centroid RMS B for all objects. It is not a percent of an object's own baseline, an effect error or a confidence interval.", "",
              "| Object | Split | O(3) e | SO(3) e | O(3) e/B | SO(3) e/B | Centroid e | O(3) shuffled median e |", "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for a, b in zip(result["models"]["O3"]["per_object"], result["models"]["SO3"]["per_object"]):
        lines.append(f"| `{a['id']}` | {a['split']} | {a['error']:.6f} | {b['error']:.6f} | {a['error_over_test_centroid_rms']:.6f} | {b['error_over_test_centroid_rms']:.6f} | {a['centroid_error']:.6f} | {a['shuffled_median_error']:.6f} |")
    lines += ["", "## Scope limits", "",
              "The frozen coordinates are 3D PCs of catalog-text MiniLM embeddings, not an acting-policy activation atlas. This check cannot establish skill usefulness, neural causality, ontology refinement, new AB objects or H2 qualification. The 12 holdout pairs are already known and this is a retrospective reproducibility audit, not fresh confirmatory evidence. All learned alignment parameters use the original calibration subset; no hand-tuning or new model inference occurred.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--registry", type=Path)
    group.add_argument("--registry-repo", type=Path)
    parser.add_argument("--seed", type=int, default=41)
    parser.add_argument("--shuffles", type=int, default=256)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args()
    if args.shuffles < 1:
        parser.error("--shuffles must be positive")
    raw = (args.registry.read_bytes() if args.registry else subprocess.check_output(
        ["git", "-C", str(args.registry_repo), "show", f"{REGISTRY_REVISION}:{REGISTRY_PATH}"]))
    if digest(raw) != REGISTRY_SHA256:
        raise ValueError(f"Wrong registry identity: {digest(raw)}")
    result = analyze(args.html.read_bytes(), raw, args.seed, args.shuffles)
    output = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.json:
        args.json.write_text(output)
    if args.markdown:
        args.markdown.write_text(markdown(result))
    print(json.dumps({"models": {k: {f: v[f] for f in ("determinant", "train_rms", "test_rms", "relative_test_rms", "null_empirical_rank", "null_lower_tail_fraction_plus_one")} for k, v in result["models"].items()}, "stored_check": result["stored_check"], "graph_check": result["graph_check"]}, indent=2))


if __name__ == "__main__":
    main()
