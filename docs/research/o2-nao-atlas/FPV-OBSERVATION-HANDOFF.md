# FPV-FAF frame intake for Observatory

The FPV product snapshot is `ddd86ed002a8f9cd097b3a6434933438b64d270d`. Its separate coordination snapshot is `20901db1d7b1c6ea0e95ad26ced4c36437bef70e`. Both matched the remote references on 4 December 2026. The registered FPV GRILL chat was unreachable from the UAH host. The following is a source-based intake awaiting confirmation from that owner.

| Owner reference | Use in O2 |
| --- | --- |
| [Design diagram index](https://github.com/ieverythng/fpv-faf/blob/ddd86ed002a8f9cd097b3a6434933438b64d270d/docs/architecture/diagram-reference.md) | Identify which system owns a record. A diagram does not register an AB object. |
| [Mode contracts](https://github.com/ieverythng/fpv-faf/blob/ddd86ed002a8f9cd097b3a6434933438b64d270d/docs/architecture/mission-mode-contracts.md) and [ROS graph](https://github.com/ieverythng/fpv-faf/blob/ddd86ed002a8f9cd097b3a6434933438b64d270d/docs/architecture/ros-flight-graph.md) | Distinguish a proposed mode or node from an observed run and an owner-issued fact. |
| [Recorded project status](https://github.com/ieverythng/fpv-faf/blob/ddd86ed002a8f9cd097b3a6434933438b64d270d/docs/project-state/current-state.md) and [environment handoff](https://github.com/ieverythng/fpv-faf/blob/20901db1d7b1c6ea0e95ad26ced4c36437bef70e/docs/coordination/env-design-2026-11-26.md) | Separate evidence from a synthetic replay, simulator readiness and physical observation. Retain unknown fields. |
| [Consumer cancellation handoff](https://github.com/ieverythng/fpv-faf/blob/20901db1d7b1c6ea0e95ad26ced4c36437bef70e/docs/coordination/uah-active-cancellation-handoff.md) | Keep request, acknowledgement, terminal settlement and subsequent admission distinct across replay. |

## First owner-supplied example

Use a read-only, disarmed or synthetic telemetry example. Request a pinned registry with explicit object IDs, a named AB frame, directed composition, owners and declared observation effects. Request one redacted ledger snapshot with the recorded environment, task and actor identities. Include its clock source, observation freshness, units, unknowns and the provenance of any terminal observation. The human-facing catalog exporter accepts the registry and optionally renders a separate O1 report from a UAH ledger. Rendering those side by side does not establish that they came from the same run.

The owner should identify which declarations and ROS observations are implemented on the chosen revision, which are design only, and which fields a particular agent may inspect. In particular, an acknowledgement cannot fill a missing settlement field. A sensor topic, description embedding or drawn surface supplies no binding or authority. No FPV registry, actor-to-task attribution, measured model coordinates or qualified flight behavior is asserted by this handoff.

## P1b archive-inspection draft

PR 2 is open on `codex/p1b-fake-owner-contract`. At the checked head, `d610797ba2326244d43d63802f26c2e2b223de63`, its one changed file is a preparation note. The branch also contains diagram references and interface declarations. The note calls for source and receive times, frame identity, a reset generation, explicit uncertainty, and a distinction between acknowledgement and terminal evidence. These are suitable subjects for inspecting an archive. A mission mode alone supplies neither a decomposition nor proof of an effect. [Pinned preparation note](https://github.com/ieverythng/fpv-faf/blob/d610797ba2326244d43d63802f26c2e2b223de63/docs/plans/p1b-fake-owner-preparation.md)

[Open the draft catalog](fpv-archive-preview/index.html). In the proposed `fpv_archive_review` frame, five AB0 records describe fields to read. Two AB1 groups assemble capture provenance and settlement history. An AB2 report groups those two inspections. These names and levels are UAH design proposals. The [source registry](fpv-observation-registry.json) has eight non-callable declarations, no bindings and no measurements. It represents offline archive inspection. The owner-reviewed flight frame, a recorded FPV trace, and any policy-model Atlas remain separate deliverables.

The preview was produced with `python docs/research/o2-nao-atlas/export_frame.py docs/research/o2-nao-atlas/fpv-observation-registry.json --frame-id fpv_archive_review:proposal_v0.1 --out <unused-directory>`. Compare that directory’s two files with the checked-in preview to verify reproduction.
