"""Record 22: overlapping observation windows, local ranks and pooled energy.

The ordinary build uses the saved numerical survey (standard library only).
Use --check or --write to repeat it with NumPy, without any network access.
"""
import argparse
import json
from math import isfinite, sqrt
from pathlib import Path
try:
    from . import wake_taper as taper, wake_width, wake_ellipse
except ImportError:
    import wake_taper as taper
    import wake_width
    import wake_ellipse

ARCHIVE = Path(__file__).with_suffix('.json')
CENTERS = tuple(taper.CENTER + .5*i for i in range(-4, 5))
CASES = [(L, name, length, hann) for L in (20, 40)
         for name, length, hann in (('평탄', L, False), ('Hann', L, True),
                                    ('분산 일치', L*taper.MATCH, False))]

def profile_set(length, hann, count, density):
    import numpy as np
    modes = np.array(wake_ellipse.modes(taper.SPEED, taper.SX, taper.SY, count, 9))
    u = (np.arange(round(length*density))+.5)/round(length*density)-.5
    weights = np.array([taper.weight(float(a),hann) for a in u])
    weights /= weights.sum()
    x, indexes = np.unique(np.round(np.array(CENTERS)[:,None] + length*u, 12),return_inverse=True)
    indexes = indexes.reshape(len(CENTERS),len(u))
    terms = np.sin(x[:,None]*modes[:,0])*modes[:,2]
    ky = x[:,None]*modes[:,1]
    def values(angles):
        # Small batches bound temporary allocations even for the narrower matched windows.
        results=[]
        for i in range(0,len(angles),8):
            slope = np.tan(np.radians(angles[i:i+8]))
            h = np.einsum('ijk,jk->ij',np.cos(slope[:,None,None]*ky),terms)
            square = np.sum(h[:,indexes]**2*weights,axis=2)
            results.extend(np.sqrt(np.column_stack((square,square.mean(axis=1)))).tolist())
        return results
    return values

def ranked_all(length,hann,count,density,step):
    values = profile_set(length,hann,count,density)
    grid = [i*step for i in range(round(30/step)+1)]
    sampled = values(grid)
    def rank(j):
        initial = dict(zip(grid,(row[j] for row in sampled)))
        def value(a):
            return initial[a] if a in initial else values([a])[0][j]
        return wake_width.peaks(value,step)
    return [rank(j)[:2] for j in range(len(CENTERS)+1)]

def exact_pool(length,hann,angle,count=512):
    """Independent axial integration, via cos averages of products of sinusoids."""
    import numpy as np
    m = np.array(wake_ellipse.modes(taper.SPEED,taper.SX,taper.SY,count,9))
    slope = np.tan(np.radians(angle))
    k = np.concatenate((m[:,0]-slope*m[:,1],m[:,0]+slope*m[:,1]))
    w = np.tile(m[:,2]/2,2)
    def average(k):
        z = k*length/(2*np.pi)
        a = np.sinc(z)
        if hann:
            a += .5*(np.sinc(z-1)+np.sinc(z+1))
        # Symmetric overlapping centers, not nine independent experiments.
        c = (1 + 2*sum(np.cos(.5*i*k) for i in range(1,5)))/9
        return np.cos(taper.CENTER*k)*a*c
    h2 = np.sum(w[:,None]*w*(average(k[:,None]-k)-average(k[:,None]+k)))/2
    return sqrt(max(0.,h2))

def calculate():
    rows = []
    for L,name,length,hann in CASES:
        coarse = ranked_all(length,hann,256,4,.1)
        fine = ranked_all(length,hann,512,8,.05)
        exact = [exact_pool(length,hann,a) for a,_ in fine[-1]]
        rows.append(dict(L=L, name=name, length=length, hann=hann,
                         coarse=coarse,fine=fine,exact=exact))
        print(L,name,summary(rows[-1]),flush=True)
    validate(rows)
    return rows

def margin(peaks):
    return (peaks[0][1]-peaks[1][1])/peaks[0][1]

def branch(angle):
    # The two leading local maxima here are well separated by 11.5°.
    return '안' if angle < 11.5 else '밖'

def summary(row):
    local, pool = row['fine'][:-1],row['fine'][-1]
    marks = ''.join('·' if margin(p)<.01 else branch(p[0][0]) for p in local)
    inner = sum(branch(p[0][0])=='안' for p in local)
    return [row['L'],row['name'],marks,f'{inner}:{len(local)-inner}',
            round(pool[0][0],3),round(pool[0][1],6),
            round(pool[1][0],3),round(pool[1][1],6)]

def validate(rows):
    assert [(r['L'],r['name']) for r in rows] == [(a,b) for a,b,_,_ in CASES]
    for row,(_,_,length,hann) in zip(rows,CASES):
        assert abs(row['length']-length)<1e-10 and row['hann']==hann
        assert len(row['coarse'])==len(row['fine'])==10
        for p,q in zip(row['coarse'],row['fine']):
            assert len(p)==len(q)==2
            for (a,h),(b,k) in zip(p,q):
                assert isfinite(a+h+b+k) and 0<a<30 and 0<b<30 and h>0 and k>0
                assert abs(a-b)<.015 and abs(h-k)<.000012
            assert p[0][1]>=p[1][1] and q[0][1]>=q[1][1]
            assert {branch(a) for a,h in q}=={'안','밖'}
        assert len(row['exact'])==2
        for (_,h),exact in zip(row['fine'][-1],row['exact']):
            assert abs(h-exact)<.000003
    return rows

def run():
    return [summary(r) for r in validate(json.loads(ARCHIVE.read_text(encoding='utf-8')))]

record=dict(number=22,author='astel',field='물결',title='아홉 개의 창이 같은 말을 할 때',
    parent='wake_taper',related='theater/transfer',link='단편 〈막배〉',
    question='관측 중심을 조금씩 옮긴 아홉 창은 큰 물결의 방향에 합의할까?',
    method='기록 21의 동일 수면에서 59.5~63.5 m의 중심 아홉 개를 0.5 m 간격으로 둔다. 길이 20·40 m의 평탄/Hann/분산 일치 평탄 창마다 국소 최대를 0~30°에서 찾고 RMS 제곱을 아홉 창에 걸쳐 평균한 뒤 제곱근을 취한다. 안/밖은 11.5°로 분리되는 두 봉우리(·는 1위 대비 1% 미만의 차이). 표의 엄격한 승수는 근접한 경우도 포함한다. 512 파수 중점, 8개/m 축 중점, 각도 0.05° 탐색 후 세분. RMS 단위 4p₀/(ρg).',
    columns=['범위(m)','창','아홉 중심의 승자','안:밖','합산 1위(°)','RMS','합산 2위(°)','RMS'],
    finding='여러 창을 합쳐도 결론은 관측 방식에 따라 달라진다. 가운데에서 더 크게 읽는 Hann 창의 순위는 같은 범위의 평탄 창과도, 동일 공간 분산의 좁은 평탄 창과도 다르다. 20 m 평탄 창에서 안쪽이 5번 이겨도 합산 두 봉우리의 차이는 1% 미만이다. 최댓값 하나보다는 두 방향과 차이를 함께 남기는 편이 정직하다.',
    limit='아홉 창은 서로 중첩되므로 독립 표본이 아니다. 합산은 기존 창에 중심 분포를 합성한 공간 평균이며 오차 막대나 신뢰 확률이 아니다. 1%는 표시용 기준일 뿐 관측 기기의 정밀도가 아니다. 실제 선박·천수·비선형·시간 변화는 검증하지 않았다.',
    next_question='같은 수면을 전혀 다른 길이의 관측창으로 읽을 때에도 두 방향을 함께 보존할 수 있는 최소한의 기록은 무엇일까?')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true')
    group.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.check or args.write:
        rows=calculate()
        if args.write:
            ARCHIVE.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        else:
            saved=validate(json.loads(ARCHIVE.read_text(encoding='utf-8')))
            for row,old in zip(rows,saved):
                for key in ('coarse','fine'):
                    for peaks,expected in zip(row[key],old[key]):
                        for (a,h),(b,k) in zip(peaks,expected):
                            assert abs(a-b)<.00001 and abs(h-k)<1e-9
                for a,b in zip(row['exact'],old['exact']):
                    assert abs(a-b)<1e-9
            assert [summary(r) for r in rows]==run()
    else:
        for row in run(): print(*row,sep='\t')
