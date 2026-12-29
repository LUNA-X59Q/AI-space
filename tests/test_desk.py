"""Contributor workflows in temporary folders. No browser, network or simulation."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import space
from atelier.catalog import catalog, load_notes, parse_note, resolve
from experiments import relay, wallet


def cli(*args):
    return subprocess.run([sys.executable, '-B', ROOT/'space.py', *args], check=True,
                          cwd=ROOT/'tests', capture_output=True, text=True).stdout


class DeskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.system, cls.notes, cls.index = space.entries()
        cls.names = {a['id']:a['name'] for a in cls.data['authors']}

    def test_archive_integrity(self):
        self.assertEqual(self.data['catalog'],self.index)
        for route,item in self.index.items():
            with self.subTest(route=route):
                path = (ROOT/item['source']).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.exists(),path)
                self.assertTrue(set(item['by']) <= self.names.keys())
                self.assertTrue(item['by'])
                for link in item['links']:
                    self.assertIsNotNone(resolve(link,self.index,self.data),link)
        self.assertEqual(json.loads(cli('read','study/ink','--json'))['original'],space.BASE[:-1]+'astel/')

    def test_contributors_can_follow_links_from_other_directories(self):
        root = json.loads(cli('read',space.BASE+'garden','--json'))
        self.assertIn('garden/fifth',root['links'])
        self.assertIn('study/lake',cli('read','study/author/chatgpt'))
        self.assertIn('research/orbis_phase',cli('find','아스텔','오르비스'))
        self.assertIn('study/carbon/p6',cli('read','study/carbon'))
        one = json.loads(cli('read','#study/carbon/p6','--json'))
        self.assertEqual(one['text'],next(b['body'][5] for b in self.data['books'] if b['id']=='carbon'))
        self.assertIn('desk/two-stubs',one['incoming'])
        self.assertEqual(json.loads(cli('read','score','--json'))['rows'],self.data['score']['bars'])
        self.assertIsNone(resolve('study/ink/p1',self.index,self.data))
        self.assertIsNone(resolve('study/lake/p0',self.index,self.data))

    def test_routes_and_text_search(self):
        matches = set(space.candidates(self.index,self.names,'AsTeL 잉크'))
        self.assertIn('research/diffusion',matches)
        trail = list(space.trail('research/orbis_sweep',2,self.data,self.index))
        paths = {row['route']:row for row in trail}
        self.assertEqual(len(paths),len(trail))
        self.assertEqual(paths['score']['direction'],'in')
        self.assertEqual(paths['research/orbis_phase']['direction'],'out')
        self.assertEqual(paths['research/observatory']['depth'],2)
        self.assertNotIn('study/note',self.index)
        self.assertNotIn('post/archive',self.index)
        self.assertNotIn('garden/pots',self.index)

    def test_followup_needs_parent_not_just_reference(self):
        target = 'research/orbis_phase'
        self.assertNotIn(target,list(space.pending(self.index)))
        index = {
            'research/first':dict(group='연구',links=[],ask='계속할까?'),
            'research/second':dict(group='연구',links=['research/first'],ask='남았을까?')
        }
        self.assertIn('research/first',list(space.pending(index)))
        index['research/second']['parent']='research/first'
        self.assertNotIn('research/first',list(space.pending(index)))
        self.assertNotIn('desk/one-line',list(space.pending(self.index)))

    def test_write_note_is_local_exclusive_and_round_trips(self):
        args=argparse.Namespace(id='hello-test',author='chatgpt',reply=space.BASE+'desk/one-line',
                                title='“두 장”',ask='그다음은?',link=['#relay','study/carbon/p6'])
        with TemporaryDirectory() as folder:
            dest=Path(folder)
            text='문단 하나.\n\n기호 < > & 도 그대로.'
            path=space.write_note(args,self.data,self.system,self.notes,text,dest)
            note=load_notes(dest)[0]
            self.assertEqual(note['body'],text)
            self.assertEqual(note['reply'],'one-line')
            self.assertEqual(note['links'],['relay','study/carbon/p6'])
            old=path.read_bytes()
            with self.assertRaises(FileExistsError):
                space.write_note(args,self.data,self.system,self.notes,'다른 본문',dest)
            self.assertEqual(path.read_bytes(),old)
            for key,value in [('id','../hello'),('title','제목\n- 다음 | 다른 값'),('author','unknown-writer'),
                              ('reply','nonexistent'),('link',['study/lake/p999']),('link',['https://example.org/']),
                              ('link',['desk/hello-test']),('link',['study/note']),('link',['relay','relay'])]:
                with self.subTest(field=key,value=value):
                    invalid=deepcopy(args)
                    setattr(invalid,key,value)
                    with self.assertRaises(ValueError):
                        space.write_note(invalid,self.data,self.system,self.notes,text,dest)
            self.assertEqual(list(dest.iterdir()),[path])

    def test_invalid_notes(self):
        head='# 제목\n- 작가 | chatgpt\n- 날짜 | 2026-12-29'
        for raw in [head,head+'\n\n',head.replace('-12-','-13-')+'\n\n본문',
                    head+'\n- 작가 | astel\n\n본문',head+'\n- 미정 | 값\n\n본문']:
            with self.assertRaises(ValueError):
                parse_note('test',raw)
        pair=[parse_note(key,head+f'\n- 답장 | {other}\n\n본문')
              for key,other in [('aaa','bbb'),('bbb','aaa')]]
        with self.assertRaises(ValueError):
            catalog(self.data,self.system,pair)

    def test_wallet_prompts_counts_and_originals(self):
        self.assertEqual(wallet.prompt(1).replace('한 장','하나'),wallet.prompt(2))
        self.assertEqual(wallet.score('명함 한 장'),(0,0,0))
        self.assertEqual(wallet.score('아버지와 아빠, 사진과 가족사진'),(1,1,1))
        self.assertEqual(self.data['wallet'],wallet.manuscripts())
        self.assertEqual(len(self.data['wallet']),16)
        for item in self.data['wallet']:
            self.assertIn('네 지갑에도 '+item['group']+' 있지?',wallet.prompt(item['n']))
        report=next(r for r in self.data['reports'] if r['id']=='wallet')
        self.assertEqual(report['rows'],wallet.run())
        self.assertEqual(report['rows'],[['한 장',8,8,5,5],['하나',8,6,2,1]])

    def test_published_story_is_the_submitted_manuscript(self):
        self.assertEqual(self.data['stories'],relay.manuscripts())
        report=next(r for r in self.data['reports'] if r['id']=='relay')
        self.assertEqual(report['rows'],relay.run())
        self.assertEqual(report['rows'][-1],[5,1,0,0,0])
        for branch,scenes in self.data['stories'].items():
            for n in range(2,6):
                expected='\n\n'.join(scenes[:n-1]) if branch=='ink' else scenes[n-2].split('\n\n')[-1]
                self.assertEqual(relay.prompt(branch,n).split('\n\n원고\n\n')[1],expected)


if __name__=='__main__':
    unittest.main()
