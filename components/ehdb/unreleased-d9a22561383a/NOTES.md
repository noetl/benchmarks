# 2026-12-04 ehdb on MS-A2

Commit `d9a22561383a24c8ae8648c33a0794d5de40f439` is not a release tag. The newest ehdb tag at recording time, `v0.16.0`, points at a different commit, and `v0.15.1` does too. The version directory is `unreleased-d9a22561383a`.

Machine name in the result rows is `ms-a2`. The host label from the run is `kadyapam-MS-A2`. `machine_arch` is `amd64`. `machine_cpu` is `AMD Ryzen 9 9955HX 16-Core Processor`. `machine_cores` is 32, which is `CPU(s)` from lscpu (16 cores, 2 threads per core). `machine_ram_gb` is 64.950525952, from `MemTotal` 63428248 kB converted as `kB * 1024 / 1000000000`. The run notes call this 60 GiB, and the source machine column says 60.5 GiB.

Toolchain is the repo pin 1.99.0. `cargo bench --workspace --no-run` is `cargo_bench_compile_s`. The other bench commands' wall times are `bench_wall_s`. Criterion `time_mean` and `thrpt` values are copied in the unit the tool printed (seconds, milliseconds, microseconds, nanoseconds, Kelem/s, Melem/s, or MiB/s). Empty-unit exit codes are not rows; `exit_code` and `exit_status` are in the notes of the rows from that command.

## Contaminated rows

`local_store` (10:55:18 to 10:56:15 PT) and `reference_models` (10:56:15 to 10:57:13 PT) overlapped unrelated heavy load. Two `bdrop.py` Python jobs using about 27 cores started at 10:55:35 PT. Those rows keep the source CAUTION text and should be treated as contaminated. The other benches from this run are not flagged.
