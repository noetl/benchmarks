# NoETL Benchmarks

Long-term record of benchmark and performance results for every [NoETL](https://github.com/noetl) component. Each number is stored once, under the component and the release it was measured on, so a later version can be compared with an earlier one and a regression is a difference between two recorded rows.

This repository stores results. It does not run builds or benches. The only GitHub Actions workflow here checks that new CSV rows match the schema.

The [GitHub wiki](https://github.com/noetl/benchmarks/wiki) is the narrative index: layout, metric names, how to append a row, and the 2026-12-01 CI baseline.

## Append-only

Results are append-only. Do not edit a row, do not delete a row, and do not rewrite history because a later run looks cleaner. A correction is a new row whose `notes` start with `correction:`. The same rule applies to the CI timing CSVs in [`ci/`](ci/README.md). Details and examples are in [CONTRIBUTING.md](CONTRIBUTING.md).

Never invent or estimate a figure. Every value is a number a tool printed, or arithmetic on numbers a tool printed with the formula written in `notes`. If a measurement was not taken, there is no row.

## Layout

```text
components/<component>/<version>/results.csv   one file per measured release
ci/ci_runs.csv                                 workflow-run durations, all repos
ci/ci_jobs.csv                                 job durations for sampled runs
schema/                                        result row schema and metric names
docs/                                          org inventory and bench survey
scripts/validate.py                            stdlib CSV checks
```

`<component>` is the GitHub repository name. `<version>` is described below. A version directory is added with the first real row. An empty component directory means nothing has been recorded for it yet.

CI timing is cross-cutting (many repositories, one snapshot date per row) and uses its own columns, so it stays in `ci/`.

| Path | Contents |
| --- | --- |
| [`schema/result.schema.json`](schema/result.schema.json) | JSON Schema for one result. |
| [`schema/result.csv`](schema/result.csv) | CSV header every `results.csv` must use. |
| [`schema/metrics.md`](schema/metrics.md) | Metric names and units. |
| [`schema/components.csv`](schema/components.csv) | Machine-readable component index. |
| [`ci/README.md`](ci/README.md) | Schema of `ci_runs.csv` and `ci_jobs.csv`. |
| [`ci/NOTES.md`](ci/NOTES.md) | Caveats for the 2026-12-01 CI snapshot. |
| [`docs/inventory.md`](docs/inventory.md) | Repository classification, 2026-12-01. |
| [`docs/bench-survey.md`](docs/bench-survey.md) | Which repos already have benches, and the HDB / HGraph gaps. |
| [`scripts/validate.py`](scripts/validate.py) | Validator. Pull requests run it; they do not run benches. |

## Versions

`version` is the component's git release tag, or a synthetic name when the commit is not tagged.

- Tagged commit: use the tag exactly, including the `v` prefix. Tags on ehdb, server, worker, and cli are `v<major>.<minor>.<patch>` (read on 2026-12-04: ehdb `v0.15.1`, server `v3.165.5`, worker `v6.19.2`, cli `v6.4.5`). A pre-release tag such as `v1.2.3-rc.1` is allowed. `commit_sha` is the commit the tag points at.
- Untagged commit: `unreleased-` plus the first 12 lowercase hex digits of the full SHA. Commit `d9a22561383a24c8ae8648c33a0794d5de40f439` is version `unreleased-d9a22561383a`. ehgraph had no tags on 2026-12-04, so a measurement of that tree uses the `unreleased-` form until a tag exists.
- The directory name and the `version` cell are the same string.
- Do not use a branch name as a version. Do not drop the `v` to make tags line up.

A tag that does not match `v<major>.<minor>.<patch>` (optional `-` or `+` suffix) needs the pattern in `schema/result.schema.json` and `scripts/validate.py` updated in the pull request that first records it.

## How to add a result

1. Run the command on the machine you are recording. Copy the number from the tool's output.
2. Pick `version` from the tag, or `unreleased-` plus 12 hex digits.
3. Append one row per metric to `components/<component>/<version>/results.csv`. If the file does not exist, create it with the header in [`schema/result.csv`](schema/result.csv) and then the rows. Do not create the file with only a header.
4. Fill every required column. Leave `run_url` empty when the run was local. When the number came from GitHub Actions, `run_url` is the run's `https://github.com/noetl/.../actions/runs/...` URL.
5. Name the metric from [`schema/metrics.csv`](schema/metrics.csv). Architecture is `machine_arch`, not a suffix on the metric.
6. Run `python3 scripts/validate.py` and open a pull request.

The header, and the meaning of each column, is in [`schema/README.md`](schema/README.md):

```text
recorded_at,component,version,commit_sha,machine_name,machine_arch,machine_cpu,machine_cores,machine_ram_gb,command,metric,value,unit,run_url,notes
```

Shape only. The angle-bracket placeholders are not valid values and must not be committed:

```text
2026-12-04,ehdb,v0.15.1,<40-hex-sha-of-the-tag>,ms-a2,amd64,<cpu model from lscpu>,<cores>,<ram_gb>,cargo bench -p ehdb-l0 --bench l0_engine,ingest_eps,<number the bench printed>,eps,,workload=event_append; batch=1000; path=in-process
```

Machine columns are the machine you ran on: a name, `amd64` or `arm64`, the CPU model string, the logical core count, and RAM in decimal gigabytes. Read them from the machine (`lscpu` and the installed memory on Linux; `sysctl -n machdep.cpu.brand_string` and `sysctl -n hw.ncpu` on macOS). Do not copy them from memory and do not put an IP address, a private hostname, or a secret in any column.

Two machines have stable names so build times can be compared:

| Work | `machine_name` | `machine_arch` |
| --- | --- | --- |
| amd64 builds on the MS-A2 AMD box | `ms-a2` | `amd64` |
| arm64 builds on the Mac Studio | `mac-studio` | `arm64` |

CPU, cores, and RAM for those machines are still whatever you read on the day of the run. This repository does not publish those hardware figures ahead of a measurement.

Record `x86_64` as `amd64` and `aarch64` as `arm64`.

## Components

Aliases: ehdb is HDB, ehgraph is HGraph. The directory name is the repository name.

Runtime:

| Component | Also called | Repository | Results |
| --- | --- | --- | --- |
| [noetl](components/noetl/) | | [noetl/noetl](https://github.com/noetl/noetl) | `components/noetl/<version>/` |
| [server](components/server/) | | [noetl/server](https://github.com/noetl/server) | `components/server/<version>/` |
| [worker](components/worker/) | | [noetl/worker](https://github.com/noetl/worker) | `components/worker/<version>/` |
| [gateway](components/gateway/) | | [noetl/gateway](https://github.com/noetl/gateway) | `components/gateway/<version>/` |
| [gui](components/gui/) | | [noetl/gui](https://github.com/noetl/gui) | `components/gui/<version>/` |
| [cli](components/cli/) | | [noetl/cli](https://github.com/noetl/cli) | `components/cli/<version>/` |
| [ehdb](components/ehdb/) | HDB | [noetl/ehdb](https://github.com/noetl/ehdb) | `components/ehdb/<version>/` |
| [ehgraph](components/ehgraph/) | HGraph | [noetl/ehgraph](https://github.com/noetl/ehgraph) | `components/ehgraph/<version>/` |
| [catalog](components/catalog/) | | [noetl/catalog](https://github.com/noetl/catalog) | `components/catalog/<version>/` |
| [tools](components/tools/) | | [noetl/tools](https://github.com/noetl/tools) | `components/tools/<version>/` |
| [signal-mesh](components/signal-mesh/) | | [noetl/signal-mesh](https://github.com/noetl/signal-mesh) | `components/signal-mesh/<version>/` |
| [doctor](components/doctor/) | | [noetl/doctor](https://github.com/noetl/doctor) | `components/doctor/<version>/` |
| [travel](components/travel/) | | [noetl/travel](https://github.com/noetl/travel) | `components/travel/<version>/` |
| [e2e](components/e2e/) | | [noetl/e2e](https://github.com/noetl/e2e) | `components/e2e/<version>/` |
| [noetl.ai](components/noetl.ai/) | | [noetl/noetl.ai](https://github.com/noetl/noetl.ai) | `components/noetl.ai/<version>/` |
| [quantum](components/quantum/) | | [noetl/quantum](https://github.com/noetl/quantum) | `components/quantum/<version>/` |

`noetl.ai` was a private repository in the 2026-12-01 inventory.

Infrastructure:

| Component | Repository | Results |
| --- | --- | --- |
| [ops](components/ops/) | [noetl/ops](https://github.com/noetl/ops) | `components/ops/<version>/` |
| [apt](components/apt/) | [noetl/apt](https://github.com/noetl/apt) | `components/apt/<version>/` |
| [homebrew-tap](components/homebrew-tap/) | [noetl/homebrew-tap](https://github.com/noetl/homebrew-tap) | `components/homebrew-tap/<version>/` |

Docs:

| Component | Repository | Results |
| --- | --- | --- |
| [docs](components/docs/) | [noetl/docs](https://github.com/noetl/docs) | `components/docs/<version>/` |
| [book](components/book/) | [noetl/book](https://github.com/noetl/book) | `components/book/<version>/` |

[`docs/inventory.md`](docs/inventory.md) lists the rest of the GitHub organization on 2026-12-01, including legacy repositories and a few that are not given a directory here (`helm`, `ai-meta`, `noetl.io`, and the archived/legacy set). Adding one of them is a new `components/<name>/` directory, a row in `schema/components.csv`, an entry in the `component` enum of `schema/result.schema.json`, and a line in the tables above.

## CI timing snapshot

[`ci/ci_runs.csv`](ci/ci_runs.csv) has 955 completed workflow runs and [`ci/ci_jobs.csv`](ci/ci_jobs.csv) has 173 jobs, collected 2026-12-01 from the GitHub Actions API. Columns are the API fields plus `duration_seconds`. They were not renamed. Run duration is `updated_at - run_started_at` in whole seconds, which is close to wall-clock time for ordinary CI and too large for some other rows:

- Copilot (`dynamic/copilot-...`) and Dependabot Updates often span months because `updated_at` moved long after `run_started_at`. Those durations are record-update spans, not job runtime.
- Five `gui` `Build image on Release` runs from 2026-05-01 through 2026-05-04 show the same inflation (about 1.82e7 to 1.85e7 seconds). Other successful runs of that workflow are about 249 to 352 seconds.

Job duration is `completed_at - started_at`. Three skipped jobs in this snapshot are `-1` seconds. [ci/NOTES.md](ci/NOTES.md) has the full caveats, the list of repositories with no workflows, and the job-sampling rule. Do not summarize the inflated run rows as build time. A real build time belongs in `results.csv` under `build_clean_s` or `image_build_s`, measured separately.

## Checking rows

```sh
python3 scripts/validate.py
```

Pull requests run the same script with `--append-only-base` set to the base commit, so an edit or a deletion of an existing CSV row fails the check. The workflow is schema-only and is limited to one minute. It does not compile Rust, build images, or execute benches.
