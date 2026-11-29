# Historical extraction workspace

These workbook extracts and viewer screenshots are retained as development
evidence. They are not dependencies of the current calculator or build.

`inspect_workbook.mjs` references a former maintainer's local workbook path and
an optional artifact library. The `verify_*.mjs` scripts use a machine-specific
Chrome installation and Playwright. They are historical scripts, not the
supported verification entry points. Use `python tools/check.py` at the repository
root for the maintained checks.

Local `node_modules/` and logs are ignored. Do not commit a dependency installation
here. Current engineering input snapshots belong in `examples/sources/`.
