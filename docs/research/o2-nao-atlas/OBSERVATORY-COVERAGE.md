# Observatory coverage and limits

Audit point: verified `origin/main` at `49c729bdd57486f9da0ed451b01567b2f18776a4`. The public O1 implementation inspected was `src/ab_harness/observatory.py`, SHA-256 `957700058dce24691cb7ab730ebd7620b40ba61a6952e920ed4a98fb36261ee8`. The assigned checkout's file matches that digest. This records the API available at the audit point, not a claim about later revisions.

## Verified-main O1 surface

`project_observatory(source, data_label=...)` accepts a validated `LifecycleLedger` or an iterable of `TraceEvent` values and returns an `ObservatoryProjection`. Validated ledgers default to `recorded`; arbitrary event iterables default to `synthetic`. The API rejects using the `recorded` label for an arbitrary iterable, and does not accept `measured` or `reviewed` labels. `render_observatory` produces a static HTML document and inert graph payload from that projection.

The projection groups explicit lifecycle events into task traces and agent-run projections. Actor facts are associated by explicit `agent_run_id`; actor-only events remain outside task traces. Trace status comes from explicit terminal events. For example, `semantic_admission_rejected` can mark a failure stage while its trace remains open. A presentation filter must not recalculate a trace's O1 status from a subset of events.

O1 does not provide an environment frame catalog or owner-issued profile record. Environment-run IDs are projection groupings from event records. A title, adapter name, or trace payload cannot be treated as an environment profile identity. The later O1 contract describes broader facets, including registry snapshots, configuration manifests, and optional Workbench data, that are not all part of this shipped projection API.

## This page and fixture

`traces.html` and `trace-view.js` provide an offline browser view over a small serialized view fixture. The fixture was constructed by creating explicit `TraceEvent` records and passing them through verified-main `project_observatory` with `data_label=synthetic`. It includes accepted, open, and alternate-environment examples, explicit actor identities, actor-only events, and the case where a semantic-admission failure stage does not imply a terminal rejected status. The fixture contains two benign sample environment contexts to make environment selection visible. Both frame IDs, registry labels, object names, and context sources are synthetic. They are not owner packets or observations.

The filters operate in the browser on the bundled static data. They are presentation controls, not access control, authorization, runtime isolation, or proof about whether another agent can access data. This page does not issue live queries or commands, persist edits, infer cross-agent boundaries, compute cross-frame geometry, or measure environment effects. It does not load arbitrary ledger files. To inspect a real validated ledger, the current public route remains `LifecycleLedger` followed by the O1 renderer; this page's fixture is not a substitute for that provenance path.

## SPR04 and O2 status

SPR04/SPR05 are parked in the current sprint record. The SPR04 interface-freeze note proposes computed evidence and obligation views, but those interfaces are not implemented in verified `origin/main`. Freshness and current-use policy are also unavailable. Do not treat proposal names or draft schemas as shipped API. O2 remains incomplete for live filtering, graph exploration, configuration comparison, and explicit cross-environment navigation. This page is a bounded static inspection slice, not completion of those gates.

## Integrated candidate

A frame exported with an owner-supplied ledger opens both the original O1 report and the separate trace filters on that same validated snapshot. Each environment grouping and actor identity comes from O1. A catalog export supplies no association between a ledger and registry. Model sessions can expose a host-bound, zero-argument call to `inspect_actor_task_activity` for one authorized actor and compiled task. It returns event metadata only. End-to-end host registration, additional qualified environments, live updates and per-model geometric calibration remain open.

### One actor using both frames

A deterministic two-call integration test uses the production model invocation authority on a synthetic notes task. On its second turn the recorded selector reads the task-visible `write_note` declaration, inspects its own attributed history, and proposes a note containing the previous completion event ID. Reopening the ledger recovers that exact raw proposal. This checks the information path and persistence without writing a note. The selector is scripted. A live planner’s tool use, the usefulness of its decision and the registration of those tools on a deployed host still require separate evidence.

Run `python -m pytest -q tests/test_observatory.py -k recorded_actor_uses` from the checkout. To check an owner-verified local Watson tunnel independently, run `python docs/research/o2-nao-atlas/watson_smoke.py` from the process that has the tunnel and privately provisioned inference credential. It expects the documented unauthenticated challenge, authenticated model listing and one exact Chat Completions reply. It makes at most one chat request. A successful transport check would establish neither an actor trace nor an activation capture. Consult the [Watson terminal selector](https://github.com/ieverythng/zerotier-llm-proxy/blob/1bbf4f03beb8b881c28990cf3f83b7966bf74ac9/docs/local-model-launcher-tui.md) and [gateway routes](https://github.com/ieverythng/zerotier-llm-proxy/blob/1bbf4f03beb8b881c28990cf3f83b7966bf74ac9/local_stack/gateway.py).

Once the tunnel and private token are ready, the optional `python docs/research/o2-nao-atlas/watson_history_trial.py` runs the smoke check and then at most two further chat requests. It gives Inkling a synthetic task-visible object, handles only an exact `my_activity` query, and checks whether the next answer names the correct recorded completion. The UAH ledger contains the synthetic seed invocation. The live requests are external behavioral observations and are not recorded as kernel-issued leases or model invocations. A production session still needs the trusted host registration. The trial uses the developer checkout and its existing fixture.

## Promotion and host acceptance

SPR-12 delivers a read-only exporter callable from an installed UAH wheel after
the offline Atlas merges. Its inputs are an explicit frame ID and revision, a
validated owner registry snapshot, and an optional independently validated O1
ledger snapshot. An unmeasured frame still gets composition and declared effects,
with coordinates marked unavailable. Run from outside the checkout with two frames that reuse an
object ID, the recorded no-effect O1 trace, and a malformed catalog control.
Check frame identity, O1 status, rejection of contradictory catalog links, and
unchanged source bytes. The export must work with networking disabled and
without research dependencies.

Qualify live host registration separately. A trusted host binds the compiled
task, authorized actor, and ledger before giving the model its zero-argument
`my_activity` tool. Bind object inspection to the same compiled task. Use two actors on synthetic
tasks in different frames. Give the same object ID different declared effects
in each frame, and use distinct completion IDs. Give each actor a prompt that requires the newest completion without
including its ID in the prompt. Capture the tool request and response, the
subsequent proposal, and ledger replay. Pass only when both actors request the
tool, receive only their own scoped events, see the correct declaration through object
inspection, choose the right completion, and produce the same proposal on replay. Reject a caller-supplied actor or task argument,
deny foreign task and frame access, and reject a foreign completion. Record the deployed host version, model revision,
frame and registry versions, and the non-secret trace and invocation IDs. Check
that no operation dispatches. A transport smoke test and the direct Watson
behavioral script are controls ahead of this run. The deployed two-actor test
still needs a host-side runner and authorized endpoint.
