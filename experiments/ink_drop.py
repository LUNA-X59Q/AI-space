"""One drop, one grid: compare time integrators against the exact discrete heat flow.

Derivation: orthonormal cell-centered cosine basis diagonalizes the closed five-point
Laplacian. Gilbert Strang (2006), §5.4 equations 15, 18–22, gives the 1D factors:
https://math.mit.edu/classes/18.086/2006/am54.pdf
Backward-Euler starts are related to Luskin (1982),
https://doi.org/10.1080/00036818208839415 (four-step result, not this specific test).
"""
from functools import cache
from math import cos, exp, fsum, pi, sin, sqrt

from diffusion import diffuse

N = 64
CENTER = N//2-1
TIME = 1/512
RADIUS = 12
CASES = [('같은 격자 정확해', 'exact', 0), ('FTCS · r=1/4', 'explicit', 32),
         ('FTCS · r=1/8', 'explicit', 64), ('CN · 한 번', 'cn', 1),
         ('CN · 여덟 구간', 'cn', 8), ('감쇠 시작 CN · 여덟 구간', 'damped', 8),
         ('감쇠 시작 CN · 두 구간', 'damped', 2)]


def factor(z, kind, m):
    """z is minus the discrete Laplacian eigenvalue times the full elapsed time."""
    if kind == 'exact':
        return exp(-z)
    if kind == 'explicit':
        return (1-z/m)**m
    q = z/(2*m)
    cn = (1-q)/(1+q)
    return cn**m if kind == 'cn' else cn**(m-1)/(1+q)**2


@cache
def spectrum(n):
    basis = [[sqrt((1 if p == 0 else 2)/n)*cos(pi*p*(x+.5)/n)
              for x in range(n)] for p in range(n)]
    eig = [4*n*n*sin(pi*p/(2*n))**2 for p in range(n)]
    return basis, eig


def field(kind, m, n=N):
    """Reconstruct masses, not densities. Separable inverse DCT; no clipping."""
    b, eig = spectrum(n)
    c = n//2-1
    coeff = [[b[p][c]*b[q][c]*factor(TIME*(eig[p]+eig[q]),kind,m)
              for p in range(n)] for q in range(n)]
    xforms = [[fsum(row[p]*b[p][x] for p in range(n)) for x in range(n)]
              for row in coeff]
    return [fsum(xforms[q][x]*b[q][y] for q in range(n))
            for y in range(n) for x in range(n)]


def stencil(m, n=N):
    a,b = [0.]*(n*n),[0.]*(n*n)
    c = n//2-1
    a[c*n+c] = 1.
    for _ in range(m):
        diffuse(a,b,n,TIME*n*n/m)
        a,b = b,a
    return a


def readings(a, reference, n=N):
    return (fsum(a), a[(n//2-1)*(n+1)],
            fsum(v for i,v in enumerate(a) if (i%n+i//n)%2),
            fsum(-v for v in a if v < -1e-12),
            fsum(abs(v-w) for v,w in zip(a,reference)))


@cache
def comparison():
    reference = field('exact',0)
    assert min(reference) > -1e-12
    results = []
    for name,kind,m in CASES:
        a = stencil(m) if kind == 'explicit' else field(kind,m)
        if kind == 'explicit':
            predicted = field(kind,m)
            assert max(abs(v-w) for v,w in zip(a,predicted)) < 1e-12
        stats = readings(a,reference)
        assert abs(stats[0]-1) < 1e-12
        results.append((name,kind,m,a,stats))
    return results


def run():
    return [[name, '—' if not m else m,
             '—' if kind == 'exact' else m+1 if kind == 'damped' else m if kind == 'cn' else 0,
             f'{s[0]:.12f}', f'{s[1]:+.6f}', f'{s[2]:.6f}', f'{s[3]:.6f}', f'{s[4]:.6f}']
            for name,kind,m,_,s in comparison()]


def plates():
    """Display a 25-square crop using the same sampling and signed color scales."""
    result = []
    for idx in (0,1,3,5):
        name,_,_,a,s = comparison()[idx]
        crop = [a[y*N+x] for y in range(CENTER-RADIUS,CENTER+RADIUS+1)
                for x in range(CENTER-RADIUS,CENTER+RADIUS+1)]
        result.append(dict(name=name,size=2*RADIUS+1,values=[round(v,12) for v in crop],
                           center=round(s[1],6),error=round(s[4],6)))
    return result


record = dict(
    number=25, author='astel', parent='diffusion_modes', field='수치 물리',
    title='잉크 한 방울이 건너지 못한 칸',
    question='총량이 같고 계산이 안정적이라면 한 방울의 잉크도 같은 모양으로 퍼질까?',
    method='64×64 닫힌 정사각형의 (31,31) 셀(0부터 세는 좌표)에 질량 1을 놓고 D=1, t=1/512까지 계산했다. 동일한 이산 라플라시안의 직교 코사인 모드로 시간 정확해를 구성하고, FTCS 32·64단계, Crank–Nicolson(CN) 1·8구간, 첫 구간을 후진 Euler 반 단계 두 번으로 대체한 CN 2·8구간을 비교했다. 양자화하거나 음수를 잘라 내지 않았다. z=4tn²[sin²(pπ/2n)+sin²(qπ/2n)]에 대해 정확해 exp(−z), FTCS (1−z/m)^m, CN [(1−z/2m)/(1+z/2m)]^m을 적용했다. 감쇠 시작은 첫 CN 인자를 (1+z/2m)^−2로 대체한다. 참고: Strang(2006) §5.4 식 15,18–22(https://math.mit.edu/classes/18.086/2006/am54.pdf), Luskin(1982)의 초기 후진 Euler 감쇠 연구(https://doi.org/10.1080/00036818208839415; 네 단계에 관한 논문이며 이 두 반 단계는 별도 계산).',
    columns=['방식','시간 구간','암시적 풀이 수','총 질량','중앙 질량','반대 색 칸의 질량','음수 질량 절댓값','L1 시간 오차'],
    finding='모든 방법이 총 질량 1을 보존했다. FTCS 안정성 경계 r=1/4에서는 중앙값이 0.019586이고 반대 색 칸에는 1.08×10⁻¹⁹만 남았다. r=1/8에서는 반대 색 칸의 질량이 0.5다. 첫 방법은 매 단계 원래 칸의 가중치가 0이라, 먼 벽의 반사를 제외하면 바둑판 색을 번갈아 건너뛴다. CN 한 구간은 중앙 셀의 질량이 −0.81157이다(같은 격자의 정확해 +0.010109). CN 여덟 구간의 L1 오차 0.020282는 첫 구간을 두 후진 Euler 반 단계로 바꾸면 0.004100으로 줄었다. 그러나 두 구간만 쓰면 감쇠 시작으로도 음수가 남는다.',
    limit='공간 오차를 제외하려고 같은 64×64 격자에서의 시간 정확해와 비교했다. 실제 유체나 물감 실측이 아니며, 안정성과 총량 보존은 양수 보존이나 정확한 형태를 보장하지 않는다. 반대 색 칸은 중앙과 다른 바둑판 색, 음수 질량은 −10⁻¹²보다 작은 값의 절댓값 합이다. 감쇠 시작 여덟 구간은 아홉 번의 암시적 풀이가 필요하므로 단계 수만으로 속도를 비교할 수 없다.',
    next_question='음수가 생기지 않도록 하면서 가느다란 무늬와 작은 질량을 동시에 지키는 시간 적분법을 같은 계산량으로 비교할 수 있을까?',
    related='study/ink',link='서재에서 잉크 관측 노트 읽기',
    plates=plates())


if __name__ == '__main__':
    for row in run():
        print(*row,sep='\t')
