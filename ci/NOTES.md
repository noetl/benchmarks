# Notes for the 2026-12-01 noetl Actions baseline

Read-only collection. All 40 repositories returned by `GET /search/repositories?q=org:noetl` were accessible (including the private repos visible to the connected account). No repository returned an access error.

## Repositories with no Actions workflows (19)

These listed successfully and `GET /repos/noetl/{repo}/actions/workflows` returned `total_count: 0`:

- homebrew-tap
- noetl.io (private)
- agent-playbooks
- saqbit-ai-meta (private)
- saqbit (private)
- agentic-template
- soc2-ai-meta
- helm (private)
- noetl-plugins
- noetl-api
- k8s
- noetl-plugin-http-handler
- noetl-k8s (private)
- monoetl (private)
- noetl-ui
- noetl-operator
- hadoop-tools
- gitscripts
- cluster-management

Several of these are older or rarely updated (2016–2024 last push for a number of them). `homebrew-tap` is active (pushed 2026-11-30) but has no workflows in this org repo; Homebrew publish jobs in this snapshot live in other repos' release pipelines (see `update-homebrew-tap` jobs on `cli` releases in `ci_jobs.csv`).

## Workflows with no completed runs

- `noetl/catalog` `release-catalog` (id `377926491`, path `.github/workflows/release.yml`): `total_count: 0` completed runs.
- `noetl/catalog` `Semantic Release` (id `377926493`, path `.github/workflows/semantic-release.yml`): one completed run, conclusion `failure`.

## Sampling gaps (not access failures)

- At most 20 completed runs were stored per workflow, even when `total_count` was much higher (for example `noetl/ehdb` CI `total_count=688`, `noetl/noetl` `forbid-client-term` `total_count=838`, `noetl/server` test `total_count=523`). High-traffic workflows in this snapshot are therefore a recent window, not a full history.
- Job timings were fetched only for the sampled runs described in `README.md`. Most run rows have an empty `job_durations` cell. That absence means "jobs not fetched," not "the run had no jobs."
- `docs` `pr-build`: 18 of the 20 most recent completed runs concluded `action_required` with `run_started_at == updated_at` (duration 0). Jobs were fetched only for the two `success` runs in that sample (2026-11-10). The `action_required` pattern is consistent with a waiting environment or approval gate; this collection did not inspect environment settings.

## Duration formula caveats

`ci_runs.csv` `duration_seconds` is always `updated_at - run_started_at` from the run object, as specified. For ordinary CI jobs this is close to wall-clock runtime. It is **not** reliable for some GitHub-hosted dynamic workflows, and occasionally for older release runs whose records were touched later:

- Copilot code review / Copilot coding agent (`dynamic/copilot-...`) often have `run_started_at` in March–May 2026 and `updated_at` in November–December 2026, producing multi-month "durations" (on the order of 1.8e7–2.2e7 seconds). Treat those as record-update spans, not job runtime.
- Dependabot Updates (`dynamic/dependabot/dependabot-updates`) on `noetl/noetl` similarly should not be summarized with this duration formula. That workflow also had a high failure count in the sample (17 failure / 20 completed).
- Five `gui` `Build image on Release` runs from 2026-05-01–2026-05-04 show `updated_at` of 2026-12-01 and durations around 1.82e7–1.85e7 seconds. Other successful runs of the same workflow are about 249–352 seconds. When summarizing that workflow, exclude the five inflated rows or use job-level `completed_at - started_at` if jobs are fetched later.

A same-day long run that does look like real work: `noetl.ai` `sync-dsl` run 43091428355, `workflow_dispatch`, `run_started_at=2026-11-11T19:53:50Z`, `updated_at=2026-11-11T22:13:40Z`, duration 8390 seconds. Other successful `sync-dsl` runs in the sample cluster around 8–12 seconds.

## Snapshot counts (2026-12-01)

- Repos in org (search): 40
- Repos with workflows: 21
- Workflows listed: 63
- Workflows with at least one captured run: 62
- Captured completed runs: 955
- Of those, started on or after 2026-11-01T00:00:00Z: 540; older than that: 415
- Conclusions in the captured set: success 852, failure 66, cancelled 19, action_required 18
- Sampled jobs: 173 jobs across 77 runs

## Additional observation (2026-12-04)

Loading the 2026-12-01 CSVs unchanged into this repo turned up three skipped jobs whose `duration_seconds` is `-1`. In each case `completed_at` is one second earlier than `started_at`. These are the API values from that snapshot, not corrections, and they were not rewritten to 0:

- `ehdb` run `46751934112` job `bench` (job id `143017141204`, skipped)
- `ehgraph` run `46092450972` job `bench` (job id `140816247354`, skipped)
- `server` run `46546400895` job `publish-ar-cloudbuild` (job id `142298260202`, skipped)

Every captured run row in the same snapshot has `duration_seconds` >= 0. The run-duration caveats in the section above (Copilot, Dependabot, and the five `gui` release rows) are unchanged.
