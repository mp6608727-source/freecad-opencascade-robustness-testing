import FreeCAD
import Part

from common.geometry_utils import export_shape, save_doc_with_shapes
from common.io_utils import finalize_module
from common.shape_metrics import METRIC_FIELDS, collect_shape_metrics
from common.status_rules import classify_status


MODULE = "parametric_recompute"
CSV_FILE = "parametric_recompute.csv"


FIELDNAMES = [
    "module",
    "case_id",
    "parameter_name",
    "parameter_value",
    "plate_length",
    "plate_width",
    "plate_thickness",
    "hole_radius",
    "fillet_radius",
    "chamfer_distance",
    "volume_delta",
    "area_delta",
    "face_count_delta",
    "edge_count_delta",
    "export_step_ok",
    "export_stl_ok",
    "export_error_message",
] + METRIC_FIELDS + ["status"]


BASE_PARAMS = {
    "plate_length": 40.0,
    "plate_width": 24.0,
    "plate_thickness": 6.0,
    "hole_radius": 4.0,
    "fillet_radius": 0.6,
    "chamfer_distance": 0.4,
}


def _build_model(params):
    length = params["plate_length"]
    width = params["plate_width"]
    thickness = params["plate_thickness"]
    hole_radius = params["hole_radius"]
    fillet_radius = params["fillet_radius"]
    chamfer_distance = params["chamfer_distance"]

    plate = Part.makeBox(length, width, thickness)
    hole = Part.makeCylinder(
        hole_radius,
        thickness + 4,
        FreeCAD.Vector(length / 2, width / 2, -2),
        FreeCAD.Vector(0, 0, 1),
    )
    shape = plate.cut(hole)
    warnings = []
    if fillet_radius > 0:
        try:
            shape = shape.makeFillet(
                fillet_radius, shape.Edges[: min(4, len(shape.Edges))]
            )
        except Exception as exc:
            warnings.append("fillet fallback: {}".format(repr(exc)))
    if chamfer_distance > 0:
        try:
            shape = shape.makeChamfer(
                chamfer_distance, shape.Edges[-min(4, len(shape.Edges)) :]
            )
        except Exception as exc:
            warnings.append("chamfer fallback: {}".format(repr(exc)))
    return shape, "; ".join(warnings)


def _parameter_sets(mode):
    variants = {
        "plate_length": [32.0, 48.0],
        "plate_width": [18.0, 30.0],
        "plate_thickness": [4.0, 9.0],
        "hole_radius": [2.0, 7.0],
        "fillet_radius": [0.2, 1.2],
        "chamfer_distance": [0.1, 1.0],
    }
    if mode != "full":
        variants = {key: values[:1] for key, values in variants.items()}

    yield "baseline", "", dict(BASE_PARAMS)
    for parameter_name, values in variants.items():
        for value in values:
            params = dict(BASE_PARAMS)
            params[parameter_name] = value
            case_id = "{}_{}".format(parameter_name, str(value).replace(".", "_"))
            yield case_id, parameter_name, params


def _export_round(case_id, shape):
    export_error = ""
    step_ok = False
    stl_ok = False
    try:
        export_shape(shape, "parametric_{}_step".format(case_id), "STEP")
        step_ok = True
    except Exception as exc:
        export_error += "STEP: {}; ".format(repr(exc))
    try:
        export_shape(shape, "parametric_{}_stl".format(case_id), "STL")
        stl_ok = True
    except Exception as exc:
        export_error += "STL: {}; ".format(repr(exc))
    return step_ok, stl_ok, export_error.strip()


def run(mode="quick"):
    rows = []
    doc_entries = []
    previous_metrics = None
    log_lines = ["mode: {}".format(mode)]
    for case_id, parameter_name, params in _parameter_sets(mode):
        import time

        start = time.perf_counter()
        try:
            shape, build_warning = _build_model(params)
            runtime = time.perf_counter() - start
            metrics = collect_shape_metrics(
                shape, runtime=runtime, error_message=build_warning
            )
        except Exception as exc:
            shape = None
            runtime = time.perf_counter() - start
            metrics = collect_shape_metrics(None, runtime=runtime, error_message=repr(exc))
        step_ok, stl_ok, export_error = (False, False, "shape build failed")
        if shape is not None:
            step_ok, stl_ok, export_error = _export_round(case_id, shape)

        volume_delta = ""
        area_delta = ""
        face_count_delta = ""
        edge_count_delta = ""
        if previous_metrics and metrics["success"]:
            volume_delta = float(metrics["volume"]) - float(previous_metrics["volume"])
            area_delta = float(metrics["area"]) - float(previous_metrics["area"])
            face_count_delta = int(metrics["face_count"]) - int(previous_metrics["face_count"])
            edge_count_delta = int(metrics["edge_count"]) - int(previous_metrics["edge_count"])
        if metrics["success"]:
            previous_metrics = metrics

        row = {
            "module": MODULE,
            "case_id": case_id,
            "parameter_name": parameter_name,
            "parameter_value": params.get(parameter_name, ""),
            "plate_length": params["plate_length"],
            "plate_width": params["plate_width"],
            "plate_thickness": params["plate_thickness"],
            "hole_radius": params["hole_radius"],
            "fillet_radius": params["fillet_radius"],
            "chamfer_distance": params["chamfer_distance"],
            "volume_delta": volume_delta,
            "area_delta": area_delta,
            "face_count_delta": face_count_delta,
            "edge_count_delta": edge_count_delta,
            "export_step_ok": step_ok,
            "export_stl_ok": stl_ok,
            "export_error_message": export_error,
        }
        row.update(metrics)
        warning = export_error if not (step_ok and stl_ok) else metrics["error_message"]
        status = classify_status(
            success=metrics["success"],
            is_valid=metrics["is_valid"],
            error_message=warning,
        )
        if status == "PASS" and face_count_delta != "" and abs(int(face_count_delta)) > 12:
            status = "WARNING"
        row["status"] = status
        rows.append(row)
        if shape is not None:
            doc_entries.append((case_id, shape))
        log_lines.append("{} -> {}".format(case_id, row["status"]))

    if doc_entries:
        fcstd_path = save_doc_with_shapes(
            "ParametricRecompute", doc_entries, "parametric_recompute.FCStd"
        )
        log_lines.append("FCStd: {}".format(fcstd_path))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()
