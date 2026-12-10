<!-- Local planning scaffold; not a published product change. -->

Planning checkout: `codex/sprint-03-task-history` at `eddfa6d28ebcc6f2967c0568a6ed2d29eccf665e` (main).
Predecessors must be reviewed, human-merged and this branch rebased/refrozen
before implementation. This checkout does not contain unmerged PR1 source.
Reviewed brief: [SPR-03](/home/juanbeck/universal-agentic-harness/docs/plans/pr-sprints/SPR-03-task-history-and-compiler-context.md); documentation approval and exact
source identity are recorded in `PLANNING-RECEIPT.json`.

# SPR-03: task-local originals and compiler-owned context

Status: `planning-only`; readiness: `blocked_predecessors`.
Target repository: Universal Agentic Harness (UAH).
Proposed branch: `codex/sprint-03-task-history`.
Future worktree key: `sprint-03-task-history`.
Gate: H1 durable task-context mechanics supporting H2 and later H3 retrieval.
Delivery crosswalk: H2 v0.5 is complete Python planner parity; native H2.1 v0.6;
H3 increments v0.7 through full Workbench integration at v1.0; H4 v1.5;
H5+ versions unassigned. Targets do not establish completed gates or tags.

## Entry and custody

Blocked on independently approved, human-merged PR1 and PR2, then SPR-01 and
SPR-02. Provision only from verified actual main after predecessor merges;
record its revision and rebase/review changed source closure before work.
The selected dirty planning snapshot is not an accepted implementation base.
DEV owns this one compiler-context PR and independent-review coordination.
GRILL receives new decisions through the branch parent. The human retains
staging, commit and push authority; this brief grants none.

Runtime ownership remains with `ConfiguredPromptSourceOwner` and
`PromptCompiler` for eligible inputs and derived context, and `LifecycleLedger`
for causal facts and references. Observatory supplies read-only projections.
No second history authority, writable task registry or generic memory runtime.

## Frozen evidence and inspected bytes

UAH inspected HEAD: `0fd09174e95c536b44bcc22bace8f462cf5b58de` plus selected
dirty bytes. The [approved October 17 dossier](/home/juanbeck/universal-agentic-harness/docs/artifacts/research/2026-10-17_uah_history_recovery_workbench_evaluation_and_nao_seams.md)
has SHA-256 `71507e55c42f045fa50dcc35f6318c42e864a19f18fc7e23590b369b616cf796`.
Its task-local originals section and selected-byte manifest are the baseline,
not its superseded delivery-version map. Governing direction is in the
[foundation](/home/juanbeck/universal-agentic-harness/docs/architecture/universal_agentic_harness_foundation.md),
[O1 contract](/home/juanbeck/universal-agentic-harness/docs/architecture/observatory_contract.md) and `CONTEXT.md`.

| Source path / owner | Inspected SHA-256 |
| --- | --- |
| `src/ab_harness/prompt_compiler.py`, compiler/source owner | `3332f685d50cc29b49a8584257904b5a066b6a579f5002ed84b6c0da98f4df2a` |
| `src/ab_harness/model_invocation.py`, invocation owner | `b1d357b5a1126b80f3614e37f139e0ccdcc85b5d912fa2c5ef48034135490f02` |
| `src/ab_harness/lifecycle.py`, ledger/reducer | `c6876a51762a194c7cdc69b223a5cc57e8e2ca014f7601817749c90860b62b97` |
| `src/ab_harness/observatory.py`, read-only projector | `d63bcd3dd465019f04cc19ef0a8a84101e747491211426a6a159e484ad5ab13d` |

Current exact source issuance and completed-invocation replay already exist.
Dynamic working-history selection and a complete local artifact subsystem do
not. `RawModelOutput` retains canonical finite JSON, not raw HTTP fidelity.
Reverify bytes on actual main; do not repair settled source issuance again.

## Interface and finite TODOs

1. Freeze one public task scenario spanning admitted ingress, retained source
   observations, read-only current-task projection, compiler and fake invocation.
   Reuse existing public fixtures rather than adding helper-level test matrices.
2. Deepen the existing compiler/source-owner seam with a minimal immutable
   selection manifest and derived context artifact. Keep selection internals
   private; no new general-purpose Adapter is justified by this one consumer.
3. Bind environment/task/trace, explicit actor/frame/role eligibility, exact
   original hashes and causal references, code/schema/configuration closure,
   policy revision and a complete-commit sequence plus event/commit watermark.
   Record selected, omitted and unavailable sources, pending call/result groups,
   negative observations and mandatory-context overflow outcomes explicitly.
4. Retain task-local request/response/tool originals independently of transformed
   context under the accepted retention/source policy. Use ledger-owned causal
   references; do not turn an artifact index into a second lifecycle journal.
   New storage or retention policy is not authorized by this brief.
5. Compile and verify a new immutable context artifact from eligible originals.
   Fence publication against newer accepted inputs: preserve the suffix or
   deterministically recompile. Never let a stale summary erase cancellation,
   an unresolved call, revoked eligibility or negative owner observations.
6. Restore by verifying originals, manifest, watermark and exact policy, then
   recompiling. Refuse missing mandatory sources, broken identities, split
   commits and insufficient mandatory capacity before any provider dispatch.
7. Preserve completed-ID replay before current source resolution and outstanding
   invocation fencing. Context reconstruction cannot silently create an attempt,
   reset budgets or widen the frozen task's admitted object projection.

## Public end-to-end red, control and restart cases

| Case | Expected outcome |
| --- | --- |
| Two interleaved tasks under one environment; request task A context | Only A-eligible originals enter model context; B content and references are absent. Ledger retains both tasks unchanged. |
| No compaction control versus deterministic derived context | Original hashes and ledger prefix are identical; manifest explains every omission; mandatory inputs remain available. No model-quality claim follows. |
| Pending tool call, then result or cancellation arrives during selection | Older candidate cannot replace the newer suffix. Recompile or refuse publication; pending/result association survives. |
| Identical proposal/task/evidence with opposite advisory summaries | Deterministic admission and acceptance outcomes remain identical. Summary cannot create execution or success authority. |
| Watermark bisects an atomic commit; timestamp-only cutoff | Reject selection, no context publication and zero provider calls. |
| Missing/modified original or wrong policy/source revision | Verification fails before invocation start/debit/dispatch; no invented recall or fallback to latest. |
| Mandatory context exceeds configured capacity | Explicit overflow/refusal, zero provider calls; no silent deletion of obligations or negative evidence. |
| Close/reopen ledger and reconstruct from pinned originals | Same canonical manifest/context identity for the same prefix and policy; no new invocation or effect. |
| Reopen completed invocation with sources unavailable | Existing recorded result replays under its original identity; provider call count unchanged. Outstanding invocation remains fenced. |

As-of inspection is read-only. A future prefix-only evaluation fork needs fresh
lineage and fake state; retained later context is retrospective, not leakage-free
replay. Neither operation rolls back a real environment.

## Acceptance, checks and stop condition

One PR contains the owner-local artifact/context mechanism and required public
tests/docs. Expected paths: `prompt_compiler.py`, narrowly `model_invocation.py`
and `lifecycle.py` only for necessary recorded references, existing
`tests/test_prompt_compiler.py`, `tests/test_model_invocation.py` and one coherent
integration scenario. Any artifact module must own real validation, not aliases.
Run public red/control/restart cases, focused compiler/invocation/ledger tests,
package-boundary tests, renderer `--check`, `git diff --check` and isolated
`./scripts/run_precommit.sh`. Preserve source-issuance and authority negatives.
Independent review follows `REVIEW.md`; authority-sensitive changes require the
applicable second different-model review. Retain exact source/patch hashes,
validation and review receipts. Stop after one approved unit, not H1/H2 closure.

## Unknowns, exclusions and rollback

Exact serialization and local resolver mechanics need a minimal implementation
design under settled ownership. If they require a new retention, disclosure or
source-authority decision, stop and return it upward; do not reopen policy here.
No cross-task model retrieval, vector database, learned summarizer, live model,
raw transport attestation, checkpoint adoption, entropy search, crystallization,
new writable store or performance claim. H3 BASE excludes entropy search and
crystallization. Rollback withdraws the derived-context feature or human-reverts
the exact reviewed unit, preserving originals, ledger bytes, strict replay and
the prior static compiler path. Never rewrite historical context as owner truth.
