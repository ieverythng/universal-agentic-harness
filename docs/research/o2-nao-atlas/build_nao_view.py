"""Recompute the embedded read-only study from a pinned registry and local ONNX files."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from ab_harness.observatory_frame import describe_registry_frame
from ab_harness.registry import RegistrySnapshot


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong input revision: {path}")
    return path


def reference(objects):
    ids = sorted(objects)
    dist = np.full((len(ids), len(ids)), np.inf)
    np.fill_diagonal(dist, 0)
    edges = []
    missing = set()
    for i, key in enumerate(ids):
        for child in objects[key].get("decomposes_to", []):
            if child in objects:
                j = ids.index(child)
                dist[i, j] = dist[j, i] = 1
                edges.append([key, child])
            else:
                missing.add(child)
    for k in range(len(ids)):
        dist = np.minimum(dist, dist[:, [k]] + dist[[k], :])
    connected = np.isfinite(dist)
    keep = connected[np.argmax(connected.sum(axis=1))]
    subset = [key for key, present in zip(ids, keep) if present]
    distances = dist[np.ix_(keep, keep)]
    center = np.eye(len(subset)) - 1 / len(subset)
    vals, vecs = np.linalg.eigh(-0.5 * center @ (distances ** 2) @ center)
    coords = vecs[:, -3:][:, ::-1] * np.sqrt(np.maximum(vals[-3:][::-1], 0))
    for col in coords.T:
        col *= np.sign(col[np.argmax(abs(col))])
    return subset, coords, [e for e in edges if e[0] in subset], sorted(missing), distances


def encode(texts, model, tokenizer):
    tok = Tokenizer.from_file(str(tokenizer))
    tok.enable_padding()
    batch = tok.encode_batch(texts)
    inputs = np.array([v.ids for v in batch], dtype=np.int64)
    mask = np.array([v.attention_mask for v in batch], dtype=np.int64)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    runtime = ort.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"])
    # Fixed padding across all rows. One sample per inference to avoid cross-sample
    # dynamic-quantization effects between fit and holdout objects.
    vectors = []
    for row, attention in zip(inputs, mask):
        args = {"input_ids": row[None, :], "attention_mask": attention[None, :],
                "token_type_ids": np.zeros_like(row[None, :])}
        hidden = runtime.run(["last_hidden_state"], args)[0][0]
        pooled = hidden[attention.astype(bool)].mean(axis=0)
        vectors.append(pooled / np.linalg.norm(pooled))
    return np.array(vectors)


def align(source, target, fit, perm):
    x = source[fit]
    y = target[perm]
    xc, yc = x - x.mean(0), y - y.mean(0)
    u, singular, vt = np.linalg.svd(xc.T @ yc)
    scale = singular.sum() / (xc * xc).sum()
    return (source - x.mean(0)) @ (u @ vt) * scale + y.mean(0)


def planner_compositions(catalog, positions):
    """Propose a separate planner-frame overlay using direct, declared NAO skills."""
    proposals = {}
    for key, parent in catalog.items():
        children = [edge["object_id"] for edge in parent["decomposes_to"]]
        members = [child for child in children if catalog.get(child, {}).get("ab_level") == 1]
        if len(members) < 2:
            continue
        # Missing geometry must never silently change the member set or its center.
        center = None
        if all(child in positions for child in members):
            center = np.mean([positions[child] for child in members], axis=0).round(6).tolist()
        proposals[key] = {
            "members": members,
            "otherChildren": [child for child in children if child not in members],
            "center": center,
        }
    return proposals


def dimensional_schematic(catalog):
    """Lay out the two pinned native macro proposals on separate schematic sheets."""
    zones = {}
    curves = {}
    occurrences = {}
    direct = {}
    for macro_lane, macro in enumerate(("wave_at", "navigate_with_recovery")):
        children = [edge["object_id"] for edge in catalog[macro]["decomposes_to"]]
        zones[macro] = [key for key in children if catalog[key]["ab_level"] == 1]
        direct[macro] = [key for key in children if catalog[key]["ab_level"] == 0]
        for member_lane, skill in enumerate(zones[macro]):
            primitives = [edge["object_id"] for edge in catalog[skill]["decomposes_to"]]
            if len(primitives) < 2 or any(catalog[key]["ab_level"] != 0 for key in primitives):
                raise ValueError(f"Expected a fully declared native primitive list for {skill}")
            curves[skill] = primitives
            for index, key in enumerate(primitives):
                x = 4 * index / (len(primitives) - 1) - 2
                occurrences.setdefault(key, []).append((x, 2 * member_lane - 1, 2 * macro_lane - 1))
    points = {key: np.mean(samples, axis=0).round(6).tolist()
              for key, samples in occurrences.items()}
    return {"points": points, "curves": curves, "zones": zones, "directPrimitives": direct}


def encoder_groups(nodes, cosine):
    """Connected components of mutual top-three cosine neighbors above the display cutoff."""
    ids = [n["id"] for n in nodes]
    ranks = {n["id"]: {peer["id"] for peer in n["neighbors"]} for n in nodes}
    graph = {key: set() for key in ids}
    links = []
    for i, key in enumerate(ids):
        for j in range(i):
            peer = ids[j]
            if peer in ranks[key] and key in ranks[peer] and cosine[i, j] >= .5:
                graph[key].add(peer)
                graph[peer].add(key)
                links.append([key, peer])
    unseen = set(ids)
    groups = []
    while unseen:
        stack = [min(unseen)]
        members = set()
        while stack:
            item = stack.pop()
            if item in unseen:
                unseen.remove(item)
                members.add(item)
                stack.extend(graph[item])
        if len(members) > 1:
            groups.append(sorted(members))
    return {"groups": sorted(groups, key=lambda g: (-len(g), g)), "links": links,
            "neighborCount": 3, "minCosine": .5}


def full_layout(catalog, nodes, missing):
    """Keep calibrated sites fixed; park unpaired objects in a separate layout band."""
    positions = {n["id"]: n["graph"] for n in nodes}
    supplemental = sorted(set(catalog) - positions.keys()) + sorted(missing)
    band_start = max(point[0] for point in positions.values()) + 2
    for i, key in enumerate(supplemental):
        positions[key] = [round(band_start + (i % 4) * .9, 6), 2 - (i // 4) * 1.2, 0]
    paths = {}
    for key, parent in catalog.items():
        children = [e["object_id"] for e in parent["decomposes_to"]]
        if parent["ab_level"] == 1 and len(children) >= 2 and all(
            catalog.get(child, {}).get("ab_level") == 0 for child in children
        ):
            paths[key] = children
    return {"positions": positions, "supplemental": supplemental, "paths": paths,
            "unresolved": sorted(missing)}


def study(registry, model, tokenizer):
    rows = json.loads(registry.read_text())["objects"]
    objects = {r["object_id"]: r for r in rows}
    ids, graph, edges, missing, distances = reference(objects)
    # Assignment fixed by ID hash before any encoding. All objects remain in the
    # descriptive reference graph; held-out pairings do not fit PCA or alignment.
    order = sorted(range(len(ids)), key=lambda i: hashlib.sha256(ids[i].encode()).digest())
    test = np.array(sorted(order[::3]))
    fit = np.array(sorted(set(order) - set(test)))
    texts = [key.replace("_", " ").replace("/", " ").strip() + ". " +
             " ".join(objects[key].get("expected_effects", [])) for key in ids]
    hidden = encode(texts, model, tokenizer).astype(float)
    centered = hidden - hidden[fit].mean(0)
    _, spectrum, vt = np.linalg.svd(centered[fit], full_matrices=False)
    pc = centered @ vt[:3].T
    aligned = align(pc, graph, fit, fit)
    errors = np.linalg.norm(aligned - graph, axis=1)
    def rms(delta):
        return float(np.sqrt(np.mean(np.sum(delta * delta, axis=1))))
    rng = np.random.default_rng(41)
    shuffled_errors = np.array([
        np.linalg.norm(align(pc, graph, fit, rng.permutation(fit)) - graph, axis=1)
        for _ in range(256)
    ])
    shams = np.sqrt(np.mean(shuffled_errors[:, test] ** 2, axis=1))
    median_by_object = np.median(shuffled_errors, axis=0)
    cosine = hidden @ hidden.T
    nodes = []
    for i, key in enumerate(ids):
        row = objects[key]
        nearest = sorted((j for j in range(len(ids)) if j != i),
                         key=lambda j: (-cosine[i, j], ids[j]))[:3]
        neighbors = [dict(id=ids[j], cosine=round(float(cosine[i, j]), 5),
                          hops=int(distances[i, j])) for j in nearest]
        nodes.append(dict(shamMedian=round(float(median_by_object[i]), 4), neighbors=neighbors,
                          id=key, ab=row["ab_level"], category=row["category"],
                          declared=row.get("implementation_status", "unspecified"),
                          graph=graph[i].round(6).tolist(), aligned=aligned[i].round(6).tolist(),
                          pc=pc[i].round(6).tolist(), error=round(float(errors[i]), 4),
                          anchor=i in fit, text=texts[i],
                          adapter=row.get("robot_adapter_mapping")))
    catalog = describe_registry_frame(
        RegistrySnapshot.from_json_file(registry), frame_id="nao_registry_study"
    )
    for key, facets in catalog.items():
        facets["source_details"] = {
            field: objects[key][field]
            for field in (
                "preconditions", "required_params", "failure_modes", "safety_flags",
                "planner_guidance", "implementation_status",
            )
            if field in objects[key]
        }
    planner = planner_compositions(catalog, dict(zip(ids, graph)))
    return dict(nodes=nodes, edges=edges, catalog=catalog, plannerCompositions=planner, dimensional=dimensional_schematic(catalog),
                fullLayout=full_layout(catalog, nodes, missing), encoderGroups=encoder_groups(nodes, cosine),
                count=len(rows),
                excluded=sorted(set(objects)-set(ids)), missing=missing,
                heldout=rms((aligned-graph)[test]), fit=rms((aligned-graph)[fit]),
                centroid=rms(graph[test]-graph[fit].mean(0)),
                sham=float(np.median(shams)), variance=float(sum(spectrum[:3]**2)/sum(spectrum**2)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("registry", "model", "tokenizer", "html"):
        ap.add_argument(arg, type=Path)
    args = ap.parse_args()
    data = study(checked(args.registry, "d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460"),
                 checked(args.model, "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"),
                 checked(args.tokenizer, "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"))
    marker = '<script id="study" type="application/json">'
    before, start, rest = args.html.read_text().partition(marker)
    _, end, after = rest.partition('</script>')
    if not start or not end:
        raise ValueError("No embedded study element")
    args.html.write_text(before+start+json.dumps(data, allow_nan=False).replace("<",r"\u003c")+end+after)
    print({k: v for k, v in data.items() if k not in {"nodes", "edges", "catalog", "plannerCompositions", "dimensional", "fullLayout", "encoderGroups"}})
