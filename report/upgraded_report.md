# “工业软件分析与测试”大作业报告

题目：基于 FreeCAD/OpenCASCADE 的 CAx 几何内核自动化鲁棒性测试与数据交换一致性分析

姓名：吴沛菁

班级：软国 2305

学号：20232251081

---

## 一、背景介绍

工业 CAx 软件是现代机械设计、制造仿真、数据交换和工程验证流程中的基础工具。CAD 系统负责产品几何建模，CAE 系统依赖几何模型进行网格划分和仿真分析，CAM 系统则基于几何模型生成加工路径。因此，几何建模结果的正确性、稳定性和数据交换一致性会直接影响后续仿真、制造、装配和质量验证。

FreeCAD 是一款开源参数化 CAD/CAx 工业软件，支持实体建模、参数化设计、工程图、数据交换和扩展脚本开发。其 Part 工作台底层依赖 OpenCASCADE 几何建模内核，常用功能包括基础实体构造、布尔运算、特征操作、STEP/STL 导入导出等。这些能力覆盖了工业软件测试中很典型的几何内核功能测试、边界条件测试和数据交换测试。

几何内核测试的难点主要体现在以下方面：

1. 布尔运算存在大量边界情况，例如完全重合、微小重叠、面接触、微小间隙和完全分离。
2. 圆角、倒角、打孔等特征操作对参数范围敏感，参数接近几何极限时容易生成无效拓扑或触发 OpenCASCADE 异常。
3. 参数化模型在参数变化后需要重新计算，可能出现模型失效、拓扑数量突变或导出失败。
4. 拓扑命名在重计算前后可能不稳定，同一几何区域不一定能保持相同 Face/Edge 编号。
5. STEP/STL 数据交换可能引入几何误差，其中 STEP 更接近精确 CAD 表达，STL 则会因三角网格离散化产生误差。
6. 复杂几何体通常缺少人工可直接计算的理论答案，需要使用变形测试关系和差分测试构造自动 oracle。

旧报告已经完成了 FreeCAD Part 工作台的基础实验，包括基础几何体正确性测试、布尔运算边界值测试和 STEP/STL 单次导入导出一致性测试。本次升级在保留这些 baseline 实验的基础上，将项目扩展为自动化鲁棒性测试框架，新增特征建模鲁棒性、参数化重计算稳定性、拓扑命名稳定性、变形测试 oracle、不同构造路径差分测试、随机 CSG fuzzing 和多轮 STEP/STL round-trip 退化测试。新版报告不再只描述几个独立脚本，而是围绕统一指标、统一状态判定、统一输出目录和批量自动执行流程进行分析。

图 1（待补）：FreeCAD/OpenCASCADE 或 FreeCADCmd 实验环境截图。

## 二、复现环境搭建

### 2.1 实验环境

本实验原计划尽量迁移至 WSL/Linux `freecadcmd` 环境运行。但在实际检查中，当前环境不是 Linux/WSL，`uname -a` 不可用，系统 PATH 中没有 `freecadcmd`，WSL 命令也未能提供可用 Linux 发行版和 Linux 版 FreeCAD。因此，本实验最终采用项目自带的 Windows portable FreeCADCmd.exe 降级执行。

该降级不影响本实验的核心目标。原因是所有测试均通过命令行 FreeCADCmd 调用 FreeCAD Python API 和 OpenCASCADE 几何内核完成，不依赖 GUI 手工建模。也就是说，实验仍然是自动化、脚本化、可复现的命令行测试流程。

| 项目 | 配置 |
| --- | --- |
| 操作系统 | Windows 10 |
| FreeCAD 版本 | FreeCAD 1.1.1, Revision 20260414 |
| 执行入口 | `E:\工业软件分析测试\dazuoye\tools\FreeCAD\FreeCAD_1.1.1-Windows-x86_64-py311\FreeCADCmd.exe` |
| Python 环境 | FreeCAD 自带 Python 环境 |
| 项目目录 | `E:\工业软件分析测试\dazuoye\tools\freecad-robustness` |
| 运行模式 | quick mode |
| 输出目录 | `results/csv`, `results/logs`, `results/exports`, `results/fcstd`, `results/failure_cases`, `results/summary` |

### 2.2 环境检查与最小烟测

环境检查执行了 `Get-Location`、`uname -a`、`where.exe freecadcmd`、`wsl.exe` 检查和 FreeCADCmd 版本检查。实际结论如下：

- 当前工作目录为 `E:\工业软件分析测试\dazuoye\tools`。
- `uname -a` 在 PowerShell 中不可用，说明当前不是 Linux shell。
- PATH 中未找到 `freecadcmd`。
- WSL 环境不可用，不能使用 Linux `freecadcmd`。
- 项目自带 Windows portable FreeCADCmd.exe 可用，版本输出为 FreeCAD 1.1.1。

随后执行最小 Part 几何内核测试：

```python
import Part
box = Part.makeBox(10, 20, 30)
print(box.Volume)
```

真实输出为：

```text
6000.0
```

该结果与长方体理论体积 `10 x 20 x 30 = 6000` 一致，说明 FreeCAD Part 几何内核可用。

图 2（待补）：`FreeCADCmd.exe --version` 输出截图。

图 3（待补）：最小 `Part.makeBox` 体积 `6000.0` 烟测截图。

### 2.3 项目结构

新版项目没有直接破坏旧项目脚本，而是在 `tools/freecad-robustness` 下建立独立测试项目。核心目录如下：

```text
freecad-robustness/
  scripts/
    common/
    baseline/
    tests/
    run_all_tests.py
  results/
    csv/
    logs/
    exports/
    fcstd/
    failure_cases/
    summary/
  report/
  screenshots/
  materials/
  README.md
```

其中 `scripts/common` 提供统一指标提取、状态判定和文件输出工具；`scripts/baseline` 保留旧报告中的三类基础实验；`scripts/tests` 实现七个高级鲁棒性与一致性测试模块；`scripts/run_all_tests.py` 是一键运行入口。

图 4（待补）：项目目录结构截图。

图 5（待补）：`run_all_tests.py` 一键运行截图。

## 三、数据复现

本实验中的“数据”不是传统静态数据集，而是由 FreeCAD Python API 自动生成的几何测试用例集。所有模型、参数扫描和随机 CSG 序列均由脚本生成，并保存 CSV、日志、STEP/STL 导出文件和失败案例 JSON，以保证实验可复现。

### 3.1 Baseline 固定测试用例

旧报告中的三类基础实验被保留为新版框架的 baseline。

第一类是基础几何体正确性测试，包括：

- `Part.makeBox(10, 20, 30)` 长方体；
- `Part.makeCylinder(5, 20)` 圆柱体；
- `Part.makeSphere(6)` 球体；
- 简单 boolean cut/fuse/common 模型；
- 比较理论体积、理论表面积与 FreeCAD 计算值；
- 检查 `shape.isValid()`。

第二类是布尔运算边界值测试。测试构造两个尺寸均为 `10 x 10 x 10` 的立方体，第二个立方体沿 X 轴移动，offset 设置为：

```text
0, 2, 5, 9.999, 10, 10.001, 15
```

这些偏移量覆盖完全重合、部分重叠、微小重叠、面接触、微小间隙和完全分离。每个 offset 分别执行 `fuse`、`common` 和 `cut`。

第三类是 STEP/STL 单轮导入导出一致性测试。测试对象包括 box、cylinder、sphere 和 boolean-difference，每个模型分别导出 STEP/STL 后重新导入，并比较导入前后的 volume、area 和 isValid。

### 3.2 参数化扫描测试用例

高级模块引入了参数化扫描数据。特征建模鲁棒性测试扫描：

- fillet radius：`0.5, 1.5, 3.0, 5.1`；
- chamfer distance：`0.5, 1.5, 3.0, 5.1`；
- hole radius：`1.0, 3.0, 7.0, 11.0`。

参数化重计算模块构造 `plate + hole + fillet + chamfer` 模型，并扫描：

- `plate_length`
- `plate_width`
- `plate_thickness`
- `hole_radius`
- `fillet_radius`
- `chamfer_distance`

每次参数变化后重新构造模型，检查模型是否可重建、是否有效、拓扑数量是否突变，以及 STEP/STL 是否可导出。

### 3.3 自动生成测试用例

随机 CSG fuzzing 使用固定随机种子生成 quick mode 下 30 个测试用例。基础体包括：

- box
- sphere
- cylinder
- cone
- torus

变换包括 translate、rotate、scale，布尔操作包括 fuse、cut、common。每个 case 记录 seed、primitive 参数、operation_sequence、success、isValid、volume、area、拓扑数量、runtime 和 error_message。WARNING/FAIL/CRASH 用例会保存 JSON 到 `results/failure_cases/`。

多轮 STEP/STL round-trip 退化测试对 box、cylinder、sphere、boolean-difference 和 random CSG reference 执行 3 轮导入导出，形成：

```text
shape0 -> STEP/STL -> shape1 -> STEP/STL -> shape2 -> STEP/STL -> shape3
```

每一轮记录 volume、area、isValid、face_count、edge_count 和误差。该模块用于分析 STEP 与 STL 在多轮数据交换中的差异。

图 6（待补）：`results/csv/` 目录下 10 个 CSV 文件截图。

## 四、方法复现

### 4.1 自动化测试框架设计

新版项目将旧报告中的单脚本实验升级为自动化测试框架。框架由四类组件构成：

1. 公共指标模块：`scripts/common/shape_metrics.py`
2. 公共状态判定模块：`scripts/common/status_rules.py`
3. 公共输入输出模块：`scripts/common/io_utils.py`
4. 一键运行入口：`scripts/run_all_tests.py`

每个实验模块只负责构造测试用例和调用 FreeCAD/OpenCASCADE API，指标采集、状态判定、CSV/JSON/log 输出由公共模块统一完成。这种结构减少了重复代码，也使不同实验模块的结果可以在 summary 中统一汇总。

### 4.2 统一指标提取

每个 shape 都提取以下指标：

- `volume`
- `area`
- `is_valid`
- `face_count`
- `edge_count`
- `vertex_count`
- `bbox`
- `runtime`
- `error_message`

其中 `volume` 和 `area` 用于几何误差分析，`is_valid` 用于判断拓扑有效性，face/edge/vertex 数量用于观察拓扑结构变化，runtime 用于记录计算开销，error_message 用于保存真实异常信息。

### 4.3 统一状态判定

实验状态统一分为：

- PASS：几何有效，误差在阈值内，无异常。
- WARNING：存在可接受误差、降级实现或边界异常迹象，但未导致核心实验中断。
- FAIL：几何无效或误差超过阈值。
- CRASH：FreeCAD/OpenCASCADE API 抛出异常，实验捕获并记录真实错误。

这种状态划分使测试结果既能反映数值误差，也能反映几何内核在边界条件下的鲁棒性问题。

### 4.4 Baseline 方法

基础几何体测试使用理论公式作为 oracle。例如长方体体积和面积由几何公式计算，圆柱体和球体由含圆周率的公式计算。脚本创建 FreeCAD shape 后，读取 `shape.Volume`、`shape.Area` 和 `shape.isValid()`，再计算相对误差。

布尔边界测试使用两个立方体的重叠长度推导理论体积：

```text
overlap = max(0, SIZE - abs(offset))
common_volume = overlap * SIZE * SIZE
fuse_volume = 2 * SIZE^3 - common_volume
cut_volume = SIZE^3 - common_volume
```

STEP/STL 单轮 round-trip 测试先记录原始 shape 指标，再导出 STEP/STL 并重新导入，比较导入前后 volume 和 area。STEP 使用精确 CAD 几何交换，STL 使用三角网格，因此对圆柱体、球体等曲面模型可能产生离散化误差。

### 4.5 高级模块方法

模块 1：特征建模操作鲁棒性测试。

该模块测试 fillet、chamfer 和 hole 三类特征操作。脚本在 box 或 plate 上扫描圆角半径、倒角距离和孔半径，记录操作是否成功、几何是否有效、体积面积和拓扑数量变化。该模块重点观察特征参数接近几何极限时是否产生无效几何或 OCC 异常。

模块 2：参数化模型重计算稳定性测试。

该模块构造 `plate + hole + fillet + chamfer` 参数化模型，改变 plate_length、plate_width、plate_thickness、hole_radius、fillet_radius 和 chamfer_distance 等参数。每次参数变化后重新构造模型，检查模型是否成功重建、是否有效、volume/area 是否连续变化、face_count/edge_count 是否突变，以及是否可以导出 STEP/STL。

模块 3：拓扑命名稳定性测试。

standalone Part shape 不具备完整 FreeCAD 参数化 Document Feature 的持久拓扑命名机制。因此本实验采用 FaceN 索引和几何签名作为可测代理。几何签名包括面积、中心点、法向量和 bounding box。参数变化后重新生成模型，比较旧 Face 是否能通过几何签名匹配到新 Face，并判断 Face 索引是否稳定。

模块 4：基于变形测试的自动 oracle。

对于复杂几何体，人工理论答案难以直接给出。该模块使用几何不变量和布尔代数关系作为自动 oracle，包括：

- 刚体平移后 volume/area 不变；
- 刚体旋转后 volume/area 不变；
- `A fuse B` 与 `B fuse A` 基本一致；
- `A common B` 与 `B common A` 基本一致；
- `Volume(A fuse B) + Volume(A common B) ≈ Volume(A) + Volume(B)`；
- `Volume(A cut B) + Volume(A common B) ≈ Volume(A)`。

模块 5：不同构造路径差分测试。

该模块比较理论等价或近似等价的不同建模路径，例如直接布尔、STEP round-trip 后布尔、先旋转再布尔、先布尔再旋转、`A fuse B` 与 `B fuse A`、`A common B` 与 `B common A`。比较指标包括 volume_error、area_error、face_count_diff、edge_count_diff、isValid 是否一致和 runtime 差异。

模块 6：随机 CSG fuzzing。

该模块使用固定随机种子生成随机几何体和布尔操作序列。quick mode 默认运行 30 个 case。每个 case 保存 seed、基础体参数、变换参数、布尔操作序列和运行结果。该模块用于提高输入多样性，发现固定用例无法覆盖的几何内核边界问题。

模块 7：STEP/STL 多轮 round-trip 退化测试。

该模块对 box、cylinder、sphere、boolean-difference 和 random CSG reference 执行 3 轮 STEP/STL 导入导出。每轮比较相对原始模型的 volume_error、area_error、isValid 和拓扑数量。STEP 与 STL 的对比可以反映精确 CAD 数据交换和三角网格数据交换之间的误差差异。

## 五、结果对比

### 5.1 输出文件统计

本次 quick mode 真实运行生成的结果如下：

| 输出类型 | 数量 | 目录 |
| --- | ---: | --- |
| CSV 文件 | 10 | `results/csv/` |
| 日志文件 | 11 | `results/logs/` |
| STEP/STL 导出文件 | 54 | `results/exports/` |
| FCStd 文件 | 10 | `results/fcstd/` |
| 失败案例 JSON | 2 | `results/failure_cases/` |
| 总结报告 | 1 | `results/summary/summary_report.md` |

图 7（待补）：`summary_report.md` 模块统计表截图。

### 5.2 模块统计表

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

总体结果为：

```text
PASS=144, WARNING=0, FAIL=1, CRASH=1
```

### 5.3 Baseline 结果

baseline_geometry 共 6 个用例，全部 PASS。长方体 `box_10_20_30` 的理论体积为 6000，实际体积为 6000.0；理论面积为 2200，实际面积为 2200.0；`is_valid=True`。圆柱体和球体的相对误差处于浮点误差量级。简单 boolean cut/fuse/common 的体积也与预期一致。

baseline_boolean_boundary 共 21 个用例，全部 PASS。这说明在 offset 为 0、2、5、9.999、10、10.001 和 15 的场景下，FreeCAD/OpenCASCADE 对两个立方体的 fuse、common 和 cut 均能生成有效结果，并且体积符合理论关系。

baseline_exchange_once 共 8 个用例，全部 PASS。STEP 格式在本实验中几乎没有引入误差；STL 在曲面模型上产生小幅误差。例如 cylinder STL 的体积相对误差为 `0.0004143967600789438`，sphere STL 的体积相对误差为 `0.0018418164025469255`，但均在设定容差 `0.02` 内。

图 8（待补）：`baseline_geometry.FCStd` 或 baseline 几何模型截图。

### 5.4 高级模块结果

feature_robustness 共 12 个用例，其中 10 个 PASS，1 个 FAIL，1 个 CRASH。两个非 PASS 用例是本次鲁棒性测试发现的边界问题，而不是报告编写错误。

| case_id | feature | 参数 | 状态 | 说明 |
| --- | --- | ---: | --- | --- |
| `fillet_radius_5_1` | fillet | 5.1 | FAIL | 操作返回 shape，但 `is_valid=False`，生成了无效几何 |
| `chamfer_distance_5_1` | chamfer | 5.1 | CRASH | OpenCASCADE 抛出 `StdFail_NotDone BRep_API: command not done` |

其中 `fillet_radius_5_1` 的 volume 为 `2585.633724994213`，area 为 `1165.1983321670568`，edge_count 为 72，vertex_count 为 40，但几何有效性为 False。`chamfer_distance_5_1` 在 0.004 秒左右触发 OCC 异常，说明倒角距离达到边界时内核操作未能完成。

parametric_recompute 共 7 个用例，全部 PASS。参数化模型在 quick mode 下能成功重建，并可完成 STEP/STL 导出。

topological_naming 共 21 个用例，全部 PASS。由于该模块使用 FaceN 索引和几何签名代理真实拓扑命名，其结果说明在当前参数扰动范围内，几何匹配能够找到对应区域。

metamorphic_oracle 共 6 个用例，全部 PASS。刚体平移、刚体旋转和布尔代数关系均满足设定容差。

differential_paths 共 5 个用例，全部 PASS。直接布尔、STEP round-trip 后布尔、旋转前后布尔和交换操作顺序在当前测试下保持一致。

random_csg_fuzzing quick mode 共 30 个 case，全部 PASS。该结果说明本次固定随机种子下生成的 CSG 序列均成功执行，但不代表几何内核绝对可靠。后续仍可扩展到 full mode 300 个 case 或更多随机种子。

roundtrip_degradation 共 30 个用例，全部 PASS。STEP 多轮 round-trip 对测试模型保持稳定；STL 对 box 等平面模型误差很小，对 cylinder/sphere 等曲面模型存在由网格离散化带来的误差，但在容差内。

图 9（待补）：`feature_robustness.FCStd` 截图，重点展示圆角/倒角/打孔模型。

图 10（待补）：失败案例 JSON 截图。

图 11（待补）：roundtrip STEP/STL 导出文件截图。

图 12（待补）：`roundtrip_degradation.csv` 截图。

## 六、结果分析

第一，baseline 全部 PASS，说明旧报告中的基础几何体正确性测试、布尔边界测试和单轮 STEP/STL 数据交换测试已经被完整保留，并被纳入统一的自动化框架中。与旧报告相比，新版框架不再只生成单独 CSV，而是同时生成日志、导出文件、失败案例和汇总报告。

第二，高级模块大多数 PASS，说明框架能够稳定执行批量几何测试。参数化重计算、拓扑命名代理测试、变形测试 oracle、差分路径测试、随机 CSG fuzzing 和多轮 round-trip 在 quick mode 下均完成运行。

第三，feature_robustness 出现 1 个 FAIL 和 1 个 CRASH，说明特征建模操作比基础几何体和普通布尔运算更容易触发几何内核边界问题。当圆角半径或倒角距离接近模型尺寸极限时，几何内核可能生成无效 shape 或直接抛出 OCC 异常。这正是鲁棒性测试希望暴露的边界行为。

第四，random_csg_fuzzing 在 quick mode 下 30 个 case 全部 PASS，但这不能说明内核在所有随机 CSG 场景中都可靠。随机测试的价值在于可持续扩展输入空间。后续可以增加 full mode 300 个 case、更多随机种子、更复杂操作序列和更多几何体组合。

第五，roundtrip_degradation 可用于分析 STEP/STL 数据交换误差。实验结果与旧报告结论一致：STEP 对精确 CAD 几何保持较好，而 STL 对曲面模型会出现离散化误差。新版测试进一步把单轮数据交换扩展为多轮 round-trip，从而能够观察误差是否累积。

第六，拓扑命名测试目前是代理实现。standalone Part shape 没有完整持久 CAD 特征名，因此该模块用 Face 索引和几何签名进行可测替代。它不能完全等同于 FreeCAD Document Feature 层面的真实拓扑命名问题，但已经能反映参数变化前后 Face 索引和几何区域匹配的稳定性。

## 七、经验总结

本次升级将旧报告中的固定用例测试扩展为自动化鲁棒性测试框架。旧报告重点验证 FreeCAD 在基础几何、简单布尔和单轮数据交换中的正确性，新项目进一步关注几何内核在边界参数、参数化重计算、拓扑变化、随机 CSG 和多轮数据交换下的行为。

FreeCADCmd 命令行执行比 GUI 手工建模更适合批量复现实验。脚本能够固定输入、自动生成模型、统一采集指标、保存 CSV 和失败案例，从而减少人为操作差异。

本实验没有成功使用 WSL/Linux。实际环境中 Linux `freecadcmd` 不可用，最终采用 Windows portable FreeCADCmd.exe 降级执行。这暴露出工业软件复现实验中常见的环境依赖和平台兼容性问题。虽然执行平台发生降级，但测试仍通过命令行 API 自动运行，因此核心实验方法没有改变。

特征建模操作比基础几何测试更容易发现问题。本次唯一 FAIL 和唯一 CRASH 都来自 feature_robustness，说明圆角和倒角等操作对参数范围更敏感。

变形测试 oracle 为复杂模型缺少理论答案的问题提供了解法。通过几何不变量和布尔代数关系，可以在没有人工标准答案的情况下自动判断结果是否合理。

随机 CSG fuzzing 提高了测试输入多样性。quick mode 已运行 30 个 case，后续可以扩展到 full mode 300 个 case 甚至更多。

STL round-trip 误差主要来自网格离散化。对于球体、圆柱体等曲面模型，STL 无法保存精确曲面，只能用三角面片近似，因此体积和面积误差是符合预期的现象。

拓扑命名稳定性测试仍有局限。后续可以基于完整 FreeCAD Document Feature 对象，进一步测试真实参数化特征树中的 Face/Edge 命名稳定性。

后续工作可以扩展 full mode、更多随机种子、更多 OpenCASCADE 操作、更多真实 CAD 模型和更多数据交换格式，从而更接近工业场景中的复杂模型验证。

## 八、截图位置建议

报告中应补充以下截图。当前 Markdown 中只保留占位说明，不编造截图。

| 图号 | 插入位置 | 截图内容 |
| --- | --- | --- |
| 图 1 | 背景介绍 | FreeCAD/OpenCASCADE 或 FreeCADCmd 实验环境 |
| 图 2 | 复现环境搭建 | `FreeCADCmd.exe --version` 输出 |
| 图 3 | 复现环境搭建 | `Part.makeBox(10,20,30)` 输出 `6000.0` |
| 图 4 | 复现环境搭建 | `freecad-robustness` 项目目录结构 |
| 图 5 | 复现环境搭建 | `run_all_tests.py` 一键运行截图 |
| 图 6 | 数据复现 | `results/csv/` 下 10 个 CSV 文件 |
| 图 7 | 结果对比 | `summary_report.md` 模块统计表 |
| 图 8 | 结果对比 | `baseline_geometry.FCStd` 或 baseline 几何模型 |
| 图 9 | 结果对比 | `feature_robustness.FCStd`，展示圆角/倒角/打孔模型 |
| 图 10 | 结果对比 | `results/failure_cases/` 失败案例 JSON |
| 图 11 | 结果对比 | roundtrip STEP/STL 导出文件目录 |
| 图 12 | 结果对比 | `roundtrip_degradation.csv` |

## 参考资料

[1] FreeCAD 官方网站：https://www.freecad.org/

[2] FreeCAD GitHub Releases：https://github.com/FreeCAD/FreeCAD/releases

[3] FreeCAD Python API 文档：https://wiki.freecad.org/Power_users_hub

[4] OpenCASCADE Technology：https://dev.opencascade.org/

[5] 本项目输出文件：`freecad-robustness/results/summary/summary_report.md`

