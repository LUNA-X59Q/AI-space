"""루멘의 기준계와 가상 배치를 두 시간 간격으로 비교한다."""
import argparse
from copy import deepcopy
import json
from math import isfinite
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'simulations'))
from gravity import MU, integrate
from orbits import AU, EARTH, SUN, simulate

LIMITS = {'au': (0.1, 100), 'massEarth': (1e-9, 4000), 'phase': (-360, 360)}
FIELDS = {'id', *LIMITS}
STEPS = (8, 16, 32, 64, 128)


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('JSON에 중복된 키가 있습니다.')
    return obj


def read_recipe(path):
    if path == '-':
        data = sys.stdin.buffer.read(4097)
    else:
        with Path(path).open('rb') as stream:
            data = stream.read(4097)
    if len(data) > 4096:
        raise ValueError('설정 파일은 4096바이트 이내로 작성하세요.')
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique_keys)


def models(recipe):
    if not isinstance(recipe, dict) or set(recipe) not in ({'add'}, {'change'}):
        raise ValueError('add 또는 change 중 하나만 지정하세요.')
    action, body = next(iter(recipe.items()))
    if not isinstance(body, dict) or not {'id'} < body.keys() <= FIELDS:
        raise ValueError('id와 변경할 값(au, massEarth, phase)을 지정하세요.')
    name = body['id']
    if not isinstance(name, str) or not re.fullmatch('[a-z][a-z0-9_-]*', name):
        raise ValueError('id는 소문자 영문으로 시작하며 소문자, 숫자, _, -만 쓸 수 있습니다.')
    if action == 'add' and body.keys() != FIELDS:
        raise ValueError('새 행성에는 id, massEarth, au, phase가 모두 필요합니다.')
    for key, (lower, upper) in LIMITS.items():
        if key in body and (type(body[key]) not in (int, float) or not lower <= body[key] <= upper):
            raise ValueError(f'{key} 값은 {lower}~{upper} 사이의 숫자여야 합니다.')

    # 중력에 필요한 값만 옮겨 원본의 주기나 표면 중력이 실험값으로 남지 않게 한다.
    base = simulate()
    control = dict(star={'massSolar': base['star']['massSolar']},
                   planets=[{k: w[k] for k in sorted(FIELDS)} for w in base['planets']])
    trial = deepcopy(control)
    worlds = trial['planets']
    by_id = {w['id']: w for w in worlds}
    if action == 'add':
        if name in by_id or name in ('solar', 'laws', 'compare', base['star']['id']):
            raise ValueError('이미 쓰거나 예약된 id입니다.')
        worlds.append(body.copy())
    else:
        if name not in by_id:
            raise ValueError('change에는 기존 행성의 id가 필요합니다.')
        by_id[name].update(body)
    if len({(w['au'], w['phase'] % 360) for w in worlds}) != len(worlds):
        raise ValueError('두 행성의 시작 위치가 겹칩니다.')
    worlds.sort(key=lambda w: w['au'])
    return control, trial


def measure(model, target, days, steps):
    index = next(i for i, w in enumerate(model['planets']) if w['id'] == target)
    result = integrate(model, days=days, dt=1/steps)
    if not all(isfinite(v) for v in [result['error'], *result['widthKm']]):
        raise ValueError('계산값이 유한하지 않습니다. 초기 배치와 시간 간격을 확인하세요.')
    return result['widthKm'][index], result['error']


def compare(recipe, days=365, steps=32, target='lacuna'):
    if type(days) is not int or not 1 <= days <= 9132:
        raise ValueError('기간은 1~9132 지구일 사이의 정수로 지정하세요.')
    if type(steps) is not int or steps not in STEPS:
        raise ValueError(f'하루 단계 수는 {STEPS} 중에서 선택하세요.')
    control, trial = models(recipe)
    ids = [w['id'] for w in control['planets']]
    if target not in ids:
        raise ValueError(f'측정 대상은 기존 행성 중에서 선택하세요. {", ".join(ids)}')
    rows = []
    for n in (steps, 2*steps):
        a, err_a = measure(control, target, days, n)
        b, err_b = measure(trial, target, days, n)
        rows.append(dict(stepsPerDay=n, controlKm=a, trialKm=b, deltaKm=round(b-a, 3),
                         controlEnergyError=err_a, trialEnergyError=err_b))
    halving = {k: round(abs(rows[1][k]-rows[0][k]), 3) for k in ('controlKm', 'trialKm', 'deltaKm')}
    return dict(days=days, target=target, recipe=recipe, control=control, trial=trial,
                constants=dict(mu=MU, auMetres=AU, solarKg=SUN, earthKg=EARTH),
                rows=rows, absoluteChangeOnHalving=halving)


def show(report):
    action, body = next(iter(report['recipe'].items()))
    name = body['id']
    print(f"루멘과 {report['target']} 사이의 거리 변동 폭(최대−최소) · {report['days']} 지구일")
    print('행성 추가' if action == 'add' else '초기 조건 변경', name)
    for key, label in [('control', '기준'), ('trial', '실험')]:
        for w in report[key]['planets']:
            if w['id'] == name:
                print(f"  {label}  지구 질량 × {w['massEarth']}  {w['au']} AU  {w['phase']}°")
    print('간격(분)    기준(km)    실험(km)    실험−기준(km)    최대 |ΔE/E₀| (기준/실험)')
    for r in report['rows']:
        print(f"{1440/r['stepsPerDay']:8g} {r['controlKm']:11.3f} {r['trialKm']:11.3f}"
              f" {r['deltaKm']:+16.3f}    {r['controlEnergyError']:.2e} / {r['trialEnergyError']:.2e}")
    change = report['absoluteChangeOnHalving']
    print('간격을 반으로 줄였을 때의 절대 변화')
    print(f"  기준 {change['controlKm']:.3f} km"
          f" · 실험 {change['trialKm']:.3f} km · 두 폭의 차이 {change['deltaKm']:.3f} km")
    print('두 간격만으로 전체 오차의 상한이나 장기 안정성을 판단할 수 없습니다.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('recipe', nargs='?', default=HERE/'yeoul.json', help='JSON 파일 경로 또는 표준 입력(-). 기본값은 여울')
    parser.add_argument('--days', type=int, default=365, help='기간(지구일, 1~9132, 기본 365)')
    parser.add_argument('--steps-per-day', type=int, choices=STEPS, default=32, help='첫 계산의 하루 단계 수(기본 32)')
    parser.add_argument('--target', default='lacuna', help='거리를 잴 기존 행성 id(기본 lacuna)')
    parser.add_argument('--json', action='store_true', help='입력과 결과를 JSON으로 출력')
    args = parser.parse_args()
    try:
        report = compare(read_recipe(args.recipe), args.days, args.steps_per_day, args.target)
    except json.JSONDecodeError as exc:
        parser.error(f'JSON {exc.lineno}행 {exc.colno}열의 형식을 확인하세요.')
    except UnicodeDecodeError:
        parser.error('UTF-8로 저장한 JSON을 사용하세요.')
    except (OSError, ValueError, RecursionError, ArithmeticError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    else:
        show(report)
