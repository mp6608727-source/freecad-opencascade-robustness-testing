# 截图清单

本文件列出新版报告中建议手动补充的截图。当前报告只保留“图 X（待补）”占位，不编造截图。

| 图号 | 建议放置章节 | 截图内容 | 说明 |
| --- | --- | --- | --- |
| 图 1 | 一、背景介绍 | FreeCAD/OpenCASCADE 或 FreeCADCmd 实验环境 | 可截 FreeCAD 目录或 FreeCAD 官网/版本信息，用于引入实验对象 |
| 图 2 | 二、复现环境搭建 | `FreeCADCmd.exe --version` 输出 | 证明实际使用 FreeCAD 1.1.1 Windows portable |
| 图 3 | 二、复现环境搭建 | 最小 Part 烟测输出 `6000.0` | 命令内容为 `Part.makeBox(10,20,30).Volume` |
| 图 4 | 二、复现环境搭建 | `freecad-robustness` 项目目录结构 | 展示 `scripts/`、`results/`、`report/` 等目录 |
| 图 5 | 二、复现环境搭建 | `run_all_tests.py` 一键运行截图 | 截取模块 `[run]`、`[done]` 和 summary 输出 |
| 图 6 | 三、数据复现 | `results/csv/` 下 10 个 CSV 文件 | 证明所有模块均输出 CSV |
| 图 7 | 五、结果对比 | `summary_report.md` 的模块统计表 | 展示 PASS/WARNING/FAIL/CRASH 汇总 |
| 图 8 | 五、结果对比 | `baseline_geometry.FCStd` 或 baseline 模型 | 展示 box、cylinder、sphere、boolean 模型 |
| 图 9 | 五、结果对比 | `feature_robustness.FCStd` | 重点展示圆角、倒角、打孔模型 |
| 图 10 | 五、结果对比 | `results/failure_cases/` 中两个 JSON | 展示失败参数和真实 OCC 错误 |
| 图 11 | 五、结果对比 | `results/exports/` 的 roundtrip STEP/STL 文件 | 展示多轮数据交换输出 |
| 图 12 | 五、结果对比 | `roundtrip_degradation.csv` | 展示每轮 volume_error、area_error 和 status |

## 截图建议

1. 截图前不要打开或修改 CSV 结果，避免误覆盖。
2. 截图中尽量保留文件路径，方便证明结果来自 `freecad-robustness` 项目。
3. FreeCAD 模型截图建议用 `results/fcstd/` 中的文件打开。
4. 对失败案例截图时，重点显示 `case_id`、`parameter_value`、`status` 和 `error_message`。
5. WSL 不可用不需要伪造截图；报告中已经文字说明环境检查结论。

