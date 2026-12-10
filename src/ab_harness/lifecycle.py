"""Append-only lifecycle ledger and deterministic trace replay."""

from __future__ import annotations

from dataclasses import asdict
from dataclasses import dataclass
from dataclasses import field
from dataclasses import replace
from contextlib import AbstractContextManager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
from types import MappingProxyType
from types import TracebackType
from threading import RLock
from typing import Callable, TYPE_CHECKING

from ab_harness.acceptance import TaskAcceptanceEvaluator
from ab_harness.contracts import EffectEvidence
from ab_harness.contracts import EffectObligation
from ab_harness.contracts import TaskAcceptance

if TYPE_CHECKING:
    from ab_harness.domain_lifecycle import DomainAdmissionRejection
    from ab_harness.domain_lifecycle import ExecutionLease
    from ab_harness.environment import ExecutionReceipt
    from ab_harness.environment import EvidenceRejection
    from ab_harness.operation_edges import OperationEdge
    from ab_harness.proposal_admission import AdmittedOperation
    from ab_harness.proposal_admission import ProposalNormalizationRejection
    from ab_harness.proposal_admission import SemanticAdmissionRejection
    from ab_harness.proposal_admission import TypedProposal
    from ab_harness.runtime_controls import BudgetDecision
    from ab_harness.runtime_controls import ExecutionCancellationDecision
    from ab_harness.runtime_controls import ExecutionFailure
    from ab_harness.runtime_controls import RetryDecision
    from ab_harness.runtime_controls import TaskTimeoutDecision
    from ab_harness.task_compiler import CompiledTask
    from ab_harness.task_ingress_authority import _TaskIngressCommand
    from ab_harness.agent_lifecycle import (
        AgentRunAttached,
        AgentRunTermination,
        AgentRunReplay,
    )
    from ab_harness.model_allocator import (
        ModelAllocationDecision,
        StartupPreflight,
        ModelLeaseRelease,
    )
    from ab_harness.model_invocation import (
        _ModelInvocationStartCommand,
        ModelInvocationStarted,
        RawModelOutput,
        ModelInvocationFailure,
    )


TRACE_EVENT_SCHEMA = "uah.trace_event/v1"
SCOPED_EVENT_SCHEMA = "uah.trace_event/v2"
VERIFIED_TRACE_DIGEST_SCHEMA = "uah.verified_trace_digest/v1"
TASK_START_AUTHORITY = "uah.task_ingress_authority/v1"
COMPILED_TASK_OBLIGATIONS_SCHEMA = "uah.compiled_task_obligations/v1"


def _canonical_json(payload: object) -> str:
    try:
        return json.dumps(
            payload,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("lifecycle content must contain finite JSON values") from exc


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    payload: dict[str, object] = {}
    for key, value in pairs:
        if key in payload:
            raise ValueError("duplicate JSON object key: %s" % key)
        payload[key] = value
    return payload


def _content_id(prefix: str, payload: object) -> str:
    return "%s:sha256:%s" % (
        prefix,
        hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest(),
    )


def _artifact_id(prefix: str, artifact: object) -> str:
    return _content_id(prefix, asdict(artifact))


def _compiled_obligation_contract_id(
    compiled_task_id: str,
    effect_obligations: tuple[EffectObligation, ...],
) -> str:
    return _content_id(
        "compiled-task-obligations",
        {
            "schema_version": COMPILED_TASK_OBLIGATIONS_SCHEMA,
            "compiled_task_id": compiled_task_id,
            "effect_obligations": tuple(asdict(item) for item in effect_obligations),
        },
    )


@dataclass(frozen=True)
class TraceEvent:
    """One content-addressed fact in the global lifecycle sequence."""

    event_id: str
    sequence: int
    commit_id: str
    commit_index: int
    commit_size: int
    recorded_at: str
    event_type: str
    environment_run_id: str
    task_id: str | None
    trace_id: str | None
    operation_id: str | None
    parent_event_id: str | None
    artifact_refs: tuple[str, ...]
    data_json: str
    schema_version: str = TRACE_EVENT_SCHEMA
    event_scope: str = "task"
    agent_run_id: str | None = None

    def __post_init__(self) -> None:
        if self.schema_version not in {TRACE_EVENT_SCHEMA, SCOPED_EVENT_SCHEMA}:
            raise ValueError("unsupported trace event schema: %s" % self.schema_version)
        if any(
            type(value) is not int
            for value in (self.sequence, self.commit_index, self.commit_size)
        ):
            raise ValueError("trace event sequence fields must be integers")
        if self.schema_version == TRACE_EVENT_SCHEMA:
            if self.event_scope != "task" or self.agent_run_id is not None:
                raise ValueError("v1 events require task scope without actor identity")
            if (
                not isinstance(self.task_id, str)
                or not self.task_id.strip()
                or not isinstance(self.trace_id, str)
                or not self.trace_id.strip()
            ):
                raise ValueError("v1 events require task and trace identities")
        else:
            if not isinstance(self.agent_run_id, str) or not self.agent_run_id.strip():
                raise ValueError("v2 events require explicit actor identity")
            if self.event_scope == "agent":
                if (
                    self.task_id is not None
                    or self.trace_id is not None
                    or self.operation_id is not None
                ):
                    raise ValueError("v2 agent scope cannot carry task lineage")
            elif self.event_scope == "task":
                if (
                    not isinstance(self.task_id, str)
                    or not self.task_id.strip()
                    or not isinstance(self.trace_id, str)
                    or not self.trace_id.strip()
                ):
                    raise ValueError("v2 task scope requires task and trace identities")
            else:
                raise ValueError("unsupported lifecycle event scope")
        if self.sequence < 1:
            raise ValueError("trace event sequence must be positive")
        if not 1 <= self.commit_index <= self.commit_size:
            raise ValueError("trace event commit position is invalid")
        required = {
            "event_id": self.event_id,
            "commit_id": self.commit_id,
            "recorded_at": self.recorded_at,
            "event_type": self.event_type,
            "environment_run_id": self.environment_run_id,
            "data_json": self.data_json,
        }
        missing = tuple(name for name, value in required.items() if not value.strip())
        if missing:
            raise ValueError(
                "trace event fields must not be empty: %s" % ", ".join(missing)
            )
        if not isinstance(self.artifact_refs, tuple) or not self.artifact_refs:
            raise ValueError("trace event requires immutable artifact references")
        if any(not reference.strip() for reference in self.artifact_refs):
            raise ValueError("trace event artifact references must not be empty")
        data = json.loads(self.data_json)
        if not isinstance(data, dict) or self.data_json != _canonical_json(data):
            raise ValueError("trace event data must be a canonical JSON object")
        self.verify_identity()

    def verify_identity(self) -> None:
        if self.event_id != _content_id("trace-event", self._identity_payload()):
            raise ValueError("trace event identity does not match content")

    @property
    def data(self) -> dict[str, object]:
        self.verify_identity()
        return json.loads(self.data_json)

    def _identity_payload(self) -> dict[str, object]:
        payload = {
            "schema_version": self.schema_version,
            "sequence": self.sequence,
            "commit_id": self.commit_id,
            "commit_index": self.commit_index,
            "commit_size": self.commit_size,
            "recorded_at": self.recorded_at,
            "event_type": self.event_type,
            "environment_run_id": self.environment_run_id,
            "task_id": self.task_id,
            "trace_id": self.trace_id,
            "operation_id": self.operation_id,
            "parent_event_id": self.parent_event_id,
            "artifact_refs": self.artifact_refs,
            "data_json": self.data_json,
        }
        if self.schema_version == SCOPED_EVENT_SCHEMA:
            payload.update(event_scope=self.event_scope, agent_run_id=self.agent_run_id)
        return payload

    def to_dict(self) -> dict[str, object]:
        self.verify_identity()
        payload = self._identity_payload()
        payload["artifact_refs"] = list(self.artifact_refs)
        return {"event_id": self.event_id, **payload}

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> TraceEvent:
        expected = {
            "schema_version",
            "event_id",
            "sequence",
            "commit_id",
            "commit_index",
            "commit_size",
            "recorded_at",
            "event_type",
            "environment_run_id",
            "task_id",
            "trace_id",
            "operation_id",
            "parent_event_id",
            "artifact_refs",
            "data_json",
        }
        if payload.get("schema_version") == SCOPED_EVENT_SCHEMA:
            expected.update(("event_scope", "agent_run_id"))
        if set(payload) != expected:
            raise ValueError("invalid trace event fields")
        if any(
            type(payload[name]) is not int
            for name in ("sequence", "commit_index", "commit_size")
        ):
            raise ValueError("trace event sequence fields must be integers")
        nullable = {"operation_id", "parent_event_id"}
        if payload.get("schema_version") == SCOPED_EVENT_SCHEMA:
            nullable.update(("task_id", "trace_id"))
        if any(
            payload[name] is not None and not isinstance(payload[name], str)
            for name in nullable
        ):
            raise ValueError("trace event optional identities must be strings or null")
        string_fields = (
            expected
            - nullable
            - {
                "sequence",
                "commit_index",
                "commit_size",
                "operation_id",
                "parent_event_id",
                "artifact_refs",
            }
        )
        if any(not isinstance(payload[name], str) for name in string_fields):
            raise ValueError("trace event fields have invalid types")
        refs = payload["artifact_refs"]
        if not isinstance(refs, list) or any(
            not isinstance(item, str) for item in refs
        ):
            raise ValueError(
                "trace event artifact references must be a list of strings"
            )
        return cls(
            event_id=payload["event_id"],
            sequence=payload["sequence"],
            commit_id=payload["commit_id"],
            commit_index=payload["commit_index"],
            commit_size=payload["commit_size"],
            recorded_at=payload["recorded_at"],
            event_type=payload["event_type"],
            environment_run_id=payload["environment_run_id"],
            task_id=payload["task_id"],
            trace_id=payload["trace_id"],
            operation_id=payload["operation_id"],
            parent_event_id=payload["parent_event_id"],
            artifact_refs=tuple(refs),
            data_json=payload["data_json"],
            schema_version=payload["schema_version"],
            event_scope=payload.get("event_scope", "task"),
            agent_run_id=payload.get("agent_run_id"),
        )


@dataclass(frozen=True)
class TaskStartedFact:
    environment_run_id: str
    task_id: str
    trace_id: str
    environment_ingress_id: str
    ingress_artifact_id: str
    decision_id: str
    domain_contract_pack_revision: str


@dataclass(frozen=True)
class TaskIngressFact:
    environment_run_id: str
    task_id: str
    trace_id: str
    environment_ingress_id: str
    ingress_artifact_id: str
    decision_id: str
    domain_contract_pack_revision: str
    action: str


@dataclass(frozen=True)
class ExecutionStartedFact:
    lease: ExecutionLease


@dataclass(frozen=True)
class ExecutionDispatchFact:
    lease: ExecutionLease
    budget_decision: BudgetDecision


@dataclass(frozen=True)
class AcceptanceFact:
    compiled_task: CompiledTask
    evidence_set: tuple[EffectEvidence, ...]
    acceptance: TaskAcceptance


if TYPE_CHECKING:
    LifecycleFact = (
        _TaskIngressCommand
        | _ModelInvocationStartCommand
        | CompiledTask
        | TypedProposal
        | ProposalNormalizationRejection
        | SemanticAdmissionRejection
        | AdmittedOperation
        | DomainAdmissionRejection
        | ExecutionLease
        | ExecutionStartedFact
        | ExecutionDispatchFact
        | ExecutionReceipt
        | EvidenceRejection
        | ExecutionFailure
        | BudgetDecision
        | ExecutionCancellationDecision
        | TaskTimeoutDecision
        | RetryDecision
        | OperationEdge
        | AcceptanceFact
        | AgentRunAttached
        | AgentRunTermination
        | ModelAllocationDecision
        | StartupPreflight
        | ModelLeaseRelease
        | ModelInvocationStarted
        | RawModelOutput
        | ModelInvocationFailure
    )
else:
    LifecycleFact = object


@dataclass(frozen=True)
class LifecycleCommit:
    events: tuple[TraceEvent, ...]


class LifecycleSequenceConflict(ValueError):
    """Raised when a snapshot-bound append loses its sequence race."""


@dataclass(frozen=True)
class VerifiedTraceDigest:
    digest_id: str
    environment_run_id: str
    task_id: str
    trace_id: str
    environment_ingress_artifact_id: str
    task_ingress_decision_id: str
    first_sequence: int
    last_sequence: int
    event_ids: tuple[str, ...]
    compiled_task_id: str
    domain_contract_pack_revision: str
    role_id: str
    frame_id: str
    registry_version: str
    operation_ids: tuple[str, ...]
    proposal_ids: tuple[str, ...]
    admission_ids: tuple[str, ...]
    execution_lease_ids: tuple[str, ...]
    execution_result_ids: tuple[str, ...]
    evidence_artifact_ids: tuple[str, ...]
    native_evidence_refs: tuple[str, ...]
    satisfied_obligation_ids: tuple[str, ...]
    deficit_obligation_ids: tuple[str, ...]
    pending_obligation_ids: tuple[str, ...]
    failed_obligation_ids: tuple[str, ...]
    terminal_status: str
    failure_stage: str | None = None
    schema_version: str = VERIFIED_TRACE_DIGEST_SCHEMA

    def __post_init__(self) -> None:
        payload = asdict(self)
        payload.pop("digest_id")
        if self.schema_version != VERIFIED_TRACE_DIGEST_SCHEMA:
            raise ValueError(
                "unsupported verified trace digest schema: %s" % self.schema_version
            )
        if self.digest_id != _content_id("verified-trace-digest", payload):
            raise ValueError("verified trace digest identity does not match content")

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        for name in _DIGEST_COLLECTION_FIELDS:
            payload[name] = list(payload[name])
        return payload

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> VerifiedTraceDigest:
        if set(payload) != _DIGEST_FIELDS:
            raise ValueError("invalid verified trace digest fields")
        if payload["schema_version"] != VERIFIED_TRACE_DIGEST_SCHEMA:
            raise ValueError(
                "unsupported verified trace digest schema: %s"
                % payload["schema_version"]
            )
        if not isinstance(payload["first_sequence"], int) or not isinstance(
            payload["last_sequence"], int
        ):
            raise ValueError("verified trace digest sequences must be integers")
        collections: dict[str, tuple[str, ...]] = {}
        for name in _DIGEST_COLLECTION_FIELDS:
            value = payload[name]
            if not isinstance(value, list) or any(
                not isinstance(item, str) for item in value
            ):
                raise ValueError(
                    "verified trace digest collections must contain strings"
                )
            collections[name] = tuple(value)
        scalar_names = (
            _DIGEST_FIELDS
            - _DIGEST_COLLECTION_FIELDS
            - {
                "first_sequence",
                "last_sequence",
                "failure_stage",
            }
        )
        if any(not isinstance(payload[name], str) for name in scalar_names):
            raise ValueError("verified trace digest fields have invalid types")
        failure_stage = payload["failure_stage"]
        if failure_stage is not None and not isinstance(failure_stage, str):
            raise ValueError("verified trace digest failure stage is invalid")
        return cls(
            digest_id=payload["digest_id"],
            environment_run_id=payload["environment_run_id"],
            task_id=payload["task_id"],
            trace_id=payload["trace_id"],
            environment_ingress_artifact_id=payload["environment_ingress_artifact_id"],
            task_ingress_decision_id=payload["task_ingress_decision_id"],
            first_sequence=payload["first_sequence"],
            last_sequence=payload["last_sequence"],
            compiled_task_id=payload["compiled_task_id"],
            domain_contract_pack_revision=payload["domain_contract_pack_revision"],
            role_id=payload["role_id"],
            frame_id=payload["frame_id"],
            registry_version=payload["registry_version"],
            terminal_status=payload["terminal_status"],
            failure_stage=failure_stage,
            schema_version=payload["schema_version"],
            **collections,
        )


_DIGEST_COLLECTION_FIELDS = {
    "event_ids",
    "operation_ids",
    "proposal_ids",
    "admission_ids",
    "execution_lease_ids",
    "execution_result_ids",
    "evidence_artifact_ids",
    "native_evidence_refs",
    "satisfied_obligation_ids",
    "deficit_obligation_ids",
    "pending_obligation_ids",
    "failed_obligation_ids",
}
_DIGEST_FIELDS = {
    "digest_id",
    "environment_run_id",
    "task_id",
    "trace_id",
    "environment_ingress_artifact_id",
    "task_ingress_decision_id",
    "first_sequence",
    "last_sequence",
    "compiled_task_id",
    "domain_contract_pack_revision",
    "role_id",
    "frame_id",
    "registry_version",
    "terminal_status",
    "failure_stage",
    "schema_version",
    *_DIGEST_COLLECTION_FIELDS,
}


@dataclass(frozen=True)
class LifecycleReplay:
    events: tuple[TraceEvent, ...]
    terminal_status: str | None
    failure_stage: str | None
    verified_trace_digest: VerifiedTraceDigest | None


@dataclass
class _TraceState:
    environment_run_id: str
    task_id: str
    trace_id: str
    environment_ingress_artifact_id: str = ""
    task_ingress_decision_id: str = ""
    task_started_at: str = ""
    authoritative_task_start: bool = False
    historical_task_start: bool = False
    compiled_task_id: str | None = None
    effect_obligations: tuple[EffectObligation, ...] | None = None
    evidence_by_artifact_id: dict[str, EffectEvidence] = field(default_factory=dict)
    obligation_events_by_acceptance_id: dict[
        str, list[tuple[str, int, int, str, str, str, str, str]]
    ] = field(default_factory=dict)
    task_acceptance: TaskAcceptance | None = None
    domain_contract_pack_revision: str | None = None
    role_id: str | None = None
    frame_id: str | None = None
    registry_version: str | None = None
    terminal_status: str | None = None
    failure_stage: str | None = None
    last_event_id: str | None = None
    event_types: list[str] = field(default_factory=list)
    leased_operation_ids: set[str] = field(default_factory=set)
    started_operation_ids: set[str] = field(default_factory=set)
    terminal_operation_ids: set[str] = field(default_factory=set)
    evidence_artifact_ids: set[str] = field(default_factory=set)
    evidence_issued_operation_ids: set[str] = field(default_factory=set)
    evidence_rejected_operation_ids: set[str] = field(default_factory=set)
    proposal_by_operation: dict[str, str] = field(default_factory=dict)
    rejected_operation_ids: set[str] = field(default_factory=set)
    admission_by_operation: dict[str, str] = field(default_factory=dict)
    current_admission_operation_ids: set[str] = field(default_factory=set)
    object_by_operation: dict[str, str] = field(default_factory=dict)
    binding_by_operation: dict[str, str] = field(default_factory=dict)
    owner_by_operation: dict[str, str] = field(default_factory=dict)
    frame_by_operation: dict[str, str] = field(default_factory=dict)
    lease_by_operation: dict[str, str] = field(default_factory=dict)
    lease_owner_by_operation: dict[str, str] = field(default_factory=dict)
    result_by_operation: dict[str, str] = field(default_factory=dict)
    succeeded_by_operation: dict[str, bool] = field(default_factory=dict)
    receipt_projection_version_by_operation: dict[str, str] = field(
        default_factory=dict
    )
    receipt_by_operation: dict[str, object] = field(default_factory=dict)
    operation_edges: set[tuple[str, str, str]] = field(default_factory=set)
    budget_limits: dict[str, int] | None = None
    budget_consumed: dict[str, int] = field(default_factory=dict)
    budget_subjects: set[tuple[str, str]] = field(default_factory=set)
    tool_budget_granted_operation_ids: set[str] = field(default_factory=set)
    model_budget_granted_invocation_ids: set[str] = field(default_factory=set)
    task_timed_out: bool = False
    timeout_decision_ids: set[str] = field(default_factory=set)
    last_timeout_observed_at: datetime | None = None
    failure_by_operation: dict[str, tuple[str, str]] = field(default_factory=dict)
    retry_decided_failure_ids: set[str] = field(default_factory=set)
    retry_target_operation_ids: set[str] = field(default_factory=set)


class LifecycleLedger:
    """Append-only lifecycle authority with coordinated file-backed writers."""

    def __init__(
        self,
        path: str | Path | None = None,
        *,
        clock: Callable[[], str] | None = None,
    ) -> None:
        self.path = Path(path) if path is not None else None
        self._clock = clock or _utc_now
        self._events: list[TraceEvent] = []
        self._memory_lock = RLock()
        with self._file_lock():
            self._refresh_from_disk()

    @property
    def next_sequence(self) -> int:
        return len(self._events) + 1

    def record(
        self,
        fact: LifecycleFact,
        *,
        expected_sequence: int | None = None,
    ) -> LifecycleCommit:
        with self._file_lock():
            self._refresh_from_disk()
            if (
                expected_sequence is not None
                and expected_sequence != self.next_sequence
            ):
                raise LifecycleSequenceConflict("lifecycle ledger sequence conflict")
            from ab_harness.task_ingress_authority import _TaskIngressCommand
            from ab_harness.model_invocation import (
                ModelInvocationStarted,
                _ModelInvocationStartCommand,
            )

            if isinstance(fact, TaskStartedFact):
                raise ValueError("new starts require an authority-bound task-start command")
            if isinstance(fact, TaskIngressFact):
                raise ValueError("new task ingress requires an authority-bound command")
            if type(fact) is _TaskIngressCommand:
                admitted_fact = fact.require_fact(self, tuple(self._events))
                specs = _event_specs(admitted_fact)
                if isinstance(admitted_fact, TaskStartedFact):
                    specs[0]["data"]["task_start_authority"] = TASK_START_AUTHORITY
            elif type(fact) is _ModelInvocationStartCommand:
                specs = _event_specs(fact.require_fact(self, tuple(replace(event) for event in self._events)))
            elif isinstance(fact, ModelInvocationStarted):
                raise ValueError(
                    "new model invocation starts require an authority-bound command"
                )
            else:
                specs = _event_specs(fact)
            if not specs:
                raise ValueError("lifecycle fact produced no events")
            staged: list[TraceEvent] = []
            existing = tuple(self._events)
            recorded_at = self._clock()
            commit_id = _content_id(
                "lifecycle-commit",
                {
                    "first_sequence": len(existing) + 1,
                    "recorded_at": recorded_at,
                    "specs": specs,
                },
            )
            for commit_index, spec in enumerate(specs, start=1):
                trace_events = tuple(
                    event
                    for event in (*existing, *staged)
                    if (
                        event.event_scope == "agent"
                        and spec.get("event_scope") == "agent"
                        and event.agent_run_id == spec["agent_run_id"]
                    )
                    or (
                        event.event_scope == "task"
                        and spec.get("event_scope", "task") == "task"
                        and event.trace_id == spec["trace_id"]
                    )
                )
                parent_event_id = trace_events[-1].event_id if trace_events else None
                staged.append(
                    _new_event(
                        sequence=len(existing) + len(staged) + 1,
                        commit_id=commit_id,
                        commit_index=commit_index,
                        commit_size=len(specs),
                        recorded_at=recorded_at,
                        parent_event_id=parent_event_id,
                        **spec,
                    )
                )
            combined = (*existing, *staged)
            _reduce_events(tuple(combined), active_from_sequence=len(existing) + 1)
            self._append(staged)
            self._events.extend(staged)
            return LifecycleCommit(events=tuple(replace(event) for event in staged))

    def start_execution(self, lease: ExecutionLease) -> LifecycleCommit:
        from ab_harness.domain_lifecycle import ExecutionLease
        from ab_harness.runtime_controls import BudgetExhaustedError
        from ab_harness.runtime_controls import TaskBudgetAuthority

        ExecutionLease.verify_identity(lease)
        authority = TaskBudgetAuthority(self)
        for attempt in range(2):
            assessment = authority.assess(
                trace_id=lease.admitted_operation.trace_id,
                resource="tool_call",
                subject_id=lease.operation_id,
            )
            decision = assessment.decision
            if decision.outcome == "exhausted":
                if not assessment.already_recorded:
                    try:
                        self.record(
                            decision,
                            expected_sequence=assessment.expected_sequence,
                        )
                    except LifecycleSequenceConflict:
                        if not attempt:
                            continue
                        raise
                raise BudgetExhaustedError(
                    "tool_call budget exhausted for %s" % lease.operation_id
                )
            fact: LifecycleFact
            if assessment.already_recorded:
                fact = ExecutionStartedFact(lease)
            else:
                fact = ExecutionDispatchFact(lease, decision)
            try:
                return self.record(
                    fact,
                    expected_sequence=assessment.expected_sequence,
                )
            except LifecycleSequenceConflict:
                if not attempt:
                    continue
                raise
        raise RuntimeError("execution dispatch retry exhausted")

    def complete_execution(self, receipt: ExecutionReceipt) -> LifecycleCommit:
        return self.record(receipt)

    def fail_execution(
        self,
        lease: ExecutionLease,
        error: Exception,
    ) -> LifecycleCommit:
        failure_type = type(error).__name__
        failure_ref = _content_id(
            "execution-failure",
            {"failure_type": failure_type, "message": str(error)},
        )
        from ab_harness.runtime_controls import ExecutionFailure

        return self.record(
            ExecutionFailure.issue(
                lease=lease,
                failure_ref=failure_ref,
                failure_code=failure_type,
                failure_stage="native_execution",
                retry_disposition="terminal",
            )
        )

    def events(self) -> tuple[TraceEvent, ...]:
        with self._file_lock():
            self._refresh_from_disk()
            return tuple(replace(event) for event in self._events)

    def validated_events(self) -> tuple[TraceEvent, ...]:
        """Return an owner-validated snapshot of the complete ledger history."""

        if type(self) is not LifecycleLedger:
            raise TypeError("validated events require a concrete lifecycle ledger")

        def copy_event(event: TraceEvent) -> TraceEvent:
            payload = asdict(event)
            payload["artifact_refs"] = list(payload["artifact_refs"])
            if payload["schema_version"] == TRACE_EVENT_SCHEMA:
                payload.pop("event_scope")
                payload.pop("agent_run_id")
            return TraceEvent.from_dict(payload)

        if self.path is None:
            with self._memory_lock:
                events = tuple(copy_event(event) for event in self._events)
        else:
            lock_path = self.path.with_name(self.path.name + ".lock")
            with _LedgerFileLock(lock_path):
                events = LifecycleLedger._load_events(self)
        _reduce_events(events)
        return tuple(replace(event) for event in events)

    def require_authoritative_task_start(self, *, trace_id: str, decision_id: str) -> None:
        """Require a persisted issuer-controlled start, not legacy hash agreement."""
        events = LifecycleLedger.validated_events(self)
        LifecycleLedger.require_authoritative_task_start_in_snapshot(
            events,
            trace_id=trace_id,
            decision_id=decision_id,
        )

    @staticmethod
    def require_authoritative_task_start_in_snapshot(
        events: tuple[TraceEvent, ...],
        *,
        trace_id: str,
        decision_id: str,
    ) -> None:
        """Require an authoritative start in one owner-validated snapshot."""

        if not any(
            event.trace_id == trace_id
            and event.event_type == "task_started"
            and event.data.get("decision_id") == decision_id
            and event.data.get("task_start_authority") == TASK_START_AUTHORITY
            for event in events
        ):
            raise ValueError("fresh compilation requires authoritative task-start provenance")

    def has_operation_event(
        self,
        *,
        trace_id: str,
        operation_id: str,
        event_type: str,
    ) -> bool:
        with self._file_lock():
            self._refresh_from_disk()
            return any(
                event.trace_id == trace_id
                and event.operation_id == operation_id
                and event.event_type == event_type
                for event in self._events
            )

    def execution_lease_identity(
        self,
        *,
        trace_id: str,
        operation_id: str,
    ) -> tuple[str, str] | None:
        """Return the recorded admission and lease IDs for one operation."""

        with self._file_lock():
            self._refresh_from_disk()
            event = next(
                (
                    event
                    for event in reversed(self._events)
                    if event.trace_id == trace_id
                    and event.operation_id == operation_id
                    and event.event_type == "domain_admission_leased"
                ),
                None,
            )
            if event is None:
                return None
            admission_id = event.data.get("admission_id")
            execution_lease_id = event.data.get("execution_lease_id")
            if not isinstance(admission_id, str) or not isinstance(
                execution_lease_id, str
            ):
                raise ValueError("recorded execution lease identity is invalid")
            return admission_id, execution_lease_id

    def require_current_admission(self, admitted_operation: AdmittedOperation) -> None:
        """Require the exact full semantic artifact recorded for active use."""
        from ab_harness.proposal_admission import AdmittedOperation

        admitted_operation = AdmittedOperation.verified_copy(admitted_operation)
        with self._file_lock():
            self._refresh_from_disk()
            event = next((
                event for event in reversed(self._events)
                if event.trace_id == admitted_operation.trace_id
                and event.operation_id == admitted_operation.operation_id
                and event.event_type == "semantic_admission_accepted"
            ), None)
            if event is None or "admitted_operation" not in event.data:
                raise ValueError("active execution requires current semantic provenance")
            recorded = AdmittedOperation.from_dict(event.data["admitted_operation"])
            if AdmittedOperation.to_dict(recorded) != AdmittedOperation.to_dict(admitted_operation):
                raise ValueError("active execution requires the exact admitted operation in recorded semantic provenance")

    def replay(self, trace_id: str) -> LifecycleReplay:
        with self._file_lock():
            self._refresh_from_disk()
            events = tuple(
                event for event in self._events if event.trace_id == trace_id
            )
            if not events:
                raise KeyError(trace_id)
            states = _reduce_events(tuple(self._events))
            state = states[trace_id]
            digest = (
                _digest(events, state) if state.terminal_status is not None else None
            )
            return LifecycleReplay(
                events=tuple(replace(event) for event in events),
                terminal_status=state.terminal_status,
                failure_stage=state.failure_stage,
                verified_trace_digest=digest,
            )

    def agent_runs(self) -> tuple[AgentRunReplay, ...]:
        from ab_harness.agent_lifecycle import replay_agent_runs

        with self._file_lock():
            self._refresh_from_disk()
            return replay_agent_runs(tuple(replace(event) for event in self._events))

    def replay_agent_run(self, agent_run_id: str) -> AgentRunReplay:
        for replay in self.agent_runs():
            if replay.run.agent_run_id == agent_run_id:
                return replay
        raise KeyError(agent_run_id)

    def _file_lock(self) -> AbstractContextManager[None]:
        if self.path is None:
            return self._memory_lock
        return _LedgerFileLock(self.path.with_name(self.path.name + ".lock"))

    def _refresh_from_disk(self) -> None:
        if self.path is None:
            return
        events = self._load_events()
        _reduce_events(events)
        self._events = list(events)

    def _append(self, events: list[TraceEvent]) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as stream:
            for event in events:
                stream.write(_canonical_json(event.to_dict()) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def _load_events(self) -> tuple[TraceEvent, ...]:
        if self.path is None or not self.path.exists():
            return ()
        try:
            content = self.path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("lifecycle ledger is not valid UTF-8") from exc
        if content and not content.endswith("\n"):
            raise ValueError("lifecycle ledger has an unterminated final record")
        events: list[TraceEvent] = []
        for line_number, line in enumerate(content.splitlines(), start=1):
            if not line.strip():
                raise ValueError("invalid lifecycle event at line %d" % line_number)
            try:
                payload = json.loads(line, object_pairs_hook=_unique_json_object)
                if not isinstance(payload, dict):
                    raise ValueError("event record must be a JSON object")
                events.append(TraceEvent.from_dict(payload))
            except (json.JSONDecodeError, TypeError, ValueError) as exc:
                raise ValueError(
                    "invalid lifecycle event at line %d" % line_number
                ) from exc
        return tuple(events)


class _LedgerFileLock:
    """Cross-process advisory lock for one lifecycle ledger path."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._stream = None

    def __enter__(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._stream = self._path.open("a+b")
        if os.name == "nt":
            import msvcrt

            self._stream.seek(0, os.SEEK_END)
            if self._stream.tell() == 0:
                self._stream.write(b"\0")
                self._stream.flush()
            self._stream.seek(0)
            msvcrt.locking(self._stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(self._stream.fileno(), fcntl.LOCK_EX)
        return None

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if self._stream is None:
            return
        try:
            if os.name == "nt":
                import msvcrt

                self._stream.seek(0)
                msvcrt.locking(self._stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(self._stream.fileno(), fcntl.LOCK_UN)
        finally:
            self._stream.close()
            self._stream = None


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _new_event(
    *,
    sequence: int,
    commit_id: str,
    commit_index: int,
    commit_size: int,
    recorded_at: str,
    event_type: str,
    environment_run_id: str,
    task_id: str | None,
    trace_id: str | None,
    operation_id: str | None,
    parent_event_id: str | None,
    artifact_refs: tuple[str, ...],
    data: dict[str, object],
    event_scope: str = "task",
    agent_run_id: str | None = None,
) -> TraceEvent:
    fields = {
        "schema_version": TRACE_EVENT_SCHEMA,
        "sequence": sequence,
        "commit_id": commit_id,
        "commit_index": commit_index,
        "commit_size": commit_size,
        "recorded_at": recorded_at,
        "event_type": event_type,
        "environment_run_id": environment_run_id,
        "task_id": task_id,
        "trace_id": trace_id,
        "operation_id": operation_id,
        "parent_event_id": parent_event_id,
        "artifact_refs": artifact_refs,
        "data_json": _canonical_json(data),
    }
    if agent_run_id is not None:
        fields.update(
            schema_version=SCOPED_EVENT_SCHEMA,
            event_scope=event_scope,
            agent_run_id=agent_run_id,
        )
    return TraceEvent(
        event_id=_content_id("trace-event", fields),
        **fields,
    )


def _event_specs(fact: LifecycleFact) -> tuple[dict[str, object], ...]:
    from ab_harness.agent_lifecycle import (
        AgentRunAttached,
        attachment_spec,
        model_allocation_spec,
        startup_specs,
        release_spec,
    )
    from ab_harness.agent_lifecycle import AgentRunTermination, termination_specs
    from ab_harness.model_allocator import (
        ModelAllocationDecision,
        StartupPreflight,
        ModelLeaseRelease,
    )
    from ab_harness.domain_lifecycle import DomainAdmissionRejection
    from ab_harness.domain_lifecycle import ExecutionLease
    from ab_harness.environment import ExecutionReceipt
    from ab_harness.environment import EvidenceRejection
    from ab_harness.operation_edges import OperationEdge
    from ab_harness.proposal_admission import AdmittedOperation
    from ab_harness.proposal_admission import ProposalNormalizationRejection
    from ab_harness.proposal_admission import SemanticAdmissionRejection
    from ab_harness.proposal_admission import TypedProposal
    from ab_harness.runtime_controls import BudgetDecision
    from ab_harness.runtime_controls import ExecutionCancellationDecision
    from ab_harness.runtime_controls import ExecutionFailure
    from ab_harness.runtime_controls import RetryDecision
    from ab_harness.runtime_controls import TaskTimeoutDecision
    from ab_harness.task_compiler import CompiledTask
    from ab_harness.model_invocation import (
        ModelInvocationStarted,
        RawModelOutput,
        ModelInvocationFailure,
        invocation_spec,
    )

    if isinstance(fact, ModelInvocationStarted):
        fact.validate()
        return (*_event_specs(fact.budget_decision), invocation_spec(fact.request))
    if isinstance(fact, (RawModelOutput, ModelInvocationFailure)):
        fact.verify_identity()
        return (invocation_spec(fact),)
    if isinstance(fact, AgentRunAttached):
        return (attachment_spec(fact),)
    if isinstance(fact, AgentRunTermination):
        return termination_specs(fact)
    if isinstance(fact, ModelAllocationDecision):
        return (model_allocation_spec(fact),)
    if isinstance(fact, StartupPreflight):
        return startup_specs(fact)
    if isinstance(fact, ModelLeaseRelease):
        return (release_spec(fact),)
    if isinstance(fact, TaskStartedFact):
        return (
            _spec(
                event_type="task_started",
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                artifact_refs=(
                    fact.ingress_artifact_id,
                    fact.decision_id,
                    fact.domain_contract_pack_revision,
                ),
                data={
                    "environment_ingress_id": fact.environment_ingress_id,
                    "ingress_artifact_id": fact.ingress_artifact_id,
                    "decision_id": fact.decision_id,
                    "domain_contract_pack_revision": (
                        fact.domain_contract_pack_revision
                    ),
                },
            ),
        )
    if isinstance(fact, TaskIngressFact):
        if fact.action not in {"resume_task", "notify_task"}:
            raise ValueError("unsupported existing-task ingress action")
        return (
            _spec(
                event_type={
                    "resume_task": "task_resumed",
                    "notify_task": "task_notified",
                }[fact.action],
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                artifact_refs=(
                    fact.ingress_artifact_id,
                    fact.decision_id,
                    fact.domain_contract_pack_revision,
                ),
                data={
                    "environment_ingress_id": fact.environment_ingress_id,
                    "ingress_artifact_id": fact.ingress_artifact_id,
                    "decision_id": fact.decision_id,
                    "domain_contract_pack_revision": (
                        fact.domain_contract_pack_revision
                    ),
                },
            ),
        )
    if isinstance(fact, ExecutionDispatchFact):
        if (
            fact.budget_decision.resource != "tool_call"
            or fact.budget_decision.subject_id != fact.lease.operation_id
            or fact.budget_decision.outcome != "granted"
        ):
            raise ValueError("execution dispatch requires its granted tool-call budget")
        return (
            *_event_specs(fact.budget_decision),
            *_event_specs(ExecutionStartedFact(fact.lease)),
        )
    if isinstance(fact, CompiledTask):
        fact = CompiledTask.verified_copy(fact)
        obligation_contract_id = _compiled_obligation_contract_id(
            fact.compiled_task_id,
            fact.effect_obligations,
        )
        return (
            _spec(
                event_type="task_compiled",
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                artifact_refs=(fact.compiled_task_id, obligation_contract_id),
                data={
                    "compiled_task_id": fact.compiled_task_id,
                    "obligation_contract_schema": COMPILED_TASK_OBLIGATIONS_SCHEMA,
                    "obligation_contract_id": obligation_contract_id,
                    "effect_obligations": tuple(
                        asdict(item) for item in fact.effect_obligations
                    ),
                    "domain_contract_pack_revision": fact.domain_contract_pack_revision,
                    "role_id": fact.interaction_module.role.role_id,
                    "frame_id": fact.interaction_module.frame.frame_id,
                    "registry_version": fact.interaction_module.frame.registry_version,
                    "budgets": asdict(fact.budgets),
                },
            ),
        )
    if isinstance(fact, TypedProposal):
        fact = TypedProposal.verified_copy(fact)
        return (
            _operation_spec(
                fact,
                event_type="proposal_normalized",
                artifact_refs=(
                    fact.proposal_id,
                    fact.compiled_task_id,
                    fact.raw_output_artifact_id,
                ),
                data={
                    "proposal_id": fact.proposal_id,
                    "compiled_task_id": fact.compiled_task_id,
                    "object_id": fact.object_id,
                },
            ),
        )
    if isinstance(fact, ProposalNormalizationRejection):
        fact.verify_identity()
        artifact_refs = (fact.rejection_id, fact.compiled_task_id)
        if fact.raw_output_artifact_id is not None:
            artifact_refs = (*artifact_refs, fact.raw_output_artifact_id)
        return (
            _spec(
                event_type="proposal_rejected",
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                operation_id=fact.operation_id,
                artifact_refs=artifact_refs,
                data=fact.to_dict(),
            ),
        )
    if isinstance(fact, SemanticAdmissionRejection):
        fact.verify_identity()
        return (
            _operation_spec(
                fact.proposal,
                event_type="semantic_admission_rejected",
                artifact_refs=(
                    fact.rejection_id,
                    fact.proposal.proposal_id,
                    fact.compiled_task_id,
                ),
                data={
                    "rejection_id": fact.rejection_id,
                    "proposal_id": fact.proposal.proposal_id,
                    "compiled_task_id": fact.compiled_task_id,
                    "reason_codes": fact.reason_codes,
                },
            ),
        )
    if isinstance(fact, AdmittedOperation):
        fact = AdmittedOperation.verified_copy(fact)
        return (
            _operation_spec(
                fact.proposal,
                event_type="semantic_admission_accepted",
                artifact_refs=(fact.admission_id, fact.proposal_id),
                data={
                    "admission_id": fact.admission_id,
                    "schema_version": fact.schema_version,
                    "object_snapshot": asdict(fact.object_snapshot),
                    "admitted_operation": fact.to_dict(),
                    "proposal_id": fact.proposal_id,
                    "object_id": fact.object_id,
                    "binding_id": fact.binding_id,
                    "binding_owner": fact.binding_owner,
                    "input_schema_id": fact.input_schema_id,
                    "ab_level": fact.ab_level,
                    "frame_id": fact.frame_id,
                },
            ),
        )
    if isinstance(fact, DomainAdmissionRejection):
        DomainAdmissionRejection.verify_identity(fact)
        admitted = fact.admitted_operation
        return (
            _operation_spec(
                admitted.proposal,
                event_type="domain_admission_rejected",
                artifact_refs=(
                    fact.rejection_id,
                    admitted.admission_id,
                    fact.environment_attestation_id,
                ),
                data={
                    "rejection_id": fact.rejection_id,
                    "admission_id": admitted.admission_id,
                    "environment_attestation_id": fact.environment_attestation_id,
                    "environment_id": fact.environment_id,
                    "reason_codes": fact.reason_codes,
                },
            ),
        )
    if isinstance(fact, ExecutionLease):
        fact = ExecutionLease.verified_copy(fact)
        admitted = fact.admitted_operation
        return (
            _operation_spec(
                admitted.proposal,
                event_type="domain_admission_leased",
                artifact_refs=(
                    fact.execution_lease_id,
                    fact.admission_id,
                    fact.environment_attestation_id,
                ),
                data={
                    "execution_lease_id": fact.execution_lease_id,
                    "admission_id": fact.admission_id,
                    "lease_owner_id": fact.lease_owner_id,
                    "object_id": fact.object_id,
                    "binding_id": fact.binding_id,
                },
            ),
        )
    if isinstance(fact, ExecutionStartedFact):
        lease = fact.lease
        ExecutionLease.verify_identity(lease)
        from ab_harness.environment import EXECUTION_RECEIPT_SCHEMA

        return (
            _operation_spec(
                lease.admitted_operation.proposal,
                event_type="execution_started",
                artifact_refs=(lease.execution_lease_id,),
                data={
                    "execution_lease_id": lease.execution_lease_id,
                    "receipt_projection_version": EXECUTION_RECEIPT_SCHEMA,
                },
            ),
        )
    if isinstance(fact, ExecutionReceipt):
        fact = ExecutionReceipt.verified_copy(fact)
        evidence_id = _artifact_id("effect-evidence", fact.evidence)
        common = {
            "environment_run_id": fact.environment_run_id,
            "task_id": fact.task_id,
            "trace_id": fact.trace_id,
            "operation_id": fact.operation_id,
        }
        completed = _spec(
            event_type="execution_completed",
            artifact_refs=(fact.execution_result_id, fact.execution_lease_id),
            data={
                "execution_result_id": fact.execution_result_id,
                "execution_lease_id": fact.execution_lease_id,
                "admission_id": fact.admission_id,
                "object_id": fact.evidence.object_id,
                "binding_id": fact.evidence.binding_id,
                "owner": fact.evidence.owner,
                "succeeded": fact.owner_result.succeeded,
                "receipt_projection_version": fact.schema_version,
                "execution_receipt": fact.to_dict(),
            },
            **common,
        )
        evidence = _spec(
            event_type="evidence_issued",
            artifact_refs=(evidence_id, fact.execution_result_id),
            data={
                "evidence_artifact_id": evidence_id,
                "native_evidence_ref": fact.evidence.evidence_ref,
                "execution_result_id": fact.execution_result_id,
                "execution_lease_id": fact.execution_lease_id,
                "object_id": fact.evidence.object_id,
                "binding_id": fact.evidence.binding_id,
                "owner": fact.evidence.owner,
                "succeeded": fact.evidence.succeeded,
                "observed_effects": fact.evidence.observed_effects,
                "receipt_projection_version": fact.schema_version,
            },
            **common,
        )
        return completed, evidence
    if isinstance(fact, EvidenceRejection):
        fact.verify_identity()
        lease = fact.lease
        common = {
            "environment_run_id": fact.environment_run_id,
            "task_id": fact.task_id,
            "trace_id": fact.trace_id,
            "operation_id": fact.operation_id,
        }
        completed = _spec(
            event_type="execution_completed",
            artifact_refs=(fact.execution_result_id, lease.execution_lease_id),
            data={
                "execution_result_id": fact.execution_result_id,
                "execution_lease_id": lease.execution_lease_id,
                "admission_id": lease.admission_id,
                "object_id": lease.object_id,
                "binding_id": lease.binding_id,
                "owner": lease.admitted_operation.binding_owner,
                "succeeded": fact.owner_result.succeeded,
            },
            **common,
        )
        rejected = _spec(
            event_type="evidence_rejected",
            artifact_refs=(fact.rejection_id, fact.execution_result_id),
            data={
                "rejection_id": fact.rejection_id,
                "execution_result_id": fact.execution_result_id,
                "execution_lease_id": lease.execution_lease_id,
                "object_id": lease.object_id,
                "binding_id": lease.binding_id,
                "owner": lease.admitted_operation.binding_owner,
                "native_evidence_ref": fact.owner_result.evidence_ref,
                "reason_codes": fact.reason_codes,
            },
            **common,
        )
        return completed, rejected
    if isinstance(fact, ExecutionFailure):
        fact.verify_identity()
        lease = fact.lease
        return (
            _operation_spec(
                lease.admitted_operation.proposal,
                event_type="execution_failed",
                artifact_refs=(
                    lease.execution_lease_id,
                    fact.failure_id,
                    fact.failure_ref,
                ),
                data={
                    "execution_lease_id": lease.execution_lease_id,
                    "failure_id": fact.failure_id,
                    "failure_ref": fact.failure_ref,
                    "failure_code": fact.failure_code,
                    "failure_stage": fact.failure_stage,
                    "retry_disposition": fact.retry_disposition,
                },
            ),
        )
    if isinstance(fact, OperationEdge):
        fact.verify_identity()
        artifact_refs = (fact.edge_id,)
        if fact.artifact_contract_ref is not None:
            artifact_refs = (*artifact_refs, fact.artifact_contract_ref)
        return (
            _spec(
                event_type="operation_edge_recorded",
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                operation_id=fact.source_operation_id,
                artifact_refs=artifact_refs,
                data=fact.to_dict(),
            ),
        )
    if isinstance(fact, BudgetDecision):
        fact.verify_identity()
        return (
            _spec(
                event_type="budget_%s" % fact.outcome,
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                operation_id=(
                    fact.subject_id if fact.resource == "tool_call" else None
                ),
                artifact_refs=(fact.decision_id, fact.compiled_task_id),
                data=fact.to_dict(),
            ),
        )
    if isinstance(fact, ExecutionCancellationDecision):
        fact.verify_identity()
        lease = fact.lease
        return (
            _operation_spec(
                lease.admitted_operation.proposal,
                event_type="execution_cancelled",
                artifact_refs=(
                    fact.decision_id,
                    lease.execution_lease_id,
                    fact.request_artifact_id,
                ),
                data={
                    "decision_id": fact.decision_id,
                    "execution_lease_id": lease.execution_lease_id,
                    "requester_id": fact.requester_id,
                    "request_artifact_id": fact.request_artifact_id,
                    "deciding_owner_id": fact.deciding_owner_id,
                    "phase": fact.phase,
                    "outcome": fact.outcome,
                    "reason_code": fact.reason_code,
                },
            ),
        )
    if isinstance(fact, TaskTimeoutDecision):
        fact = TaskTimeoutDecision(
            decision_id=fact.decision_id,
            compiled_task=CompiledTask.verified_copy(fact.compiled_task),
            task_started_at=fact.task_started_at,
            deadline_at=fact.deadline_at,
            observed_at=fact.observed_at,
            policy_revision=fact.policy_revision,
            outcome=fact.outcome,
            schema_version=fact.schema_version,
        )
        TaskTimeoutDecision.verify_identity(fact)
        compiled = fact.compiled_task
        return (
            _spec(
                event_type="task_timeout_recorded",
                environment_run_id=compiled.environment_run_id,
                task_id=compiled.task_id,
                trace_id=compiled.trace_id,
                artifact_refs=(fact.decision_id, compiled.compiled_task_id),
                data={
                    "decision_id": fact.decision_id,
                    "compiled_task_id": compiled.compiled_task_id,
                    "task_started_at": fact.task_started_at,
                    "deadline_at": fact.deadline_at,
                    "observed_at": fact.observed_at,
                    "policy_revision": fact.policy_revision,
                    "outcome": fact.outcome,
                },
            ),
        )
    if isinstance(fact, RetryDecision):
        fact.verify_identity()
        return (
            _spec(
                event_type="retry_%s" % fact.outcome,
                environment_run_id=fact.environment_run_id,
                task_id=fact.task_id,
                trace_id=fact.trace_id,
                operation_id=fact.source_operation_id,
                artifact_refs=(
                    fact.decision_id,
                    fact.source_failure_id,
                    fact.compiled_task_id,
                ),
                data={
                    "decision_id": fact.decision_id,
                    "compiled_task_id": fact.compiled_task_id,
                    "source_failure_id": fact.source_failure_id,
                    "source_operation_id": fact.source_operation_id,
                    "target_operation_id": fact.target_operation_id,
                    "attempt_ordinal": fact.attempt_ordinal,
                    "retry_limit": fact.retry_limit,
                    "policy_revision": fact.policy_revision,
                    "outcome": fact.outcome,
                },
            ),
        )
    if isinstance(fact, AcceptanceFact):
        compiled_task = CompiledTask.verified_copy(fact.compiled_task)
        accepted_fact = AcceptanceFact(
            compiled_task=compiled_task,
            evidence_set=fact.evidence_set,
            acceptance=fact.acceptance,
        )
        return _acceptance_specs(accepted_fact)
    raise TypeError("unsupported lifecycle fact: %s" % type(fact).__name__)


def _spec(
    *,
    event_type: str,
    environment_run_id: str,
    task_id: str,
    trace_id: str,
    artifact_refs: tuple[str, ...],
    data: dict[str, object],
    operation_id: str | None = None,
) -> dict[str, object]:
    return {
        "event_type": event_type,
        "environment_run_id": environment_run_id,
        "task_id": task_id,
        "trace_id": trace_id,
        "operation_id": operation_id,
        "artifact_refs": artifact_refs,
        "data": data,
    }


def _operation_spec(
    proposal: TypedProposal,
    *,
    event_type: str,
    artifact_refs: tuple[str, ...],
    data: dict[str, object],
) -> dict[str, object]:
    return _spec(
        event_type=event_type,
        environment_run_id=proposal.environment_run_id,
        task_id=proposal.task_id,
        trace_id=proposal.trace_id,
        operation_id=proposal.operation_id,
        artifact_refs=artifact_refs,
        data=data,
    )


def _acceptance_specs(fact: AcceptanceFact) -> tuple[dict[str, object], ...]:
    computed = TaskAcceptanceEvaluator().evaluate(
        fact.compiled_task.effect_obligations,
        fact.evidence_set,
    )
    if computed != fact.acceptance:
        raise ValueError("task acceptance does not match obligations and evidence")
    acceptance_id = _artifact_id("task-acceptance", fact.acceptance)
    evidence_artifact_ids = tuple(
        _artifact_id("effect-evidence", evidence) for evidence in fact.evidence_set
    )
    outcome_by_id = {
        **{item: "satisfied" for item in fact.acceptance.satisfied_obligation_ids},
        **{item: "deficit" for item in fact.acceptance.deficit_obligation_ids},
        **{item: "pending" for item in fact.acceptance.pending_obligation_ids},
        **{item: "failed" for item in fact.acceptance.failed_obligation_ids},
    }
    specs: list[dict[str, object]] = []
    for obligation in fact.compiled_task.effect_obligations:
        outcome = outcome_by_id[obligation.obligation_id]
        event_outcome = "failed" if outcome in {"failed", "deficit"} else outcome
        specs.append(
            _spec(
                event_type="effect_obligation_%s" % event_outcome,
                environment_run_id=fact.compiled_task.environment_run_id,
                task_id=fact.compiled_task.task_id,
                trace_id=fact.compiled_task.trace_id,
                artifact_refs=(acceptance_id,),
                data={
                    "obligation_id": obligation.obligation_id,
                    "effect_id": obligation.effect_id,
                    "requirement": obligation.requirement,
                    "outcome": outcome,
                },
            )
        )
    terminal_type = {
        "accepted": "terminal_task_accepted",
        "accepted_with_deficit": "terminal_task_accepted_with_deficit",
        "rejected": "terminal_task_rejected",
        "suspended": "task_suspended",
    }[fact.acceptance.status]
    specs.append(
        _spec(
            event_type=terminal_type,
            environment_run_id=fact.compiled_task.environment_run_id,
            task_id=fact.compiled_task.task_id,
            trace_id=fact.compiled_task.trace_id,
            artifact_refs=(
                acceptance_id,
                fact.compiled_task.compiled_task_id,
                *evidence_artifact_ids,
            ),
            data={
                "acceptance_id": acceptance_id,
                "compiled_task_id": fact.compiled_task.compiled_task_id,
                "evidence_artifact_ids": evidence_artifact_ids,
                "status": fact.acceptance.status,
                "evidence_refs": fact.acceptance.evidence_refs,
                "satisfied_obligation_ids": fact.acceptance.satisfied_obligation_ids,
                "deficit_obligation_ids": fact.acceptance.deficit_obligation_ids,
                "pending_obligation_ids": fact.acceptance.pending_obligation_ids,
                "failed_obligation_ids": fact.acceptance.failed_obligation_ids,
            },
        )
    )
    return tuple(specs)


def _reduce_events(
    events: tuple[TraceEvent, ...],
    *,
    require_global_sequence: bool = True,
    active_from_sequence: int | None = None,
) -> dict[str, _TraceState]:
    _validate_commit_frames(events)
    from ab_harness.agent_lifecycle import apply_agent_event, apply_invocation_event

    states: dict[str, _TraceState] = {}
    agent_states = {}
    known_event_ids: set[str] = set()
    known_task_ingress: set[tuple[str, str]] = set()
    for index, event in enumerate(events, start=1):
        event.verify_identity()
        if require_global_sequence and event.sequence != index:
            raise ValueError("lifecycle event sequence is not contiguous")
        if event.event_id in known_event_ids:
            raise ValueError("duplicate lifecycle event identity")
        if (
            event.parent_event_id is not None
            and event.parent_event_id not in known_event_ids
        ):
            raise ValueError("lifecycle parent event is not available")
        if event.event_scope == "agent":
            apply_agent_event(agent_states, event)
            known_event_ids.add(event.event_id)
            continue
        if event.event_type in {"task_started", "task_resumed", "task_notified"}:
            ingress_id = event.data.get("environment_ingress_id")
            if not isinstance(ingress_id, str) or not ingress_id.strip():
                raise ValueError("task ingress event requires an ingress id")
            ingress_key = (event.environment_run_id, ingress_id)
            if ingress_key in known_task_ingress:
                raise ValueError("duplicate task ingress in lifecycle ledger")
            known_task_ingress.add(ingress_key)
        state = states.get(event.trace_id)
        if state is None:
            if event.event_type != "task_started":
                raise ValueError("trace lifecycle must begin with task_started")
            if event.parent_event_id is not None:
                raise ValueError("task_started cannot have a parent event")
            state = _TraceState(
                environment_run_id=event.environment_run_id,
                task_id=event.task_id,
                trace_id=event.trace_id,
                environment_ingress_artifact_id=str(event.data["ingress_artifact_id"]),
                task_ingress_decision_id=str(event.data["decision_id"]),
                task_started_at=event.recorded_at,
                historical_task_start=(
                    event.schema_version == TRACE_EVENT_SCHEMA
                    and "task_start_authority" not in event.data
                ),
                authoritative_task_start=(
                    event.data.get("task_start_authority")
                    == TASK_START_AUTHORITY
                ),
                domain_contract_pack_revision=str(
                    event.data["domain_contract_pack_revision"]
                ),
            )
            states[event.trace_id] = state
        else:
            if (
                event.environment_run_id != state.environment_run_id
                or event.task_id != state.task_id
            ):
                raise ValueError("lifecycle event lineage does not match trace")
            if event.event_type == "task_started":
                raise ValueError("trace already has a task start")
            if event.parent_event_id != state.last_event_id:
                raise ValueError("trace parent event does not match causal tail")
            if state.terminal_status is not None:
                raise ValueError("lifecycle event occurs after terminal task judgment")
        if (
            event.event_type.startswith("model_invocation_")
            and event.agent_run_id is None
        ):
            raise ValueError("model invocation requires explicit actor identity")
        if event.event_type == "model_invocation_started":
            previous = events[index - 2] if index > 1 else None
            if (
                previous is None
                or previous.commit_id != event.commit_id
                or previous.trace_id != event.trace_id
                or previous.task_id != event.task_id
                or previous.environment_run_id != event.environment_run_id
                or previous.event_type != "budget_granted"
                or previous.data.get("resource") != "model_call"
                or previous.data.get("subject_id")
                != event.data["request"]["invocation_id"]
                or previous.data.get("units") != 1
                or type(previous.data.get("units")) is not int
            ):
                raise ValueError(
                    "model invocation requires an atomic model-call budget grant"
                )
        if (
            event.event_type.startswith("terminal_task_")
            or event.event_type == "task_suspended"
        ):
            if any(
                actor.status == "invoking"
                and actor.invocations[-1].trace_id == event.trace_id
                for actor in agent_states.values()
            ):
                raise ValueError("task judgment requires settled model invocations")
        if event.agent_run_id is not None:
            _validate_model_task_event(
                state,
                event,
                allow_legacy_invocation_start=(
                    active_from_sequence is None
                    or event.sequence < active_from_sequence
                ),
            )
            apply_invocation_event(agent_states, event)
        if active_from_sequence is not None and event.sequence >= active_from_sequence:
            _require_current_event_authority(state, event)
        _apply_event(
            state,
            event,
            allow_historical=(
                event.schema_version == TRACE_EVENT_SCHEMA
                and (active_from_sequence is None or event.sequence < active_from_sequence)
            ),
        )
        state.last_event_id = event.event_id
        known_event_ids.add(event.event_id)
    return states


def _require_current_event_authority(state: _TraceState, event: TraceEvent) -> None:
    if (
        state.compiled_task_id is not None
        and state.budget_limits is None
        and event.event_type not in {"task_resumed", "task_notified"}
    ):
        raise ValueError("historical task policy is unavailable for current authority")
    if event.event_type == "task_compiled" and not state.authoritative_task_start:
        raise ValueError("fresh compilation requires authoritative task-start provenance")
    operation_id = event.operation_id
    if event.event_type.startswith(("domain_admission_", "execution_", "evidence_")):
        if operation_id not in state.current_admission_operation_ids:
            raise ValueError("new active fact requires current semantic provenance")
    if event.event_type == "budget_granted" and event.data.get("resource") == "tool_call":
        if event.data.get("subject_id") not in state.current_admission_operation_ids:
            raise ValueError("tool dispatch requires current semantic provenance")
    if event.event_type in {"terminal_task_accepted", "terminal_task_accepted_with_deficit"}:
        if not state.evidence_issued_operation_ids <= state.current_admission_operation_ids:
            raise ValueError("current task success requires current semantic provenance")


def _validate_commit_frames(events: tuple[TraceEvent, ...]) -> None:
    offset = 0
    while offset < len(events):
        first = events[offset]
        if first.commit_index != 1:
            raise ValueError("lifecycle commit does not begin at index one")
        end = offset + first.commit_size
        if end > len(events):
            raise ValueError("lifecycle ledger ends with an incomplete commit")
        commit = events[offset:end]
        if any(
            event.commit_id != first.commit_id
            or event.commit_size != first.commit_size
            or event.commit_index != index
            for index, event in enumerate(commit, start=1)
        ):
            raise ValueError("lifecycle commit frame is inconsistent")
        offset = end


@dataclass(frozen=True)
class _EventRule:
    prerequisite: str | None = None
    operation_scoped: bool = False


_EVENT_RULES = MappingProxyType(
    {
        "task_started": _EventRule(),
        "task_compiled": _EventRule("task_started"),
        "model_invocation_started": _EventRule("task_compiled"),
        "model_invocation_completed": _EventRule("model_invocation_started"),
        "model_invocation_failed": _EventRule("model_invocation_started"),
        "task_resumed": _EventRule("task_started"),
        "task_notified": _EventRule("task_started"),
        "proposal_normalized": _EventRule("task_compiled", True),
        "proposal_rejected": _EventRule("task_compiled"),
        "semantic_admission_accepted": _EventRule("proposal_normalized", True),
        "semantic_admission_rejected": _EventRule("proposal_normalized", True),
        "domain_admission_leased": _EventRule("semantic_admission_accepted", True),
        "domain_admission_rejected": _EventRule("semantic_admission_accepted", True),
        "execution_started": _EventRule("domain_admission_leased", True),
        "execution_completed": _EventRule("execution_started", True),
        "execution_failed": _EventRule("execution_started", True),
        "execution_cancelled": _EventRule("domain_admission_leased", True),
        "evidence_issued": _EventRule("execution_completed", True),
        "evidence_rejected": _EventRule("execution_completed", True),
        "operation_edge_recorded": _EventRule("proposal_normalized", True),
        "budget_granted": _EventRule("task_compiled"),
        "budget_exhausted": _EventRule("task_compiled"),
        "task_timeout_recorded": _EventRule("task_compiled"),
        "retry_approved": _EventRule("execution_failed", True),
        "retry_not_retryable": _EventRule("execution_failed", True),
        "retry_exhausted": _EventRule("execution_failed", True),
        "effect_obligation_satisfied": _EventRule("evidence_issued"),
        "effect_obligation_failed": _EventRule(),
        "effect_obligation_pending": _EventRule("task_compiled"),
        "terminal_task_accepted": _EventRule("effect_obligation_satisfied"),
        "terminal_task_accepted_with_deficit": _EventRule("effect_obligation_failed"),
        "terminal_task_rejected": _EventRule("effect_obligation_failed"),
        "task_suspended": _EventRule("effect_obligation_pending"),
    }
)


def _apply_event(
    state: _TraceState, event: TraceEvent, *, allow_historical: bool = False
) -> None:
    rule = _EVENT_RULES.get(event.event_type)
    if rule is None:
        raise ValueError("unsupported lifecycle event type: %s" % event.event_type)
    data = event.data
    _validate_event_prerequisite(state, event.event_type, data, rule)
    operation_id = _event_operation_id(event, rule)
    if event.event_type == "task_compiled":
        _apply_compiled_task(
            state, data, artifact_refs=event.artifact_refs,
            allow_historical=allow_historical,
        )
    elif event.event_type == "proposal_normalized":
        _apply_proposal(state, operation_id, data)
    elif event.event_type == "proposal_rejected":
        _apply_normalization_rejection(state, event.operation_id, data)
    elif event.event_type == "semantic_admission_accepted":
        _apply_semantic_admission(state, operation_id, data)
    elif event.event_type == "semantic_admission_rejected":
        _apply_semantic_rejection(state, operation_id, data)
    elif event.event_type == "domain_admission_leased":
        _apply_execution_lease(state, operation_id, data)
    elif event.event_type == "domain_admission_rejected":
        _apply_domain_rejection(state, operation_id, data)
    elif event.event_type == "execution_started":
        _apply_execution_start(
            state, operation_id, data, allow_historical=allow_historical
        )
    elif event.event_type in {"execution_completed", "execution_failed"}:
        _apply_execution_terminal(
            state,
            event.event_type,
            operation_id,
            data,
            artifact_refs=event.artifact_refs,
            allow_historical=allow_historical,
        )
    elif event.event_type == "execution_cancelled":
        _apply_execution_cancellation(state, operation_id, data)
    elif event.event_type == "evidence_issued":
        _apply_evidence(
            state,
            operation_id,
            data,
            artifact_refs=event.artifact_refs,
        )
    elif event.event_type == "evidence_rejected":
        _apply_evidence_rejection(state, operation_id, data)
    elif event.event_type == "operation_edge_recorded":
        _apply_operation_edge(state, operation_id, data)
    elif event.event_type in {"budget_granted", "budget_exhausted"}:
        _apply_budget_decision(state, event.event_type, data)
    elif event.event_type == "task_timeout_recorded":
        _apply_timeout_decision(state, data)
    elif event.event_type.startswith("retry_"):
        _apply_retry_decision(state, event.event_type, operation_id, data)
    elif event.event_type in {
        "effect_obligation_satisfied",
        "effect_obligation_failed",
        "effect_obligation_pending",
    }:
        _apply_effect_obligation(state, event)
    if event.event_type.startswith("terminal_task_") or (
        event.event_type == "task_suspended"
    ):
        _apply_task_judgment(state, event)
    state.event_types.append(event.event_type)


def _validate_model_task_event(
    state: _TraceState,
    event: TraceEvent,
    *,
    allow_legacy_invocation_start: bool = False,
) -> None:
    from ab_harness.model_invocation import ModelInvocationRequest

    request_data = event.data["request"]
    request = ModelInvocationRequest.from_dict(request_data)
    prompt = request.compiled_prompt
    if (
        prompt.compiled_task_id,
        prompt.environment_run_id,
        prompt.role_id,
        prompt.frame_id,
        prompt.registry_version,
        prompt.domain_contract_pack_revision,
    ) != (
        state.compiled_task_id,
        state.environment_run_id,
        state.role_id,
        state.frame_id,
        state.registry_version,
        state.domain_contract_pack_revision,
    ):
        raise ValueError("model invocation does not match recorded compiled task")
    if event.event_type == "model_invocation_started":
        references = set(request.source_references)
        required_references = {
            "task-projection:" + prompt.compiled_task_id,
            "agent-manifest:" + prompt.agent_id,
            "role-configuration:" + prompt.role_configuration_id,
            "prompt-pack:" + prompt.prompt_pack_id,
            "registry-revision:" + prompt.registry_version,
            "domain-contract-revision:" + prompt.domain_contract_pack_revision,
        }
        has_legacy_unbound_sources = (
            allow_legacy_invocation_start and not request.source_references
        )
        if not has_legacy_unbound_sources and (
            not request.source_references
            or not any(item.startswith("task-spec:sha256:") for item in references)
            or not any(item.startswith("registry-content:sha256:") for item in references)
            or not all(item in references for item in required_references)
            or not {item[1] for item in prompt.source_contracts}.issubset(references)
            or not {item[2] for item in prompt.source_contracts}.issubset(references)
        ):
            raise ValueError("model invocation requires ledger-bound prompt sources")
        if (
            request.invocation_id not in state.model_budget_granted_invocation_ids
            or state.task_timed_out
        ):
            raise ValueError(
                "model invocation requires a granted model-call budget for an active task"
            )
    if event.event_type == "model_invocation_failed":
        state.failure_stage = "model_invocation"


def _validate_event_prerequisite(
    state: _TraceState,
    event_type: str,
    data: dict[str, object],
    rule: _EventRule,
) -> None:
    prerequisite = rule.prerequisite
    if prerequisite is not None and prerequisite not in state.event_types:
        raise ValueError("lifecycle event %s requires %s" % (event_type, prerequisite))
    if event_type == "effect_obligation_failed":
        failure_prerequisite = {
            "deficit": "task_compiled",
            "failed": "evidence_issued",
        }.get(data.get("outcome"))
        if failure_prerequisite is None:
            raise ValueError("effect obligation failure outcome is invalid")
        if failure_prerequisite not in state.event_types:
            raise ValueError(
                "lifecycle event effect_obligation_failed requires %s"
                % failure_prerequisite
            )


def _event_operation_id(event: TraceEvent, rule: _EventRule) -> str:
    if not rule.operation_scoped:
        return ""
    if event.operation_id is None or not event.operation_id.strip():
        raise ValueError("operation lifecycle event requires an operation id")
    return event.operation_id


def _apply_compiled_task(
    state: _TraceState,
    data: dict[str, object],
    *,
    artifact_refs: tuple[str, ...],
    allow_historical: bool = False,
) -> None:
    if state.compiled_task_id is not None:
        raise ValueError("trace already has a compiled task")
    state.compiled_task_id = str(data["compiled_task_id"])
    if data["domain_contract_pack_revision"] != state.domain_contract_pack_revision:
        raise ValueError("compiled task contract does not match admitted ingress")
    state.role_id = str(data["role_id"])
    state.frame_id = str(data["frame_id"])
    state.registry_version = str(data["registry_version"])
    budgets = data.get("budgets")
    if (
        allow_historical
        and state.historical_task_start
        and set(data) == {
            "compiled_task_id", "domain_contract_pack_revision",
            "role_id", "frame_id", "registry_version",
        }
        and artifact_refs == (state.compiled_task_id,)
    ):
        # Absence is unavailable policy, not a zero or unlimited budget.
        return
    if not isinstance(budgets, dict):
        raise ValueError("compiled task requires budget limits")
    expected_budget_keys = {
        "wall_time_seconds",
        "model_calls",
        "tool_calls",
        "retry_attempts",
    }
    if set(budgets) != expected_budget_keys or any(
        type(value) is not int for value in budgets.values()
    ):
        raise ValueError("compiled task budget limits are invalid")
    obligation_schema = data.get("obligation_contract_schema")
    raw_obligations = data.get("effect_obligations")
    obligation_contract_id = data.get("obligation_contract_id")
    if obligation_schema is None and raw_obligations is None and obligation_contract_id is None:
        if artifact_refs != (state.compiled_task_id,):
            raise ValueError("legacy compiled task references are invalid")
        state.effect_obligations = None
    else:
        if obligation_schema != COMPILED_TASK_OBLIGATIONS_SCHEMA:
            raise ValueError("compiled task obligation contract schema is invalid")
        if not isinstance(raw_obligations, list) or not raw_obligations:
            raise ValueError("compiled task obligation contract must not be empty")
        obligation_fields = {
            "obligation_id",
            "effect_id",
            "object_id",
            "evidence_owner",
            "requirement",
            "failure_policy",
        }
        parsed_obligations: list[EffectObligation] = []
        for item in raw_obligations:
            if not isinstance(item, dict) or set(item) != obligation_fields:
                raise ValueError("compiled task obligation fields are invalid")
            parsed_obligations.append(EffectObligation(**item))
        state.effect_obligations = tuple(parsed_obligations)
        obligation_ids = tuple(item.obligation_id for item in state.effect_obligations)
        if len(set(obligation_ids)) != len(obligation_ids):
            raise ValueError("compiled task obligation identities are duplicated")
        expected_contract_id = _compiled_obligation_contract_id(
            state.compiled_task_id,
            state.effect_obligations,
        )
        if obligation_contract_id != expected_contract_id:
            raise ValueError("compiled task obligation contract identity is invalid")
        if artifact_refs != (state.compiled_task_id, expected_contract_id):
            raise ValueError("compiled task obligation references are invalid")
    state.budget_limits = {str(name): value for name, value in budgets.items()}
    state.budget_consumed = {
        "model_call": 0,
        "tool_call": 0,
    }


def _apply_proposal(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if data["compiled_task_id"] != state.compiled_task_id:
        raise ValueError("proposal does not match recorded compiled task")
    if operation_id in state.proposal_by_operation:
        raise ValueError("operation already has a normalized proposal")
    if operation_id in state.rejected_operation_ids:
        raise ValueError("rejected operation id cannot be normalized")
    state.proposal_by_operation[operation_id] = str(data["proposal_id"])


def _apply_normalization_rejection(
    state: _TraceState,
    operation_id: str | None,
    data: dict[str, object],
) -> None:
    from ab_harness.proposal_admission import ProposalNormalizationRejection

    rejection = ProposalNormalizationRejection.from_dict(data)
    if rejection.compiled_task_id != state.compiled_task_id:
        raise ValueError("proposal rejection does not match compiled task")
    if operation_id != rejection.operation_id:
        raise ValueError("proposal rejection event operation does not match artifact")
    if operation_id is not None:
        if operation_id in state.proposal_by_operation:
            raise ValueError("normalized operation cannot later be rejected")
        if operation_id in state.rejected_operation_ids:
            raise ValueError("operation already has a proposal rejection")
        state.rejected_operation_ids.add(operation_id)
    state.failure_stage = "proposal_normalization"


def _apply_semantic_admission(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    from ab_harness.proposal_admission import AdmittedOperation
    from ab_harness.proposal_admission import ADMITTED_OPERATION_SCHEMA

    if any(
        name in data for name in ("admitted_operation", "object_snapshot", "schema_version")
    ):
        if data.get("schema_version") != ADMITTED_OPERATION_SCHEMA:
            raise ValueError("unsupported recorded admitted operation schema")
        if state.budget_limits is None:
            raise ValueError("current admission cannot use historical unavailable budgets")
        admitted = AdmittedOperation.from_dict(data.get("admitted_operation"))
        aliases = {
            "admission_id": admitted.admission_id,
            "proposal_id": admitted.proposal_id,
            "object_id": admitted.object_id,
            "binding_id": admitted.binding_id,
            "binding_owner": admitted.binding_owner,
            "input_schema_id": admitted.input_schema_id,
            "ab_level": admitted.ab_level,
            "frame_id": admitted.frame_id,
            "object_snapshot": admitted.to_dict()["object_snapshot"],
        }
        if any(
            _canonical_json(data.get(name)) != _canonical_json(value)
            for name, value in aliases.items()
        ):
            raise ValueError("recorded snapshot does not match admitted operation")
        if (
            admitted.compiled_task_id != state.compiled_task_id
            or admitted.environment_run_id != state.environment_run_id
            or admitted.task_id != state.task_id
            or admitted.trace_id != state.trace_id
            or admitted.operation_id != operation_id
        ):
            raise ValueError("recorded admitted operation does not match trace lineage")
        state.current_admission_operation_ids.add(operation_id)
    if data["proposal_id"] != state.proposal_by_operation.get(operation_id):
        raise ValueError("semantic admission does not match operation proposal")
    if operation_id in state.admission_by_operation:
        raise ValueError("operation already has a semantic admission")
    state.admission_by_operation[operation_id] = str(data["admission_id"])
    state.object_by_operation[operation_id] = str(data["object_id"])
    state.binding_by_operation[operation_id] = str(data["binding_id"])
    state.owner_by_operation[operation_id] = str(data["binding_owner"])
    state.frame_by_operation[operation_id] = str(data["frame_id"])


def _apply_semantic_rejection(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if data["compiled_task_id"] != state.compiled_task_id:
        raise ValueError("semantic rejection does not match compiled task")
    if data["proposal_id"] != state.proposal_by_operation.get(operation_id):
        raise ValueError("semantic rejection does not match operation proposal")
    reason_codes = data["reason_codes"]
    if not isinstance(reason_codes, list) or not reason_codes:
        raise ValueError("semantic rejection requires reason codes")
    if operation_id in state.admission_by_operation:
        raise ValueError("accepted operation cannot be semantically rejected")
    state.failure_stage = "semantic_admission"


def _apply_execution_lease(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if data["admission_id"] != state.admission_by_operation.get(operation_id):
        raise ValueError("execution lease does not match semantic admission")
    if operation_id in state.leased_operation_ids:
        raise ValueError("operation already has an execution lease")
    state.leased_operation_ids.add(operation_id)
    state.lease_by_operation[operation_id] = str(data["execution_lease_id"])
    state.lease_owner_by_operation[operation_id] = str(data["lease_owner_id"])


def _apply_domain_rejection(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if data["admission_id"] != state.admission_by_operation.get(operation_id):
        raise ValueError("domain rejection does not match semantic admission")
    reason_codes = data["reason_codes"]
    if not isinstance(reason_codes, list) or not reason_codes:
        raise ValueError("domain rejection requires reason codes")
    if operation_id in state.leased_operation_ids:
        raise ValueError("leased operation cannot later be domain rejected")
    state.failure_stage = "domain_admission"


def _apply_execution_start(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
    *,
    allow_historical: bool = False,
) -> None:
    from ab_harness.environment import EXECUTION_RECEIPT_SCHEMA

    if operation_id not in state.leased_operation_ids:
        raise ValueError("execution started without a recorded lease")
    if data["execution_lease_id"] != state.lease_by_operation.get(operation_id):
        raise ValueError("execution start does not match operation lease")
    if state.task_timed_out:
        raise ValueError("execution cannot start after task timeout")
    historical_start = (
        allow_historical
        and state.budget_limits is None
        and state.historical_task_start
        and operation_id not in state.current_admission_operation_ids
        and set(data) == {"execution_lease_id"}
    )
    if not historical_start and operation_id not in state.tool_budget_granted_operation_ids:
        raise ValueError("execution start requires a granted tool-call budget")
    if operation_id in state.started_operation_ids:
        raise ValueError("execution lease already consumed")
    if operation_id in state.terminal_operation_ids:
        raise ValueError("cancelled operation cannot start execution")
    if "receipt_projection_version" in data:
        version = data["receipt_projection_version"]
        if version != EXECUTION_RECEIPT_SCHEMA:
            raise ValueError("unsupported execution receipt projection version")
        state.receipt_projection_version_by_operation[operation_id] = version
    state.started_operation_ids.add(operation_id)


def _apply_execution_terminal(
    state: _TraceState,
    event_type: str,
    operation_id: str,
    data: dict[str, object],
    *,
    artifact_refs: tuple[str, ...] | None = None,
    allow_historical: bool = False,
) -> None:
    if operation_id not in state.started_operation_ids:
        raise ValueError("execution terminated before it started")
    if data["execution_lease_id"] != state.lease_by_operation.get(operation_id):
        raise ValueError("execution result does not match operation lease")
    if operation_id in state.terminal_operation_ids:
        raise ValueError("execution already has a terminal result")
    if event_type == "execution_completed":
        from ab_harness.environment import ExecutionReceipt

        if type(data.get("succeeded")) is not bool:
            raise ValueError("execution receipt success values must be booleans")
        if type(data.get("execution_result_id")) is not str:
            raise ValueError("execution receipt result identity must be a string")
        expected = (
            state.admission_by_operation.get(operation_id),
            state.object_by_operation.get(operation_id),
            state.binding_by_operation.get(operation_id),
            state.owner_by_operation.get(operation_id),
        )
        observed = (
            data["admission_id"],
            data["object_id"],
            data["binding_id"],
            data["owner"],
        )
        if observed != expected:
            raise ValueError("execution receipt does not match admitted operation")
        if artifact_refs is not None and artifact_refs != (
            data["execution_result_id"],
            data["execution_lease_id"],
        ):
            raise ValueError("execution references disagree with completion")
        has_version = "receipt_projection_version" in data
        has_receipt = "execution_receipt" in data
        if has_version != has_receipt:
            raise ValueError("execution receipt projection is incomplete")
        if has_receipt:
            version = data["receipt_projection_version"]
            if (
                type(version) is not str
                or version
                != state.receipt_projection_version_by_operation.get(operation_id)
            ):
                raise ValueError("execution receipt projection version is inconsistent")
            receipt_data = data["execution_receipt"]
            if not isinstance(receipt_data, dict):
                raise ValueError("execution receipt projection must be an object")
            receipt = ExecutionReceipt.from_dict(receipt_data)
            if (
                receipt.owner_result.succeeded != data["succeeded"]
                or receipt.evidence.succeeded != data["succeeded"]
            ):
                raise ValueError(
                    "effect evidence success does not match execution result"
                )
            if (
                receipt.environment_run_id != state.environment_run_id
                or receipt.task_id != state.task_id
                or receipt.trace_id != state.trace_id
                or receipt.operation_id != operation_id
                or receipt.execution_result_id != data["execution_result_id"]
                or receipt.execution_lease_id != data["execution_lease_id"]
                or receipt.admission_id != data["admission_id"]
                or receipt.evidence.object_id != data["object_id"]
                or receipt.evidence.binding_id != data["binding_id"]
                or receipt.evidence.owner != data["owner"]
                or receipt.owner_result.succeeded != data["succeeded"]
            ):
                raise ValueError("execution receipt projection disagrees with completion")
            state.receipt_by_operation[operation_id] = receipt
        state.result_by_operation[operation_id] = data["execution_result_id"]
        state.succeeded_by_operation[operation_id] = data["succeeded"]
    elif (
        allow_historical
        and state.budget_limits is None
        and state.historical_task_start
        and operation_id not in state.current_admission_operation_ids
        and set(data) == {"execution_lease_id", "failure_ref", "failure_type"}
    ):
        if any(
            not isinstance(data[name], str) or not data[name].strip()
            for name in ("failure_ref", "failure_type")
        ):
            raise ValueError("historical execution failure details are invalid")
        if artifact_refs != (data["execution_lease_id"], data["failure_ref"]):
            raise ValueError("historical execution failure references disagree")
        # The old producer recorded operation failure, not retry/task policy.
        state.failure_stage = "execution"
    else:
        if state.budget_limits is None:
            raise ValueError("historical execution failure policy is unavailable")
        failure_id = data.get("failure_id")
        retry_disposition = data.get("retry_disposition")
        if not isinstance(failure_id, str) or not isinstance(
            retry_disposition, str
        ):
            raise ValueError("execution failure contract is incomplete")
        if retry_disposition not in {"retryable", "terminal"}:
            raise ValueError("execution failure retry disposition is invalid")
        if any(
            not isinstance(data.get(name), str) or not str(data[name]).strip()
            for name in ("failure_ref", "failure_code", "failure_stage")
        ):
            raise ValueError("execution failure details are invalid")
        state.failure_by_operation[operation_id] = (
            failure_id,
            retry_disposition,
        )
        state.failure_stage = "execution"
    state.terminal_operation_ids.add(operation_id)


def _apply_evidence(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
    *,
    artifact_refs: tuple[str, ...] | None = None,
) -> None:
    from ab_harness.environment import ExecutionReceipt

    if type(data.get("succeeded")) is not bool:
        raise ValueError("execution receipt success values must be booleans")
    if type(data.get("execution_result_id")) is not str:
        raise ValueError("evidence result identity must be a string")
    if type(data.get("evidence_artifact_id")) is not str:
        raise ValueError("evidence artifact identity must be a string")
    if type(data.get("native_evidence_ref")) is not str:
        raise ValueError("native evidence reference must be a string")
    if artifact_refs is not None and artifact_refs != (
        data["evidence_artifact_id"],
        data["execution_result_id"],
    ):
        raise ValueError("evidence references disagree with evidence content")
    observed_effects = data.get("observed_effects")
    if not isinstance(observed_effects, list) or any(
        type(effect) is not str for effect in observed_effects
    ):
        raise ValueError("observed effects must be a list of strings")
    if operation_id not in state.terminal_operation_ids:
        raise ValueError("evidence issued before execution terminated")
    if data["execution_lease_id"] != state.lease_by_operation.get(operation_id):
        raise ValueError("evidence does not match operation lease")
    if data["execution_result_id"] != state.result_by_operation.get(operation_id):
        raise ValueError("evidence does not match execution result")
    if data["succeeded"] != state.succeeded_by_operation.get(operation_id):
        raise ValueError("effect evidence success does not match execution result")
    expected_lineage = (
        state.object_by_operation.get(operation_id),
        state.binding_by_operation.get(operation_id),
        state.owner_by_operation.get(operation_id),
    )
    observed_lineage = (data["object_id"], data["binding_id"], data["owner"])
    if observed_lineage != expected_lineage:
        raise ValueError("effect evidence does not match admitted operation")
    if operation_id in state.evidence_rejected_operation_ids:
        raise ValueError("rejected evidence cannot later be issued")
    if operation_id in state.evidence_issued_operation_ids:
        raise ValueError("operation already has issued evidence")
    projection_version = state.receipt_projection_version_by_operation.get(
        operation_id
    )
    verified_evidence: EffectEvidence
    if projection_version is None:
        if "receipt_projection_version" in data:
            raise ValueError("legacy execution cannot declare a receipt projection")
        verified_evidence = EffectEvidence(
            evidence_ref=data["native_evidence_ref"],
            object_id=data["object_id"],
            binding_id=data["binding_id"],
            environment_id="",
            owner=data["owner"],
            succeeded=data["succeeded"],
            observed_effects=tuple(observed_effects),
        )
    else:
        if data.get("receipt_projection_version") != projection_version:
            raise ValueError("evidence receipt projection version is inconsistent")
        receipt = state.receipt_by_operation.get(operation_id)
        if not isinstance(receipt, ExecutionReceipt):
            raise ValueError("evidence requires its execution receipt projection")
        evidence = receipt.evidence
        if (
            data["execution_result_id"] != receipt.execution_result_id
            or data["execution_lease_id"] != receipt.execution_lease_id
            or data["object_id"] != evidence.object_id
            or data["binding_id"] != evidence.binding_id
            or data["owner"] != evidence.owner
            or data["succeeded"] != evidence.succeeded
            or data["native_evidence_ref"] != evidence.evidence_ref
            or tuple(observed_effects) != evidence.observed_effects
            or data["evidence_artifact_id"]
            != _artifact_id("effect-evidence", evidence)
        ):
            raise ValueError("evidence disagrees with execution receipt projection")
        verified_evidence = evidence
    state.evidence_artifact_ids.add(data["evidence_artifact_id"])
    state.evidence_by_artifact_id[data["evidence_artifact_id"]] = verified_evidence
    state.evidence_issued_operation_ids.add(operation_id)


def _apply_evidence_rejection(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if type(data.get("native_evidence_ref")) is not str:
        raise ValueError("native evidence reference must be a string")
    reason_codes = data.get("reason_codes")
    if not isinstance(reason_codes, list) or any(
        type(reason) is not str for reason in reason_codes
    ):
        raise ValueError("evidence rejection reasons must be a list of strings")
    if operation_id not in state.terminal_operation_ids:
        raise ValueError("evidence rejected before execution completed")
    if data["execution_lease_id"] != state.lease_by_operation.get(operation_id):
        raise ValueError("evidence rejection does not match operation lease")
    if data["execution_result_id"] != state.result_by_operation.get(operation_id):
        raise ValueError("evidence rejection does not match execution result")
    if operation_id in state.receipt_by_operation:
        raise ValueError("issued execution receipt cannot later be rejected")
    expected_lineage = (
        state.object_by_operation.get(operation_id),
        state.binding_by_operation.get(operation_id),
        state.owner_by_operation.get(operation_id),
    )
    observed_lineage = (data["object_id"], data["binding_id"], data["owner"])
    if observed_lineage != expected_lineage:
        raise ValueError("evidence rejection does not match admitted operation")
    reasons = data["reason_codes"]
    if not isinstance(reasons, list) or not reasons:
        raise ValueError("evidence rejection requires reason codes")
    if operation_id in state.evidence_issued_operation_ids:
        raise ValueError("issued evidence cannot later be rejected")
    if operation_id in state.evidence_rejected_operation_ids:
        raise ValueError("operation already has rejected evidence")
    state.evidence_rejected_operation_ids.add(operation_id)
    state.failure_stage = "evidence"


def _apply_budget_decision(
    state: _TraceState,
    event_type: str,
    data: dict[str, object],
) -> None:
    if state.budget_limits is None:
        raise ValueError("historical budget policy is unavailable")
    if data["compiled_task_id"] != state.compiled_task_id:
        raise ValueError("budget decision does not match compiled task")
    resource = data["resource"]
    if resource not in {"model_call", "tool_call"}:
        raise ValueError("budget decision resource is invalid")
    subject_id = data["subject_id"]
    if not isinstance(subject_id, str) or not subject_id.strip():
        raise ValueError("budget decision subject is invalid")
    subject_key = (str(resource), subject_id)
    if subject_key in state.budget_subjects:
        raise ValueError("budget subject already has a decision")
    limit_key = {
        "model_call": "model_calls",
        "tool_call": "tool_calls",
    }[str(resource)]
    if data["limit"] != state.budget_limits.get(limit_key):
        raise ValueError("budget decision limit does not match compiled task")
    consumed = state.budget_consumed[str(resource)]
    if data["consumed_before"] != consumed:
        raise ValueError("budget decision consumption is stale")
    units = data["units"]
    if type(units) is not int or units <= 0:
        raise ValueError("budget decision units are invalid")
    outcome = data.get("outcome")
    reason_code = data.get("reason_code")
    if event_type != "budget_%s" % outcome:
        raise ValueError("budget event does not match decision outcome")
    if event_type == "budget_granted":
        if reason_code != "within_budget" or consumed + units > data["limit"]:
            raise ValueError("budget grant outcome is inconsistent")
        if resource == "tool_call":
            if subject_id not in state.leased_operation_ids:
                raise ValueError("tool-call budget requires a recorded lease")
            if state.task_timed_out:
                raise ValueError("timed-out task cannot consume tool-call budget")
            if (
                subject_id in state.terminal_operation_ids
                and subject_id not in state.started_operation_ids
            ):
                raise ValueError("cancelled operation cannot consume tool-call budget")
        if data["consumed_after"] != consumed + units:
            raise ValueError("budget grant consumption is invalid")
        state.budget_consumed[str(resource)] = consumed + units
        if resource == "tool_call":
            state.tool_budget_granted_operation_ids.add(subject_id)
        else:
            state.model_budget_granted_invocation_ids.add(subject_id)
    else:
        if reason_code != "budget_exhausted" or consumed + units <= data["limit"]:
            raise ValueError("budget exhaustion outcome is inconsistent")
        if data["consumed_after"] != consumed:
            raise ValueError("exhausted budget cannot consume units")
        state.failure_stage = "budget"
    state.budget_subjects.add(subject_key)


def _apply_execution_cancellation(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if data["execution_lease_id"] != state.lease_by_operation.get(operation_id):
        raise ValueError("cancellation does not match operation lease")
    if operation_id in state.started_operation_ids:
        raise ValueError("pre-dispatch cancellation cannot follow execution start")
    if operation_id in state.terminal_operation_ids:
        raise ValueError("operation already has a terminal result")
    if data["phase"] != "pre_dispatch" or data["outcome"] != "accepted":
        raise ValueError("unsupported cancellation decision")
    if data["deciding_owner_id"] != state.lease_owner_by_operation.get(operation_id):
        raise ValueError("cancellation decision owner does not own lease")
    cancellation_fields = (
        "decision_id",
        "requester_id",
        "request_artifact_id",
        "reason_code",
    )
    if not all(
        isinstance(data.get(name), str) and str(data[name]).strip()
        for name in cancellation_fields
    ):
        raise ValueError("cancellation decision contract is incomplete")
    state.terminal_operation_ids.add(operation_id)
    state.failure_stage = "cancellation"


def _apply_timeout_decision(
    state: _TraceState,
    data: dict[str, object],
) -> None:
    if data["compiled_task_id"] != state.compiled_task_id:
        raise ValueError("timeout decision does not match compiled task")
    decision_id = data.get("decision_id")
    if not isinstance(decision_id, str) or not decision_id.strip():
        raise ValueError("timeout decision identity is invalid")
    if decision_id in state.timeout_decision_ids:
        raise ValueError("timeout decision is duplicated")
    if state.task_timed_out:
        raise ValueError("task already has a terminal timeout decision")
    outcome = data["outcome"]
    if outcome not in {"within_budget", "timed_out"}:
        raise ValueError("timeout decision outcome is invalid")
    if data.get("task_started_at") != state.task_started_at:
        raise ValueError("timeout decision start does not match recorded task start")
    try:
        started = datetime.fromisoformat(state.task_started_at.replace("Z", "+00:00"))
        deadline = datetime.fromisoformat(
            str(data["deadline_at"]).replace("Z", "+00:00")
        )
        observed = datetime.fromisoformat(
            str(data["observed_at"]).replace("Z", "+00:00")
        )
    except (KeyError, ValueError) as exc:
        raise ValueError("timeout decision timestamps are invalid") from exc
    if any(value.tzinfo is None for value in (started, deadline, observed)):
        raise ValueError("timeout decision timestamps require timezone")
    if not isinstance(data.get("policy_revision"), str) or not str(
        data["policy_revision"]
    ).strip():
        raise ValueError("timeout policy revision is invalid")
    if deadline != started + timedelta(
        seconds=state.budget_limits["wall_time_seconds"]
    ):
        raise ValueError("timeout deadline does not match compiled budget")
    expected_outcome = "timed_out" if observed > deadline else "within_budget"
    if outcome != expected_outcome:
        raise ValueError("timeout outcome does not match recorded timestamps")
    if (
        state.last_timeout_observed_at is not None
        and observed < state.last_timeout_observed_at
    ):
        raise ValueError("timeout observations must be monotonic")
    state.timeout_decision_ids.add(decision_id)
    state.last_timeout_observed_at = observed
    if outcome == "timed_out":
        state.task_timed_out = True
        state.failure_stage = "timeout"


def _apply_retry_decision(
    state: _TraceState,
    event_type: str,
    operation_id: str,
    data: dict[str, object],
) -> None:
    if data["compiled_task_id"] != state.compiled_task_id:
        raise ValueError("retry decision does not match compiled task")
    failure = state.failure_by_operation.get(operation_id)
    if failure is None or data["source_failure_id"] != failure[0]:
        raise ValueError("retry decision does not match execution failure")
    if data["source_operation_id"] != operation_id:
        raise ValueError("retry decision source operation is invalid")
    if failure[0] in state.retry_decided_failure_ids:
        raise ValueError("execution failure already has a retry decision")
    target_operation_id = data["target_operation_id"]
    if (
        not isinstance(target_operation_id, str)
        or not target_operation_id.strip()
        or target_operation_id in state.retry_target_operation_ids
    ):
        raise ValueError("retry target operation is invalid or already reserved")
    outcome = str(data["outcome"])
    if event_type != "retry_%s" % outcome:
        raise ValueError("retry event does not match decision outcome")
    retry_limit = state.budget_limits["retry_attempts"]
    if data["retry_limit"] != retry_limit:
        raise ValueError("retry decision limit does not match compiled task")
    prior_approved = sum(
        event == "retry_approved" for event in state.event_types
    )
    expected_ordinal = prior_approved + 1
    if data["attempt_ordinal"] != expected_ordinal:
        raise ValueError("retry decision ordinal is invalid")
    expected_outcome = (
        "not_retryable"
        if failure[1] != "retryable"
        else "approved" if expected_ordinal <= retry_limit else "exhausted"
    )
    if outcome != expected_outcome:
        raise ValueError("retry decision outcome is inconsistent")
    if outcome in {"exhausted", "not_retryable"}:
        state.failure_stage = "retry"
    state.retry_decided_failure_ids.add(failure[0])
    state.retry_target_operation_ids.add(target_operation_id)


def _apply_operation_edge(
    state: _TraceState,
    operation_id: str,
    data: dict[str, object],
) -> None:
    from ab_harness.operation_edges import OperationEdge

    edge = OperationEdge.from_dict(data)
    if operation_id != edge.source_operation_id:
        raise ValueError("operation edge event does not match source operation")
    if (
        edge.environment_run_id != state.environment_run_id
        or edge.task_id != state.task_id
        or edge.trace_id != state.trace_id
    ):
        raise ValueError("operation edge lineage does not match trace")
    if edge.source_operation_id not in state.proposal_by_operation:
        raise ValueError("edge source operation is not recorded")
    if edge.target_operation_id not in state.proposal_by_operation:
        raise ValueError("edge target operation is not recorded")
    source_frame = state.frame_by_operation.get(edge.source_operation_id)
    target_frame = state.frame_by_operation.get(edge.target_operation_id)
    if source_frame is None or target_frame is None:
        raise ValueError("operation edge requires semantically admitted operations")
    if source_frame != edge.source_frame_id or target_frame != edge.target_frame_id:
        raise ValueError("operation edge frame does not match admitted operations")
    if edge.relation == "delegates_to":
        raise ValueError(
            "cross-frame delegation requires a separately compiled target projection"
        )
    pair = (edge.source_operation_id, edge.target_operation_id)
    if any(existing[:2] == pair for existing in state.operation_edges):
        raise ValueError("operation edge pair already recorded")
    if edge.relation == "decomposes_to" and any(
        target == edge.target_operation_id
        and relation in {"decomposes_to", "delegates_to"}
        for _source, target, relation in state.operation_edges
    ):
        raise ValueError("operation already has a structural parent")
    if _operation_path_exists(
        state.operation_edges,
        edge.target_operation_id,
        edge.source_operation_id,
    ):
        raise ValueError("operation edge would create a cycle")
    if edge.target_operation_id in state.leased_operation_ids:
        raise ValueError("operation edge cannot be added after target lease")
    state.operation_edges.add(
        (edge.source_operation_id, edge.target_operation_id, edge.relation)
    )


def _operation_path_exists(
    edges: set[tuple[str, str, str]],
    source: str,
    target: str,
) -> bool:
    adjacency: dict[str, set[str]] = {}
    for edge_source, edge_target, _relation in edges:
        adjacency.setdefault(edge_source, set()).add(edge_target)
    pending = [source]
    visited: set[str] = set()
    while pending:
        current = pending.pop()
        if current == target:
            return True
        if current in visited:
            continue
        visited.add(current)
        pending.extend(adjacency.get(current, ()))
    return False


def _apply_effect_obligation(state: _TraceState, event: TraceEvent) -> None:
    if state.effect_obligations is None:
        # Historical compiled-task events predate the recorded obligation
        # contract. Keep their acceptance rows readable, but current tasks
        # always take the strict contract-backed path below.
        return
    if len(event.artifact_refs) != 1:
        raise ValueError("effect obligation event requires one acceptance reference")
    acceptance_id = event.artifact_refs[0]
    data = event.data
    expected_fields = {"obligation_id", "effect_id", "requirement", "outcome"}
    if set(data) != expected_fields:
        raise ValueError("effect obligation event fields are invalid")
    obligation_id = data["obligation_id"]
    if not isinstance(obligation_id, str):
        raise ValueError("effect obligation identity must be a string")
    obligation = next(
        (
            item
            for item in state.effect_obligations
            if item.obligation_id == obligation_id
        ),
        None,
    )
    if obligation is None:
        raise ValueError("effect obligation is not present in the compiled task")
    outcome = data["outcome"]
    expected_event_type = {
        "satisfied": "effect_obligation_satisfied",
        "deficit": "effect_obligation_failed",
        "failed": "effect_obligation_failed",
        "pending": "effect_obligation_pending",
    }.get(outcome)
    if (
        data["effect_id"] != obligation.effect_id
        or data["requirement"] != obligation.requirement
        or event.event_type != expected_event_type
    ):
        raise ValueError("effect obligation event disagrees with its contract")
    state.obligation_events_by_acceptance_id.setdefault(acceptance_id, []).append(
        (
            event.commit_id,
            event.commit_index,
            event.commit_size,
            event.event_type,
            obligation.obligation_id,
            obligation.effect_id,
            obligation.requirement,
            outcome,
        )
    )


def _apply_task_judgment(state: _TraceState, event: TraceEvent) -> None:
    event_type = event.event_type
    data = event.data
    if data["compiled_task_id"] != state.compiled_task_id:
        raise ValueError("task acceptance does not match compiled task")
    if event_type.startswith("terminal_task_") and (
        state.started_operation_ids - state.terminal_operation_ids
    ):
        raise ValueError("task judgment requires settled native execution")

    expected_fields = {
        "acceptance_id",
        "compiled_task_id",
        "evidence_artifact_ids",
        "status",
        "evidence_refs",
        "satisfied_obligation_ids",
        "deficit_obligation_ids",
        "pending_obligation_ids",
        "failed_obligation_ids",
    }
    if set(data) != expected_fields:
        raise ValueError("task acceptance fields are invalid")

    def string_tuple(field_name: str) -> tuple[str, ...]:
        values = data[field_name]
        if not isinstance(values, list) or any(type(value) is not str for value in values):
            raise ValueError("task acceptance %s must be a list of strings" % field_name)
        result = tuple(values)
        if len(set(result)) != len(result):
            raise ValueError("task acceptance %s contains duplicates" % field_name)
        return result

    evidence_artifact_ids = string_tuple("evidence_artifact_ids")
    if set(evidence_artifact_ids) != state.evidence_artifact_ids:
        raise ValueError("task acceptance evidence set is incomplete or unrecorded")

    actual_acceptance = TaskAcceptance(
        status=data["status"],
        evidence_refs=string_tuple("evidence_refs"),
        satisfied_obligation_ids=string_tuple("satisfied_obligation_ids"),
        deficit_obligation_ids=string_tuple("deficit_obligation_ids"),
        pending_obligation_ids=string_tuple("pending_obligation_ids"),
        failed_obligation_ids=string_tuple("failed_obligation_ids"),
    )

    if state.effect_obligations is None:
        # Legacy task_compiled rows do not contain the source needed to
        # recompute an acceptance. Preserve their historical, internally
        # content-addressed judgment without treating it as current authority.
        expected_event_type = {
            "accepted": "terminal_task_accepted",
            "accepted_with_deficit": "terminal_task_accepted_with_deficit",
            "rejected": "terminal_task_rejected",
            "suspended": "task_suspended",
        }.get(actual_acceptance.status)
        if event_type != expected_event_type:
            raise ValueError("legacy task acceptance event type is inconsistent")
        expected_acceptance_id = _artifact_id("task-acceptance", actual_acceptance)
        if data["acceptance_id"] != expected_acceptance_id:
            raise ValueError("legacy task acceptance identity does not match its content")
        expected_artifact_refs = (
            expected_acceptance_id,
            state.compiled_task_id,
            *evidence_artifact_ids,
        )
        if event.artifact_refs != expected_artifact_refs:
            raise ValueError("legacy task acceptance references are inconsistent")
        state.task_acceptance = actual_acceptance
        if event_type.startswith("terminal_task_"):
            state.terminal_status = actual_acceptance.status
            if event_type == "terminal_task_rejected":
                state.failure_stage = "task_acceptance"
        return

    try:
        evidence_set = tuple(
            state.evidence_by_artifact_id[artifact_id]
            for artifact_id in evidence_artifact_ids
        )
    except KeyError as exc:
        raise ValueError("task acceptance references unavailable evidence") from exc

    expected_acceptance = TaskAcceptanceEvaluator().evaluate(
        state.effect_obligations,
        evidence_set,
    )
    if actual_acceptance != expected_acceptance:
        raise ValueError("task acceptance does not match recorded obligations and evidence")

    expected_event_type = {
        "accepted": "terminal_task_accepted",
        "accepted_with_deficit": "terminal_task_accepted_with_deficit",
        "rejected": "terminal_task_rejected",
        "suspended": "task_suspended",
    }[expected_acceptance.status]
    if event_type != expected_event_type:
        raise ValueError("task acceptance event type does not match its outcome")

    expected_acceptance_id = _artifact_id("task-acceptance", expected_acceptance)
    if data["acceptance_id"] != expected_acceptance_id:
        raise ValueError("task acceptance identity does not match its outcome")
    expected_artifact_refs = (
        expected_acceptance_id,
        state.compiled_task_id,
        *evidence_artifact_ids,
    )
    if event.artifact_refs != expected_artifact_refs:
        raise ValueError("task acceptance references do not match its outcome")

    outcome_by_id = {
        **{item: "satisfied" for item in expected_acceptance.satisfied_obligation_ids},
        **{item: "deficit" for item in expected_acceptance.deficit_obligation_ids},
        **{item: "pending" for item in expected_acceptance.pending_obligation_ids},
        **{item: "failed" for item in expected_acceptance.failed_obligation_ids},
    }
    expected_obligation_events = tuple(
        (
            {
                "satisfied": "effect_obligation_satisfied",
                "deficit": "effect_obligation_failed",
                "pending": "effect_obligation_pending",
                "failed": "effect_obligation_failed",
            }[outcome_by_id[obligation.obligation_id]],
            obligation.obligation_id,
            obligation.effect_id,
            obligation.requirement,
            outcome_by_id[obligation.obligation_id],
        )
        for obligation in state.effect_obligations
    )
    recorded_obligation_events = state.obligation_events_by_acceptance_id.get(
        expected_acceptance_id,
        [],
    )
    if len(recorded_obligation_events) != len(expected_obligation_events):
        raise ValueError("task acceptance obligation event set is incomplete")
    for index, (recorded, expected) in enumerate(
        zip(recorded_obligation_events, expected_obligation_events, strict=True),
        start=1,
    ):
        commit_id, commit_index, commit_size, *recorded_fields = recorded
        if (
            commit_id != event.commit_id
            or commit_index != index
            or commit_size != event.commit_size
            or tuple(recorded_fields) != expected
        ):
            raise ValueError("task acceptance obligation events disagree with outcome")
    if (
        event.commit_index != len(expected_obligation_events) + 1
        or event.commit_size != event.commit_index
    ):
        raise ValueError("task acceptance is not atomically committed with its obligations")

    state.obligation_events_by_acceptance_id.pop(expected_acceptance_id, None)
    state.task_acceptance = expected_acceptance
    if event_type.startswith("terminal_task_"):
        state.terminal_status = expected_acceptance.status
        if event_type == "terminal_task_rejected":
            state.failure_stage = "task_acceptance"


def _digest(events: tuple[TraceEvent, ...], state: _TraceState) -> VerifiedTraceDigest:
    if state.task_acceptance is None:
        raise ValueError("verified trace digest requires a validated task acceptance")
    event_data = tuple((event.event_type, event.data) for event in events)

    def values(event_type: str, field: str) -> tuple[str, ...]:
        return tuple(
            str(data[field])
            for item_type, data in event_data
            if item_type == event_type and field in data
        )

    evidence_events = tuple(
        data for event_type, data in event_data if event_type == "evidence_issued"
    )
    fields = {
        "schema_version": VERIFIED_TRACE_DIGEST_SCHEMA,
        "environment_run_id": state.environment_run_id,
        "task_id": state.task_id,
        "trace_id": state.trace_id,
        "environment_ingress_artifact_id": (state.environment_ingress_artifact_id),
        "task_ingress_decision_id": state.task_ingress_decision_id,
        "first_sequence": events[0].sequence,
        "last_sequence": events[-1].sequence,
        "event_ids": tuple(event.event_id for event in events),
        "compiled_task_id": state.compiled_task_id or "",
        "domain_contract_pack_revision": state.domain_contract_pack_revision or "",
        "role_id": state.role_id or "",
        "frame_id": state.frame_id or "",
        "registry_version": state.registry_version or "",
        "operation_ids": tuple(
            dict.fromkeys(
                event.operation_id for event in events if event.operation_id is not None
            )
        ),
        "proposal_ids": values("proposal_normalized", "proposal_id"),
        "admission_ids": values("semantic_admission_accepted", "admission_id"),
        "execution_lease_ids": values("domain_admission_leased", "execution_lease_id"),
        "execution_result_ids": values("execution_completed", "execution_result_id"),
        "evidence_artifact_ids": tuple(
            str(data["evidence_artifact_id"]) for data in evidence_events
        ),
        "native_evidence_refs": tuple(
            str(data["native_evidence_ref"]) for data in evidence_events
        ),
        "satisfied_obligation_ids": state.task_acceptance.satisfied_obligation_ids,
        "deficit_obligation_ids": state.task_acceptance.deficit_obligation_ids,
        "pending_obligation_ids": state.task_acceptance.pending_obligation_ids,
        "failed_obligation_ids": state.task_acceptance.failed_obligation_ids,
        "terminal_status": state.terminal_status or "",
        "failure_stage": state.failure_stage,
    }
    return VerifiedTraceDigest(
        digest_id=_content_id("verified-trace-digest", fields),
        **fields,
    )
