# 2026-12-04 ehgraph on MS-A2

Commit `f200516d2f321082e5d6152d1a607f4b96d65718` is not a git tag (ehgraph had no tags when this was recorded). The version directory is `unreleased-f200516d2f32`.

Machine name in the result rows is `ms-a2`. The host label from the run is `kadyapam-MS-A2`. `machine_arch` is `amd64`. `machine_cpu` is `AMD Ryzen 9 9955HX 16-Core Processor`. `machine_cores` is 32, which is `CPU(s)` from lscpu (16 cores, 2 threads per core). `machine_ram_gb` is 64.950525952, from `MemTotal` 63428248 kB converted as `kB * 1024 / 1000000000`. The run notes call this 60 GiB, and the source machine column says 60.5 GiB. Neither of those rounded figures is the stored RAM value.

## Failed attempts (not result rows)

The schema has no status column, so these are not rows in `results.csv`.

The first non-login shell attempt exited 127 because cargo was not on PATH. Nothing ran.

The pinned toolchain 1.99.1 then failed with a missing manifest (`rustc -vV` exit 1). It was not reinstalled for that attempt, and no other toolchain was substituted. `/usr/bin/time -v` still printed process accounting. Those figures are failed process times, not harness results:

- `ehgraph_compile.wall_seconds` = 0.18 s. Command: `cargo bench -p ehgraph --bench perf --no-run`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_compile.peak_rss` = 16640 KiB. Command: `cargo bench -p ehgraph --bench perf --no-run`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_compile.user_cpu_seconds` = 0.04 s. Command: `cargo bench -p ehgraph --bench perf --no-run`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_compile.exit_status` = 101 (no unit). Command: `cargo bench -p ehgraph --bench perf --no-run`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_50k.wall_seconds` = 0.16 s. Command: `cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json ehgraph_perf_50k.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_50k.peak_rss` = 17804 KiB. Command: `cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json ehgraph_perf_50k.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_50k.user_cpu_seconds` = 0.04 s. Command: `cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json ehgraph_perf_50k.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_50k.exit_status` = 101 (no unit). Command: `cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json ehgraph_perf_50k.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_1m.wall_seconds` = 0.13 s. Command: `cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json ehgraph_perf_1m.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_1m.peak_rss` = 17516 KiB. Command: `cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json ehgraph_perf_1m.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_1m.user_cpu_seconds` = 0.04 s. Command: `cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json ehgraph_perf_1m.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_perf_1m.exit_status` = 101 (no unit). Command: `cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json ehgraph_perf_1m.json`. from /usr/bin/time -v; FAILED: pinned toolchain 1.99.1 on MS-A2 reports missing manifest (rustc -vV exit 1); not reinstalled per rules
- `ehgraph_compile.exit_code` = 101 (no unit). Command: `cargo bench -p ehgraph --bench perf --no-run`. runner rc
- `ehgraph_perf_50k.exit_code` = 101 (no unit). Command: `cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json ehgraph_perf_50k.json`. runner rc
- `ehgraph_perf_1m.exit_code` = 101 (no unit). Command: `cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json ehgraph_perf_1m.json`. runner rc

## Successful retry

rustc 1.99.1 (58cf8f9c3 2026-10-13) was installed later the same day under the user's rustup. The rows in `results.csv` are that retry. The harness reports only p50 and p95, so there is no p99 row, no index-build row, and no on-disk storage row. Its resident-graph figure is the harness estimate (`harness_estimate=true` on those rows). Process peak RSS for the 1,000,000-element run is stored as `rss_peak_bytes` from the KiB value `/usr/bin/time -v` printed. The collection notes describe that peak as 5.51 GiB; the CSV keeps the unrounded byte conversion.
