"""Observation 003 regression tests. Run with python3 -B tests/test_orbis_sweep.py."""
from decimal import Decimal
from pathlib import Path
from shutil import which
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import orbis_sweep as sweep


class OrbisSweepTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = sweep.read_archive()
        cls.widths = {(a, d, f): Decimal(str(w)) for a, d, f, w, _ in cls.rows}

    def test_calendar_and_predecessor(self):
        self.assertEqual(sweep.DAYS, 9132)
        self.assertEqual(len(self.rows), 528)
        self.assertEqual(len(self.widths), len(self.rows))
        self.assertEqual(len({a for a, _, _ in self.widths}), 108)
        self.assertEqual(sum(d*sweep.DAYS for _, d, _ in self.widths), 799524864)
        self.assertLess(max(row[4] for row in self.rows), 1e-10)
        original = sweep.orbis_phase.read_archive()
        self.assertEqual(len(original), 20)
        for a, d, f, width, _ in original:
            self.assertAlmostEqual(float(self.widths[a, d, f]), width, delta=.002)
        for a, d, f in self.widths:
            if f == 1:
                self.assertGreater(self.widths[a, d, 2], self.widths[a, d, 1])

    def test_report_uses_unrounded_differences(self):
        table = sweep.run()
        self.assertEqual(sweep.record['parent'], 'orbis_phase')
        self.assertEqual(sweep.record['number'], 11)
        self.assertEqual(sweep.record['author'], 'chatgpt')
        self.assertEqual([row[0] for row in table], list(range(13, 360, 15)))
        for a, base, doubled, delta, step_change in table:
            w1, w2 = self.widths[a, 128, 1], self.widths[a, 128, 2]
            other = self.widths[a, 64, 2] - self.widths[a, 64, 1]
            self.assertEqual((base, doubled), (float(round(w1, 1)), float(round(w2, 1))))
            self.assertEqual(delta, float(round(w2-w1, 1)))
            self.assertEqual(step_change, float(round(abs(w2-w1-other), 2)))
        # 4,223.9 - 3,063.1 would yield 1,160.8 if rounded too soon.
        self.assertEqual(max(table, key=lambda row: row[3]), [238, 3063.1, 4223.9, 1160.9, .16])
        self.assertEqual(min(table, key=lambda row: row[3])[0], 148)
        self.assertEqual({a for a, _, _, delta, _ in table if delta > 1100}, {58, 73, 223, 238})

    def test_windows_and_step_sensitivity(self):
        curves = sweep.curves()
        self.assertEqual([c['window'] for c in curves], [[43, 88], [208, 253]])
        for curve, (left, right, peak) in zip(curves, [(52, 74, 63), (217, 251, 233)]):
            lo, hi = curve['window']
            points = curve['points']
            self.assertEqual([p[0] for p in points], list(range(lo, hi+1)))
            for col, d in [(1, 128), (2, 256)]:
                for p in points:
                    a = p[0]
                    self.assertEqual(p[col], float(self.widths[a, d, 2]-self.widths[a, d, 1]))
                self.assertEqual(max(points, key=lambda p: p[col])[0], peak)
                self.assertEqual([p[0] for p in points if p[col] > 1100], list(range(left, right+1)))
        for d, change in [(32, '46.102'), (64, '11.493'), (128, '2.872')]:
            diffs = [(abs(sweep.increase(self.widths, a, d) - sweep.increase(self.widths, a, 2*d)), a)
                     for a in sweep.ANGLES]
            self.assertEqual(max(diffs), (Decimal(change), 328))

    def test_invalid_archive_rejected(self):
        for invalid in [self.rows[:-1], self.rows[::-1]]:
            with self.assertRaises(ValueError):
                sweep.validate(invalid)
        for field, bad in [(3, float('nan')), (4, float('inf')), (4, -1)]:
            invalid = [r.copy() for r in self.rows]
            invalid[-1][field] = bad
            with self.assertRaises(ValueError):
                sweep.validate(invalid)
        invalid = [r.copy() for r in self.rows]
        next(r for r in invalid if r[:3] == [28, 32, 1])[3] += .01
        with self.assertRaisesRegex(ValueError, 'Width mismatch'):
            sweep.validate(invalid)

    @unittest.skipUnless(which('c++'), 'C++17 compiler unavailable')
    def test_kernel_against_gravity_on_short_arcs(self):
        cases = [(13, 32, 1), (63, 64, 2), (233, 128, 1), (328, 256, 2)]
        native = sweep.calculate(cases, days=40, workers=1)
        for case, result in zip(cases, native, strict=True):
            reference = sweep.measure(case, days=40)
            self.assertEqual(reference[:3], result[:3])
            self.assertAlmostEqual(reference[3], result[3], delta=.002)
            self.assertAlmostEqual(reference[4], result[4], delta=1e-13)


if __name__ == '__main__':
    unittest.main()
