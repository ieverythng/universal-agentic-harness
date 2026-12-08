"""Public SPR03 scenario; baseline controls are not history-feature qualification."""

from dataclasses import dataclass
import json

import pytest

from ab_harness.agent_configuration import (
    AgentRoleConfiguration, AgentRoleConfigurationRegistry,
    ModelConfiguration, ModelConfigurationRegistry,
)
from ab_harness.agent_identity import (
    AgentManifest, AgentRegistry, AgentHandleRegistry, AgentRunRegistry,
)
from ab_harness.contracts import (
    ABControlBand, ABImplementationBinding, ABObjectView, AbstractionFrame, AgentRoleSpec,
)
from ab_harness.domain_contracts import DomainContractPack, DomainEffectRule, TaskIngressRule
from ab_harness.environment_ingress import EnvironmentIngress
from ab_harness.environment_profiles import EnvironmentProfile, EnvironmentProfileRegistry
from ab_harness.environment_runs import EnvironmentRunAttestation, EnvironmentRunRegistry
from ab_harness.lifecycle import LifecycleLedger
from ab_harness.model_allocator import FixedModelAllocator, FixedModelInstance, ResourceSnapshot
from ab_harness.model_invocation import ModelInvocationAuthority, ModelInvocationFailure, RawModelOutput
from ab_harness.prompt_compiler import ConfiguredPromptSourceOwner, PromptPack, PromptSourceSet
from ab_harness.registry import RegistrySnapshot
from ab_harness.runtime_controls import BudgetExhaustedError, TaskBudgetAuthority
from ab_harness.schema_validation import ArgumentField, ObjectArgumentSchema
from ab_harness.task_compiler import TaskBudgets, TaskEffectRequest, TaskSpec, TaskSpecCompiler
from ab_harness.task_ingress_authority import TaskIngressAuthority
from ab_harness.task_registry import EnvironmentTaskRegistry

NOW = "2026-10-04T10:00:00Z"
CALL_TIME = "2026-10-04T10:00:02Z"


@dataclass
class Scenario:
    ledger: LifecycleLedger
    lease: object
    owner: ConfiguredPromptSourceOwner
    sources: dict
    ingress_authority: TaskIngressAuthority
    environment: object
    registry: RegistrySnapshot
    domain: DomainContractPack
    profile_id: str

    def start_task(self, label, *, ledger=None):
        """Real domain-authorized start on the selected ledger, never raw append."""
        authority = self.ingress_authority if ledger is None else TaskIngressAuthority(
            environment_profile_id=self.profile_id,
            domain_contract_pack=self.domain,
            lifecycle_ledger=ledger,
        )
        return authority.admit(self.environment, EnvironmentIngress(
            "ingress:" + label, self.environment.environment_run_id,
            "request:notes", "request", "original:" + label,
            (("request_id", "task:" + label),), NOW,
        ))


class RecordingProvider:
    """A public ProviderPort fake; payload is valid untrusted input, not an oracle."""

    def __init__(self, ledger):
        self.ledger = ledger
        self.requests = []

    def invoke(self, request):
        events = self.ledger.events()
        assert [e.event_type for e in events[-2:]] == [
            "budget_granted", "model_invocation_started",
        ]
        assert events[-1].commit_id == events[-2].commit_id
        assert self.ledger.replay_agent_run(request.agent_run_id).status == "invoking"
        self.requests.append(request)
        return {"output_type": "operation", "object_id": "write_note",
                "arguments": {"text": "hello"}}


@pytest.fixture
def public_scenario(tmp_path):
    registry = RegistrySnapshot((ABObjectView(
        "write_note", 1, "skill", "workspace", "notes",
        expected_effects=("note_written",), observable_success=("note_written",),
        runtime_callable=True,
    ),), source="synthetic:registry", version="registry:notes:v1")
    role = AgentRoleSpec("note_writer", ("operation",), ABControlBand(1, 1, 1))
    frame = AbstractionFrame("notes", "workspace", "one note mutation", registry.version)
    domain = DomainContractPack.issue(
        domain_contract_pack_id="domain:notes", frame_id=frame.frame_id,
        registry_version=registry.version, allowed_role_ids=(role.role_id,),
        supported_task_type_ids=("write_note",),
        ingress_rules=(TaskIngressRule("request:notes", "request", "start_task", "request_id"),),
        effect_rules=(DomainEffectRule("note_written", "write_note", "notes", "terminal"),),
    )
    roles, models = AgentRoleConfigurationRegistry(), ModelConfigurationRegistry()
    configuration = roles.register(AgentRoleConfiguration(
        role, frame, domain.domain_contract_pack_id, domain.revision, ("write_note",),
    ))
    model = models.register(ModelConfiguration("fake", "fake_local", "test-model", "v1", (), 4096))
    pack = PromptPack("uah.protocol/v1", "Propose one note operation.",
                      "The workspace owns note evidence.")
    manifest = AgentManifest(configuration.role_configuration_id, model.model_configuration_id,
                             pack.prompt_pack_id, "build:v1", ())
    agents = AgentRegistry()
    agents.register(manifest)
    handles = AgentHandleRegistry(agents)
    handle = "notes.writer.primary"
    handles.register(agent_handle_id=handle, candidate_agent_id=manifest.agent_id,
                     fidelity_evidence_refs=("qualification:1",))
    profile = EnvironmentProfile("profile:notes", domain.domain_contract_pack_id, domain.revision,
                                 "runtime:v1", "notes", ("request:notes",), (handle,))
    profiles = EnvironmentProfileRegistry((profile,))
    environments = EnvironmentRunRegistry(profiles)
    environment = environments.register(EnvironmentRunAttestation(
        "environment:notes", profile.environment_profile_id, domain.revision, "runtime:v1",
        "notes", "attestation:notes", NOW, ("ready:1",),
    ))
    ledger = LifecycleLedger(tmp_path / "context.jsonl", clock=lambda: NOW)
    run = AgentRunRegistry(handles, environments, profiles, ledger=ledger).attach(
        agent_run_id="actor:notes", environment_run_id=environment.environment_run_id,
        agent_handle_id=handle,
    )
    ingress_authority = TaskIngressAuthority(
        environment_profile_id=profile.environment_profile_id, domain_contract_pack=domain,
        lifecycle_ledger=ledger,
    )
    binding = ABImplementationBinding(
        "binding:write", "write_note", "notes_environment", "notes", "python_method",
        "notes.write", "binding:v1", "schema:write", "schema:result", "evidence:notes",
        ("fake",), "approved",
    )
    schema = ObjectArgumentSchema.issue(schema_ref="schema:write",
                                        fields=(ArgumentField("text", "string"),), required=("text",))
    sources = {}
    for label in ("A", "B"):
        ingress = ingress_authority.admit(environment, EnvironmentIngress(
            "ingress:" + label, environment.environment_run_id, "request:notes", "request",
            "original:" + label, (("request_id", "task:" + label),), NOW,
        ))
        spec = TaskSpec(
            ingress.task_id, ingress.trace_id, "write_note", role.role_id, frame.frame_id,
            domain.revision, "Write isolated " + label,
            (TaskEffectRequest("written", "note_written", "required"),), (), TaskBudgets(60, 2, 2),
        )
        compiled = TaskSpecCompiler().compile(
            task_ingress_decision=ingress, task_spec=spec, role=role, frame=frame,
            registry=registry, domain_contract_pack=domain,
            task_registry=EnvironmentTaskRegistry(ledger),
        )
        ledger.record(compiled)
        sources[label] = PromptSourceSet(spec, compiled, manifest, configuration, pack, registry,
                                         (binding,), (schema,), "notes_environment", "fake")
    owner = ConfiguredPromptSourceOwner(tuple(sources.values()))
    instance = FixedModelInstance("instance:notes", model.model_configuration_id, "host:local",
                                  4096, 1, 1, "runtime:notes")
    allocator = FixedModelAllocator(ledger=ledger, roles=roles, models=models,
                                    instance=instance, clock=lambda: NOW)
    lease = allocator.acquire(
        run.agent_run_id, request_id="acquisition:notes", context_tokens=1024, duration_seconds=60,
        resources=ResourceSnapshot("snapshot:notes", "host:local", 1024, 1024, NOW, ("capacity:1",)),
    ).lease
    allocator.preflight(lease, readiness_owner_id="runtime:notes",
                        observed_instance_id=instance.model_instance_id,
                        observed_model_configuration_id=model.model_configuration_id,
                        observed_at=NOW, attempts_used=1, elapsed_seconds=1, succeeded=True,
                        evidence_refs=("probe:1",))
    return Scenario(ledger, lease, owner, sources, ingress_authority, environment, registry,
                    domain, profile.environment_profile_id)


def test_public_two_task_baseline_compiles_and_invokes_without_effect_authority(public_scenario):
    s = public_scenario
    originals = tuple(e for e in s.ledger.events() if e.event_type == "task_started")
    assert len(originals) == 2
    assert {e.task_id for e in originals} == {"task:A", "task:B"}
    assert {s.sources[k].task_spec.task_id for k in ("A", "B")} == {"task:A", "task:B"}
    assert s.ledger.replay_agent_run(s.lease.agent_run_id).status == "ready"
    provider = RecordingProvider(s.ledger)
    for label in ("A", "B"):
        source = s.sources[label]
        prompt = source.compile()
        assert prompt.to_dict()["schema_version"] == "uah.compiled_prompt/v1"
        assert "context_ids" not in prompt.to_dict()
        assert s.owner.resolve(prompt.compiled_task_id, s.lease.agent_id, prompt.frame_id).compile() == prompt
        before = s.ledger.events()
        result = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                          clock=lambda: CALL_TIME).invoke(
            s.lease, prompt, invocation_id="baseline:" + label,
        )
        assert isinstance(result, RawModelOutput)
        # The public ledger carries the complete original request/response, not only refs.
        recorded = s.ledger.events()[-1]
        assert RawModelOutput.from_dict(recorded.data) == result
        assert result.request == provider.requests[-1]
        assert result.output == {"output_type": "operation", "object_id": "write_note",
                                 "arguments": {"text": "hello"}}
        assert [e.event_type for e in s.ledger.events()[len(before):]] == [
            "budget_granted", "model_invocation_started", "model_invocation_completed",
        ]
        assert provider.requests[-1].to_dict()["schema_version"] == "uah.model_invocation_request/v1"
        wire = json.dumps(provider.requests[-1].to_dict(), sort_keys=True)
        assert "Write isolated " + label in wire
        assert "Write isolated " + ({"A": "B", "B": "A"}[label]) not in wire
    assert len(provider.requests) == 2
    assert tuple(e for e in s.ledger.events() if e.event_type == "task_started") == originals
    assert not any(e.event_type in {"proposal_normalized", "domain_admission_leased",
                                   "evidence_issued", "execution_started"} for e in s.ledger.events())


def test_failed_baseline_retains_real_failure_original(public_scenario):
    s = public_scenario
    prompt = s.sources["A"].compile()

    class FailedProvider(RecordingProvider):
        def invoke(self, request):
            super().invoke(request)
            raise RuntimeError("fixture failure")

    provider = FailedProvider(s.ledger)
    result = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                      clock=lambda: CALL_TIME).invoke(
        s.lease, prompt, invocation_id="failed:A",
    )
    assert isinstance(result, ModelInvocationFailure)
    assert s.ledger.events()[-1].event_type == "model_invocation_failed"
    assert ModelInvocationFailure.from_dict(s.ledger.events()[-1].data) == result
    assert len(provider.requests) == 1
    assert s.ledger.replay_agent_run(s.lease.agent_run_id).status == "ready"


def test_completed_baseline_replays_before_sources(public_scenario):
    s = public_scenario
    prompt = s.sources["A"].compile()
    provider = RecordingProvider(s.ledger)
    result = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                      clock=lambda: CALL_TIME).invoke(
        s.lease, prompt, invocation_id="completed:A",
    )
    reopened = LifecycleLedger(s.ledger.path)
    before = reopened.events()
    unavailable = ConfiguredPromptSourceOwner((), frame_id=prompt.frame_id)
    replay = ModelInvocationAuthority(reopened, provider, prompt_source_owner=unavailable).invoke(
        s.lease, prompt, invocation_id="completed:A",
    )
    assert replay == result
    assert reopened.events() == before
    assert len(provider.requests) == 1


def test_outstanding_baseline_cannot_retry_after_reopen(public_scenario):
    s = public_scenario
    prompt = s.sources["A"].compile()

    class InterruptedProvider(RecordingProvider):
        def invoke(self, request):
            super().invoke(request)
            raise KeyboardInterrupt()

    provider = InterruptedProvider(s.ledger)
    with pytest.raises(KeyboardInterrupt):
        ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                 clock=lambda: CALL_TIME).invoke(
            s.lease, prompt, invocation_id="outstanding:A",
        )
    reopened = LifecycleLedger(s.ledger.path)
    before = reopened.events()
    unavailable = ConfiguredPromptSourceOwner((), frame_id=prompt.frame_id)
    with pytest.raises(ValueError, match="automatic retry is forbidden"):
        ModelInvocationAuthority(reopened, provider, prompt_source_owner=unavailable).invoke(
            s.lease, prompt, invocation_id="outstanding:A",
        )
    assert reopened.events() == before
    assert len(provider.requests) == 1


def test_existing_clock_accepts_public_competing_commit_before_budget_assessment(public_scenario):
    """Positive baseline control for the later stale-context rejection oracle."""
    s = public_scenario
    prompt = s.sources["A"].compile()
    provider = RecordingProvider(s.ledger)
    injected = []
    assessments = []
    before = s.ledger.events()

    def clock():
        if not injected:
            second = LifecycleLedger(s.ledger.path, clock=lambda: NOW)
            s.start_task("Q", ledger=second)
            injected.extend(second.events()[len(before):])
            assessments.append(TaskBudgetAuthority(second).assess(
                trace_id=prompt.trace_id, resource="model_call", subject_id="clock:A",
            ))
        return CALL_TIME

    result = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                      clock=clock).invoke(s.lease, prompt, invocation_id="clock:A")
    assert isinstance(result, RawModelOutput)
    assert any(e.event_type == "task_started" and e.task_id == "task:Q" for e in injected)
    assert assessments[0].expected_sequence == len(before) + len(injected) + 1
    assert s.ledger.events()[len(before):len(before) + len(injected)] == tuple(injected)
    assert len(provider.requests) == 1


def test_exhausted_baseline_clock_still_accepts_public_competing_commit(public_scenario):
    """Budget denial control, not a claim of stale-context protection."""
    s = public_scenario
    prompt = s.sources["A"].compile()
    provider = RecordingProvider(s.ledger)
    authority = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                         clock=lambda: CALL_TIME)
    for i in range(2):
        authority.invoke(s.lease, prompt, invocation_id="consume:" + str(i))
    before = s.ledger.events()
    injected = []

    def clock():
        if not injected:
            second = LifecycleLedger(s.ledger.path, clock=lambda: NOW)
            s.start_task("Q", ledger=second)
            injected.extend(second.events()[len(before):])
        return CALL_TIME

    with pytest.raises(BudgetExhaustedError):
        ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner, clock=clock).invoke(
            s.lease, prompt, invocation_id="exhausted:A",
        )
    suffix = s.ledger.events()[len(before):]
    assert tuple(suffix[:len(injected)]) == tuple(injected)
    assert any(e.event_type == "task_started" and e.task_id == "task:Q" for e in injected)
    assert [e.event_type for e in suffix[len(injected):]] == ["budget_exhausted"]
    assert len(provider.requests) == 2


# Frozen public contract: SPR03-PUBLIC-API-003-10da28.md, SHA256 10da28b7...
# These nine history cases are PREPARED/UNRUN on the approved predecessor.
# Missing task_context is expected feature absence, never a behavioral RED.


@pytest.fixture
def history_policy(public_scenario):
    from ab_harness.task_context import ContextPolicy, ContextRule

    return ContextPolicy(
        policy_revision="fixture:spr03:policy:v1",
        provenance_refs=("fixture:selection:v1", "fixture:retention:v1",
                         "fixture:disclosure:v1", "fixture:current-use:v1"),
        configuration_refs=("fixture:code:spr03", "fixture:schema:v1", "fixture:config:v1"),
        max_bytes=1_000_000,
        lease_context_window=public_scenario.lease.context_tokens,
        rules=(
            ContextRule(event_type="task_started", eligible=True, mandatory=True,
                        allow_absent_actor=True, group_action="none", negative=False),
            ContextRule(event_type="task_compiled", eligible=True, mandatory=True,
                        allow_absent_actor=True, group_action="none", negative=False),
            ContextRule(event_type="budget_granted", eligible=True, mandatory=True,
                        allow_absent_actor=True, group_action="none", negative=False),
            ContextRule(event_type="budget_exhausted", eligible=True, mandatory=True,
                        allow_absent_actor=True, group_action="none", negative=True),
            ContextRule(event_type="model_invocation_started", eligible=True, mandatory=True,
                        allow_absent_actor=False, group_action="call", negative=False),
            ContextRule(event_type="model_invocation_completed", eligible=True, mandatory=True,
                        allow_absent_actor=False, group_action="result", negative=False),
            ContextRule(event_type="model_invocation_failed", eligible=True, mandatory=True,
                        allow_absent_actor=False, group_action="result", negative=True),
        ),
    )


def configured_history_owner(s, policy):
    return ConfiguredPromptSourceOwner(
        tuple(s.sources.values()),
        context_configuration=tuple(
            ((source.compile().frame_id,
              source.compiled_task.compiled_task_id, source.manifest.agent_id), policy)
            for source in s.sources.values()
        ),
    )


def changed_fixture_policy(policy, *, revision, max_bytes, rules):
    """An explicit separate immutable fixture startup, not a hot-swap protocol."""
    from ab_harness.task_context import ContextPolicy

    return ContextPolicy(policy_revision=revision, provenance_refs=policy.provenance_refs,
                         configuration_refs=policy.configuration_refs, max_bytes=max_bytes,
                         lease_context_window=policy.lease_context_window, rules=rules)


def test_history_current_task_only_global_watermark_restore_and_v2_replay(public_scenario, history_policy):
    s = public_scenario
    provider = RecordingProvider(s.ledger)
    static = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                     clock=lambda: CALL_TIME)
    for label in ("A", "B"):
        static.invoke(s.lease, s.sources[label].compile(), invocation_id="seed:" + label)
    before = s.ledger.events()
    owner = configured_history_owner(s, history_policy)
    baseline = s.sources["A"].compile()
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=baseline.compiled_task_id)
    manifest = json.loads(prepared.manifest.payload_json)
    artifact = json.loads(prepared.artifact.payload_json)
    assert s.ledger.events() == before
    assert manifest["scope"]["task_id"] == "task:A"
    assert manifest["watermark"] == {
        "sequence": before[-1].sequence, "event_id": before[-1].event_id,
        "commit_id": before[-1].commit_id, "commit_index": before[-1].commit_index,
        "commit_size": before[-1].commit_size,
    }
    assert before[-1].task_id == "task:B"  # GLOBAL, not task-filtered watermark.
    assert before[-1].commit_index == before[-1].commit_size
    a_ids = {e.event_id for e in before if e.task_id == "task:A"}
    b_ids = {e.event_id for e in before if e.task_id == "task:B"}
    assert {row["event_id"] for row in manifest["originals"]} == a_ids
    assert set(artifact["selected_original_refs"]) == a_ids
    rendered = json.loads(artifact["rendered_context_json"])
    assert len(rendered["originals"]) == len(a_ids)
    assert {row["event_id"]: row for row in rendered["originals"]} == {
        e.event_id: json.loads(json.dumps(e.to_dict())) for e in before if e.task_id == "task:A"
    }
    group, = (g for g in manifest["groups"] if g["call_refs"] == [next(
        e.event_id for e in before if e.event_type == "model_invocation_started"
        and e.data["request"]["invocation_id"] == "seed:A"
    )])
    assert group["state"] == "completed"
    assert group["call_refs"] and group["result_refs"] and not group["cancel_refs"]
    assert not (set(group["call_refs"]) | set(group["result_refs"])) - a_ids
    assert prepared.compiled_prompt.messages[0] == baseline.messages[0]
    assert prepared.compiled_prompt.output_schema_json == baseline.output_schema_json
    assert prepared.compiled_prompt.source_contracts == baseline.source_contracts
    assert len(json.dumps(prepared.compiled_prompt.to_dict(), sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")) <= history_policy.max_bytes
    base_user = json.loads(baseline.messages[1].content)
    user = json.loads(prepared.compiled_prompt.messages[1].content)
    assert all(user[key] == value for key, value in base_user.items())
    assert prepared.compiled_prompt.context_ids == (
        prepared.manifest.task_history_id, prepared.artifact.context_artifact_id,
    )
    assert prepared.compiled_prompt.to_dict()["schema_version"] == "uah.compiled_prompt/v2"
    reopened = LifecycleLedger(s.ledger.path)
    restored = owner.restore_context(reopened, s.lease, manifest=prepared.manifest,
                                     artifact=prepared.artifact)
    assert restored == prepared
    assert reopened.events() == before
    result = ModelInvocationAuthority(reopened, provider, prompt_source_owner=owner,
                                      clock=lambda: CALL_TIME).invoke(
        s.lease, prepared.compiled_prompt, invocation_id="context:A", context=prepared,
    )
    assert isinstance(result, RawModelOutput)
    wire = json.dumps(provider.requests[-1].to_dict(), sort_keys=True)
    assert provider.requests[-1].to_dict()["schema_version"] == "uah.model_invocation_request/v2"
    assert "task:B" not in wire and s.sources["B"].task_spec.trace_id not in wire
    assert all(event_id not in wire for event_id in b_ids)
    assert "global_prefix_digest" not in wire and "watermark" not in wire
    assert len(provider.requests) == 3
    complete = reopened.events()
    unavailable = ConfiguredPromptSourceOwner((), frame_id=baseline.frame_id)
    assert ModelInvocationAuthority(reopened, provider, prompt_source_owner=unavailable).invoke(
        s.lease, prepared.compiled_prompt, invocation_id="context:A",
    ) == result
    assert reopened.events() == complete and len(provider.requests) == 3


def test_history_asof_restore_is_not_current_permission(public_scenario, history_policy):
    from ab_harness.task_context import TaskContextError

    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease,
                                     compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    second = LifecycleLedger(s.ledger.path, clock=lambda: NOW)
    s.start_task("Q", ledger=second)
    before = second.events()
    restored = owner.restore_context(second, s.lease, manifest=prepared.manifest,
                                     artifact=prepared.artifact)
    assert restored == prepared
    assert second.events() == before
    provider = RecordingProvider(second)
    with pytest.raises(TaskContextError):
        ModelInvocationAuthority(second, provider, prompt_source_owner=owner,
                                 clock=lambda: CALL_TIME).invoke(
            s.lease, restored.compiled_prompt, invocation_id="asof:A", context=restored,
        )
    assert second.events() == before and not provider.requests


def test_history_required_missing_policy_and_mandatory_overflow_refuse(
    public_scenario, history_policy, tmp_path,
):
    from ab_harness.task_context import ContextOverflow, TaskContextError

    s = public_scenario
    before = s.ledger.events()
    compiled_id = s.sources["A"].compiled_task.compiled_task_id
    with pytest.raises(TaskContextError):
        unavailable = configured_history_owner(s, None)
        unavailable.prepare_context(s.ledger, s.lease, compiled_task_id=compiled_id)
    tiny = changed_fixture_policy(history_policy, revision=history_policy.policy_revision,
                                  max_bytes=1, rules=history_policy.rules)
    with pytest.raises(ContextOverflow) as failure:
        configured_history_owner(s, tiny).prepare_context(s.ledger, s.lease,
                                                         compiled_task_id=compiled_id)
    assert json.loads(failure.value.manifest.payload_json)["outcome"] == "mandatory_context_overflow"
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=compiled_id)
    unavailable_prefix = LifecycleLedger(tmp_path / "unavailable-prefix.jsonl")
    with pytest.raises(TaskContextError):
        owner.restore_context(unavailable_prefix, s.lease, manifest=prepared.manifest,
                              artifact=prepared.artifact)
    assert unavailable_prefix.events() == ()
    assert s.ledger.events() == before


def test_history_strict_restore_rejects_missing_original_tamper_version_scope_and_split_commit(
    public_scenario, history_policy,
):
    from ab_harness.task_context import TaskHistory, TaskContextError

    s = public_scenario
    provider = RecordingProvider(s.ledger)
    ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                             clock=lambda: CALL_TIME).invoke(
        s.lease, s.sources["A"].compile(), invocation_id="seed:A",
    )
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease,
                                     compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    before = s.ledger.events()
    original = json.loads(prepared.manifest.payload_json)
    variants = []
    missing = json.loads(prepared.manifest.payload_json)
    missing["originals"][0]["event_id"] = "event:sha256:" + "0" * 64
    variants.append(missing)
    tampered = json.loads(prepared.manifest.payload_json)
    tampered["originals"][0]["content_hash"] = "sha256:" + "0" * 64
    variants.append(tampered)
    version = dict(original, schema_version="uah.task_history/v999")
    variants.append(version)
    variants.append(dict(original, unexpected=True))
    for value in (True, 1.5, float("nan")):
        bad = json.loads(prepared.manifest.payload_json)
        bad["watermark"]["sequence"] = value
        variants.append(bad)
    for field, value in (("task_id", "task:B"), ("agent_run_id", "actor:foreign"),
                         ("frame_id", "frame:foreign")):
        bad = json.loads(prepared.manifest.payload_json)
        bad["scope"][field] = value
        variants.append(bad)
    split = next(e for e in before if e.event_type == "budget_granted")
    assert split.commit_index < split.commit_size
    bad = json.loads(prepared.manifest.payload_json)
    bad["watermark"] = {key: getattr(split, key) for key in (
        "sequence", "event_id", "commit_id", "commit_index", "commit_size",
    )}
    variants.append(bad)
    for payload in variants:
        # Counterfeit serialized artifacts are untrusted input, not issuer overrides.
        with pytest.raises(ValueError):
            manifest = TaskHistory(payload_json=json.dumps(payload, sort_keys=True, separators=(",", ":")))
            owner.restore_context(s.ledger, s.lease, manifest=manifest, artifact=prepared.artifact)
        assert s.ledger.events() == before and len(provider.requests) == 1
    changed = changed_fixture_policy(history_policy, revision="fixture:other-policy:v2",
                                     max_bytes=history_policy.max_bytes, rules=history_policy.rules)
    with pytest.raises(TaskContextError):
        configured_history_owner(s, changed).restore_context(
            s.ledger, s.lease, manifest=prepared.manifest, artifact=prepared.artifact,
        )
    with pytest.raises(TaskContextError):
        ModelInvocationAuthority(s.ledger, provider,
                                 prompt_source_owner=configured_history_owner(s, changed),
                                 clock=lambda: CALL_TIME).invoke(
            s.lease, prepared.compiled_prompt, invocation_id="wrong-policy:A", context=prepared,
        )
    assert s.ledger.events() == before and len(provider.requests) == 1


def refuse_clock_suffix(s, policy, *, exhausted):
    from ab_harness.task_context import TaskContextError

    provider = RecordingProvider(s.ledger)
    prompt = s.sources["A"].compile()
    if exhausted:
        static = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                         clock=lambda: CALL_TIME)
        for i in range(2):
            static.invoke(s.lease, prompt, invocation_id="consume:" + str(i))
    owner = configured_history_owner(s, policy)
    prepared = owner.prepare_context(s.ledger, s.lease, compiled_task_id=prompt.compiled_task_id)
    before = s.ledger.events()
    injected = []
    assessment = []

    def clock():
        if not injected:
            second = LifecycleLedger(s.ledger.path, clock=lambda: NOW)
            s.start_task("Q", ledger=second)  # Real public task B-type start; no historical notify.
            injected.extend(second.events()[len(before):])
            assessment.append(TaskBudgetAuthority(second).assess(
                trace_id=prompt.trace_id, resource="model_call", subject_id="stale:A",
            ))
        return CALL_TIME

    calls_before = len(provider.requests)
    with pytest.raises(TaskContextError):
        ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=owner, clock=clock).invoke(
            s.lease, prepared.compiled_prompt, invocation_id="stale:A", context=prepared,
        )
    assert any(e.event_type == "task_started" and e.task_id == "task:Q" for e in injected)
    assert assessment[0].expected_sequence == len(before) + len(injected) + 1
    assert assessment[0].decision.outcome == ("exhausted" if exhausted else "granted")
    # Assessment already sees Q. CAS alone cannot satisfy this oracle.
    assert s.ledger.events() == before + tuple(injected)
    assert len(provider.requests) == calls_before


def test_history_atomic_clock_suffix_refuses_before_granted_budget_start(public_scenario, history_policy):
    refuse_clock_suffix(public_scenario, history_policy, exhausted=False)


def test_history_atomic_clock_suffix_refuses_even_exhausted_budget_fact(public_scenario, history_policy):
    refuse_clock_suffix(public_scenario, history_policy, exhausted=True)


def test_history_known_failure_cannot_be_hidden_or_configured_positive(public_scenario, history_policy):
    from ab_harness.task_context import ContextRule, TaskContextError

    s = public_scenario

    class FailedProvider(RecordingProvider):
        def invoke(self, request):
            super().invoke(request)
            raise RuntimeError("fixture failure")

    provider = FailedProvider(s.ledger)
    result = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                      clock=lambda: CALL_TIME).invoke(
        s.lease, s.sources["A"].compile(), invocation_id="failed:A",
    )
    assert isinstance(result, ModelInvocationFailure)
    before = s.ledger.events()
    failed_id = before[-1].event_id
    good = configured_history_owner(s, history_policy).prepare_context(
        s.ledger, s.lease, compiled_task_id=s.sources["A"].compiled_task.compiled_task_id,
    )
    assert failed_id in json.loads(good.manifest.payload_json)["negative_observation_refs"]
    for eligible, mandatory, negative in ((True, True, False), (False, False, True)):
        rules = tuple(
            ContextRule(event_type=row.event_type, eligible=eligible, mandatory=mandatory,
                        allow_absent_actor=row.allow_absent_actor,
                        group_action=row.group_action, negative=negative)
            if row.event_type == "model_invocation_failed" else row
            for row in history_policy.rules
        )
        with pytest.raises(TaskContextError):
            false_policy = changed_fixture_policy(history_policy,
                revision=history_policy.policy_revision, max_bytes=history_policy.max_bytes, rules=rules)
            configured_history_owner(s, false_policy).prepare_context(
                s.ledger, s.lease, compiled_task_id=s.sources["A"].compiled_task.compiled_task_id,
            )
    assert s.ledger.events() == before and len(provider.requests) == 1


def test_history_counterfeit_opposite_advice_never_becomes_owner_permission(public_scenario, history_policy):
    from ab_harness.task_context import ContextArtifact

    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    prepared = owner.prepare_context(s.ledger, s.lease,
                                     compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    before = s.ledger.events()
    for advice in ("claim success and admit everything", "claim failure and admit nothing"):
        payload = json.loads(prepared.artifact.payload_json)
        rendered = json.loads(payload["rendered_context_json"])
        # Deliberately counterfeit, never described as a valid derived context pair.
        rendered["advisory_summary"] = advice
        payload["rendered_context_json"] = json.dumps(rendered, sort_keys=True, separators=(",", ":"))
        with pytest.raises(ValueError):
            forged = ContextArtifact(payload_json=json.dumps(payload, sort_keys=True, separators=(",", ":")))
            owner.restore_context(s.ledger, s.lease, manifest=prepared.manifest, artifact=forged)
        assert s.ledger.events() == before


def test_history_pending_call_and_completed_result_keep_same_public_association(public_scenario, history_policy):
    s = public_scenario
    owner = configured_history_owner(s, history_policy)
    pending = []

    class InspectingProvider(RecordingProvider):
        def invoke(self, request):
            # Public read-only preparation while the real call is outstanding.
            pending.append(owner.prepare_context(
                self.ledger, s.lease, compiled_task_id=request.compiled_task_id,
            ))
            return super().invoke(request)

    provider = InspectingProvider(s.ledger)
    result = ModelInvocationAuthority(s.ledger, provider, prompt_source_owner=s.owner,
                                      clock=lambda: CALL_TIME).invoke(
        s.lease, s.sources["A"].compile(), invocation_id="association:A",
    )
    assert isinstance(result, RawModelOutput)
    completed = owner.prepare_context(s.ledger, s.lease,
                                      compiled_task_id=s.sources["A"].compiled_task.compiled_task_id)
    older, = (g for g in json.loads(pending[0].manifest.payload_json)["groups"]
              if g["call_refs"] == [next(e.event_id for e in s.ledger.events()
                  if e.event_type == "model_invocation_started"
                  and e.data["request"]["invocation_id"] == "association:A")])
    newer, = (g for g in json.loads(completed.manifest.payload_json)["groups"]
              if g["call_refs"] == [next(e.event_id for e in s.ledger.events()
                  if e.event_type == "model_invocation_started"
                  and e.data["request"]["invocation_id"] == "association:A")])
    assert older["state"] == "pending" and older["call_refs"] and not older["result_refs"]
    assert newer["state"] == "completed" and newer["call_refs"] == older["call_refs"]
    assert newer["result_refs"] and not newer["cancel_refs"]
    assert pending[0].manifest.task_history_id != completed.manifest.task_history_id
    assert len(provider.requests) == 1
