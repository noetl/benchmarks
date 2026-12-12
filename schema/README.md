# Result schema

One measured number is one row. The row is stored as CSV. This directory describes that row so a later version of a component can be compared with an earlier one without guessing what the number means.

| File | Role |
| --- | --- |
| [`result.schema.json`](result.schema.json) | JSON Schema for one result. `machine` is an object. |
| [`result.csv`](result.csv) | CSV header only. Every `components/<component>/<version>/results.csv` uses this header, in this order. |
| [`components.csv`](components.csv) | Component names that may appear in a row, with class, alias, and repository. |
| [`metrics.csv`](metrics.csv) | Allowed metric names and the unit each name uses. |
| [`metrics.md`](metrics.md) | Naming rules and what each metric measures. |

CI workflow runs and jobs are a different schema. They live in [`ci/`](../ci/README.md) and are not converted into this row shape.

## CSV columns

JSON fields `machine.name`, `machine.arch`, `machine.cpu`, `machine.cores`, and `machine.ram_gb` are the CSV columns `machine_name`, `machine_arch`, `machine_cpu`, `machine_cores`, and `machine_ram_gb`. `run_url` and `notes` are always present in the CSV; leave them empty when they do not apply. In JSON, omit those two properties when they are empty.

| Column | Required | Meaning |
| --- | --- | --- |
| `recorded_at` | yes | Date the measurement was taken, `YYYY-MM-DD`. |
| `component` | yes | Directory under `components/`. Must be a `component` in `components.csv`. |
| `version` | yes | Release tag, or `unreleased-` plus 12 hex digits. Same string as the directory name. |
| `commit_sha` | yes | Full 40-character lowercase SHA of the commit that was built and measured. |
| `machine_name` | yes | Short lowercase label. `ms-a2` is the amd64 MS-A2 AMD box. `mac-studio` is the arm64 Mac Studio. |
| `machine_arch` | yes | `amd64` or `arm64`. Record `x86_64` as `amd64` and `aarch64` as `arm64`. |
| `machine_cpu` | yes | CPU model string copied from that machine. |
| `machine_cores` | yes | Logical CPU count, read from that machine. |
| `machine_ram_gb` | yes | Installed memory in decimal gigabytes, read from that machine or its stated size. |
| `command` | yes | The command that produced the number. |
| `metric` | yes | A name from `metrics.csv`. |
| `value` | yes | The number the tool reported. Non-negative. No thousands separators. |
| `unit` | yes | The unit from `metrics.csv` for that metric. The original set is `s`, `ms`, `bytes`, `eps`, and `qps`. Later rows also use `us`, `ns`, `Kelem/s`, `Melem/s`, `MiB/s`, `count`, and `B/element` when that is the unit the tool printed. |
| `run_url` | when the number came from CI | `https://github.com/noetl/.../actions/runs/...`. Empty for a run on your own machine. |
| `notes` | when the row needs context | Workload, statistic, concurrency, image or binary name, or a correction. |

A series you can plot across versions is one component, one metric, one `machine_name`, one `machine_arch`, and one `command`. Changing the compiler flags or the dataset is a different command or a different note, not a silent edit of an old row.

## What a row is not allowed to contain

- An estimated, interpolated, or rounded-for-display number. Record what the tool printed. If you compute a ratio from two measured inputs, write the formula and both inputs in `notes`.
- An IP address, a private DNS name, a serial number, a home-directory path, or a token. In `command`, write `localhost` instead of a numeric loopback address.
- A second meaning hidden in the metric name (`build_clean_s_ms_a2`). Architecture and machine stay in the machine columns.

`scripts/validate.py` checks the header, the types, the component and metric catalogs, and (with `--append-only-base`) that existing CSV rows were not edited.
