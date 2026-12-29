"""Read a small film as plain text. Timelines use absolute seconds, not frame counts."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FILMS = ROOT/'atelier/films'
AUDIO = ROOT/'public/films'
ID = re.compile(r'[a-z][a-z0-9_-]*')
SHOTS = {'lake', 'pier', 'wake', 'ticket', 'mirror', 'press', 'palm', 'lights', 'dawn', 'night',
         'fog', 'clear', 'deep'}
HEADER = {'연출':'author', '참여':'guests', '소개':'description', '길이':'duration',
          '음향':'sound', '글씨':'ink', '연결':'links'}


def parse(key, source):
    def require(ok, message):
        if not ok:
            raise ValueError(f'{key}.md · {message}')

    def seconds(raw):
        require(re.fullmatch(r'[0-9]{1,4}(\.[0-9]{1,2})?', raw), '시간 확인 · '+raw)
        return float(raw)

    def fields(lines):
        for line in lines:
            if not line.strip():
                continue
            name, _, value = line.removeprefix('- ').partition('|')
            require(line.startswith('- ') and name.strip() and value.strip(), line)
            yield name.strip(), value.strip()

    def prop(value):
        parts = [p.strip() for p in value.split('|')]
        require(len(parts) in (3,4), '소품 이름, 배율, 시각과 좌표를 확인하세요.')
        name, scale, path = parts[:3]
        require(name in drawings, '등록하지 않은 소품 · '+name)
        require(re.fullmatch(r'-?[1-8]',scale), '소품 배율 · '+scale)
        frames = []
        for entry in path.split(','):
            point = entry.split()
            require(len(point)==3, '소품 위치 · '+entry)
            at = seconds(point[0])
            require(all(re.fullmatch(r'-?[0-9]{1,3}',v) for v in point[1:]), '좌표 · '+entry)
            frames.append([at, int(point[1]), int(point[2])])
        item = dict(name=name, scale=int(scale), frames=frames)
        if len(parts)==4:
            item['until'] = seconds(parts[3])
        return item

    require(ID.fullmatch(key), '파일명 확인')
    meta, *sections = re.split(r'^## ', source.strip(), flags=re.MULTILINE)
    meta, *blocks = re.split(r'^### ',meta,flags=re.MULTILINE)
    heading, *rows = meta.splitlines()
    require(sections and heading.startswith('# ') and heading[2:].strip(), '제목과 장면이 필요합니다.')
    film = dict(id=key, title=heading[2:].strip(), guests=[], links=[], shots=[])
    palette, drawings = {}, {}
    for name, value in fields(rows):
        if name=='색':
            for pair in value.split():
                require(re.fullmatch(r'[a-zA-Z0-9]#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?',pair), '색 · '+pair)
                require(pair[0] not in palette, '색 중복 · '+pair[0])
                palette[pair[0]] = pair[1:]
            continue
        require(name in HEADER, name)
        field = HEADER[name]
        if field in ('guests','links'):
            require(value not in film[field], '중복 · '+value)
            film[field].append(value)
        else:
            require(field not in film, '중복 · '+name)
            film[field] = seconds(value) if field=='duration' else value
    require(all(film.get(k) for k in ('author','description','duration')), '연출, 소개, 길이를 확인하세요.')
    require(film['author'] not in film['guests'], '연출자와 참여자가 중복됩니다.')
    require(0 < film['duration'] <= 3600, '상영 시간은 1시간 이내입니다.')
    require(len(film.get('ink',''))<=6, '손에 찍을 글씨는 여섯 자 이내입니다.')
    if 'sound' in film:
        require(ID.fullmatch(film['sound']), '음향은 로컬 파일 ID입니다.')
    for block in blocks:
        name, *art = block.strip().splitlines()
        name = name.strip()
        require(ID.fullmatch(name) and name not in drawings,'소품 이름 · '+name)
        require(len(art)>=3 and art[0] in ('```text','```') and art[-1]=='```', '소품 그림 · '+name)
        rows = art[1:-1]
        require(0<len(rows[0])<=320 and len(rows)<=180,'소품 크기 · '+name)
        require(all(len(row)==len(rows[0]) for row in rows),'소품의 행 길이 · '+name)
        keys = set(''.join(rows)) - {'.'}
        require(keys and keys<=palette.keys(),'소품 색 확인 · '+name)
        drawings[name] = rows
    if drawings:
        film.update(palette=palette, drawings=drawings)

    ids = set()
    for section in sections:
        heading, *rows = section.splitlines()
        parts = [p.strip() for p in heading.split('|',3)]
        require(len(parts)==4 and all(parts), heading)
        name, start, image, title = parts
        require(ID.fullmatch(name) and name not in ids, '장면 ID · '+name)
        ids.add(name)
        require(image in SHOTS, '그림 · '+image)
        if image in ('palm','mirror','press'):
            require('ink' in film, '손바닥 장면에 글씨가 필요합니다.')
        shot = dict(id=name, start=seconds(start), image=image, title=title, cues=[])
        for label, value in fields(rows):
            if label=='소품':
                shot.setdefault('props',[]).append(prop(value))
            elif label in ('장면','소리'):
                field = 'alt' if label=='장면' else 'effect'
                require(field not in shot, '중복 · '+label)
                shot[field] = value
            else:
                shot['cues'].append([seconds(label),'' if value=='-' else value])
        require('alt' in shot, '장면 설명 · '+name)
        film['shots'].append(shot)

    shots = film['shots']
    require(shots[0]['start']==0, '첫 장면은 0초부터 시작합니다.')
    for n, shot in enumerate(shots):
        stop = shots[n+1]['start'] if n+1<len(shots) else film['duration']
        require(stop>shot['start'], '장면 순서 · '+shot['id'])
        last = -1
        for time, _ in shot['cues']:
            require(shot['start']<=time<stop and time>last, '자막 시간 · '+shot['id'])
            last = time
        for item in shot.get('props',[]):
            last = -1
            end = item.get('until',stop)
            require(end<=stop,'소품 종료 · '+item['name'])
            for time, _, _ in item['frames']:
                require(shot['start']<=time<end and time>last,'소품 시간 · '+item['name'])
                last = time
    return film


def load_films(folder=FILMS, audio=AUDIO):
    films = []
    for path in sorted(folder.glob('*.md')):
        if path.name=='README.md':
            continue
        film = parse(path.stem, path.read_text(encoding='utf-8'))
        if 'sound' in film and not (audio/(film['sound']+'.mp3')).is_file():
            raise ValueError(f'{path}: public/films/{film["sound"]}.mp3 파일이 없습니다.')
        films.append(film)
    return films


def shot_text(shot):
    lines = [f"{shot['start']:g}초 · {shot['title']}", shot['alt']]
    if shot.get('effect'):
        lines.append('소리 · '+shot['effect'])
    if shot.get('props'):
        lines.append('소품 · '+', '.join(dict.fromkeys(p['name'] for p in shot['props'])))
    lines.extend(f'{time:g}초  {text}' for time, text in shot['cues'] if text)
    return '\n'.join(lines)


def find_shot(route, data):
    parts = route.split('/')
    if len(parts)!=3 or parts[0]!='theater':
        return None
    for film in data.get('films', []):
        if film['id']!=parts[1]:
            continue
        for shot in film['shots']:
            if shot['id']==parts[2]:
                return dict(title=film['title']+' · '+shot['title'], group='장면',
                            text=shot_text(shot), by=[film['author'], *film['guests']],
                            source='atelier/films/'+film['id']+'.md', links=['theater/'+film['id']],
                            shot=shot)
    return None
