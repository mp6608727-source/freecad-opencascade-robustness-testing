import math

import FreeCAD
import Part

from common.geometry_utils import save_doc_with_shapes
from common.io_utils import finalize_module
from common.shape_metrics import METRIC_FIELDS, measure_shape
from common.status_rules import classify_status, relative_error


MODULE = "baseline_geometry"
CSV_FILE = "baseline_geometry.csv"
TOLERANCE = 1e-6


FIELDNAMES = [
    "module",
    "case_id",
    "model",
    "operation",
    "expected_volume",
    "volume_error",
    "expected_area",
    "area_error",
] + METRIC_FIELDS + ["status"]


def _cases():
    return [
        {
            "case_id": "box_10_20_30",
            "model": "box",
            "operation": "Part.makeBox(10, 20, 30)",
            "factory": lambda: Part.makeBox(10, 20, 30),
            "expected_volume": 10 * 20 * 30,
            "expected_area": 2 * (10 * 20 + 10 * 30 + 20 * 30),
        },
        {
            "case_id": "cylinder_r5_h20",
            "model": "cylinder",
            "operation": "Part.makeCylinder(5, 20)",
            "factory": lambda: Part.makeCylinder(5, 20),
            "expected_volume": math.pi * 5 * 5 * 20,
            "expected_area": 2 * math.pi * 5 * (5 + 20),
        },
        {
            "case_id": "sphere_r6",
            "model": "sphere",
            "operation": "Part.makeSphere(6)",
            "factory": lambda: Part.makeSphere(6),
            "expected_volume": 4.0 / 3.0 * math.pi * 6**3,
            "expected_area": 4 * math.pi * 6**2,
        },
        {
            "case_id": "boolean_cut_cube",
            "model": "boolean_difference",
            "operation": "10x10x10 cube cut by centered 4x4x4 cube",
            "factory": lambda: Part.makeBox(10, 10, 10).cut(
                Part.makeBox(4, 4, 4, FreeCAD.Vector(3, 3, 3))
            ),
            "expected_volume": 10**3 - 4**3,
            "expected_area": "",
        },
        {
            "case_id": "boolean_fuse_adjacent_boxes",
            "model": "boolean_fuse",
            "operation": "two adjacent 10x10x10 boxes fused",
            "factory": lambda: Part.makeBox(10, 10, 10).fuse(
                Part.makeBox(10, 10, 10, FreeCAD.Vector(10, 0, 0))
            ),
            "expected_volume": 2 * 10**3,
            "expected_area": "",
        },
        {
            "case_id": "boolean_common_shifted_cubes",
            "model": "boolean_common",
            "operation": "intersection of shifted 10x10x10 cubes",
            "factory": lambda: Part.makeBox(10, 10, 10).common(
                Part.makeBox(10, 10, 10, FreeCAD.Vector(5, 5, 5))
            ),
            "expected_volume": 5**3,
            "expected_area": "",
        },
    ]


def run(mode="quick"):
    rows = []
    doc_entries = []
    log_lines = ["mode: {}".format(mode), "tolerance: {}".format(TOLERANCE)]
    for case in _cases():
        shape, metrics = measure_shape(case["factory"])
        volume_error = relative_error(metrics.get("volume"), case["expected_volume"])
        area_error = relative_error(metrics.get("area"), case["expected_area"])
        row = {
            "module": MODULE,
            "case_id": case["case_id"],
            "model": case["model"],
            "operation": case["operation"],
            "expected_volume": case["expected_volume"],
            "volume_error": volume_error,
            "expected_area": case["expected_area"],
            "area_error": area_error,
        }
        row.update(metrics)
        row["status"] = classify_status(
            success=metrics["success"],
            is_valid=metrics["is_valid"],
            volume_error=volume_error,
            area_error=area_error,
            tolerance=TOLERANCE,
            error_message=metrics["error_message"],
        )
        rows.append(row)
        if shape is not None:
            doc_entries.append((case["case_id"], shape))
        log_lines.append("{} -> {}".format(case["case_id"], row["status"]))

    if doc_entries:
        fcstd_path = save_doc_with_shapes(
            "BaselineGeometry", doc_entries, "baseline_geometry.FCStd"
        )
        log_lines.append("FCStd: {}".format(fcstd_path))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

