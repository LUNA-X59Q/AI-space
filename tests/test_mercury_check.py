"""Offline checks for the Horizons comparison. Run from the repository root."""
from copy import deepcopy
from math import acos, degrees, hypot
from pathlib import Path
import sys
import unittest
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'experiments'))
import mercury_check as check


class MercuryCheckTest(unittest.TestCase):
    def test_report_and_parent(self):
        self.assertEqual(check.record['parent'], 'mercury')
        self.assertEqual(check.run(), [
            ['근일점', '2025-03-04 13:40:07', '62.402150', '62.407095', '+17.801'],
            ['원일점', '2025-01-19 14:01:48', '27.692365', '27.690264', '-7.565'],
        ])
        for parent, row in zip(check.mercury.run(), check.run(), strict=True):
            self.assertEqual(parent[:2], [row[0], round(float(row[2]), 2)])

    def test_angle_uses_all_three_coordinates(self):
        self.assertAlmostEqual(check.angle((1, 0, 1), (1, 0, -1)), 90)
        self.assertAlmostEqual(check.angle((1, 0, 0), (-1, 0, 0)), 180)
        self.assertAlmostEqual(check.angle((1, 0, 0), (2, 0, 0)), 0)
        # Independently use the cosine rule on the source endpoint positions.
        rows = check.DATA['arcs']
        for i, report in zip((17, 0), check.run(), strict=True):
            a, b = rows[i+1][1:4], rows[i+15][1:4]
            dot = sum(x*y for x, y in zip(a, b))
            angle = degrees(acos(dot / (hypot(*a) * hypot(*b))))
            self.assertEqual(f'{angle:.6f}', report[3])

    def test_daily_samples(self):
        for arc, row in zip(check.record['arcs'], check.run(), strict=True):
            self.assertEqual([arc['name'], arc['center']], row[:2])
            days, model, jpl, radius = zip(*arc['samples'])
            self.assertEqual(days, tuple(range(-5, 6)))
            for angles, expected in zip((model, jpl), row[2:4], strict=True):
                self.assertEqual(angles[0], 0)
                self.assertTrue(all(a < b for a, b in zip(angles, angles[1:])))
                self.assertEqual(f'{angles[-1]:.6f}', expected)
            extreme = min if arc['name'] == '근일점' else max
            self.assertEqual(radius[5], extreme(radius))
            self.assertEqual(f'{(jpl[-1]-model[-1])*3600:+.3f}', row[4])

    def test_timing_controls(self):
        self.assertEqual([round(c['shift_arcsec'], 3) for c in check.CONTROLS],
                         [-76.870, 10.431])
        self.assertTrue(all(c['second_arcsec'] < 1e-6 for c in check.CONTROLS))

    def test_public_query_parameters(self):
        urls = list(check.query_urls(check.DATA))
        self.assertEqual(len(urls), 3)
        for url, group in zip(urls, ('scan', 'probe', 'arcs'), strict=True):
            parts = urlsplit(url)
            self.assertEqual((parts.scheme, parts.netloc), ('https', 'ssd.jpl.nasa.gov'))
            query = parse_qs(parts.query)
            self.assertEqual(query['COMMAND'], ["'199'"])
            self.assertEqual(query['CENTER'], ["'500@10'"])
            self.assertEqual(query['TIME_TYPE'], ["'TDB'"])
            if group == 'scan':
                self.assertEqual(query['STEP_SIZE'], ["'1 d'"])
            else:
                self.assertEqual(query['TLIST'][0].split(','),
                                 [f"'{r[0]}'" for r in check.DATA[group]])

    def test_bad_inputs_fail_before_publication(self):
        for key, value in [('TIME_TYPE', 'UTC'), ('CENTER', '500@399'),
                           ('REF_PLANE', 'FRAME'), ('VEC_CORR', 'LT'), ('OUT_UNITS', 'KM-S')]:
            with self.subTest(parameter=key), self.assertRaises(ValueError):
                data = deepcopy(check.DATA)
                data['parameters'][key] = value
                check.measure(data)
        for group in ('scan', 'probe', 'arcs'):
            with self.subTest(group=group), self.assertRaises(ValueError):
                data = deepcopy(check.DATA)
                data[group].pop()
                check.measure(data)
        data = deepcopy(check.DATA)
        data['arcs'][7][1:] = data['arcs'][9][1:]
        with self.assertRaisesRegex(ValueError, 'Unbracketed'):
            check.measure(data)


if __name__ == '__main__':
    unittest.main()
