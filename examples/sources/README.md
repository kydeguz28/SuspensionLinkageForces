# Input evidence

The executable vehicle configuration is `../mk12_front.json`. Files here document
where its inputs came from; editing them alone does not change the model.

- `allowed_4130_tubes.json`: current 11 tube OD/ID pairs from the supplied stock
  screenshot (2026-11-28). Keep its catalog synchronized with the active config.
- `mk12_linkage_table_updates_2026-11-01.json`: active static linkage endpoints.
- `mk12_geometry_updates_2026-10-23.json`: retained spring and rocker pivot inputs.
- `minimum_thread_engagement.json`: workbook-derived thread data, loaded by the viewer generator.
- `mcmaster_4130_tubes.json`: previous broader stock catalog; historical reference.
- Earlier September updates and CAD CSV/TSV exports: historical evidence. Read the
  active config's source notes and the handoff guide before substituting them.

Preserve provenance, units, coordinate basis, and any assumptions when adding new
source evidence. Never label inferred or illustrative geometry as measured.
