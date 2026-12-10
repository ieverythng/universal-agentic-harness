"""Owner-local, deterministic task history selection; never an original authority."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields, replace
import hashlib
import json

from ab_harness.model_allocator import ModelLease
from ab_harness.prompt_compiler import CompiledPrompt, PromptMessage, PromptSourceSet


class TaskContextError(ValueError):
    """Pinned history cannot be used under this owner's exact configuration."""


class ContextOverflow(TaskContextError):
    def __init__(self, manifest: TaskHistory):
        super().__init__("mandatory_context_overflow")
        self.manifest = manifest


def _json(value: object) -> str:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (ValueError, TypeError) as exc:
        raise TaskContextError("context requires finite JSON") from exc


def _hash(value: object) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _text(value: object) -> None:
    if type(value) is not str or not value.strip():
        raise TaskContextError("context references must be nonempty strings")


def _keys(value: object, names: set[str]) -> None:
    if type(value) is not dict or set(value) != names:
        raise TaskContextError("context schema fields do not match")


@dataclass(frozen=True)
class ContextRule:
    event_type: str
    eligible: bool
    mandatory: bool
    allow_absent_actor: bool
    group_action: str
    negative: bool

    def __post_init__(self) -> None:
        _text(self.event_type)
        if any(type(getattr(self, name)) is not bool for name in
               ("eligible", "mandatory", "allow_absent_actor", "negative")):
            raise TaskContextError("context rule flags must be booleans")
        if type(self.group_action) is not str or self.group_action not in {"none", "call", "result", "cancel"}:
            raise TaskContextError("unsupported causal group action")
        if self.mandatory and not self.eligible:
            raise TaskContextError("mandatory original cannot be ineligible")


@dataclass(frozen=True)
class ContextPolicy:
    policy_revision: str
    provenance_refs: tuple[str, ...]
    configuration_refs: tuple[str, ...]
    max_bytes: int
    lease_context_window: int
    rules: tuple[ContextRule, ...]

    def __post_init__(self) -> None:
        _text(self.policy_revision)
        for name in ("provenance_refs", "configuration_refs"):
            refs = getattr(self, name)
            if type(refs) is not tuple or not refs:
                raise TaskContextError("explicit context policy/configuration references required")
            for ref in refs:
                _text(ref)
        for number in (self.max_bytes, self.lease_context_window):
            if type(number) is not int or number <= 0:
                raise TaskContextError("context capacity requires positive exact integers")
        if type(self.rules) is not tuple or not self.rules:
            raise TaskContextError("explicit original classification required")
        rules = tuple(_copy_rule(rule) for rule in self.rules)
        if len({rule.event_type for rule in rules}) != len(rules):
            raise TaskContextError("duplicate context rule")
        object.__setattr__(self, "rules", rules)


def _copy_rule(rule: object) -> ContextRule:
    if type(rule) is not ContextRule:
        raise TaskContextError("concrete context rule required")
    values = object.__getattribute__(rule, "__dict__")
    _keys(values, {item.name for item in fields(ContextRule)})
    return ContextRule(**values)


def _policy_json(policy: object) -> str:
    if type(policy) is not ContextPolicy:
        raise TaskContextError("concrete trusted context policy required")
    values = object.__getattribute__(policy, "__dict__")
    _keys(values, {item.name for item in fields(ContextPolicy)})
    return _json(asdict(ContextPolicy(**values)))


def _policy_from_json(payload: str) -> ContextPolicy:
    data = json.loads(payload)
    _keys(data, {item.name for item in fields(ContextPolicy)})
    if type(data["rules"]) is not list:
        raise TaskContextError("serialized context rules must be a JSON array")
    for rule in data["rules"]:
        _keys(rule, {item.name for item in fields(ContextRule)})
    data["rules"] = tuple(ContextRule(**rule) for rule in data["rules"])
    for name in ("provenance_refs", "configuration_refs"):
        refs = data[name]
        if type(refs) is not list:
            raise TaskContextError("serialized context references must be a JSON array")
        for ref in refs:
            _text(ref)
        data[name] = tuple(refs)
    return ContextPolicy(**data)


_HISTORY_KEYS = {"schema_version", "scope", "lease", "baseline_prompt_id",
                 "baseline_source_digest", "baseline_source_references", "policy",
                 "watermark", "global_prefix_digest", "originals", "groups",
                 "negative_observation_refs", "outcome"}
_SCOPE_KEYS = {"environment_run_id", "task_id", "trace_id", "agent_id", "agent_run_id",
               "frame_id", "role_id", "compiled_task_id"}
_ARTIFACT_KEYS = {"schema_version", "task_history_id", "rendered_context_json",
                  "selected_original_refs"}


def _payload(payload: str, names: set[str], schema: str) -> dict:
    if type(payload) is not str:
        raise TaskContextError("context payload must be immutable JSON text")
    try:
        value = json.loads(payload)
    except (ValueError, TypeError) as exc:
        raise TaskContextError("invalid context JSON") from exc
    _keys(value, names)
    if value["schema_version"] != schema or _json(value) != payload:
        raise TaskContextError("unsupported or noncanonical context schema")
    return value


def _references(value: object) -> list[str]:
    if type(value) is not list:
        raise TaskContextError("context reference inventory must be a JSON array")
    for ref in value:
        _text(ref)
    if len(value) != len(set(value)):
        raise TaskContextError("duplicate context reference")
    return value


def _groups(value: object, original_ids: set[str]) -> None:
    if type(value) is not list:
        raise TaskContextError("context groups must be a JSON array")
    known = set()
    for group in value:
        _keys(group, {"group_id", "call_refs", "result_refs", "cancel_refs", "state", "negative_observation_refs"})
        _text(group["group_id"])
        if group["group_id"] in known:
            raise TaskContextError("duplicate causal group")
        known.add(group["group_id"])
        for key in ("call_refs", "result_refs", "cancel_refs", "negative_observation_refs"):
            if not set(_references(group[key])).issubset(original_ids):
                raise TaskContextError("causal group references unavailable originals")
        state = "cancelled" if group["cancel_refs"] else "completed" if group["result_refs"] else "pending"
        if not group["call_refs"] or group["state"] != state:
            raise TaskContextError("causal group state contradicts original references")


@dataclass(frozen=True)
class TaskHistory:
    payload_json: str
    task_history_id: str = field(init=False)

    def __post_init__(self) -> None:
        data = _payload(self.payload_json, _HISTORY_KEYS, "uah.task_history/v1")
        _keys(data["scope"], _SCOPE_KEYS)
        for value in data["scope"].values():
            _text(value)
        watermark = data["watermark"]
        _keys(watermark, {"sequence", "event_id", "commit_id", "commit_index", "commit_size"})
        for key in ("sequence", "commit_index", "commit_size"):
            if type(watermark[key]) is not int or watermark[key] < 1:
                raise TaskContextError("watermark requires exact positive integers")
        if watermark["commit_index"] != watermark["commit_size"]:
            raise TaskContextError("watermark splits a commit")
        for key in ("event_id", "commit_id"):
            _text(watermark[key])
        if watermark["commit_size"] > watermark["sequence"]:
            raise TaskContextError("watermark commit exceeds global prefix")
        for key in ("baseline_prompt_id", "baseline_source_digest", "global_prefix_digest"):
            _text(data[key])
        _references(data["baseline_source_references"])
        _policy_from_json(_json(data["policy"]))
        _keys(data["lease"], {item.name for item in fields(ModelLease)} | {"schema_version"})
        lease = ModelLease.from_dict(data["lease"])
        if (lease.agent_id != data["scope"]["agent_id"]
                or lease.agent_run_id != data["scope"]["agent_run_id"]
                or lease.environment_run_id != data["scope"]["environment_run_id"]):
            raise TaskContextError("manifest lease and consumer scope differ")
        if type(data["originals"]) is not list:
            raise TaskContextError("original inventory must be a JSON array")
        original_ids = set()
        for original in data["originals"]:
            _keys(original, {"event_id", "content_hash", "causal_event_ids", "group_id", "disposition", "reason"})
            for key in ("event_id", "content_hash", "reason"):
                _text(original[key])
            if original["event_id"] in original_ids:
                raise TaskContextError("duplicate original")
            original_ids.add(original["event_id"])
            _references(original["causal_event_ids"])
            if original["group_id"] is not None:
                _text(original["group_id"])
            if original["disposition"] not in {"selected", "omitted", "unavailable"}:
                raise TaskContextError("unsupported original disposition")
        _groups(data["groups"], original_ids)
        if not set(_references(data["negative_observation_refs"])).issubset(original_ids):
            raise TaskContextError("negative observation lacks original")
        if data["outcome"] not in {"ready", "mandatory_context_overflow", "blocked"}:
            raise TaskContextError("unsupported context outcome")
        object.__setattr__(self, "task_history_id", "task-history:sha256:" + _hash(data))


@dataclass(frozen=True)
class ContextArtifact:
    payload_json: str
    context_artifact_id: str = field(init=False)

    def __post_init__(self) -> None:
        data = _payload(self.payload_json, _ARTIFACT_KEYS, "uah.context_artifact/v1")
        _text(data["task_history_id"])
        if type(data["rendered_context_json"]) is not str:
            raise TaskContextError("invalid derived context rendering")
        try:
            rendered = json.loads(data["rendered_context_json"])
        except json.JSONDecodeError as exc:
            raise TaskContextError("invalid derived context rendering") from exc
        _keys(rendered, {"schema_version", "originals", "groups", "negative_observation_refs"})
        if rendered["schema_version"] != "uah.task_context/v1" or _json(rendered) != data["rendered_context_json"]:
            raise TaskContextError("invalid derived context rendering")
        from ab_harness.lifecycle import TraceEvent

        if type(rendered["originals"]) is not list:
            raise TaskContextError("derived originals must be an array")
        originals = tuple(TraceEvent.from_dict(event) for event in rendered["originals"])
        refs = _references(data["selected_original_refs"])
        if refs != [event.event_id for event in originals]:
            raise TaskContextError("derived original inventory differs from selected references")
        _groups(rendered["groups"], set(refs))
        if not set(_references(rendered["negative_observation_refs"])).issubset(refs):
            raise TaskContextError("derived negative lacks selected original")
        object.__setattr__(self, "context_artifact_id", "context-artifact:sha256:" + _hash(data))


def _copy_artifact(value: object, cls: type, identity: str):
    if type(value) is not cls:
        raise TaskContextError("concrete context artifact required")
    stored = object.__getattribute__(value, "__dict__")
    _keys(stored, {"payload_json", identity})
    copy = cls(stored["payload_json"])
    if getattr(copy, identity) != stored[identity]:
        raise TaskContextError("context artifact identity changed")
    return copy


@dataclass(frozen=True)
class PreparedContext:
    manifest: TaskHistory
    artifact: ContextArtifact
    compiled_prompt: CompiledPrompt

    def __post_init__(self) -> None:
        manifest = _copy_artifact(self.manifest, TaskHistory, "task_history_id")
        artifact = _copy_artifact(self.artifact, ContextArtifact, "context_artifact_id")
        prompt = CompiledPrompt.validated_snapshot(self.compiled_prompt)
        if (json.loads(artifact.payload_json)["task_history_id"] != manifest.task_history_id
                or prompt.context_ids != (manifest.task_history_id, artifact.context_artifact_id)):
            raise TaskContextError("incoherent prepared context")
        history = json.loads(manifest.payload_json)
        derived = json.loads(artifact.payload_json)
        rendered = json.loads(derived["rendered_context_json"])
        selected = [row for row in history["originals"] if row["disposition"] == "selected"]
        if (any(getattr(prompt, name) != history["scope"][name]
                for name in _SCOPE_KEYS - {"agent_run_id"})
                or derived["selected_original_refs"] != [row["event_id"] for row in selected]
                or rendered["groups"] != history["groups"]
                or rendered["negative_observation_refs"] != history["negative_observation_refs"]
                or any(_hash(original) != row["content_hash"]
                       for original, row in zip(rendered["originals"], selected))
                or json.loads(prompt.messages[-1].content).get("derived_task_context") != rendered):
            raise TaskContextError("incoherent prepared context content")
        object.__setattr__(self, "manifest", manifest)
        object.__setattr__(self, "artifact", artifact)
        object.__setattr__(self, "compiled_prompt", prompt)


def _copy_prepared(value: object) -> PreparedContext:
    if type(value) is not PreparedContext:
        raise TaskContextError("concrete prepared context required")
    stored = object.__getattribute__(value, "__dict__")
    _keys(stored, {"manifest", "artifact", "compiled_prompt"})
    return PreparedContext(**stored)


def _verified_prefix(events: tuple) -> tuple:
    from ab_harness.lifecycle import TraceEvent, _reduce_events

    if type(events) is not tuple or not events:
        raise TaskContextError("complete global prefix required")
    copied = []
    for event in events:
        if type(event) is not TraceEvent:
            raise TaskContextError("concrete original event required")
        copied.append(TraceEvent(**{item.name: object.__getattribute__(event, item.name)
                                   for item in fields(TraceEvent)}))
    result = tuple(copied)
    _reduce_events(result)
    return result


_INTRINSIC_GROUP_ACTIONS = {
    "domain_admission_leased": "call",
    "execution_completed": "result",
    "execution_failed": "result",
    "execution_cancelled": "cancel",
    "model_invocation_started": "call",
    "model_invocation_completed": "result",
    "model_invocation_failed": "result",
}
_INTRINSIC_NEGATIVES = {
    "proposal_rejected", "semantic_admission_rejected", "domain_admission_rejected",
    "execution_failed", "execution_cancelled", "evidence_rejected", "budget_exhausted",
    "retry_not_retryable", "retry_exhausted",
    "effect_obligation_failed", "terminal_task_rejected", "terminal_task_accepted_with_deficit",
    "model_invocation_failed",
}


def _causal_group_id(event) -> str:
    if event.event_type in {"model_invocation_started", "model_invocation_completed", "model_invocation_failed"}:
        from ab_harness.model_invocation import ModelInvocationRequest

        request = ModelInvocationRequest.from_dict(event.data["request"])
        family, owner, source = "model-invocation", request.agent_run_id, request.invocation_id
    elif event.event_type in {"domain_admission_leased", "execution_completed", "execution_failed", "execution_cancelled"}:
        family, owner, source = "domain-operation", event.data["execution_lease_id"], event.operation_id
    else:
        raise TaskContextError("fact has no typed causal group family")
    _text(owner)
    _text(source)
    return "context-causal-group:sha256:" + _hash({
        "schema_version": "uah.context_causal_group/v1",
        "environment_run_id": event.environment_run_id, "task_id": event.task_id,
        "trace_id": event.trace_id, "family": family,
        "owner_instance": owner, "source_id": source,
    })


def _require_intrinsic_classification(event, rule: ContextRule) -> bool:
    action = _INTRINSIC_GROUP_ACTIONS.get(event.event_type, "none")
    negative = (event.event_type in _INTRINSIC_NEGATIVES
                or (event.event_type in {"execution_completed", "evidence_issued"}
                    and event.data.get("succeeded") is False))
    if event.event_type == "task_timeout_recorded":
        outcome = event.data.get("outcome")
        if outcome not in {"within_budget", "timed_out"}:
            raise TaskContextError("unsupported original timeout outcome")
        negative = outcome == "timed_out"
    mandatory = negative or action != "none" or event.event_type in {"execution_started", "effect_obligation_pending", "task_suspended"}
    if (rule.group_action != action or (negative and not rule.negative)
            or (mandatory and (not rule.mandatory or not rule.eligible))):
        raise TaskContextError("context classification contradicts intrinsic owner facts")
    return negative


def _build(owner, events: tuple, lease: ModelLease, compiled_task_id: str) -> PreparedContext:
    from ab_harness.agent_lifecycle import replay_agent_runs

    events = _verified_prefix(events)  # GLOBAL validation always precedes filtering.
    if type(lease) is not ModelLease:
        raise TaskContextError("concrete lease required")
    stored = {item.name: object.__getattribute__(lease, item.name) for item in fields(ModelLease)}
    identity = stored.pop("model_lease_id")
    lease = ModelLease(**stored)
    if lease.model_lease_id != identity:
        raise TaskContextError("lease identity changed")
    source = owner.resolve(compiled_task_id, lease.agent_id, owner.frame_id)
    source = PromptSourceSet.validated_snapshot(source)
    policy_text = owner._context_configuration.get(source.key)
    if policy_text is None:
        raise TaskContextError("required trusted context configuration unavailable")
    policy = _policy_from_json(policy_text)
    if policy.lease_context_window != lease.context_tokens:
        raise TaskContextError("context policy does not bind leased window")
    baseline = source.compile()
    actor = next((actor for actor in replay_agent_runs(events)
                  if actor.run.agent_run_id == lease.agent_run_id), None)
    if (actor is None or actor.model_lease != lease or actor.status not in {"ready", "invoking"}
            or actor.manifest != source.manifest
            or actor.run.environment_run_id != baseline.environment_run_id
            or lease.environment_run_id != baseline.environment_run_id
            or actor.profile.domain_contract_pack_revision != baseline.domain_contract_pack_revision):
        raise TaskContextError("context consumer does not hold the exact active lease")
    task_events = tuple(event for event in events if event.environment_run_id == baseline.environment_run_id
                        and event.task_id == baseline.task_id and event.trace_id == baseline.trace_id)
    compiled = next((event for event in task_events if event.event_type == "task_compiled"
                     and event.data.get("compiled_task_id") == compiled_task_id), None)
    if compiled is None:
        raise TaskContextError("context requires its recorded compiled task")
    rules = {rule.event_type: rule for rule in policy.rules}
    rows, selected, groups, negative = [], [], {}, []
    mandatory_ids = set()
    for event in task_events:
        rule = rules.get(event.event_type)
        if rule is None:
            raise TaskContextError("original classification unavailable: " + event.event_type)
        is_negative = _require_intrinsic_classification(event, rule)
        permitted = rule.eligible and (event.agent_run_id == lease.agent_run_id
                                      or (event.agent_run_id is None and rule.allow_absent_actor))
        if rule.mandatory and not permitted:
            raise TaskContextError("mandatory original is unavailable to this actor")
        group_id = None
        if rule.group_action != "none":
            group_id = _causal_group_id(event)
            group = groups.setdefault(group_id, {"group_id": group_id, "call_refs": [], "result_refs": [],
                                                "cancel_refs": [], "state": "pending", "negative_observation_refs": []})
            group[{"call": "call_refs", "result": "result_refs", "cancel": "cancel_refs"}[rule.group_action]].append(event.event_id)
            if rule.group_action == "result":
                group["state"] = "completed"
            elif rule.group_action == "cancel":
                group["state"] = "cancelled"
            if is_negative:
                group["negative_observation_refs"].append(event.event_id)
        if is_negative and permitted:
            negative.append(event.event_id)
        if rule.mandatory:
            mandatory_ids.add(event.event_id)
        rows.append({"event_id": event.event_id, "content_hash": _hash(event.to_dict()),
                     "causal_event_ids": [event.parent_event_id] if event.parent_event_id else [],
                     "group_id": group_id, "disposition": "selected" if permitted else "omitted",
                     "reason": "eligible" if permitted else "not_eligible"})
        if permitted:
            selected.append(event)
    # A causal group is indivisible. Missing/forbidden members refuse rather than guessing.
    for group in groups.values():
        if not group["call_refs"]:
            raise TaskContextError("result/cancellation without retained call")
        members = set(group["call_refs"] + group["result_refs"] + group["cancel_refs"])
        if not members.issubset({event.event_id for event in selected}):
            raise TaskContextError("causal group cannot be partially disclosed")
        mandatory_ids.update(members)
    tail = events[-1]
    manifest_data = {"schema_version": "uah.task_history/v1",
                     "scope": {name: getattr(baseline, name) for name in _SCOPE_KEYS - {"agent_run_id"}},
                     "lease": lease.to_dict(), "baseline_prompt_id": baseline.compiled_prompt_id,
                     "baseline_source_digest": source._source_digest,
                     "baseline_source_references": source.references(baseline), "policy": json.loads(policy_text),
                     "watermark": {name: getattr(tail, name) for name in
                                   ("sequence", "event_id", "commit_id", "commit_index", "commit_size")},
                     "global_prefix_digest": _hash([event.to_dict() for event in events]),
                     "originals": rows, "groups": list(groups.values()),
                     "negative_observation_refs": negative, "outcome": "ready"}
    manifest_data["scope"]["agent_run_id"] = lease.agent_run_id

    def render() -> PreparedContext:
        manifest = TaskHistory(_json(manifest_data))
        rendered = _json({"schema_version": "uah.task_context/v1", "originals": [event.to_dict() for event in selected],
                          "groups": list(groups.values()), "negative_observation_refs": negative})
        artifact = ContextArtifact(_json({"schema_version": "uah.context_artifact/v1",
                                         "task_history_id": manifest.task_history_id,
                                         "rendered_context_json": rendered,
                                         "selected_original_refs": [event.event_id for event in selected]}))
        messages = list(baseline.messages)
        task_message = json.loads(messages[-1].content)
        task_message["derived_task_context"] = json.loads(rendered)
        messages[-1] = PromptMessage("user", _json(task_message))
        prompt = replace(baseline, messages=tuple(messages),
                         context_ids=(manifest.task_history_id, artifact.context_artifact_id))
        return PreparedContext(manifest, artifact, prompt)

    prepared = render()
    while len(_json(prepared.compiled_prompt.to_dict()).encode("utf-8")) > policy.max_bytes:
        optional = next((event for event in reversed(selected)
                         if event.event_id not in mandatory_ids and event.event_id not in negative), None)
        if optional is None:
            manifest_data["outcome"] = "mandatory_context_overflow"
            raise ContextOverflow(TaskHistory(_json(manifest_data)))
        selected.remove(optional)
        row = next(row for row in rows if row["event_id"] == optional.event_id)
        row.update(disposition="omitted", reason="capacity")
        prepared = render()
    return prepared


def _verify_use(owner, events: tuple, lease: ModelLease, context: object) -> PreparedContext:
    prepared = _copy_prepared(context)
    data = json.loads(prepared.manifest.payload_json)
    rebuilt = _build(owner, events, lease, data["scope"]["compiled_task_id"])
    if rebuilt != prepared:
        raise TaskContextError("prepared context is stale or does not match pinned originals/policy")
    return rebuilt
