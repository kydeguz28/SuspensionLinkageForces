# Suspension lead handoff

## Start here

Install Python 3.10+ and Node.js 22. No pip or npm packages are needed for the
calculator or its automated checks. Run these commands from the repository root:

```text
python tools/check.py
python suspension_linkage_forces.py examples/mk12_front.json --output-dir outputs
```

Open `outputs/suspension_linkages_3d_current.html`. The alternate filename
`suspension_linkages_3d.html` contains the same viewer. Generated CSV and JSON
results are in `outputs/`. This command evaluates configured dimensions; it does
not replace the saved tube selections.

## What to edit

| File | Responsibility |
| --- | --- |
| `examples/mk12_front.json` | Active Mk12 geometry, loads, materials, stock catalog, and selected sizes for **both axles** |
| `examples/sources/` | Input provenance and historical source data; see its README |
| `suspension_linkage_forces.py` | Vector math, equilibrium, motion solving, chassis loads, and strength checks |
| `auto_spec.py` | Minimum-weight selection, saved design defaults, and report generation |
| `bolt_schedule.py` | Joint load envelopes and preliminary bolt shear sizing |
| `linkage_viewer.py` | Packages solved data and rod-end alternatives into the HTML template |
| `viewer_template.html` | Viewer layout and JavaScript, including editable tube recalculation |
| `index.html` | Generated, checked-in main viewer; do not edit directly |
| `reports/` | Generated sizing and bolt snapshots |
| `tests/` | Python engineering checks and Node editor-calculation checks |
| `tools/check.py` | Full verification entry point, also used by CI |
| `front-shock-motion-ratio/` | Separate Mk11 travel study, with its own config, generator, and tests |
| `tmp_sheet_read/` | Historical workbook extraction and screenshots; not needed to run/build |

The original workbook is not bundled. Its extraction script uses a previous
maintainer's local path and an optional artifact library; it is historical tooling,
not setup instructions. Temporary dependency files and unrelated outputs are no
longer versioned; local copies may still exist on the previous maintainer's machine.

## Change and re-size the design

1. Record new source measurements in `examples/sources/`, including units, date,
   origin, and coordinate conversion. Update the active config from that evidence.
2. Update `sizing.tube_catalog` with exact allowed OD/ID pairs. Its source snapshot
   is `examples/sources/allowed_4130_tubes.json`; keep the two in agreement. The
   source snapshot is provenance, not automatically loaded by the solver.
3. Review factors and load cases before re-sizing. Increment `sizing.spec_revision`
   for changed design defaults, using a descriptive value with the change date.
4. Run `python auto_spec.py`. This **overwrites** selected tube/JMX dimensions in
   the active config and regenerates root `index.html`, `reports/auto_spec.md`,
   and both bolt schedule reports. Review those diffs together.
5. Run `python tools/check.py`, open the viewer, and inspect changed members,
   margins, force signs, and source geometry. Node tests check calculation logic;
   they do not replace a visual browser check.
6. Commit source inputs, code, tests, and regenerated artifacts together.

For a template-only change, regenerate without re-sizing:

```text
python suspension_linkage_forces.py examples/mk12_front.json --output-dir outputs
python -c "from pathlib import Path; Path('index.html').write_bytes(Path('outputs/suspension_linkages_3d_current.html').read_bytes())"
python tools/check.py
```

## Engineering conventions to preserve

- Dimensions are inches and forces are lbf unless a field explicitly says otherwise.
  Active source coordinates map right-side `(X, Y, Z)` to model `(X, Y, -Z)`;
  left-side geometry mirrors Y. Rear source X already includes the axle offset.
- Positive member force is tension; negative is compression. Each tube end carries
  the full member force, not half of it.
- A-arm legs have inboard rod ends only. Their `wheel_jmx: null` explicitly means
  no outboard rod end or threaded rod-end plug; auto-sizing and browser overrides
  must preserve that absence. The separate upright joint is not a per-leg JMX.
  Tie rods and pushrods have two rod ends. This gives 32 fitted rod ends per car.
- The sizing objective is minimum cross-sectional area at fixed member length and
  density. Larger OD can weigh less and resist buckling better than smaller OD.
- Current pushrod tube factors are 3 for yield, ultimate, and Euler buckling.
  Other tubes use 1.3 for yield and 1.5 for ultimate/buckling. The per-member
  fields override material defaults. Hardware factors are separate.
- Minimum modeled margin is +0.10 after safety factors: `MS = allowable/load - 1`.
  Current selection checks four corners and seven cases per corner.
- Only the 11 specified tubing pairs are active stock. OD-only round and hex stock
  do not define tubes. The larger McMaster source catalog is historical.
- JMX and plug checks retain workbook-derived assumptions. Positive margins do
  not verify insert fit, rod-end misalignment, attachment bending, welds, fatigue,
  damper capacity, or grip-stack dimensions. Preserve those open items at handoff.

## Browser state and deployment

Browser edits live in local storage. Exporting them does not update the config.
Copy accepted dimensions into the active config and regenerate to make them part
of the shared design. A new spec revision isolates old saved overrides; within the
same revision, use **Reset saved specs** to see configured defaults.

GitHub Pages deploys on a push to `main` or a manual Actions run. The Pages job
runs the full check command, rebuilds from the active config and template, and
publishes the main viewer plus CSV/JSON downloads and its icon. It does not run
auto-sizing or publish the separate motion-ratio study. Pull requests run checks
without deploying. Review changes before merging to `main`.

## At the next handoff

Walk the incoming lead through one geometry change, one re-sizing run, and one
browser override/reset. Record the released commit, source CAD/workbook locations,
remaining unverified joint details, and access to repository/Pages settings. Keep
this guide and `README.md` updated during the year rather than reconstructing the
workflow at the end.
