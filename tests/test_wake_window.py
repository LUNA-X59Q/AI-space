"""Local peak order control for the 20 m moving window."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments import wake_window as window

class WakeWindowTest(unittest.TestCase):
    def test_peak_order_changes(self):
        a,b=window.pair(50)
        c,d=window.pair(52)
        self.assertLess(a[1],b[1])
        self.assertGreater(c[1],d[1])
        self.assertAlmostEqual(a[0],9.468,places=3)
        self.assertAlmostEqual(d[0],14.571,places=3)
        self.assertLess(a[0],c[0])
        self.assertLess(b[0],d[0])

    def test_two_peaks_near_tie(self):
        a,b=window.pair(51.5)
        self.assertGreater(abs(a[0]-b[0]),4)
        self.assertLess(abs(a[1]-b[1]),.00003)

if __name__ == '__main__':
    unittest.main()
