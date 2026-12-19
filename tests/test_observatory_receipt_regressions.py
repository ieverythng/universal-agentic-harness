"""Public synthetic controls for O1 receipt/refusal projection only."""
import copy
import hashlib
import json

import pytest

from ab_harness.environment import ExecutionReceipt
from ab_harness.lifecycle import LifecycleLedger
from ab_harness.lifecycle import TraceEvent
from ab_harness.observatory import ObservatoryDataLabel
from ab_harness.observatory import project_observatory
from ab_harness.observatory import render_observatory
from ab_harness_nao.smoke import record_smoke_run


def _events_with(mutate, events=None):
    if events is None:
        events = record_smoke_run().lifecycle_ledger.events()
    rewritten, remap = [], {}
    for event in events:
        payload = event.to_dict()
        payload.pop("event_id")
        data = copy.deepcopy(event.data)
        refs = list(event.artifact_refs)
        event_type = mutate(event, data, refs)
        if event_type is not None:
            payload["event_type"] = event_type
        payload["data_json"] = json.dumps(
            data, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        payload["artifact_refs"] = refs
        payload["parent_event_id"] = remap.get(
            payload["parent_event_id"], payload["parent_event_id"]
        )
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
        payload["event_id"] = "trace-event:sha256:" + hashlib.sha256(
            encoded.encode()
        ).hexdigest()
        remap[event.event_id] = payload["event_id"]
        rewritten.append(TraceEvent.from_dict(payload))
    return rewritten


def _cup_views(events, *, label="synthetic"):
    projection = project_observatory(events, data_label=label)
    trace = next(trace for trace in projection.traces if trace.task_id == "find_the_cup")
    return trace.evidence_views


def test_valid_receipt_still_projects_separate_owner_and_normalized_bodies():
    events = record_smoke_run().lifecycle_ledger.events()
    receipt = next(
        ExecutionReceipt.from_dict(event.data["execution_receipt"])
        for event in events
        if event.task_id == "find_the_cup"
        and event.event_type == "execution_completed"
    )

    issued = [view.data for view in _cup_views(events) if view.data["status"] == "issued"]

    assert issued
    assert issued[0]["data_label"] == "synthetic"
    assert issued[0]["native_owner_result"]["evidence_ref"] == receipt.evidence.evidence_ref
    assert issued[0]["normalized_evidence"]["evidence_ref"] == receipt.evidence.evidence_ref
    assert issued[0]["native_owner_result"] != issued[0]["normalized_evidence"]
    assert issued[0]["freshness"] == {
        "policy_ref": "UNAVAILABLE",
        "decision_ref": "UNAVAILABLE",
    }


def test_same_reference_modified_normalized_body_is_not_issued():
    def modify(event, data, _refs):
        if event.task_id == "find_the_cup" and event.event_type == "execution_completed":
            receipt = data["execution_receipt"]
            reference = receipt["owner_result"]["evidence_ref"]
            receipt["owner_result"]["payload"] = {"marker": "modified"}
            receipt["evidence"]["payload"] = {"marker": "modified"}
            assert receipt["owner_result"]["evidence_ref"] == reference
            assert receipt["evidence"]["evidence_ref"] == reference

    events = _events_with(modify)

    assert not any(view.data["status"] == "issued" for view in _cup_views(events))


def test_foreign_evidence_artifact_id_cannot_bind_a_valid_receipt():
    original = record_smoke_run().lifecycle_ledger.events()
    foreign = next(
        event.data["evidence_artifact_id"]
        for event in original
        if event.task_id == "find_the_bottle_counterexample"
        and event.event_type == "evidence_issued"
    )

    def modify(event, data, refs):
        if event.task_id == "find_the_cup" and event.event_type == "evidence_issued":
            own = data["evidence_artifact_id"]
            assert own != foreign
            data["evidence_artifact_id"] = foreign
            refs[:] = [foreign if ref == own else ref for ref in refs]

    events = _events_with(modify)

    assert not any(view.data["status"] == "issued" for view in _cup_views(events))


def test_partial_receipt_markers_do_not_fall_back_to_legacy():
    def strip_completion(event, data, _refs):
        if event.task_id == "find_the_cup" and event.event_type == "execution_completed":
            data.pop("execution_receipt", None)
            data.pop("receipt_projection_version", None)

    views = _cup_views(_events_with(strip_completion))

    assert any(view.data["status"] == "incomplete" for view in views)
    assert not any(view.data["status"] == "issued" for view in views)
    assert all(view.data["native_owner_result"] == "UNAVAILABLE" for view in views)


@pytest.mark.parametrize("change", ["missing-admission", "missing-start-marker", "wrong-start-marker", "wrong-start-lease", "foreign-run-in-body"])
def test_marked_receipt_requires_its_exact_authority_lineage(change):
    def modify(event, data, _refs):
        if event.task_id != "find_the_cup":
            return
        if event.event_type == "execution_completed" and change == "missing-admission":
            data.pop("admission_id")
        if event.event_type == "execution_started":
            if change == "missing-start-marker":
                data.pop("receipt_projection_version")
            elif change == "wrong-start-marker":
                data["receipt_projection_version"] = "wrong/v1"
            elif change == "wrong-start-lease":
                data["execution_lease_id"] = "foreign-lease"
        if event.event_type == "execution_completed" and change == "foreign-run-in-body":
            data["environment_run_id"] = "foreign-run"

    views = [view.data for view in _cup_views(_events_with(modify))]

    assert views and all(view["status"] == "incomplete" for view in views)
    assert all(view["normalized_evidence"] == "UNAVAILABLE" for view in views)


def test_genuinely_unmarked_historical_pair_remains_legacy_only():
    def strip_family(event, data, _refs):
        if event.task_id != "find_the_cup":
            return
        if event.event_type in {
            "execution_started",
            "execution_completed",
            "evidence_issued",
        }:
            data.pop("receipt_projection_version", None)
        if event.event_type == "execution_completed":
            data.pop("execution_receipt", None)

    views = _cup_views(_events_with(strip_family))
    legacy = [view.data for view in views if view.data["status"] == "issued"]

    assert len(legacy) == 1
    assert legacy[0]["native_owner_result"] == "UNAVAILABLE"
    assert legacy[0]["normalized_evidence"] == "UNAVAILABLE"
    assert legacy[0]["data_label"] == "synthetic"


def test_issued_completion_cannot_be_reclassified_as_a_refusal():
    def modify(event, data, _refs):
        if event.task_id == "find_the_cup" and event.event_type == "evidence_issued":
            data["rejection_id"] = data["evidence_artifact_id"]
            data["reason_codes"] = ["synthetic-refusal"]
            data["receipt_projection_version"] = "wrong/v0"
            return "evidence_rejected"
        return None

    views = [view.data for view in _cup_views(_events_with(modify))]

    assert [view["status"] for view in views] == ["incomplete"]
    assert views[0]["refusal_facts"] == "UNAVAILABLE"


@pytest.mark.parametrize("receipt_at", [None, "execution_started", "execution_completed", "evidence_rejected"])
def test_refusal_projects_recorded_reason_without_inventing_owner_body(tmp_path, receipt_at):
    from ab_harness.contracts import OwnerExecutionResult
    from ab_harness.environment import InProcessEnvironmentOwner
    from tests.test_two_stage_admission import _admission_fixture
    from tests.test_two_stage_admission import _prepared_execution_lease

    compiled, catalog, environment_run = _admission_fixture()
    ledger = LifecycleLedger(tmp_path / "refusal.jsonl")
    lease = _prepared_execution_lease(
        ledger=ledger,
        compiled=compiled,
        catalog=catalog,
        environment_run=environment_run,
        operation_id="operation:receipt-refusal-regression",
    )
    owner = InProcessEnvironmentOwner(
        environment_id="nao_fake",
        environment_run=environment_run,
        catalog=catalog,
        lifecycle_ledger=ledger,
        handlers={
            "fake_nao.skills:find_object": lambda _args: OwnerExecutionResult(
                evidence_ref="", succeeded=True, observed_effects=()
            )
        },
    )
    assert owner.execute(lease).rejection is not None

    if receipt_at is not None:
        accepted = next(
            event.data["execution_receipt"]
            for event in record_smoke_run().lifecycle_ledger.events()
            if "execution_receipt" in event.data
        )

        def add_misplaced_receipt(event, data, _refs):
            if event.event_type == receipt_at:
                data["execution_receipt"] = accepted

        altered = _events_with(add_misplaced_receipt, ledger.events())
        views = project_observatory(altered).traces[0].evidence_views
        assert [view.data["status"] for view in views] == ["incomplete"]
        assert views[0].data["refusal_facts"] == "UNAVAILABLE"
        return

    projection = project_observatory(ledger)
    views = projection.traces[0].evidence_views
    refusal = next(view.data for view in views if view.data["status"] == "refused")

    assert refusal["refusal_facts"]["reason_codes"] == [
        "missing_evidence_reference",
        "successful_result_without_observable",
    ]
    assert refusal["native_owner_result"] == "UNAVAILABLE"
    assert refusal["normalized_evidence"] == "UNAVAILABLE"
    assert refusal["freshness"] == {
        "policy_ref": "UNAVAILABLE",
        "decision_ref": "UNAVAILABLE",
    }


def test_raw_synthetic_projection_does_not_mutate_wire_or_invent_freshness():
    ledger = record_smoke_run().lifecycle_ledger
    events_before = tuple(event.to_dict() for event in ledger.events())
    graph_before = render_observatory(ledger).graph_json

    projection = project_observatory(ledger.events())
    cup = next(trace for trace in projection.traces if trace.task_id == "find_the_cup")
    issued = next(view.data for view in cup.evidence_views if view.data["status"] == "issued")

    assert projection.data_label is ObservatoryDataLabel.SYNTHETIC
    assert issued["data_label"] == "synthetic"
    assert issued["freshness"] == {
        "policy_ref": "UNAVAILABLE",
        "decision_ref": "UNAVAILABLE",
    }
    assert tuple(event.to_dict() for event in ledger.events()) == events_before
    assert render_observatory(ledger).graph_json == graph_before


def test_html_exposes_issue_and_refusal_section_without_evaluating_obligations():
    ledger = record_smoke_run().lifecycle_ledger

    rendered = render_observatory(ledger).html

    assert "Owner evidence and refusals" in rendered
    assert "<summary>issued</summary>" in rendered
    assert "<h3>Effect obligations</h3>" not in rendered
