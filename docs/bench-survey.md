# NoETL benchmarking survey

Append-only. New collections must add a new dated section below; do not edit or delete earlier sections.

## Snapshot 2026-12-01

Read-only survey of existing benchmarks in noetl **code/runtime** components (see `inventory.md` from the same date). Collected 2026-12-01 (America/Los_Angeles) via the Cursor GitHub connector. No comments, issues, PRs, or workflow reruns. No numbers in this file are estimated: bench *presence*, names, and stated intent come from files on the default branch SHAs listed below.

### Sources

- Default-branch trees: `GET /repos/noetl/{repo}/git/trees/{branch}?recursive=true` (used to find `benches/`, `Cargo.toml`, workflows, scripts).
- File reads: `GET /repos/noetl/{repo}/contents/{path}` at `ref=main` (the default branch for every code component surveyed).
- CI workflow files under `.github/workflows/` as listed per repo.
- Organization inventory and SHAs: `inventory.md` snapshot 2026-12-01.

GitHub code search (`path:benches`, `[[bench]]`) returned incomplete/empty results for this org, so presence claims are from tree walks and file reads, not from search.

Default-branch SHAs read (also in `inventory.md`):

| Repo | SHA |
| --- | --- |
| ehdb | `d9a22561383a24c8ae8648c33a0794d5de40f439` |
| ehgraph | `f200516d2f321082e5d6152d1a607f4b96d65718` |
| server | `748c64d617886ce5f808ef789854474b3811514f` |
| worker | `e2d23f5f79b2a4bf0109cdfc6c930b81d229b133` |
| gateway | `574f30aea406ff7dd6877b01cfeebbdb259589c4` |
| cli | `24bdbe33a91c2ae3c18e968b54f5e26a43794011` |
| catalog | `473b2d558e143a0346cb93465fd43682d189463d` |
| tools | `7dbd21814bc8e069ba07c8ed63773e304011e688` |
| signal-mesh | `b41afd63215b4eecd64dcdee62461371a05e3a8a` |
| doctor | `52041d10ba5c816bd9775e536aabeabdfed41a1c` |
| gui | `36b103fa500c919a76da59ad136b3aa39e1d9c15` |
| travel | `c0c0c1c89ad41704b286277de45269928626d183` |
| e2e | `ad8563c3b5903d36686e47a8fa384bed1bf82abd` |
| noetl | `f56237477143eb321f3b5cb243acd83b44c12ba4` |
| noetl.ai | `4ef8f263ce6d893c96fcc435bce01cc3a512eb10` |
| quantum | `bc4c10a20ee285462d986ff444ee08437516f645` |

### Per-component bench presence

Crate counts are `workspace.members` in the root `Cargo.toml`. A root package, if present, is noted separately. Plugin `Cargo.toml` files that are **not** workspace members are noted, not counted as members.

| Component | Workspace / crates | `benches/` + `[[bench]]` | Bench deps | Other perf/load assets | CI runs benches? |
| --- | --- | --- | --- | --- | --- |
| **ehdb** (HDB) | 13 members | Yes — 7 crates, 10 `[[bench]]` targets, all `harness = false` | workspace `criterion = "0.5"`; used as `dev-dependencies` in the bench crates | `docs/measures/l0-benchmarks.md`, `docs/measures/complete-and-measured.md`; hand-run examples `append_cert_bench.rs`, `dispatch_bench.rs`; tests `latency.rs`, `tail_latency.rs`; `ci/bench_ratios.py`; `scripts/perf/layer_b_eventlog_load.sh` | **Partial.** Every CI compile job runs `cargo bench --workspace --no-run`. A separate `bench` job *executes* only `cargo bench -p ehdb-feed --bench drain` (main, `workflow_dispatch`, or PRs labeled `bench`), then `python3 ci/bench_ratios.py`. Absolute times are not gated. |
| **ehgraph** (HGraph) | 8 members | Yes — `crates/ehgraph/benches/perf.rs`, `[[bench]] name = "perf"`, `harness = false` | No criterion/divan/iai in workspace or the `ehgraph` crate; custom wall-clock harness | `docs/wiki/Performance.md` (targets + measured table) | **Yes, non-gating.** Job `bench` on every push/PR: `cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json perf.json`, `continue-on-error: true`, artifact `perf.json`. |
| server | members: `orchestrate-core` (1) + root package `noetl-server`. Extra non-member `Cargo.toml` under `plugins/orchestrate/`, `plugins/playbook-wasm/` | None | None in root `Cargo.toml` | None named benches/perf docs in the tree | No. `.github/workflows/test.yml` is `cargo build/test/clippy --workspace --all-targets`. |
| worker | Not a workspace (root `noetl-worker` only). Extra non-member `plugins/reference-materializer/Cargo.toml` | None | No criterion in `Cargo.toml` (dev-deps: `tokio-test`, `uuid`) | Integration tests with load/latency in the *name*: `tests/offserver_tail_latency.rs`, `tests/state_shard_cold_load.rs`, `tests/two_host_shutdown_under_load.rs` — these are tests, not `cargo bench` | No. `.github/workflows/test.yml` is `cargo build/test/clippy --all-targets`. |
| gateway | Single package `noetl-gateway` | None | None | None found | No. `.github/workflows/test.yml` is `cargo build/test/clippy --all-targets`. |
| cli | members: `events`, `executor`, `arrow-cache`, `arrow-flight-client` (4) + root package `noetl` | None | None | None found | No. `.github/workflows/test.yml` is `cargo build/test/clippy --workspace --all-targets`. |
| catalog | 5 members (`catalog-api`, `catalog-extract`, `catalog-ingest`, `catalog-model`, `catalog-store`) | None | None | None found | No bench job. `.github/workflows/ci.yml` uses `cargo clippy --all-targets` (comment says tests and benches are linted); there are no `[[bench]]` targets in this tree. |
| tools | members: `directives`, `noetl-locator` (2) + root `noetl-tools` | No `benches/` and no `[[bench]]` | None | Hand-run example `examples/bench_task_sequence.rs` (std `Instant`; `cargo run --release --example bench_task_sequence`) measuring `task_sequence` context-clone cost (noetl/ai-meta#127) | No. Test workflow does not run the example. |
| signal-mesh | Single package `signal-mesh` | None | None | None found | No. `.github/workflows/ci.yml` is fmt/test/clippy plus a demo binary. |
| doctor | Single package `noetl-doctor` | None | None | None found | No. `.github/workflows/ci.yml` is `cargo test/clippy --all-targets`. |
| gui | No Cargo.toml (Vite/TypeScript) | n/a | n/a | None found in the root listing | No. CI is Validate GUI (type-check/build/containerize), not a perf harness. |
| travel | No root Cargo.toml (Vite/TypeScript + `adiona/` playbooks). `adiona/runtime/` has a README and a postgres patch, not a crate | n/a | n/a | No `benches/` or load-harness files found in the root or `adiona/runtime` listing | No. CI has playbook tests and an Adiona PostgreSQL 19 integration job, not a microbench job. |
| e2e | No Cargo.toml (scripts + Docusaurus fixtures) | n/a | n/a | Cluster validation scripts including `scripts/kind_validate_subscription_scale.sh`, `scripts/rust_regression_run.sh`, `scripts/RUST_REGRESSION.md` — system tests, not crate benches | No criterion/`cargo bench`. CI is validate / image publish. |
| noetl | No Cargo.toml; `pyproject.toml` + `pytest.ini` + `tests/` | n/a | n/a | `scripts/` is packaging/deploy/setup; no bench/perf script names in that directory listing | No. Workflows are ci / term-forbids / pypi / semantic-release, not a bench job. |
| noetl.ai | No Cargo.toml (Cloudflare Worker layout: `functions/`, `wrangler.toml`) | n/a | n/a | None found in the root listing | No. CI is `sync-dsl`. |
| quantum | No Cargo.toml (Python: `requirements-baseline.txt`, `tests/`, `scripts/`) | n/a | n/a | `scripts/score.py` and experiment logging — competition scoring, not a runtime bench suite | No bench job in the ci workflow (unit/playbook style ci). |

### ehdb (HDB) — benches in detail

Workspace members (13): `ehdb-catalog`, `ehdb-core`, `ehdb-feed`, `ehdb-gossip`, `ehdb-l0`, `ehdb-reference`, `ehdb-retrieval`, `ehdb-service`, `ehdb-slm-context`, `ehdb-storage`, `ehdb-stream`, `ehdb-system`, `ehdb-transaction`.

Crates with **no** `benches/` directory in this tree: `ehdb-core`, `ehdb-gossip`, `ehdb-retrieval`, `ehdb-slm-context`, `ehdb-stream`, `ehdb-system`.

All Cargo bench targets use **criterion** with `harness = false`. Methodology and many recorded figures live in `docs/measures/l0-benchmarks.md`. Acceptance language is in `docs/measures/complete-and-measured.md`. A wiki page `Design-Performance-and-Load-Testing` is referenced from `engine_micro.rs` but is **not** a file in the `main` tree (likely an external wiki).

#### Cargo `[[bench]]` targets

| Crate | Target (`[[bench]]`) | Path | What it measures (from the source / group names) |
| --- | --- | --- | --- |
| ehdb-catalog | `snapshots` | `crates/ehdb-catalog/benches/snapshots.rs` | In-memory catalog snapshot **commits**: `catalog_commit_snapshots_1000` (create/commit 1000 snapshots with object refs). Catalog **write/commit**, not a point-lookup get. |
| ehdb-feed | `drain` | `crates/ehdb-feed/benches/drain.rs` | In-process **feed drain / poll** primitives (the consumer hot loop), not the networked publish path. Groups: `feed_poll_batch` (batch-limit sweep, throughput in elements), `feed_poll_vs_backlog`, `group_drain` (`poll_assign_then_ack`, `poll_assign_only`), `subject_group_drain` (`drain_all_subjects`), `feed_poll_per_poll_cost`. |
| ehdb-l0 | `l0_engine` | `crates/ehdb-l0/benches/l0_engine.rs` | Production L0 engine. Groups: `l0_append` (**append / ingest throughput**), `l0_group_commit` (batched commit), `l0_read_index_vs_length` (index **read** vs chain length), `l0_read_index_vs_parts`, `l0_partition_scan` (follower/catch-up partition scan). |
| ehdb-l0 | `vector_query` | `crates/ehdb-l0/benches/vector_query.rs` | Vector **query cost** of exact brute-force `top_k` (not ANN). Groups: `vector_query_vs_live_points`, `vector_query_vs_dimension`, `vector_query_vs_oplog_depth` (plus post-compaction intent described in the module docs). Recall@k is asserted 1.0 by construction in tests, not as an ANN quality metric. |
| ehdb-reference | `engine_micro` | `crates/ehdb-reference/benches/engine_micro.rs` | Phase-1 in-process microbenchmarks of **reference drivers** vs durable segment event-log. Groups: `eventlog` (append/replay, reference-JSONL vs durable-segment), `projection` (apply_fold, checkpoint_read), `kv` (put_sustained, get, scan_bucket, cas_check), `object` (put/get_verify/locate/list_prefix), `vector` (upsert / query at catalog sizes), `eventlog_shared_tier`, `eventlog_segment_gc`, `eventlog_shared_tier_gc`. Docs warn reference JSONL is O(n) replay; durable segment is the production-shaped append path. |
| ehdb-reference | `local_runtime` | `crates/ehdb-reference/benches/local_runtime.rs` | Local reference runtime: `append_reopen_100`; `local_replication_executor` `register_25`; `local_arrow_ipc_table` `write_read_10`; `local_arrow_scan` `filter_project_latest_100`. |
| ehdb-service | `local_scan_service` | `crates/ehdb-service/benches/local_scan_service.rs` | Arrow scan **service** path: `filter_project_latest_100` in group `local_arrow_scan_service`. |
| ehdb-storage | `local_store` | `crates/ehdb-storage/benches/local_store.rs` | Local object store **put/get** (`put_get_verified_100`) plus placement/replication planning: `placement_policy_validate_1000`, `replication_plan_1000`, `replica_registry_register_1000`, `replication_plan_from_registry_1000`. |
| ehdb-transaction | `reference_models` | `crates/ehdb-transaction/benches/reference_models.rs` | Transaction/stream **publish + replay**: `stream_publish_replay_1000`, `transaction_append_replay_1000`, `local_transaction_jsonl` `append_reopen_100`, `local_stream_jsonl` `publish_reopen_100`. |

#### Related non-`cargo bench` assets

- `crates/ehdb-feed/examples/append_cert_bench.rs` and `dispatch_bench.rs`: hand-run attribution harnesses for chain-cert append and **networked** publish→claim. The drain bench docs state these are not executed in CI.
- `crates/ehdb-feed/tests/latency.rs`, `crates/ehdb-l0/tests/tail_latency.rs`: tests, including tail-latency work described as done in `l0-benchmarks.md`.
- `docs/measures/l0-benchmarks.md` also points at invariant/memory/concurrency measure *tests* (not criterion): `tests/invariant_measures.rs`, `memory_measures.rs`, `concurrency_measures.rs`, `state_gauges.rs`, `vector_recall.rs`, `inflight_exposition.rs`.
- `scripts/perf/layer_b_eventlog_load.sh`: **Layer B** in-cluster (kind) event-log load harness (noetl/ehdb#261). Drives real traffic through a deployed worker; compares (a) incumbent server `POST /api/events` (Postgres INSERT + NATS) via ApacheBench with p50/p95/p99 from `noetl_event_ingest_duration_seconds`, vs (b) EHDB durable_segment shadow mirror throughput/latency from live metrics. The script itself calls results **directional only** (kind/podman fsync noise). Not referenced from `.github/workflows/ci.yml`.
- `ci/bench_ratios.py`: CI shape guard on criterion `estimates.json` for the **drain** run (expected 13 named results; monotonicity of batch sizing with 1.25 tolerance). Absolute times are reported, not gated.

#### CI (ehdb)

From `.github/workflows/ci.yml`:

- Default rust job: `cargo bench --workspace --no-run` (compile only).
- Job `bench`: runs `cargo bench -p ehdb-feed --bench drain` then `python3 ci/bench_ratios.py`; uploads `target/criterion/**/new/estimates.json`. Condition: not a pull_request, or the PR has the `bench` label. Does **not** execute l0_engine, vector_query, engine_micro, or the other targets.

### ehgraph (HGraph) — benches in detail

Workspace members (8): `ehgraph`, `ehgraph-core`, `ehgraph-store`, `ehgraph-backup`, `ehgraph-memory`, `ehgraph-cypher`, `ehgraph-api`, `ehgraph-server`.

Only **one** bench file: `crates/ehgraph/benches/perf.rs` (`[[bench]] name = "perf"`). Custom harness (no criterion): wall-clock p50/p95 over repeated in-process tool calls on a `noetl-cluster`-shaped graph (services, pods, nodes; two edges per node). Invocation documented in the source and in `docs/wiki/Performance.md`:

```text
cargo bench -p ehgraph --bench perf -- --elements 100000
cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json perf.json
```

`--check` prints `REGRESSION` when a p95 misses a target (scaled to run size where marked). `--strict` exits non-zero. CI uses `--check` without `--strict`.

#### Cases the harness measures

Targets in `docs/wiki/Performance.md` are for **10^6 elements in one namespace on one node** (some scale linearly). The harness cases (from `perf.rs` `name:` fields and the wiki table) are:

| Case | Metric class | Target (p95) as documented |
| --- | --- | --- |
| `load throughput` | **Ingest throughput** (bulk load, batches of 1,000 nodes / 2,000 edges) | ≥ 20,000 elements/s |
| `graph.node` / `graph.edge`, sessionless at head | Point **query latency** | ≤ 5 ms |
| `graph.node` in a session | Point query latency | ≤ 1 ms |
| `graph.node` via `call_async` (embedded) | Point query latency including host blocking-pool hop | ≤ 5 ms |
| `graph.neighbors` (limit 100), head view warm | Neighborhood / 1-hop **traversal** | ≤ 10 ms |
| `graph.subgraph` k=2, max 500 nodes | k-hop **traversal** | ≤ 50 ms |
| `graph.node` / `graph.neighbors` right after a write | Query latency after cache invalidation (rebuild head view) | neighbors ≤ 2 s (scales) |
| `graph.upsert` (10 nodes, warm) | Small write / ingest latency | ≤ 20 ms |
| `graph.session.open` (full) | Session open | ≤ 5 s (scales) |
| `open (replay)` | Snapshot + tail replay | ≤ 30 s (scales) |
| `resident graph` | Memory bytes/element | ≤ 2,000 B/element |

CI (`.github/workflows/ci.yml` job `bench`) runs the 50,000-element `--check` on every push and pull_request, non-gating (`continue-on-error`), and uploads `perf.json`.

### Target-metric coverage and gaps

The requested metric classes are ingest throughput, query latency, catalog lookup, traversal, and index build. Mapping onto what exists on these SHAs:

**ehdb (HDB)**

| Metric | Existing bench? | Where | Gap |
| --- | --- | --- | --- |
| Ingest throughput | Yes (in-process) | `l0_append`, `l0_group_commit`, `engine_micro` eventlog append, `local_store` put, `local_runtime` append | Multi-node / distributed ingest is explicitly unmeasured (`l0-benchmarks.md`). Layer B kind load exists but is hand-run and labeled directional. EHDB-vs-incumbent head-to-head is scripted (Layer B) but not in CI and not claimed as peak throughput. |
| Query latency | Yes (in-process) | L0 index read and partition scan; vector `top_k` cost; `local_scan_service` / `local_arrow_scan`; kv/object get in `engine_micro` | Networked query / Flight service latency beyond the local scan service bench is thin. Tail latency is covered in *tests* (`tail_latency.rs`) more than in criterion. |
| Catalog lookup | Partial | `snapshots` measures catalog **snapshot commit** of 1000 entries; `engine_micro` `vector` upsert "at_catalog" is vector-catalog size, not a metadata lookup SLO | No dedicated catalog **point-lookup / get-by-id** latency or catalog-scan throughput bench in `ehdb-catalog`. The `catalog` *repo* also has no benches. |
| Traversal | Not applicable as graph traversal | Feed **drain/poll** is the closest analog (consuming a change feed) | No graph-style traversal (that belongs to ehgraph). |
| Index build | No (ANN) / partial (L0 index read) | `l0_read_index_*` measures **reading** an index vs chain/part length, not build time. Vector path is exhaustive scan; docs state **no ANN index exists**, so `recall@k` is not a real quality measurement yet | **Index build time** (and ANN build/recall) have no bench. |
| Other documented gaps (`docs/measures/l0-benchmarks.md` "What is NOT measured yet") | — | — | Drain cost is measured but the exact read-path cause is not attributed. Networked transport (`dispatch_bench.rs`) is still hand-run, not in CI. Nothing measures a multi-node deployment. Most cargo benches are compiled in CI but only `ehdb-feed/drain` is executed there. |

**ehgraph (HGraph)**

| Metric | Existing bench? | Where | Gap |
| --- | --- | --- | --- |
| Ingest throughput | Yes | `load throughput` (bulk upsert batches) | Documented targets assume 10^6 elements; CI runs 50k. Wiki says a full 10^6 run on production-like Linux disk is still needed before treating targets as SLOs. |
| Query latency | Yes | sessionless and session `graph.node` / `graph.edge`, `call_async`, post-write node/neighbors | In-process dispatch only (same path both modes use); no separate multi-node or over-the-wire server bench in this tree. |
| Catalog lookup | Analog covered | `graph.node` / `graph.edge` by id (live graph, not an EHDB catalog) | No cross-store catalog lookup (EHDB catalog + graph) bench. |
| Traversal | Yes | `graph.neighbors`, `graph.subgraph` k=2 | No wider/deeper traversal matrix (e.g. variable k, Cypher query plans) in `perf.rs`. |
| Index build | **No** | No index-build or index-warmup case in `perf.rs` or `Performance.md` | **Index build** (and any secondary/vector index construction) has no existing bench. |
| Other | Session open, replay, resident memory, small upsert | Measured | Harness is non-gating in CI. Custom harness, not criterion. |

**Other code components:** no criterion/`[[bench]]` coverage of these metrics. The only additional intentional microbench found is `tools` `examples/bench_task_sequence.rs` (hand-run, task_sequence loop cost). Worker has load/tail-latency *tests*. e2e has Kind scale/regression *scripts*. ehdb Layer B is the only in-cluster ingest comparison script found.
