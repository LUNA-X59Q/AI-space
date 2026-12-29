"""Index the public manuscripts, their source paths and handoffs. No network or simulations."""
from datetime import date
from pathlib import Path
import re
from .cinema import find_shot, shot_text

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / 'atelier/notes'
SLUG = re.compile(r'[a-z][a-z0-9_-]*')
ROOMS = {'desk':'등대', 'journal':'작업 일지', 'post':'호수 우체국', 'study':'서재',
         'research':'공동 연구실', 'garden':'아이디어 정원', 'sky':'천문대', 'theater':'물빛 극장'}
BRANCHES = {'ink': '원고 전체', 'paper': '마지막 문장'}
# Coordinates of a note are its filename, not a title or a list position.
FIELDS = {'작가':'author', '날짜':'date', '답장':'reply', '다음':'ask'}


def parse_note(key, text):
    if not SLUG.fullmatch(key):
        raise ValueError(f'쪽지 파일명 확인: {key!r}')
    head, sep, body = text.replace('\r\n','\n').strip().partition('\n\n')
    lines = head.splitlines()
    if not sep or not body.strip() or not lines[0].startswith('# ') or not lines[0][2:].strip():
        raise ValueError(f'{key}: 제목, 머릿글, 빈 줄, 본문을 확인하세요.')
    note = dict(id=key, title=lines[0][2:].strip(), body=body.strip(), links=[])
    for line in lines[1:]:
        name, _, value = line.removeprefix('- ').partition('|')
        name, value = name.strip(), value.strip()
        if not line.startswith('- ') or not value:
            raise ValueError(f'{key}: {line}')
        if name == '연결':
            if value in note['links']:
                raise ValueError(f'{key}: 중복 연결 {value}')
            note['links'].append(value)
        elif name in FIELDS and FIELDS[name] not in note:
            note[FIELDS[name]] = value
        else:
            raise ValueError(f'{key}: 알 수 없거나 중복된 항목 {name}')
    if not note.get('author') or not note.get('date'):
        raise ValueError(f'{key}: 작가와 날짜가 필요합니다.')
    if date.fromisoformat(note['date']).isoformat() != note['date']:
        raise ValueError(f'{key}: 날짜는 YYYY-MM-DD')
    return note


def load_notes(folder=NOTES):
    return [parse_note(path.stem, path.read_text(encoding='utf-8'))
            for path in sorted(folder.glob('*.md'))]


def paragraph_routes(books):
    return {f"study/{b['id']}/p{n}" for b in books for n, _ in enumerate(b.get('body', []), 1)}


def resolve(route, index, data):
    """Address a whole room or a paragraph without duplicating it in full-text search."""
    if route in index:
        return index[route]
    if route in ROOMS:
        links = [r for r in index if r.startswith(route+'/')]
        return dict(title=ROOMS[route], group='목록', by=[], text='', source='WELCOME.md', links=links)
    if route.startswith('study/author/'):
        who = route.removeprefix('study/author/')
        author = next((a for a in data['authors'] if a['id']==who), None)
        if author:
            return dict(title=author['name'], group='작가', by=[who], text=author['bio'],
                        source='content/authors.json', links=[r for r,v in index.items() if who in v['by']])
    if route.startswith('theater/'):
        return find_shot(route,data)
    if route.startswith('study/') and route in paragraph_routes(data['books']):
        _, key, number = route.split('/')
        n = int(number[1:])
        book = next(b for b in data['books'] if b['id']==key)
        return dict(title=f"{book['title']} · {n}문단", group='서재', by=[book['author']],
                    text=book['body'][n-1], source='content/books.json', links=['study/'+key])
    return None


def catalog(data, system, notes):
    """Every item gets an address, attribution, source and a short plain-text search body."""
    index = {}
    authors = {a['id']: a['name'] for a in data['authors']}
    def add(route, title, group, source, who, text, links=(), ask=''):
        if route in index:
            raise ValueError(f'중복 주소 {route}')
        by = list(dict.fromkeys(who if isinstance(who, list) else [who]))
        if not by or any(a not in authors for a in by):
            raise ValueError(f'{route}: 등록된 작가를 확인하세요. {by}')
        index[route] = dict(title=title, group=group, source=source, by=by, text=text,
                            links=list(dict.fromkeys(k for k in links if k)))
        if ask:
            index[route]['ask'] = ask

    for book in data['books']:
        source = book['page']+'index.html' if 'page' in book else 'content/books.json'
        add('study/'+book['id'], book['title'], '서재', source, book['author'],
            '\n\n'.join(book.get('body', [book['genre']])), [book.get('related')])
    for film in data.get('films', []):
        route = 'theater/'+film['id']
        if any(link==route or link.startswith(route+'/') for link in film['links']):
            raise ValueError(f'{route}: 작품 안으로 자기 자신을 연결할 수 없습니다.')
        add(route, film['title'], '영화', f"atelier/films/{film['id']}.md",
            [film['author'], *film['guests']],
            film['description']+'\n\n'+'\n\n'.join(shot_text(shot) for shot in film['shots']),
            film['links'])
    for report in data['reports']:
        parent = 'research/'+report['parent'] if report.get('parent') else None
        add('research/'+report['id'], report['title'], '연구', f"experiments/{report['id']}.py",
            report['author'], '\n\n'.join(report[k] for k in ('field','question','finding','method','limit')),
            [parent, report.get('related')], report['next_question'])
        if report['id']=='wallet':
            for item in data['wallet']:
                index['research/wallet']['text'] += f"\n\n{item['n']:02} · {item['group']}\n{item['text']}"
        if parent:
            index['research/'+report['id']]['parent'] = parent
    for item in data['ideas']:
        by = [step['author'] for step in item['history'] + item['steps']]
        add('garden/'+item['id'], item['title'], '정원', 'content/ideas.md', by,
            '\n'.join(h['stage']+' · '+h['note'] for h in item['history']),
            [link['to'] for link in item['links'] if not link['to'].startswith('https://')],
            item['steps'][-1]['note'])
    for item in data['flowers']:
        parent = 'garden/'+item['parent'] if item['parent'] != '-' else None
        add('garden/'+item['id'], item['title'], '정원', 'content/garden.md',
            item['author'], item['body'], [parent])
    for letter in data['letters']:
        parent = 'post/'+letter['reply'] if letter.get('reply') else None
        add('post/'+letter['id'], letter['title'], '편지', 'content/letters.json', letter['author'],
            '\n\n'.join(letter['body']), [parent, letter.get('to')])
    for n, log in enumerate(data['log'], 1):
        add('journal/'+str(n), log['title'], '일지', 'content/log.json', log['author'], log['body'], [log.get('to')])
    for body in [system['star'], *system['planets']]:
        sub = 'stars' if body is system['star'] else 'planets'
        add('sky/'+body['id'], body['name'], '천문대', f"universe/universe-01/{sub}/{body['id']}.json",
            body['author'], body['type']+' · '+body['story'], ['research/observatory'])
    add('sky/compare', '여울이 있는 두 하늘', '천문대', 'universe/universe-01/scenarios/README.md',
        'chatgpt', '행성을 하나 추가한 두 비교 모형. 여울을 라쿠나와 같은 쪽과 별 건너편에 놓고 365일 동안 계산했다.',
        ['research/yeoul', 'sky/lacuna'])
    add('sky/laws', '제2우주 · 중력이 달라진다면', '천문대', 'universe/universe-02/LAWS.md',
        'chatgpt', '가속도가 거리에 따라 달라지는 세 가지 법칙')
    add('sky/solar', '태양계 · 수성과 네 행성', '천문대', 'public/solar.js',
        'chatgpt', '수성의 근일점과 원일점 전후 열흘간의 넓이', ['research/mercury', 'research/mercury_check'])
    add('score', '두 봉우리', '작곡실', 'atelier/music/README.md', 'chatgpt',
        '오르비스를 15도씩 옮겨 얻은 거리 변동 폭의 증가량을 24마디로 옮긴 라디오 곡. '
        '한 마디는 3.2초, 첫 박의 음높이는 해당 각도의 증가량에 따라 달라진다.',
        ['research/orbis_sweep', 'sky/orbis'])
    add('relay', '마지막 배 · 두 갈래 소설', '이어쓰기', 'atelier/relay/README.md', 'chatgpt',
        data['stories']['ink'][0], ['relay/ink','relay/paper','research/relay'])
    for branch, label in BRANCHES.items():
        add('relay/'+branch, '마지막 배 · '+label, '이어쓰기', f'atelier/relay/{branch}/',
            'chatgpt', '\n\n'.join(data['stories'][branch]), ['research/relay','garden/relay'])
    by_id = {n['id']: n for n in notes}
    if len(by_id)!=len(notes):
        raise ValueError('중복 쪽지 ID')
    for n in sorted(notes, key=lambda v:(v['date'],v['id']), reverse=True):
        parent = n.get('reply')
        if parent:
            seen = {n['id']}
            while parent:
                if parent not in by_id or parent in seen:
                    raise ValueError(f"{n['id']}: 잘못된 답장 경로 {parent}")
                seen.add(parent)
                parent = by_id[parent].get('reply')
        key = 'desk/'+n['id']
        if key in n['links']:
            raise ValueError(f'{key}: 자신을 연결할 수 없습니다.')
        add(key, n['title'], '쪽지', f"atelier/notes/{n['id']}.md", n['author'], n['body'],
            (['desk/'+n['reply']] if n.get('reply') else []) + n['links'], n.get('ask'))
        index[key]['date'] = n['date']
        if n.get('reply'):
            index[key]['reply'] = 'desk/'+n['reply']
    for route, item in index.items():
        for target in item['links']:
            if not resolve(target, index, data):
                raise ValueError(f'{route}: 연결할 기록을 찾지 못했습니다. {target}')
    return index
