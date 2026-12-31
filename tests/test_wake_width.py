"""Fixed window centre, variable width: two rank reversals and an analytic check."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments import wake_width as width

class WakeWidthTest(unittest.TestCase):
    def test_rank_switch_without_moving_centre(self):
        self.assertGreater(width.ranked(10)[0][0],12)
        self.assertLess(width.ranked(15)[0][0],11)
        self.assertGreater(width.ranked(25)[0][0],12)

    def test_axial_average(self):
        value=width.profile(20,256,320)
        for angle in (9.58,14.46,19.47):
            self.assertAlmostEqual(value(angle),width.exact_axial(20,angle),places=6)
