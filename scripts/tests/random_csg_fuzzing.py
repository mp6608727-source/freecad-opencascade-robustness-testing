import json
import random

import FreeCAD
import Part

from common.geometry_utils import rotated, scaled, translated
from common.io_utils import finalize_module
from common.shape_metrics import METRIC_FIELDS, measure_shape
from common.status_rules import classify_status


MODULE = "random_csg_fuzzing"
CSV_FILE = "random_csg_fuzzing.csv"
BASE_SEED = 20260628


FIELDNAMES = [
    "module",
    "case_id",
    "seed",
    "primitive_parameters",
    "operation_sequence",
] + METRIC_FIELDS + ["status"]


def _rand_range(rng, low, high):
    return low + (high - low) * rng.random()


def _primitive(rng):
    primitive_type = rng.choice(["box", "sphere", "cylinder", "cone", "torus"])
    if primitive_type == "box":
        dx = _rand_range(rng, 4, 14)
        dy = _rand_range(rng, 4, 14)
        dz = _rand_range(rng, 4, 14)
        shape = Part.makeBox(dx, dy, dz)
        params = {"type": "box", "dx": dx, "dy": dy, "dz": dz}
    elif primitive_type == "sphere":
        radius = _rand_range(rng, 2, 7)
        shape = Part.makeSphere(radius)
        params = {"type": "sphere", "radius": radius}
    elif primitive_type == "cylinder":
        radius = _rand_range(rng, 2, 6)
        height = _rand_range(rng, 5, 16)
        shape = Part.makeCylinder(radius, height)
        params = {"type": "cylinder", "radius": radius, "height": height}
    elif primitive_type == "cone":
        radius1 = _rand_range(rng, 2, 6)
        radius2 = _rand_range(rng, 0.5, 4)
        height = _rand_range(rng, 5, 16)
        shape = Part.makeCone(radius1, radius2, height)
        params = {
            "type": "cone",
            "radius1": radius1,
            "radius2": radius2,
            "height": height,
        }
    else:
        major = _rand_range(rng, 4, 8)
        minor = _rand_range(rng, 0.7, min(major / 3, 2.0))
        shape = Part.makeTorus(major, minor)
        params = {"type": "torus", "major_radius": major, "minor_radius": minor}

    vector = (
        _rand_range(rng, -8, 8),
        _rand_range(rng, -8, 8),
        _rand_range(rng, -4, 8),
    )
    angle = _rand_range(rng, 0, 90)
    scale = _rand_range(rng, 0.75, 1.25)
    shape = translated(rotated(scaled(shape, scale), angle), vector)
    params["transform"] = {"translate": vector, "rotate_z": angle, "scale": scale}
    return shape, params


def _apply_operation(current, other, operation):
    if operation == "fuse":
        return current.fuse(other)
    if operation == "cut":
        return current.cut(other)
    if operation == "common":
        return current.common(other)
    raise ValueError(operation)


def _case_factory(seed, steps):
    def factory():
        rng = random.Random(seed)
        current, first_params = _primitive(rng)
        operations = [{"initial": first_params}]
        for step_index in range(steps):
            other, params = _primitive(rng)
            operation = rng.choice(["fuse", "cut", "common"])
            current = _apply_operation(current, other, operation)
            operations.append(
                {
                    "step": step_index + 1,
                    "operation": operation,
                    "operand": params,
                }
            )
        return current, operations

    return factory


def _run_single(case_index, mode):
    seed = BASE_SEED + case_index
    steps = 2 if mode == "quick" else 3
    operations_holder = []

    def shape_factory():
        shape, operations = _case_factory(seed, steps)()
        operations_holder[:] = operations
        return shape

    shape, metrics = measure_shape(shape_factory)
    operations = list(operations_holder)
    first = operations[0] if operations else {}
    row = {
        "module": MODULE,
        "case_id": "fuzz_{:03d}".format(case_index),
        "seed": seed,
        "primitive_parameters": json.dumps(first, ensure_ascii=False, sort_keys=True),
        "operation_sequence": json.dumps(operations, ensure_ascii=False, sort_keys=True),
    }
    row.update(metrics)
    row["status"] = classify_status(
        success=metrics["success"],
        is_valid=metrics["is_valid"],
        error_message=metrics["error_message"],
    )
    return row


def run(mode="quick"):
    count = 300 if mode == "full" else 30
    rows = []
    log_lines = ["mode: {}".format(mode), "base_seed: {}".format(BASE_SEED)]
    for case_index in range(count):
        row = _run_single(case_index, mode)
        rows.append(row)
        log_lines.append("{} -> {}".format(row["case_id"], row["status"]))
    return finalize_module(MODULE, CSV_FILE, rows, FIELDNAMES, log_lines)


if __name__ == "__main__":
    run()
