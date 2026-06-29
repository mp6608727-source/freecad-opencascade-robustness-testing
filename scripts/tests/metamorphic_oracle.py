import FreeCAD
import Part

from common.geometry_utils import make_reference_boolean_pair, rotated, translated
from common.io_utils import finalize_module
from common.status_rules import classify_status, relative_error


MODULE = "metamorphic_oracle"
CSV_FILE = "metamorphic_oracle.csv"
TOLERANCE = 1e-6


FIELDNAMES = [
    "module",
    "case_id",
    "relation_type",
    "volume_error",
    "area_error",
    "tolerance",
    "is_valid",
    "status",
    "error_message",
]


def _compare_shapes(case_id, relation_type, left, right, tolerance=TOLERANCE):
    volume_error = relative_error(left.Volume, right.Volume)
    area_error = relative_error(left.Area, right.Area)
    is_valid = bool(left.isValid() and right.isValid())
    status = classify_status(
        success=True,
        is_valid=is_valid,
        volume_error=volume_error,
        area_error=area_error,
        tolerance=tolerance,
        warning_tolerance=tolerance * 10,
    )
    return {
        "module": MODULE,
        "case_id": case_id,
        "relation_type": relation_type,
        "volume_error": volume_error,
        "area_error": area_error,
        "tolerance": tolerance,
        "is_valid": is_valid,
        "status": status,
        "error_message": "",
    }


def _row_from_error(case_id, relation_type, exc):
    return {
        "module": MODULE,
        "case_id": case_id,
        "relation_type": relation_type,
        "volume_error": "",
        "area_error": "",
        "tolerance": TOLERANCE,
        "is_valid": False,
        "status": "CRASH",
        "error_message": repr(exc),
    }


def _numeric_relation(case_id, relation_type, lhs, rhs, is_valid=True):
    error = relative_error(lhs, rhs)
    status = classify_status(
        success=True,
        is_valid=is_valid,
        volume_error=error,
        tolerance=TOLERANCE,
        warning_tolerance=TOLERANCE * 10,
    )
    return {
        "module": MODULE,
        "case_id": case_id,
        "relation_type": relation_type,
        "volume_error": error,
        "area_error": "",
        "tolerance": TOLERANCE,
        "is_valid": is_valid,
        "status": status,
        "error_message": "",
    }


def run(mode="quick"):
    rows = []
    log_lines = ["mode: {}".format(mode), "tolerance: {}".format(TOLERANCE)]
    a, b = make_reference_boolean_pair()
    extra = []
    if mode == "full":
        extra.append(
            (
                Part.makeCylinder(4, 18),
                Part.makeSphere(6, FreeCAD.Vector(3, 0, 7)),
            )
        )
    pairs = [(a, b)] + extra

    for index, (left, right) in enumerate(pairs):
        prefix = "pair_{}".format(index)
        checks = [
            (
                "{}_translation_invariant".format(prefix),
                "rigid_translation_volume_area_invariant",
                lambda l=left: _compare_shapes(
                    "{}_translation_invariant".format(prefix),
                    "rigid_translation_volume_area_invariant",
                    l,
                    translated(l, (12, -5, 3)),
                ),
            ),
            (
                "{}_rotation_invariant".format(prefix),
                "rigid_rotation_volume_area_invariant",
                lambda l=left: _compare_shapes(
                    "{}_rotation_invariant".format(prefix),
                    "rigid_rotation_volume_area_invariant",
                    l,
                    rotated(l, 37, axis=(0, 0, 1)),
                ),
            ),
            (
                "{}_fuse_commutative".format(prefix),
                "A_fuse_B_equals_B_fuse_A",
                lambda l=left, r=right: _compare_shapes(
                    "{}_fuse_commutative".format(prefix),
                    "A_fuse_B_equals_B_fuse_A",
                    l.fuse(r),
                    r.fuse(l),
                ),
            ),
            (
                "{}_common_commutative".format(prefix),
                "A_common_B_equals_B_common_A",
                lambda l=left, r=right: _compare_shapes(
                    "{}_common_commutative".format(prefix),
                    "A_common_B_equals_B_common_A",
                    l.common(r),
                    r.common(l),
                ),
            ),
            (
                "{}_fuse_common_volume_identity".format(prefix),
                "V_fuse_plus_V_common_equals_V_A_plus_V_B",
                lambda l=left, r=right: _numeric_relation(
                    "{}_fuse_common_volume_identity".format(prefix),
                    "V_fuse_plus_V_common_equals_V_A_plus_V_B",
                    l.fuse(r).Volume + l.common(r).Volume,
                    l.Volume + r.Volume,
                    l.fuse(r).isValid() and l.common(r).isValid(),
                ),
            ),
            (
                "{}_cut_common_volume_identity".format(prefix),
                "V_cut_plus_V_common_equals_V_A",
                lambda l=left, r=right: _numeric_relation(
                    "{}_cut_common_volume_identity".format(prefix),
                    "V_cut_plus_V_common_equals_V_A",
                    l.cut(r).Volume + l.common(r).Volume,
                    l.Volume,
                    l.cut(r).isValid() and l.common(r).isValid(),
                ),
            ),
        ]
        for case_id, relation_type, factory in checks:
            try:
                row = factory()
            except Exception as exc:
                row = _row_from_error(case_id, relation_type, exc)
            rows.append(row)
            log_lines.append("{} -> {}".format(row["case_id"], row["status"]))

    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()

