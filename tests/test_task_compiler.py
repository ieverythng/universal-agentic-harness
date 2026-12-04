from dataclasses import replace

import pytest

from ab_harness import ABControlBand
from ab_harness import AbstractionFrame
from ab_harness import AgentRoleSpec
from ab_harness import DomainContractPack
from ab_harness import DomainEffectRule
from ab_harness import EnvironmentIngress
from ab_harness import EnvironmentRun
from ab_harness import EnvironmentRunAttestation
from ab_harness import EnvironmentTaskRegistry
from ab_harness import LifecycleLedger
from ab_harness import RegistrySnapshot
from ab_harness import TaskBudgets
from ab_harness import TaskEffectRequest
from ab_harness import TaskIngressAuthority
from ab_harness import TaskIngressRule
from ab_harness import TaskSpec
from ab_harness import TaskSpecCompiler
from ab_harness import inspect_frame_object
from ab_harness.lifecycle import TaskStartedFact


@pytest.mark.parametrize("field", ("wall_time_seconds", "model_calls", "tool_calls", "retry_attempts"))
@pytest.mark.parametrize("invalid", (True, 1.5, float("nan"), float("inf")))
def test_task_budgets_reject_noninteger_limits_before_compilation(field, invalid):
    values = dict(wall_time_seconds=90, model_calls=3, tool_calls=12, retry_attempts=0)
    values[field] = invalid
    with pytest.raises(ValueError, match="finite integers"):
        TaskBudgets(**values)


def _compiler_inputs(lifecycle_ledger=None):
    registry = RegistrySnapshot.from_json_file("tests/fixtures/ab_registry.json")
    role = AgentRoleSpec(
        role_id="planner",
        allowed_output_types=("executable_plan",),
        control_band=ABControlBand(1, 1, 1, inspect_down_to_level=0),
    )
    frame = AbstractionFrame(
        frame_id="nao_runtime",
        substrate="typed robot task runtime",
        atomicity_rule="AB1 objects are directly callable",
        registry_version=registry.version,
    )
    domain = DomainContractPack.issue(
        domain_contract_pack_id="domain-pack:nao:v1",
        frame_id=frame.frame_id,
        registry_version=registry.version,
        allowed_role_ids=("planner",),
        supported_task_type_ids=("find_and_report",),
        ingress_rules=(
            TaskIngressRule(
                binding_id="binding:nao.request:v1",
                ingress_type="user_request",
                action="start_task",
                task_id_lineage_key="goal_id",
            ),
        ),
        effect_rules=(
            DomainEffectRule(
                effect_id="fresh detector-backed result returned",
                object_id="find_object",
                evidence_owner="object_finder",
                failure_policy="terminal",
            ),
        ),
        prohibited_effects=("direct_kb_write",),
    )
    ledger = lifecycle_ledger if lifecycle_ledger is not None else LifecycleLedger()
    task_registry = EnvironmentTaskRegistry(ledger)
    environment_run = EnvironmentRun(
        EnvironmentRunAttestation(
            environment_run_id="environment-run:nao:001",
            environment_profile_id="environment-profile:nao:v1",
            domain_contract_pack_revision=domain.revision,
            native_runtime_revision="nao-fixture:v1",
            environment_owner_id="nao_fixture.owner",
            attestation_id="environment-attestation:nao:001",
            started_at="2026-09-28T09:00:00Z",
            readiness_evidence_refs=("artifact:readiness:nao:001",),
        )
    )
    normalized_ingress = EnvironmentIngress(
        environment_ingress_id="environment-ingress:find-cup:001",
        environment_run_id=environment_run.environment_run_id,
        binding_id="binding:nao.request:v1",
        ingress_type="user_request",
        payload_artifact_id="artifact:request:find-cup:001",
        native_lineage=(("goal_id", "goal:find-cup:001"),),
        observed_at="2026-09-28T09:00:01Z",
    )
    ingress = TaskIngressAuthority(
        environment_profile_id=environment_run.attestation.environment_profile_id,
        domain_contract_pack=domain,
        lifecycle_ledger=ledger,
    ).admit(environment_run, normalized_ingress)
    task = TaskSpec(
        task_id=ingress.task_id,
        trace_id=ingress.trace_id,
        task_type_id="find_and_report",
        role_id="planner",
        frame_id=frame.frame_id,
        domain_contract_pack_revision=domain.revision,
        goal="find the red cup and report the grounded result",
        requested_effects=(
            TaskEffectRequest(
                obligation_id="target_observed",
                effect_id="fresh detector-backed result returned",
                requirement="required",
            ),
        ),
        prohibited_effects=("direct_speech",),
        budgets=TaskBudgets(
            wall_time_seconds=90,
            model_calls=3,
            tool_calls=12,
        ),
    )
    return {
        "task_ingress_decision": ingress,
        "task_spec": task,
        "role": role,
        "frame": frame,
        "registry": registry,
        "domain_contract_pack": domain,
        "task_registry": task_registry,
    }


def _reissue_domain(domain, **changes):
    values = {
        "domain_contract_pack_id": domain.domain_contract_pack_id,
        "frame_id": domain.frame_id,
        "registry_version": domain.registry_version,
        "allowed_role_ids": domain.allowed_role_ids,
        "supported_task_type_ids": domain.supported_task_type_ids,
        "ingress_rules": domain.ingress_rules,
        "effect_rules": domain.effect_rules,
        "prohibited_effects": domain.prohibited_effects,
    }
    values.update(changes)
    return DomainContractPack.issue(**values)


def _use_domain(inputs, domain):
    previous = inputs["task_ingress_decision"]
    environment_run = EnvironmentRun(
        EnvironmentRunAttestation(
            environment_run_id=previous.environment_run_id,
            environment_profile_id="environment-profile:nao:v1",
            domain_contract_pack_revision=domain.revision,
            native_runtime_revision="nao-fixture:v1",
            environment_owner_id="nao_fixture.owner",
            attestation_id="environment-attestation:nao:001",
            started_at="2026-09-28T09:00:00Z",
            readiness_evidence_refs=("artifact:readiness:nao:001",),
        )
    )
    normalized_ingress = EnvironmentIngress(
        environment_ingress_id=previous.environment_ingress_id,
        environment_run_id=previous.environment_run_id,
        binding_id="binding:nao.request:v1",
        ingress_type="user_request",
        payload_artifact_id="artifact:request:find-cup:001",
        native_lineage=(("goal_id", previous.task_id),),
        observed_at="2026-09-28T09:00:01Z",
    )
    ledger = LifecycleLedger()
    task_registry = EnvironmentTaskRegistry(ledger)
    ingress = TaskIngressAuthority(
        environment_profile_id=environment_run.attestation.environment_profile_id,
        domain_contract_pack=domain,
        lifecycle_ledger=ledger,
    ).admit(environment_run, normalized_ingress)
    inputs["domain_contract_pack"] = domain
    inputs["task_registry"] = task_registry
    inputs["task_ingress_decision"] = ingress
    inputs["task_spec"] = replace(
        inputs["task_spec"],
        domain_contract_pack_revision=domain.revision,
    )


def test_task_spec_compiles_one_frozen_projection_and_obligation_set():
    inputs = _compiler_inputs()

    compiled = TaskSpecCompiler().compile(**inputs)

    assert compiled.task_id == inputs["task_spec"].task_id
    assert compiled.trace_id == inputs["task_spec"].trace_id
    assert (
        compiled.environment_run_id
        == inputs["task_ingress_decision"].environment_run_id
    )
    assert compiled.interaction_module.object_ids == frozenset(
        {"find_object", "resolve_target_reference"}
    )
    assert compiled.effect_obligations[0].object_id == "find_object"
    assert compiled.effect_obligations[0].evidence_owner == "object_finder"
    assert compiled.prohibited_effects == ("direct_kb_write", "direct_speech")
    assert compiled.budgets == inputs["task_spec"].budgets
    assert compiled.compiled_task_id == (
        "compiled-task:sha256:"
        "54b3dd46199545f76341b5c1dfaa69023a9147e5adc5c758515802aacfba9739"
    )


def test_domain_rule_cannot_assign_evidence_to_a_non_owner():
    inputs = _compiler_inputs()
    domain = inputs["domain_contract_pack"]
    _use_domain(
        inputs,
        _reissue_domain(
            domain,
            effect_rules=(
                replace(domain.effect_rules[0], evidence_owner="planner_llm"),
            ),
        ),
    )

    with pytest.raises(ValueError, match="evidence owner does not own AB object"):
        TaskSpecCompiler().compile(**inputs)


def test_domain_rule_effect_must_be_declared_as_owner_observable():
    inputs = _compiler_inputs()
    domain = inputs["domain_contract_pack"]
    changed_domain = _reissue_domain(
        domain,
        effect_rules=(
            replace(domain.effect_rules[0], effect_id="unobservable_success"),
        ),
    )
    _use_domain(inputs, changed_domain)
    inputs["task_spec"] = replace(
        inputs["task_spec"],
        requested_effects=(
            replace(
                inputs["task_spec"].requested_effects[0],
                effect_id="unobservable_success",
            ),
        ),
    )

    with pytest.raises(ValueError, match="effect is not an observable of AB object"):
        TaskSpecCompiler().compile(**inputs)


def test_domain_contract_pack_rejects_ambiguous_effect_rules():
    domain = _compiler_inputs()["domain_contract_pack"]

    with pytest.raises(ValueError, match="duplicate domain effect rules"):
        _reissue_domain(
            domain,
            effect_rules=(domain.effect_rules[0], domain.effect_rules[0]),
        )


def test_domain_contract_pack_rejects_rules_hidden_behind_an_old_revision():
    domain = _compiler_inputs()["domain_contract_pack"]

    with pytest.raises(ValueError, match="revision does not match content"):
        replace(
            domain,
            effect_rules=(replace(domain.effect_rules[0], failure_policy="retryable"),),
        )


@pytest.mark.parametrize("tamper", ("replacement", "nested"))
def test_task_compiler_rejects_domain_policy_tamper_after_issue(tamper):
    inputs = _compiler_inputs()
    domain = inputs["domain_contract_pack"]
    revision = domain.revision
    if tamper == "replacement":
        object.__setattr__(
            domain,
            "effect_rules",
            (replace(domain.effect_rules[0], failure_policy="retryable"),),
        )
    else:
        object.__setattr__(domain.effect_rules[0], "failure_policy", "retryable")

    assert domain.revision == revision
    with pytest.raises(ValueError, match="revision does not match content"):
        TaskSpecCompiler().compile(**inputs)


def test_task_spec_rejects_duplicate_obligation_identity():
    task = _compiler_inputs()["task_spec"]

    with pytest.raises(ValueError, match="duplicate task obligation IDs"):
        replace(
            task,
            requested_effects=(
                task.requested_effects[0],
                task.requested_effects[0],
            ),
        )


def test_compiled_task_artifact_serializes_without_machine_local_registry_path():
    compiled = TaskSpecCompiler().compile(**_compiler_inputs())

    payload = compiled.to_dict()

    assert payload["schema_version"] == "uah.compiled_task/v2"
    assert payload["compiled_task_id"] == compiled.compiled_task_id
    assert payload["task_spec"]["task_id"] == compiled.task_id
    assert payload["interaction_module"]["object_ids"] == (
        "resolve_target_reference",
        "find_object",
    )
    assert "budgets" not in payload
    assert payload["task_spec"]["budgets"] == {
        "wall_time_seconds": 90,
        "model_calls": 3,
        "tool_calls": 12,
        "retry_attempts": 0,
    }
    assert "registry_source" not in payload["interaction_module"]


def test_compiled_task_rejects_an_identity_that_does_not_match_its_content():
    compiled = TaskSpecCompiler().compile(**_compiler_inputs())

    with pytest.raises(ValueError, match="compiled task identity does not match"):
        replace(compiled, compiled_task_id="compiled-task:sha256:tampered")


def test_compiled_task_export_rejects_shadow_verified_required_effect_mutation():
    compiled = TaskSpecCompiler().compile(**_compiler_inputs())
    object.__setattr__(compiled.effect_obligations[0], "requirement", "best_effort")
    object.__setattr__(compiled, "verify_identity", lambda: None)

    with pytest.raises((TypeError, ValueError)):
        compiled.to_dict()


@pytest.mark.parametrize("mutation", ("prohibitions", "nested_rule"))
def test_compiler_rejects_shadow_verified_domain_content(mutation):
    inputs = _compiler_inputs()
    domain = inputs["domain_contract_pack"]
    if mutation == "prohibitions":
        object.__setattr__(domain, "prohibited_effects", ())
    else:
        object.__setattr__(domain.effect_rules[0], "failure_policy", "retryable")
    object.__setattr__(domain, "verify_identity", lambda: None)

    with pytest.raises((TypeError, ValueError)):
        TaskSpecCompiler().compile(**inputs)


def test_compiled_task_detaches_inputs_from_caller():
    inputs = _compiler_inputs()
    compiled = TaskSpecCompiler().compile(**inputs)
    object.__setattr__(inputs["domain_contract_pack"], "prohibited_effects", ())
    object.__setattr__(inputs["task_spec"].budgets, "tool_calls", 999)
    object.__setattr__(
        inputs["task_ingress_decision"],
        "environment_ingress_id",
        "changed-ingress",
    )

    assert compiled.prohibited_effects == ("direct_kb_write", "direct_speech")
    assert compiled.budgets.tool_calls == 12
    assert compiled.task_spec is not inputs["task_spec"]
    assert compiled.environment_ingress_id != "changed-ingress"


def test_compiler_rejects_caller_supplied_task_registry():
    inputs = _compiler_inputs()

    class NoopTaskRegistry:
        def require_start(self, **_lineage):
            return None

    with pytest.raises(TypeError, match="concrete environment task registry"):
        TaskSpecCompiler().compile(**{**inputs, "task_registry": NoopTaskRegistry()})


def test_compiler_bypasses_instance_shadowed_registry_method():
    inputs = _compiler_inputs()
    inputs["task_registry"] = EnvironmentTaskRegistry(LifecycleLedger())
    inputs["task_registry"].require_start = lambda **_lineage: None

    with pytest.raises(ValueError, match="task-start ingress is not recorded"):
        TaskSpecCompiler().compile(**inputs)


def test_compiler_rejects_subclassed_task_registry():
    inputs = _compiler_inputs()

    class NoopTaskRegistry(EnvironmentTaskRegistry):
        def require_start(self, **_lineage):
            return None

    inputs["task_registry"] = NoopTaskRegistry(LifecycleLedger())
    with pytest.raises(TypeError, match="concrete environment task registry"):
        TaskSpecCompiler().compile(**inputs)


def test_compiler_rejects_instance_shadowed_ledger_with_exported_start():
    inputs = _compiler_inputs()
    exported_events = inputs["task_registry"]._ledger.events()
    target = LifecycleLedger()
    target.events = lambda: exported_events
    target.validated_events = lambda: exported_events
    target.require_authoritative_task_start = lambda **_lineage: None
    inputs["task_registry"] = EnvironmentTaskRegistry(target)

    with pytest.raises(ValueError, match="task-start ingress is not recorded"):
        TaskSpecCompiler().compile(**inputs)


def test_task_registry_rejects_subclassed_ledger():
    class ExportingLedger(LifecycleLedger):
        def events(self):
            return ()

        def require_authoritative_task_start(self, **_lineage):
            return None

    with pytest.raises(TypeError, match="concrete lifecycle ledger"):
        EnvironmentTaskRegistry(ExportingLedger())


def test_compiler_publication_does_not_retain_registry_object_aliases():
    inputs = _compiler_inputs()
    compiled = TaskSpecCompiler().compile(**inputs)
    source_object = inputs["registry"].get("find_object")
    object.__setattr__(source_object, "owner_package", "changed_owner")

    assert compiled.interaction_module.object_for("find_object").owner_package == (
        "object_finder"
    )
    compiled.verify_identity()


def test_domain_public_export_rejects_old_revision_after_nested_mutation():
    domain = _compiler_inputs()["domain_contract_pack"]
    object.__setattr__(domain.effect_rules[0], "failure_policy", "retryable")
    object.__setattr__(domain, "verify_identity", lambda: None)

    with pytest.raises((TypeError, ValueError)):
        domain.to_dict()


def test_domain_snapshot_preserves_identity_and_detaches_nested_rules():
    domain = _compiler_inputs()["domain_contract_pack"]
    snapshot = DomainContractPack.verified_copy(domain)
    assert snapshot.to_dict() == domain.to_dict()
    assert snapshot is not domain
    assert snapshot.effect_rules[0] is not domain.effect_rules[0]
    object.__setattr__(domain.effect_rules[0], "failure_policy", "retryable")
    assert snapshot.effect_rules[0].failure_policy == "terminal"


@pytest.mark.parametrize("mutation", ("extra_field", "subclass", "nested_subclass"))
def test_compiler_rejects_domain_behavior_in_place_of_plain_data(mutation):
    inputs = _compiler_inputs()
    domain = inputs["domain_contract_pack"]
    if mutation == "extra_field":
        object.__setattr__(domain, "_pack_payload", lambda: {})
    elif mutation == "nested_subclass":
        class RuleSubclass(DomainEffectRule):
            pass

        rule = domain.effect_rules[0]
        object.__setattr__(domain, "effect_rules", (RuleSubclass(
            effect_id=rule.effect_id, object_id=rule.object_id,
            evidence_owner=rule.evidence_owner, failure_policy=rule.failure_policy,
        ),))
    else:
        class PackSubclass(DomainContractPack):
            pass

        replacement = object.__new__(PackSubclass)
        replacement.__dict__.update(domain.__dict__)
        inputs["domain_contract_pack"] = replacement
    with pytest.raises((TypeError, ValueError)):
        TaskSpecCompiler().compile(**inputs)


def test_compiler_rejects_domain_revision_not_admitted_at_task_ingress():
    inputs = _compiler_inputs()
    inputs["task_ingress_decision"] = replace(
        inputs["task_ingress_decision"],
        domain_contract_pack_revision="sha256:another-domain-pack",
    )

    with pytest.raises(ValueError, match="ingress domain contract revision"):
        TaskSpecCompiler().compile(**inputs)


def test_compiler_rejects_recompilation_from_resume_ingress():
    inputs = _compiler_inputs()
    inputs["task_ingress_decision"] = replace(
        inputs["task_ingress_decision"],
        action="resume_task",
        reason_code="matched_registered_task",
    )

    with pytest.raises(ValueError, match="requires accepted start_task ingress"):
        TaskSpecCompiler().compile(**inputs)


def test_compiler_rejects_a_matched_decision_without_recorded_start_authority():
    inputs = _compiler_inputs()
    inputs["task_registry"] = EnvironmentTaskRegistry()

    with pytest.raises(ValueError, match="not recorded in lifecycle ledger"):
        TaskSpecCompiler().compile(**inputs)


def test_raw_task_start_cannot_authorize_a_matching_compiler_decision():
    inputs = _compiler_inputs()
    decision = inputs["task_ingress_decision"]
    ledger = LifecycleLedger()
    fact = TaskStartedFact(
        environment_run_id=decision.environment_run_id,
        task_id=decision.task_id,
        trace_id=decision.trace_id,
        environment_ingress_id=decision.environment_ingress_id,
        ingress_artifact_id=decision.environment_ingress_artifact_id,
        decision_id=decision.decision_id,
        domain_contract_pack_revision=decision.domain_contract_pack_revision,
    )
    with pytest.raises(ValueError, match="authority-bound task-start command"):
        ledger.record(fact)
    assert ledger.events() == ()


def test_genuine_admitted_start_compiles_and_records_after_ledger_restart(tmp_path):
    path = tmp_path / "genuine-start.jsonl"
    inputs = _compiler_inputs(LifecycleLedger(path))
    expected = TaskSpecCompiler().compile(**inputs)
    restarted = LifecycleLedger(path)
    inputs["task_registry"] = EnvironmentTaskRegistry(restarted)

    compiled = TaskSpecCompiler().compile(**inputs)
    assert compiled == expected
    restarted.record(compiled)
    assert [event.event_type for event in LifecycleLedger(path).events()] == [
        "task_started", "task_compiled",
    ]


def test_legacy_unmarked_start_replays_but_cannot_authorize_fresh_compilation(tmp_path):
    import hashlib
    import json

    source = LifecycleLedger()
    inputs = _compiler_inputs(source)
    compiled = TaskSpecCompiler().compile(**inputs)
    historical = source.events()[0].to_dict()
    data = json.loads(historical["data_json"])
    del data["task_start_authority"]
    historical["data_json"] = json.dumps(data, sort_keys=True, separators=(",", ":"))
    del historical["event_id"]
    historical["event_id"] = "trace-event:sha256:" + hashlib.sha256(
        json.dumps(historical, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    path = tmp_path / "historical-start.jsonl"
    path.write_text(json.dumps(historical) + "\n", encoding="utf-8")
    ledger = LifecycleLedger(path)
    assert ledger.replay(compiled.trace_id).terminal_status is None
    inputs["task_registry"] = EnvironmentTaskRegistry(ledger)
    assert inputs["task_registry"].lineage_for_task(
        environment_run_id=compiled.environment_run_id, task_id=compiled.task_id,
    ) is not None
    with pytest.raises(ValueError, match="authoritative task-start provenance"):
        TaskSpecCompiler().compile(**inputs)
    with pytest.raises(ValueError, match="authoritative task-start provenance"):
        ledger.record(compiled)
    assert len(ledger.events()) == 1


@pytest.mark.parametrize("export", ("event", "replay", "mapping", "iterable"))
def test_replayed_starts_cannot_manufacture_fresh_authority(export):
    source = LifecycleLedger()
    inputs = _compiler_inputs(source)
    event = source.events()[0]
    value = {
        "event": event,
        "replay": source.replay(event.trace_id),
        "mapping": event.to_dict(),
        "iterable": iter(source.events()),
    }[export]
    target = LifecycleLedger()
    with pytest.raises(TypeError):
        target.record(value)
    assert target.events() == ()
    inputs["task_registry"] = EnvironmentTaskRegistry(target)
    with pytest.raises(ValueError, match="not recorded in lifecycle ledger"):
        TaskSpecCompiler().compile(**inputs)


@pytest.mark.parametrize("field,value", (
    ("environment_run_id", "environment-run:foreign"),
    ("environment_ingress_id", "ingress:foreign"),
    ("environment_ingress_artifact_id", "artifact:foreign"),
    ("reason_code", "different-rule"),
))
def test_matching_hash_of_foreign_decision_does_not_authorize_compilation(field, value):
    inputs = _compiler_inputs()
    inputs["task_ingress_decision"] = replace(
        inputs["task_ingress_decision"], **{field: value}
    )
    with pytest.raises(ValueError):
        TaskSpecCompiler().compile(**inputs)


def test_mutated_decision_is_rejected_before_compilation():
    inputs = _compiler_inputs()
    object.__setattr__(inputs["task_ingress_decision"], "task_id", "task:foreign")
    with pytest.raises(ValueError, match="identity does not match content"):
        TaskSpecCompiler().compile(**inputs)


def test_compiler_rejects_an_effect_that_the_task_also_prohibits():
    inputs = _compiler_inputs()
    task = inputs["task_spec"]
    inputs["task_spec"] = replace(
        task,
        prohibited_effects=task.prohibited_effects
        + (task.requested_effects[0].effect_id,),
    )

    with pytest.raises(ValueError, match="requested effects are prohibited"):
        TaskSpecCompiler().compile(**inputs)


def test_task_spec_rejects_mutable_effect_and_policy_collections():
    task = _compiler_inputs()["task_spec"]

    with pytest.raises(TypeError, match="task spec collections must be tuples"):
        replace(task, requested_effects=list(task.requested_effects))


def test_domain_contract_pack_rejects_mutable_rule_collections():
    domain = _compiler_inputs()["domain_contract_pack"]

    with pytest.raises(TypeError, match="domain contract collections must be tuples"):
        replace(domain, effect_rules=list(domain.effect_rules))


def test_compiled_task_rejects_mutable_compiled_collections():
    compiled = TaskSpecCompiler().compile(**_compiler_inputs())

    with pytest.raises(TypeError, match="compiled task collections must be tuples"):
        replace(compiled, effect_obligations=list(compiled.effect_obligations))


def test_compiler_preserves_required_and_best_effort_effect_requirements():
    inputs = _compiler_inputs()
    domain = inputs["domain_contract_pack"]
    changed_domain = _reissue_domain(
        domain,
        effect_rules=domain.effect_rules
        + (
            DomainEffectRule(
                effect_id="one terminal result event emitted",
                object_id="report_result",
                evidence_owner="dialogue_runtime",
                failure_policy="terminal",
            ),
        ),
    )
    _use_domain(inputs, changed_domain)
    inputs["task_spec"] = replace(
        inputs["task_spec"],
        requested_effects=inputs["task_spec"].requested_effects
        + (
            TaskEffectRequest(
                obligation_id="report_delivered",
                effect_id="one terminal result event emitted",
                requirement="best_effort",
            ),
        ),
    )

    compiled = TaskSpecCompiler().compile(**inputs)

    assert tuple(
        obligation.requirement for obligation in compiled.effect_obligations
    ) == ("required", "best_effort")


def test_observatory_follows_declared_edges_within_compiled_task():
    inputs = _compiler_inputs()
    task = TaskSpecCompiler().compile(**inputs)
    response = inspect_frame_object(task, "find_object")
    assert response["access"] == "inspect_only"
    assert response["compiled_task_id"] == task.compiled_task_id
    assert response["frame"]["frame_id"] == "nao_runtime"
    assert response["effect_obligations"][0]["evidence_owner"] == "object_finder"
    edge, = response["object"]["decomposes_to"]
    assert edge == {
        "relation": "decomposes_to", "object_id": "resolve_target_reference", "status": "declared"
    }
    leaf = inspect_frame_object(task, edge["object_id"])
    assert leaf["object"]["parent_object_ids"] == ["find_object"]
    assert leaf["effect_obligations"] == []
    response["object"]["decomposes_to"].clear()
    assert inspect_frame_object(task, "find_object")["object"]["decomposes_to"] == [edge]
    for unavailable in ("/planner/request", "missing_from_registry"):
        with pytest.raises(KeyError, match="object outside inspection scope"):
            inspect_frame_object(task, unavailable)
