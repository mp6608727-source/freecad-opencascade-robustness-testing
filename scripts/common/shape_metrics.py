import time


METRIC_FIELDS = [
    "success",
    "is_valid",
    "volume",
    "area",
    "face_count",
    "edge_count",
    "vertex_count",
    "bbox",
    "runtime",
    "error_message",
]


def _safe_call(func, default="", errors=None):
    try:
        return func()
    except Exception as exc:
        if errors is not None:
            errors.append(str(exc))
        return default


def bbox_string(bound_box):
    values = [
        bound_box.XMin,
        bound_box.YMin,
        bound_box.ZMin,
        bound_box.XMax,
        bound_box.YMax,
        bound_box.ZMax,
    ]
    return ",".join("{:.9g}".format(value) for value in values)


def collect_shape_metrics(shape, runtime=None, error_message=""):
    errors = []
    if shape is None:
        return {
            "success": False,
            "is_valid": False,
            "volume": "",
            "area": "",
            "face_count": "",
            "edge_count": "",
            "vertex_count": "",
            "bbox": "",
            "runtime": runtime if runtime is not None else "",
            "error_message": error_message or "shape is None",
        }

    metrics = {
        "success": True,
        "is_valid": _safe_call(lambda: bool(shape.isValid()), False, errors),
        "volume": _safe_call(lambda: float(shape.Volume), "", errors),
        "area": _safe_call(lambda: float(shape.Area), "", errors),
        "face_count": _safe_call(lambda: len(shape.Faces), "", errors),
        "edge_count": _safe_call(lambda: len(shape.Edges), "", errors),
        "vertex_count": _safe_call(lambda: len(shape.Vertexes), "", errors),
        "bbox": _safe_call(lambda: bbox_string(shape.BoundBox), "", errors),
        "runtime": runtime if runtime is not None else "",
        "error_message": error_message,
    }
    if errors:
        metrics["success"] = False
        metrics["error_message"] = "; ".join([error_message] + errors).strip("; ")
    return metrics


def measure_shape(factory):
    start = time.perf_counter()
    try:
        shape = factory()
        runtime = time.perf_counter() - start
        return shape, collect_shape_metrics(shape, runtime=runtime)
    except Exception as exc:
        runtime = time.perf_counter() - start
        return None, collect_shape_metrics(None, runtime=runtime, error_message=repr(exc))

