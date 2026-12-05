# Components

Each directory here is one NoETL component. A result is a CSV file one level further down:

```text
components/<component>/<version>/results.csv
```

`<component>` is the GitHub repository name (`ehdb`, not `HDB`). `<version>` is that repository's release tag, or `unreleased-` plus the first 12 hex digits of the commit when the commit is not tagged. The header of `results.csv` is [`schema/result.csv`](../schema/result.csv). The file is created with the first measured row, not before.

The index of tracked components, with repository links, is in the [top-level README](../README.md). Names and one-line descriptions are also in [`schema/components.csv`](../schema/components.csv).
