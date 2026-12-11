# `place_object` child coverage

## Pinned owner input

The authoritative input is the archived NAO owner commit `81b14ef1fa5fc795f46aad90f022e8fbd38e2472`, file `docs/architecture/ab_registry_input.json`, SHA-256 `d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460`. It is byte-identical to the owner registry pinned in the NAO checkout. The source tree was read only.

The existing preview chain is v1.0 `d281dca5…`, v1.1 after `bring-object-ab2.patch` `640fb858…`, and v1.2 after `inspect-area-ab2.patch` `0b0ae7d06defb869e5a2e1795e85b4e0008e2e4834655443fe68b6b9d48846df`. [The new patch](place-object-children.patch) applies after v1.2 and yields SHA-256 `5f9804a2eedeb3a8f2ca3b0a74d773cfbdbdc837adc538476d2163484c9373e1` (50 entries). It adds three records without changing either parent record.

## Exact unresolved references

| Parent | Native `decomposes_to` IDs | Missing in v1.2 |
| --- | --- | --- |
| `place_object` | `verify_object_held`, `resolve_destination_reference`, `dispatch_place_control`, `verify_evidence_payload` | First three; `verify_evidence_payload` is declared |
| `navigate_to` | `resolve_navigation_goal`, `validate_navigation_request`, `estimate_navigation_path`, `dispatch_navigation_control`, `verify_evidence_payload` | None; all five are declared |

`validate_reachability` is also unresolved in this owner registry, but it is referenced by `pick_object`, not `place_object` or `navigate_to`. It is deliberately excluded from this patch.

## Proposed metadata records

The patch adds only three AB0 `primitive` records. Each is marked `implementation_status: proposal` and `metadata.runtime_callable: false`. It adds no executable binding, owner package, transport contract, or observable-success claim.

- `verify_object_held` is bounded to the fake result path. The parent declares the held-object precondition and `no_held_object` failure. The fake skill has a configured result mode for that failure; it does not prove the robot's physical holding state.
- `resolve_destination_reference` records the fake skill's destination selection and validation seam. The owner declares `destination` as required, accepts destination aliases, and distinguishes unavailable or invalid support outcomes. The metadata does not claim live-world grounding.
- `dispatch_place_control` records the configured **fake** placement action handoff. The pinned action server and orchestrator configure `/skill/fake/place_object`; the fake result path marks success as simulated. The record asserts no physical placement effect and remains non-callable.

These are candidate catalog descriptions, not an owner registry release or evidence that a UAH runtime can invoke the records. An owner review may reject or narrow any proposal without affecting the source registry.

## Frozen MiniLM coverage

The existing Atlas study (`study_sha256: 30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d`) pairs exact IDs. Both parents occur in its 36 measured object records. `place_object` has one measured child out of four references (`verify_evidence_payload`, 1/4); none of its three missing child IDs has a stored embedding. `navigate_to` has five measured children out of five references (5/5). These are coverage counts for the frozen text study, not execution or effect evidence.

The original study includes no vectors for the three proposed AB0 records. The separate revision run below projects their new text vectors on the original axes and retains the original reference graph.

## Repeating the comparison with all four placement children

The [revision encodings](revision-encodings.json) include all three proposed child descriptions. The [comparison](check_placement_mix.py) keeps the original 36 graph sites and holds out each category in turn. Both columns use the same 25% child contribution and refit the alignment on each fold's calibration objects.

| Error in original graph units | Previously available children | Including the three proposals |
| --- | ---: | ---: |
| `place_object` in the held-out manipulation fold | 0.711 | 0.396 |
| Manipulation RMS (3 objects) | 0.656 | 0.561 |
| Pooled RMS (36 objects) | 2.022 | 2.038 |

Text alone scored 0.534 on manipulation. Completing placement's child descriptions recovered much of the initial loss. In other folds the changed parent can enter calibration and move the fitted map, which explains how pooled error can rise while placement improves. The new primitives contribute descriptions only. Their graph positions in the separately recomputed proposal layout use a different coordinate basis. A residual for a new primitive requires a common fitted basis and an explicit evaluation split. Run `python check_placement_mix.py` in the same environment as the child-mix audit.

## Qualification boundary and application

The pinned `place_object` owner record is `implementation_status: fake`, `is_fake: true`, and maps to `fake_skills.place_object`. Evidence is confined to the fake implementation at `src/fake_skills/fake_skills/skills/place_object.py`, its fake action endpoint in `src/fake_skills/fake_skills/action_server.py`, and the endpoint selection in `src/nao_orchestrator/nao_orchestrator/orchestrator.py`. Its fake result reports `simulated: true`. The candidate records remain proposals and non-callable. No positive nonsynthetic run, physical effect, H2 parity, or owner qualification follows from their presence.

To reproduce in a disposable copy of the Workbench registry, first apply `bring-object-ab2.patch`, then `inspect-area-ab2.patch`, verify v1.2 SHA-256 above, and apply the candidate patch from the Workbench repository root:

```sh
patch_file=/absolute/path/to/o2-nao-atlas/place-object-children.patch
patch -p1 --dry-run -i "$patch_file"
patch -p1 -i "$patch_file"
```

The candidate patch was applied to a temporary copy of the pinned owner bytes after both prior patches. The resulting JSON was parsed, the `place_object` and `navigate_to` records were checked for structural equality with v1.2, and all three added records were checked for AB0, `primitive`, and `runtime_callable: false`. No other files in this candidate worktree were written in this scope. No staging or publication was performed.
