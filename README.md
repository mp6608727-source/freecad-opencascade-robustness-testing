# FreeCAD/OpenCASCADE Robustness Test Project

This project upgrades the original FreeCAD Part baseline experiments into an
automated robustness and data-exchange consistency suite.

## Run

Use the available FreeCAD command-line executable:

```powershell
& "E:\工业软件分析测试\dazuoye\tools\FreeCAD\FreeCAD_1.1.1-Windows-x86_64-py311\FreeCADCmd.exe" "E:\工业软件分析测试\dazuoye\tools\freecad-robustness\scripts\run_all_tests.py" --mode quick
```

`quick` runs the baseline suite and all seven advanced modules with short case
counts. `full` keeps the same modules and expands parameter/fuzzing counts.

## Outputs

- CSV: `results/csv/`
- Logs: `results/logs/`
- STEP/STL exports: `results/exports/`
- FCStd documents: `results/fcstd/`
- Failure case JSON: `results/failure_cases/`
- Summary report: `results/summary/summary_report.md`

