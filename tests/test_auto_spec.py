import copy
import csv
import json
import tempfile
import unittest
from pathlib import Path
from auto_spec import auto_spec, write_reports
from suspension_linkage_forces import solve_config


class AutoSpecTests(unittest.TestCase):
    def test_bolt_csv_tracks_solved_loads_and_selected_bores(self):
        config = json.loads((Path(__file__).resolve().parents[1] / 'examples/mk12_front.json').read_text())
        result = solve_config(config)
        with tempfile.TemporaryDirectory() as directory:
            write_reports(config, result, Path(directory))
            with (Path(directory) / 'joint_bolt_schedule.csv').open(newline='', encoding='utf-8') as handle:
                rows = list(csv.DictReader(handle))
        expected = result['joint_bolt_schedule']['rows']
        self.assertEqual(len(rows), len(expected))
        for actual, solved in zip(rows, expected):
            self.assertEqual((actual['axle'], actual['joint']), (solved['axle'], solved['joint']))
            self.assertAlmostEqual(float(actual['load_lbf']), solved['load_lbf'])
            self.assertEqual(actual['configured_bore_in'], str(solved['configured_bore_in']) if solved['configured_bore_in'] is not None else '')
            self.assertEqual(actual['single_shear_min'], solved['single']['series'])
            self.assertEqual(actual['double_shear_min'], solved['double']['series'])
            self.assertEqual(actual['governing_case'], solved['governing_case'])

    def test_all_corners_all_member_checks_pass_without_changing_loads(self):
        config = json.loads((Path(__file__).resolve().parents[1] / 'examples/mk12_front.json').read_text())
        original = copy.deepcopy(config)
        selected, result = auto_spec(config)
        self.assertEqual(config, original)
        self.assertEqual(selected['assemblies'], original['assemblies'])
        self.assertEqual(selected['sizing']['material'], original['sizing']['material'])
        self.assertEqual(selected['sizing']['hardware'], original['sizing']['hardware'])
        self.assertEqual(len(result['assemblies']), 4)
        # A larger thin-wall tube must beat a smaller heavy-wall tube by weight.
        rear = selected['sizing']['rear']['lower_fore']
        self.assertEqual(rear['tube_od_in'], 0.5)
        self.assertEqual(rear['tube_id_in'], 0.444)
        self.assertLess(rear['tube_od_in']**2 - rear['tube_id_in']**2,
                        0.4375**2 - 0.34**2)

        for assembly in result['assemblies']:
            self.assertEqual(len(assembly['load_cases']), 7)
            for row in assembly['sizing_summary']:
                if row['member'] == 'shock':
                    self.assertIsNone(row['governing_margin'])
                    continue
                self.assertGreaterEqual(row['tube_od_in'], 0.375)
                if row['member'].startswith(('upper_', 'lower_')):
                    self.assertIsNone(row['wheel_jmx'])
                    self.assertIsNone(row['wheel_jmx_margin'])
                    self.assertTrue(all(c['connection'] != 'wheel' for c in row['hardware_checks']))
                    self.assertTrue(all(not c['mode'].startswith('wheel ') for c in row['jmx_checks']))
                self.assertIn((row['tube_od_in'], row['tube_id_in']),
                              [(t['tube_od_in'], t['tube_id_in']) for t in selected['sizing']['tube_catalog']])
                expected_yield, expected_ultimate = (3.0, 3.0) if row['member'] == 'pushrod' else (1.3, 1.5)
                self.assertEqual(row['yield_safety_factor'], expected_yield)
                self.assertEqual(row['ultimate_safety_factor'], expected_ultimate)
                for check in row['tube_checks']:
                    if check['mode'] == 'tube axial yield':
                        capacity = row['tube_area_in2'] * row['yield_strength_psi'] / expected_yield
                    elif check['mode'] == 'tube axial ultimate':
                        capacity = row['tube_area_in2'] * row['ultimate_strength_psi'] / expected_ultimate
                    else:
                        capacity = row['critical_buckling_load_lbf'] / expected_ultimate
                    self.assertAlmostEqual(check['allowable_load_lbf'], capacity)
                for kind in ('tube_checks', 'jmx_checks', 'hardware_checks'):
                    self.assertTrue(row[kind])
                    for check in row[kind]:
                        self.assertGreaterEqual(check['margin'], 0.1)

    def test_impossible_catalog_target_fails(self):
        config = json.loads((Path(__file__).resolve().parents[1] / 'examples/mk12_front.json').read_text())
        with self.assertRaises(ValueError):
            auto_spec(config, target=1e6)
