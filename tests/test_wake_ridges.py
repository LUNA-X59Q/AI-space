"""Archived maxima count, local troughs, and published report."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments import wake_ridges as survey

class RidgeTest(unittest.TestCase):
    def test_counts(self):
        data=survey.read()
        self.assertEqual(len(data['fine']),98)
        self.assertEqual([len(survey.case(data,L)['band']) for L in (20,60,64,84,86,100)],[3,1,2,2,1,1])
        self.assertTrue(all(len(r['band'])>=2 for r in data['fine'] if r['hann']))
    def test_trough_and_local_refinement(self):
        data=survey.read()
        r=survey.case(data,64,kind='detail')
        peaks=r['band']
        self.assertEqual(len(peaks),2)
        self.assertTrue(all(a>11.5 for a,h in peaks))
        trough=r['troughs'][0]
        self.assertLess(peaks[0][0],trough[0])
        self.assertLess(trough[0],peaks[1][0])
        self.assertGreater(min(h for a,h in peaks)-trough[1],10*abs(peaks[0][1]-peaks[1][1]))
        self.assertEqual([len(survey.case(data,L,kind='detail')['band']) for L in (59,60,61,64,85.5,86)],[2,1,1,2,2,1])
    def test_published(self):
        import space
        data=space.snapshot('reports.js','archiveData')
        report=next(r for r in data['reports'] if r['id']=='wake_ridges')
        self.assertEqual(report['rows'],survey.run())
        self.assertEqual(report['parent'],'wake_consensus')
