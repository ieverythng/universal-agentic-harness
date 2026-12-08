# Explicit derived task context without a second history authority

**Status: Proposed engineering contract, not production policy approval.**

Task originals remain independently retained by the existing lifecycle ledger and
configured source owners. A TaskHistory is a selection manifest, a ContextArtifact
is a derivative, and PreparedContext joins those values with the exact compiled
presentation. Keeping preparation/restoration explicit avoids silently changing
PromptSourceSet identity or making a derivative an original authority.

## Interface and compatibility

The existing ConfiguredPromptSourceOwner owns prepare_context and restore_context;
ModelInvocationAuthority.invoke accepts the optional coherent context value.
Causal selection and concrete artifact validation live in the cohesive
ab_harness.task_context module. Trusted immutable per-source-key startup
configuration explicitly enables required context; a missing enabled policy
refuses rather than downgrading. No production policy is installed. Explicit
fixture policy demonstrates mechanics only; missing real policy rows remain
unqualified, not guessed approval, disclosure, revocation, retention or capacity.

Static compilation, source issuance and all v1 identities remain unchanged.
Context-bearing compiled prompts and requests use explicit v2 schemas; the new
prompt context_ids field contains only opaque manifest/artifact identities.
System protocol, admitted projection, obligations and output schemas are unchanged.
Derived content is advisory finite canonical JSON, never effect evidence or raw
HTTP fidelity. Provider-visible requests contain permitted current-task originals
and opaque identities, not the global watermark or foreign-task inventory.

## Original custody and capacity

This mechanism introduces no store, artifact journal, index, archival policy or
original-source replacement. Preparation returns immutable values without writes.
The existing recorded invocation request retains its exact derived compiled
presentation, under the same existing request retention mechanism; it does not
persist a new global custody envelope. Restore requires caller-retained manifest
and artifact values plus independently retained original ledger/source bytes.
Hashes are integrity identities, not issuer authentication or permission.

Causal group identities bind environment/task/trace, a typed model-invocation or
domain-operation family, its actual actor-run or execution-lease instance, and the
exact original invocation/operation ID. The derived group ID is a canonical
content hash of that tagged identity; original IDs/references are unchanged.
Independent families cannot share completion state merely because raw IDs match.

Every current-task event kind needs an explicit trusted rule. Its negative flag
acknowledges retention of intrinsic negatives; it cannot supply source truth. An
authentic within_budget timeout observation is not negative, even with that family
acknowledgment enabled; timed_out is negative. Actual succeeded=False, typed
failures, cancellations and rejections still require mandatory eligible negative
retention or refusal. Rules cannot turn known negatives into positive facts; intrinsic
causal associations and pending obligations cannot be omitted by classification.
Missing mandatory/disclosable originals, partial causal groups and insufficient
mandatory capacity refuse before new model work. Capacity measures exact canonical
compiled-prompt UTF-8 bytes, with an exact leased context-window binding; it is not
a tokenizer or provider-window qualification. Optional originals are omitted in
reverse ledger order with explicit capacity reasons. All originals remain intact.

## Publication and restore

The source owner verifies the complete dense GLOBAL committed prefix before
filtering by environment/task/trace and explicit consumer actor/frame/role.
Identity binds the original hashes, causal references, verified nested baseline
source closure, lease, supplied code/schema/configuration/policy references, and
actual sequence/event/commit watermark. No environment-profile content hash is
invented where that owner has not issued one.

The existing ledger lock/reload/reduce/append/fsync critical section receives a
private ModelInvocation command. It passes its already-loaded detached global
prefix privately to the source owner, never rereading the ledger under its lock.
Revalidation compares the complete prepared prefix and fixed owner configuration
before BOTH budget-exhaustion facts and budget-grant/start expansion. ANY suffix
refuses; a new budget sequence cannot revive old context. No public generic writer
or transaction seam is added. Invocation-start commit is the only linearization
point; post-start/pre-wire and in-flight cancellation are not promised. External
mutable hot-swap/revocation needs an owner protocol and remains unsupported.

Read-only preparation/restoration may inspect the exact still-held lease of a
ready or invoking actor, including its original pending call. This grants no
readiness or invocation permission: new invocation admission retains its existing
ready-only, outstanding/reentry and atomic reducer fences. After completion a
pending view is stale for current use until fresh preparation.

Restore verifies a retained complete historical prefix and deterministically
reproduces identical IDs; it creates no attempt and resets no budgets. Current use
is checked separately against the entire live prefix. Completed invocation-ID
replay precedes context/source lookup, and outstanding invocation IDs remain
fenced. As-of inspection is retrospective, not leakage-free replay or rollback.

## Trade-off

Explicit coherent preparation adds one caller value and conservatively invalidates
on unrelated global writes. In exchange it keeps settled source identity intact,
concentrates verification and selection behind a small interface, and avoids a
public selector/deriver/resolver framework or second lifecycle authority. This
proposal establishes neither deployment policy nor H0/H1/O1/H2 gate closure.
