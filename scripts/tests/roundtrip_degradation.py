import os

import FreeCAD
import Part

from common.geometry_utils import (
    EXPORT_DIR,
    export_step,
    export_stl,
    import_step,
    import_stl,
    make_boolean_difference_model,
)
from common.io_utils import finalize_module, safe_name
from common.shape_metrics import METRIC_FIELDS, collect_shape_metrics
from common.status_rules import classify_status, relative_error


MODULE = "roundtrip_degradation"
CSV_FILE = "roundtrip_degradation.csv"
STEP_TOLERANCE = 1e-6
STL_TOLERANCE = 5e-2


FIELDNAMES = [
    "module",
    "case_id",
    "model",
    "format",
    "round_index",
    "export_file",
    "baseline_volume",
    "baseline_area",
    "volume_error",
    "area_error",
    "tolerance",
] + METRIC_FIELDS + ["status"]


def _random_csg_reference():
    box = Part.makeBox(14, 10, 8)
    cyl = Part.makeCylinder(3, 12, FreeCAD.Vector(6, 5, -2), FreeCAD.Vector(0, 0, 1))
    sphere = Part.makeSphere(4, FreeCAD.Vector(10, 5, 4))
    return box.cut(cyl).fuse(sphere)


def _cases():
    return [
        ("box", Part.makeBox(10, 20, 30)),
        ("cylinder", Part.makeCylinder(5, 20)),
        ("sphere", Part.makeSphere(6)),
        ("boolean_difference", make_boolean_difference_model()),
        ("random_csg_reference", _random_csg_reference()),
    ]


def _export_import(shape, model, file_format, round_index):
    extension = file_format.lower()
    filename = "roundtrip_{}_{}_r{}.{}".format(
        safe_name(model), extension, round_index, extension
    )
    path = os.path.join(EXPORT_DIR, filename)
    if file_format == "STEP":
        export_step(shape, path)
        return path, import_step(path)
    export_stl(shape, path)
    return path, import_stl(path)


def run(mode="quick"):
    rounds = 5 if mode == "full" else 3
    rows = []
    log_lines = ["mode: {}".format(mode), "rounds: {}".format(rounds)]
    for model, original in _cases():
        for file_format in ["STEP", "STL"]:
            current = original
            tolerance = STEP_TOLERANCE if file_format == "STEP" else STL_TOLERANCE
            for round_index in range(1, rounds + 1):
                case_id = "{}_{}_r{}".format(model, file_format.lower(), round_index)
                export_file = ""
                error_message = ""
                imported = None
                import time

                start = time.perf_counter()
                try:
                    export_file, imported = _export_import(
                        current, model, file_format, round_index
                    )
                    current = imported
                except Exception as exc:
                    error_message = repr(exc)
                runtime = time.perf_counter() - start
                metrics = collect_shape_metrics(
                    imported, runtime=runtime, error_message=error_message
                )
                volume_error = relative_error(metrics.get("volume"), original.Volume)
                area_error = relative_error(metrics.get("area"), original.Area)
                row = {
                    "module": MODULE,
                    "case_id": case_id,
                    "model": model,
                    "format": file_format,
                    "round_index": round_index,
                    "export_file": export_file,
                    "baseline_volume": original.Volume,
                    "baseline_area": original.Area,
                    "volume_error": volume_error,
                    "area_error": area_error,
                    "tolerance": tolerance,
                }
                row.update(metrics)
                row["status"] = classify_status(
                    success=metrics["success"],
                    is_valid=metrics["is_valid"],
                    volume_error=volume_error,
                    area_error=area_error,
                    tolerance=tolerance,
                    warning_tolerance=tolerance * 5,
                    error_message=metrics["error_message"],
                )
                rows.append(row)
                log_lines.append("{} -> {}".format(case_id, row["status"]))
                if imported is None:
                    break

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

