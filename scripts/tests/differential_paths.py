import time

from common.geometry_utils import export_shape, import_shape, make_reference_boolean_pair, rotated
from common.io_utils import finalize_module
from common.status_rules import classify_status, relative_error


MODULE = "differential_paths"
CSV_FILE = "differential_paths.csv"
TOLERANCE = 1e-6


FIELDNAMES = [
    "module",
    "case_id",
    "operation",
    "path_a",
    "path_b",
    "volume_error",
    "area_error",
    "face_count_diff",
    "edge_count_diff",
    "is_valid_a",
    "is_valid_b",
    "runtime_a",
    "runtime_b",
    "status",
    "error_message",
]


def _timed(factory):
    start = time.perf_counter()
    shape = factory()
    return shape, time.perf_counter() - start


def _compare(case_id, operation, path_a, path_b, factory_a, factory_b):
    error_message = ""
    try:
        shape_a, runtime_a = _timed(factory_a)
        shape_b, runtime_b = _timed(factory_b)
        volume_error = relative_error(shape_a.Volume, shape_b.Volume)
        area_error = relative_error(shape_a.Area, shape_b.Area)
        face_count_diff = len(shape_a.Faces) - len(shape_b.Faces)
        edge_count_diff = len(shape_a.Edges) - len(shape_b.Edges)
        is_valid_a = bool(shape_a.isValid())
        is_valid_b = bool(shape_b.isValid())
        status = classify_status(
            success=True,
            is_valid=is_valid_a and is_valid_b,
            volume_error=volume_error,
            area_error=area_error,
            tolerance=TOLERANCE,
            warning_tolerance=TOLERANCE * 10,
        )
    except Exception as exc:
        runtime_a = ""
        runtime_b = ""
        volume_error = ""
        area_error = ""
        face_count_diff = ""
        edge_count_diff = ""
        is_valid_a = False
        is_valid_b = False
        status = "CRASH"
        error_message = repr(exc)

    return {
        "module": MODULE,
        "case_id": case_id,
        "operation": operation,
        "path_a": path_a,
        "path_b": path_b,
        "volume_error": volume_error,
        "area_error": area_error,
        "face_count_diff": face_count_diff,
        "edge_count_diff": edge_count_diff,
        "is_valid_a": is_valid_a,
        "is_valid_b": is_valid_b,
        "runtime_a": runtime_a,
        "runtime_b": runtime_b,
        "status": status,
        "error_message": error_message,
    }


def _step_roundtrip(shape, name):
    path = export_shape(shape, name, "STEP")
    return import_shape(path, "STEP")


def run(mode="quick"):
    a, b = make_reference_boolean_pair()
    rows = []
    log_lines = ["mode: {}".format(mode), "tolerance: {}".format(TOLERANCE)]
    comparisons = [
        (
            "direct_fuse_vs_step_before_fuse",
            "fuse",
            "direct boolean",
            "STEP round-trip operands then boolean",
            lambda: a.fuse(b),
            lambda: _step_roundtrip(a, "diff_A_step").fuse(
                _step_roundtrip(b, "diff_B_step")
            ),
        ),
        (
            "rotate_before_fuse_vs_rotate_after_fuse",
            "fuse",
            "rotate operands then fuse",
            "fuse then rotate result",
            lambda: rotated(a, 25).fuse(rotated(b, 25)),
            lambda: rotated(a.fuse(b), 25),
        ),
        (
            "rotate_before_cut_vs_rotate_after_cut",
            "cut",
            "rotate operands then cut",
            "cut then rotate result",
            lambda: rotated(a, 25).cut(rotated(b, 25)),
            lambda: rotated(a.cut(b), 25),
        ),
        (
            "fuse_A_B_vs_B_A",
            "fuse",
            "A fuse B",
            "B fuse A",
            lambda: a.fuse(b),
            lambda: b.fuse(a),
        ),
        (
            "common_A_B_vs_B_A",
            "common",
            "A common B",
            "B common A",
            lambda: a.common(b),
            lambda: b.common(a),
        ),
    ]
    if mode == "full":
        comparisons.append(
            (
                "direct_common_vs_step_before_common",
                "common",
                "direct boolean",
                "STEP round-trip operands then boolean",
                lambda: a.common(b),
                lambda: _step_roundtrip(a, "diff_A_step_common").common(
                    _step_roundtrip(b, "diff_B_step_common")
                ),
            )
        )

    for comparison in comparisons:
        row = _compare(*comparison)
        rows.append(row)
        log_lines.append("{} -> {}".format(row["case_id"], row["status"]))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

