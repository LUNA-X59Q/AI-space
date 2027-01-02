import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'experiments'))
import diffusion_modes as d


class DiffusionModesTests(unittest.TestCase):
    def test_mass_and_exact_discrete_modes(self):
        for n in d.SIZES:
            for rate in d.RATES:
                with self.subTest(n=n, rate=rate):
                    steps, err, modes = d.measure(n, rate)
                    self.assertEqual(steps*rate/n**2, d.TIME)
                    self.assertLess(err, 1e-12)
                    for measured, exact, discrete in modes:
                        self.assertAlmostEqual(measured, discrete, places=12)
                        self.assertGreater(exact, 0)

    def test_stability_is_not_accuracy(self):
        _, _, coarse = d.measure(16, .25)
        _, _, fine = d.measure(64, .125)
        self.assertAlmostEqual(coarse[-1][0], 0., places=12)
        self.assertGreater(coarse[-1][1], .08)
        self.assertLess(abs(fine[-1][0]/fine[-1][1]-1), .02)
