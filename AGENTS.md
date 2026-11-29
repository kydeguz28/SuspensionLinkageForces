# Maintaining this repository

This calculator must be understandable to the next suspension lead. Read
`docs/HANDOFF.md` before changing the model or build workflow.

- Keep the solver dependency-free (Python 3.10+). Editor checks use Node built-ins.
- Active vehicle input: `examples/mk12_front.json` (both axles and mirrored sides).
  The separate front shock motion-ratio study is historical Mk11 work.
- Change `viewer_template.html`, then regenerate `index.html`; never patch only
  the generated site. Keep calculation explanations consistent with the solver.
- Preserve coordinate signs, full member loads at each rod end, exact stock OD/ID
  pairs, and per-member safety factors. Never silently relax a sizing requirement.
- Store new engineering source evidence in `examples/sources/` with provenance.
  Distinguish measured inputs, assumptions, historical references, and outputs.
- When changing geometry, loads, stock, or factors, update the relevant tests and
  regenerate affected reports. Run `python tools/check.py` before handing off.
- Bump `sizing.spec_revision` when released sizing defaults change so old browser
  overrides cannot hide them. Browser edits are not source configuration changes.
- Keep handoff instructions current as commands, assumptions, or ownership change.
  Favor focused functions and descriptive names; avoid unrelated solver rewrites.
- Do not commit dependencies, caches, scratch logs, or unrelated personal files.
  Preserve historical evidence unless its removal is explicitly requested.
- Do not deploy or change engineering assumptions merely as part of cleanup.
