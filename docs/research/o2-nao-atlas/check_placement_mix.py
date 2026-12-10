"""Re-score the original NAO parent objects with the three placement descriptions available."""
import base64
import hashlib
import json
from pathlib import Path
import re

import numpy as np

from audit_child_mix import STUDY_SHA, score

HERE = Path(__file__).resolve().parent


def decode(record):
    raw = base64.b64decode(record["vector"]["float32_le_base64"], validate=True)
    if len(raw) != 384 * 4 or hashlib.sha256(raw).hexdigest() != record["vector"]["sha256"]:
        raise ValueError("Invalid revision embedding")
    return np.frombuffer(raw, dtype="<f4").astype(float)


def compare(study, encodings):
    nodes = study["nodes"]
    original = {item["id"]: decode(item) for item in encodings["recomputed_pinned"]}
    expanded = {**original, **{item["id"]: decode(item) for item in encodings["placement_proposals"]}}
    placement_children = {edge["object_id"] for edge in study["catalog"]["place_object"]["decomposes_to"]}
    if placement_children & original.keys() != {"verify_evidence_payload"} or placement_children - expanded.keys():
        raise ValueError("Expected one original and four expanded placement child descriptions")
    target = np.array([node["graph"] for node in nodes])
    categories = np.array([node["category"] for node in nodes])
    placement = next(i for i, node in enumerate(nodes) if node["id"] == "place_object")
    result = {}
    for mode, available in (("original_children", original), ("with_proposals", expanded)):
        vectors = np.array([original[node["id"]] for node in nodes])
        for i, node in enumerate(nodes):
            edges = study["catalog"][node["id"]]["decomposes_to"]
            members = [available[e["object_id"]] for e in edges if e["object_id"] in available]
            if members:
                mixed = 0.75 * vectors[i] + 0.25 * np.mean(members, axis=0)
                vectors[i] = mixed / np.linalg.norm(mixed)
        errors = np.empty(len(nodes))
        for category in np.unique(categories):
            test = categories == category
            errors[test] = score(vectors, target, np.flatnonzero(~test))[test]
        result[mode] = {
            "place_object": float(errors[placement]),
            "manipulation_rms": float(np.sqrt(np.mean(errors[categories == "manipulation"] ** 2))),
            "category_pooled_rms": float(np.sqrt(np.mean(errors ** 2))),
        }
    return result


if __name__ == "__main__":
    html = (HERE / "index.html").read_bytes()
    study = re.search(rb'<script id="study" type="application/json">(.*?)</script>', html, re.S)
    encodings = json.loads((HERE / "revision-encodings.json").read_bytes())
    if study is None or hashlib.sha256(study[1]).hexdigest() != STUDY_SHA or encodings["study_sha256"] != STUDY_SHA:
        raise ValueError("Expected the frozen NAO study and its revision encodings")
    print(json.dumps(compare(json.loads(study[1]), encodings), indent=2))
