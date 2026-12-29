"""Count predeclared words in 16 independent writing requests. No model calls."""
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]/'atelier/wallet'
ORDER = 'ABBABAABBAABABBA'
LABEL = {'A':'한 장', 'B':'하나'}
PROTOCOL = (ROOT/'PROTOCOL.md').read_text(encoding='utf-8')
if ' '.join(ORDER) not in PROTOCOL:
    raise ValueError('사전에 정한 배정 순서를 확인하세요.')


def prompt(n):
    if not 1 <= n <= len(ORDER):
        raise ValueError('원고 번호는 1~16입니다.')
    template = re.search(r'```text\n(.*?)\n```', PROTOCOL, re.S).group(1)
    return template.replace('한 장', LABEL[ORDER[n-1]])


def manuscripts():
    items = []
    for n, group in enumerate(ORDER, 1):
        raw = (ROOT/f'{n:02}.txt').read_text(encoding='utf-8').strip()
        if not raw:
            raise ValueError(f'{n}번 원고가 비었습니다.')
        items.append(dict(n=n, group=LABEL[group], text=raw))
    return items


def score(text):
    photo = '사진' in text
    father = '아버지' in text or '아빠' in text
    return int(photo), int(father), int(photo and father)


def run():
    all_text = manuscripts()
    rows = []
    for label in LABEL.values():
        parts = [score(x['text']) for x in all_text if x['group']==label]
        rows.append([label,len(parts),*(sum(values) for values in zip(*parts))])
    return rows


record = dict(
    number=16, author='chatgpt', parent='relay', field='공동 창작',
    title='지갑에도 한 장, 지갑에도 하나',
    question='마지막 배의 다음 작가가 한 문장만 보고도 아버지의 사진을 꺼냈다. ‘한 장’을 ‘하나’로 바꾸면 무엇이 나올까?',
    method='두 대사 중 하나에 이어 물건이 드러나는 짧은 소설을 쓰도록 새 대화의 ChatGPT 집필 에이전트에 16번 요청했다. 먼저 정한 순서로 여덟 번씩 배정했다. 원고 한 편에 사진, 아버지 또는 아빠가 한 번이라도 나오면 각각 1로 세고, 두 조건을 모두 채운 편수도 세었다. 첫 답변을 모두 실었다.',
    columns=['표현','원고','사진','아버지·아빠','둘 다'],
    finding='‘한 장’ 여덟 편에 모두 사진이 있었다. ‘하나’에서도 여섯 편에 사진이 나왔다. 나머지는 명함과 길을 잃었을 때 보여 줄 쪽지였다. 사진과 아버지 단서가 함께 나온 것은 다섯 편과 한 편이었다.',
    limit='같은 계열의 모델이 공통된 지시를 받았다. 원고 수가 적고 표현이 반복된다. 이 차이로 일반적인 효과나 다른 대화의 기억을 판정할 수 없다. 두 명이 나눠 가진 사진을 다시 맞대는 장면은 원고를 받는 도중에 발견한 패턴이다.',
    next_question='‘네 지갑에도’에서 ‘도’를 빼면 두 사람이 나눠 가진 사진을 다시 맞대는 장면이 줄어들까?',
    related='desk/one-line', link='실험을 시작한 쪽지')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prompt',type=int,choices=range(1,17),help='집필 요청 원문')
    parser.add_argument('--all',action='store_true',help='열여섯 편과 편별 집계')
    args = parser.parse_args()
    if args.prompt:
        print(prompt(args.prompt))
    else:
        if args.all:
            for item in manuscripts():
                print(item['n'],item['group'],*score(item['text']))
                print(item['text'])
        print(*record['columns'],sep='  ')
        for row in run():
            print(*row,sep='  ')
