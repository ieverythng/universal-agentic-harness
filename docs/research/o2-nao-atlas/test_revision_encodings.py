"""Check the revision-encoding artifact against the frozen public study."""

import base64
import hashlib
import json
from pathlib import Path
import re

import numpy as np

HERE = Path(__file__).resolve().parent


def test_frozen_vectors_and_placement_projection():
    data = json.loads((HERE / "revision-encodings.json").read_text())
    html = (HERE / "index.html").read_text()
    raw = re.search(
        r'<script id="study" type="application/json">(.*?)</script>', html, re.S
    ).group(1)
    history = re.search(
        r'<script id="frame-history" type="application/json">(.*?)</script>', html, re.S
    ).group(1)
    assert hashlib.sha256(raw.encode()).hexdigest() == data["study_sha256"]
    assert hashlib.sha256(history.encode()).hexdigest() == data["history_sha256"]
    frozen = json.loads(raw)
    original = data["recomputed_pinned"]
    proposed = data["placement_proposals"]
    assert [r["id"] for r in original] == [n["id"] for n in frozen["nodes"]]
    assert [r["text"] for r in original] == [n["text"] for n in frozen["nodes"]]
    assert {r["id"] for r in proposed} == {
        "verify_object_held",
        "resolve_destination_reference",
        "dispatch_place_control",
    }
    assert [r["declared_objects"] for r in data["revisions"]] == [47, 47, 47, 50]
    assert all(
        not r["changed_original_text_ids"]
        and r["max_vector_l2_delta_vs_rerun_v1_0"] == 0
        for r in data["revisions"]
    )
    vectors = []
    for row in original + proposed:
        raw_vector = base64.b64decode(row["vector"]["float32_le_base64"], validate=True)
        assert hashlib.sha256(raw_vector).hexdigest() == row["vector"]["sha256"]
        assert hashlib.sha256(row["text"].encode()).hexdigest() == row["text_sha256"]
        vector = np.frombuffer(raw_vector, dtype="<f4").astype(float)
        assert vector.shape == (384,) and np.isfinite(vector).all()
        assert abs(np.linalg.norm(vector) - 1) < 1e-6
        vectors.append(vector)
    vectors = np.array(vectors)
    fit = np.array([i for i, n in enumerate(frozen["nodes"]) if n["anchor"]])
    assert len(fit) == 24
    x = vectors - vectors[fit].mean(axis=0)
    _, _, vt = np.linalg.svd(x[fit], full_matrices=False)
    pc = x @ vt[:3].T
    frozen_pc = np.array([n["pc"] for n in frozen["nodes"]])
    assert np.allclose(pc[:36], frozen_pc, rtol=0, atol=1e-6)
    graph = np.array([n["graph"] for n in frozen["nodes"]])
    mean_x, mean_y = pc[fit].mean(0), graph[fit].mean(0)
    u, singular, vt = np.linalg.svd((pc[fit] - mean_x).T @ (graph[fit] - mean_y))
    scale = singular.sum() / np.sum((pc[fit] - mean_x) ** 2)
    aligned = (pc - mean_x) @ (u @ vt) * scale + mean_y
    assert np.allclose(
        aligned[:36], [n["aligned"] for n in frozen["nodes"]], rtol=0, atol=2e-6
    )
    assert np.allclose(pc[36:], [r["pc"] for r in proposed], rtol=0, atol=1e-6)
    assert np.allclose(
        aligned[36:], [r["aligned"] for r in proposed], rtol=0, atol=2e-6
    )
    assert all(
        "graph" not in r and "error" not in r and "residual" not in r for r in proposed
    )


def test_proposal_graph_is_a_separate_recomputed_mds_frame():
    data = json.loads((HERE / "revision-encodings.json").read_text())
    html = (HERE / "index.html").read_text()
    frozen = json.loads(
        re.search(
            r'<script id="study" type="application/json">(.*?)</script>', html, re.S
        ).group(1)
    )
    graph = data["proposal_graph"]
    ids = graph["connected_ids"]
    assert len(ids) == 39 and len(graph["edges"]) == 57
    assert set(graph["unresolved_ids"]) == {
        "dispatch_grasp_control",
        "validate_reachability",
    }
    index = {key: i for i, key in enumerate(ids)}
    d = np.full((len(ids), len(ids)), np.inf)
    np.fill_diagonal(d, 0)
    for a, b in graph["edges"]:
        d[index[a], index[b]] = d[index[b], index[a]] = 1
    for k in range(len(ids)):
        d = np.minimum(d, d[:, [k]] + d[[k], :])
    assert np.isfinite(d).all()
    expected_new = {
        ("place_object", key)
        for key in (
            "verify_object_held",
            "resolve_destination_reference",
            "dispatch_place_control",
        )
    }
    assert (
        set(map(tuple, graph["edges"])) - set(map(tuple, frozen["edges"]))
        == expected_new
    )
    old_ids = [node["id"] for node in frozen["nodes"]]
    old = np.full((len(old_ids), len(old_ids)), np.inf)
    np.fill_diagonal(old, 0)
    old_index = {key: i for i, key in enumerate(old_ids)}
    for a, b in frozen["edges"]:
        old[old_index[a], old_index[b]] = old[old_index[b], old_index[a]] = 1
    for k in range(len(old_ids)):
        old = np.minimum(old, old[:, [k]] + old[[k], :])
    ix = [index[key] for key in old_ids]
    assert np.array_equal(old, d[np.ix_(ix, ix)])
    center = np.eye(len(ids)) - np.ones((len(ids), len(ids))) / len(ids)
    gram = -0.5 * center @ (d**2) @ center
    values, vectors = np.linalg.eigh(gram)
    expected = vectors[:, -3:] @ np.diag(np.maximum(values[-3:], 0)) @ vectors[:, -3:].T
    positions = np.array([graph["positions"][key] for key in ids])
    assert np.allclose(positions @ positions.T, expected, rtol=0, atol=3e-6)
    for row in data["placement_proposals"]:
        assert row["proposal_graph_coordinate"] == graph["positions"][row["id"]]


def test_public_placement_comparison_reads_the_published_vectors():
    import subprocess
    import sys

    output = subprocess.check_output(
        [sys.executable, str(HERE / "check_placement_mix.py")], text=True
    )
    result = json.loads(output)
    assert round(result["original_children"]["place_object"], 3) == 0.711
    assert round(result["with_proposals"]["place_object"], 3) == 0.396
    assert round(result["with_proposals"]["category_pooled_rms"], 3) == 2.038
