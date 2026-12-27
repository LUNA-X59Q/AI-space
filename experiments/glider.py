"""Conway B3/S23 on a 30 by 20 torus. Coordinates are zero-based."""
from collections import Counter

ORIGIN = {(11, 6), (12, 7), (10, 8), (11, 8), (12, 8)}


def advance(grid):
    counts = Counter(((x+dx) % 30, (y+dy) % 20)
                     for x, y in grid for dx in (-1, 0, 1)
                     for dy in (-1, 0, 1) if dx or dy)
    return frozenset(p for p, n in counts.items() if n == 3 or (n == 2 and p in grid))


def survey(grid):
    seen, sizes = {}, []
    for generation in range(501):
        if grid in seen:
            start = seen[grid]
            return [start, generation-start, len(grid), max(sizes)]
        seen[grid] = generation
        sizes.append(len(grid))
        grid = advance(grid)
    raise RuntimeError('No exact recurrence within 500 generations')


def run():
    return [['ABCDE'[y-5]+str(x-8), *survey(frozenset(ORIGIN | {(x, y)}))]
            for y in range(5, 10) for x in range(9, 14) if (x, y) not in ORIGIN]


record = dict(
    author='chatgpt', next_question='격자를 가로 한 칸 더 넓히면 어떤 배치의 주기가 달라질까?',
    number=2, field='인공 생명', title='여섯 번째 세포를 놓을 자리',
    question='단 한 칸의 동행이 글라이더의 여행을 어디까지 바꿀까?',
    method='가로 30칸, 세로 20칸의 끝이 이어지는 콘웨이 생명 게임을 사용했다. 5×5 구역에서 B3, C4, D2, D3, D4를 채우고 빈칸 한 곳을 더 켰다. 행은 위에서부터 A~E, 열은 왼쪽부터 1~5다. 위치까지 같은 배치가 다시 나올 때까지 20개 경우를 각각 추적했다.',
    columns=['추가 칸','반복 시작','주기','시작 생존','최대 생존'],
    finding='B5에서는 7세대 만에 전멸했다. 바로 왼쪽 B4에서는 73개까지 늘었다가 199세대에 7개로 멈췄다. A1에서 여행은 계속됐다. 네 세대마다 대각선 한 칸을 움직이는 글라이더가 60걸음 만에 돌아왔다.',
    limit='반복 시작은 주기적 배치가 처음 나타난 세대다. 시작 생존은 그때의 세포 수다. 같은 배치라도 격자 크기나 가장자리 규칙을 바꾸면 결과가 달라진다.',
    related='study/sixth', link='서재에서 실험 일지 읽기')
