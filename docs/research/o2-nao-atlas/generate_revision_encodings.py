"""Reproduce frozen and preview NAO text encodings without changing the study.

The owner registry and both model files must match their recorded hashes. The
three placement records are a separate proposal. Their graph coordinates use
an independent MDS frame and have no pair in the frozen graph frame.

From the repository root, after obtaining the three pinned inputs::

    PYTHONPATH=src OPENBLAS_NUM_THREADS=1 python \
      docs/research/o2-nao-atlas/generate_revision_encodings.py \
      /path/to/owner-registry.json /path/to/model.onnx /path/to/tokenizer.json

The default mode regenerates in memory and checks both published outputs.
Add ``--write`` to replace the revision JSON and generated viewer block.
The embedded v1.0 study is only read, never rewritten.
"""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from importlib.metadata import version

import numpy as np

from build_nao_view import align, checked, encode, reference

HERE = Path(__file__).resolve().parent
STUDY_SHA = "30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d"
MODEL_SHA = "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"
TOKENIZER_SHA = "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"
REGISTRIES = [
    (
        "ab_nao_frame_v1.0",
        "d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460",
        None,
    ),
    (
        "ab_nao_frame_v1.1",
        "640fb85861f9e03eb2e52d7d94bda9580641fa3a3b65498c975d452597f1c2fa",
        "bring-object-ab2.patch",
    ),
    (
        "ab_nao_frame_v1.2",
        "0b0ae7d06defb869e5a2e1795e85b4e0008e2e4834655443fe68b6b9d48846df",
        "inspect-area-ab2.patch",
    ),
    (
        "ab_nao_frame_v1.2+placement-proposal",
        "5f9804a2eedeb3a8f2ca3b0a74d773cfbdbdc837adc538476d2163484c9373e1",
        "place-object-children.patch",
    ),
]
PROPOSED = (
    "verify_object_held",
    "resolve_destination_reference",
    "dispatch_place_control",
)
START = "  // BEGIN GENERATED REVISION ENCODINGS"
END = "  // END GENERATED REVISION ENCODINGS"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def text_for(key, objects):
    return (
        key.replace("_", " ").replace("/", " ").strip()
        + ". "
        + " ".join(objects[key].get("expected_effects", []))
    )


def vector_record(vector):
    raw = np.asarray(vector, dtype="<f4").tobytes()
    return {
        "float32_le_base64": base64.b64encode(raw).decode("ascii"),
        "sha256": sha(raw),
    }


def registries(base):
    result = []
    with tempfile.TemporaryDirectory(prefix="uah-nao-revision-") as temporary:
        target = Path(temporary) / "ab_registry.json"
        target.write_bytes(base.read_bytes())
        for name, digest, patch in REGISTRIES:
            if patch:
                subprocess.run(
                    [
                        "patch",
                        "--batch",
                        "--forward",
                        "--fuzz=0",
                        "-i",
                        str(HERE / patch),
                        str(target),
                    ],
                    check=True,
                    stdout=subprocess.PIPE,
                )
            raw = target.read_bytes()
            if sha(raw) != digest:
                raise ValueError(f"registry hash mismatch for {name}")
            rows = json.loads(raw)["objects"]
            objects = {row["object_id"]: row for row in rows}
            if len(objects) != len(rows):
                raise ValueError("duplicate object ID")
            result.append((name, objects))
    return result


def build(registry, model, tokenizer):
    checked(registry, REGISTRIES[0][1])
    checked(model, MODEL_SHA)
    checked(tokenizer, TOKENIZER_SHA)
    html = (HERE / "index.html").read_text(encoding="utf-8")
    matches = re.findall(
        r'<script id="study" type="application/json">(.*?)</script>', html, re.S
    )
    if len(matches) != 1 or sha(matches[0].encode()) != STUDY_SHA:
        raise ValueError("unexpected frozen study")
    study = json.loads(matches[0])
    nodes = {n["id"]: n for n in study["nodes"]}
    histories = re.findall(
        r'<script id="frame-history" type="application/json">(.*?)</script>', html, re.S
    )
    if len(histories) != 1 or json.loads(histories[0]) != json.loads(
        (HERE / "frame-history.json").read_text()
    ):
        raise ValueError("frame history differs from its authored record")
    history_sha = sha(histories[0].encode())
    history = json.loads(histories[0])
    expected_changes = [
        [],
        [("bring_object", 1, 2, "bring-object-ab2.patch")],
        [("inspect_area", 1, 2, "inspect-area-ab2.patch")],
    ]
    if (
        history.get("study_sha256") != STUDY_SHA
        or len(history.get("revisions", [])) != 3
    ):
        raise ValueError("unexpected history study or revision count")
    for index, entry in enumerate(history["revisions"]):
        expected_id, expected_sha, _ = REGISTRIES[index]
        actual_changes = [
            (c["object_id"], c["from_level"], c["to_level"], c["patch"])
            for c in entry["changes"]
        ]
        if (
            entry["id"] != expected_id
            or entry["registry_sha256"] != expected_sha
            or entry["parent"] != (REGISTRIES[index - 1][0] if index else None)
            or entry["status"] != ("preview" if index else "pinned")
            or actual_changes != expected_changes[index]
        ):
            raise ValueError("history does not match the verified owner patch chain")
    variants = registries(registry)
    ids, graph, original_edges, _, original_distances = reference(variants[0][1])
    if ids != [n["id"] for n in study["nodes"]] or len(ids) != 36:
        raise ValueError("frozen graph component differs")
    base_texts = [text_for(key, variants[0][1]) for key in ids]
    if base_texts != [nodes[key]["text"] for key in ids]:
        raise ValueError("frozen text differs")
    fit = np.array([i for i, key in enumerate(ids) if nodes[key]["anchor"]])
    holdout = np.array([i for i, key in enumerate(ids) if not nodes[key]["anchor"]])
    if len(fit) != 24 or len(holdout) != 12:
        raise ValueError("frozen split differs")
    base = encode(base_texts, model, tokenizer).astype(float)
    mean = base[fit].mean(0)
    _, _, vt = np.linalg.svd((base - mean)[fit], full_matrices=False)
    pc = (base - mean) @ vt[:3].T
    aligned = align(pc, graph, fit, fit)
    pc_error = float(np.max(np.abs(pc - np.array([nodes[k]["pc"] for k in ids]))))
    aligned_error = float(
        np.max(np.abs(aligned - np.array([nodes[k]["aligned"] for k in ids])))
    )
    if max(pc_error, aligned_error) > 1e-6:
        raise ValueError(
            "original frozen coordinates did not reproduce to stored precision"
        )
    revisions = []
    for (name, expected_sha, patch), (_, objects) in zip(REGISTRIES, variants):
        texts = [text_for(key, objects) for key in ids]
        new_ids = list(PROPOSED) if name.endswith("+placement-proposal") else []
        new_texts = [text_for(key, objects) for key in new_ids]
        vectors = encode(texts + new_texts, model, tokenizer).astype(float)
        if len(texts) != 36 or not np.isfinite(vectors).all():
            raise ValueError("non-finite or incomplete encoding")
        difference = np.linalg.norm(vectors[:36] - base, axis=1)
        changes = [
            key for key, before, after in zip(ids, base_texts, texts) if before != after
        ]
        revisions.append(
            {
                "id": name,
                "registry_sha256": expected_sha,
                "patch": patch,
                "patch_sha256": sha((HERE / patch).read_bytes()) if patch else None,
                "declared_objects": len(objects),
                "measured_original_texts": len(ids),
                "changed_original_text_ids": changes,
                "max_vector_l2_delta_vs_rerun_v1_0": float(difference.max()),
                "new_text_ids": new_ids,
            }
        )
        if new_ids:
            if not np.array_equal(vectors[:36], base):
                raise ValueError(
                    "padding or runtime changed the original vectors in the proposal run"
                )
            proposals = []
            # Fit a transform to the unchanged 24 frozen anchors, and project
            # new encoder texts into its fixed PCA and aligned coordinate frames.
            combined_pc = (vectors - mean) @ vt[:3].T
            combined_aligned = align(combined_pc, graph, fit, fit)
            for i, key in enumerate(new_ids, start=len(ids)):
                obj = objects[key]
                if (
                    obj["ab_level"] != 0
                    or obj["metadata"]["runtime_callable"] is not False
                    or obj["implementation_status"] != "proposal"
                ):
                    raise ValueError(
                        "placement records must remain non-callable AB0 proposals"
                    )
                ranking = sorted(
                    range(len(ids)),
                    key=lambda j: (-float(vectors[i] @ base[j]), ids[j]),
                )[:3]
                proposals.append(
                    {
                        "id": key,
                        "text": new_texts[i - len(ids)],
                        "text_sha256": sha(new_texts[i - len(ids)].encode()),
                        "vector": vector_record(vectors[i]),
                        "pc": combined_pc[i].round(6).tolist(),
                        "aligned": combined_aligned[i].round(6).tolist(),
                        "neighbors": [
                            {
                                "id": ids[j],
                                "cosine": round(float(vectors[i] @ base[j]), 5),
                            }
                            for j in ranking
                        ],
                        "kind": obj["kind"],
                        "effects": obj.get("expected_effects", []),
                    }
                )
    if any(
        r["changed_original_text_ids"] or r["max_vector_l2_delta_vs_rerun_v1_0"] > 1e-7
        for r in revisions
    ):
        raise ValueError("existing preview text or measured embeddings changed")
    for _, objects in variants[1:]:
        if (
            objects["bring_object"]["ab_level"] != 2
            or objects["find_object"]["ab_level"] != 1
        ):
            raise ValueError("unexpected native correction levels")
    if (
        variants[1][1]["inspect_area"]["ab_level"] != 1
        or variants[2][1]["inspect_area"]["ab_level"] != 2
    ):
        raise ValueError("unexpected inspect_area revisions")
    for revision_name, parent_id, expected_members, direct in (
        (
            "ab_nao_frame_v1.1",
            "bring_object",
            {"find_object", "pick_object", "navigate_to", "place_object"},
            "verify_evidence_payload",
        ),
        (
            "ab_nao_frame_v1.2",
            "inspect_area",
            {"navigate_to", "scan", "find_object", "report_result"},
            "resolve_navigation_goal",
        ),
    ):
        objects = dict(variants)[revision_name]
        children = objects[parent_id]["decomposes_to"]
        members = {key for key in children if objects.get(key, {}).get("ab_level") == 1}
        if (
            members != expected_members
            or direct not in children
            or objects[direct]["ab_level"] != 0
        ):
            raise ValueError(f"unexpected AB2 decomposition for {parent_id}")
    placement = variants[-1][1]
    if set(placement["place_object"]["decomposes_to"]) != set(PROPOSED) | {
        "verify_evidence_payload"
    }:
        raise ValueError("placement children differ from the proposal")
    graph_ids, graph_positions, graph_edges, graph_missing, graph_distances = reference(
        placement
    )
    original_indices = [graph_ids.index(key) for key in ids]
    shortest_delta = float(
        np.max(
            np.abs(
                graph_distances[np.ix_(original_indices, original_indices)]
                - original_distances
            )
        )
    )
    if (
        len(graph_ids) != 39
        or len(graph_edges) != len(original_edges) + 3
        or shortest_delta != 0
    ):
        raise ValueError("unexpected proposal graph connectivity")
    proposal_graph = {
        "registry_sha256": REGISTRIES[-1][1],
        "method": "shortest-path classical MDS; separately fitted 39-node frame",
        "coordinate_comparability": "Independent MDS basis; coordinates are not directly comparable to the frozen 36-node graph or the frozen-aligned text projections.",
        "connected_ids": graph_ids,
        "edges": graph_edges,
        "unresolved_ids": graph_missing,
        "original_pairs_max_shortest_path_delta": shortest_delta,
        "positions": {
            key: graph_positions[i].round(6).tolist() for i, key in enumerate(graph_ids)
        },
    }
    for proposal in proposals:
        proposal["proposal_graph_coordinate"] = proposal_graph["positions"][
            proposal["id"]
        ]
    result = {
        "schema": "uah.o2.revision-text-encoding.v1",
        "study_sha256": STUDY_SHA,
        "history_sha256": history_sha,
        "owner_registry_source": {
            "repository": "nao-ros4hri-bridge",
            "revision": "81b14ef1fa5fc795f46aad90f022e8fbd38e2472",
            "path": "docs/architecture/ab_registry_input.json",
        },
        "model": {
            "name": "Xenova/all-MiniLM-L6-v2",
            "revision": "751bff37182d3f1213fa05d7196b954e230abad9",
            "model_sha256": MODEL_SHA,
            "tokenizer_sha256": TOKENIZER_SHA,
            "numpy": np.__version__,
            "onnxruntime": version("onnxruntime"),
            "tokenizers": version("tokenizers"),
            "pooling": "masked mean; L2 normalized",
            "provider": "CPUExecutionProvider",
            "threads": 1,
        },
        "comparison_baseline": "Fresh v1.0 re-encoding with the pinned files; original full 384-D vectors are not retained in the embedded study. Frozen 3-D coordinates are checked to stored precision.",
        "projection": {
            "method": "original 24-anchor PCA and O(3) similarity fit; no refit for proposals",
            "calibration_ids": [ids[i] for i in fit],
            "holdout_ids": [ids[i] for i in holdout],
            "original_pc_max_abs_error": pc_error,
            "original_aligned_max_abs_error": aligned_error,
        },
        "revisions": revisions,
        "recomputed_pinned": [
            {
                "id": key,
                "text": text,
                "text_sha256": sha(text.encode()),
                "vector": vector_record(v),
            }
            for key, text, v in zip(ids, base_texts, base)
        ],
        "placement_proposals": proposals,
        "proposal_graph": proposal_graph,
    }
    return result


def render_viewer(original, data):
    payload = {
        key: data[key]
        for key in (
            "schema",
            "study_sha256",
            "history_sha256",
            "owner_registry_source",
            "model",
            "projection",
            "revisions",
            "placement_proposals",
        )
    }
    payload["placement_proposals"] = [
        {key: value for key, value in proposal.items() if key != "vector"}
        for proposal in data["placement_proposals"]
    ]
    block = (
        START
        + "\n  const revisionEncodings="
        + json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
            "<", "\\u003c"
        )
        + ";\n"
        + END
    )
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if len(pattern.findall(original)) != 1:
        raise ValueError("viewer must contain exactly one generated block")
    return pattern.sub(lambda _: block, original)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("tokenizer", type=Path)
    parser.add_argument(
        "--write",
        action="store_true",
        help="update revision data and the generated viewer block",
    )
    args = parser.parse_args()
    data = build(args.registry, args.model, args.tokenizer)
    raw = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    viewer = HERE / "dimensional-view.js"
    rendered = render_viewer(viewer.read_text(encoding="utf-8"), data)
    target = HERE / "revision-encodings.json"
    if args.write:
        target.write_text(raw, encoding="utf-8")
        viewer.write_text(rendered, encoding="utf-8")
    elif (
        not target.exists()
        or target.read_text(encoding="utf-8") != raw
        or viewer.read_text(encoding="utf-8") != rendered
    ):
        raise ValueError(
            "revision encodings or generated viewer block differ; regenerate with --write"
        )
    print(
        json.dumps(
            {
                "revisions": data["revisions"],
                "projection": data["projection"],
                "proposal_ids": [p["id"] for p in data["placement_proposals"]],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
