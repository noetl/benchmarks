# Docs

Snapshots that describe the organization and the benches that already exist. They are not result rows. New collections append a dated section; they do not rewrite an earlier section.

| File | What it is |
| --- | --- |
| [`inventory.md`](inventory.md) | Every repository in `github.com/noetl` on 2026-12-01, with class, visibility, and default-branch SHA. |
| [`bench-survey.md`](bench-survey.md) | Which of those code components had Cargo or other benches on that date, with ehdb (HDB) and ehgraph (HGraph) detail and the gaps. |

The inventory file's see-also link uses this directory's name `bench-survey.md`. The survey body is otherwise the 2026-12-01 text.

CI timing caveats for the same day live next to the CSVs, in [`ci/NOTES.md`](../ci/NOTES.md).
