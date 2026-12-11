"""Read-only inspection of declared AB objects. Neither query resolves bindings."""

from __future__ import annotations

from dataclasses import asdict

from ab_harness.contracts import ABObjectView
from ab_harness.lifecycle import LifecycleLedger
from ab_harness.registry import RegistrySnapshot
from ab_harness.task_compiler import CompiledTask


def _facets(
    item: ABObjectView,
    frame_id: str,
    registry_version: str,
    scope: dict[str, ABObjectView],
    *,
    include_unresolved: bool,
) -> dict[str, object]:
    edges = [
        {
            "relation": "decomposes_to",
            "object_id": child,
            "status": "declared" if child in scope else "unresolved",
        }
        for child in item.decomposes_to
        if child in scope or include_unresolved
    ]
    return {
        "object_id": item.object_id,
        "ab_level": item.ab_level,
        "kind": item.kind,
        "category": item.category,
        "owner_package": item.owner_package,
        "frame_id": frame_id,
        "registry_version": registry_version,
        "expected_effects": list(item.expected_effects),
        "observable_success": list(item.observable_success),
        "runtime_callable": item.runtime_callable,
        "decomposes_to": edges,
        "parent_object_ids": sorted(
            obj.object_id for obj in scope.values() if item.object_id in obj.decomposes_to
        ),
    }


def describe_registry_frame(
    registry: RegistrySnapshot, *, frame_id: str
) -> dict[str, dict[str, object]]:
    """Offline catalog export for a human inspector; includes unknown references."""
    scope = {item.object_id: item for item in registry.objects}
    return {
        key: _facets(item, frame_id, registry.version, scope, include_unresolved=True)
        for key, item in scope.items()
    }


def inspect_frame_object(task: CompiledTask, object_id: str) -> dict[str, object]:
    """Inspect one node within the active compiled task supplied by the trusted host.

    Only object_id is a model query parameter. Every returned child or parent id
    can be followed through this same function on the same host-bound task.
    """
    snapshot = CompiledTask.verified_copy(task)
    module = snapshot.interaction_module
    scope = {
        item.object_id: item
        for item in module.objects
        if module.role.control_band.admits_inspection(item.ab_level)
    }
    if object_id not in scope:
        raise KeyError("object outside inspection scope")
    return {
        "schema_version": "uah.observatory_frame_object/v1",
        "access": "inspect_only",
        "task_id": snapshot.task_id,
        "trace_id": snapshot.trace_id,
        "compiled_task_id": snapshot.compiled_task_id,
        "domain_contract_pack_revision": snapshot.domain_contract_pack_revision,
        "role_id": module.role.role_id,
        "frame": asdict(module.frame),
        "object": _facets(
            scope[object_id], module.frame.frame_id, module.frame.registry_version,
            scope, include_unresolved=False,
        ),
        "effect_obligations": [
            asdict(obligation) for obligation in snapshot.effect_obligations
            if obligation.object_id == object_id
        ],
    }


def inspect_actor_task_activity(
    *, task: CompiledTask, ledger: LifecycleLedger, agent_run_id: str
) -> dict[str, object]:
    """Return minimal O1 event metadata for an actor and task bound by the host.

    The host authorizes and binds all three parameters before exposing the
    zero-argument query to a model. A v1 event has no attributable actor.
    """
    if type(agent_run_id) is not str or not agent_run_id.strip():
        raise ValueError("an explicit host-bound agent run is required")
    snapshot = CompiledTask.verified_copy(task)
    events = [
        event for event in LifecycleLedger.validated_events(ledger)
        if event.environment_run_id == snapshot.environment_run_id
        and event.trace_id == snapshot.trace_id and event.task_id == snapshot.task_id
    ]
    if not any(event.event_type == "task_compiled"
               and event.data.get("compiled_task_id") == snapshot.compiled_task_id for event in events):
        raise ValueError("the ledger does not record this compiled task")
    return {
        "schema_version": "uah.observatory_actor_task_activity/v1",
        "access": "inspect_only",
        "environment_run_id": snapshot.environment_run_id,
        "task_id": snapshot.task_id,
        "trace_id": snapshot.trace_id,
        "compiled_task_id": snapshot.compiled_task_id,
        "agent_run_id": agent_run_id,
        "events": [
            {"event_id": event.event_id, "event_type": event.event_type,
             "recorded_at": event.recorded_at}
            for event in events if event.event_scope == "task" and event.agent_run_id == agent_run_id
        ],
    }
