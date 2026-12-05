# Contributing

Results in this repository are append-only. Never edit or delete an existing row in `components/<component>/<version>/results.csv`, `ci/ci_runs.csv`, or `ci/ci_jobs.csv`. A later run, a wider snapshot, or a correction is new rows at the end of the file. The header line stays as it is.

Never invent or estimate a figure. Record a number a tool printed on a stated command, commit, and machine. If you divide two measured numbers, write the formula and both inputs in `notes`. Do not fill a gap with a typical value, a number from a different version, or a guess at hardware you did not read.

`docs/inventory.md`, `docs/bench-survey.md`, and `ci/NOTES.md` follow the same idea for prose: add a dated section. Do not rewrite an earlier snapshot.

## Add a component result

1. Measure. Keep the tool output long enough to copy the value, the command, and the commit SHA.
2. Set `version` to the release tag when the commit is tagged (`v0.15.1`, `v3.165.5`). Set it to `unreleased-` plus the first 12 lowercase hex digits of `commit_sha` when it is not. The version rules are in the [README](README.md#versions).
3. Open `components/<component>/<version>/results.csv`. New file: start with the header in [`schema/result.csv`](schema/result.csv), then the data rows. Existing file: append rows only.
4. One metric per row. Use a name from [`schema/metrics.csv`](schema/metrics.csv) and the unit listed there. Naming rules are in [`schema/metrics.md`](schema/metrics.md).
5. `recorded_at` is the date you measured (`YYYY-MM-DD`). `commit_sha` is the full 40-character lowercase SHA. `command` is the command you ran.
6. Machine columns, read from that machine, never from a previous row and never guessed:
   - `machine_name`: `ms-a2` for the amd64 MS-A2 AMD box, `mac-studio` for the arm64 Mac Studio, or another short lowercase label you will reuse.
   - `machine_arch`: `amd64` or `arm64`.
   - `machine_cpu`: the model string.
   - `machine_cores`: logical CPUs.
   - `machine_ram_gb`: installed memory in decimal gigabytes.
7. No IP addresses, MAC addresses, serial numbers, home directory paths, tokens, or private DNS names. Write `localhost` instead of a numeric loopback address.
8. `run_url` is the Actions run URL when CI produced the number, and empty when you ran it locally.
9. `notes` holds the facts the metric name does not: `workload=event_append; batch=1000; path=in-process`, `statistic=median`, `concurrency=8`, the binary or image name. Prefer semicolons so the cell usually needs no extra quoting.
10. Run `python3 scripts/validate.py`.

A new metric is a new row in `schema/metrics.csv` and a matching line in `schema/metrics.md`, in the same pull request as the first measurement that uses it.

A new component is a directory under `components/`, a row in `schema/components.csv`, an entry in the `component` enum of `schema/result.schema.json`, a short `components/<name>/README.md`, and a line in the README index.

## Corrections

When a recorded number is wrong and you have the corrected measurement (the original tool output, or a re-run), append a new row. Do not change the old one. Start `notes` with `correction:` and identify the earlier row by `recorded_at`, `metric`, and `command`.

```text
correction: supersedes recorded_at=2026-12-04 metric=ingest_eps command=cargo bench -p ehdb-l0 --bench l0_engine; the earlier row copied the sample count instead of events per second
```

The new row carries the corrected measured value and the same source columns (`commit_sha`, machine, command) when they have not changed. Readers keep both rows. The note is how they know which value is the one to plot.

If you cannot remeasure and you do not have the original number, do not invent a replacement value. Describe the problem in a dated paragraph of `components/<component>/README.md` and leave the CSV row in place.

## Append a CI snapshot

The files [`ci/ci_runs.csv`](ci/ci_runs.csv) and [`ci/ci_jobs.csv`](ci/ci_jobs.csv) are the cross-repository Actions timing record. Their columns are fixed; see [`ci/README.md`](ci/README.md).

1. Collect from the GitHub Actions API, the same way as the 2026-12-01 snapshot or a documented extension of it.
2. Append rows. Set `recorded_at` to the new snapshot date. Leave the header alone.
3. Do not modify a cell because GitHub later rewrites `updated_at` or because a duration looks too large. Durations that are record-update spans are already called out in [`ci/NOTES.md`](ci/NOTES.md). Add a dated section there if a new snapshot has a new caveat.
4. A `run_id` may appear again under a new `recorded_at`. Within one `recorded_at`, `run_id` is unique in `ci_runs.csv` and `job_id` is unique in `ci_jobs.csv`.

These CSVs are not a substitute for `build_clean_s` or `image_build_s`. Copying an Actions duration into a result row is a new measurement only when you intend that metric and you fill the machine columns from a machine you can describe. The inflated run durations in the notes must not be copied in as build times.

## Validation

```sh
python3 scripts/validate.py
```

On a pull request the workflow runs:

```sh
python3 scripts/validate.py --append-only-base <base-sha>
```

That compares each result CSV and both CI CSVs with the base commit. The old rows must be a prefix of the new file: same header, same cells, new rows only at the end. The workflow does not build or bench anything and times out at one minute.

The first pull request that adds a file has nothing to compare. The check starts protecting those rows on the next change.
