import FreeCAD
import Part

from common.geometry_utils import (
    export_shape,
    import_shape,
    make_boolean_difference_model,
    save_doc_with_shapes,
)
from common.io_utils import finalize_module
from common.shape_metrics import METRIC_FIELDS, collect_shape_metrics
from common.status_rules import classify_status, relative_error


MODULE = "baseline_exchange_once"
CSV_FILE = "baseline_exchange_once.csv"
STEP_TOLERANCE = 1e-6
STL_TOLERANCE = 2e-2


FIELDNAMES = [
    "module",
    "case_id",
    "model",
    "format",
    "export_file",
    "original_volume",
    "imported_volume",
    "volume_error",
    "original_area",
    "imported_area",
    "area_error",
    "tolerance",
] + METRIC_FIELDS + ["status"]


def _cases():
    return [
        ("box_10_20_30", Part.makeBox(10, 20, 30)),
        ("cylinder_r5_h20", Part.makeCylinder(5, 20)),
        ("sphere_r6", Part.makeSphere(6)),
        ("boolean_difference", make_boolean_difference_model()),
    ]


def _run_case(model, shape, file_format):
    import time

    case_id = "{}_{}".format(model, file_format.lower())
    tolerance = STEP_TOLERANCE if file_format == "STEP" else STL_TOLERANCE
    start = time.perf_counter()
    error_message = ""
    imported = None
    export_file = ""
    try:
        export_file = export_shape(shape, case_id, file_format)
        imported = import_shape(export_file, file_format)
    except Exception as exc:
        error_message = repr(exc)
    runtime = time.perf_counter() - start
    metrics = collect_shape_metrics(imported, runtime=runtime, error_message=error_message)
    volume_error = relative_error(metrics.get("volume"), shape.Volume)
    area_error = relative_error(metrics.get("area"), shape.Area)
    row = {
        "module": MODULE,
        "case_id": case_id,
        "model": model,
        "format": file_format,
        "export_file": export_file,
        "original_volume": shape.Volume,
        "imported_volume": metrics.get("volume"),
        "volume_error": volume_error,
        "original_area": shape.Area,
        "imported_area": metrics.get("area"),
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
    return imported, row


def run(mode="quick"):
    rows = []
    doc_entries = []
    log_lines = ["mode: {}".format(mode)]
    for model, shape in _cases():
        doc_entries.append(("original_" + model, shape))
        for file_format in ["STEP", "STL"]:
            imported, row = _run_case(model, shape, file_format)
            rows.append(row)
            if imported is not None:
                doc_entries.append(("imported_" + row["case_id"], imported))
            log_lines.append("{} -> {}".format(row["case_id"], row["status"]))

    if doc_entries:
        fcstd_path = save_doc_with_shapes(
            "BaselineExchangeOnce", doc_entries, "baseline_exchange_once.FCStd"
        )
        log_lines.append("FCStd: {}".format(fcstd_path))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

