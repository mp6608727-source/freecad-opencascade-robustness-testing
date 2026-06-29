import argparse
import csv
import importlib
import os
import platform
import sys
import traceback
from datetime import datetime

SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import FreeCAD

from common.io_utils import (
    CSV_DIR,
    EXPORT_DIR,
    FAILURE_DIR,
    LOG_DIR,
    PROJECT_ROOT,
    SUMMARY_DIR,
    count_statuses,
    ensure_result_dirs,
    finalize_module,
    project_tree,
    relpath,
)


MODULES = [
    ("baseline_geometry", "baseline.geometry_baseline", "baseline"),
    ("baseline_boolean_boundary", "baseline.boolean_boundary", "baseline"),
    ("baseline_exchange_once", "baseline.exchange_once", "baseline"),
    ("feature_robustness", "tests.feature_robustness", "advanced"),
    ("parametric_recompute", "tests.parametric_recompute", "advanced"),
    ("topological_naming", "tests.topological_naming", "advanced"),
    ("metamorphic_oracle", "tests.metamorphic_oracle", "advanced"),
    ("differential_paths", "tests.differential_paths", "advanced"),
    ("random_csg_fuzzing", "tests.random_csg_fuzzing", "advanced"),
    ("roundtrip_degradation", "tests.roundtrip_degradation", "advanced"),
]


def _freecad_version():
    try:
        return " ".join(str(part) for part in FreeCAD.Version())
    except Exception as exc:
        return "unavailable: {}".format(repr(exc))


def _read_csv(path):
    if not path or not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _module_crash_result(module_name, exc):
    rows = [
        {
            "module": module_name,
            "case_id": module_name,
            "status": "CRASH",
            "error_message": traceback.format_exc(),
        }
    ]
    return finalize_module(
        module_name,
        "{}_crash.csv".format(module_name),
        rows,
        ["module", "case_id", "status", "error_message"],
        ["module crashed before producing its own result", repr(exc)],
    )


def run_modules(mode, selected=None):
    results = []
    selected_set = set(selected or [])
    for module_name, import_name, group in MODULES:
        if selected_set and module_name not in selected_set:
            continue
        print("[run] {} ({})".format(module_name, mode))
        try:
            module = importlib.import_module(import_name)
            result = module.run(mode=mode)
        except Exception as exc:
            result = _module_crash_result(module_name, exc)
        result["group"] = group
        results.append(result)
        print("[done] {} {}".format(module_name, result.get("status_counts")))
    return results


def _list_files(root, extensions=None, limit=80):
    files = []
    if not os.path.exists(root):
        return files
    for dirpath, _, filenames in os.walk(root):
        for filename in sorted(filenames):
            if extensions and not filename.lower().endswith(tuple(extensions)):
                continue
            files.append(os.path.join(dirpath, filename))
    return files[:limit]


def _status_table(results):
    lines = ["| Module | Group | Rows | PASS | WARNING | FAIL | CRASH | CSV | Log |"]
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |")
    for result in results:
        counts = result.get("status_counts", {})
        lines.append(
            "| {module} | {group} | {rows} | {PASS} | {WARNING} | {FAIL} | {CRASH} | {csv} | {log} |".format(
                module=result.get("module"),
                group=result.get("group", ""),
                rows=result.get("rows", 0),
                PASS=counts.get("PASS", 0),
                WARNING=counts.get("WARNING", 0),
                FAIL=counts.get("FAIL", 0),
                CRASH=counts.get("CRASH", 0),
                csv=relpath(result.get("csv", "")),
                log=relpath(result.get("log", "")),
            )
        )
    return lines


def _collect_failure_examples(results, limit=12):
    examples = []
    for result in results:
        for row in _read_csv(result.get("csv")):
            status = row.get("status", "")
            if status and status != "PASS":
                examples.append(
                    {
                        "module": result.get("module"),
                        "case_id": row.get("case_id") or row.get("model") or "",
                        "status": status,
                        "error_message": row.get("error_message", ""),
                    }
                )
            if len(examples) >= limit:
                return examples
    return examples


def generate_summary(mode, results):
    ensure_result_dirs()
    summary_path = os.path.join(SUMMARY_DIR, "summary_report.md")
    all_rows = []
    for result in results:
        all_rows.extend(_read_csv(result.get("csv")))
    total_counts = count_statuses(all_rows)
    failure_examples = _collect_failure_examples(results)

    lines = [
        "# FreeCAD/OpenCASCADE Robustness Test Summary",
        "",
        "Generated at: {}".format(datetime.now().isoformat(timespec="seconds")),
        "",
        "## Experiment Environment",
        "",
        "- Project root: `{}`".format(PROJECT_ROOT),
        "- Execution mode: `{}`".format(mode),
        "- Python executable: `{}`".format(sys.executable),
        "- Platform: `{}`".format(platform.platform()),
        "- FreeCAD version: `{}`".format(_freecad_version()),
        "- Environment note: WSL/Linux `freecadcmd` was not available in the host shell during setup; tests were run with the portable Windows `FreeCADCmd.exe` bundled under `tools/FreeCAD`.",
        "",
        "## Project Directory Structure",
        "",
        "```text",
    ]
    lines.extend(project_tree(max_depth=3))
    lines.extend(
        [
            "```",
            "",
            "## Module Status Counts",
            "",
        ]
    )
    lines.extend(_status_table(results))
    lines.extend(
        [
            "",
            "Overall counts: PASS={PASS}, WARNING={WARNING}, FAIL={FAIL}, CRASH={CRASH}".format(
                **total_counts
            ),
            "",
            "## Baseline Experiments",
            "",
            "- `baseline_geometry`: basic box/cylinder/sphere and simple boolean correctness.",
            "- `baseline_boolean_boundary`: cube boolean boundary offsets at 0, 2, 5, 9.999, 10, 10.001 and 15.",
            "- `baseline_exchange_once`: one-pass STEP/STL export/import consistency.",
            "",
            "## Advanced Modules",
            "",
            "- `feature_robustness`: fillet, chamfer and hole parameter sweeps.",
            "- `parametric_recompute`: plate + hole + fillet + chamfer rebuild sweeps, with STEP/STL export checks.",
            "- `topological_naming`: Face index stability compared with geometric signature matching.",
            "- `metamorphic_oracle`: rigid transform invariants and boolean algebra relations.",
            "- `differential_paths`: direct, STEP round-trip, rotated and commutative construction path comparison.",
            "- `random_csg_fuzzing`: fixed-seed random CSG generator.",
            "- `roundtrip_degradation`: multi-round STEP/STL exchange degradation.",
            "",
            "## Typical Failure Or Warning Cases",
            "",
        ]
    )
    if failure_examples:
        for item in failure_examples:
            message = item["error_message"] or "see CSV metrics for numeric mismatch"
            lines.append(
                "- `{module}` / `{case_id}`: `{status}`; {message}".format(
                    module=item["module"],
                    case_id=item["case_id"],
                    status=item["status"],
                    message=message,
                )
            )
    else:
        lines.append("- No WARNING/FAIL/CRASH rows were recorded.")

    lines.extend(
        [
            "",
            "## Generated Files",
            "",
            "CSV files:",
        ]
    )
    for path in _list_files(CSV_DIR, extensions=(".csv",)):
        lines.append("- `{}`".format(relpath(path)))
    lines.append("")
    lines.append("Log files:")
    for path in _list_files(LOG_DIR, extensions=(".log",)):
        lines.append("- `{}`".format(relpath(path)))
    lines.append("")
    lines.append("Exports and FCStd files:")
    for path in _list_files(EXPORT_DIR, extensions=(".step", ".stp", ".stl"), limit=120):
        lines.append("- `{}`".format(relpath(path)))
    lines.append("")
    lines.append("Failure case JSON files:")
    for path in _list_files(FAILURE_DIR, extensions=(".json",), limit=120):
        lines.append("- `{}`".format(relpath(path)))

    lines.extend(
        [
            "",
            "## API Availability And Degraded Implementations",
            "",
            "- Linux/WSL `freecadcmd` was not available in this environment, so execution used the available Windows portable `FreeCADCmd.exe`.",
            "- Standalone Part shapes do not expose persistent CAD feature names; `topological_naming` uses `FaceN` index labels plus geometric signatures as a measurable proxy.",
            "- STL import is implemented through `Mesh.Mesh` plus `Part.Shape.makeShapeFromMesh`; curved surfaces may show discretization error and invalid-solid behavior, which is recorded rather than hidden.",
            "",
            "## Screenshot Suggestions",
            "",
            "- Capture the FCStd documents in `results/fcstd/` for baseline geometry, feature robustness and parametric recompute.",
            "- Capture CSV tables showing status counts and a few failure-case JSON files.",
            "- For the report, use STEP/STL round-trip plots or screenshots to discuss discretization differences.",
            "",
        ]
    )

    text = "\n".join(str(line) for line in lines)
    text = text.encode("utf-8", errors="replace").decode("utf-8")
    with open(summary_path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return summary_path


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["quick", "full"], default="quick")
    parser.add_argument(
        "--modules",
        nargs="*",
        help="Optional module names to run. Defaults to every baseline and advanced module.",
    )
    args = parser.parse_args(argv)
    ensure_result_dirs()
    results = run_modules(args.mode, selected=args.modules)
    summary_path = generate_summary(args.mode, results)
    print("[summary] {}".format(summary_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
