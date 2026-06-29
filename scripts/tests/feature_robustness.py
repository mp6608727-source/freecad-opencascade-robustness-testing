import FreeCAD
import Part

from common.geometry_utils import save_doc_with_shapes
from common.io_utils import finalize_module
from common.shape_metrics import METRIC_FIELDS, measure_shape
from common.status_rules import classify_status


MODULE = "feature_robustness"
CSV_FILE = "feature_robustness.csv"


FIELDNAMES = [
    "module",
    "case_id",
    "feature_type",
    "base_model",
    "parameter_name",
    "parameter_value",
    "operation",
] + METRIC_FIELDS + ["status"]


def _fillet_case(radius):
    base = Part.makeBox(20, 12, 8)
    return base.makeFillet(radius, base.Edges)


def _chamfer_case(distance):
    base = Part.makeBox(20, 12, 8)
    return base.makeChamfer(distance, base.Edges)


def _hole_case(radius):
    plate = Part.makeBox(30, 20, 6)
    cutter = Part.makeCylinder(
        radius, 10, FreeCAD.Vector(15, 10, -2), FreeCAD.Vector(0, 0, 1)
    )
    return plate.cut(cutter)


def _cases(mode):
    fillet_values = [0.5, 1.5, 3.0, 5.1]
    chamfer_values = [0.5, 1.5, 3.0, 5.1]
    hole_values = [1.0, 3.0, 7.0, 11.0]
    if mode == "full":
        fillet_values = [0.25, 0.5, 1.0, 1.5, 2.5, 3.5, 4.5, 5.1]
        chamfer_values = [0.25, 0.5, 1.0, 1.5, 2.5, 3.5, 4.5, 5.1]
        hole_values = [0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 9.5, 11.0]

    for value in fillet_values:
        yield {
            "case_id": "fillet_radius_{}".format(str(value).replace(".", "_")),
            "feature_type": "fillet",
            "base_model": "box_20_12_8",
            "parameter_name": "radius",
            "parameter_value": value,
            "operation": "box.makeFillet(radius, all_edges)",
            "factory": lambda radius=value: _fillet_case(radius),
        }
    for value in chamfer_values:
        yield {
            "case_id": "chamfer_distance_{}".format(str(value).replace(".", "_")),
            "feature_type": "chamfer",
            "base_model": "box_20_12_8",
            "parameter_name": "distance",
            "parameter_value": value,
            "operation": "box.makeChamfer(distance, all_edges)",
            "factory": lambda distance=value: _chamfer_case(distance),
        }
    for value in hole_values:
        yield {
            "case_id": "hole_radius_{}".format(str(value).replace(".", "_")),
            "feature_type": "hole",
            "base_model": "plate_30_20_6",
            "parameter_name": "radius",
            "parameter_value": value,
            "operation": "plate.cut(cylinder)",
            "factory": lambda radius=value: _hole_case(radius),
        }


def run(mode="quick"):
    rows = []
    doc_entries = []
    log_lines = ["mode: {}".format(mode)]
    for case in _cases(mode):
        shape, metrics = measure_shape(case["factory"])
        row = {
            "module": MODULE,
            "case_id": case["case_id"],
            "feature_type": case["feature_type"],
            "base_model": case["base_model"],
            "parameter_name": case["parameter_name"],
            "parameter_value": case["parameter_value"],
            "operation": case["operation"],
        }
        row.update(metrics)
        row["status"] = classify_status(
            success=metrics["success"],
            is_valid=metrics["is_valid"],
            error_message=metrics["error_message"],
        )
        rows.append(row)
        if shape is not None:
            doc_entries.append((case["case_id"], shape))
        log_lines.append("{} -> {}".format(case["case_id"], row["status"]))

    if doc_entries:
        fcstd_path = save_doc_with_shapes(
            "FeatureRobustness", doc_entries, "feature_robustness.FCStd"
        )
        log_lines.append("FCStd: {}".format(fcstd_path))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

