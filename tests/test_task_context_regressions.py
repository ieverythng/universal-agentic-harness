"""SPR03-R1 public regressions for typed associations and actual owner outcomes."""
from dataclasses import replace
import json

import pytest

from test_task_context_integration import (
    RecordingProvider, CALL_TIME, configured_history_owner,
    public_scenario as public_scenario, history_policy as history_policy,
)
from ab_harness.bindings import BindingCatalog
from ab_harness.contracts import AgentOutput
from ab_harness.domain_lifecycle import DomainLifecycleAdmission
from ab_harness.environment import InProcessEnvironmentOwner
from ab_harness.model_invocation import ModelInvocationAuthority, RawModelOutput
from ab_harness.proposal_admission import ProposalNormalizer, SemanticAdmission
from ab_harness.runtime_controls import TaskRuntimeControlAuthority
from ab_harness.schema_validation import InMemoryArgumentSchemaRegistry
from ab_harness.task_context import ContextRule, TaskContextError


@pytest.mark.parametrize("model_first", (True, False))
@pytest.mark.parametrize("shared_id", (True, False))
def test_model_result_never_completes_independent_pending_tool(
    public_scenario, history_policy, model_first, shared_id,
):
    s = public_scenario
    source = s.sources["A"]
    raw_id = "shared-id"  # Valid arbitrary identity, without family hints.
    tool_id = raw_id if shared_id else "distinct-tool-id"
    provider = RecordingProvider(s.ledger)
    authority = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                         clock=lambda: CALL_TIME)
    catalog = BindingCatalog(source.registry, source.bindings)

    def lease_tool(raw_artifact):
        proposed = ProposalNormalizer().normalize(
            compiled_task=source.compiled_task, operation_id=tool_id,
            raw_output_artifact_id=raw_artifact,
            output=AgentOutput("operation", {"object_id": "write_note", "arguments": {"text": "hello"}}, ("write_note",)),
        ).proposal
        s.ledger.record(proposed)
        admitted = SemanticAdmission(
            catalog=catalog, environment_id=source.environment_id, runtime_mode=source.runtime_mode,
            schema_validator=InMemoryArgumentSchemaRegistry(source.argument_schemas),
        ).admit(source.compiled_task, proposed).admitted_operation
        assert admitted is not None
        s.ledger.record(admitted)
        return DomainLifecycleAdmission(
            environment_run=s.environment, environment_id=source.environment_id, lifecycle_ledger=s.ledger,
        ).request_execution(admitted).execution_lease

    if model_first:
        result = authority.invoke(s.lease, source.compile(), invocation_id=raw_id)
        assert isinstance(result, RawModelOutput)
        tool = lease_tool(result.raw_output_artifact_id)
    else:
        # A genuine typed external proposal may precede model work; it is not effect evidence.
        tool = lease_tool("fixture:external-proposal:A")
        result = authority.invoke(s.lease, source.compile(), invocation_id=raw_id)
        assert isinstance(result, RawModelOutput)
    assert tool is not None
    policy = replace(history_policy, rules=history_policy.rules + (
        ContextRule("proposal_normalized", True, True, True, "none", False),
        ContextRule("semantic_admission_accepted", True, True, True, "none", False),
        ContextRule("domain_admission_leased", True, True, True, "call", False),
        ContextRule("execution_cancelled", True, True, True, "cancel", True),
    ))
    owner = configured_history_owner(s, policy)
    before = s.ledger.validated_events()
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=source.compiled_task.compiled_task_id)
    groups = json.loads(prepared.manifest.payload_json)["groups"]
    model_call = next(event for event in before if event.event_type == "model_invocation_started")
    tool_call = next(event for event in before if event.event_type == "domain_admission_leased")
    model_group = next(group for group in groups if model_call.event_id in group["call_refs"])
    tool_group = next(group for group in groups if tool_call.event_id in group["call_refs"])
    assert model_group["group_id"] != tool_group["group_id"]
    assert model_group["state"] == "completed" and len(model_group["call_refs"]) == 1
    assert tool_group["state"] == "pending" and not tool_group["result_refs"]
    assert len(groups) == 2
    assert s.ledger.validated_events() == before
    outcome = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=owner,
                                       clock=lambda: CALL_TIME).invoke(
        s.lease, prepared.compiled_prompt, invocation_id="publish:context", context=prepared,
    )
    assert isinstance(outcome, RawModelOutput)
    visible = json.loads(provider.requests[-1].compiled_prompt.messages[-1].content)["derived_task_context"]
    assert next(group for group in visible["groups"] if tool_call.event_id in group["call_refs"])["state"] == "pending"
    assert not any(event.event_type in {"execution_completed", "execution_failed", "execution_cancelled"} for event in before)
    InProcessEnvironmentOwner(environment_id=source.environment_id, environment_run=s.environment,
                              catalog=catalog, handlers={}, lifecycle_ledger=s.ledger).cancel(
        tool, requester_id="fixture:operator", request_artifact_id="fixture:cancel", reason_code="fixture_cancelled",
    )
    cancelled = owner.prepare_context(s.ledger, s.lease, compiled_task_id=source.compiled_task.compiled_task_id)
    continued = next(group for group in json.loads(cancelled.manifest.payload_json)["groups"]
                     if tool_call.event_id in group["call_refs"])
    assert continued["group_id"] == tool_group["group_id"] and continued["state"] == "cancelled"
    assert continued["cancel_refs"] and continued["negative_observation_refs"]
    assert len(provider.requests) == 2


@pytest.mark.parametrize("negative_ack", (False, True))
def test_actual_within_budget_observation_is_never_a_negative(
    public_scenario, history_policy, negative_ack,
):
    s = public_scenario
    source = s.sources["A"]
    result = TaskRuntimeControlAuthority(s.ledger).evaluate_timeout(
        compiled_task=source.compiled_task, observed_at="2026-10-04T10:00:02Z", policy_revision="fixture:walltime:v1",
    )
    assert result.outcome == "within_budget"
    original = s.ledger.validated_events()[-1]
    policy = replace(history_policy, rules=history_policy.rules + (
        ContextRule("task_timeout_recorded", True, True, True, "none", negative_ack),
    ))
    owner = configured_history_owner(s, policy)
    before = s.ledger.validated_events()
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=source.compiled_task.compiled_task_id)
    manifest = json.loads(prepared.manifest.payload_json)
    assert original.event_id not in manifest["negative_observation_refs"]
    assert original.event_id in json.loads(prepared.artifact.payload_json)["selected_original_refs"]
    assert s.ledger.validated_events() == before


def test_actual_timed_out_requires_negative_retention_ack(public_scenario, history_policy):
    s = public_scenario
    source = s.sources["A"]
    result = TaskRuntimeControlAuthority(s.ledger).evaluate_timeout(
        compiled_task=source.compiled_task, observed_at="2026-10-04T10:01:01Z", policy_revision="fixture:walltime:v1",
    )
    assert result.outcome == "timed_out"
    original = s.ledger.validated_events()[-1]
    rule = ContextRule("task_timeout_recorded", True, True, True, "none", True)
    owner = configured_history_owner(s, replace(history_policy, rules=history_policy.rules + (rule,)))
    before = s.ledger.validated_events()
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=source.compiled_task.compiled_task_id)
    assert original.event_id in json.loads(prepared.manifest.payload_json)["negative_observation_refs"]
    refused = configured_history_owner(s, replace(history_policy, rules=history_policy.rules + (replace(rule, negative=False),)))
    with pytest.raises(TaskContextError, match="intrinsic"):
        refused.prepare_context(s.ledger, s.lease, compiled_task_id=source.compiled_task.compiled_task_id)
    assert s.ledger.validated_events() == before

@pytest.mark.parametrize("field", ("provenance_refs", "configuration_refs"))
@pytest.mark.parametrize("bad", ("fixture:bad", {"fixture:bad": 1}, None, [""], ["fixture:ok", 3]))
def test_serialized_policy_reference_arrays_reject_wrong_types(public_scenario, history_policy, field, bad):
    from ab_harness.task_context import TaskHistory

    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    before = s.ledger.validated_events()
    payload = json.loads(prepared.manifest.payload_json)
    payload["policy"][field] = bad
    with pytest.raises(TaskContextError):
        TaskHistory(json.dumps(payload, sort_keys=True, separators=(",", ":")))
    assert s.ledger.validated_events() == before


def test_genuine_serialized_context_roundtrip_and_own_nested_wire_types(public_scenario, history_policy):
    from ab_harness.task_context import TaskHistory, ContextArtifact

    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    before = s.ledger.validated_events()
    manifest = TaskHistory(prepared.manifest.payload_json)
    artifact = ContextArtifact(prepared.artifact.payload_json)
    assert owner.restore_context(s.ledger, s.lease, manifest=manifest, artifact=artifact) == prepared
    for bad in ("fixture:bad", {"event_type": "task_started"}, None, ["not-a-rule"]):
        payload = json.loads(manifest.payload_json)
        payload["policy"]["rules"] = bad
        with pytest.raises(TaskContextError):
            TaskHistory(json.dumps(payload, sort_keys=True, separators=(",", ":")))
    for bad in ({}, None, 3, "not JSON"):
        payload = json.loads(artifact.payload_json)
        payload["rendered_context_json"] = bad
        with pytest.raises(TaskContextError):
            ContextArtifact(json.dumps(payload, sort_keys=True, separators=(",", ":")))
    assert s.ledger.validated_events() == before

@pytest.mark.parametrize("duplicate", (False, True))
def test_nested_lease_rejects_pair_arrays_before_legacy_loader(public_scenario, history_policy, duplicate):
    from ab_harness.task_context import TaskHistory

    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    before = s.ledger.validated_events()
    payload = json.loads(prepared.manifest.payload_json)
    pairs = list(payload["lease"].items())
    if duplicate:
        pairs.insert(0, ["agent_id", "forged-first-value"])
    payload["lease"] = pairs
    with pytest.raises(TaskContextError):
        TaskHistory(json.dumps(payload, sort_keys=True, separators=(",", ":")))
    assert s.ledger.validated_events() == before


def test_genuine_lease_object_roundtrip_and_exact_keys(public_scenario, history_policy):
    from ab_harness.task_context import TaskHistory

    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    assert owner.restore_context(s.ledger, s.lease, manifest=TaskHistory(prepared.manifest.payload_json), artifact=prepared.artifact) == prepared
    for missing in (True, False):
        payload = json.loads(prepared.manifest.payload_json)
        if missing:
            del payload["lease"]["model_lease_id"]
        else:
            payload["lease"]["unknown"] = "not-a-lease-field"
        with pytest.raises(TaskContextError):
            TaskHistory(json.dumps(payload, sort_keys=True, separators=(",", ":")))


@pytest.mark.parametrize("action", ([], {}))
def test_group_action_wrong_type_refuses_as_context_error(action):
    with pytest.raises(TaskContextError):
        ContextRule("task_started", True, True, True, action, False)
