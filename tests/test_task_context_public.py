"""Public context owner tracer: fixture policy is not deployment policy."""

from dataclasses import replace
import json
import hashlib

import pytest

from test_model_invocation import _invocation_fixture, _RecordedProvider


def test_context_prepare_restore_and_public_fake_invocation(tmp_path):
    from ab_harness.lifecycle import LifecycleLedger
    from ab_harness.model_invocation import ModelInvocationAuthority, RawModelOutput
    from ab_harness.prompt_compiler import ConfiguredPromptSourceOwner
    from ab_harness.task_context import ContextPolicy, ContextRule

    ledger, _, lease, baseline, static_owner, environment, domain = _invocation_fixture(
        tmp_path, return_runtime=True
    )
    from ab_harness.environment_ingress import EnvironmentIngress
    from ab_harness.task_ingress_authority import TaskIngressAuthority

    other_ledger = LifecycleLedger(ledger.path)
    other_ingress = TaskIngressAuthority(
        environment_profile_id=environment.attestation.environment_profile_id,
        domain_contract_pack=domain, lifecycle_ledger=other_ledger,
    )
    other_ingress.admit(environment, EnvironmentIngress(
        "ingress:foreign-B", environment.environment_run_id, "request:notes",
        "request", "artifact:FOREIGN-B-PRIVATE", (("request_id", "task:foreign-B"),),
        "2026-10-04T10:00:00Z",
    ))
    source = ledger._test_prompt_source_owner.resolve(
        baseline.compiled_task_id, lease.agent_id, baseline.frame_id
    )
    policy = ContextPolicy(
        "fixture:policy:v1",
        ("fixture:selection", "fixture:retention", "fixture:disclosure", "fixture:current-use"),
        ("fixture:code:v1", "uah.task_history/v1", "fixture:config:v1"),
        100000, lease.context_tokens,
        (ContextRule("task_started", True, True, True, "none", False),
         ContextRule("task_compiled", True, True, True, "none", False)),
    )
    owner = ConfiguredPromptSourceOwner(
        (source,), context_configuration=((source.key, policy),)
    )
    before = ledger.validated_events()
    prepared = owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    reopened = LifecycleLedger(ledger.path)
    restored = owner.restore_context(
        reopened, lease, manifest=prepared.manifest, artifact=prepared.artifact
    )
    assert restored == prepared
    assert reopened.validated_events() == before
    assert prepared.compiled_prompt.messages[0] == baseline.messages[0]
    assert prepared.compiled_prompt.to_dict()["schema_version"] == "uah.compiled_prompt/v2"
    assert "FOREIGN-B" not in json.dumps(prepared.compiled_prompt.to_dict())
    assert "task:foreign-B" not in json.dumps(prepared.compiled_prompt.to_dict())
    data = json.loads(prepared.manifest.payload_json)
    assert data["watermark"]["sequence"] == before[-1].sequence
    assert [row["event_id"] for row in data["originals"]] == [
        event.event_id for event in before if event.task_id == baseline.task_id
    ]
    from ab_harness.task_context import ContextOverflow, TaskContextError, TaskHistory, ContextArtifact

    from ab_harness.task_context import PreparedContext
    from ab_harness.prompt_compiler import PromptMessage

    contradictory_message = json.loads(prepared.compiled_prompt.messages[-1].content)
    contradictory_message["derived_task_context"] = {"advisory": "counterfeit"}
    contradictory_prompt = replace(prepared.compiled_prompt, messages=(
        prepared.compiled_prompt.messages[0], PromptMessage("user", json.dumps(contradictory_message)),
    ))
    with pytest.raises(TaskContextError, match="incoherent"):
        PreparedContext(prepared.manifest, prepared.artifact, contradictory_prompt)
    missing = ConfiguredPromptSourceOwner((source,), context_configuration=((source.key, None),))
    with pytest.raises(TaskContextError, match="configuration unavailable"):
        missing.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    with pytest.raises(TaskContextError, match="requires prepared"):
        ModelInvocationAuthority(ledger, _RecordedProvider(ledger), prompt_source_owner=owner).invoke(
            lease, baseline, invocation_id="invocation:no-downgrade"
        )
    overflow_owner = ConfiguredPromptSourceOwner((source,), context_configuration=(
        (source.key, replace(policy, max_bytes=1)),
    ))
    with pytest.raises(ContextOverflow) as overflow:
        overflow_owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    assert json.loads(overflow.value.manifest.payload_json)["outcome"] == "mandatory_context_overflow"
    changed_owner = ConfiguredPromptSourceOwner((source,), context_configuration=(
        (source.key, replace(policy, policy_revision="fixture:changed-policy")),
    ))
    with pytest.raises(TaskContextError, match="originals/policy"):
        changed_owner.restore_context(ledger, lease, manifest=prepared.manifest, artifact=prepared.artifact)
    invalid_original = dict(data, originals=[dict(data["originals"][0], disposition="invented")])
    with pytest.raises(TaskContextError, match="disposition"):
        TaskHistory(json.dumps(invalid_original, sort_keys=True, separators=(",", ":")))
    missing_original = dict(data, originals=data["originals"][1:])
    def canonical(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    with pytest.raises(TaskContextError, match="originals/policy"):
        owner.restore_context(ledger, lease, manifest=TaskHistory(canonical(missing_original)), artifact=prepared.artifact)
    for malformed in (True, 1.0):
        bad_watermark = dict(data, watermark=dict(data["watermark"], sequence=malformed))
        with pytest.raises(TaskContextError, match="integers"):
            TaskHistory(canonical(bad_watermark))
    split = dict(data, watermark=dict(data["watermark"], commit_index=1, commit_size=2))
    with pytest.raises(TaskContextError, match="splits"):
        TaskHistory(canonical(split))
    with pytest.raises(TaskContextError, match="schema"):
        TaskHistory(canonical(dict(data, schema_version="uah.task_history/v999")))
    bad_artifact = json.loads(prepared.artifact.payload_json)
    bad_artifact["rendered_context_json"] = canonical({"schema_version": "uah.task_context/v999", "originals": [], "groups": [], "negative_observation_refs": []})
    with pytest.raises(TaskContextError, match="rendering"):
        ContextArtifact(canonical(bad_artifact))
    tampered_source = static_owner.resolve(baseline.compiled_task_id, lease.agent_id, baseline.frame_id)
    object.__setattr__(tampered_source.manifest, "harness_build_id", "tampered:nested")
    with pytest.raises((TypeError, ValueError)):
        ConfiguredPromptSourceOwner((tampered_source,), context_configuration=((tampered_source.key, policy),))
    assert ledger.validated_events() == before
    provider = _RecordedProvider(ledger)
    output = ModelInvocationAuthority(
        ledger, provider, prompt_source_owner=owner, clock=lambda: "2026-10-04T10:00:02Z"
    ).invoke(lease, prepared.compiled_prompt, invocation_id="invocation:context", context=prepared)
    assert isinstance(output, RawModelOutput)
    assert provider.calls == 1
    split_event = next(event for event in ledger.validated_events() if event.commit_index < event.commit_size)
    forged_tail = dict(data, watermark={key: getattr(split_event, key) for key in
                       ("sequence", "event_id", "commit_id", "commit_index", "commit_size")})
    forged_tail["watermark"]["commit_index"] = forged_tail["watermark"]["commit_size"]
    with pytest.raises(ValueError, match="incomplete commit"):
        owner.restore_context(ledger, lease, manifest=TaskHistory(canonical(forged_tail)), artifact=prepared.artifact)
    empty_owner = ConfiguredPromptSourceOwner((), frame_id=baseline.frame_id)
    replay = ModelInvocationAuthority(LifecycleLedger(ledger.path), provider, prompt_source_owner=empty_owner)
    assert replay.invoke(lease, prepared.compiled_prompt, invocation_id="invocation:context") == output
    assert provider.calls == 1

    class FailingProvider:
        def invoke(self, request):
            raise RuntimeError("fixture negative observation")

    ModelInvocationAuthority(ledger, FailingProvider(), prompt_source_owner=static_owner,
                             clock=lambda: "2026-10-04T10:00:03Z").invoke(
        lease, baseline, invocation_id="invocation:negative-original"
    )
    lying_policy = replace(policy, rules=policy.rules + (
        ContextRule("budget_granted", True, False, True, "none", False),
        ContextRule("model_invocation_started", True, True, False, "call", False),
        ContextRule("model_invocation_completed", True, True, False, "result", False),
        ContextRule("model_invocation_failed", True, True, False, "result", False),
    ))
    lying_owner = ConfiguredPromptSourceOwner((source,), context_configuration=((source.key, lying_policy),))
    from ab_harness.task_context import TaskContextError
    with pytest.raises(TaskContextError, match="intrinsic"):
        lying_owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)

    honest_policy = replace(lying_policy, rules=tuple(
        replace(rule, negative=True) if rule.event_type == "model_invocation_failed" else rule
        for rule in lying_policy.rules
    ))
    honest_owner = ConfiguredPromptSourceOwner((source,), context_configuration=((source.key, honest_policy),))
    honest = honest_owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    honest_data = json.loads(honest.manifest.payload_json)
    failed_event = next(event for event in ledger.validated_events() if event.event_type == "model_invocation_failed")
    assert honest_data["negative_observation_refs"] == [failed_event.event_id]
    assert any(failed_event.event_id in group["negative_observation_refs"] for group in honest_data["groups"])
    assert all(group["state"] == "completed" for group in honest_data["groups"])
    uncompacted_prefix = ledger.validated_events()
    final_bytes = len(canonical(honest.compiled_prompt.to_dict()).encode("utf-8"))
    bounded_owner = ConfiguredPromptSourceOwner((source,), context_configuration=((
        source.key, replace(honest_policy, max_bytes=final_bytes - 1),
    ),))
    bounded = bounded_owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    bounded_data = json.loads(bounded.manifest.payload_json)
    assert bounded_data["global_prefix_digest"] == honest_data["global_prefix_digest"]
    assert bounded_data["watermark"] == honest_data["watermark"]
    assert [(row["event_id"], row["content_hash"]) for row in bounded_data["originals"]] == [
        (row["event_id"], row["content_hash"]) for row in honest_data["originals"]
    ]
    assert any(row["disposition"] == "omitted" and row["reason"] == "capacity" for row in bounded_data["originals"])
    assert bounded_data["negative_observation_refs"] == honest_data["negative_observation_refs"]
    assert ledger.validated_events() == uncompacted_prefix

    from ab_harness.bindings import BindingCatalog
    from ab_harness.contracts import AgentOutput
    from ab_harness.proposal_admission import ProposalNormalizer, SemanticAdmission
    from ab_harness.schema_validation import InMemoryArgumentSchemaRegistry
    from ab_harness.acceptance import TaskAcceptanceEvaluator

    catalog = BindingCatalog(source.registry, source.bindings)
    gate = SemanticAdmission(catalog=catalog, environment_id=source.environment_id,
                             runtime_mode=source.runtime_mode,
                             schema_validator=InMemoryArgumentSchemaRegistry(source.argument_schemas))
    proposal = ProposalNormalizer().normalize(
        compiled_task=source.compiled_task, operation_id="operation:pending-note",
        raw_output_artifact_id=output.raw_output_artifact_id,
        output=AgentOutput("operation", {"object_id": "write_note", "arguments": {"text": "hello"}}, ("write_note",)),
    ).proposal
    admitted_before = gate.admit(source.compiled_task, proposal)
    accepted_before = TaskAcceptanceEvaluator().evaluate(source.compiled_task.effect_obligations, ())
    assert admitted_before.accepted
    assert accepted_before.status == "suspended"
    # Counterfeit opposite advisory views have no authority even with recomputed hashes.
    for claim in ("everything succeeded", "nothing succeeded"):
        counterfeit_data = json.loads(honest.artifact.payload_json)
        rendered = json.loads(counterfeit_data["rendered_context_json"])
        original = rendered["originals"][0]
        original["data_json"] = canonical(dict(json.loads(original["data_json"]), advisory=claim))
        original["event_id"] = "trace-event:sha256:" + hashlib.sha256(
            canonical({key: value for key, value in original.items() if key != "event_id"}).encode()
        ).hexdigest()
        counterfeit_data["selected_original_refs"][0] = original["event_id"]
        counterfeit_data["rendered_context_json"] = canonical(rendered)
        artifact = ContextArtifact(canonical(counterfeit_data))
        with pytest.raises(TaskContextError, match="originals/policy"):
            honest_owner.restore_context(ledger, lease, manifest=honest.manifest, artifact=artifact)
        assert gate.admit(source.compiled_task, proposal) == admitted_before
        assert TaskAcceptanceEvaluator().evaluate(source.compiled_task.effect_obligations, ()) == accepted_before
    assert "FOREIGN-B" not in json.dumps(provider.requests[0].to_dict())
    assert "global_prefix_digest" not in json.dumps(provider.requests[0].to_dict())
    assert "watermark" not in json.dumps(provider.requests[0].to_dict())

    # Genuine public domain lease is a pending call; a later owner cancellation survives.
    from ab_harness.domain_lifecycle import DomainLifecycleAdmission
    from ab_harness.environment import InProcessEnvironmentOwner

    ledger.record(proposal)
    ledger.record(admitted_before.admitted_operation)
    tool_lease = DomainLifecycleAdmission(environment_run=environment, environment_id=source.environment_id,
                                         lifecycle_ledger=ledger).request_execution(admitted_before.admitted_operation).execution_lease
    tool_policy = replace(honest_policy, rules=honest_policy.rules + (
        ContextRule("proposal_normalized", True, False, True, "none", False),
        ContextRule("semantic_admission_accepted", True, False, True, "none", False),
        ContextRule("domain_admission_leased", True, True, True, "call", False),
        ContextRule("execution_cancelled", True, True, True, "cancel", True),
    ))
    tool_owner = ConfiguredPromptSourceOwner((source,), context_configuration=((source.key, tool_policy),))
    pending = tool_owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    pending_groups = json.loads(pending.manifest.payload_json)["groups"]
    assert any(group["state"] == "pending" for group in pending_groups)
    effect_owner = InProcessEnvironmentOwner(environment_id=source.environment_id, environment_run=environment,
                                             catalog=catalog, handlers={}, lifecycle_ledger=other_ledger)
    effect_owner.cancel(tool_lease, requester_id="fixture:operator", request_artifact_id="fixture:cancel",
                        reason_code="fixture_cancelled")
    cancelled_prefix = ledger.validated_events()
    with pytest.raises(TaskContextError, match="stale"):
        ModelInvocationAuthority(ledger, provider, prompt_source_owner=tool_owner,
                                 clock=lambda: "2026-10-04T10:00:04Z").invoke(
            lease, pending.compiled_prompt, invocation_id="invocation:cancelled-suffix", context=pending
        )
    assert ledger.validated_events() == cancelled_prefix
    assert provider.calls == 1
    cancelled = tool_owner.prepare_context(ledger, lease, compiled_task_id=baseline.compiled_task_id)
    cancelled_data = json.loads(cancelled.manifest.payload_json)
    assert any(group["state"] == "cancelled" and group["negative_observation_refs"] for group in cancelled_data["groups"])
    assert cancelled_prefix[-1].event_id in cancelled_data["negative_observation_refs"]

    # Existing clock executes AFTER owner compile and BEFORE budget assessment.
    # New public B starts therefore reach the in-lock context guard, not an old seq gate.
    for model_calls in (2, 0):
        path = tmp_path / ("granted" if model_calls else "exhausted")
        path.mkdir()
        ledger2, _, lease2, base2, source_owner2, env2, domain2 = _invocation_fixture(
            path, model_calls=model_calls, return_runtime=True
        )
        source2 = source_owner2.resolve(base2.compiled_task_id, lease2.agent_id, base2.frame_id)
        owner2 = ConfiguredPromptSourceOwner((source2,), context_configuration=((source2.key, policy),))
        candidate = owner2.prepare_context(ledger2, lease2, compiled_task_id=base2.compiled_task_id)
        writer = LifecycleLedger(ledger2.path)
        ingress2 = TaskIngressAuthority(
            environment_profile_id=env2.attestation.environment_profile_id,
            domain_contract_pack=domain2, lifecycle_ledger=writer,
        )
        suffix = []

        def competing_clock():
            ingress2.admit(env2, EnvironmentIngress(
                "ingress:B-after-compile", env2.environment_run_id, "request:notes",
                "request", "artifact:B-after-compile", (("request_id", "task:B-after-compile"),),
                "2026-10-04T10:00:01Z",
            ))
            suffix[:] = writer.validated_events()
            return "2026-10-04T10:00:02Z"

        from ab_harness.task_context import TaskContextError
        provider2 = _RecordedProvider(ledger2)
        authority2 = ModelInvocationAuthority(ledger2, provider2, prompt_source_owner=owner2, clock=competing_clock)
        with pytest.raises(TaskContextError, match="stale"):
            authority2.invoke(lease2, candidate.compiled_prompt, invocation_id="invocation:stale", context=candidate)
        assert provider2.calls == 0
        assert ledger2.validated_events() == tuple(suffix)
        assert suffix[-1].task_id == "task:B-after-compile"
        assert not any(event.event_type in {"budget_granted", "budget_exhausted", "model_invocation_started"}
                       for event in suffix)

    unfinished_path = tmp_path / "unfinished"
    unfinished_path.mkdir()
    ledger3, _, lease3, base3, static3, _, _ = _invocation_fixture(unfinished_path, return_runtime=True)
    source3 = static3.resolve(base3.compiled_task_id, lease3.agent_id, base3.frame_id)
    owner3 = ConfiguredPromptSourceOwner((source3,), context_configuration=((source3.key, policy),))
    prepared3 = owner3.prepare_context(ledger3, lease3, compiled_task_id=base3.compiled_task_id)

    class InterruptedProvider:
        calls = 0

        def invoke(self, request):
            self.calls += 1
            raise KeyboardInterrupt()

    interrupted = InterruptedProvider()
    with pytest.raises(KeyboardInterrupt):
        ModelInvocationAuthority(ledger3, interrupted, prompt_source_owner=owner3,
                                 clock=lambda: "2026-10-04T10:00:02Z").invoke(
            lease3, prepared3.compiled_prompt, invocation_id="invocation:context-unfinished", context=prepared3
        )
    outstanding_prefix = ledger3.validated_events()
    with pytest.raises(ValueError, match="automatic retry is forbidden"):
        ModelInvocationAuthority(LifecycleLedger(ledger3.path), interrupted, prompt_source_owner=empty_owner).invoke(
            lease3, prepared3.compiled_prompt, invocation_id="invocation:context-unfinished"
        )
    assert interrupted.calls == 1
    assert ledger3.validated_events() == outstanding_prefix

    inspection_path = tmp_path / "pending-inspection"
    inspection_path.mkdir()
    ledger4, _, lease4, base4, static4, _, _ = _invocation_fixture(inspection_path, return_runtime=True)
    source4 = static4.resolve(base4.compiled_task_id, lease4.agent_id, base4.frame_id)
    inspect_policy = replace(honest_policy, max_bytes=1_000_000)
    owner4 = ConfiguredPromptSourceOwner((source4,), context_configuration=((source4.key, inspect_policy),))
    inspected = []

    class InspectingProvider:
        calls = 0

        def invoke(self, request):
            self.calls += 1
            assert ledger4.replay_agent_run(lease4.agent_run_id).status == "invoking"
            pending_context = owner4.prepare_context(ledger4, lease4, compiled_task_id=base4.compiled_task_id)
            inspected.append(pending_context)
            inside_prefix = ledger4.validated_events()
            with pytest.raises(ValueError, match="exact ready"):
                ModelInvocationAuthority(ledger4, self, prompt_source_owner=owner4,
                                         clock=lambda: "2026-10-04T10:00:02Z").invoke(
                    lease4, pending_context.compiled_prompt, invocation_id="invocation:forbidden-reentry",
                    context=pending_context,
                )
            assert ledger4.validated_events() == inside_prefix
            return {"output_type": "operation", "object_id": "write_note", "arguments": {"text": "hello"}}

    inspector = InspectingProvider()
    result4 = ModelInvocationAuthority(ledger4, inspector, prompt_source_owner=static4,
                                      clock=lambda: "2026-10-04T10:00:02Z").invoke(
        lease4, base4, invocation_id="invocation:pending-inspection",
    )
    assert isinstance(result4, RawModelOutput)
    assert inspector.calls == 1
    observed = json.loads(inspected[0].manifest.payload_json)
    assert any(group["state"] == "pending" and group["call_refs"] and not group["result_refs"]
               for group in observed["groups"])
    completed_prefix = ledger4.validated_events()
    with pytest.raises(TaskContextError, match="stale"):
        ModelInvocationAuthority(ledger4, inspector, prompt_source_owner=owner4,
                                 clock=lambda: "2026-10-04T10:00:03Z").invoke(
            lease4, inspected[0].compiled_prompt, invocation_id="invocation:pending-too-old", context=inspected[0],
        )
    assert ledger4.validated_events() == completed_prefix
    assert inspector.calls == 1
    fresh = owner4.prepare_context(ledger4, lease4, compiled_task_id=base4.compiled_task_id)
    assert fresh.manifest.task_history_id != inspected[0].manifest.task_history_id
    fresh_result = ModelInvocationAuthority(ledger4, inspector, prompt_source_owner=owner4,
                                           clock=lambda: "2026-10-04T10:00:03Z").invoke(
        lease4, fresh.compiled_prompt, invocation_id="invocation:fresh-after-pending", context=fresh,
    )
    assert isinstance(fresh_result, RawModelOutput)
    assert inspector.calls == 2
    assert len([event for event in ledger4.validated_events() if event.event_type == "budget_granted"]) == 2
    assert len([event for event in ledger4.validated_events() if event.event_type == "model_invocation_started"]) == 2
