#!/usr/bin/env python3
"""Validate NoETL benchmark CSVs and the CI timing CSVs.

Python standard library only. Run from anywhere inside the repository:

    python3 scripts/validate.py
    python3 scripts/validate.py --append-only-base origin/main

Exit 0 when every check passes, 1 otherwise. The append-only check
compares parsed CSV rows with a git revision: existing rows must be an
unchanged prefix. New files are allowed.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path


RESULT_COLUMNS = [
    "recorded_at",
    "component",
    "version",
    "commit_sha",
    "machine_name",
    "machine_arch",
    "machine_cpu",
    "machine_cores",
    "machine_ram_gb",
    "command",
    "metric",
    "value",
    "unit",
    "run_url",
    "notes",
]

RUN_COLUMNS = [
    "recorded_at",
    "repo",
    "workflow_name",
    "workflow_id",
    "workflow_path",
    "run_name",
    "run_id",
    "run_number",
    "run_attempt",
    "run_url",
    "head_sha",
    "branch",
    "event",
    "conclusion",
    "created_at",
    "run_started_at",
    "updated_at",
    "duration_seconds",
    "job_durations",
]

JOB_COLUMNS = [
    "recorded_at",
    "repo",
    "run_id",
    "job_id",
    "job_name",
    "job_url",
    "status",
    "conclusion",
    "started_at",
    "completed_at",
    "duration_seconds",
    "runner_name",
    "runner_group",
    "labels",
]

JSON_REQUIRED = [
    "recorded_at",
    "component",
    "version",
    "commit_sha",
    "machine",
    "command",
    "metric",
    "value",
    "unit",
]

MACHINE_REQUIRED = ["name", "arch", "cpu", "cores", "ram_gb"]
ARCHS = ["amd64", "arm64"]
UNITS = [
    "s",
    "ms",
    "us",
    "ns",
    "bytes",
    "eps",
    "qps",
    "Kelem/s",
    "Melem/s",
    "MiB/s",
    "count",
    "B/element",
]
CLASSES = {"runtime", "infra", "docs"}
CATEGORIES = {
    "build",
    "cargo",
    "test",
    "image",
    "cluster",
    "resource",
    "throughput",
    "latency",
    "storage",
    "lifecycle",
    "scale",
    "bench",
}

EXPECTED_VERSION_PATTERN = (
    r"^(unreleased-[0-9a-f]{12}|v[0-9]+\.[0-9]+\.[0-9]+([-+][0-9A-Za-z.]+)?)$"
)
EXPECTED_SHA_PATTERN = r"^[0-9a-f]{40}$"
EXPECTED_MACHINE_PATTERN = r"^[a-z0-9][a-z0-9._-]{0,63}$"

# Longest suffix first so `_ms` wins over a trailing `s`.
SUFFIX_UNITS = (
    ("_ms", "ms"),
    ("_us", "us"),
    ("_ns", "ns"),
    ("_bytes", "bytes"),
    ("_eps", "eps"),
    ("_qps", "qps"),
    ("_s", "s"),
)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUMBER_RE = re.compile(r"^(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?$")
CORES_RE = re.compile(r"^[1-9]\d*$")
URL_RE = re.compile(r"^https://\S+$")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
INT_RE = re.compile(r"^-?\d+$")
NONNEG_INT_RE = re.compile(r"^\d+$")
METRIC_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ALIAS_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
IPV4_RE = re.compile(
    r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b"
)
IPV6_RE = re.compile(r"(?i)\b(?:[0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}\b")
MAC_RE = re.compile(r"(?i)\b[0-9a-f]{2}(?::[0-9a-f]{2}){5}\b")
SECRET_RE = re.compile(
    r"(?i)(ghp_[A-Za-z0-9]|github_pat_|-----BEGIN|"
    r"(?:api[_-]?key|secret|password|token)\s*[:=])"
)
CONCURRENCY_RE = re.compile(r"(?:^|[;\s])concurrency=([1-9]\d*)(?:$|[;\s])")
BLOCKED_MACHINE = {
    "unknown",
    "n/a",
    "na",
    "none",
    "null",
    "todo",
    "tbd",
    "test",
    "example",
    "changeme",
    "xxx",
    "redacted",
}

PROTECTED_EXACT = {"ci/ci_runs.csv", "ci/ci_jobs.csv"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def ok(self) -> bool:
        return not self.errors


def find_root(start: Path) -> Path:
    current = start.resolve()
    for candidate in (current, *current.parents):
        if (candidate / "schema" / "result.csv").is_file() and (
            candidate / "scripts" / "validate.py"
        ).is_file():
            return candidate
    raise SystemExit(
        "schema/result.csv not found; run from the benchmarks repository "
        "or pass --root"
    )


def read_text(path: Path, report: Report) -> str | None:
    try:
        data = path.read_bytes()
    except OSError as exc:
        report.error(f"{path}: {exc}")
        return None
    if b"\r" in data:
        report.error(f"{rel_label(path)}: carriage return found; use LF line endings")
    if b"\x00" in data:
        report.error(f"{rel_label(path)}: NUL byte found")
        return None
    try:
        return data.decode("utf-8")
    except UnicodeError as exc:
        report.error(f"{rel_label(path)}: not UTF-8 ({exc})")
        return None


def rel_label(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def parse_csv(text: str, label: str, report: Report) -> list[list[str]] | None:
    try:
        rows = list(csv.reader(io.StringIO(text, newline="")))
    except csv.Error as exc:
        report.error(f"{label}: CSV parse error: {exc}")
        return None
    for index, row in enumerate(rows, start=1):
        if not row:
            report.error(f"{label}:{index}: blank line")
        elif any("\n" in cell or "\r" in cell for cell in row):
            report.error(f"{label}:{index}: cell contains a newline")
    return rows


def load_csv(path: Path, report: Report) -> list[list[str]] | None:
    text = read_text(path, report)
    if text is None:
        return None
    if text and not text.endswith("\n"):
        report.error(f"{rel_label(path)}: file must end with a newline")
    return parse_csv(text, rel_label(path), report)


def header_and_data(
    rows: list[list[str]] | None, label: str, expected: list[str], report: Report
) -> list[dict[str, str]] | None:
    if rows is None:
        return None
    if not rows:
        report.error(f"{label}: missing header")
        return None
    header = rows[0]
    if header != expected:
        report.error(
            f"{label}: header is {header!r}; expected {expected!r}"
        )
        return None
    data: list[dict[str, str]] = []
    width = len(expected)
    ok = True
    for index, row in enumerate(rows[1:], start=2):
        if len(row) != width:
            report.error(
                f"{label}:{index}: {len(row)} columns; expected {width}"
            )
            ok = False
            continue
        data.append(dict(zip(expected, row)))
    if not ok:
        return None
    return data


def valid_date(value: str) -> bool:
    if not DATE_RE.fullmatch(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def valid_timestamp(value: str) -> bool:
    if not TS_RE.fullmatch(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def suffix_unit(metric: str) -> str | None:
    for suffix, unit in SUFFIX_UNITS:
        if metric.endswith(suffix):
            return unit
    return None


def check_schema_documents(report: Report, components: list[str], metrics: list[str]) -> None:
    schema_path = ROOT / "schema" / "result.schema.json"
    text = read_text(schema_path, report)
    if text is None:
        return
    try:
        schema = json.loads(text)
    except json.JSONDecodeError as exc:
        report.error(f"schema/result.schema.json: {exc}")
        return

    if schema.get("additionalProperties") is not False:
        report.error("schema/result.schema.json: additionalProperties must be false")
    if schema.get("required") != JSON_REQUIRED:
        report.error(
            "schema/result.schema.json: required list does not match "
            f"{JSON_REQUIRED}"
        )
    props = schema.get("properties", {})
    enum = props.get("component", {}).get("enum")
    if enum != components:
        report.error(
            "schema/result.schema.json: component enum does not match "
            "schema/components.csv"
        )
    if props.get("version", {}).get("pattern") != EXPECTED_VERSION_PATTERN:
        report.error("schema/result.schema.json: version pattern drifted")
    if props.get("commit_sha", {}).get("pattern") != EXPECTED_SHA_PATTERN:
        report.error("schema/result.schema.json: commit_sha pattern drifted")
    if props.get("unit", {}).get("enum") != UNITS:
        report.error("schema/result.schema.json: unit enum drifted")
    machine = props.get("machine", {})
    if machine.get("additionalProperties") is not False:
        report.error("schema/result.schema.json: machine.additionalProperties must be false")
    if machine.get("required") != MACHINE_REQUIRED:
        report.error("schema/result.schema.json: machine.required drifted")
    machine_props = machine.get("properties", {})
    if machine_props.get("arch", {}).get("enum") != ARCHS:
        report.error("schema/result.schema.json: machine.arch enum drifted")
    if machine_props.get("name", {}).get("pattern") != EXPECTED_MACHINE_PATTERN:
        report.error("schema/result.schema.json: machine.name pattern drifted")
    for optional in ("run_url", "notes"):
        if optional not in props:
            report.error(f"schema/result.schema.json: missing property {optional}")

    header_rows = load_csv(ROOT / "schema" / "result.csv", report)
    if header_rows is not None:
        if header_rows != [RESULT_COLUMNS]:
            report.error(
                "schema/result.csv: must be the header row and nothing else"
            )

    schema_doc = read_text(ROOT / "schema" / "README.md", report)
    if schema_doc is not None:
        for column in RESULT_COLUMNS:
            needle = "| `" + column + "` |"
            if needle not in schema_doc:
                report.error(
                    f"schema/README.md: missing column documentation for {column}"
                )

    metrics_doc = read_text(ROOT / "schema" / "metrics.md", report)
    if metrics_doc is not None:
        for metric in metrics:
            needle = "| " + metric + " |"
            if needle not in metrics_doc:
                report.error(f"schema/metrics.md: missing table row for {metric}")

    readme = read_text(ROOT / "README.md", report)
    contributing = read_text(ROOT / "CONTRIBUTING.md", report)
    for label, body in (("README.md", readme), ("CONTRIBUTING.md", contributing)):
        if body is None:
            continue
        if "append-only" not in body.lower():
            report.error(f"{label}: must state that results are append-only")
    if readme is not None:
        for name in components:
            needle = "(components/" + name + "/)"
            if needle not in readme:
                report.error(f"README.md: missing index link {needle}")

    notes = read_text(ROOT / "ci" / "NOTES.md", report)
    if notes is not None:
        for phrase in (
            "dynamic/copilot",
            "Dependabot",
            "Build image on Release",
        ):
            if phrase not in notes:
                report.error(f"ci/NOTES.md: missing caveat {phrase!r}")


def load_components(report: Report) -> list[str]:
    rows = header_and_data(
        load_csv(ROOT / "schema" / "components.csv", report),
        "schema/components.csv",
        ["component", "class", "alias", "repo", "summary"],
        report,
    )
    if rows is None:
        return []
    names: list[str] = []
    seen: set[str] = set()
    for index, row in enumerate(rows, start=2):
        name = row["component"]
        label = f"schema/components.csv:{index}"
        if name in seen:
            report.error(f"{label}: duplicate component {name}")
        seen.add(name)
        names.append(name)
        if row["class"] not in CLASSES:
            report.error(f"{label}: class {row['class']!r} is not one of {sorted(CLASSES)}")
        expected_repo = "https://github.com/noetl/" + name
        if row["repo"] != expected_repo:
            report.error(f"{label}: repo must be {expected_repo}")
        if row["alias"] and not ALIAS_RE.fullmatch(row["alias"]):
            report.error(f"{label}: alias {row['alias']!r} is not a short token")
        if not row["summary"].strip():
            report.error(f"{label}: summary is empty")
        directory = ROOT / "components" / name
        if not directory.is_dir():
            report.error(f"components/{name}: directory missing")
        elif not (directory / "README.md").is_file():
            report.error(f"components/{name}/README.md: missing")
        else:
            body = read_text(directory / "README.md", report)
            if body is not None and expected_repo not in body:
                report.error(
                    f"components/{name}/README.md: must link to {expected_repo}"
                )
    extra = sorted(
        path.name
        for path in (ROOT / "components").iterdir()
        if path.is_dir() and path.name not in seen
    )
    for name in extra:
        report.error(f"components/{name}: not listed in schema/components.csv")
    return names


def load_metrics(report: Report) -> dict[str, str]:
    rows = header_and_data(
        load_csv(ROOT / "schema" / "metrics.csv", report),
        "schema/metrics.csv",
        ["metric", "unit", "category", "summary"],
        report,
    )
    catalog: dict[str, str] = {}
    if rows is None:
        return catalog
    for index, row in enumerate(rows, start=2):
        metric = row["metric"]
        label = f"schema/metrics.csv:{index}"
        if not METRIC_RE.fullmatch(metric):
            report.error(f"{label}: metric {metric!r} is not snake_case")
        if metric in catalog:
            report.error(f"{label}: duplicate metric {metric}")
        if row["unit"] not in UNITS:
            report.error(f"{label}: unit {row['unit']!r} is not one of {UNITS}")
        if row["category"] not in CATEGORIES:
            report.error(f"{label}: category {row['category']!r} is unknown")
        if not row["summary"].strip():
            report.error(f"{label}: summary is empty")
        expected = suffix_unit(metric)
        if expected is not None and row["unit"] != expected:
            report.error(
                f"{label}: {metric} ends with a {expected} suffix but unit is {row['unit']}"
            )
        catalog[metric] = row["unit"]
    return catalog


def check_privacy(label: str, row: dict[str, str], report: Report) -> None:
    for column, value in row.items():
        if SECRET_RE.search(value):
            report.error(f"{label}: {column} looks like a secret")
        def ipv6_hit(text: str) -> bool:
            for match in IPV6_RE.finditer(text):
                found = match.group()
                # `drain::feed` contains a bare `::`. Clock times are `10:55:35`.
                if not re.search(r"[0-9A-Fa-f]", found):
                    continue
                if re.fullmatch(r"\d{1,2}:\d{2}:\d{2}", found):
                    continue
                return True
            return False

        if IPV4_RE.search(value) or MAC_RE.search(value) or ipv6_hit(value):
            report.error(f"{label}: {column} contains a network address")


def check_result_row(
    label: str,
    row: dict[str, str],
    directory_component: str,
    directory_version: str,
    components: set[str],
    metrics: dict[str, str],
    report: Report,
) -> None:
    for column, value in row.items():
        if value != value.strip():
            report.error(f"{label}: {column} has leading or trailing whitespace")

    if not valid_date(row["recorded_at"]):
        report.error(f"{label}: recorded_at must be a real YYYY-MM-DD date")
    if row["component"] not in components:
        report.error(f"{label}: component {row['component']!r} is not in schema/components.csv")
    if row["component"] != directory_component:
        report.error(
            f"{label}: component {row['component']!r} does not match directory {directory_component}"
        )
    if not re.fullmatch(EXPECTED_VERSION_PATTERN, row["version"]):
        report.error(f"{label}: version {row['version']!r} is not a release tag or unreleased-<12 hex>")
    if row["version"] != directory_version:
        report.error(
            f"{label}: version {row['version']!r} does not match directory {directory_version}"
        )
    if not re.fullmatch(EXPECTED_SHA_PATTERN, row["commit_sha"]):
        report.error(f"{label}: commit_sha must be 40 lowercase hex digits")
    elif row["version"].startswith("unreleased-"):
        short = row["version"].removeprefix("unreleased-")
        if not row["commit_sha"].startswith(short):
            report.error(f"{label}: unreleased version {short} is not a prefix of commit_sha")

    if not re.fullmatch(EXPECTED_MACHINE_PATTERN, row["machine_name"]):
        report.error(f"{label}: machine_name must be a short lowercase label")
    if row["machine_name"] in BLOCKED_MACHINE or row["machine_cpu"].strip().lower() in BLOCKED_MACHINE:
        report.error(f"{label}: machine_name and machine_cpu must be read from the machine, not a placeholder")
    if row["machine_arch"] not in ARCHS:
        report.error(f"{label}: machine_arch must be amd64 or arm64")
    if not row["machine_cpu"].strip():
        report.error(f"{label}: machine_cpu is empty")
    if not CORES_RE.fullmatch(row["machine_cores"]):
        report.error(f"{label}: machine_cores must be a positive integer")
    if not NUMBER_RE.fullmatch(row["machine_ram_gb"]):
        report.error(f"{label}: machine_ram_gb must be a positive number")
    else:
        ram = float(row["machine_ram_gb"])
        if not (ram > 0):
            report.error(f"{label}: machine_ram_gb must be greater than 0")

    if not row["command"].strip():
        report.error(f"{label}: command is empty")
    metric = row["metric"]
    if metric not in metrics:
        report.error(f"{label}: metric {metric!r} is not in schema/metrics.csv")
    elif row["unit"] != metrics[metric]:
        report.error(
            f"{label}: unit {row['unit']!r} does not match {metrics[metric]!r} for {metric}"
        )
    if not NUMBER_RE.fullmatch(row["value"]):
        report.error(f"{label}: value must be a non-negative number with no thousands separator")
    else:
        number = float(row["value"])
        if number < 0 or number != number or number == float("inf"):
            report.error(f"{label}: value must be a finite non-negative number")

    if row["run_url"] and not URL_RE.fullmatch(row["run_url"]):
        report.error(f"{label}: run_url must be an https URL or empty")

    notes = row["notes"]
    if metric.startswith("concurrent_") and not CONCURRENCY_RE.search(notes):
        report.error(f"{label}: {metric} notes must include concurrency=<positive integer>")
    if metric == "storage_bytes_per_million" and not re.search(
        r"\b(?:events|elements)\b", notes, re.IGNORECASE
    ):
        report.error(f"{label}: storage_bytes_per_million notes must say events or elements")

    check_privacy(label, row, report)


def check_result_files(report: Report, components: set[str], metrics: dict[str, str]) -> int:
    count = 0
    seen: list[Path] = []
    for path in ROOT.rglob("results.csv"):
        if ".git" in path.parts:
            continue
        seen.append(path)
        relative = path.relative_to(ROOT)
        parts = relative.parts
        if len(parts) != 4 or parts[0] != "components" or parts[3] != "results.csv":
            report.error(f"{relative}: results.csv must live at components/<component>/<version>/results.csv")
            continue
        directory_component, directory_version = parts[1], parts[2]
        rows = header_and_data(
            load_csv(path, report), str(relative), RESULT_COLUMNS, report
        )
        if rows is None:
            continue
        if not rows:
            report.error(f"{relative}: header only; add the file with the first measured row")
            continue
        identities = {(row["component"], row["version"], row["commit_sha"]) for row in rows}
        if len(identities) != 1:
            report.error(
                f"{relative}: every row in one version file must share component, version, and commit_sha"
            )
        for index, row in enumerate(rows, start=2):
            check_result_row(
                f"{relative}:{index}",
                row,
                directory_component,
                directory_version,
                components,
                metrics,
                report,
            )
            count += 1
    return count


def check_ci_runs(report: Report) -> tuple[int, set[tuple[str, str]] | None]:
    path = ROOT / "ci" / "ci_runs.csv"
    rows = header_and_data(load_csv(path, report), "ci/ci_runs.csv", RUN_COLUMNS, report)
    keys: set[tuple[str, str]] = set()
    if rows is None:
        return 0, None
    for index, row in enumerate(rows, start=2):
        label = f"ci/ci_runs.csv:{index}"
        if not valid_date(row["recorded_at"]):
            report.error(f"{label}: recorded_at must be a real YYYY-MM-DD date")
        if not REPO_RE.fullmatch(row["repo"]):
            report.error(f"{label}: repo {row['repo']!r} is empty or has unexpected characters")
        for column in (
            "workflow_name",
            "workflow_path",
            "run_name",
            "event",
            "conclusion",
        ):
            if not row[column]:
                report.error(f"{label}: {column} is empty")
        for column in ("workflow_id", "run_id", "run_number", "run_attempt"):
            if not NONNEG_INT_RE.fullmatch(row[column]):
                report.error(f"{label}: {column} must be a non-negative integer")
        if not URL_RE.fullmatch(row["run_url"]):
            report.error(f"{label}: run_url must be an https URL")
        if not re.fullmatch(EXPECTED_SHA_PATTERN, row["head_sha"]):
            report.error(f"{label}: head_sha must be 40 lowercase hex digits")
        for column in ("created_at", "run_started_at", "updated_at"):
            if not valid_timestamp(row[column]):
                report.error(f"{label}: {column} must be a UTC timestamp ending in Z")
        if not INT_RE.fullmatch(row["duration_seconds"]):
            report.error(f"{label}: duration_seconds must be an integer")
        key = (row["recorded_at"], row["run_id"])
        if key in keys:
            report.error(f"{label}: duplicate run_id {row['run_id']} for {row['recorded_at']}")
        keys.add(key)
    return len(rows), keys


def check_ci_jobs(
    report: Report, run_keys: set[tuple[str, str]] | None
) -> int:
    path = ROOT / "ci" / "ci_jobs.csv"
    rows = header_and_data(load_csv(path, report), "ci/ci_jobs.csv", JOB_COLUMNS, report)
    if rows is None:
        return 0
    seen: set[tuple[str, str]] = set()
    for index, row in enumerate(rows, start=2):
        label = f"ci/ci_jobs.csv:{index}"
        if not valid_date(row["recorded_at"]):
            report.error(f"{label}: recorded_at must be a real YYYY-MM-DD date")
        if not REPO_RE.fullmatch(row["repo"]):
            report.error(f"{label}: repo {row['repo']!r} is empty or has unexpected characters")
        for column in ("run_id", "job_id"):
            if not NONNEG_INT_RE.fullmatch(row[column]):
                report.error(f"{label}: {column} must be a non-negative integer")
        for column in ("job_name", "status", "conclusion"):
            if not row[column]:
                report.error(f"{label}: {column} is empty")
        if not URL_RE.fullmatch(row["job_url"]):
            report.error(f"{label}: job_url must be an https URL")
        for column in ("started_at", "completed_at"):
            if not valid_timestamp(row[column]):
                report.error(f"{label}: {column} must be a UTC timestamp ending in Z")
        if not INT_RE.fullmatch(row["duration_seconds"]):
            report.error(f"{label}: duration_seconds must be an integer")
        key = (row["recorded_at"], row["job_id"])
        if key in seen:
            report.error(f"{label}: duplicate job_id {row['job_id']} for {row['recorded_at']}")
        seen.add(key)
        parent = (row["recorded_at"], row["run_id"])
        if run_keys is not None and parent not in run_keys:
            report.error(
                f"{label}: run_id {row['run_id']} on {row['recorded_at']} is not in ci/ci_runs.csv"
            )
    return len(rows)


def protected_paths(rev: str, report: Report) -> list[str] | None:
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", rev],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if listing.returncode != 0:
        detail = listing.stderr.strip() or "git ls-tree failed"
        report.error(f"append-only base {rev}: {detail}")
        return None
    paths: list[str] = []
    for line in listing.stdout.splitlines():
        if line in PROTECTED_EXACT or (
            line.startswith("components/") and line.endswith("/results.csv")
        ):
            paths.append(line)
    return paths


def rows_from_git(rev: str, relative: str, report: Report) -> list[list[str]] | None:
    show = subprocess.run(
        ["git", "show", f"{rev}:{relative}"],
        cwd=ROOT,
        capture_output=True,
    )
    if show.returncode != 0:
        report.error(f"{relative}: present at {rev} but git show failed")
        return None
    try:
        text = show.stdout.decode("utf-8")
    except UnicodeError:
        report.error(f"{relative}: at {rev} is not UTF-8")
        return None
    return parse_csv(text, f"{relative}@{rev}", report)


def check_append_only(rev: str, report: Report) -> None:
    paths = protected_paths(rev, report)
    if paths is None:
        return
    for relative in paths:
        base_rows = rows_from_git(rev, relative, report)
        if base_rows is None:
            continue
        current_path = ROOT / relative
        if not current_path.is_file():
            report.error(f"{relative}: deleted; results are append-only")
            continue
        text = read_text(current_path, report)
        if text is None:
            continue
        new_rows = parse_csv(text, relative, report)
        if new_rows is None:
            continue
        limit = min(len(base_rows), len(new_rows))
        changed = False
        for index in range(limit):
            if base_rows[index] != new_rows[index]:
                report.error(
                    f"{relative}:{index + 1}: existing row changed; results are append-only"
                )
                changed = True
                break
        if not changed and len(new_rows) < len(base_rows):
            report.error(
                f"{relative}: {len(base_rows) - len(new_rows)} row(s) deleted; results are append-only"
            )


def main(argv: list[str] | None = None) -> int:
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        help="Repository root. Defaults to the directory that contains schema/result.csv.",
    )
    parser.add_argument(
        "--append-only-base",
        metavar="REV",
        help="Git revision whose result and CI CSV rows must be an unchanged prefix.",
    )
    args = parser.parse_args(argv)
    ROOT = args.root.resolve() if args.root else find_root(Path.cwd())

    report = Report()
    component_names = load_components(report)
    metrics = load_metrics(report)
    check_schema_documents(report, component_names, list(metrics))
    result_rows = check_result_files(report, set(component_names), metrics)
    run_count, run_keys = check_ci_runs(report)
    job_count = check_ci_jobs(report, run_keys)
    if args.append_only_base:
        check_append_only(args.append_only_base, report)

    if not report.ok():
        for message in report.errors:
            print(message, file=sys.stderr)
        print(f"{len(report.errors)} error(s)", file=sys.stderr)
        return 1

    print(
        "ok: "
        f"{result_rows} result rows, "
        f"{run_count} ci runs, "
        f"{job_count} ci jobs, "
        f"{len(component_names)} components, "
        f"{len(metrics)} metrics"
    )
    return 0


ROOT = Path(".")


if __name__ == "__main__":
    sys.exit(main())
