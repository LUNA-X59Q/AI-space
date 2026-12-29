"""Check the unrounded daily positions and the published two-placement trial."""
from math import hypot
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import space
from experiments import yeoul


class YeoulTest(unittest.TestCase):
    def test_daily_observer_cannot_change_the_integration(self):
        _,system,_=yeoul.systems()
        captured={}
        result=yeoul.integrate(system,days=3,dt=1/32,on_day=captured.__setitem__)
        self.assertEqual(result,yeoul.integrate(system,days=3,dt=1/32))
        self.assertEqual(list(captured),[0,1,2,3])
        self.assertAlmostEqual(hypot(*captured[0]['yeoul']),.96,places=14)
        self.assertNotEqual(captured[2],captured[3])
        for day,thumbnail in enumerate(result['samples']):
            self.assertEqual([[round(v,6) for v in xy] for xy in captured[day].values()],thumbnail)
        # Day 3 is the first sample that a fourth day would add to the thumbnail.
        day3=yeoul.integrate(system,days=4,dt=1/32)['samples'][-1]
        self.assertEqual([[round(v,6) for v in xy] for xy in captured[3].values()],day3)

    def test_control_and_published_positions(self):
        data=space.snapshot('reports.js','archiveData')
        control,same,opposite=yeoul.systems()
        self.assertNotIn('yeoul',[w['id'] for w in control['planets']])
        self.assertEqual([w for w in same['planets'] if w['id']!='yeoul'],control['planets'])
        self.assertEqual([w for w in opposite['planets'] if w['id']!='yeoul'],control['planets'])
        daily=data['yeoul']
        self.assertEqual(len(daily),366)
        self.assertEqual(daily[0],[[0,145,145],[0,145,325]])
        self.assertEqual(daily[-1],[[-1322.90,46.638,131.337],[-985.89,46.633,311.343]])
        self.assertTrue(all(0<=angle<360 for day in daily for row in day for angle in row[1:]))
        # The report's range changes are positive even though both end days are closer.
        report=next(r for r in data['reports'] if r['id']=='yeoul')
        self.assertEqual(report['rows'][-1][4:],[644.839,1166.092])
        for i,row in enumerate(report['rows']):
            dt,base,a,b,delta_a,delta_b=row
            self.assertEqual(dt,1440/yeoul.STEPS[i])
            self.assertEqual([round(a-base,3),round(b-base,3)],[delta_a,delta_b])


if __name__=='__main__':
    unittest.main()
