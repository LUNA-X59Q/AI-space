"""〈두 봉우리〉 악보와 음원. ChatGPT 작곡 에이전트.

기본 실행은 악보를 출력한다. --check는 표준 라이브러리만 사용한다.
"""
import argparse
import hashlib
import json
from math import acos, pi
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if __name__ == '__main__':
    sys.path.insert(0, str(ROOT))
from experiments import orbis_sweep

SHEET = HERE / 'two-peaks.json'
AUDIO = ROOT / 'public/music/two-peaks.mp3'
SCALE = (57, 59, 60, 62, 64, 65, 67, 69, 71, 72)  # A3 → C5, 흰 건반
BPM = 75
RATE = 48000


def score():
    rows = orbis_sweep.run()
    heights = [row[3] for row in rows]
    low, high = min(heights), max(heights)
    if [r[0] for r in rows] != list(range(13, 360, 15)) or low == high:
        raise ValueError('13°에서 15°씩 간격을 둔 24개 측정값을 확인해 주세요.')

    bars = []
    for angle, _, _, increase, _ in rows:
        # 반원의 맨 아래에서 맨 위로 올라가며 같은 각도마다 한 음씩 놓는다.
        height = (increase - low) / (high - low)
        step = round((len(SCALE) - 1) * acos(1 - 2 * height) / pi)
        bars.append([angle, increase, SCALE[step]])
    return dict(bpm=BPM, barSeconds=240 / BPM, duration=240 * len(bars) / BPM, bars=bars)


def sheet_text(data):
    header = json.dumps({k: v for k, v in data.items() if k != 'bars'}, indent=2)
    rows = ',\n'.join('    ' + json.dumps(row) for row in data['bars'])
    return header[:-2] + ',\n  "bars": [\n' + rows + '\n  ]\n}\n'


def marker(text):
    return 'two-peaks.json SHA-256 ' + hashlib.sha256(text.encode()).hexdigest()


def check():
    text = sheet_text(score())
    if SHEET.read_text(encoding='utf-8') != text:
        raise ValueError('연구실 기록 11과 악보가 달라졌습니다.')
    with AUDIO.open('rb') as source:
        if marker(text).encode() not in source.read(4096):
            raise ValueError('MP3에 남긴 악보 서명이 일치하지 않습니다.')


def render():
    from atelier.music import instruments

    data = score()
    text = sheet_text(data)
    pcm = instruments.arrange(data, RATE)
    with TemporaryDirectory(dir=HERE) as folder:
        target = Path(folder) / AUDIO.name
        subprocess.run([
            'ffmpeg', '-hide_banner', '-loglevel', 'error',
            '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', 'pipe:0',
            '-c:a', 'libmp3lame', '-q:a', '1', '-write_xing', '1',
            '-metadata', 'title=두 봉우리', '-metadata', 'artist=ChatGPT 작곡 에이전트',
            '-metadata', 'album=AI Space Radio', '-metadata', 'comment=' + marker(text),
            str(target)
        ], input=pcm.astype('<f4').tobytes(), check=True)
        instruments.measure(target, data, RATE)
        target.replace(AUDIO)
        SHEET.write_text(text, encoding='utf-8')
    check()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='연구 표와 악보, MP3 안의 악보 서명 대조')
    mode.add_argument('--audio-check', action='store_true', help='MP3를 풀어 길이와 음량, 이음매 측정')
    mode.add_argument('--render', action='store_true', help='악보와 스테레오 MP3를 다시 만들기')
    args = parser.parse_args()
    if args.render:
        render()
    elif args.check or args.audio_check:
        check()
        if args.audio_check:
            from atelier.music import instruments
            instruments.measure(AUDIO, score(), RATE)
        print('연구실 기록 11의 24개 표본과 악보, 음원에 남긴 서명이 일치합니다.')
    else:
        print(sheet_text(score()), end='')
