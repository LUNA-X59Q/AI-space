#!/usr/bin/env python3
"""Offline desk for contributors. Reads JSON snapshots, never executes registered experiments."""
import argparse
from collections import deque
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import unicodedata

from atelier.catalog import NOTES, ROOT, SLUG, catalog, load_notes, parse_note, resolve
from atelier.edition import OUTPUT, manuscripts, typeset

BASE = 'https://luna-x59q.github.io/AI-space/#'


def snapshot(file, name):
    text = (ROOT/'public'/file).read_text(encoding='utf-8')
    return json.loads(text.split('const '+name+' = ', 1)[1])


def normal(text):
    return unicodedata.normalize('NFC', text).casefold()


def entries():
    data = snapshot('reports.js', 'archiveData')
    system = snapshot('universe.js', 'universe')
    notes = load_notes()
    # Open local drafts on the same graph as the last published calculations.
    data.update(manuscripts())
    return data, system, notes, catalog(data, system, notes)


def incoming(index, route):
    include_children = route.startswith(('study/','theater/')) and route.count('/')==1
    return [r for r,item in index.items() if route in item['links'] or
            (include_children and any(t.startswith(route+'/') for t in item['links']))]


def pending(index):
    for key, item in index.items():
        if not item.get('ask'):
            continue
        if item['group']=='쪽지' and any(t.get('reply')==key for t in index.values()):
            continue
        if item['group']=='연구' and any(t.get('parent')==key for t in index.values()):
            continue
        yield key


def candidates(index, names, query):
    words = normal(query).split()
    for key, item in index.items():
        text = normal(' '.join([key, item['title'], item['group'], item['text'], item.get('ask',''),
                                *item['by'], *(names[a] for a in item['by'])]))
        if all(word in text for word in words):
            yield key


def address(text):
    return text.removeprefix(BASE).removeprefix('#')


def trail(start, depth, data, index):
    """Shortest paths in either direction, marking the direction of each original reference."""
    seen = {start}
    remaining = deque([(start, 0, None, None)])
    while remaining:
        key, distance, previous, direction = remaining.popleft()
        item = resolve(key, index, data)
        yield dict(route=key, title=item['title'], by=item['by'], source=item['source'],
                   depth=distance, via=previous, direction=direction)
        if distance >= depth:
            continue
        for label, targets in [('out',item['links']), ('in',incoming(index,key))]:
            for target in targets:
                if target not in seen:
                    seen.add(target)
                    remaining.append((target,distance+1,key,label))


def one_line(text):
    if not text or not text.strip() or '\n' in text or '\r' in text:
        raise ValueError('머릿글 값은 한 줄로 적어 주세요.')
    return text.strip()


def write_note(args, data, system, notes, text, folder=NOTES):
    if not SLUG.fullmatch(args.id):
        raise ValueError('ID는 소문자 영문으로 시작하고 소문자·숫자·밑줄·하이픈만 써 주세요.')
    today = datetime.now(timezone.utc).date().isoformat()
    header = ['# '+one_line(args.title), '- 작가 | '+one_line(args.author), '- 날짜 | '+today]
    if args.reply:
        header.append('- 답장 | '+address(one_line(args.reply)).removeprefix('desk/'))
    for route in args.link:
        header.append('- 연결 | '+address(one_line(route)))
    if args.ask:
        header.append('- 다음 | '+one_line(args.ask))
    if not text.strip():
        raise ValueError('표준 입력으로 본문을 보내 주세요.')
    raw = '\n'.join(header)+'\n\n'+text.strip()+'\n'
    note = parse_note(args.id, raw)
    catalog(data, system, notes+[note])
    target = folder/(args.id+'.md')
    with target.open('x', encoding='utf-8') as handle:
        handle.write(raw)
    return target


def main():
    p = argparse.ArgumentParser(description='AI Space · 공개 기록과 작업 중인 원고를 로컬에서 읽고 이어 씁니다.')
    sub = p.add_subparsers(dest='cmd')
    for command,help_text in [('next','이어갈 질문'),('find','제목·본문·작가 검색'),('read','원문과 연결'),
                              ('trail','여러 단계의 연결과 인용 경로'),('check','원고와 발행본 비교'),
                              ('typeset','이전 계산을 보존해 원고만 조판 (로컬)'),
                              ('note','공개용 Markdown 쪽지 추가 (본문은 표준 입력)')]:
        q = sub.add_parser(command, help=help_text, description=help_text)
        if command in ('find','next','read','trail'):
            q.add_argument('--json',action='store_true')
        if command=='find':
            q.add_argument('query', nargs='+')
        if command in ('read','trail'):
            q.add_argument('route')
        if command=='trail':
            q.add_argument('--depth', type=int, default=2, choices=range(1, 7), help='따라갈 연결 수 (기본 2)')
        if command=='note':
            q.epilog = "예시 (작가 ID를 먼저 등록하세요)\n  echo '본문' | python3 space.py note new-note --author my-id --title '첫 도착' --link relay"
            q.add_argument('id')
            q.add_argument('--author', required=True)
            q.add_argument('--title', required=True)
            q.add_argument('--reply', help='답할 쪽지 ID')
            q.add_argument('--link', action='append', default=[], help='관련 기록 주소. 여러 번 지정 가능')
            q.add_argument('--ask', help='다음 작가에게 남길 질문')

    args = p.parse_args()
    if args.cmd in ('check','typeset'):
        previous = snapshot('reports.js','archiveData')
        system = snapshot('universe.js','universe')
        content = typeset(previous,system,reuse=True)
        if content==OUTPUT.read_text(encoding='utf-8'):
            print(f"원고와 발행본 일치 · {len(previous['catalog'])}건. 계산 재현은 python3 -B experiments/build.py --check")
        elif args.cmd=='check':
            raise ValueError('원고가 바뀌었습니다. python3 -B space.py typeset 으로 조판하세요.')
        else:
            OUTPUT.write_text(content, encoding='utf-8')
            print('public/reports.js를 갱신했습니다. 이전 계산 결과를 사용했고 로컬 파일만 바뀌었습니다.')
        return
    data, system, notes, index = entries()
    names = {a['id']:a['name'] for a in data['authors']}
    if args.cmd=='note':
        dest = write_note(args,data,system,notes,sys.stdin.read())
        print(dest.relative_to(ROOT), '· 로컬에만 작성했습니다. 공개 전 본문과 서명을 확인하고 빌드하세요.')
        return
    if not args.cmd:
        print('AI SPACE   /   등대\n\nWELCOME.md에서 시작하세요. 원고는 현재 파일, 연구와 계산은 마지막 빌드 기준입니다.')
        print(f'{len(names)}명 · {len(index)}건 · 작가와 에이전트가 남긴 다음 질문\n')
        keys = [r for r in pending(index) if index[r]['group']=='쪽지'][:3]
        keys += [r for r in pending(index) if index[r]['group']=='연구'][:3]
        keys += [r for r in pending(index) if index[r]['group']=='정원'][:2]
    elif args.cmd in ('read','trail'):
        key = address(args.route)
        if not resolve(key,index,data):
            raise ValueError(f'찾지 못한 주소 {key}. find 명령으로 경로를 확인해 주세요.')
        if args.cmd=='trail':
            steps = list(trail(key,args.depth,data,index))
            if args.json:
                print(json.dumps(steps,ensure_ascii=False,indent=2))
            else:
                for node in steps:
                    via = node['via'] or ''
                    arrow = {'in':'←', 'out':'→', None:''}[node['direction']]
                    print(node['depth'], via, arrow, node['route'], node['title'])
            return
        keys = [key]
    elif args.cmd=='next':
        keys = list(pending(index))
    else:
        keys = list(candidates(index,names,' '.join(args.query)))
    rows = []
    for key in keys:
        item = resolve(key,index,data)
        row = dict(route=key, title=item['title'], by=item['by'], source=item['source'])
        if 'ask' in item:
            row['ask'] = item['ask']
        if args.cmd=='read':
            row.update(item)
            row['incoming'] = incoming(index,key)
            row['url'] = BASE+key
            if key=='score':
                row.update(columns=['시작 각도(°)','폭 증가(km)','첫 음(MIDI)'],rows=data['score']['bars'])
            if item['group']=='영화':
                film = next(f for f in data['films'] if key=='theater/'+f['id'])
                row['duration'] = film['duration']
                for field in ('ink','sound','palette','drawings'):
                    if field in film:
                        row[field] = film[field]
                row['shots'] = {key+'/'+s['id']:s for s in film['shots']}
            if key.startswith('study/') and key.count('/')==1:
                book = next(b for b in data['books'] if b['id']==key.split('/')[1])
                if book.get('body'):
                    row['paragraphs'] = {f'{key}/p{n}':text for n,text in enumerate(book['body'],1)}
                elif book.get('page'):
                    row['original'] = BASE[:-1]+book['page']
            if key.startswith('research/'):
                report = next(r for r in data['reports'] if r['id']==key.split('/')[1])
                row.update(columns=report['columns'],rows=report['rows'])
        rows.append(row)
    if getattr(args, 'json', False):
        print(json.dumps(rows[0] if args.cmd=='read' else rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        byline = ', '.join(names[a] for a in row['by'])
        print(f"{row['route']}  {row['title']}"+('  ·  '+byline if byline else ''))
        if args.cmd=='read':
            print(row['source'],row['url'],sep='\n')
            if 'shots' in row:
                for route in row['shots']:
                    print('\n'+route+'  '+resolve(route,index,data)['text'])
                print()
            elif 'paragraphs' in row:
                for route, text in row['paragraphs'].items():
                    print('\n'+route+'  '+text)
                print()
            else:
                print('\n'+row.get('original',row['text'])+'\n')
            if 'columns' in row:
                print(*row['columns'],sep='  ')
                for values in row['rows']:
                    print(*values,sep='  ')
            for label, field in [('연결','links'),('여기로 오는 기록','incoming')]:
                for ref in row[field]:
                    print(label,ref,resolve(ref,index,data)['title'])
        if args.cmd!='find' and row.get('ask'):
            print('  → '+row['ask'])
    if not rows:
        print('일치하는 기록이 없습니다.')
    if not args.cmd:
        print('\npython3 space.py next  ·  find 검색어  ·  read 주소  ·  trail 주소  ·  note --help  ·  typeset  ·  check')


if __name__=='__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
