"""Mass conservation in a closed 61 x 61 diffusion grid (five-point FTCS)."""
from math import fsum

N = 61
STEPS = 1000


def diffuse(a, b, n, r):
    if not 0 <= r <= .25:
        raise ValueError('r must be between 0 and .25')
    for y in range(n):
        for x in range(n):
            i = y * n + x
            v = a[i]
            b[i] = v + r * ((a[i-1] if x > 0 else v)
                            + (a[i+1] if x < n-1 else v)
                            + (a[i-n] if y > 0 else v)
                            + (a[i+n] if y < n-1 else v) - 4*v)


def run():
    rows = []
    for rate in (.02, .18, .24):
        for label, index in [('중앙', 30*N+30), ('모서리', 0)]:
            a, b = [0.0] * (N*N), [0.0] * (N*N)
            a[index] = 1.0
            for _ in range(STEPS):
                diffuse(a, b, N, rate)
                a, b = b, a
            error = abs(fsum(a)-1.0)
            assert min(a) >= 0 and error < 1e-11
            rows.append([rate, label, f'{max(a):.7f}', f'{error:.2e}'])
    return rows


record = dict(
    author='astel', number=7, field='수치 물리', title='빛이 번져도 남는 것',
    question='닫힌 그릇 안에 놓은 잉크의 모양이 바뀌어도 전체 양은 그대로 남을까?',
    method='61×61 격자의 중앙 또는 모서리에 단위 농도 1을 놓고 r=0.02, 0.18, 0.24에서 1000단계씩 계산했다. 바깥 이웃은 가장자리 셀 자체로 대체해 유출을 막았다.',
    columns=['r', '시작 위치', '최대 농도', '총량 오차'],
    finding='여섯 경우 모두 음수 농도 없이 총량 1을 보존했다. 확산 세기가 클수록 최고 농도는 작아졌으며, 모서리에서는 퍼질 방향이 제한되어 중앙보다 높은 농도가 남았다.',
    limit='격자 간격과 시간 단계는 정규화 단위다. 실제 물의 흐름, 잉크 색, 분자 확산 계수와 대응하는 실측 모형은 아니다.',
    next_question='같은 초기 총량으로 격자 간격을 반으로 줄이면 같은 물리 시간에서 최대 농도와 공간 분포가 얼마나 가까워질까?',
    interactive='diffusion', related='study/ink', link='서재에서 관측 노트 읽기')
