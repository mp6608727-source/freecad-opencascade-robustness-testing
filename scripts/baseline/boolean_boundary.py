import FreeCAD
import Part

from common.geometry_utils import save_doc_with_shapes
from common.io_utils import finalize_module
from common.shape_metrics import METRIC_FIELDS, measure_shape
from common.status_rules import classify_status, relative_error


MODULE = "baseline_boolean_boundary"
CSV_FILE = "baseline_boolean_boundary.csv"
SIZE = 10.0
OFFSETS = [0.0, 2.0, 5.0, 9.999, 10.0, 10.001, 15.0]
OPERATIONS = ["fuse", "common", "cut"]
TOLERANCE = 1e-6


FIELDNAMES = [
    "module",
    "case_id",
    "operation",
    "offset",
    "relation",
    "expected_volume",
    "volume_error",
] + METRIC_FIELDS + ["status"]


def _overlap_length(offset):
    return max(0.0, SIZE - abs(offset))


def _expected_common_volume(offset):
    return _overlap_length(offset) * SIZE * SIZE


def _expected_volume(operation, offset):
    common = _expected_common_volume(offset)
    if operation == "fuse":
        return 2 * SIZE**3 - common
    if operation == "common":
        return common
    if operation == "cut":
        return SIZE**3 - common
    raise ValueError(operation)


def _relation(offset):
    if offset == 0:
        return "fully_overlapped"
    if 0 < offset < SIZE:
        return "partially_overlapped"
    if offset == SIZE:
        return "face_touching"
    return "separated"


def _make_shape(operation, offset):
    base = Part.makeBox(SIZE, SIZE, SIZE)
    shifted = Part.makeBox(SIZE, SIZE, SIZE, FreeCAD.Vector(offset, 0, 0))
    if operation == "fuse":
        return base.fuse(shifted)
    if operation == "common":
        return base.common(shifted)
    if operation == "cut":
        return base.cut(shifted)
    raise ValueError(operation)


def run(mode="quick"):
    rows = []
    doc_entries = []
    log_lines = ["mode: {}".format(mode), "tolerance: {}".format(TOLERANCE)]
    for op_index, operation in enumerate(OPERATIONS):
        for offset_index, offset in enumerate(OFFSETS):
            case_id = "{}_offset_{}".format(operation, str(offset).replace(".", "_"))
            shape, metrics = measure_shape(lambda op=operation, off=offset: _make_shape(op, off))
            expected = _expected_volume(operation, offset)
            volume_error = relative_error(metrics.get("volume"), expected)
            row = {
                "module": MODULE,
                "case_id": case_id,
                "operation": operation,
                "offset": offset,
                "relation": _relation(offset),
                "expected_volume": expected,
                "volume_error": volume_error,
            }
            row.update(metrics)
            row["status"] = classify_status(
                success=metrics["success"],
                is_valid=metrics["is_valid"],
                volume_error=volume_error,
                tolerance=TOLERANCE,
                error_message=metrics["error_message"],
            )
            rows.append(row)
            if shape is not None:
                doc_entries.append((case_id, shape, (offset_index * 25, op_index * 25, 0)))
            log_lines.append("{} -> {}".format(case_id, row["status"]))

    if doc_entries:
        fcstd_path = save_doc_with_shapes(
            "BaselineBooleanBoundary", doc_entries, "baseline_boolean_boundary.FCStd"
        )
        log_lines.append("FCStd: {}".format(fcstd_path))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

