def relative_error(actual, expected):
    if expected in ("", None) or actual in ("", None):
        return ""
    actual = float(actual)
    expected = float(expected)
    if abs(expected) < 1e-12:
        return abs(actual - expected)
    return abs(actual - expected) / abs(expected)


def _as_float_or_none(value):
    if value in ("", None):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def classify_status(
    success=True,
    is_valid=True,
    volume_error=None,
    area_error=None,
    tolerance=1e-6,
    warning_tolerance=None,
    error_message="",
):
    warning_tolerance = warning_tolerance if warning_tolerance is not None else tolerance * 10
    if not success and error_message:
        return "CRASH"
    if not success:
        return "FAIL"
    if str(is_valid).lower() == "false":
        return "FAIL"

    worst_error = 0.0
    for value in [volume_error, area_error]:
        numeric = _as_float_or_none(value)
        if numeric is not None:
            worst_error = max(worst_error, abs(numeric))

    if worst_error > warning_tolerance:
        return "FAIL"
    if worst_error > tolerance:
        return "WARNING"
    if error_message:
        return "WARNING"
    return "PASS"


def status_for_metrics(metrics, tolerance=1e-6, warning_tolerance=None):
    return classify_status(
        success=not bool(metrics.get("error_message")),
        is_valid=metrics.get("is_valid", False),
        volume_error=metrics.get("volume_error", ""),
        area_error=metrics.get("area_error", ""),
        tolerance=tolerance,
        warning_tolerance=warning_tolerance,
        error_message=metrics.get("error_message", ""),
    )

