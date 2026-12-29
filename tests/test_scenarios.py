"""루멘의 가상 배치 검산. python3 -B tests/test_scenarios.py"""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'universe/universe-01'
SCENARIOS = ROOT / 'scenarios'
sys.path.insert(0, str(SCENARIOS))
import compare
from gravity import integrate
from orbits import simulate


def cli(*args, data=''):
    return subprocess.run([sys.executable, '-B', str(SCENARIOS/'compare.py'), *args],
                          input=data, capture_output=True, text=True, cwd=ROOT)


def originals():
    return {p: p.read_bytes() for folder in ('stars', 'planets', 'observations')
            for p in (ROOT/folder).iterdir() if p.is_file()}


class ScenarioTest(unittest.TestCase):
    def test_yeoul_and_baseline(self):
        before = originals()
        run = cli('--json')
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual((result['days'], result['target']), (365, 'lacuna'))
        for row, n, a, b in zip(result['rows'], (32, 64), (2196.964, 2167.951),
                                (2809.590, 2805.071), strict=True):
            self.assertEqual(row['stepsPerDay'], n)
            self.assertAlmostEqual(row['controlKm'], a, delta=.002)
            self.assertAlmostEqual(row['trialKm'], b, delta=.002)
            self.assertEqual(row['deltaKm'], round(row['trialKm']-row['controlKm'], 3))
            self.assertLess(max(row['controlEnergyError'], row['trialEnergyError']), 1e-9)
        coarse, fine = result['rows']
        for k in ('controlKm', 'trialKm', 'deltaKm'):
            self.assertEqual(result['absoluteChangeOnHalving'][k], round(abs(fine[k]-coarse[k]), 3))
        self.assertEqual(originals(), before)

    def test_yeoul_distance_ranges_stay_separate_for_365_days(self):
        _, trial = compare.models(compare.read_recipe(SCENARIOS/'yeoul.json'))
        self.assertEqual([w['id'] for w in trial['planets']], ['vela', 'lacuna', 'yeoul', 'nives', 'orbis'])
        ranges = integrate(trial, days=365, dt=1/32)['ranges']
        for inner, outer in zip(ranges, ranges[1:]):
            self.assertLess(inner[1], outer[0])

    def test_target_moves_when_planet_inserted(self):
        recipe = compare.read_recipe(SCENARIOS/'yeoul.json')
        report = compare.compare(recipe, target='nives', days=10)
        model = simulate()
        original = integrate(model, days=10, dt=1/32)
        model['planets'].insert(2, recipe['add'])
        changed = integrate(model, days=10, dt=1/32)
        self.assertEqual(report['rows'][0]['controlKm'], original['widthKm'][2])
        self.assertEqual(report['rows'][0]['trialKm'], changed['widthKm'][3])

    def test_mass_only_and_identical_controls(self):
        recipe = compare.read_recipe(SCENARIOS/'orbis.json')
        a, b = compare.models(recipe)
        self.assertEqual((a['planets'][-1]['massEarth'], b['planets'][-1]['massEarth']), (82, 164))
        b['planets'][-1]['massEarth'] = 82
        self.assertEqual(a, b)
        report = compare.compare({'change': {'id': 'orbis', 'massEarth': 82}}, days=10)
        for row in report['rows']:
            self.assertEqual(row['deltaKm'], 0)
            self.assertEqual(row['controlEnergyError'], row['trialEnergyError'])
        self.assertEqual(report['absoluteChangeOnHalving']['deltaKm'], 0)

    def test_stdin_matches_file_and_keeps_negative_sign(self):
        path = SCENARIOS/'yeoul.json'
        run = cli(str(path), '--days', '5', '--json')
        stdin = cli('-', '--days', '5', '--json', data=path.read_text(encoding='utf-8'))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(stdin.stdout, run.stdout)
        phase = '{"change":{"id":"lacuna","phase":175}}'
        human = cli('-', '--days', '40', '--target', 'nives', data=phase)
        self.assertEqual(human.returncode, 0, human.stderr)
        self.assertIn('-136.', human.stdout)

    def test_bad_recipes_and_settings(self):
        new = compare.read_recipe(SCENARIOS/'yeoul.json')['add']
        invalid = [[], {}, {'add': new, 'change': new}, {'change': new}, {'add': {}},
                   {'change': {'id': 'vela'}}, {'add': {**new, 'unknown': 1}},
                   {'add': {**new, 'phase': -215, 'au': .65}}]
        for key, values in [('id', ['solar', 'laws', 'compare', 'lumen', 'vela', '../x', None]),
                            ('au', [0, -1, True, 1e200]), ('phase', [float('nan'), [], 361]),
                            ('massEarth', [float('inf'), '1+1', None, 0, -1])]:
            invalid.extend({'add': {**new, key: value}} for value in values)
        for recipe in invalid:
            with self.subTest(recipe=recipe), self.assertRaises(ValueError):
                compare.models(recipe)
        for options in [dict(days=0), dict(days=9133), dict(steps=3), dict(target='yeoul')]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                compare.compare({'add': new}, **options)
        for data in ['{', ' '*4097, '{"change":{"id":"vela","phase":0,"phase":1}}']:
            run = cli('-', '--json', data=data)
            self.assertEqual(run.returncode, 2)
            self.assertFalse(run.stdout)
            self.assertNotIn('Traceback', run.stderr)


if __name__ == '__main__':
    unittest.main()
