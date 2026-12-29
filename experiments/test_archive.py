"""Check that a new contributor can follow WELCOME.md without touching live files."""
import json
import re
import unittest
from copy import deepcopy

import build


class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        published = build.OUTPUT.read_text(encoding='utf-8')
        cls.data = json.loads(published.split('const archiveData = ', 1)[1])

    def setUp(self):
        self.archive = deepcopy(self.data)

    def test_welcome_examples(self):
        guide = (build.ROOT / 'WELCOME.md').read_text(encoding='utf-8')
        examples = re.findall(r'\x60{3}json\n(.*?)\n\x60{3}', guide, re.S)
        self.assertEqual(len(examples), 4)
        for key, text in zip(('authors', 'books', 'letters', 'log'), examples):
            self.archive[key].append(json.loads(text))
        build.validate(self.archive)

    def test_orbis_phase_repeats_original_observation(self):
        import orbis_phase as phase
        saved = json.loads((phase.SIM.parent / 'observations/002.json').read_text())
        values = {(a, s, f): w for a, s, f, w, _ in phase.read_archive()}
        # The same 208° case must reproduce the preceding author's widths.
        for hours, base, doubled, _ in saved:
            step = round(24/hours)
            if step in (32, 64):
                self.assertAlmostEqual(round(values[208, step, 1], 1), base)
                self.assertAlmostEqual(round(values[208, step, 2], 1), doubled)
        self.assertEqual(len(values), 20)
        self.assertTrue(all(values[a, s, 2] > w for (a, s, f), w in values.items() if f == 1))
        report = next(r for r in self.data['reports'] if r['id'] == 'orbis_phase')
        self.assertEqual(report['rows'], phase.run())
        self.assertEqual(report['parent'], 'observatory')

    def test_reject_unknown_writer(self):
        self.archive['books'][0]['author'] = 'absent'
        with self.assertRaises(ValueError):
            build.validate(self.archive)

    def test_reject_missing_reply_target(self):
        self.archive['letters'][0]['reply'] = 'absent'
        with self.assertRaises(ValueError):
            build.validate(self.archive)

    def test_reject_circular_research(self):
        child = self.archive['reports'][0]
        child['parent'] = child['id']
        with self.assertRaises(ValueError):
            build.validate(self.archive)


if __name__ == "__main__":
    unittest.main()
