"""Check the archived survey and an independent scalar evaluation."""
import json
from math import sqrt
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments import wake_consensus as survey, wake_taper as taper

class ConsensusTest(unittest.TestCase):
    def test_archive_rows(self):
        rows=survey.run()
        self.assertEqual([r[3] for r in rows],['5:4','2:7','9:0','0:9','6:3','1:8'])
        self.assertEqual([len(r[2]) for r in rows],[9]*6)
        self.assertEqual([r[4]<11.5 for r in rows],[True,False,True,False,True,False])

    def test_pooled_scalar(self):
        rows=survey.validate(json.loads(survey.ARCHIVE.read_text(encoding='utf-8')))
        row=rows[0]
        angle,target=row['coarse'][-1][0]
        p=[taper.profile(20,256,80,center,False)(angle) for center in survey.CENTERS]
        self.assertAlmostEqual(sqrt(sum(x*x for x in p)/len(p)),target,places=10)

    def test_published_table(self):
        import space
        data=space.snapshot('reports.js','archiveData')
        row=next(r for r in data['reports'] if r['id']=='wake_consensus')
        self.assertEqual(row['rows'],survey.run())
        self.assertEqual(row['parent'],'wake_taper')
