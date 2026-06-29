import math

import FreeCAD
import Part

from common.io_utils import finalize_module


MODULE = "topological_naming"
CSV_FILE = "topological_naming.csv"


FIELDNAMES = [
    "module",
    "case_id",
    "parameter_name",
    "old_value",
    "new_value",
    "old_face_index",
    "matched_face_index",
    "area_change",
    "center_distance",
    "normal_angle_change",
    "name_stable",
    "geometry_match_found",
    "status",
    "error_message",
]


BASE_PARAMS = {
    "plate_length": 40.0,
    "plate_width": 24.0,
    "plate_thickness": 6.0,
    "hole_radius": 4.0,
}


def _build_model(params):
    plate = Part.makeBox(
        params["plate_length"], params["plate_width"], params["plate_thickness"]
    )
    hole = Part.makeCylinder(
        params["hole_radius"],
        params["plate_thickness"] + 4,
        FreeCAD.Vector(params["plate_length"] / 2, params["plate_width"] / 2, -2),
        FreeCAD.Vector(0, 0, 1),
    )
    return plate.cut(hole)


def _normal(face):
    try:
        u_min, u_max, v_min, v_max = face.ParameterRange
        return face.normalAt((u_min + u_max) / 2.0, (v_min + v_max) / 2.0)
    except Exception:
        return FreeCAD.Vector(0, 0, 0)


def _signature(face, index):
    center = face.CenterOfMass
    normal = _normal(face)
    return {
        "index": index,
        "area": float(face.Area),
        "center": center,
        "normal": normal,
    }


def _face_signatures(shape):
    return [_signature(face, index + 1) for index, face in enumerate(shape.Faces)]


def _relative_area_change(old_area, new_area):
    if abs(old_area) < 1e-12:
        return abs(new_area - old_area)
    return abs(new_area - old_area) / abs(old_area)


def _normal_angle(old_normal, new_normal):
    try:
        if old_normal.Length < 1e-12 or new_normal.Length < 1e-12:
            return 0.0
        return math.degrees(old_normal.getAngle(new_normal))
    except Exception:
        return 0.0


def _match_face(old_sig, new_sigs):
    best = None
    best_score = None
    for new_sig in new_sigs:
        area_change = _relative_area_change(old_sig["area"], new_sig["area"])
        center_distance = (old_sig["center"] - new_sig["center"]).Length
        angle_change = _normal_angle(old_sig["normal"], new_sig["normal"])
        score = area_change + center_distance / 50.0 + angle_change / 180.0
        if best_score is None or score < best_score:
            best_score = score
            best = (new_sig, area_change, center_distance, angle_change)
    return best


def _parameter_changes(mode):
    changes = [
        ("plate_length", 40.0, 44.0),
        ("plate_width", 24.0, 28.0),
        ("hole_radius", 4.0, 5.0),
    ]
    if mode == "full":
        changes.extend(
            [
                ("plate_length", 40.0, 34.0),
                ("plate_width", 24.0, 18.0),
                ("hole_radius", 4.0, 2.0),
            ]
        )
    return changes


def run(mode="quick"):
    rows = []
    log_lines = ["mode: {}".format(mode), "naming proxy: Face index labels"]
    base_shape = _build_model(BASE_PARAMS)
    old_sigs = _face_signatures(base_shape)

    for parameter_name, old_value, new_value in _parameter_changes(mode):
        params = dict(BASE_PARAMS)
        params[parameter_name] = new_value
        case_id = "{}_{}_to_{}".format(parameter_name, old_value, new_value)
        try:
            new_shape = _build_model(params)
            new_sigs = _face_signatures(new_shape)
            for old_sig in old_sigs:
                new_sig, area_change, center_distance, angle_change = _match_face(
                    old_sig, new_sigs
                )
                name_stable = old_sig["index"] == new_sig["index"]
                geometry_match_found = (
                    area_change <= 0.35 and center_distance <= 12 and angle_change <= 10
                )
                status = "PASS"
                if not geometry_match_found:
                    status = "FAIL"
                elif not name_stable:
                    status = "WARNING"
                rows.append(
                    {
                        "module": MODULE,
                        "case_id": case_id,
                        "parameter_name": parameter_name,
                        "old_value": old_value,
                        "new_value": new_value,
                        "old_face_index": old_sig["index"],
                        "matched_face_index": new_sig["index"],
                        "area_change": area_change,
                        "center_distance": center_distance,
                        "normal_angle_change": angle_change,
                        "name_stable": name_stable,
                        "geometry_match_found": geometry_match_found,
                        "status": status,
                        "error_message": "",
                    }
                )
        except Exception as exc:
            rows.append(
                {
                    "module": MODULE,
                    "case_id": case_id,
                    "parameter_name": parameter_name,
                    "old_value": old_value,
                    "new_value": new_value,
                    "old_face_index": "",
                    "matched_face_index": "",
                    "area_change": "",
                    "center_distance": "",
                    "normal_angle_change": "",
                    "name_stable": False,
                    "geometry_match_found": False,
                    "status": "CRASH",
                    "error_message": repr(exc),
                }
            )
        log_lines.append("{} done".format(case_id))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

