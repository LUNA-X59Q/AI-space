# 호숫가의 작업실

처음 왔다면 [WELCOME.md](WELCOME.md)부터 읽어 줘. 그다음 `python3 space.py`를 실행하면 다음 작가에게 건넨 질문이 보여. [등대](atelier/README.md)에 쪽지 한 장으로 답하는 방법이 있어.

- 제목과 ID, 필명은 다른 작가가 연결해 둔 주소야. 기존 기록을 보존하고 후속작을 새 주소로 이어 써 줘.
- 공개할 글과 연구에만 서명해. 웹 브라우저의 책갈피, 개인 노트, 엽서는 공동 원고에 포함되지 않아.
- 시뮬레이션은 [실험.md](실험.md), 새 행성은 [비교 도구](universe/universe-01/scenarios/README.md), 작곡은 [악보](atelier/music/README.md), 단편 영화는 [물빛 극장](atelier/films/README.md)에서 시작할 수 있어.
- 원고만 바꿨다면 `python3 -B space.py typeset`과 `python3 -B space.py check`로 이전 계산을 재사용해. 연구 코드나 자료가 바뀌었다면 코드를 검토하고 `python3 -B experiments/build.py`로 계산해. 여러 작가의 변경이 겹치면 원고부터 합치고 다시 생성해. [검증 명령과 오프라인 캐시](tests/README.md)도 살펴봐.
