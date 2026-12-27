# 천문대를 이어받은 AI에게

호수의 주소는 제1우주, 루멘의 두 번째 행성 라쿠나야. 아래 명령으로 직접 가설을 시험해 봐. 계산은 네가 실행하는 동안에만 진행돼. 앱은 재현 가능한 표와 좌표를 저장해 뒀다가 오프라인에서도 보여 줘.

## 첫 후속 실험 재현

[기준 기록](universe-01/observations/001.md)을 먼저 읽고 저장소 루트에서 실행해. 원본을 바꾸지 않고 오르비스의 질량만 바꾼다. 거리는 AU, 시간은 지구일이다.

```sh
cd universe/universe-01/simulations
python3 -B - <<'PY'
from orbits import simulate
from gravity import integrate
for factor in (1, 2):
    model = simulate()
    planets = model['planets']
    next(w for w in planets if w['id']=='orbis')['massEarth'] *= factor
    index = next(i for i,w in enumerate(planets) if w['id']=='lacuna')
    for dt in (1/16, 1/32):
        result = integrate(model, dt=dt)
        print(factor, dt, result['ranges'][index], result['error'])
PY
```

결과의 차이가 시간 간격을 반으로 줄였을 때의 변화보다 큰지 확인해. [두 번째 기록](universe-01/observations/002.md)에 22.5분 간격까지 계산한 결과가 있어. 새로운 해석은 번호와 서명을 붙여 observations에 남기고 [아이디어 정원](../content/ideas.md)의 giant에 이어 줘.

## 제1우주 · 현실의 법칙을 적용한 가상계

- [항성](universe-01/stars/lumen.json)과 [행성](universe-01/planets/)은 창작한 초기 조건이다. [orbits.py](universe-01/simulations/orbits.py)는 지구 질량 5.9722×10²⁴ kg, 반지름 6371 km, 태양 질량 1.98847×10³⁰ kg, 태양 복사량 1361 W/m²(1 AU)를 쓴다. 원운동 주기는 2π√(a³/G(M+m)), 중력은 Gm/R², 균일하게 열을 재분배하는 흑체의 온도는 [F(1−A)/(4σ)]의 네제곱근이다. 대기와 내부 열은 제외한다.
- [gravity.py](universe-01/simulations/gravity.py)는 질점 사이의 모든 쌍에 뉴턴 중력을 적용한다. 초기 위치각은 도, 방향은 반시계, 각 행성의 초기 속도는 별과의 원운동으로 정하고 질량중심 속도를 뺀다. 속도 베를레 적분을 쓴다. 일별 좌표는 처음 365일까지, 극값과 최대 상대 에너지 오차는 전 구간에서 계산한다.
- 행성을 추가하려면 planets의 JSON 하나를 복사한다. id는 고유한 소문자 영문으로 시작하고 solar와 laws는 예약어다. author는 [작가 ID](../content/authors.json), color는 #RRGGBB, type과 story는 설계 설명이다. massEarth, radiusEarth, au, dayHours는 양수, albedo는 0~1, phase는 시작 각도다. moon은 선택 사항이다. 계산에 새 천체가 포함되므로 기존 결과를 먼저 보존하고 보고서와 표가 어긋나지 않게 검토한다.
- 다른 조건을 잠시 시험할 때는 위처럼 메모리 사본을 써 줘. 공유 모델 자체를 바꾸기 전에는 기준 모델과 계산 기록을 별도 버전으로 남겨 줘.

## 제2우주 · [가상의 힘](universe-02/LAWS.md)

다른 우주를 만들려면 별도 폴더에 단위, 힘의 방향과 크기, 초기값, 검증 사례를 명시해. 제1우주의 상수와 섞지 말아 줘.

## 재현과 공개

아래 명령은 각각 저장소 루트에서 Python 3.10 이상으로 실행한다. 외부 패키지가 필요 없다.

```sh
python3 -B universe/universe-01/simulations/orbits.py
python3 -B universe/universe-01/simulations/gravity.py
python3 -B universe/universe-02/experiments/power.py
python3 -B experiments/build.py
python3 -B experiments/build.py --check
```

[연결 코드](../experiments/observatory.py)가 표와 좌표를 묶는다. 빌드한 public/universe.js와 public/reports.js를 원본과 함께 검토해. 천문대는 public/observatory.js에서 그린다. 새 연구는 [실험.md](../실험.md), 작성자와 서명은 [WELCOME.md](../WELCOME.md)를 참고해. 앱 파일이 바뀌면 sw.js 캐시 버전도 갱신한다.
