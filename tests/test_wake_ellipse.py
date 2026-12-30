"""Independent controls for record 18; longer convergence: wake_ellipse.py --check."""
from math import cos, hypot, sin
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import wake, wake_ellipse as ellipse


class WakeEllipseTest(unittest.TestCase):
    def test_circle_control(self):
        for speed in wake.SPEEDS:
            for a,b in zip(wake.modes(speed), ellipse.modes(speed,1,1,128,7)):
                for x,y in zip(a,b):
                    self.assertAlmostEqual(x,y,places=12)

    def test_dispersion_and_independent_polar(self):
        for speed in wake.SPEEDS:
            for _,sx,sy in ellipse.SHAPES:
                modes=ellipse.modes(speed,sx,sy)
                for kx,ky,_ in modes:
                    self.assertAlmostEqual((speed*kx)**2,wake.G*hypot(kx,ky),places=11)
                for x,y in ((40,5.5),(80,24.5)):
                    value=sum(w*sin(kx*x)*cos(ky*y) for kx,ky,w in modes)
                    self.assertAlmostEqual(value,ellipse.polar_height(speed,sx,sy,x,y),delta=1e-10)

    def test_fixed_width_is_distinct_from_fixed_area(self):
        angles=[ellipse.measure(7,sx,sy,128,80,10,7).angle
                for _,sx,sy in ellipse.SHAPES]
        self.assertAlmostEqual(angles[0],14.46,places=2)
        self.assertAlmostEqual(angles[1],14.68,places=2)
        self.assertAlmostEqual(angles[2],10.35,places=2)


if __name__ == '__main__':
    unittest.main()
