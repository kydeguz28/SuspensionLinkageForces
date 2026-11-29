"""Select catalog tubes and JMX ends to meet every modeled member margin."""
import copy
import csv
import json
from pathlib import Path

from suspension_linkage_forces import expand_config, solve_config, build_sizing_summary
from linkage_viewer import write_viewer_html

ROOT = Path(__file__).resolve().parent


def auto_spec(config, target=0.1):
    """Return a newly sized configuration and solved result without mutating inputs.

    Tubes minimize area, then rod ends are tried in increasing bore order.
    The final fixed selections must pass every modeled corner and load case.
    Member-specific tube factors are interpreted by build_sizing_summary.
    """
    config = copy.deepcopy(config)
    config['sizing']['auto_size_tubes'] = True
    config['sizing']['minimum_tube_margin'] = target
    expanded = expand_config(config)
    solved = solve_config(expanded)
    sizing = config['sizing']
    selections = sorted(sizing['jmx_safe_axial_load_lbf'],
                        key=lambda name: sizing['hardware']['bolt_diameter_in'][name])
    for axle in ('front', 'rear'):
        pairs = [(a, s) for a, s in zip(expanded['assemblies'], solved['assemblies'])
                 if a['axle'] == axle]
        for member, spec in sizing[axle].items():
            candidates = []
            for assembly, result in pairs:
                row = next(r for r in build_sizing_summary(assembly, result, sizing)
                           if r['member'] == member)
                candidates.append(row)
            tube = max(candidates, key=lambda r: r['tube_area_in2'])
            spec['tube_od_in'] = tube['tube_od_in']
            spec['tube_id_in'] = round(tube['tube_id_in'], 6)
            for selection in selections:
                for end in ('chassis_jmx', 'wheel_jmx'):
                    if spec.get(end) is not None:
                        spec[end] = selection
                rows = [next(r for r in build_sizing_summary(a, s, sizing)
                             if r['member'] == member) for a, s in pairs]
                if all(r['governing_margin'] >= target for r in rows):
                    break
            else:
                raise ValueError(f'No catalog rod end passes {axle}.{member}')
    # Persist selected dimensions rather than relying on display-time sizing.
    sizing['auto_size_tubes'] = False
    sizing['source_note'] = (
        f'Catalog auto-selection with minimum modeled margin {target:g} across both '
        'sides and every load case. Minimum-weight tubes (minimum area at fixed length and density) and smallest passing '
        f"JMX size at each fitted end. Minimum tube OD {sizing.get('minimum_tube_od_in', 0):g} in. "
        'Configured material strengths and per-member tube safety factors retained. '
        f"Stock OD/ID pairs: {sizing.get('tube_catalog_source', 'configured tube catalog')}. "
        'Rod-end checks remain workbook proxies; physical fit and damper ratings unverified.'
    )
    result = solve_config(config)
    for assembly in result['assemblies']:
        for row in assembly['sizing_summary']:
            if row['member'] != 'shock':
                if row['governing_margin'] < target:
                    raise ValueError(f"Final specification fails: {assembly['name']} {row['member']}")
    return config, result


def write_reports(config, result, report_dir):
    """Refresh all human-readable sizing snapshots from one solved result."""
    report_dir.mkdir(parents=True, exist_ok=True)
    lines = ['# Mk12 minimum-weight tube candidates', '',
             f"Minimum tube OD: {config['sizing'].get('minimum_tube_od_in', 0):g} in.", '',
             'Objective: minimize tube weight at each fixed member length and common material density. Weight is proportional to A = pi/4 * (OD^2 - ID^2). Exact listed OD/ID pairs are used.', '',
             'Target: MS >= +0.10 for every modeled tube, JMX proxy, bolt shear, rod-end shank, and plug check. Configured strengths and per-member tube safety factors retained. Both sides and all seven cases checked. Dimensions are inches.', '',
             f"Stock source: {config['sizing'].get('tube_catalog_source', 'configured tube catalog')}. Only listed tube OD/ID pairs are eligible.", '',
             '| Axle | Member | Tube OD | Wall | ID | Tube FS yield / ultimate & buckling | Weight reduction vs 0.4375 OD / 0.3395 ID reference | Inboard / outboard rod end | Inboard bolt bore | Minimum MS | Governing mode |',
             '|---|---|---:|---:|---:|---|---:|---|---|---:|---|']
    for assembly in result['assemblies']:
        if not assembly['name'].endswith('_right'):
            continue
        for row in assembly['sizing_summary']:
            if row['member'] == 'shock':
                continue
            bore = config['sizing']['hardware']['bolt_diameter_in'][row['chassis_jmx']]
            item = next(t for t in config['sizing']['tube_catalog'] if abs(t['tube_od_in']-row['tube_od_in']) < 1e-8 and abs(t['tube_id_in']-row['tube_id_in']) < 1e-8)
            reduction = 100*(1-(row['tube_od_in']**2-row['tube_id_in']**2)/(.4375**2-.3395**2))
            ends = f"{row['chassis_jmx']} / {row['wheel_jmx'] or 'N/A'}"
            lines.append(f"| {assembly['name'].split('_')[0]} | {row['member']} | {row['tube_od_in']:.4f} | {item['wall_thickness_in']:.5f} | {row['tube_id_in']:.4f} | {row['yield_safety_factor']:g} / {row['ultimate_safety_factor']:g} | {reduction:.1f}% | {ends} | AN{round(16*bore)} | {row['governing_margin']:.3f} | {row['governing_margin_mode']} |")
    lines += ['', 'Damper ratings are not supplied. Shared upright joints, shock-eye fit, pivot moment/bending, tab and weld strength, and tube-insert fit are not verified by these member checks. Bolt lengths require measured grip stacks. Browser-saved tube/JMX overrides can supersede these defaults.', '']
    (report_dir / 'auto_spec.md').write_text('\n'.join(lines), encoding='utf-8')
    bolt_lines = ['# AN joint-bolt schedule - preliminary', '',
                  'All corners and load cases. Load-only minima use MS >= 0, 70 ksi shear strength and FS 1.5; selected member hardware is checked to MS >= +0.10. Bore/stack confirmation and pivot moment checks remain required.', '',
                  '| Axle | Joint | Peak lbf | Single shear minimum | Double shear minimum | Configured bore in | Governing case |',
                  '|---|---|---:|---|---|---:|---|']
    for row in result['joint_bolt_schedule']['rows']:
        bolt_lines.append(f"| {row['axle']} | {row['joint']} | {row['load_lbf']:.1f} | {row['single']['series']} | {row['double']['series']} | {row['configured_bore_in'] or 'TBD'} | {row['governing_corner']} / {row['governing_case']} |")
    (report_dir / 'joint_bolt_schedule.md').write_text('\n'.join(bolt_lines) + '\n', encoding='utf-8')
    fields = ['axle', 'joint', 'load_lbf', 'configured_bore_in', 'governing_corner',
              'governing_case', 'note', 'single_shear_min', 'single_margin',
              'double_shear_min', 'double_margin', 'single_existing_bore_margin',
              'double_existing_bore_margin', 'dash_length']
    with (report_dir / 'joint_bolt_schedule.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in result['joint_bolt_schedule']['rows']:
            record = {key: row.get(key) for key in fields}
            for kind in ('single', 'double'):
                record[f'{kind}_shear_min'] = row[kind]['series']
                record[f'{kind}_margin'] = row[kind]['margin']
            record['dash_length'] = 'TBD - measure stack'
            writer.writerow(record)


def main():
    path = ROOT / 'examples/mk12_front.json'
    config, result = auto_spec(json.loads(path.read_text(encoding='utf-8')))
    path.write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    write_viewer_html(expand_config(config), result, ROOT / 'index.html')
    write_reports(config, result, ROOT / 'reports')
    print((ROOT / 'reports/auto_spec.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
