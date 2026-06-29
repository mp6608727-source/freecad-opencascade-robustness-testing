# 关键结果表格

数据来源：

- `results/summary/summary_report.md`
- `results/csv/baseline_geometry.csv`
- `results/csv/baseline_boolean_boundary.csv`
- `results/csv/baseline_exchange_once.csv`
- `results/csv/feature_robustness.csv`
- `results/csv/parametric_recompute.csv`
- `results/csv/topological_naming.csv`
- `results/csv/metamorphic_oracle.csv`
- `results/csv/differential_paths.csv`
- `results/csv/random_csg_fuzzing.csv`
- `results/csv/roundtrip_degradation.csv`
- `results/failure_cases/*.json`

## 输出文件统计

| 输出类型 | 数量 | 目录 |
| --- | ---: | --- |
| CSV 文件 | 10 | `results/csv/` |
| 日志文件 | 11 | `results/logs/` |
| STEP/STL 导出文件 | 54 | `results/exports/` |
| FCStd 文件 | 10 | `results/fcstd/` |
| 失败案例 JSON | 2 | `results/failure_cases/` |
| 总结报告 | 1 | `results/summary/summary_report.md` |

## 模块统计表

| 模块 | 类型 | 用例数 | PASS | WARNING | FAIL | CRASH |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| baseline_geometry | baseline | 6 | 6 | 0 | 0 | 0 |
| baseline_boolean_boundary | baseline | 21 | 21 | 0 | 0 | 0 |
| baseline_exchange_once | baseline | 8 | 8 | 0 | 0 | 0 |
| feature_robustness | advanced | 12 | 10 | 0 | 1 | 1 |
| parametric_recompute | advanced | 7 | 7 | 0 | 0 | 0 |
| topological_naming | advanced | 21 | 21 | 0 | 0 | 0 |
| metamorphic_oracle | advanced | 6 | 6 | 0 | 0 | 0 |
| differential_paths | advanced | 5 | 5 | 0 | 0 | 0 |
| random_csg_fuzzing | advanced | 30 | 30 | 0 | 0 | 0 |
| roundtrip_degradation | advanced | 30 | 30 | 0 | 0 | 0 |

总体结果：

| PASS | WARNING | FAIL | CRASH |
| ---: | ---: | ---: | ---: |
| 144 | 0 | 1 | 1 |

## Baseline Geometry 结果

| case_id | expected_volume | actual_volume | volume_error | expected_area | actual_area | is_valid | status |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| box_10_20_30 | 6000 | 6000.0 | 0.0 | 2200 | 2200.0 | True | PASS |
| cylinder_r5_h20 | 1570.7963267948967 | 1570.7963267948965 | 1.447505775030507e-16 | 785.3981633974482 | 785.3981633974482 | True | PASS |
| sphere_r6 | 904.7786842338603 | 904.7786842338602 | 1.256515429713982e-16 | 452.3893421169302 | 452.3893421169302 | True | PASS |
| boolean_cut_cube | 936 | 936.0 | 0.0 | - | 695.9999999999999 | True | PASS |
| boolean_fuse_adjacent_boxes | 2000 | 1999.9999999999993 | 3.410605131648481e-16 | - | 999.9999999999999 | True | PASS |
| boolean_common_shifted_cubes | 125 | 124.99999999999997 | 2.2737367544323206e-16 | - | 149.99999999999997 | True | PASS |

## STEP/STL 单轮导入导出代表结果

| model | format | original_volume | imported_volume | volume_error | original_area | imported_area | status |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| box_10_20_30 | STEP | 6000.0 | 6000.0 | 0.0 | 2200.0 | 2200.0 | PASS |
| box_10_20_30 | STL | 6000.0 | 6000.0 | 0.0 | 2200.0 | 2200.0 | PASS |
| cylinder_r5_h20 | STEP | 1570.7963267948965 | 1570.7963267948965 | 0.0 | 785.3981633974482 | 785.3981633974482 | PASS |
| cylinder_r5_h20 | STL | 1570.7963267948965 | 1570.1453938863287 | 0.0004143967600789438 | 785.3981633974482 | 785.267970302816 | PASS |
| sphere_r6 | STEP | 904.7786842338602 | 904.7786842338604 | 2.5130308594279646e-16 | 452.3893421169302 | 452.3893421169302 | PASS |
| sphere_r6 | STL | 904.7786842338602 | 903.1122480125634 | 0.0018418164025469255 | 452.3893421169302 | 451.9469842484684 | PASS |
| boolean_difference | STEP | 1693.8053289415352 | 1693.8053289415352 | 0.0 | 1086.2477796076937 | 1086.2477796076937 | PASS |
| boolean_difference | STL | 1693.8053289415352 | 1693.899067183695 | 5.534180378237044e-05 | 1086.2477796076937 | 1086.2555889141765 | PASS |

## Feature Robustness 非 PASS 案例

| case_id | feature_type | parameter_name | parameter_value | success | is_valid | volume | area | status | error_message |
| --- | --- | --- | ---: | --- | --- | ---: | ---: | --- | --- |
| fillet_radius_5_1 | fillet | radius | 5.1 | True | False | 2585.633724994213 | 1165.1983321670568 | FAIL | - |
| chamfer_distance_5_1 | chamfer | distance | 5.1 | False | False | - | - | CRASH | `OCCError('class StdFail_NotDone BRep_API: command not done')` |

## Round-trip 退化测试代表结果

| case_id | model | format | round | volume_error | area_error | status |
| --- | --- | --- | ---: | ---: | ---: | --- |
| box_step_r1 | box | STEP | 1 | 0.0 | 0.0 | PASS |
| box_step_r2 | box | STEP | 2 | 0.0 | 0.0 | PASS |
| box_step_r3 | box | STEP | 3 | 0.0 | 0.0 | PASS |
| box_stl_r1 | box | STL | 1 | 0.0 | 0.0 | PASS |
| cylinder_step_r1 | cylinder | STEP | 1 | 0.0 | 0.0 | PASS |
| cylinder_stl_r1 | cylinder | STL | 1 | 0.0004143967600789438 | 0.00016576699653717006 | PASS |
| cylinder_stl_r2 | cylinder | STL | 2 | 0.0004143967600792333 | 0.00016576699653745957 | PASS |

## 失败案例 JSON 文件

| 文件 | 对应 case | 状态 |
| --- | --- | --- |
| `feature_robustness_chamfer_distance_5_1_20260628-181841.json` | `chamfer_distance_5_1` | CRASH |
| `feature_robustness_fillet_radius_5_1_20260628-181841.json` | `fillet_radius_5_1` | FAIL |

