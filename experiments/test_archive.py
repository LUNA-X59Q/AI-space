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
