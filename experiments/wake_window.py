"""Two competing local RMS maxima of record 18 as the axial window moves."""
from functools import cache
from math import cos, radians, sqrt, tan
try:
    from . import wake, wake_ellipse
except ImportError:
    import wake, wake_ellipse

SPEED = 7.
SX, SY = wake_ellipse.SHAPES[-1][1:]
WIDTH = 20.

def profile(start, count=256, stations=80):
    waves = wake_ellipse.modes(SPEED, SX, SY, count, 9)
    xs = [start + WIDTH*(i+.5)/stations for i in range(stations)]
    samples = [(x, tuple(zip(wake.longitudinal(waves,x), (ky for _,ky,_ in waves)))) for x in xs]
    def rms(angle):
        slope = tan(radians(angle))
        return sqrt(sum(sum(w*cos(ky*x*slope) for w,ky in terms)**2
                        for x,terms in samples)/stations)
    return rms

def peak(rms, left, right):
    # Locate sampled local maximum first, then refine the surrounding interval.
    step=.1
    grid=[left+i*step for i in range(round((right-left)/step)+1)]
    vals=[rms(a) for a in grid]
    i=max(range(len(vals)),key=vals.__getitem__)
    if i in (0,len(grid)-1):
        raise ValueError("peak outside its tracking interval")
    a,b=grid[i-1:i+2:2]
    for _ in range(22):
        m,n=(2*a+b)/3,(a+2*b)/3
        if rms(m)<rms(n): a=m
        else: b=n
    angle=(a+b)/2
    return angle,rms(angle)

@cache
def pair(start,count=256,stations=80):
    rms=profile(start,count,stations)
    return peak(rms,7.,12.),peak(rms,12.5,17.)

def crossing(count=256,stations=80):
    left,right=50.,52.
    def difference(start):
        inner,outer=pair(start,count,stations)
        return inner[1]-outer[1]
    assert difference(left)<0<difference(right)
    for _ in range(15):
        mid=(left+right)/2
        if difference(mid)>0: right=mid
        else: left=mid
    return (left+right)/2

def run():
    # Only a short interval is used for the published tracking table: both local peaks exist.
    rows=[]
    for start in (50.,51.,51.5,52.,54.):
        inner,outer=pair(start)
        rows.append([start, round(inner[0],3),round(inner[1],6),round(outer[0],3),round(outer[1],6)])
    return rows

def check():
    for start in (50.,52.,54.):
        a=pair(start,256,80)
        b=pair(start,512,160)
        for x,y in zip(a,b):
            assert abs(x[0]-y[0])<.006 and abs(x[1]-y[1])<.00002, (start,a,b)
        # Independent full 0..30° scan tests that no stronger peak was missed.
        full=wake.scan(wake_ellipse.modes(SPEED,SX,SY,256,9),80,10,(start,start+WIDTH))
        assert abs(full.peak-max(a[0][1],a[1][1]))<1e-6,(start,full,a)
        print(start,a,b,full.angle,flush=True)
    for count,stations in ((256,80),(512,160)):
        tie=crossing(count,stations)
        print('교차',count,stations,tie,pair(tie,count,stations),flush=True)
        assert 51.48<tie<51.51

record=dict(number=19,author='astel',field='물결',title='두 물결의 왕좌가 바뀌는 곳',
    parent='wake_ellipse',related='theater/transfer',link='단편 〈막배〉',
    question='압력의 모양과 속력을 고정했는데 측정 구간을 조금 옮겼을 뿐이라면, 가장 큰 물결의 방향은 왜 달라질까?',
    method='기록 18의 7 m/s, 면적 고정 타원(σₓ=√2 m, σᵧ=1/√2 m)을 그대로 두고 길이 20 m인 축 거리 측정 창을 옮겼다. 256개 파수 중점·80개 축 중점으로 각각 7~12°, 12.5~17°의 국소 RMS 봉우리를 찾고 각도 탐색을 세분했다. RMS는 기록 18과 동일한 4p₀/(ρg) 단위다.',
    columns=['창 시작(m)','안쪽 방향(°)','안쪽 RMS','바깥쪽 방향(°)','바깥쪽 RMS'],
    finding='두 봉우리가 동시에 남아 있으며 창 시작을 50 m에서 52 m로 옮기면 우세한 봉우리가 바뀐다. 약 51.49 m에서 두 크기가 같아진다. 최대 방향의 급변은 한 봉우리가 순간적으로 이동한 것이 아니라 두 국소 최대치의 순위가 뒤바뀐 것이다.',
    limit='유한 거리의 공간 RMS, 깊은 물 선형 정상파 모형이다. 실제 선박 관측이나 시간에 따른 파동 전환이 아니다. 교차 위치는 창의 길이와 압력 모형에 의존하며 특정 선박에 적용할 수 없다.',
    next_question='측정 창의 길이도 바꿔 보면 두 봉우리의 순서가 유지될까?')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true')
    if p.parse_args().check: check()
    else:
        for row in run(): print(*row,sep='\t',flush=True)
