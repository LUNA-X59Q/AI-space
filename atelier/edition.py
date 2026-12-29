"""Typeset public writing and reuse the last full calculation without importing experiments."""
from hashlib import sha256
import json
import re

from .catalog import ROOT, catalog, load_notes, paragraph_routes
from .cinema import load_films

OUTPUT = ROOT/'public/reports.js'
CALCULATED = ('reports', 'stories', 'wallet', 'curves', 'afterglow', 'yeoul', 'score', 'wake')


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


def validate(data, system, notes):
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
    routes.update('desk/'+note['id'] for note in notes)
    routes.add('theater')
    for film in data['films']:
        route = 'theater/'+film['id']
        routes.add(route)
        routes.update(route+'/'+s['id'] for s in film['shots'])
    routes.update(paragraph_routes(data['books']))
    routes.update('study/author/'+key for key in authors)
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


def manuscripts():
    data = {key: json.loads((ROOT/'content'/(key+'.json')).read_text(encoding='utf-8'))
            for key in ('authors', 'books', 'letters', 'log')}
    return dict(data, flowers=garden(), ideas=ideas(), films=load_films())


def calculation_tag(values, system, root=ROOT):
    """Change detector for this project's scripts, raw data and published numerical tables."""
    files = []
    for folder in ('experiments','universe','atelier/music','atelier/wallet','atelier/relay'):
        for path in sorted((root/folder).rglob('*')):
            if path.is_file() and path.suffix in {'.py','.cpp','.json','.txt','.md'}:
                if path.suffix=='.md' and path.name!='PROTOCOL.md':
                    continue
                files.append((path.relative_to(root).as_posix(),path.read_text(encoding='utf-8')))
    blob = json.dumps([files,values,system],ensure_ascii=False,sort_keys=True,allow_nan=False)
    return sha256(blob.encode('utf-8')).hexdigest()


def typeset(values, system, *, reuse=False):
    require(all(k in values for k in CALCULATED),
            '새로운 계산이 필요합니다. python3 -B experiments/build.py 로 계산해 주세요.')
    calculated = {k: values[k] for k in CALCULATED}
    tag = calculation_tag(calculated,system)
    if reuse:
        require(values.get('calculationTag')==tag,
                '계산 입력이나 결과가 바뀌었습니다. 변경 사항을 읽고 python3 -B experiments/build.py 로 다시 계산하세요.')
    data = dict(manuscripts(), **calculated, calculationTag=tag)
    notes = load_notes()
    validate(data, system, notes)
    data['catalog'] = catalog(data, system, notes)
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    return '// Generated by experiments/build.py\nconst archiveData = ' + payload + '\n'
