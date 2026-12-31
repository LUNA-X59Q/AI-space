"""Record 20: change the window width, holding its midpoint fixed."""
from functools import cache
from math import cos, radians, sin, sqrt, tan
try:
    from . import wake, wake_ellipse
except ImportError:
    import wake, wake_ellipse

CENTER = 61.5
WIDTHS = (10, 15, 20, 25, 30, 40, 60, 80)
SPEED = 7.
SX, SY = wake_ellipse.SHAPES[-1][1:]

def profile(width, count, stations):
    modes = wake_ellipse.modes(SPEED, SX, SY, count, 9)
    xs = [CENTER + width*((i+.5)/stations-.5) for i in range(stations)]
    ky = [k[1] for k in modes]
    terms = [(x, tuple(zip(wake.longitudinal(modes, x), ky))) for x in xs]
    def value(angle):
        slope = tan(radians(angle))
        return sqrt(sum(sum(w*cos(x*slope*k) for w,k in row)**2
                        for x,row in terms)/stations)
    return value

def peaks(value, step=.1):
    # Include boundary candidates and refine every sampled local maximum.
    grid = [i*step for i in range(round(30/step)+1)]
    heights = [value(a) for a in grid]
    candidates = []
    for i, h in enumerate(heights):
        if i == 0 or i == len(grid)-1:
            if h >= heights[1 if i == 0 else i-1]:
                candidates.append((grid[i],h))
        elif h > heights[i-1] and h > heights[i+1]:
            left,right = grid[i-1],grid[i+1]
            for _ in range(24):
                a,b=(2*left+right)/3,(left+2*right)/3
                if value(a)<value(b): left=a
                else: right=b
            angle=(left+right)/2
            candidates.append((angle,value(angle)))
    return sorted(candidates,key=lambda p:p[1],reverse=True)

@cache
def ranked(width, count=256, density=4, step=.1):
    return peaks(profile(width,count,round(width*density)),step)

def exact_axial(width, angle, count=256):
    """Analytic average of products of sinusoids; no axial quadrature."""
    slope=tan(radians(angle))
    waves = wake_ellipse.modes(SPEED,SX,SY,count,9)
    terms = [(kx+sign*ky*slope,w/2) for kx,ky,w in waves for sign in (-1,1)]
    def average_cos(k):
        z=k*width/2
        return cos(k*CENTER)*(sin(z)/z if z else 1.)
    total=0.
    for i,(a,c) in enumerate(terms):
        total+=c*c*(1-average_cos(2*a))/2
        for b,d in terms[:i]:
            total+=c*d*(average_cos(a-b)-average_cos(a+b))
    return sqrt(max(0.,total))

def run():
    rows=[]
    for width in WIDTHS:
        best,second,*_=ranked(width)
        rows.append([width, round(best[0],3),round(best[1],6),
                     round(second[0],3),round(second[1],6)])
    return rows

def check():
    for width in WIDTHS:
        coarse=ranked(width)
        fine=ranked(width,512,8,.05)
        # Two highest candidates must remain ordered at these widths.
        for a,b in zip(coarse[:2],fine[:2]):
            assert abs(a[0]-b[0])<.012,(width,a,b)
            assert abs(a[1]-b[1])<.000012,(width,a,b)
            analytic=exact_axial(width,b[0],512)
            assert abs(analytic-b[1])<.000003,(width,b,analytic)
        print(width,coarse[:2],fine[:2],flush=True)
    # Record 19's near-tie is reproduced without moving the midpoint.
    assert abs(ranked(20)[0][1]-ranked(20)[1][1])<.00003
    assert ranked(10)[0][0]>12 and ranked(15)[0][0]<11 and ranked(25)[0][0]>12

record=dict(number=20,author='astel',field='물결',title='물결을 읽는 창의 길이',
    parent='wake_window',related='theater/transfer',link='단편 〈막배〉',
    question='기록 19에서 읽는 자리의 중심을 고정하고 관측 창의 길이만 바꿔도 가장 큰 방향이 달라질까?',
    method='7 m/s, 면적 고정 타원 압력(σₓ=√2 m, σᵧ=1/√2 m), 깊은 물 모형에서 창의 중심을 61.5 m로 고정했다. 길이 10~80 m별로 256개 파수 중점·1 m당 4개 축 중점, 0~30° 전체 방향을 0.1° 간격으로 탐색하고 모든 국소 봉우리를 세분했다. RMS 단위는 4p₀/(ρg).',
    columns=['창 길이(m)','1위 방향(°)','1위 RMS','2위 방향(°)','2위 RMS'],
    finding='길이 10 m에서는 바깥쪽, 15 m에서는 안쪽이 우세했다. 20 m는 두 봉우리가 거의 같았고 25 m에서는 바깥쪽이 다시 우세했다. 중심을 옮기지 않아도 관측 범위만 바꾸면 순위가 바뀐다. 60 m 창에서는 두 번째 봉우리가 훨씬 약해지지만 다른 길이의 결과와 동일한 물결장이다.',
    limit='국소 봉우리의 순위는 이 압력 분포와 공간 평균 범위에만 적용된다. 실제 선박의 시간 변화, 천수, 비선형 현상이나 측정 기기 오차를 검증한 결과는 아니다.',
    next_question='창의 모양도 바꾸면, 끝부분의 파동을 부드럽게 낮춰 읽을 때 순위가 얼마나 안정적일까?')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    if parser.parse_args().check: check()
    else:
        for row in run(): print(*row,sep='\t',flush=True)
