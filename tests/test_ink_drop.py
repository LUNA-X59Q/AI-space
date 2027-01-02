import sys
import unittest
from pathlib import Path
from math import fsum

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments'))
import ink_drop as d


class InkDropTests(unittest.TestCase):
    def test_mass_parity_and_temporal_reference(self):
        res = d.comparison()
        for _,_,_,_,s in res:
            self.assertAlmostEqual(s[0],1.,places=12)
        self.assertAlmostEqual(res[0][-1][1],.010109,places=6)
        self.assertLess(res[1][-1][2],1e-15)
        self.assertAlmostEqual(res[2][-1][2],.5,places=12)
        self.assertGreater(res[1][-1][-1],1.)
        self.assertLess(res[2][-1][-1],.01)

    def test_cn_damping_not_a_positivity_theorem(self):
        res = d.comparison()
        self.assertLess(res[3][-1][1],-.8)
        self.assertLess(res[5][-1][-1],res[4][-1][-1]/4)
        self.assertGreater(res[6][-1][3],.001)
        self.assertEqual(res[5][-1][3],0.)

    def test_cn_one_interval_residual(self):
        n=d.N
        a=[0.]*(n*n)
        a[d.CENTER*(n+1)]=1.
        u=d.field('cn',1)
        def lap(v,i):
            x,y=i%n,i//n
            return (v[y*n+max(0,x-1)]+v[y*n+min(n-1,x+1)]
                    +v[max(0,y-1)*n+x]+v[min(n-1,y+1)*n+x]-4*v[i])
        # Verify the original stencil equation, independently of the cosine factors.
        residual=[u[i]-a[i]-d.TIME*n*n/2*(lap(u,i)+lap(a,i)) for i in range(n*n)]
        self.assertLess(max(map(abs,residual)),1e-12)

    def test_plate_preserves_sign_and_center(self):
        for plate in d.plates():
            self.assertEqual(len(plate['values']),plate['size']**2)
            self.assertAlmostEqual(plate['values'][len(plate['values'])//2],plate['center'],places=6)
        self.assertLess(min(d.plates()[2]['values']),-.8)
