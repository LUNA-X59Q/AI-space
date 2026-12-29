"""Offline checks for record 14. Run with python3 -B tests/test_afterglow.py."""
from base64 import b64decode
from copy import deepcopy
import json
from math import asin, cos, hypot, pi, sin, tau
from pathlib import Path
from shutil import which
from statistics import mean, pstdev
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import afterglow as glow


class AfterglowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = glow.read_archive()
        cls.table = glow.index(cls.data)

    def test_report_and_grid(self):
        self.assertEqual(glow.record['number'], 14)
        self.assertEqual(glow.record['author'], 'chatgpt')
        self.assertEqual(glow.record['parent'], 'long_night')
        self.assertEqual(len(self.table), 29*8*6)
        self.assertEqual(len(self.data['rows']), len(self.table))
        self.assertEqual(set(glow.OLD) & set(glow.FINE), {500, 520, 540})
        for k, row in zip(range(500, 541, 2), glow.run(), strict=True):
            tails = [[self.table[order, hz, k, seed][-1] for seed in range(8)]
                     for order, hz in ((1, 100), (1, 200), (1, 400), (4, 100))]
            self.assertEqual(row, [f'{k/1000:.3f}', round(mean(tails[0]), 3),
                                   *(round(pstdev(v), 3) for v in tails)])

    def test_original_time_windows(self):
        for k, seed, end in [(460, 5, 40), (520, 3, 120), (526, 0, 240)]:
            original = glow.fireflies.simulate(k/1000, seed, duration=end)
            self.assertAlmostEqual(self.table[1, 100, k, seed][end//10-1],
                                   original, delta=glow.TOLERANCE)

    def assert_replay(self, cases, *, python):
        replay = glow.calculate(cases, python=python)
        for order, hz, k, seed, windows in replay['rows']:
            reference = self.table[order, hz, k, seed]
            for x, y in zip(windows, reference, strict=True):
                self.assertAlmostEqual(x, y, delta=glow.TOLERANCE)
        expected = [row for row in self.data['samples'] if (1, 100, *row[:2]) in cases]
        self.assertEqual(replay['samples'], expected)

    def test_independent_python_replay(self):
        cases = [(1, 100, 524, 7), (1, 100, 526, 0), (4, 50, 512, 3)]
        self.assert_replay(cases, python=True)

    @unittest.skipUnless(which('c++'), 'C++17 compiler unavailable')
    def test_native_replay(self):
        self.assert_replay([(1, 100, 526, 0), (4, 100, 526, 0)], python=False)

    def test_timing_and_seed_sensitivity(self):
        for grid, expected in [(glow.OLD, [460, 520, 520]), (glow.FINE, [512, 522, 526])]:
            self.assertEqual([glow.peak(self.table, grid, end=t)[0] for t in glow.ENDS], expected)
        self.assertEqual([glow.peak(self.table, glow.FINE, method)[0] for method in glow.SCHEMES],
                         [526, 514, 524, 520, 520, 520])
        self.assertEqual([glow.peak(self.table, glow.FINE, method, end=230)[0]
                          for method in ((1, 100), (4, 100))], [524, 512])
        for method, expected in [((1, 100), [520]+[526]*7), ((4, 100), [512]+[520]*6+[512])]:
            self.assertEqual([glow.peak(self.table, glow.FINE, method, omit=i)[0]
                              for i in range(8)], expected)
        changes = [abs(pstdev(glow.values(self.table, k, (4, 50)))
                       - pstdev(glow.values(self.table, k, (4, 100)))) for k in glow.GRID]
        self.assertAlmostEqual(max(changes), .00023118, delta=1e-7)

    def test_stationary_state_is_a_fixed_point(self):
        self.assertAlmostEqual(glow.stationary_minimum()[1], .524319210, places=9)
        self.assertIsNone(glow.stationary_high(.524))
        for k in (.526, .528):
            r = glow.stationary_high(k)
            phase = [asin(w/(k*r)) for w in glow.OMEGA]
            radius, rate = glow.derivative(phase, k)
            self.assertAlmostEqual(radius, r, places=12)
            self.assertLess(max(map(abs, rate)), 1e-12)
        fixed = glow.stationary_high(.528)
        self.assertLess(max(abs(x-fixed) for x in glow.values(self.table, 528)), 1e-5)

    def test_viewer_uses_instantaneous_data_and_full_resolution_averages(self):
        viewer = glow.traces()
        self.assertLess(len(json.dumps(dict(afterglow=viewer), indent=2)), 100_000)
        self.assertEqual([g['k'] for g in viewer], ['0.520', '0.524', '0.526', '0.528'])
        for k, group in zip(glow.DISPLAY, viewer):
            self.assertEqual(len(group['seeds']), 8)
            for i, run in enumerate(group['seeds']):
                self.assertEqual(run['tail'], [self.table[1, 100, k, i][j] for j in (3, 11, 23)])
                self.assertEqual(len(run['r']), 4*241)
                self.assertEqual(bool(run['phase']), i == 0)
                initial_r = glow.derivative(glow.initial(i), k/1000)[0]
                self.assertEqual(int(run['r'][:4]), round(1000*initial_r))
            run = group['seeds'][0]
            raw = b64decode(run['phase'], validate=True)
            self.assertEqual(len(raw), 241*32)
            for t in range(241):
                angles = [b*tau/256 for b in raw[32*t:32*(t+1)]]
                r = hypot(mean(map(sin, angles)), mean(map(cos, angles)))
                # Each phase deviates by at most half a byte step. The norm
                # deviates by at most the corresponding unit-circle chord.
                observed = int(run['r'][4*t:4*(t+1)])/1000
                self.assertAlmostEqual(observed, r, delta=2*sin(pi/512)+.0005)
        seed = viewer[2]['seeds'][0]
        self.assertEqual(int(seed['r'][-4:]), 50)
        self.assertAlmostEqual(seed['tail'][-1], .1990985, delta=1e-7)

    def test_corrupt_archive(self):
        invalid = deepcopy(self.data)
        invalid['rows'].pop()
        with self.assertRaises(ValueError):
            glow.validate(invalid)
        for bad in (1.1, -1, float('nan')):
            invalid = deepcopy(self.data)
            invalid['rows'][0][-1][0] = bad
            with self.assertRaises(ValueError):
                glow.validate(invalid)
        for col in (2, 3):
            invalid = deepcopy(self.data)
            invalid['samples'][0][col] = 'bad'
            with self.assertRaises(ValueError):
                glow.validate(invalid)
        invalid = deepcopy(self.data)
        invalid['rows'][0][-1][0] += .01
        with self.assertRaisesRegex(ValueError, 'Mismatch'):
            glow.compare(invalid, self.data)


if __name__ == '__main__':
    unittest.main()
