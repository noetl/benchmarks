# NoETL repository inventory

Append-only. New collections must add a new dated section below; do not edit or delete earlier sections.

## Snapshot 2026-12-01

Read-only inventory of all repositories in the [noetl](https://github.com/noetl) GitHub organization, classified for the CI/benchmarking baseline work. Collected 2026-12-01 (America/Los_Angeles) via the Cursor GitHub connector (`cursor-github`). No comments, issues, PRs, or workflow reruns.

### Sources

- Organization listing: `GET /search/repositories?q=org:noetl` (40 repos; `incomplete_results=false`). Fields used: `language`, `archived`, `pushed_at`, `default_branch`, `description`, `private`, `html_url`.
- Default-branch head: `GET /repos/noetl/{repo}/branches/{default_branch}` (commit SHA and committer date).
- Classification notes also used `GET /repos/noetl/{repo}/contents/README.md` (or a 404 directory listing) for: ai-meta, quantum, noetl.io, doctor, travel, and root listings of noetl, e2e, gui, noetl.ai, travel.

`pushed_at` is the repository-level last push (any branch). The SHA is the head of the **default branch** at the time of the branch API call and may be older than `pushed_at` if the newest push was not on that branch. All timestamps from GitHub are UTC; Pacific Time (PT, America/Los_Angeles) is shown beside them. The GitHub `archived` flag is **false** for every repo in this snapshot; "legacy" below is based on last-push age and role, not that flag.

Owner aliases used in this and the companion bench survey: **EHDB = HDB**, **EHGraph = HGraph**.

### Classification table

| Repo | Class | Language | Archived | Visibility | Last push (PT) | Default branch @ SHA | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [noetl](https://github.com/noetl/noetl) | code/runtime | JavaScript | no | public | 2026-10-17 1:02 PM PT | `main` `f56237477143` | Historical monorepo / Python package (playbooks, packaging, tests); listed language is JS but root has pyproject.toml. |
| [server](https://github.com/noetl/server) | code/runtime | Rust | no | public | 2026-11-30 4:35 PM PT | `main` `748c64d61788` | Control plane API (HTTP/gRPC), orchestration, catalog, scheduling/dispatch. |
| [worker](https://github.com/noetl/worker) | code/runtime | Rust | no | public | 2026-12-01 1:42 PM PT | `main` `e2d23f5f79b2` | Worker runtime, pool management, task execution, retry/claim. |
| [gateway](https://github.com/noetl/gateway) | code/runtime | Rust | no | public | 2026-11-30 10:17 AM PT | `main` `574f30aea406` | NoETL gateway. |
| [gui](https://github.com/noetl/gui) | code/runtime | TypeScript | no | public | 2026-10-16 1:18 PM PT | `main` `36b103fa500c` | NoETL gateway UI (Vite/TypeScript). |
| [cli](https://github.com/noetl/cli) | code/runtime | Rust | no | public | 2026-11-30 1:34 PM PT | `main` `24bdbe33a91c` | NoETL command line interface (Rust crate `noetl`). |
| [ehdb](https://github.com/noetl/ehdb) | code/runtime | Rust | no | public | 2026-12-01 1:42 PM PT | `main` `d9a22561383a` | EHDB / HDB: Arrow-native distributed database and catalog platform. |
| [ehgraph](https://github.com/noetl/ehgraph) | code/runtime | Rust | no | public | 2026-11-27 5:17 PM PT | `main` `f200516d2f32` | EHGraph / HGraph: Event Horizon Graph Database. |
| [catalog](https://github.com/noetl/catalog) | code/runtime | Rust | no | public | 2026-10-07 5:02 PM PT | `main` `473b2d558e14` | Event-sourced catalog of NoETL internal resources, persisted through EHDB. |
| [tools](https://github.com/noetl/tools) | code/runtime | Rust | no | public | 2026-11-30 10:25 AM PT | `main` `7dbd21814bc8` | Tool/plugin crate (http, postgres, duckdb, python, etc.). |
| [signal-mesh](https://github.com/noetl/signal-mesh) | code/runtime | Rust | no | public | 2026-10-06 7:37 AM PT | `main` `b41afd63215b` | Tiered A2A / ReAct agent mesh over an EHDB-shaped event log; design + POC. |
| [doctor](https://github.com/noetl/doctor) | code/runtime | Rust | no | public | 2026-10-02 10:16 AM PT | `main` `52041d10ba5c` | Out-of-process runtime reaper / self-healing surface wrapping the Rust CLI. |
| [travel](https://github.com/noetl/travel) | code/runtime | Python | no | public | 2026-11-26 10:00 PM PT | `main` `c0c0c1c89ad4` | Muno / Adiona trip-planner frontend and hospitality playbooks (TypeScript + playbooks). |
| [e2e](https://github.com/noetl/e2e) | code/runtime | Shell | no | public | 2026-11-27 12:24 PM PT | `main` `ad8563c3b590` | End-to-end test suite (Kind/cluster validation scripts + docs site fixtures). |
| [noetl.ai](https://github.com/noetl/noetl.ai) | code/runtime | JavaScript | no | private | 2026-11-11 4:40 PM PT | `main` `4ef8f263ce6d` | Version-accurate NoETL DSL knowledge base; API/MCP and prompt-to-playbook generation. |
| [quantum](https://github.com/noetl/quantum) | code/runtime | Python | no | public | 2026-11-27 5:17 PM PT | `main` `bc4c10a20ee2` | AI-driven quantum circuit optimization/compilation/verification orchestrated by NoETL (Kaggle VQCC). |
| [ops](https://github.com/noetl/ops) | packaging/infra | Shell | no | public | 2026-11-30 9:54 PM PT | `main` `7695b1b13550` | CI templates, workflows, Helm charts, K8s manifests, Docker images, example deployments. |
| [apt](https://github.com/noetl/apt) | packaging/infra | Python | no | public | 2026-11-30 10:34 AM PT | `main` `01e29f287737` | Debian/APT package repository for noetl. |
| [homebrew-tap](https://github.com/noetl/homebrew-tap) | packaging/infra | Ruby | no | public | 2026-11-30 10:30 AM PT | `main` `4ef7474ddb8c` | Homebrew tap for noetlctl; no Actions workflows in this repo. |
| [helm](https://github.com/noetl/helm) | packaging/infra | Smarty | no | private | 2025-10-10 5:35 AM PT | `main` `a4cf98fc8f45` | Private Helm chart for Kubernetes (last push 2025-10-10; no workflows). |
| [ai-meta](https://github.com/noetl/ai-meta) | packaging/infra | Python | no | public | 2026-12-01 2:01 PM PT | `main` `78c2f351426d` | Meta-repo: git submodules + centralized AI/agent working instructions; not a runtime. |
| [docs](https://github.com/noetl/docs) | docs | TypeScript | no | public | 2026-11-30 12:18 PM PT | `main` `536d6128f1b0` | NoETL documentation site on noetl.dev (Docusaurus/TypeScript). |
| [book](https://github.com/noetl/book) | docs | Rust | no | public | 2026-12-01 4:46 PM PT | `main` `2777082b2f45` | mdBook / install-path coverage (Rust). |
| [noetl.io](https://github.com/noetl/noetl.io) | docs | JavaScript | no | private | 2026-11-07 8:30 PM PT | `main` `5ad6fade6b5b` | Public homepage / interactive explainer for noetl.io (not the docs site). |
| [agent-playbooks](https://github.com/noetl/agent-playbooks) | archived/legacy/other | — | no | public | 2026-10-17 1:15 PM PT | `main` `5de2133cc473` | Playbooks for local, scheduled AI agents. Content repo, no workflows. Last push 2026-10-17. |
| [agentic-template](https://github.com/noetl/agentic-template) | archived/legacy/other | Shell | no | public | 2026-09-10 10:03 PM PT | `main` `2333f8297fbb` | Template repo for AI agent shared memory across multi-repo ecosystems. Last push 2026-09-11. |
| [cluster-management](https://github.com/noetl/cluster-management) | archived/legacy/other | Java | no | public | 2016-02-04 4:07 PM PT | `master` `5f28b1795c00` | Legacy Java cluster-management repo. Last push 2016-02-05, no workflows. |
| [gitscripts](https://github.com/noetl/gitscripts) | archived/legacy/other | Python | no | public | 2016-02-17 11:07 AM PT | `master` `92e347391c13` | Legacy Python git scripts. Last push 2016-02-17, no workflows. |
| [hadoop-tools](https://github.com/noetl/hadoop-tools) | archived/legacy/other | Shell | no | public | 2018-03-12 3:10 PM PT | `master` `a57e84cbf725` | Tools/scripts for Hadoop & Spark. Last push 2018-03-12, no workflows. |
| [k8s](https://github.com/noetl/k8s) | archived/legacy/other | Makefile | no | public | 2024-01-03 5:43 AM PT | `main` `05e1901c092a` | Legacy K8s repo (README desc: NATS MANGO ETC). Last push 2024-01-03, no workflows. |
| [monoetl](https://github.com/noetl/monoetl) | archived/legacy/other | — | no | private | 2023-08-09 12:55 AM PT | `main` `c617a9c420ae` | Private empty/placeholder repo (size 1, no language). Last push 2023-08-09, no workflows. |
| [noetl-api](https://github.com/noetl/noetl-api) | archived/legacy/other | Python | no | public | 2024-01-17 11:58 PM PT | `main` `9db9a99d8edd` | Legacy GraphQL interface for the NoETL Python library. Last push 2024-01-18, no workflows. |
| [noetl-k8s](https://github.com/noetl/noetl-k8s) | archived/legacy/other | Rust | no | private | 2023-08-10 10:07 PM PT | `main` `fdcf43550016` | Private legacy Rust k8s-related repo. Last push 2023-08-11, no workflows. |
| [noetl-operator](https://github.com/noetl/noetl-operator) | archived/legacy/other | Go | no | public | 2018-09-18 9:53 AM PT | `master` `c1bb7832acc6` | Legacy Go operator to run NoETL on Kubernetes. Last push 2018-09-18, no workflows. |
| [noetl-plugin-http-handler](https://github.com/noetl/noetl-plugin-http-handler) | archived/legacy/other | Python | no | public | 2023-10-18 7:05 AM PT | `main` `ac0379163796` | Legacy Python http-handler plugin. Last push 2023-10-18, no workflows. |
| [noetl-plugins](https://github.com/noetl/noetl-plugins) | archived/legacy/other | Python | no | public | 2024-01-18 6:35 PM PT | `main` `7a32cf2ad439` | Legacy Python plugins repo. GitHub archived=false; last push 2024-01-19, no workflows. |
| [noetl-ui](https://github.com/noetl/noetl-ui) | archived/legacy/other | CSS | no | public | 2019-02-25 7:40 AM PT | `develop` `0693c48ff942` | Legacy website for the NoETL project (default branch develop). Last push 2019-02-25, no workflows. |
| [saqbit](https://github.com/noetl/saqbit) | archived/legacy/other | TypeScript | no | private | 2026-09-17 10:48 PM PT | `main` `031416bfed1d` | Private TypeScript project (description only: saqbit). No workflows. Last push 2026-09-18. |
| [saqbit-ai-meta](https://github.com/noetl/saqbit-ai-meta) | archived/legacy/other | Shell | no | private | 2026-09-17 10:50 PM PT | `main` `4c7211c43248` | Private companion meta-repo for saqbit. No workflows. Last push 2026-09-18. |
| [soc2-ai-meta](https://github.com/noetl/soc2-ai-meta) | archived/legacy/other | Shell | no | public | 2026-06-22 5:33 PM PT | `main` `61fa38cfdfe1` | SOC2 initiative AI agent coordination repo. No workflows. Last push 2026-06-23. |

### Default-branch SHAs (full)

- `noetl` `main` `f56237477143eb321f3b5cb243acd83b44c12ba4` (commit 2026-10-17 1:01 PM PT; last repo push 2026-10-17 1:02 PM PT) — https://github.com/noetl/noetl/tree/f56237477143eb321f3b5cb243acd83b44c12ba4
- `server` `main` `748c64d617886ce5f808ef789854474b3811514f` (commit 2026-11-30 4:34 PM PT; last repo push 2026-11-30 4:35 PM PT) — https://github.com/noetl/server/tree/748c64d617886ce5f808ef789854474b3811514f
- `worker` `main` `e2d23f5f79b2a4bf0109cdfc6c930b81d229b133` (commit 2026-11-30 2:56 PM PT; last repo push 2026-12-01 1:42 PM PT) — https://github.com/noetl/worker/tree/e2d23f5f79b2a4bf0109cdfc6c930b81d229b133
- `gateway` `main` `574f30aea406ff7dd6877b01cfeebbdb259589c4` (commit 2026-11-30 10:17 AM PT; last repo push 2026-11-30 10:17 AM PT) — https://github.com/noetl/gateway/tree/574f30aea406ff7dd6877b01cfeebbdb259589c4
- `gui` `main` `36b103fa500c919a76da59ad136b3aa39e1d9c15` (commit 2026-10-16 1:18 PM PT; last repo push 2026-10-16 1:18 PM PT) — https://github.com/noetl/gui/tree/36b103fa500c919a76da59ad136b3aa39e1d9c15
- `cli` `main` `24bdbe33a91c2ae3c18e968b54f5e26a43794011` (commit 2026-11-30 1:34 PM PT; last repo push 2026-11-30 1:34 PM PT) — https://github.com/noetl/cli/tree/24bdbe33a91c2ae3c18e968b54f5e26a43794011
- `ehdb` `main` `d9a22561383a24c8ae8648c33a0794d5de40f439` (commit 2026-12-01 12:08 AM PT; last repo push 2026-12-01 1:42 PM PT) — https://github.com/noetl/ehdb/tree/d9a22561383a24c8ae8648c33a0794d5de40f439
- `ehgraph` `main` `f200516d2f321082e5d6152d1a607f4b96d65718` (commit 2026-11-10 11:28 AM PT; last repo push 2026-11-27 5:17 PM PT) — https://github.com/noetl/ehgraph/tree/f200516d2f321082e5d6152d1a607f4b96d65718
- `catalog` `main` `473b2d558e143a0346cb93465fd43682d189463d` (commit 2026-10-07 4:33 PM PT; last repo push 2026-10-07 5:02 PM PT) — https://github.com/noetl/catalog/tree/473b2d558e143a0346cb93465fd43682d189463d
- `tools` `main` `7dbd21814bc8e069ba07c8ed63773e304011e688` (commit 2026-11-30 7:52 AM PT; last repo push 2026-11-30 10:25 AM PT) — https://github.com/noetl/tools/tree/7dbd21814bc8e069ba07c8ed63773e304011e688
- `signal-mesh` `main` `b41afd63215b4eecd64dcdee62461371a05e3a8a` (commit 2026-10-06 7:37 AM PT; last repo push 2026-10-06 7:37 AM PT) — https://github.com/noetl/signal-mesh/tree/b41afd63215b4eecd64dcdee62461371a05e3a8a
- `doctor` `main` `52041d10ba5c816bd9775e536aabeabdfed41a1c` (commit 2026-10-02 10:16 AM PT; last repo push 2026-10-02 10:16 AM PT) — https://github.com/noetl/doctor/tree/52041d10ba5c816bd9775e536aabeabdfed41a1c
- `travel` `main` `c0c0c1c89ad41704b286277de45269928626d183` (commit 2026-11-26 9:39 PM PT; last repo push 2026-11-26 10:00 PM PT) — https://github.com/noetl/travel/tree/c0c0c1c89ad41704b286277de45269928626d183
- `e2e` `main` `ad8563c3b5903d36686e47a8fa384bed1bf82abd` (commit 2026-11-27 12:24 PM PT; last repo push 2026-11-27 12:24 PM PT) — https://github.com/noetl/e2e/tree/ad8563c3b5903d36686e47a8fa384bed1bf82abd
- `noetl.ai` `main` `4ef8f263ce6d893c96fcc435bce01cc3a512eb10` (commit 2026-11-11 4:40 PM PT; last repo push 2026-11-11 4:40 PM PT) — https://github.com/noetl/noetl.ai/tree/4ef8f263ce6d893c96fcc435bce01cc3a512eb10
- `quantum` `main` `bc4c10a20ee285462d986ff444ee08437516f645` (commit 2026-11-19 9:46 PM PT; last repo push 2026-11-27 5:17 PM PT) — https://github.com/noetl/quantum/tree/bc4c10a20ee285462d986ff444ee08437516f645
- `ops` `main` `7695b1b13550ed4f8d68198ed55e109d723caa87` (commit 2026-11-30 7:06 PM PT; last repo push 2026-11-30 9:54 PM PT) — https://github.com/noetl/ops/tree/7695b1b13550ed4f8d68198ed55e109d723caa87
- `apt` `main` `01e29f2877372723f824ffebdfa2ee7d41dd71e2` (commit 2026-11-30 10:33 AM PT; last repo push 2026-11-30 10:34 AM PT) — https://github.com/noetl/apt/tree/01e29f2877372723f824ffebdfa2ee7d41dd71e2
- `homebrew-tap` `main` `4ef7474ddb8c06b166c3ac6c43c1418029a8d955` (commit 2026-11-30 10:30 AM PT; last repo push 2026-11-30 10:30 AM PT) — https://github.com/noetl/homebrew-tap/tree/4ef7474ddb8c06b166c3ac6c43c1418029a8d955
- `helm` `main` `a4cf98fc8f45fa3afd9355e05fbab97f7e6655c6` (commit 2025-10-10 5:35 AM PT; last repo push 2025-10-10 5:35 AM PT) — https://github.com/noetl/helm/tree/a4cf98fc8f45fa3afd9355e05fbab97f7e6655c6
- `ai-meta` `main` `78c2f351426d08c82e86ca25f2c813fdbcaec97b` (commit 2026-11-30 9:50 AM PT; last repo push 2026-12-01 2:01 PM PT) — https://github.com/noetl/ai-meta/tree/78c2f351426d08c82e86ca25f2c813fdbcaec97b
- `docs` `main` `536d6128f1b0d892ba7c7308f93cd3bec1d0d00c` (commit 2026-11-10 4:22 PM PT; last repo push 2026-11-30 12:18 PM PT) — https://github.com/noetl/docs/tree/536d6128f1b0d892ba7c7308f93cd3bec1d0d00c
- `book` `main` `2777082b2f45d1760e7a4acffb414d09a82fb0e9` (commit 2026-11-19 9:15 PM PT; last repo push 2026-12-01 4:46 PM PT) — https://github.com/noetl/book/tree/2777082b2f45d1760e7a4acffb414d09a82fb0e9
- `noetl.io` `main` `5ad6fade6b5bb2730c23084b4c3bfa030f6c9ac5` (commit 2026-11-07 8:30 PM PT; last repo push 2026-11-07 8:30 PM PT) — https://github.com/noetl/noetl.io/tree/5ad6fade6b5bb2730c23084b4c3bfa030f6c9ac5
- `agent-playbooks` `main` `5de2133cc473c532f16cc4a21dec3b5d9631ae20` (commit 2026-10-17 1:15 PM PT; last repo push 2026-10-17 1:15 PM PT) — https://github.com/noetl/agent-playbooks/tree/5de2133cc473c532f16cc4a21dec3b5d9631ae20
- `agentic-template` `main` `2333f8297fbb1d3b7924209908978aecb29d5291` (commit 2026-09-10 10:03 PM PT; last repo push 2026-09-10 10:03 PM PT) — https://github.com/noetl/agentic-template/tree/2333f8297fbb1d3b7924209908978aecb29d5291
- `cluster-management` `master` `5f28b1795c00c307a8cd62936e18dc75d8ad363a` (commit 2016-01-21 2:55 PM PT; last repo push 2016-02-04 4:07 PM PT) — https://github.com/noetl/cluster-management/tree/5f28b1795c00c307a8cd62936e18dc75d8ad363a
- `gitscripts` `master` `92e347391c13bcae6129fb0edb5ab1669cc72718` (commit 2016-02-17 11:07 AM PT; last repo push 2016-02-17 11:07 AM PT) — https://github.com/noetl/gitscripts/tree/92e347391c13bcae6129fb0edb5ab1669cc72718
- `hadoop-tools` `master` `a57e84cbf72505cc6e8778a97f031496d8fb5527` (commit 2018-03-12 3:10 PM PT; last repo push 2018-03-12 3:10 PM PT) — https://github.com/noetl/hadoop-tools/tree/a57e84cbf72505cc6e8778a97f031496d8fb5527
- `k8s` `main` `05e1901c092a9833c487564827dd160d174766a2` (commit 2024-01-03 5:43 AM PT; last repo push 2024-01-03 5:43 AM PT) — https://github.com/noetl/k8s/tree/05e1901c092a9833c487564827dd160d174766a2
- `monoetl` `main` `c617a9c420aea7f6411ca8f42865cc50381d2eff` (commit 2023-08-09 12:55 AM PT; last repo push 2023-08-09 12:55 AM PT) — https://github.com/noetl/monoetl/tree/c617a9c420aea7f6411ca8f42865cc50381d2eff
- `noetl-api` `main` `9db9a99d8edd5168bebf474998b1535020b8d95d` (commit 2024-01-17 11:58 PM PT; last repo push 2024-01-17 11:58 PM PT) — https://github.com/noetl/noetl-api/tree/9db9a99d8edd5168bebf474998b1535020b8d95d
- `noetl-k8s` `main` `fdcf435500162c421de1dba9236600dd9a33d107` (commit 2023-08-10 10:07 PM PT; last repo push 2023-08-10 10:07 PM PT) — https://github.com/noetl/noetl-k8s/tree/fdcf435500162c421de1dba9236600dd9a33d107
- `noetl-operator` `master` `c1bb7832acc602b301154015e13b1c2c1e9d2ab0` (commit 2018-09-18 9:33 AM PT; last repo push 2018-09-18 9:53 AM PT) — https://github.com/noetl/noetl-operator/tree/c1bb7832acc602b301154015e13b1c2c1e9d2ab0
- `noetl-plugin-http-handler` `main` `ac037916379610cf890ec70f12c21bed7e509aa4` (commit 2023-10-18 7:04 AM PT; last repo push 2023-10-18 7:05 AM PT) — https://github.com/noetl/noetl-plugin-http-handler/tree/ac037916379610cf890ec70f12c21bed7e509aa4
- `noetl-plugins` `main` `7a32cf2ad439e1aa15f9b0a24dfb44538ca757ca` (commit 2024-01-18 6:35 PM PT; last repo push 2024-01-18 6:35 PM PT) — https://github.com/noetl/noetl-plugins/tree/7a32cf2ad439e1aa15f9b0a24dfb44538ca757ca
- `noetl-ui` `develop` `0693c48ff942254a874117293e4d6b787591f96b` (commit 2019-02-25 7:40 AM PT; last repo push 2019-02-25 7:40 AM PT) — https://github.com/noetl/noetl-ui/tree/0693c48ff942254a874117293e4d6b787591f96b
- `saqbit` `main` `031416bfed1d50b8b8e24bd23267c5493bd403c7` (commit 2026-09-14 9:13 AM PT; last repo push 2026-09-17 10:48 PM PT) — https://github.com/noetl/saqbit/tree/031416bfed1d50b8b8e24bd23267c5493bd403c7
- `saqbit-ai-meta` `main` `4c7211c43248b9eedc2737ef0bd18759ae599dcb` (commit 2026-09-14 9:13 AM PT; last repo push 2026-09-17 10:50 PM PT) — https://github.com/noetl/saqbit-ai-meta/tree/4c7211c43248b9eedc2737ef0bd18759ae599dcb
- `soc2-ai-meta` `main` `61fa38cfdfe13a7b678d9f7fdc1f210ac78dd7f0` (commit 2026-06-22 5:33 PM PT; last repo push 2026-06-22 5:33 PM PT) — https://github.com/noetl/soc2-ai-meta/tree/61fa38cfdfe13a7b678d9f7fdc1f210ac78dd7f0

### Counts (this snapshot)

- Total repos: 40 (all accessible; none officially archived)
- code/runtime: 16
- packaging/infra: 5
- docs: 3
- archived/legacy/other: 16

`quantum` is classified as code/runtime (domain application) in addition to the previously named set. `ai-meta` and `helm` are packaging/infra. `noetl.io` is docs (public explainer), distinct from `docs` (noetl.dev).

See also `bench-survey.md` (same date) for benchmarking coverage of code/runtime components.
