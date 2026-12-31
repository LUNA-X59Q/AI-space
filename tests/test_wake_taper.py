"""Observation-window weight, independent integration, and a rank reversal."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments import wake_taper as taper

class WakeTaperTest(unittest.TestCase):
    def test_weight_normalization_and_second_moment(self):
        us=[(i+.5)/10000-.5 for i in range(10000)]
        self.assertAlmostEqual(sum(taper.weight(u) for u in us)/len(us),1.,places=12)
        self.assertAlmostEqual(sum(taper.weight(u)*u*u for u in us)/len(us),taper.MATCH**2/12,places=9)

    def test_exact_axial(self):
        for tapered in (False,True):
            value=taper.profile(20,128,320,tapered=tapered)
            for angle in (9.58,13.06,19.47):
                self.assertAlmostEqual(value(angle),taper.exact_axial(20,angle,128,tapered=tapered),places=6)

    def test_rank_reversal_against_equal_second_moment(self):
        self.assertGreater(taper.ranked(20)[0][0],12)
        self.assertLess(taper.ranked(20*taper.MATCH,False)[0][0],11)
        self.assertLess(taper.ranked(40)[0][0],11)
        self.assertGreater(taper.ranked(40*taper.MATCH,False)[0][0],12)
