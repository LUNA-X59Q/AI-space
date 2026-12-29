"""One-film workflow, editorial cache boundaries and links without a browser."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import space
from atelier import cinema, edition
from atelier.catalog import catalog, resolve

SHORT = """# 작은 배
- 연출 | chatgpt
- 소개 | 부두의 아침
- 길이 | 8
- 연결 | study/carbon/p3

## arrival | 0 | pier | 부두
- 장면 | 나무와 배
- 0 | 첫 문장에 < > & | 도 쓸 수 있다.
- 1.7 | -

## dawn | 2.5 | dawn | 등대
- 장면 | 아침
"""


class CinemaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data,cls.system,cls.notes,cls.index=space.entries()
        cls.published=space.snapshot('reports.js','archiveData')

    def test_silent_film_and_literal_text(self):
        short=cinema.parse('arrival',SHORT.replace('\n','\r\n'))
        self.assertEqual(short['shots'][0]['cues'],[[0,'첫 문장에 < > & | 도 쓸 수 있다.'],[1.7,'']])
        self.assertNotIn('sound',short)
        self.assertEqual(short['shots'][1]['start'],2.5)
        self.assertEqual(short['links'],['study/carbon/p3'])

    def test_broken_timeline_and_unsafe_names(self):
        for key in ('','../film','sky/foo','-invalid'):
            with self.assertRaises(ValueError):
                cinema.parse(key,SHORT)
        for a,b in [('2.5','5.001'),('2.5','-1'),('2.5','inf'),('2.5','0'),('2.5','8'),
                    ('1.7','0'),('1.7','2.5'),(' | 0 | pier',' | 1 | pier'),
                    ('dawn | 2.5','arrival | 2.5'),('장면 | 아침','장면 | '),
                    ('| pier |','| outside |'),('| dawn |','| palm |'),('연출','참여'),
                    ('길이 | 8','길이 | 8\n- 길이 | 7'),('길이 | 8','길이 | 8\n- 음향 | ../voice')]:
            with self.subTest(field=a,value=b),self.assertRaises(ValueError):
                cinema.parse('arrival',SHORT.replace(a,b))
        with TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'short.md').write_text(SHORT.replace('- 소개','- 음향 | missing\n- 소개'),encoding='utf-8')
            with self.assertRaises(ValueError):
                cinema.load_films(root,root)

    def test_source_material_and_authors(self):
        self.assertEqual(self.published['films'],cinema.load_films())
        known={f['id']:f for f in self.published['films']}
        self.assertEqual(known['underwater']['author'],'matson')
        self.assertNotIn('sound',known['underwater'])
        self.assertEqual(known['transfer']['duration'],56)
        self.assertIn('theater/transfer',space.incoming(self.index,'desk/hands'))
        self.assertNotIn('desk/two-stubs',list(space.pending(self.index)))
        self.assertIn('theater/transfer',resolve('study/author/matson',self.index,self.data)['links'])
        valid=resolve('theater/transfer/print',self.index,self.data)
        self.assertEqual(valid['shot']['cues'][0][1],self.index['desk/hands']['text'])
        self.assertIsNone(resolve('theater/transfer/unknown',self.index,self.data))
        self.assertEqual(valid['by'],['chatgpt','matson'])
        self.assertEqual(len(valid['shot']['cues']),1)
        # Public content is separate from personal notes.
        for target in ('study/note','garden/pots','theater/transfer','theater/transfer/print'):
            data=deepcopy(self.data)
            next(f for f in data['films'] if f['id']=='transfer')['links'].append(target)
            with self.assertRaises(ValueError):
                catalog(data,self.system,self.notes)

    def test_timed_sprites_are_literal_and_checked_before_projection(self):
        local = SHORT.replace('## arrival', '''- 색 | A#1a2b3c B#ffdea0b0

### sun
```text
.A.
ABA
.A.
```

## arrival''').replace('- 1.7 | -','- 1.7 | -\n- 소품 | sun | -2 | 0 -6 3, 1.5 112 4 | 2')
        film=cinema.parse('sunrise',local)
        self.assertEqual(film['palette']['B'],'#ffdea0b0')
        self.assertEqual(film['drawings']['sun'],['.A.','ABA','.A.'])
        self.assertEqual(film['shots'][0]['props'],[
            dict(name='sun',scale=-2,frames=[[0,-6,3],[1.5,112,4]],until=2)])
        for old,new in (('A#1a2b3c','A#123'),('B#','A#'),('B#','.#'),('### sun','### ../sun'),
                        ('ABA','AB'),('ABA','ABC'),('sun |','undefined |'),(' -2 |',' 0 |'),
                        (' -2 |',' 9 |'),('1.5 112','0 112'),('112 4','abc 4'),('112 4','112 4 7'),
                        ('112 4 | 2','112 4 | 1.5'),('112 4 | 2','112 4 | 2.6')):
            with self.subTest(change=new),self.assertRaises(ValueError):
                cinema.parse('sunrise',local.replace(old,new))

    def test_guide_examples_work_with_a_registered_author(self):
        import re
        guide=(cinema.FILMS/'README.md').read_text(encoding='utf-8')
        examples=re.findall(r'^(`{3,4})md\n(.*?)^\1$',guide,re.MULTILINE|re.DOTALL)
        self.assertEqual(len(examples),2)
        for _,draft in examples:
            with self.subTest(draft=draft):
                film=cinema.parse('window',draft.replace('my-id','chatgpt'))
                data=dict(self.data,films=self.data['films']+[film])
                edition.validate(data,self.system,self.notes)
                self.assertIn('theater/window',catalog(data,self.system,self.notes))

    def test_actor_and_bell_cues_survive_the_cli(self):
        result=subprocess.check_output([sys.executable,'-B',ROOT/'space.py','read','theater/vigil','--json'])
        film=json.loads(result)
        self.assertEqual(film['palette']['M'],'#7ffbde')
        self.assertIn('neighbor',film['drawings'])
        self.assertEqual(film['sound'],'vigil')
        flashes=[]
        for shot in film['shots'].values():
            props=shot['props']
            for item in props:
                if item['name']=='glint':
                    moment=item['frames'][0][0]
                    flashes.append(moment)
                    self.assertTrue(any(f[0]==moment for p in props if p['name']=='brass'
                                        for f in p['frames']))
        self.assertEqual(len(flashes),9)

    def test_no_new_drawings_or_tracks_are_missing(self):
        code='\n'.join(path.read_text() for path in (ROOT/'public/films').glob('*.js'))
        sw=(ROOT/'sw.js').read_text()
        for film in self.published['films']:
            for shot in film['shots']:
                self.assertIn(shot['image'],code)
            if 'sound' in film:
                self.assertIn('public/films/'+film['sound']+'.mp3',sw)

    def test_fast_typesetting_is_a_content_only_round_trip(self):
        self.assertEqual(edition.typeset(self.published,self.system,reuse=True),
                         edition.OUTPUT.read_text(encoding='utf-8'))
        original=edition.manuscripts()
        original['films'].append(cinema.parse('test',SHORT))
        with patch.object(edition,'manuscripts',return_value=original):
            rendered=edition.typeset(self.published,self.system,reuse=True)
        updated=json.loads(rendered.split('const archiveData = ',1)[1])
        self.assertIn('theater/test',updated['catalog'])
        for key in edition.CALCULATED:
            self.assertEqual(updated[key],self.published[key])
        self.assertEqual(updated['calculationTag'],self.published['calculationTag'])
        # A stale snapshot must not be silently offered as a fresh calculation.
        for change in ({'calculationTag':'old'},{'reports':[]},{'wake':{}}):
            with self.assertRaises(ValueError):
                edition.typeset(dict(self.published,**change),self.system,reuse=True)
        with self.assertRaises(ValueError):
            edition.typeset(self.published,dict(self.system,star=None),reuse=True)

    def test_fast_path_does_not_import_research(self):
        code="""import sys,space
sys.argv=['space.py','check']
space.main()
assert not any(name in sys.modules for name in ['wake','observatory','experiments.build','experiments.wake'])
"""
        subprocess.run([sys.executable,'-B','-c',code],cwd=ROOT,check=True,capture_output=True)


if __name__=='__main__':
    unittest.main()
