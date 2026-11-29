# Bruin Formula Racing Suspension Linkage Calculator

**New maintainer:** start with [the suspension lead handoff guide](docs/HANDOFF.md).
It maps the source files, design-change workflow, checks, and deployment.
Run `python tools/check.py` for complete verification (Python and Node.js required).

This is a dependency-free Python version of the core calculation in the supplied
Mk11 suspension-force spreadsheet. It accepts multiple tire load cases and 3D
pickup coordinates, then calculates:

- axial force in the front steering tie rod or rear toe/tie rod;
- axial force in the fore and aft legs of both wishbones;
- pushrod or pullrod force at an A-arm/rocker pickup;
- shock force from the rocker geometry;
- rocker pivot force reaction and reaction moment;
- spring compression and moved pickup coordinates for each load case; and
- a numerical conditioning warning for weak or nearly singular geometry.

Positive axial force means **tension**. Negative axial force means
**compression**.

## Current coordinates

The main viewer uses `examples/mk12_front.json`. The front and rear static linkage
tables are recorded in `examples/sources/mk12_linkage_table_updates_2026-11-01.json`.
They give vehicle coordinates in inches. The model uses (X, Y, -Z) on the right
and mirrors Y on the left; rear X already includes the axle offset. The rocker
pushrod pickup follows the inboard pushrod endpoint. Spring mounts and rocker
pivot axes retain the geometry from `examples/sources/mk12_geometry_updates_2026-10-23.json`.
Contact patches remain `[0,22.5,0]` front and `[-61,22.5,0]` rear before mirroring.
Earlier source exports remain historical references.

The separate `front-shock-motion-ratio` study remains the Mk11 study.

## Run it

Python 3.10 or newer is sufficient; there are no third-party dependencies.

```powershell
python suspension_linkage_forces.py examples/mk12_front.json --output-dir outputs
```

The command prints a summary and writes `suspension_forces.json`,
`suspension_forces.csv`, and a self-contained interactive
`suspension_linkages_3d.html` viewer. Open the HTML file in any modern browser;
it does not require a server or internet connection.

The viewer supports drag-to-orbit, Shift-drag panning, wheel zoom, assembly and
load-case selection, component or force coloring, joint/member labels, hover and
click inspection, collision-aware labels, and an optional chassis-force-vector
overlay for the selected load case. Its
**Member Sizing** tab reports the peak axial force and load case for every corner
and member, automatically selects the lightest configured tube that clears the
tube-margin target, reports the inboard/outboard JMX selections, and separates
tube margin from the overall governing margin. Select a member to expand its
area, inertia, Euler load, applied/allowable loads, equations, safety factors,
and individual margins.

The **Methods** tab traces the derivation from tire wrench through the six-member
upright equilibrium matrix, rocker/shock moment balance, spring-loaded kinematic
iteration, and chassis reactions. Its free-body and rocker diagrams are generated
from the active assembly's exact 3D pickup coordinates and load case, alongside
the numerical workbook-parity checks.

The **Chassis Loads** tab reports the suspension-on-chassis force vector at each
wishbone/tie-rod pickup, the shock chassis pickup, and the equivalent rocker-axis
wrench for the selected load case. Push/pull rods are internal to this free body
and are therefore represented through the rocker and shock reactions rather than
double-counted as chassis interfaces. Select a load case to inspect the force,
local moment, and magnitude at each physical mounting interface. The **Maximum
across all load cases** option independently selects the largest force magnitude
at each hardpoint and reports the governing case and matching vector components.

Sizing uses each member's configured `tube_od_in` and `tube_id_in` with 4130
properties: 29 Msi elastic modulus, 70 ksi yield, 95 ksi ultimate, FSy 1.3, and
FSu 1.5 by default; current front/rear pushrod tubes override both factors to 3.
Every supplied load case is checked for axial yield and ultimate; every
compression case is also checked for Euler buckling. Set `auto_size_tubes` to
`true` to instead select the minimum-area catalog tube that clears
`minimum_tube_margin`. A member is a two-force load path: its solved signed
axial force is the tube force, and its magnitude is also the applied load at
each fitted rod end. It is **not** split between tube and ends. A-arm legs have
inboard rod ends only: `wheel_jmx: null` means no outboard rod end or threaded
rod-end plug. Tie rods and pushrods have rod ends at both interfaces. There are
32 fitted rod ends across the four corners; separate upright joints are not
per-leg JMX rod ends. Their displayed margin is a workbook-derived axial
tensile proxy, not a substitute for the rod-end manufacturer's
radial/misalignment rating. A margin is calculated as `allowable / applied - 1`,
so a negative value fails.

The supplied workbook-parity hardware table additionally checks the selected
AN-tab bolt in shear, rod-end threaded shank in tension and shear, and tube plug
in shear. Its JMX3/JMX4/JMX5 dimensions, thread pitches, and shear areas are
stored in `sizing.hardware`; these checks use the workbook’s mode-specific
strength and safety-factor inputs. They do not replace manufacturer radial-load,
misalignment, or fatigue verification.

## Editing tube specifications in the viewer

The **Member Sizing** tab lets you enter a member's tube OD and ID directly in
its **Calculations** panel. The viewer immediately recalculates yield, ultimate,
Euler-buckling, and JMX-proxy margins for every load case. Changes are saved in
that browser's local storage, so the generated viewer remains a static site.
Use **Export tube specs** to download a portable JSON record, then **Import
specs** to apply it in another browser or on another computer. The export is a
viewer override; copy its dimensions into the source input JSON before treating
them as a version-controlled design release.

Run the verification suite with:

```powershell
python -m unittest discover -s tests -v
```

## Input model

Each assembly contains exactly six two-force members:

1. front steering tie rod or rear toe/tie rod;
2. lower wishbone fore leg;
3. lower wishbone aft leg;
4. upper wishbone fore leg;
5. upper wishbone aft leg; and
6. pushrod or pullrod.

For each member:

- `application` is the point where the member acts on the moving suspension;
- `anchor` is its chassis or rocker pickup; and
- the push/pull rod must have `"role": "pushrod"`.

The pushrod `application` can be the actual A-arm vertex. Its `anchor` must equal
`rocker.pushrod_pickup`. The rocker also needs two points defining its pivot axis,
the shock pickup on the rocker, and the shock pickup on the chassis.

Each load case supplies `force`, the force applied by the tire/ground **to the
suspension**. It acts at `contact_patch` unless that case provides a different
`application`. An optional free `moment` may also be supplied. Coordinates can be
in inches or millimetres, but every coordinate in one assembly must use the same
unit. Moments must use force × coordinate units (for example lbf-in).

The Mk11 CAD coordinate convention remains unchanged and uses negative Z upward.
Tire-load inputs deliberately use vehicle force axes instead: +X points toward
the front of the car, +Y toward the left side, and +Z toward the sky. The solver
maps those load components into the CAD basis internally; it does not relabel or
sign-flip any geometry coordinates.

The Mk11 example preserves the workbook's source load values. Its
`tire_force_to_coordinate_signs` value is `[-1, -1, -1]`, so the complete tire
force vector—including `Fx`—is reversed when it is applied to the suspension
model. This force conversion does not alter any CAD geometry coordinates.

The example solves all four physical corners. Positive-Y front-right and
rear-right geometry uses the supplied CAD rocker and shock coordinates; the
front-left and rear-left geometry is mirrored across the vehicle center plane.
Each corner receives its own tire-force vector from the workbook's `MATLAB Loads`
table, so inside and outside cornering loads are not treated as equal. The
front rocker-axis direction is still assumed parallel to model X; replace its two
axis points when a measured front axis is available.

## Ride height and spring movement

The example defines the initial coordinates as ride height and uses:

- 631 lbf full-car weight;
- 50.4% front / 49.6% rear distribution;
- 86.5 lbf total unsprung weight, provisionally split equally among four corners;
- 600 lbf/in front springs and 450 lbf/in rear springs.

This gives tire loads of 159.012 lbf front and 156.488 lbf rear per corner. After
subtracting 21.625 lbf unsprung weight at each corner, the spring-supported wheel
loads are 137.387 lbf front and 134.863 lbf rear. The rocker geometry converts
those into the ride-height shock preload. Load-case shock travel is then measured
relative to ride height, not relative to the spring's free length.

The first viewer option, **Ride Height Static**, applies only these vertical tire
reactions. The simplified free body also applies the per-corner unsprung weight
downward at the contact patch, so the solved net suspension loads are 137.387 lbf
front and 134.863 lbf rear while the displayed tire arrow remains the full ground
reaction. This case has zero calculated shock travel by definition.

For each load case the nonlinear kinematic solve holds all six two-force member
lengths fixed, treats the upright/wheel as one rigid body, rotates the rocker only
about its fixed pivot axis, and enforces `spring force = ride-height preload +
rate × shock travel`. The moved coordinates are stored below
`load_cases[].kinematics.geometry` in the JSON output and are used by the 3D
viewer. The chassis-side shock pickup remains fixed.

## Engineering assumptions

This is a quasi-static, rigid-body model. All six links are ideal
pin-jointed two-force members; friction, joint offsets, member bending, compliance,
inertial loads, and brake torque are omitted unless added as an external moment.
The rocker is treated as rigid and its shock force is found by moment equilibrium
about the pivot axis. The reported pivot reaction moment is the couple that the
pivot/bearings must react perpendicular to that axis.

If a pushrod mounts partway along a flexible wishbone, this global model gives the
load-path estimate but not local wishbone bending stress. Use a beam/FEA model for
that local detail and validate critical results against CAD, hand calculations,
and measured load cases before sizing safety-critical parts.

The equal four-way unsprung-weight split is an explicit assumption. Replace it
with measured front/rear corner unsprung weights when available. Unsprung weight
is currently removed as a scalar per-corner ride-height load; locating unsprung
component centers of gravity would be required to include their exact moments.


## Joint AN bolt schedule

Member Sizing includes a preliminary joint-by-joint AN shear schedule generated
from the current configuration and all load cases. Each axle row takes the
maximum across both physical sides. Shared upper/lower outboard pickups use the
simultaneous vector sum of the two legs, not the sum of independent peak loads.
Pushrod endpoints carry the full axial rod load; shock endpoints carry shock
load. The bellcrank pivot uses its resultant force only and is explicitly a
lower-bound screen pending moment/bearing-span checks.

The table preserves the linkage-sheet 70 ksi shear strength and FS 1.5 and
shows one- and two-plane results, bore compatibility, and governing cases.
Lengths and locking suffixes remain unspecified until measured grip stacks,
bores and joint arrangements are supplied. Bigger installed bores are retained;
a smaller load-based diameter does not authorize downsizing a bearing interface.
The schedule assumes unthreaded shanks at shear planes and does not validate
joint bending, fatigue, tabs, welds or the model's idealized arm load path.

Current snapshot downloads: `reports/joint_bolt_schedule.csv` and
`reports/joint_bolt_schedule.md`. The JSON and viewer schedules regenerate with
the solver; run `python auto_spec.py` to refresh both report snapshots after
geometry or sizing changes. `python tools/check.py` detects stale snapshots.

Cornering loads include both original and mirrored acceleration/braking cases.
Mirroring swaps left/right wheel loads and reverses the lateral component,
preserving vertical load transfer. All seven cases (28 corner solutions) feed
the member, joint-bolt, and chassis-load envelopes.

## Editable rod ends

Member Sizing has independent inboard/outboard JMX selectors. Each selection
applies to both sides of the axle, preserving symmetric specifications. Margins,
AN bolt/rod-end/plug checks, governing status, and bolt-schedule bore checks update
immediately using solver-generated checks. Choices persist in local browser
storage and are included with tube dimensions in Export member specs / Import
specs. Reset saved specs restores both tubes and rod ends to configured defaults.
These browser overrides do not rewrite the source JSON or report snapshots.
Run `node tests/check_jmx_editor.cjs` after regenerating `index.html` to check
independent ends, mirroring, hardware calculations, and storage.

Both active front and rear shock-packaging rods are named `pushrod`. The viewer
migrates older saved/imported `pullrod` tube and JMX keys to `pushrod`, preserving
existing selections. This naming update does not change geometry or load signs.

## Current auto-selected Mk12 specifications

Run `python auto_spec.py` to select minimum-area catalog tubes and the smallest
JMX size that meets MS >= +0.10 at fitted ends across all four corners and all load
cases. This writes the selected dimensions and ends into `examples/mk12_front.json`,
regenerates `index.html`, and refreshes `reports/auto_spec.md` and the bolt schedule.
The active catalog contains the 11 tubing OD/ID pairs from the supplied stock list,
recorded in `examples/sources/allowed_4130_tubes.json`. OD-only round and hex stock
are excluded. Front and rear pushrod tubes use FS 3 for yield, ultimate strength,
and Euler buckling. Other tubes retain FS 1.3 for yield and 1.5 for ultimate/buckling;
rod-end and bolt factors are unchanged. Per-member `yield_safety_factor` and
`ultimate_safety_factor` override material defaults, including browser recalculation.
The stock/FS update starts a new spec revision so earlier browser overrides do not
mask it. The saved configuration uses
explicit dimensions (`auto_size_tubes: false`) so exported specs match the selection.
Damper ratings and physical joint/insert fit remain unverified. Browser-saved tube
or JMX overrides take precedence over regenerated defaults.

## Plug thread engagement

The **Plugs** tab maps each fitted rod-end interface to its current JMX3/4/5 selection.
A-arm outboard ends are excluded.
It reproduces the supplied workbook's Minimum Thread Engagement rows 9–11,
including the 1.5 engagement factor and source thread dimensions. Defaults round
up to full threads and then five decimal places. Proposed lengths are editable
and saved independently per corner/end in this browser. JMX and tube overrides
from Member Sizing update the plug calculations when the tab opens.

Cap thickness is 0.130 in and density is 0.284 lb/in³. Weight uses annular cap and
insert volumes with current tube OD/ID, correcting the workbook's inconsistent
E17/E26 formulas and historical front references. Missing thread data or impossible
insert geometry does not produce a valid weight. Positive insert wall is only a
geometric screen, not strength or weld validation. Thread/material assumptions and
equations are documented in the tab and `examples/sources/minimum_thread_engagement.json`.

Run `node tests/check_plug_editor.cjs` after regenerating `index.html` to verify
workbook parity, per-end selection, mass calculations and invalid-input handling.
