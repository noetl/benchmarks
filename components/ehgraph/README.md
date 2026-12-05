# ehgraph

Event Horizon Graph Database. Also called HGraph.

- Class: runtime
- Alias: HGraph
- Repository: https://github.com/noetl/ehgraph
- Results: `components/ehgraph/<version>/results.csv`
- First measurement: [`unreleased-f200516d2f32`](unreleased-f200516d2f32/results.csv) (commit `f200516d2f321082e5d6152d1a607f4b96d65718`, 2026-12-04, not a release tag)

A version directory is that component's git release tag, copied exactly (`v0.15.1` on ehdb, `v3.165.5` on server, `v6.19.2` on worker, and `v6.4.5` on cli are tags that existed on 2026-12-04). When the measured commit has no tag, the directory is `unreleased-` plus the first 12 hex digits of the commit SHA. Create `results.csv` only when you have a measured row. The header is [`schema/result.csv`](../../schema/result.csv). Rows are append-only: [CONTRIBUTING.md](../../CONTRIBUTING.md).
