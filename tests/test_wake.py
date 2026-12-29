"""Check the radiated waves with a second quadrature and inspect the image bytes."""
from base64 import b64decode
from math import atan, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import wake


def polar_height(speed, x, y):
    # Integrate directly in theta up to pi/2, independently of the q cutoff.
    step = pi / (2 * 1024)
    height = 0.0
    for i in range(1024):
        theta = (i + 0.5)*step
        k = wake.G / (speed*cos(theta))**2
        a = (wake.SIGMA*k)**2
        height -= a * exp(-a/2) * sin(k*cos(theta)*x) * cos(k*sin(theta)*y)
    return step * height


class WakeTest(unittest.TestCase):
    def test_dispersion_and_kelvin_envelope(self):
        q = 1/sqrt(2)
        self.assertAlmostEqual(degrees(atan(q/(1 + 2*q*q))), wake.KELVIN, places=12)
        for speed in wake.SPEEDS:
            for kx, ky, _ in wake.modes(speed):
                k = hypot(kx, ky)
                self.assertAlmostEqual((speed*kx)**2, wake.G*k, places=11)
                # Deep-water group velocity relative to the moving source.
                cg = sqrt(wake.G/k)/2
                slope = (cg*ky/k) / (speed - cg*kx/k)
                self.assertLessEqual(degrees(atan(slope)), wake.KELVIN)

    def test_grid_and_directional_measurement_in_polar_coordinates(self):
        for speed in wake.SPEEDS:
            grid = list(wake.half_grid(wake.modes(speed)))
            for x, y in [(1, 0), (40, 5.5), (41, 14.5), (80, 24.5), (96, 36)]:
                h = grid[round(y/wake.STEP)][wake.WIDTH-1-round(x/wake.STEP)]
                self.assertAlmostEqual(h, polar_height(speed, x, y), delta=1e-10)

            profile = wake.measure(speed)
            # At 30 degrees part of the ray is outside the displayed rectangle.
            for direction, expected in [(wake.KELVIN, profile.kelvin), (profile.angle, profile.peak),
                                        (30, profile.heights[-1])]:
                slope = tan(radians(direction))
                xs = [48.25 + i*0.5 for i in range(80)]
                rms = sqrt(sum(polar_height(speed, x, x*slope)**2 for x in xs) / len(xs))
                self.assertAlmostEqual(rms, expected, delta=1e-10)

    def test_report_and_symmetric_image_layout(self):
        rows = wake.run()
        self.assertEqual(rows, [[3, 5.76, 18.25, 80.0], [5, 16.01, 16.64, 62.2],
                                [7, 31.38, 14.46, 41.1]])
        data = wake.plates()
        width, height = data['width'], data['height']
        self.assertEqual((width, height, data['step'], data['range']), (193, 145, 0.5, [48, 88]))
        self.assertEqual(len(data['cases']), len(rows))
        for case, row in zip(data['cases'], rows):
            self.assertEqual([case[k] for k in ('speed', 'wavelength', 'angle', 'kelvinPercent')], row)
            profile = case['percent']
            self.assertEqual(len(profile), 301)
            self.assertTrue(all(0 <= v <= 100 for v in profile))
            self.assertAlmostEqual(profile[round(10*case['angle'])], 100, delta=0.1)

            raw = b64decode(case['pixels'], validate=True)
            self.assertEqual(len(raw), width*height)
            image = [raw[i:i+width] for i in range(0, len(raw), width)]
            self.assertEqual(image, image[::-1])
            self.assertTrue(all(line[-1] == 128 for line in image))
            self.assertLess(image[height//2][-3], 128)
            self.assertGreater(max(raw), 128)
            self.assertEqual(max(abs(v-128) for v in raw), 127)


if __name__ == '__main__':
    unittest.main()
