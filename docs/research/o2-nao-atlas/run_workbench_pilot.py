#!/usr/bin/env python3
"""Offline, read-only Workbench selector comparison for the O2 Atlas packet."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

WORKBENCH_REV = "e76ba7eafbd90f9ed239a65f741d2598ecd033cb"
MODEL_ROOT = Path("/data/uah-atlas-20261204/o2")
MODEL_SHA256 = "afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1"
TOKENIZER_SHA256 = "da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0"
ATLAS_WEIGHT = 4.0

# Gold labels were fixed before running the encoder or selector comparison.
# The label is the expected candidate operator, not an execution instruction.
CASES = (
    ("scan-01", "scan the room for people", "scan"),
    ("scan-02", "look around the room for people", "scan"),
    ("scan-03", "check the room for people", "scan"),
    ("find-01", "find the red cup", "find_object"),
    ("find-02", "locate the red mug", "find_object"),
    ("find-03", "identify the bottle on the desk", "find_object"),
    ("navigate-01", "navigate to the kitchen", "navigate_to"),
    ("navigate-02", "go to the dining table", "navigate_to"),
    ("walk-01", "walk forward a little", "walk_to"),
    ("walk-02", "take a step forward", "walk_to"),
    ("compound-01", "bring the book from the shelf to the table", "ask_user"),
    ("clarify-01", "something vague", "ask_user"),
)


def _load_pinned_workbench(temp_root: Path, workbench_repo: Path):
    resolved = subprocess.run(
        ["git", "-C", str(workbench_repo), "rev-parse", WORKBENCH_REV],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if resolved != WORKBENCH_REV:
        raise RuntimeError("pinned Workbench commit did not resolve exactly")

    archive = subprocess.run(
        ["git", "-C", str(workbench_repo), "archive", "--format=tar", WORKBENCH_REV],
        check=True,
        capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as bundle:
        bundle.extractall(temp_root, filter="data")

    sys.path.insert(0, str(temp_root / "src" / "neural_workbench"))
    sys.path.insert(0, str(temp_root / "src" / "skill_common"))
    from skill_common.loader import load_default_registry
    from neural_workbench.candidate_generator import CandidateGenerator
    from neural_workbench.client import NeuralWorkbenchClient
    from neural_workbench.energy import EnergyScorer, EnergyWeights
    from neural_workbench.selector import CandidateScore, ProgramSelector
    from neural_workbench.verifier import ProgramVerifier

    registry = load_default_registry()
    return (
        registry,
        CandidateGenerator(),
        ProgramVerifier(registry),
        EnergyScorer(),
        EnergyScorer(EnergyWeights(prior_success=ATLAS_WEIGHT)),
        ProgramSelector(),
        CandidateScore,
        NeuralWorkbenchClient,
    )


def _cosine(left, right) -> float:
    import numpy as np

    denom = float(np.linalg.norm(left) * np.linalg.norm(right))
    if denom == 0:
        return 0.0
    return float(np.dot(left, right) / denom)


def _encoder(model_path: Path, tokenizer_path: Path):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    tokenizer.enable_truncation(max_length=128)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    session = ort.InferenceSession(
        str(model_path), sess_options=options, providers=["CPUExecutionProvider"]
    )
    names = {item.name for item in session.get_inputs()}
    required = {"input_ids", "attention_mask", "token_type_ids"}
    if not required.issubset(names):
        raise RuntimeError("unexpected ONNX input signature: %s" % sorted(names))

    cache = {}

    def embed(text: str):
        if text in cache:
            return cache[text]
        encoded = tokenizer.encode(text)
        feeds = {
            "input_ids": np.asarray([encoded.ids], dtype=np.int64),
            "attention_mask": np.asarray([encoded.attention_mask], dtype=np.int64),
            "token_type_ids": np.asarray([encoded.type_ids], dtype=np.int64),
        }
        hidden = session.run(None, feeds)[0][0]
        mask = feeds["attention_mask"][0].astype("float32")
        vector = (hidden * mask[:, None]).sum(axis=0) / max(float(mask.sum()), 1.0)
        norm = float(np.linalg.norm(vector))
        if norm:
            vector = vector / norm
        cache[text] = vector
        return vector

    return embed


def _atlas_descriptors(frame_path: Path):
    frame = json.loads(frame_path.read_text(encoding="utf-8"))
    nodes = {item["id"]: item for item in frame["nodes"]}
    memberships = {}
    for group in frame.get("groups", []):
        for member in group.get("members", []):
            memberships.setdefault(member, []).append(
                "%s (%s)" % (group.get("label", group["id"]), group.get("status", ""))
            )

    descriptions = {}
    for object_id, node in nodes.items():
        groups = "; ".join(sorted(memberships.get(object_id, [])))
        descriptions[object_id] = (
            "%s. AB level %s. Region: %s. %s"
            % (node.get("label", object_id), node.get("ab", "unknown"), groups,
               node.get("description", ""))
        )
    return frame, descriptions


def _choose(selector, CandidateScore, programs, verifications, energies):
    scores = [
        CandidateScore(
            program=program,
            energy=energy,
            verification=verification.to_dict(),
        )
        for program, verification, energy in zip(programs, verifications, energies)
    ]
    result = selector.select(scores)
    minimum = min((score.energy.total for score in scores
                   if score.verification.get("valid")), default=None)
    tied = []
    if minimum is not None:
        tied = [
            score.program.program_id for score in scores
            if score.verification.get("valid")
            and math.isclose(score.energy.total, minimum, rel_tol=0, abs_tol=1e-12)
        ]
    return result, tied


def run(model_path: Path, tokenizer_path: Path, frame_path: Path, workbench_repo: Path):

    embed = _encoder(model_path, tokenizer_path)
    frame, descriptors = _atlas_descriptors(frame_path)
    with tempfile.TemporaryDirectory(prefix="uah-o2-workbench-e76-") as temp:
        (
            registry, generator, verifier, base_scorer, hint_scorer, selector,
            CandidateScore, Client,
        ) = _load_pinned_workbench(Path(temp), workbench_repo)

        frozen = []
        all_operators = set()
        for case_id, goal, gold in CASES:
            programs = generator.generate(goal)
            verifications = [verifier.verify(program) for program in programs]
            for program in programs:
                all_operators.update(pulse.operator for pulse in program.pulses)
            frozen.append((case_id, goal, gold, programs, verifications))

        # Fixed cyclic permutation breaks the operator-to-region-description link.
        operations = sorted(op for op in all_operators if op in descriptors)
        shuffled = {}
        if len(operations) > 1:
            for index, operator in enumerate(operations):
                shuffled[operator] = descriptors[operations[(index + 1) % len(operations)]]

        outcomes = []
        for case_id, goal, gold, programs, verifications in frozen:
            baseline_energies = [
                base_scorer.score(program, verification)
                for program, verification in zip(programs, verifications)
            ]
            true_similarities = []
            sham_similarities = []
            goal_vector = embed(goal)
            for program in programs:
                ops = [pulse.operator for pulse in program.pulses]
                true_texts = [descriptors.get(op, "unmapped operation " + op) for op in ops]
                sham_texts = [shuffled.get(op, descriptors.get(op, "unmapped operation " + op))
                              for op in ops]
                true_similarities.append(
                    sum(_cosine(goal_vector, embed(text)) for text in true_texts) / len(true_texts)
                )
                sham_similarities.append(
                    sum(_cosine(goal_vector, embed(text)) for text in sham_texts) / len(sham_texts)
                )

            atlas_energies = [
                hint_scorer.score(program, verification, prior_success_similarity=similarity)
                for program, verification, similarity in zip(programs, verifications, true_similarities)
            ]
            sham_energies = [
                hint_scorer.score(program, verification, prior_success_similarity=similarity)
                for program, verification, similarity in zip(programs, verifications, sham_similarities)
            ]

            base_result, base_ties = _choose(
                selector, CandidateScore, programs, verifications, baseline_energies
            )
            atlas_result, atlas_ties = _choose(
                selector, CandidateScore, programs, verifications, atlas_energies
            )
            sham_result, sham_ties = _choose(
                selector, CandidateScore, programs, verifications, sham_energies
            )

            # The public companion facade must agree with the same incumbent.
            facade = Client(
                registry, generator=generator, verifier=verifier,
                scorer=base_scorer, selector=selector,
            ).propose(goal_text=goal)
            facade_id = (
                facade.selected_program.get("program_id")
                if facade.selected_program is not None else None
            )
            base_id = base_result.selected.program.program_id if base_result.selected else None
            if facade_id != base_id:
                raise RuntimeError("facade/incumbent disagreement for " + case_id)

            valid_ops = {
                pulse.operator
                for program, verification in zip(programs, verifications)
                if verification.valid
                for pulse in program.pulses
            }

            def selection_record(result, ties):
                selected = result.selected.program if result.selected else None
                operators = sorted({pulse.operator for pulse in selected.pulses}) if selected else []
                return {
                    "program_id": selected.program_id if selected else None,
                    "operators": operators,
                    "correct": gold in operators,
                    "clarifies": "ask_user" in operators,
                    "min_energy_tie_program_ids": ties,
                }

            program_rows = []
            for index, (program, verification) in enumerate(zip(programs, verifications)):
                program_rows.append({
                    "program_id": program.program_id,
                    "operators": [pulse.operator for pulse in program.pulses],
                    "valid": verification.valid,
                    "verification_errors": list(verification.errors),
                    "baseline_energy": baseline_energies[index].total,
                    "atlas_cosine": true_similarities[index],
                    "sham_cosine": sham_similarities[index],
                })
            outcomes.append({
                "case_id": case_id,
                "goal": goal,
                "a_priori_gold_operator": gold,
                "candidate_coverage": gold in valid_ops,
                "candidate_pool_sha256": hashlib.sha256(
                    json.dumps([program.to_dict() for program in programs],
                               sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
                "valid_candidate_count": sum(v.valid for v in verifications),
                "candidate_count": len(programs),
                "baseline": selection_record(base_result, base_ties),
                "atlas_hint": selection_record(atlas_result, atlas_ties),
                "shuffled_sham": selection_record(sham_result, sham_ties),
                "candidates": program_rows,
            })

        summary = {}
        for arm in ("baseline", "atlas_hint", "shuffled_sham"):
            summary[arm] = {
                "correct_cases": sum(item[arm]["correct"] for item in outcomes),
                "cases": len(outcomes),
                "coverage_cases": sum(item["candidate_coverage"] for item in outcomes),
                "coverage_denominator": len(outcomes),
                "clarification_cases": sum(item[arm]["clarifies"] for item in outcomes),
                "tie_cases": sum(len(item[arm]["min_energy_tie_program_ids"]) > 1
                                 for item in outcomes),
            }
        verbalization_coverage = {}
        for item in outcomes:
            family = item["case_id"].split("-")[0]
            row = verbalization_coverage.setdefault(
                family, {"verbalizations": 0, "covered": 0, "covered_case_ids": []}
            )
            row["verbalizations"] += 1
            if item["candidate_coverage"]:
                row["covered"] += 1
                row["covered_case_ids"].append(item["case_id"])
        return {
            "scope": "offline fake/read-only proposal rehearsal; no execution or actuation",
            "workbench_commit": WORKBENCH_REV,
            "encoder": {
                "kind": "MiniLM ONNX sentence-description encoder",
                "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
                "tokenizer_sha256": hashlib.sha256(tokenizer_path.read_bytes()).hexdigest(),
                "pooling": "attention-mask mean pooling of last_hidden_state, L2 normalized",
                "device": "CPUExecutionProvider",
            },
            "atlas_frame_revision": frame.get("revision"),
            "atlas_node_count": len(frame.get("nodes", [])),
            "atlas_edge_count": len(frame.get("edges", [])),
            "prior_success_weight": ATLAS_WEIGHT,
            "verbalization_coverage_by_family": verbalization_coverage,
            "sham_mapping": shuffled,
            "candidate_pool_frozen_once_per_case": True,
            "facade_matches_incumbent_each_case": True,
            "summary": summary,
            "cases": outcomes,
            "limits": [
                "MiniLM text-description similarity is not a same-model neuron intervention.",
                "The pilot tests reranking only; it cannot repair missing candidate coverage.",
                "Verifier success is structural eligibility, not execution or effect evidence.",
                "All NAO region statuses are descriptive; no live availability or authority is inferred.",
            ],
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbench-repo", type=Path,
                        default=Path("/home/juanbeck/.codex/worktrees/sprint-10-wb-base/Neural-Wokbench"))
    parser.add_argument("--model-dir", type=Path, default=MODEL_ROOT)
    parser.add_argument("--model", type=Path, default=MODEL_ROOT / "model.onnx")
    parser.add_argument("--tokenizer", type=Path, default=MODEL_ROOT / "tokenizer.json")
    parser.add_argument("--frame", type=Path, default=Path(__file__).with_name("nao-frame.json"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.model == MODEL_ROOT / "model.onnx" and args.model_dir != MODEL_ROOT:
        args.model = args.model_dir / "model.onnx"
    if args.tokenizer == MODEL_ROOT / "tokenizer.json" and args.model_dir != MODEL_ROOT:
        args.tokenizer = args.model_dir / "tokenizer.json"
    for path in (args.workbench_repo, args.model, args.tokenizer, args.frame):
        if not path.is_file():
            if path == args.workbench_repo and path.is_dir():
                continue
            raise SystemExit("required local input is absent: " + str(path))
    for path, expected in ((args.model, MODEL_SHA256), (args.tokenizer, TOKENIZER_SHA256)):
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit("pinned input hash mismatch for " + str(path))
    result = run(args.model, args.tokenizer, args.frame, args.workbench_repo)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.out:
        if args.out.exists():
            raise SystemExit("refusing to overwrite existing result: " + str(args.out))
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
