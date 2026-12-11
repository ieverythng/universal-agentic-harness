#!/usr/bin/env python3
"""Replay the pinned pilot and locate operator-coverage failures by stage."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import run_workbench_pilot as pilot


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify(expected, candidates, selected_operators):
    """Classify operator presence, not semantic or environment correctness."""
    generated = [row for row in candidates if expected in row["operators"]]
    eligible = [row for row in generated if row["valid"]]
    if not generated:
        return "never_generated"
    if not eligible:
        return "rejected"
    if expected not in selected_operators:
        return "misranked"
    return "selected"


def diagnose(model, tokenizer, frame, workbench_repo, historical):
    for path, expected in (
        (model, pilot.MODEL_SHA256),
        (tokenizer, pilot.TOKENIZER_SHA256),
    ):
        if digest(path) != expected:
            raise ValueError("pinned encoder input mismatch")
    original = json.loads(historical.read_text())
    with tempfile.TemporaryDirectory(prefix="uah-o2-selector-replay-") as temp:
        output = Path(temp) / "replay.json"
        subprocess.run(
            [
                sys.executable,
                str(Path(pilot.__file__)),
                "--model",
                str(model),
                "--tokenizer",
                str(tokenizer),
                "--frame",
                str(frame),
                "--workbench-repo",
                str(workbench_repo),
                "--out",
                str(output),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        replay = json.loads(output.read_text())
    if replay != original:
        raise ValueError(
            "pilot differs from historical output; preserve and investigate"
        )

    rows = []
    with tempfile.TemporaryDirectory(prefix="uah-o2-generation-audit-") as temp:
        _, generator, verifier, *_ = pilot._load_pinned_workbench(
            Path(temp),
            workbench_repo,
        )
        for recorded, (case_id, goal, expected) in zip(
            replay["cases"], pilot.CASES, strict=True
        ):
            if (
                recorded["case_id"],
                recorded["goal"],
                recorded["a_priori_gold_operator"],
            ) != (case_id, goal, expected):
                raise ValueError("fixture identity mismatch")
            programs = generator.generate(goal)
            candidates = []
            for program in programs:
                verdict = verifier.verify(program)
                candidates.append(
                    {
                        "program_id": program.program_id,
                        "operators": [pulse.operator for pulse in program.pulses],
                        "valid": verdict.valid,
                        "errors": list(verdict.errors),
                        "warnings": list(verdict.warnings),
                        "program": program.to_dict(),
                    }
                )
            pool_hash = hashlib.sha256(
                json.dumps(
                    [program.to_dict() for program in programs],
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
            ).hexdigest()
            if pool_hash != recorded["candidate_pool_sha256"]:
                raise ValueError("independent generation pool mismatch: " + case_id)
            for actual, old in zip(candidates, recorded["candidates"], strict=True):
                if (actual["valid"], actual["errors"]) != (
                    old["valid"],
                    old["verification_errors"],
                ):
                    raise ValueError("verification mismatch: " + case_id)
            rows.append(
                {
                    "case_id": case_id,
                    "goal": goal,
                    "expected_operator": expected,
                    "candidate_pool_sha256": pool_hash,
                    "candidates": candidates,
                    "arms": {
                        arm: {
                            "stage": classify(
                                expected, candidates, recorded[arm]["operators"]
                            ),
                            "selected_program_id": recorded[arm]["program_id"],
                            "selected_operators": recorded[arm]["operators"],
                        }
                        for arm in ("baseline", "atlas_hint", "shuffled_sham")
                    },
                }
            )
    return {
        "schema": "uah.research.workbench_generation_diagnostic/v1",
        "scope": "frozen offline operator-presence diagnostic; no execution",
        "workbench_commit": pilot.WORKBENCH_REV,
        "historical_reproduced_exactly": True,
        "provenance": {
            "model_sha256": digest(model),
            "tokenizer_sha256": digest(tokenizer),
            "frame_sha256": digest(frame),
            "historical_sha256": digest(historical),
            "pilot_runner_sha256": digest(Path(pilot.__file__)),
            "diagnostic_script_sha256": digest(Path(__file__)),
        },
        "summary": {
            arm: {
                stage: sum(row["arms"][arm]["stage"] == stage for row in rows)
                for stage in ("selected", "never_generated", "rejected", "misranked")
            }
            for arm in ("baseline", "atlas_hint", "shuffled_sham")
        },
        "cases": rows,
        "limits": [
            "Expected labels are the original manual development labels, not blinded outcomes.",
            "Operator occurrence does not establish appropriate arguments, order or effects.",
            "Independent regeneration shares the same pinned implementation and fixture source.",
            "No expected-operator rejection or misranking occurs in these fixtures.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbench-repo", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, default=pilot.MODEL_ROOT)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("refusing to overwrite an existing result")
    here = Path(__file__).parent
    result = diagnose(
        args.model_dir / "model.onnx",
        args.model_dir / "tokenizer.json",
        here / "nao-frame.json",
        args.workbench_repo,
        here / "workbench-pilot-results.json",
    )
    with args.out.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
