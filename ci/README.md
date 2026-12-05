# CI timing

Cross-cutting GitHub Actions timing for repositories in the [noetl](https://github.com/noetl) organization. This directory is not the per-component benchmark record.

- Benchmark measurements (build times, test durations, image sizes, ingest throughput, query latency, and the other metrics in [`schema/metrics.md`](../schema/metrics.md)) go in `components/<component>/<version>/results.csv` and follow [`schema/result.schema.json`](../schema/result.schema.json).
- Workflow runs and jobs in this directory follow the schema below. The 2026-12-01 snapshot was copied with the same columns and the same cell values. Nothing in `ci_runs.csv` or `ci_jobs.csv` was recalculated.
- Caveats for that snapshot, including durations that measure a later record update rather than runner time, are in [NOTES.md](NOTES.md).

Both CSVs are append-only. A later collection adds rows with a new `recorded_at`. It does not edit or delete rows that are already here.

---

# NoETL GitHub Actions duration baseline

Append-only dataset of GitHub Actions workflow run durations for repositories in the [noetl](https://github.com/noetl) organization.

- First snapshot recorded_at: `2026-12-01` (collection on 2026-12-01, America/Los_Angeles).
- Every numeric and timestamp value comes from the GitHub Actions REST API. Durations are computed from those API timestamps only. Nothing is estimated or invented.
- **Append-only rule:** rows in these CSVs are only ever appended, never edited, overwritten, or deleted. A later collection must add new rows (new `recorded_at` and the runs observed in that collection). Do not revise historical rows if GitHub later changes a run record; record a new row instead if a new snapshot is taken.

## Files

| File | Contents |
| --- | --- |
| `ci_runs.csv` | One row per captured workflow run, plus an optional `job_durations` summary when jobs were fetched for that run. |
| `ci_jobs.csv` | One row per job for a sampled subset of runs (see Job sampling). Companion table, also append-only. |
| `README.md` | This schema and source note. |
| `NOTES.md` | Repos with no workflows, sampling gaps, and API-duration caveats. |

## Sources

All data was read through the Cursor GitHub connector (`cursor-github`), which calls GitHub's REST API as the connected account. No workflows were rerun, and nothing in the organization was changed (no comments, issues, pull requests, or other writes).

| What | GitHub endpoint |
| --- | --- |
| Organization repositories | `GET /search/repositories?q=org:noetl` (40 public and private repos visible to the connected account; `incomplete_results` was false) |
| Workflows | `GET /repos/noetl/{repo}/actions/workflows` |
| Workflow runs | `GET /repos/noetl/{repo}/actions/workflows/{workflow_id}/runs?status=completed&per_page=20` (newest completed runs first, one page) |
| Jobs (sample) | `GET /repos/noetl/{repo}/actions/runs/{run_id}/jobs?filter=latest&per_page=100` |

API timestamps are stored exactly as GitHub returned them (UTC, `Z` suffix). `recorded_at` is the snapshot date in America/Los_Angeles, written as `YYYY-MM-DD`.

## Scope of the 2026-12-01 snapshot

- All 40 repositories in `org:noetl` were listed and were accessible.
- For every workflow in those repos, up to the 20 most recent **completed** runs were stored (no date cutoff). Repos that run CI often therefore have only late-November / 1 December 2026 coverage in this snapshot; less active repos include older completed runs (earliest captured `run_started_at` is 2026-02-16T08:22:17Z).
- In this snapshot: 21 repos had at least one workflow (63 workflows total), 62 of those workflows had at least one completed run, 955 runs were captured, 19 repos had zero workflows. See `NOTES.md`.

## `ci_runs.csv` schema

| Column | Meaning |
| --- | --- |
| `recorded_at` | Snapshot date (`2026-12-01` for this collection). |
| `repo` | Repository name (`noetl/{repo}`). |
| `workflow_name` | Stable workflow name from `GET .../actions/workflows`. |
| `workflow_id` | Numeric workflow id. |
| `workflow_path` | Workflow file path (for example `.github/workflows/ci.yml`), or a `dynamic/...` path for GitHub-hosted workflows (Copilot, Dependabot, Pages). |
| `run_name` | The run object's `name` field as returned by the API. Usually the same as `workflow_name`; dynamic workflows often use a per-run title. |
| `run_id` | Numeric workflow run id. |
| `run_number` | Repository-local run number. |
| `run_attempt` | Attempt number from the API. |
| `run_url` | HTML URL of the run (`html_url`). |
| `head_sha` | Head commit SHA. |
| `branch` | Head branch (`head_branch`); empty if the API returned null. |
| `event` | Trigger event (`push`, `pull_request`, `workflow_dispatch`, `release`, `dynamic`, etc.). |
| `conclusion` | Completed conclusion (`success`, `failure`, `cancelled`, `action_required`, ...). Only completed runs were requested. |
| `created_at` | API `created_at` (UTC). |
| `run_started_at` | API `run_started_at` (UTC). |
| `updated_at` | API `updated_at` (UTC). |
| `duration_seconds` | `(updated_at - run_started_at)` in whole seconds. This is the requested run duration formula. It can overstate wall-clock work when GitHub later updates a completed run record; see `NOTES.md`. |
| `job_durations` | Present only when jobs were fetched for this run. Compact `job_name=duration_seconds s/conclusion` entries separated by ` | ` (space-pipe-space). Empty otherwise. Not a substitute for `ci_jobs.csv`. |

## `ci_jobs.csv` schema

| Column | Meaning |
| --- | --- |
| `recorded_at` | Same snapshot date as the run row. |
| `repo` | Repository name. |
| `run_id` | Parent workflow run id (joins to `ci_runs.csv`). |
| `job_id` | Numeric job id. |
| `job_name` | Job name from the API (matrix jobs include the matrix labels). |
| `job_url` | HTML URL of the job. |
| `status` | Job status. |
| `conclusion` | Job conclusion. |
| `started_at` | API `started_at` (UTC). |
| `completed_at` | API `completed_at` (UTC). |
| `duration_seconds` | `(completed_at - started_at)` in whole seconds. |
| `runner_name` | API `runner_name`, if present. |
| `runner_group` | API `runner_group_name`, if present. |
| `labels` | Runner labels, comma-separated. |

### Job sampling (2026-12-01)

Jobs were **not** fetched for every run. For this snapshot, jobs were requested for the three most recent captured runs of each main CI / test / validate workflow, plus the three most recent captured runs of the `release-ehdb`, `release-server`, `release-worker`, and `release-cli` workflows, and the two successful `docs` `pr-build` runs (the newer `pr-build` runs in the sample concluded `action_required` with zero duration). That is 77 runs and 173 jobs. Later snapshots may append job rows for additional runs; they must not rewrite these rows.

## How to append a later snapshot

1. Fetch the same API resources (or a documented extension of them).
2. Append new rows to `ci_runs.csv` and `ci_jobs.csv` with a new `recorded_at`. Keep the header line unchanged.
3. Do not modify or delete existing rows, even if a duration looks wrong in hindsight. Document caveats in `NOTES.md` (append a dated section) instead.
4. `run_id` may appear more than once across snapshots (same run, different `recorded_at`). Within one `recorded_at`, `run_id` is unique in `ci_runs.csv` and `job_id` is unique in `ci_jobs.csv`.
