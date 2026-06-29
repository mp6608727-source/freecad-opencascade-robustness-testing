# 新旧报告章节对应关系

## 总体升级思路

旧报告题目偏向 FreeCAD Part 工作台基础复现实验，新报告题目升级为《基于 FreeCAD/OpenCASCADE 的 CAx 几何内核自动化鲁棒性测试与数据交换一致性分析》。新版报告保留旧报告中有价值的 baseline 内容，但整体叙述从“几个脚本实验”升级为“自动化测试框架”。

## 章节对应

| 旧报告章节 | 新报告章节 | 处理方式 |
| --- | --- | --- |
| 一、背景介绍 | 一、背景介绍 | 保留 FreeCAD、Part 工作台、OpenCASCADE、工业软件测试意义，新增几何内核鲁棒性、拓扑命名、自动 oracle 和 fuzzing 背景 |
| 二、复现环境搭建 | 二、复现环境搭建 | 保留 Windows portable FreeCADCmd.exe 运行方式，如实新增 WSL/Linux 不可用和降级执行说明 |
| 三、数据复现 | 三、数据复现 | 保留基础几何、布尔边界、STEP/STL 单轮数据；新增参数化扫描、随机 CSG、multi-round round-trip 测试数据 |
| 四、方法复现 | 四、方法复现 | 保留理论值对比、边界 offset 扫描、STEP/STL 对比；新增统一指标、统一状态、七个高级模块方法 |
| 五、结果对比 | 五、结果对比 | 保留 baseline 结论；替换为新项目真实 CSV/summary 结果，加入模块统计表和失败案例分析 |
| 六、经验总结 | 七、经验总结 | 保留命令行复现、中文路径、STEP/STL 差异等经验；新增 WSL 不可用、自动化框架、特征鲁棒性、fuzzing 和拓扑命名局限 |
| 旧报告截图 | 八、截图位置建议 | 不复用旧截图，改为新版实验应补截图清单 |

## 旧报告中保留的内容

1. FreeCAD 是开源 CAx 工业软件，Part 工作台依赖 OpenCASCADE。
2. 基础几何体测试对象：box、cylinder、sphere。
3. 简单 boolean cut/fuse/common 结果验证。
4. 布尔边界 offset：0、2、5、9.999、10、10.001、15。
5. STEP 与 STL 单轮导入导出一致性测试。
6. STEP 精确几何保持较好，STL 曲面模型存在离散化误差。
7. 使用 FreeCADCmd 命令行执行脚本，而不是 GUI 手工建模。

## 新报告新增的内容

1. 独立项目目录 `freecad-robustness/`。
2. 公共工具模块：`shape_metrics.py`、`status_rules.py`、`io_utils.py`。
3. 一键运行入口：`scripts/run_all_tests.py`。
4. 统一指标：volume、area、isValid、face_count、edge_count、vertex_count、bbox、runtime、error_message。
5. 统一状态：PASS、WARNING、FAIL、CRASH。
6. 七个高级模块：
   - feature_robustness
   - parametric_recompute
   - topological_naming
   - metamorphic_oracle
   - differential_paths
   - random_csg_fuzzing
   - roundtrip_degradation
7. 真实运行统计：PASS=144, WARNING=0, FAIL=1, CRASH=1。
8. 两个真实失败案例 JSON：
   - `feature_robustness / fillet_radius_5_1`
   - `feature_robustness / chamfer_distance_5_1`
9. WSL/Linux freecadcmd 不可用，采用 Windows portable FreeCADCmd.exe 降级执行。

## 不再沿用或需要调整的内容

1. 旧报告中的“所有测试均通过”不再适用于新版报告。新版实验发现 1 个 FAIL 和 1 个 CRASH，这应作为鲁棒性测试发现的问题写入报告。
2. 旧报告中的结果文件路径是旧项目 `results/part_geometry_results...`，新版报告应改为 `freecad-robustness/results/csv/...`。
3. 旧报告中只描述三个实验脚本，新版报告应强调统一框架和模块化执行。
4. 旧报告截图不能直接代表新版结果，需按新版截图清单重新补图。

