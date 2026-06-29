# FreeCAD/OpenCASCADE Robustness Test Summary

Generated at: 2026-06-29T14:41:51

## Experiment Environment

- Project root: `E:\工业软件分析测试\dazuoye\tools\freecad-robustness`
- Execution mode: `quick`
- Python executable: `E:\??ҵ????????????\dazuoye\tools\FreeCAD\FreeCAD_1.1.1-Windows-x86_64-py311\bin\FreeCADCmd.exe`
- Platform: `Windows-10-10.0.26200`
- FreeCAD version: `1 1 1 20260414 (Git shallow) Unknown 2026/04/14 22:09:59 (HEAD detached at 0108fd4b4) 0108fd4b4850cc46e625b60e53cea7a7bbe69f8d`
- Environment note: WSL/Linux `freecadcmd` was not available in the host shell during setup; tests were run with the portable Windows `FreeCADCmd.exe` bundled under `tools/FreeCAD`.

## Project Directory Structure

```text
freecad-robustness/
  README.md
  materials/
  report/
    report_outline.md
    result_tables.md
    screenshot_checklist.md
    upgraded_report.md
  results/
    csv/
      baseline_boolean_boundary.csv
      baseline_exchange_once.csv
      baseline_geometry.csv
      differential_paths.csv
      feature_robustness.csv
      metamorphic_oracle.csv
      parametric_recompute.csv
      random_csg_fuzzing.csv
      roundtrip_degradation.csv
      topological_naming.csv
    exports/
      boolean_difference_step.step
      boolean_difference_stl.stl
      box_10_20_30_step.step
      box_10_20_30_stl.stl
      cylinder_r5_h20_step.step
      cylinder_r5_h20_stl.stl
      diff_A_step.step
      diff_B_step.step
      parametric_baseline_step.step
      parametric_baseline_stl.stl
      parametric_chamfer_distance_0_1_step.step
      parametric_chamfer_distance_0_1_stl.stl
      parametric_fillet_radius_0_2_step.step
      parametric_fillet_radius_0_2_stl.stl
      parametric_hole_radius_2_0_step.step
      parametric_hole_radius_2_0_stl.stl
      parametric_plate_length_32_0_step.step
      parametric_plate_length_32_0_stl.stl
      parametric_plate_thickness_4_0_step.step
      parametric_plate_thickness_4_0_stl.stl
      parametric_plate_width_18_0_step.step
      parametric_plate_width_18_0_stl.stl
      roundtrip_boolean_difference_step_r1.step
      roundtrip_boolean_difference_step_r2.step
      roundtrip_boolean_difference_step_r3.step
      roundtrip_boolean_difference_stl_r1.stl
      roundtrip_boolean_difference_stl_r2.stl
      roundtrip_boolean_difference_stl_r3.stl
      roundtrip_box_step_r1.step
      roundtrip_box_step_r2.step
      roundtrip_box_step_r3.step
      roundtrip_box_stl_r1.stl
      roundtrip_box_stl_r2.stl
      roundtrip_box_stl_r3.stl
      roundtrip_cylinder_step_r1.step
      roundtrip_cylinder_step_r2.step
      roundtrip_cylinder_step_r3.step
      roundtrip_cylinder_stl_r1.stl
      roundtrip_cylinder_stl_r2.stl
      roundtrip_cylinder_stl_r3.stl
      roundtrip_random_csg_reference_step_r1.step
      roundtrip_random_csg_reference_step_r2.step
      roundtrip_random_csg_reference_step_r3.step
      roundtrip_random_csg_reference_stl_r1.stl
      roundtrip_random_csg_reference_stl_r2.stl
      roundtrip_random_csg_reference_stl_r3.stl
      roundtrip_sphere_step_r1.step
      roundtrip_sphere_step_r2.step
      roundtrip_sphere_step_r3.step
      roundtrip_sphere_stl_r1.stl
      roundtrip_sphere_stl_r2.stl
      roundtrip_sphere_stl_r3.stl
      sphere_r6_step.step
      sphere_r6_stl.stl
    failure_cases/
      feature_robustness_chamfer_distance_5_1_20260629-144136.json
      feature_robustness_fillet_radius_5_1_20260629-144136.json
    fcstd/
      baseline_boolean_boundary.20260629-143758.FCBak
      baseline_boolean_boundary.FCStd
      baseline_exchange_once.20260629-143801.FCBak
      baseline_exchange_once.FCStd
      baseline_geometry.20260629-143758.FCBak
      baseline_geometry.FCStd
      feature_robustness.20260629-143802.FCBak
      feature_robustness.FCStd
      parametric_recompute.20260629-143802.FCBak
      parametric_recompute.FCStd
    logs/
      baseline_boolean_boundary.log
      baseline_exchange_once.log
      baseline_geometry.log
      differential_paths.log
      entry_debug.log
      feature_robustness.log
      metamorphic_oracle.log
      parametric_recompute.log
      random_csg_fuzzing.log
      roundtrip_degradation.log
      run_all_console_latest.log
      topological_naming.log
    summary/
      summary_report.md
  screenshots/
  scripts/
    run_all_tests.py
    baseline/
      __init__.py
      boolean_boundary.py
      exchange_once.py
      geometry_baseline.py
      __pycache__/
    common/
      __init__.py
      geometry_utils.py
      io_utils.py
      shape_metrics.py
      status_rules.py
      __pycache__/
    tests/
      __init__.py
      differential_paths.py
      feature_robustness.py
      metamorphic_oracle.py
      parametric_recompute.py
      random_csg_fuzzing.py
      roundtrip_degradation.py
      topological_naming.py
      __pycache__/
    __pycache__/
      run_all_tests.cpython-311.pyc
```

## Module Status Counts

| Module | Group | Rows | PASS | WARNING | FAIL | CRASH | CSV | Log |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| baseline_geometry | baseline | 6 | 6 | 0 | 0 | 0 | results\csv\baseline_geometry.csv | results\logs\baseline_geometry.log |
| baseline_boolean_boundary | baseline | 21 | 21 | 0 | 0 | 0 | results\csv\baseline_boolean_boundary.csv | results\logs\baseline_boolean_boundary.log |
| baseline_exchange_once | baseline | 8 | 8 | 0 | 0 | 0 | results\csv\baseline_exchange_once.csv | results\logs\baseline_exchange_once.log |
| feature_robustness | advanced | 12 | 10 | 0 | 1 | 1 | results\csv\feature_robustness.csv | results\logs\feature_robustness.log |
| parametric_recompute | advanced | 7 | 7 | 0 | 0 | 0 | results\csv\parametric_recompute.csv | results\logs\parametric_recompute.log |
| topological_naming | advanced | 21 | 21 | 0 | 0 | 0 | results\csv\topological_naming.csv | results\logs\topological_naming.log |
| metamorphic_oracle | advanced | 6 | 6 | 0 | 0 | 0 | results\csv\metamorphic_oracle.csv | results\logs\metamorphic_oracle.log |
| differential_paths | advanced | 5 | 5 | 0 | 0 | 0 | results\csv\differential_paths.csv | results\logs\differential_paths.log |
| random_csg_fuzzing | advanced | 30 | 30 | 0 | 0 | 0 | results\csv\random_csg_fuzzing.csv | results\logs\random_csg_fuzzing.log |
| roundtrip_degradation | advanced | 30 | 30 | 0 | 0 | 0 | results\csv\roundtrip_degradation.csv | results\logs\roundtrip_degradation.log |

Overall counts: PASS=144, WARNING=0, FAIL=1, CRASH=1

## Baseline Experiments

- `baseline_geometry`: basic box/cylinder/sphere and simple boolean correctness.
- `baseline_boolean_boundary`: cube boolean boundary offsets at 0, 2, 5, 9.999, 10, 10.001 and 15.
- `baseline_exchange_once`: one-pass STEP/STL export/import consistency.

## Advanced Modules

- `feature_robustness`: fillet, chamfer and hole parameter sweeps.
- `parametric_recompute`: plate + hole + fillet + chamfer rebuild sweeps, with STEP/STL export checks.
- `topological_naming`: Face index stability compared with geometric signature matching.
- `metamorphic_oracle`: rigid transform invariants and boolean algebra relations.
- `differential_paths`: direct, STEP round-trip, rotated and commutative construction path comparison.
- `random_csg_fuzzing`: fixed-seed random CSG generator.
- `roundtrip_degradation`: multi-round STEP/STL exchange degradation.

## Typical Failure Or Warning Cases

- `feature_robustness` / `fillet_radius_5_1`: `FAIL`; see CSV metrics for numeric mismatch
- `feature_robustness` / `chamfer_distance_5_1`: `CRASH`; OCCError('class StdFail_NotDone BRep_API: command not done')

## Generated Files

CSV files:
- `results\csv\baseline_boolean_boundary.csv`
- `results\csv\baseline_exchange_once.csv`
- `results\csv\baseline_geometry.csv`
- `results\csv\differential_paths.csv`
- `results\csv\feature_robustness.csv`
- `results\csv\metamorphic_oracle.csv`
- `results\csv\parametric_recompute.csv`
- `results\csv\random_csg_fuzzing.csv`
- `results\csv\roundtrip_degradation.csv`
- `results\csv\topological_naming.csv`

Log files:
- `results\logs\baseline_boolean_boundary.log`
- `results\logs\baseline_exchange_once.log`
- `results\logs\baseline_geometry.log`
- `results\logs\differential_paths.log`
- `results\logs\entry_debug.log`
- `results\logs\feature_robustness.log`
- `results\logs\metamorphic_oracle.log`
- `results\logs\parametric_recompute.log`
- `results\logs\random_csg_fuzzing.log`
- `results\logs\roundtrip_degradation.log`
- `results\logs\run_all_console_latest.log`
- `results\logs\topological_naming.log`

Exports and FCStd files:
- `results\exports\boolean_difference_step.step`
- `results\exports\boolean_difference_stl.stl`
- `results\exports\box_10_20_30_step.step`
- `results\exports\box_10_20_30_stl.stl`
- `results\exports\cylinder_r5_h20_step.step`
- `results\exports\cylinder_r5_h20_stl.stl`
- `results\exports\diff_A_step.step`
- `results\exports\diff_B_step.step`
- `results\exports\parametric_baseline_step.step`
- `results\exports\parametric_baseline_stl.stl`
- `results\exports\parametric_chamfer_distance_0_1_step.step`
- `results\exports\parametric_chamfer_distance_0_1_stl.stl`
- `results\exports\parametric_fillet_radius_0_2_step.step`
- `results\exports\parametric_fillet_radius_0_2_stl.stl`
- `results\exports\parametric_hole_radius_2_0_step.step`
- `results\exports\parametric_hole_radius_2_0_stl.stl`
- `results\exports\parametric_plate_length_32_0_step.step`
- `results\exports\parametric_plate_length_32_0_stl.stl`
- `results\exports\parametric_plate_thickness_4_0_step.step`
- `results\exports\parametric_plate_thickness_4_0_stl.stl`
- `results\exports\parametric_plate_width_18_0_step.step`
- `results\exports\parametric_plate_width_18_0_stl.stl`
- `results\exports\roundtrip_boolean_difference_step_r1.step`
- `results\exports\roundtrip_boolean_difference_step_r2.step`
- `results\exports\roundtrip_boolean_difference_step_r3.step`
- `results\exports\roundtrip_boolean_difference_stl_r1.stl`
- `results\exports\roundtrip_boolean_difference_stl_r2.stl`
- `results\exports\roundtrip_boolean_difference_stl_r3.stl`
- `results\exports\roundtrip_box_step_r1.step`
- `results\exports\roundtrip_box_step_r2.step`
- `results\exports\roundtrip_box_step_r3.step`
- `results\exports\roundtrip_box_stl_r1.stl`
- `results\exports\roundtrip_box_stl_r2.stl`
- `results\exports\roundtrip_box_stl_r3.stl`
- `results\exports\roundtrip_cylinder_step_r1.step`
- `results\exports\roundtrip_cylinder_step_r2.step`
- `results\exports\roundtrip_cylinder_step_r3.step`
- `results\exports\roundtrip_cylinder_stl_r1.stl`
- `results\exports\roundtrip_cylinder_stl_r2.stl`
- `results\exports\roundtrip_cylinder_stl_r3.stl`
- `results\exports\roundtrip_random_csg_reference_step_r1.step`
- `results\exports\roundtrip_random_csg_reference_step_r2.step`
- `results\exports\roundtrip_random_csg_reference_step_r3.step`
- `results\exports\roundtrip_random_csg_reference_stl_r1.stl`
- `results\exports\roundtrip_random_csg_reference_stl_r2.stl`
- `results\exports\roundtrip_random_csg_reference_stl_r3.stl`
- `results\exports\roundtrip_sphere_step_r1.step`
- `results\exports\roundtrip_sphere_step_r2.step`
- `results\exports\roundtrip_sphere_step_r3.step`
- `results\exports\roundtrip_sphere_stl_r1.stl`
- `results\exports\roundtrip_sphere_stl_r2.stl`
- `results\exports\roundtrip_sphere_stl_r3.stl`
- `results\exports\sphere_r6_step.step`
- `results\exports\sphere_r6_stl.stl`

Failure case JSON files:
- `results\failure_cases\feature_robustness_chamfer_distance_5_1_20260629-144136.json`
- `results\failure_cases\feature_robustness_fillet_radius_5_1_20260629-144136.json`

## API Availability And Degraded Implementations

- Linux/WSL `freecadcmd` was not available in this environment, so execution used the available Windows portable `FreeCADCmd.exe`.
- Standalone Part shapes do not expose persistent CAD feature names; `topological_naming` uses `FaceN` index labels plus geometric signatures as a measurable proxy.
- STL import is implemented through `Mesh.Mesh` plus `Part.Shape.makeShapeFromMesh`; curved surfaces may show discretization error and invalid-solid behavior, which is recorded rather than hidden.

## Screenshot Suggestions

- Capture the FCStd documents in `results/fcstd/` for baseline geometry, feature robustness and parametric recompute.
- Capture CSV tables showing status counts and a few failure-case JSON files.
- For the report, use STEP/STL round-trip plots or screenshots to discuss discretization differences.



**参考资料**

[1] FreeCAD 官方网站：https://www.freecad.org/

[2] FreeCAD GitHub Releases：https://github.com/FreeCAD/FreeCAD/releases

[3] FreeCAD Python API 文档：https://wiki.freecad.org/Power_users_hub

[4] OpenCASCADE Technology：https://dev.opencascade.org/

[5] 本项目输出文件：freecad-robustness/results/summary/summary_report.md

[6] 本项目 CSV 结果：freecad-robustness/results/csv/*.csv
