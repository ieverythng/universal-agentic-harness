<!-- Local planning scaffold; not a published product change. -->

Planning checkout: `codex/sprint-04-evidence-observatory` at `eddfa6d28ebcc6f2967c0568a6ed2d29eccf665e` (main).
Predecessors must be reviewed, human-merged and this branch rebased/refrozen
before implementation. This checkout does not contain unmerged PR1 source.
Reviewed brief: [SPR-04](/home/juanbeck/universal-agentic-harness/docs/plans/pr-sprints/SPR-04-owner-evidence-and-observatory.md); documentation approval and exact
source identity are recorded in `PLANNING-RECEIPT.json`.

# SPR-04: owner-evidence closure and advisory Observatory projection

Status: `planning-only`; readiness: `blocked_predecessors`.
Target repository: Universal Agentic Harness (UAH).
Proposed branch: `codex/sprint-04-evidence-observatory`.
Future worktree key: `sprint-04-evidence-observatory`.
Gate: H0/H1 owner-evidence and O1 inspection, prerequisite to H2 parity.
Delivery crosswalk: complete Python H2 v0.5; native H2.1 v0.6; H3 increments
v0.7 through full Workbench integration at v1.0; H4 v1.5; H5+ unassigned.
These are target versions, not qualification, release tags or measured results.

## Entry and custody

Blocked on independently approved, human-merged PR1 and PR2, then SPR-02 and
SPR-03. A planning scaffold may exist earlier but remains blocked. After those
merges the parent reverifies actual main, records the exact revision and
rebases/reviews changed assumptions before implementation. Inspected
dirty source is evidence, not accepted source closure or permission to copy it.
DEV owns this one evidence/projection PR and independent-review coordination.
GRILL owns unresolved policy decisions through the branch parent. Human shared
staging, commit and push authority remains unchanged.

Runtime ownership: the environment owner issues effect evidence; deterministic
acceptance evaluates frozen obligations; `LifecycleLedger` validates/replays
their recorded lineage. O1 only projects and renders these facts. Compiler
context, model statements and Workbench candidates cannot issue evidence.

## Frozen evidence and inspected bytes

Inspected UAH HEAD: `0fd09174e95c536b44bcc22bace8f462cf5b58de` plus selected
dirty source. Reuse the [approved October 17 dossier](/home/juanbeck/universal-agentic-harness/docs/artifacts/research/2026-10-17_uah_history_recovery_workbench_evaluation_and_nao_seams.md),
SHA-256 `71507e55c42f045fa50dcc35f6318c42e864a19f18fc7e23590b369b616cf796`.
The [O1 contract](/home/juanbeck/universal-agentic-harness/docs/architecture/observatory_contract.md),
[foundation](/home/juanbeck/universal-agentic-harness/docs/architecture/universal_agentic_harness_foundation.md),
`CONTEXT.md`, masterplan and development log govern current owner boundaries.
The dossier's historical version map is superseded by the crosswalk above.

| Source path / owner | Inspected SHA-256 |
| --- | --- |
| `src/ab_harness/environment.py`, result/evidence issuer | `9fd718a1d663dcc2bfe844a4b289f4191aaa90f520fe36215df5331e52047248` |
| `src/ab_harness/acceptance.py`, obligation evaluator | `0d26d594f073ef1fc89061703b3149ce670ac8b3e58350d10b15e9f66961ac4a` |
| `src/ab_harness/lifecycle.py`, recording/replay owner | `c6876a51762a194c7cdc69b223a5cc57e8e2ca014f7601817749c90860b62b97` |
| `src/ab_harness/observatory.py`, advisory projection | `d63bcd3dd465019f04cc19ef0a8a84101e747491211426a6a159e484ad5ab13d` |

Existing results and normalized evidence are separate artifacts; replay binds
receipt/admission/object/binding/owner lineage. Required-effect rejection,
suspension and best-effort deficit exist. Complete stale-evidence and
false-completion policy, configuration comparison and O1 exit remain open.

## Interface and finite TODOs

1. Freeze one public accepted lifecycle and one required-effect counterexample
   through ingress, proposal, both admission gates, lease-only fake owner,
   evidence decision, task acceptance, ledger reopen and O1 rendering.
2. Inventory the exact owner evidence/output contracts delivered by SPR-02.
   Validate evidence identity and the recorded admission, operation, binding,
   environment activation and semantic-owner joins at the existing crossing.
   Preserve `ExecutionReceipt`, `EvidenceDecision` and typed rejection ownership.
3. Keep evidence refusal distinct from terminal task rejection. Evaluate only
   the compiled required/best-effort obligations and declared failure policy;
   ensure terminal acceptance names the complete recorded evidence set.
   No model, summary or successful handler return alone closes an obligation.
4. Complete the corresponding read-only O1 cards and causal links using
   `project_observatory` and `render_observatory`: native result, normalized
   evidence, rejection, required/pending/deficit obligations and terminal state.
   Show unavailable facts as unavailable, not inferred success or zero cost.
5. Expose SPR-03 current-task original/context references and their watermark
   where present, with explicit source/derived labels. Initial model-facing
   retrieval stays current-task-only; operator views do not expand model scope.
6. Preserve accepted temporary rejection of requested `measured`/`reviewed`
   provenance labels, including empty inputs. Validated ledger data is recorded
   provenance, not evaluator or independent-review attestation. No silent label
   downgrade or global label inheritance from a qualified subset.
7. Apply stale/false-completion cases only against an already owner-approved
   frozen policy. If the predecessor leaves that policy unresolved, retain a
   named blocked qualification row and deliver only supported evidence/O1 work.
   Do not invent a freshness threshold, evidence issuer or post-terminal family.

## Public end-to-end red, control and restart cases

| Case | Expected outcome |
| --- | --- |
| Lease-only fake owner supplies valid required effects | Recorded evidence closes exact obligations; acceptance is `accepted`; O1 agrees after reload. |
| Valid best-effort shortfall with required effects satisfied | `accepted_with_deficit`; deficit remains visible in replay/O1, not erased as full success. |
| Missing required evidence under nonterminal policy | `suspended`, pending obligation retained; no terminal success. |
| Valid negative owner evidence under terminal failure policy | `rejected`; O1 separates terminal acceptance from the operation's evidence failure stage. |
| Model/summary says complete, but required evidence is absent | No effect evidence is fabricated; task cannot become accepted. |
| Foreign operation/binding/activation/owner or altered nested receipt | Reject at the existing evidence/replay crossing; no accepted receipt or success upgrade. |
| Acceptance omits recorded evidence or references unrecorded evidence | Reject append; original ledger prefix remains unchanged. |
| Same events rendered repeatedly, then after close/reopen | Same identities, status and obligation sets; zero ledger writes, provider calls or handler invocations from O1. |
| Current-task retrieval alongside another task's artifacts | No foreign-task source reaches model-facing retrieval; explicit task/trace joins remain intact. |
| Requested measured/reviewed labels on ledger, raw and empty inputs | Unsupported request rejects, never silently downgrades or relabels as qualified. |

Stale-evidence and policy-specific false-completion cases require exact frozen
owner oracles before execution; a missing fixture/policy is a blocker, not a pass.
HTML rendering must escape untrusted source content and retain inert graph data.

## Acceptance, checks and stop condition

One PR deepens evidence closure and its matching advisory projection, not a new
evidence service. Expected allowlist: `environment.py`, `acceptance.py`, narrowly
`lifecycle.py`, `observatory.py`, existing public evidence/ledger/O1 tests and
required synchronized owner docs. Source changes need demonstrated missing
behavior; already-passing controls do not justify a speculative rewrite.
Run focused public red/control/restart scenarios, evidence/acceptance/ledger/O1
tests, package-boundary checks, renderer `--check`, `git diff --check` and isolated
`./scripts/run_precommit.sh`. Avoid redundant helper tests and retain equivalent
failure-mode evidence before any consolidation. Follow `REVIEW.md`, including
applicable second different-model authority review; retain manifests/receipts.
Stop after one approved unit. This is not complete O1/H1/H2 qualification.

## Unknowns, exclusions and rollback

Source-pinned owner freshness/current-use policy and full failure fixtures may
remain blocked. Route changed requirements upward instead of granting O1 policy
authority. No evaluator/review receipt schema, writable Observatory, vector
retrieval, cross-task model scope, live runtime/robot, late terminal event family,
automatic recovery or performance claim. H3 BASE excludes entropy search and
crystallization; H4/H5 remain separately gated. Rollback disables the added view
or human-reverts the exact reviewed unit without deleting evidence, editing past
ledger bytes, changing accepted outcomes or resetting the human worktree.
