"""Compact offline stage checks; no provider or environment execution."""

from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import diagnose_workbench_pilot as diagnostic


# Independently enumerated expectations, not computed from the diagnostic output.
EXPECTED = (
    ("scan-01", "scan", "scan", 2),
    ("scan-02", "scan", "scan", 2),
    ("scan-03", "scan", "report_result", 1),
    ("find-01", "find_object", "find_object", 2),
    ("find-02", "find_object", "find_object", 2),
    ("find-03", "find_object", "report_result", 1),
    ("navigate-01", "navigate_to", "navigate_to", 1),
    ("navigate-02", "navigate_to", "navigate_to", 1),
    ("walk-01", "walk_to", "walk_to", 1),
    ("walk-02", "walk_to", "walk_to", 1),
    ("compound-01", "ask_user", "navigate_to", 1),
    ("clarify-01", "ask_user", "report_result", 1),
)


class DiagnosticTests(unittest.TestCase):
    def test_actual_pipeline_reproduces_diagnostic(self):
        repo = Path("/home/juanbeck/.codex/worktrees/sprint-10-wb-base/Neural-Wokbench")
        if (
            not repo.is_dir()
            or not (diagnostic.pilot.MODEL_ROOT / "model.onnx").is_file()
        ):
            self.skipTest("pinned local Workbench or encoder unavailable")
        with tempfile.TemporaryDirectory(
            prefix="uah-o2-diagnostic-regression-"
        ) as temp:
            output = Path(temp) / "result.json"
            subprocess.run(
                [
                    sys.executable,
                    str(Path(diagnostic.__file__)),
                    "--workbench-repo",
                    str(repo),
                    "--out",
                    str(output),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            expected = Path(__file__).with_name("workbench-generation-diagnostic.json")
            self.assertEqual(
                json.loads(output.read_text()), json.loads(expected.read_text())
            )

    def test_full_fixture_mapping_and_all_arms(self):
        result = json.loads(
            Path(__file__)
            .with_name(
                "workbench-generation-diagnostic.json",
            )
            .read_text()
        )
        self.assertEqual(len(result["cases"]), 12)
        self.assertTrue(result["historical_reproduced_exactly"])
        for row, (case_id, gold, chosen, count) in zip(result["cases"], EXPECTED):
            with self.subTest(case=case_id):
                self.assertEqual(
                    (row["case_id"], row["expected_operator"]), (case_id, gold)
                )
                self.assertEqual(len(row["candidates"]), count)
                self.assertTrue(all(c["valid"] for c in row["candidates"]))
                for arm in ("baseline", "atlas_hint", "shuffled_sham"):
                    self.assertEqual(row["arms"][arm]["selected_operators"], [chosen])
                    stage = "selected" if gold == chosen else "never_generated"
                    self.assertEqual(row["arms"][arm]["stage"], stage)
        for summary in result["summary"].values():
            self.assertEqual(
                summary,
                {
                    "selected": 8,
                    "never_generated": 4,
                    "rejected": 0,
                    "misranked": 0,
                },
            )

    def test_stage_partition_with_synthetic_rows(self):
        classify = diagnostic.classify
        self.assertEqual(classify("scan", [], []), "never_generated")
        rejected = {"operators": ["scan"], "valid": False}
        valid = {"operators": ["scan"], "valid": True}
        self.assertEqual(classify("scan", [rejected], []), "rejected")
        self.assertEqual(classify("scan", [valid], ["report_result"]), "misranked")
        self.assertEqual(classify("scan", [rejected, valid], ["scan"]), "selected")
        # Selecting an invalid row cannot manufacture verifier eligibility.
        self.assertEqual(classify("scan", [rejected], ["scan"]), "rejected")

    def test_actual_verifier_rejects_missing_required_find_target(self):
        repo = Path("/home/juanbeck/.codex/worktrees/sprint-10-wb-base/Neural-Wokbench")
        if not repo.is_dir():
            self.skipTest("pinned local Workbench repository unavailable")
        with tempfile.TemporaryDirectory(prefix="uah-o2-verifier-control-") as temp:
            _, generator, verifier, *_ = diagnostic.pilot._load_pinned_workbench(
                Path(temp),
                repo,
            )
            program = generator.generate("find the red cup")[0]
            self.assertTrue(verifier.verify(program).valid)
            invalid = replace(program, pulses=(replace(program.pulses[0], inputs={}),))
            verdict = verifier.verify(invalid)
            self.assertFalse(verdict.valid)
            self.assertIn(
                "skill find_object missing required param target", verdict.errors
            )
            row = {"operators": ["find_object"], "valid": verdict.valid}
            self.assertEqual(diagnostic.classify("find_object", [row], []), "rejected")


if __name__ == "__main__":
    unittest.main()
