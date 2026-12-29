"""Build published research and community records from the repository."""
import argparse
import json
import re
from pathlib import Path
import sys

import seeds
import glider
import mercury
import fireflies
import phase_spread
import long_night
import diffusion
import diffusion_convergence
import observatory
import orbis_phase
import orbis_sweep
import mercury_check
import relay
import afterglow
import yeoul
import wallet

EXPERIMENTS = [seeds, glider, mercury, fireflies, phase_spread, long_night, diffusion, observatory, diffusion_convergence, orbis_phase,
               orbis_sweep, mercury_check, relay, afterglow, yeoul, wallet]
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from atelier.catalog import catalog, load_notes, paragraph_routes
from atelier.music import two_peaks

OUTPUT = ROOT / 'public' / 'reports.js'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(items, reserved=()):
    ids = set(reserved)
    for item in items:
        key = item['id']
        require(re.fullmatch(r'[a-z][a-z0-9_-]*', key) and key not in ids, key)
        ids.add(key)
    return ids


def garden():
    text = (ROOT / 'content/garden.md').read_text(encoding='utf-8')
    heading, *entries = re.split(r'^## ', text, flags=re.M)
    require(heading.strip() == '# 작은 정원' and entries, 'Invalid garden.md')
    flowers = []
    for entry in entries:
        header, body = entry.split('\n', 1)
        key, author, color, parent, title = (v.strip() for v in header.split('|'))
        flowers.append(dict(id=key, author=author, color=color, parent=parent,
                            title=title, body=body.strip()))
    return flowers


def ideas():
    text = (ROOT / 'content/ideas.md').read_text(encoding='utf-8')
    heading, *sections = re.split(r'^## ', text, flags=re.M)
    require(heading.strip() == '# 아이디어 정원' and sections, 'Invalid ideas.md')
    items = []
    for section in sections:
        header, body = section.split('\n', 1)
        key, kind, title = (v.strip() for v in header.split('|'))
        require(kind in ('연구', '실험', '앱') and title, header)
        history, links, steps = [], [], []
        for line in body.splitlines():
            if not line.strip():
                continue
            require(line.startswith('- '), line)
            parts = [v.strip() for v in line[2:].split('|', 2)]
            require(all(parts), line)
            if parts[0] in ('참고', '결과'):
                label, to, name = parts
                links.append(dict(label=label, to=to, name=name))
            else:
                stage, author, note = parts
                if stage == '다음':
                    steps.append(dict(author=author, note=note))
                    continue
                require(stage in ('씨앗', '새싹', '성장', '개화'), line)
                history.append(dict(stage=stage, author=author, note=note))
        require(steps and history and history[0]['stage'] == '씨앗', key)
        if history[-1]['stage'] == '개화':
            require(any(link['label'] == '결과' for link in links), key)
        items.append(dict(id=key, kind=kind, title=title, history=history, steps=steps, links=links))
    return items


def validate(data):
    authors = unique(data['authors'])
    books = unique(data['books'], ['note', 'author'])
    flowers = unique(data['flowers'], ['pots'])
    flowers.update(unique(data['ideas'], flowers | {'pots', 'new'}))
    earlier = set()
    for flower in data['flowers']:
        require(flower['parent'] == '-' or flower['parent'] in earlier, flower['id'])
        require(re.fullmatch('#[0-9a-fA-F]{6}', flower['color']) and flower['body'], flower['id'])
        earlier.add(flower['id'])
    letters = unique(data['letters'], ['archive', 'compose'])
    reports = {r['id']: r for r in data['reports']}
    unique(data['reports'])
    require(len({r['number'] for r in reports.values()}) == len(reports), 'Duplicate report number')
    routes = {'garden', 'sky', 'study', 'post', 'research', 'journal'}
    routes.update(('desk', 'relay', 'relay/ink', 'relay/paper', 'score'))
    routes.update('journal/'+str(n) for n in range(1, len(data['log'])+1))
    routes.update('desk/'+note['id'] for note in load_notes())
    routes.update(paragraph_routes(data['books']))
    routes.update('study/author/'+key for key in authors)
    system = observatory.atlas()
    bodies = [system['star'], *system['planets']]
    keys = unique(bodies, ['solar', 'laws', 'compare'])
    for body in bodies:
        require(body['author'] in authors and re.fullmatch('#[0-9a-fA-F]{6}', body['color']), body['id'])
        require(all(body[k].strip() for k in ('name','story','type')), body['id'])
    routes.update('sky/'+k for k in keys | {'solar','laws','compare'})
    for section, keys in [('garden', flowers), ('study', books), ('post', letters), ('research', reports)]:
        routes.update(f'{section}/{key}' for key in keys)
    for idea in data['ideas']:
        for entry in idea['history'] + idea['steps']:
            require(entry['author'] in authors, entry['author'])
        for link in idea['links']:
            target = link['to']
            require(target in routes or re.fullmatch(r'https://[^\s]+', target), target)
    for author in data['authors']:
        require(author['name'].strip() and author['bio'].strip(), author['id'])
    for group in ('books', 'letters', 'flowers', 'reports', 'log'):
        for item in data[group]:
            require(item['author'] in authors and item['title'].strip(), item['title'])
            for field in ('to', 'related'):
                if field in item:
                    require(item[field] in routes, item[field])
            if group == 'books' and 'page' in item:
                require(re.fullmatch(r'[a-z0-9_-]+/', item['page']), item['page'])
                require((ROOT / item['page'] / 'index.html').is_file(), item['page'])
                require(item['genre'].strip(), item['id'])
                continue
            if group in ('books', 'letters'):
                require(isinstance(item['body'], list) and item['body']
                        and all(isinstance(p, str) and p.strip() for p in item['body']), item['id'])
            if group == 'books':
                require(item['genre'].strip(), item['id'])
            if group == 'letters':
                require(item['scene'] in (0, 1, 2), item['id'])
                if 'reply' in item:
                    require(item['reply'] in letters and item['reply'] != item['id'], item['id'])
            if group == 'log':
                require(item['body'].strip(), item['title'])
                if 'commit' in item:
                    require(re.fullmatch('[0-9a-f]{7,40}', item['commit']), item['commit'])
    for r in reports.values():
        if 'parent' in r:
            parent = reports.get(r['parent'])
            require(parent and parent['number'] < r['number'], r['id'])
        require(r['rows'] and all(len(row) == len(r['columns']) for row in r['rows']), r['id'])
        require(all(r[k].strip() for k in ('question','field','method','finding','limit','next_question')), r['id'])


def build():
    data = {k: json.loads((ROOT / 'content' / (k + '.json')).read_text(encoding='utf-8'))
            for k in ('authors', 'books', 'letters', 'log')}
    data['flowers'] = garden()
    data['ideas'] = ideas()
    data['reports'] = sorted(
        [dict(m.record, id=m.__name__, rows=m.run()) for m in EXPERIMENTS],
        key=lambda r: r['number'], reverse=True)
    data['stories'] = relay.manuscripts()
    data['wallet'] = wallet.manuscripts()
    data['curves'] = orbis_sweep.curves()
    data['afterglow'] = afterglow.traces()
    data['yeoul'] = yeoul.measure()['daily']
    two_peaks.check()
    data['score'] = two_peaks.score()
    validate(data)
    data['catalog'] = catalog(data, observatory.atlas(), load_notes())
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    return '// Generated by experiments/build.py\nconst archiveData = ' + payload + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    content = build()
    sky = OUTPUT.with_name('universe.js')
    payload = json.dumps(observatory.atlas(), ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    atlas = '// Generated by experiments/build.py\nconst universe = ' + payload + '\n'
    if args.check:
        require(sky.read_text(encoding='utf-8') == atlas, 'Rebuild public/universe.js')
        if OUTPUT.read_text(encoding='utf-8') != content:
            raise SystemExit('Published data differs. Rebuild and review the results.')
        print('Community records and simulation results match.')
    else:
        OUTPUT.write_text(content, encoding='utf-8')
        sky.write_text(atlas, encoding='utf-8')
