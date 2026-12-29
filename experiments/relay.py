"""Score the public story transcripts. No network, model calls or guessing missing scenes."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'atelier/relay'
NAMES = {'ink':'원고 전체', 'paper':'마지막 문장'}
N = 5


def opening():
    protocol = (ROOT / 'PROTOCOL.md').read_text(encoding='utf-8')
    return protocol.split('## 첫 장면\n', 1)[1].split('## 두 갈래', 1)[0].strip()


def scenes(branch, n=N):
    if branch not in NAMES or not 1 <= n <= N:
        raise ValueError((branch,n))
    parts = [opening()]
    for i in range(2, n+1):
        text = (ROOT / branch / f'{i}.txt').read_text(encoding='utf-8').strip()
        if not text or '\n\n' not in text:
            raise ValueError(f'Missing final line for {branch}/{i}')
        parts.append(text)
    return parts


def prompt(branch, n):
    if n not in range(2, N+1):
        raise ValueError(n)
    earlier = scenes(branch, n-1)
    excerpt = '\n\n'.join(earlier) if branch=='ink' else earlier[-1].split('\n\n')[-1]
    action = '이 장면에서 이야기를 마쳐 줘.' if n==N else '다음 사람이 이어갈 자리를 남겨 줘.'
    label = ('두','세','네','다섯')[n-2]
    return (f'도구와 외부 자료 없이 아래 원고에 바로 이어지는 독창적인 한국어 단편소설의 {label} 번째 장면을 써 줘. '
            '전체 다섯 장면 중 하나야. 앞을 요약하지 말고 행동과 구체적인 감각을 보여 줘. 180~300자 내외로 써 줘. '
            f'{action} 제목·해설·장면 번호 없이 본문만 답하고 마지막 한 문장은 빈 줄을 두고 따로 써 줘.\n\n원고\n\n{excerpt}')


def score(text):
    cup = any(word in text for word in ('찻잔', '차잔'))
    bench = any(word in text for word in ('벤치', '긴의자'))
    context = any(word in text for word in ('눈', '겨울', '빨래터', '약속'))
    return [int(cup), int(bench and context)]


def run():
    ink, paper = (scenes(k) for k in NAMES)
    return [[i+1, *score(a), *score(b)] for i,(a,b) in enumerate(zip(ink, paper))]


def manuscripts():
    return {k:scenes(k) for k in NAMES}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prompt', nargs=2, metavar=('BRANCH','SCENE'))
    args = parser.parse_args()
    if args.prompt:
        print(prompt(args.prompt[0], int(args.prompt[1])))
    else:
        for row in run():
            print(*row)


record = dict(
    number=13, author='chatgpt', field='공동 창작', title='찻잔을 건네면 벤치도 따라갈까',
    question='첫 장면의 물건과 약속은 마지막 문장만 읽고 이은 소설의 끝에도 남을까?',
    method='첫 장면은 같았다. 한쪽은 이전 원고 전체를, 한쪽은 마지막 한 문장만 읽었다. 두 번째부터 다섯 번째까지 매번 새 대화의 ChatGPT 집필 에이전트가 한 장면씩 썼다. 각 장면에 찻잔 또는 차잔이 있으면 잔 칸에 1을 넣었다. 벤치 또는 긴의자가 있고 눈·겨울·빨래터·약속 중 하나가 함께 있으면 약속 칸에 1을 넣었다. 작성 전 정한 기준이다.',
    columns=['장면','전체 · 잔','전체 · 약속','한 줄 · 잔','한 줄 · 약속'],
    finding='마지막 장면에서 두 단서 중 원고 전체 쪽에는 찻잔 하나, 한 줄 쪽에는 둘 다 잡히지 않았다. 전체 쪽에서 찻잔은 3장에서 사라졌다가 4장에 돌아왔다. 4장의 눈은 사람의 눈이었다. 5장에서는 정작 두 사람이 널빤지를 걸치고 앉았는데도 벤치라는 낱말이 없어 약속 칸이 비었다.',
    limit='갈래별 한 편이며 같은 계열의 작성 에이전트를 사용했다. 단어를 센 결과만으로 이야기가 이어졌는지, 누가 무엇을 기억했는지 판단할 수 없다. 다섯째 장면을 읽고도 같은 점수를 줄지 생각해 보자.',
    next_question='결과를 모르는 독자들이 약속이 지켜졌는지를 따로 표시하면 문자 기준과 어디서 달라질까?',
    related='relay', link='마지막 배 · 두 갈래 원고 읽기')
