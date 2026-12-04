# Frozen O2 alignment residual check

This study measures how closely a single similarity transform maps MiniLM text positions to a three-dimensional layout of the NAO composition graph.

## Provenance and reproduction

Input HTML SHA-256: `6852286be701214e08d1419162cd980bf9d812640bc64924c529f1d23575fe70`.
Embedded JSON SHA-256: `30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d`.
Catalog SHA-256: `d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460`.
Workbench source: [e76ba7e catalog](https://github.com/juanbendek-aily/Neural-Wokbench/blob/e76ba7eafbd90f9ed239a65f741d2598ecd033cb/docs/neural_workbench/data/ab_registry_input.json).
NumPy 2.5.5; 36 pairs; fixed 24/12 split; seed 41; 256 null fits per convention.

```sh
python check_alignment.py index.html --registry ab_registry_input.json --markdown RESIDUAL-CHECK.md
```

Alternatively pass `--registry-repo PATH` to read the pinned catalog with Git; no checkout or ref is changed. The catalog hash is enforced. Only the inert study JSON is read; HTML/JS never executes. This script does not rerun the encoder or fit PCA.

## Fit convention

Rows are observations: `prediction = x @ R * s + t`. All means, covariance, scale and translation use calibration pairs only. O(3) allows reflection; SO(3) constrains determinant +1. Scale is nonnegative. RMS is sqrt(mean squared Euclidean point error), not coordinatewise RMSE.

A calibration-target-centroid prediction is the baseline. Relative held-out RMS is model test RMS divided by that baseline's test RMS. The reference graph includes the full component: this is held-out correspondence evaluation, not a new-node or unseen-graph experiment.

## Aggregate results

| Fit | det(R) | scale | Calibration RMS | Held-out RMS | Relative held-out RMS | RMS reduction vs centroid | Null median RMS | Diagnostic lower-tail fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| O3 | 1.000000 | 2.836494 | 1.868147 | 1.919987 | 0.926719 | 7.328% | 2.107383 | 0.003891 |
| SO3 | 1.000000 | 2.836494 | 1.868147 | 1.919987 | 0.926719 | 7.328% | 2.102597 | 0.003891 |

Centroid calibration/test RMS: 2.328844 / 2.071812 graph-layout units.

On this frozen basis the O(3) solution already has determinant +1, so the SO(3) constraint adds no error. The reflection control below confirms that the implementations do differ when reflection is required.

Both constrained fits are predeclared comparisons, not selection of a winner after viewing holdout outcomes. No unaligned-coordinate baseline is interpreted because the two bases have arbitrary origin, sign and scale.

## Null interpretation

Shuffle calibration target IDs only, refit on those corrupted training correspondences, and score against unchanged held-out pairs. The rank is `1 + count(null_RMS <= observed_RMS)`; the diagnostic plus-one tail fraction is rank/(B+1). These are alignment-destruction controls, not an exact/calibrated permutation significance test without an exchangeability argument. No multiplicity or confirmatory inference is claimed.

O3: rank 1/257; 0 null fits at most observed; null range 1.955734–2.313764.
Source-vs-target pairwise shape stress using the SAME training-fitted scale: calibration 0.553443; held-out 0.662619. Pairwise comparisons overlap and are not independent samples.
SO3: rank 1/257; 0 null fits at most observed; null range 1.959135–2.289505.
Source-vs-target pairwise shape stress using the SAME training-fitted scale: calibration 0.553443; held-out 0.662619. Pairwise comparisons overlap and are not independent samples.

## Stored values and controls

```json
{
  "stored": {
    "max_prediction_difference": 2.309627727403729e-06,
    "max_error_difference": 4.892626004915357e-05,
    "summary_differences": {
      "heldout": 5.194705448019477e-07,
      "fit": -2.4103554041587927e-08,
      "centroid": 8.547626340060788e-08,
      "sham": 8.649773475255529e-08
    },
    "max_sham_median_difference": 5.012635925116804e-05,
    "reproduces_at_embedded_precision": true
  },
  "graph": {
    "max_pairwise_difference": 9.392884177117367e-07,
    "directed_catalog_edges_match": true,
    "directed_edge_count": 54,
    "layout_vs_native_shortest_path_stress": 0.21113385678490457,
    "mds_spectrum": {
      "negative_eigenvalue_count": 12,
      "negative_absolute_mass_fraction": 0.12514879623238856,
      "top_three_positive_mass_fraction": 0.6973954440683442
    }
  },
  "synthetic": {
    "proper": {
      "O3": {
        "test_rms": 1.5717271207180635e-15,
        "determinant": 1.0000000000000007
      },
      "SO3": {
        "test_rms": 1.5717271207180635e-15,
        "determinant": 1.0000000000000007
      }
    },
    "reflection": {
      "O3": {
        "test_rms": 2.358625201685792e-15,
        "determinant": -1.0000000000000002
      },
      "SO3": {
        "test_rms": 4.050537668640962,
        "determinant": 1.0000000000000002
      }
    }
  },
  "basis_sign": {
    "O3_max_prediction_difference": 0.0,
    "SO3_test_rms_after_source_axis_flip": 2.155057718621692
  }
}
```

Stored PCs/graph/predictions are rounded to six decimals, residuals/null medians to four; tolerances are 1e-5 and 6e-5 respectively. This reproduces the rounded embedded study, not original hidden-state tensors. Both known proper-transform and reflection cases are tested on separate synthetic points; SO(3) must fail the reflection-only control. Both real fitted predictions preserve source pairwise distances up to their fitted uniform scale (max discrepancy <1e-10).

Graph reproduction compares pairwise distances rather than exact eigenvector signs. Catalog edges are undirected/unweighted for shortest paths and classical 3D MDS. Native directed composition/topology is not changed by that display. Negative eigenvalues mean the graph distances are not exactly Euclidean; three-axis truncation adds further distortion. The spectrum fractions and normalized stress above make these limits explicit. A visual region is not an empirical neural boundary.

PCA/MDS axis sign ambiguity makes the determinant basis-dependent. Flipping one display basis can interchange proper/reflected conventions without changing its intrinsic geometry. O(3) fitting is invariant to such basis sign changes; forcing SO(3) is a declared display restriction, not evidence of physical chirality or neural mismatch. Degenerate eigenspaces can also rotate without changing distances.

## Per-object deviations

Every distance below is in graph-layout coordinate units; normalized e/B is dimensionless with the SAME held-out centroid RMS B for all objects. It is not a percent of an object's own baseline, an effect error or a confidence interval.

| Object | Split | O(3) e | SO(3) e | O(3) e/B | SO(3) e/B | Centroid e | O(3) shuffled median e |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `/planner/dialogue_act` | train | 3.488772 | 3.488772 | 1.683922 | 1.683922 | 4.106613 | 4.141545 |
| `/scene/summary` | test | 2.832236 | 2.832236 | 1.367033 | 1.367033 | 3.614039 | 3.631351 |
| `bring_object` | train | 1.916123 | 1.916123 | 0.924854 | 0.924854 | 1.182385 | 1.321440 |
| `confirm_target_visibility` | test | 1.218783 | 1.218783 | 0.588269 | 0.588269 | 2.090082 | 2.143456 |
| `dispatch_attention_control` | train | 2.659438 | 2.659438 | 1.283629 | 1.283629 | 3.707411 | 3.710843 |
| `dispatch_motion_control` | train | 0.538634 | 0.538634 | 0.259982 | 0.259982 | 0.990147 | 1.088859 |
| `dispatch_navigation_control` | train | 2.145888 | 2.145888 | 1.035754 | 1.035754 | 2.436044 | 2.452540 |
| `dispatch_scan_motion` | test | 2.849166 | 2.849166 | 1.375205 | 1.375205 | 2.415134 | 2.457179 |
| `dispatch_walk_segment` | train | 1.069276 | 1.069276 | 0.516106 | 0.516106 | 1.620031 | 1.784800 |
| `emit_planner_dialogue_act` | test | 2.625101 | 2.625101 | 1.267055 | 1.267055 | 2.949841 | 2.953325 |
| `estimate_navigation_path` | train | 0.851127 | 0.851127 | 0.410813 | 0.410813 | 2.436044 | 2.517025 |
| `find_object` | test | 0.736473 | 0.736473 | 0.355473 | 0.355473 | 0.930574 | 1.002893 |
| `inspect_area` | train | 1.447363 | 1.447363 | 0.698597 | 0.698597 | 1.710079 | 1.805896 |
| `look_at` | train | 1.498741 | 1.498741 | 0.723396 | 0.723396 | 2.772818 | 2.799671 |
| `navigate_to` | test | 1.555111 | 1.555111 | 0.750604 | 0.750604 | 1.521758 | 1.540290 |
| `navigate_with_recovery` | test | 2.126751 | 2.126751 | 1.026517 | 1.026517 | 2.542651 | 2.547579 |
| `observe_attention_settled` | train | 2.279727 | 2.279727 | 1.100354 | 1.100354 | 3.707411 | 3.791279 |
| `observe_motion_settled` | train | 0.604382 | 0.604382 | 0.291717 | 0.291717 | 0.990147 | 1.064329 |
| `perform_motion` | train | 0.957908 | 0.957908 | 0.462353 | 0.462353 | 0.599675 | 0.882378 |
| `pick_object` | test | 0.766797 | 0.766797 | 0.370109 | 0.370109 | 0.139864 | 0.428715 |
| `place_object` | train | 1.474959 | 1.474959 | 0.711917 | 0.711917 | 0.838316 | 1.129120 |
| `prepare_grounded_summary` | train | 2.832287 | 2.832287 | 1.367058 | 1.367058 | 2.557906 | 2.596426 |
| `read_scene_summary` | train | 1.101822 | 1.101822 | 0.531815 | 0.531815 | 2.531663 | 2.657447 |
| `report_result` | test | 1.962140 | 1.962140 | 0.947065 | 0.947065 | 1.805000 | 1.811664 |
| `resolve_attention_target` | train | 2.815007 | 2.815007 | 1.358717 | 1.358717 | 3.707411 | 3.783393 |
| `resolve_navigation_goal` | train | 1.562379 | 1.562379 | 0.754112 | 0.754112 | 2.125940 | 2.153677 |
| `resolve_target_reference` | train | 2.389853 | 2.389853 | 1.153508 | 1.153508 | 1.396593 | 1.655950 |
| `scan` | train | 1.022000 | 1.022000 | 0.493288 | 0.493288 | 1.682223 | 1.909791 |
| `select_scan_pattern` | train | 1.663946 | 1.663946 | 0.803135 | 0.803135 | 2.415134 | 2.499496 |
| `validate_motion_payload` | train | 2.463327 | 2.463327 | 1.188972 | 1.188972 | 1.774464 | 1.853574 |
| `validate_navigation_request` | train | 1.250167 | 1.250167 | 0.603417 | 0.603417 | 2.746574 | 2.908358 |
| `verify_evidence_payload` | test | 1.081081 | 1.081081 | 0.521805 | 0.521805 | 0.581030 | 0.803742 |
| `wait_for_perception` | test | 2.468448 | 2.468448 | 1.191444 | 1.191444 | 2.415134 | 2.412800 |
| `walk_to` | train | 1.363685 | 1.363685 | 0.658208 | 0.658208 | 1.043432 | 1.178246 |
| `wave_at` | train | 1.571005 | 1.571005 | 0.758275 | 0.758275 | 1.634630 | 1.776977 |
| `wave_greet` | test | 0.732493 | 0.732493 | 0.353552 | 0.353552 | 0.670735 | 0.910342 |

## Scope limits

The frozen coordinates are 3D PCs of catalog-text MiniLM embeddings, not an acting-policy activation atlas. This check cannot establish skill usefulness, neural causality, ontology refinement, new AB objects or H2 qualification. The 12 holdout pairs are already known and this is a retrospective reproducibility audit, not fresh confirmatory evidence. All learned alignment parameters use the original calibration subset; no hand-tuning or new model inference occurred.
