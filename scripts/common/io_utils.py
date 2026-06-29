import csv
import json
import os
import re
from datetime import datetime


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
CSV_DIR = os.path.join(RESULTS_DIR, "csv")
LOG_DIR = os.path.join(RESULTS_DIR, "logs")
EXPORT_DIR = os.path.join(RESULTS_DIR, "exports")
FCSTD_DIR = os.path.join(RESULTS_DIR, "fcstd")
FAILURE_DIR = os.path.join(RESULTS_DIR, "failure_cases")
SUMMARY_DIR = os.path.join(RESULTS_DIR, "summary")


def ensure_result_dirs():
    for path in [
        RESULTS_DIR,
        CSV_DIR,
        LOG_DIR,
        EXPORT_DIR,
        FCSTD_DIR,
        FAILURE_DIR,
        SUMMARY_DIR,
    ]:
        os.makedirs(path, exist_ok=True)


def safe_name(value):
    text = str(value)
    text = re.sub(r"[^A-Za-z0-9_.-]+", "_", text)
    return text.strip("_") or "case"


def relpath(path):
    try:
        return os.path.relpath(path, PROJECT_ROOT)
    except ValueError:
        return path


def write_csv(filename, rows, fieldnames=None):
    ensure_result_dirs()
    path = os.path.join(CSV_DIR, filename)
    if fieldnames is None:
        fieldnames = []
        for row in rows:
            for key in row.keys():
                if key not in fieldnames:
                    fieldnames.append(key)
    with open(path, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return path


def write_json(path, payload):
    ensure_result_dirs()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
    return path


def save_log(module_name, lines):
    ensure_result_dirs()
    path = os.path.join(LOG_DIR, "{}.log".format(safe_name(module_name)))
    timestamp = datetime.now().isoformat(timespec="seconds")
    content = ["[{}] {}".format(timestamp, module_name)]
    content.extend(str(line) for line in lines)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(content) + "\n")
    return path


def save_failure_case(module_name, case_id, payload):
    ensure_result_dirs()
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = "{}_{}_{}.json".format(
        safe_name(module_name), safe_name(case_id), timestamp
    )
    path = os.path.join(FAILURE_DIR, filename)
    return write_json(path, payload)


def count_statuses(rows):
    counts = {"PASS": 0, "WARNING": 0, "FAIL": 0, "CRASH": 0}
    for row in rows:
        status = str(row.get("status", "")).upper()
        counts[status] = counts.get(status, 0) + 1
    return counts


def finalize_module(module_name, csv_filename, rows, fieldnames, log_lines=None):
    ensure_result_dirs()
    log_lines = list(log_lines or [])
    csv_path = write_csv(csv_filename, rows, fieldnames)
    failures = []
    prefix = safe_name(module_name) + "_"
    for filename in os.listdir(FAILURE_DIR):
        if filename.startswith(prefix) and filename.lower().endswith(".json"):
            os.remove(os.path.join(FAILURE_DIR, filename))
    for row in rows:
        status = str(row.get("status", "")).upper()
        if status in ("WARNING", "FAIL", "CRASH"):
            case_id = row.get("case_id") or row.get("model") or row.get("name") or len(failures)
            failures.append(save_failure_case(module_name, case_id, row))
    counts = count_statuses(rows)
    log_lines.append("CSV: {}".format(csv_path))
    log_lines.append("status_counts: {}".format(counts))
    log_lines.append("failure_cases: {}".format(len(failures)))
    log_path = save_log(module_name, log_lines)
    return {
        "module": module_name,
        "csv": csv_path,
        "log": log_path,
        "rows": len(rows),
        "status_counts": counts,
        "failure_cases": failures,
    }


def project_tree(max_depth=3):
    ensure_result_dirs()
    lines = []
    root_depth = PROJECT_ROOT.rstrip(os.sep).count(os.sep)
    for dirpath, dirnames, filenames in os.walk(PROJECT_ROOT):
        depth = dirpath.rstrip(os.sep).count(os.sep) - root_depth
        if depth > max_depth:
            dirnames[:] = []
            continue
        indent = "  " * depth
        name = os.path.basename(dirpath) if depth else os.path.basename(PROJECT_ROOT)
        lines.append("{}{}/".format(indent, name))
        if depth < max_depth:
            for filename in sorted(filenames):
                lines.append("{}  {}".format(indent, filename))
    return lines
