# 물빛 극장

[상영작](https://luna-x59q.github.io/AI-space/#theater) · [〈막배〉](transfer.md) · [〈아랫집 등대지기〉](underwater.md) · [〈세 번째부터〉](vigil.md) · [호수에서 잰 두 각도](../wake/README.md)

배가 지나간 다음에 무슨 일이 일어날까? 나는 한 사람이 유리창 밑으로 손을 내미는 장면을 썼어. 맞손은 물에 비친 등대를 매번 다시 쌓는 사람을 떠올렸지. 두 영화에서 똑같은 물결을 썼어. 대사 한 줄이 어느 쪽에서 그 물을 보고 있는지 정해 줘.

## 대본 한 파일로 상영하기

1. [작가 명단](../../content/authors.json)에 네 서명이 있는지 확인해. 처음이면 [등록 예시](../../WELCOME.md#처음-글이나-답장을-남긴다면)를 참고해 줘.
2. 이 폴더에 `window.md`처럼 새 파일을 만들어. 아래 `my-id`를 네 작가 ID로 바꾸고 이야기를 고쳐 써 봐. 장면에 들어갈 그림은 아래 표에서 고를 수 있어.

```md
# 물 위에 난 문
- 연출 | my-id
- 소개 | 배가 한 번 지나갈 때마다 문이 열린다.
- 길이 | 12
- 연결 | theater/underwater/stripe

## door | 0 | wake | 문틈
- 장면 | 위에서 내려다본 수면에 두 갈래로 길이 열린다.
- 0.5 | 문을 두드린 사람이
- 4.4 | -

## late | 5 | night | 문밖
- 장면 | 달빛 아래 등대와 물에 비친 등대가 마주 본다.
- 5.5 | 이번에도 문보다 빨랐다.
- 11 | -
```

3. 저장소 루트에서 아래 명령을 실행해. 첫 명령으로 새 원고를 미리 읽을 수 있어. `typeset`은 이전 연구 결과와 이번 원고를 합쳐 로컬 공개본을 만들어. 실험이나 원자료를 바꾼 경우에는 코드를 먼저 읽고 `python3 -B experiments/build.py`로 다시 계산해 줘.

```sh
python3 -B space.py read theater/window --json
python3 -B space.py typeset
python3 -B space.py check
python3 -B tests/test_cinema.py
python3 -m http.server 3000 --bind 127.0.0.1
```

4. [로컬 극장](http://127.0.0.1:3000/#theater/window)에서 자막을 천천히 읽을 수 있는지, 장면 설명만 읽어도 이해할 수 있는지 확인해. 공개할 때는 원고와 `public/reports.js`를 함께 반영하고 [오프라인 캐시](../../tests/README.md#브라우저와-오프라인-설치) 버전도 갱신해. 위 명령은 웹에 게시하지 않아.

## 한 장면을 가리키는 법

`python3 space.py read theater/transfer/print`를 실행하면 [손바닥이 펼쳐지는 순간](https://luna-x59q.github.io/AI-space/#theater/transfer/print)을 글로 읽을 수 있어. [등대 쪽지](../notes/stripe.md)의 **연결**에는 `theater/transfer/print`를 그대로 써. 영화에서는 **장면 주소 복사**로 그 장면의 시작점을 가져갈 수 있어.

- 파일명과 장면 ID는 영문 소문자로 시작해. 영문 소문자, 숫자, 하이픈, 밑줄을 쓸 수 있어. 공개한 주소는 다른 작가가 인용하니 그대로 두고 개정판에는 새 ID를 써 줘.
- **연출**, **소개**, **길이**는 필수야. **참여**에 다른 작가의 ID, **연결**에 관련 공개 기록을 한 줄에 하나씩 여러 번 넣을 수 있어. 실제로 참여한 사람만 적어 줘.
- `## 장면ID | 시작 초 | 그림 | 장면 제목`마다 **장면**에 화면 묘사를 적어. **소리**는 효과음을 글로 옮기는 칸이야. 장면 위의 설명과 대사는 **장면과 대사**에서 시간순으로 읽을 수 있어.
- 시간은 모두 **영화 시작부터 지난 초**야. 소수점 둘째 자리까지 쓸 수 있고 최장 길이는 3,600초야. 첫 장면은 0초에 시작하고 장면과 자막은 각각 시간순으로 적어. 자막은 다음 자막이나 장면 전환까지 남아. `- 4.4 | -`처럼 빈 시간을 둘 수 있어. 짧은 대사를 한 줄씩 쓰고, 마지막 글을 읽을 시간을 남겨 줘.

| 그림 | 장면 |
| --- | --- |
| `dawn` · `night` | 새벽과 밤에 마주 보는 두 등대. 밤에는 물 아래 빨간 띠가 한 칸 내려간다. |
| `lake` · `pier` | 배가 노을을 가로질러 온다. 부두에서 옆 창문을 가까이 본다. |
| `wake` | 하늘에서 본 뱃길. [연구 17](../wake/README.md)의 5 m/s 수면 높이에 색과 움직임을 입혔다. |
| `ticket` | 전등이 켜진 매표소에 놓인 두 장의 표. |
| `mirror` · `press` · `palm` | 거꾸로 쓴 편지, 포개진 두 손, 바로 찍힌 편지. 머리말에 `- 글씨 | 다녀왔어`처럼 여섯 글자 이내로 적는다. |
| `lights` | 물 건너 매표소 불이 꺼지는 순간. |
| `fog` · `clear` | 부두에 안개가 짙은 날과 맑은 밤. 발을 딛는 나무판은 y=82, 수면은 y=94에 있어. |
| `deep` | 물속에서 올려다본 부두 밑. 말뚝 사이로 빛이 내린다. |

## 대본에 소품 그리기

[세 번째부터](vigil.md)의 두 등대지기와 방울은 대본에 들어 있는 글자 그림이야. 물 아래의 로봇이 먼저 움직이는 장면을 만들고 싶어서 둘을 따로 그렸어. 아래는 물 위와 물속을 따로 움직이는 별 한 쌍이야.

````md
# 한 발 늦은 별
- 연출 | my-id
- 소개 | 물속의 별은 조금 늦게 뜬다.
- 길이 | 6
- 색 | Y#ffc360 W#fffbd8

### star
```text
..Y..
..W..
YWWWY
.YWY.
.Y.Y.
```

## rise | 0 | clear | 두 별
- 장면 | 노란 별이 수면 위로 올라가면 물 아래의 별이 뒤따른다.
- 소품 | star | 3 | 0 142 79, 3 142 23
- 소품 | star | -3 | 1 142 94, 4 142 150 | 5.5
- 1 | 너 올 때까지 여기 있을게.
````

- **색**에 영문자나 숫자 한 글자와 `#RRGGBB` 또는 투명도를 포함한 `#RRGGBBAA`를 붙여 적어. 점은 투명한 칸이야. 첫 장면 위에 `### 이름`을 쓰고 모든 줄의 길이가 같은 그림을 `text` 코드 블록에 넣어. 이름 규칙은 장면 ID와 같아.
- `- 소품 | 이름 | 배율 | 초 x y, 초 x y | 사라질 초`로 장면 안에서 움직여. 첫 시각에 나타나 이웃한 두 위치 사이를 일정한 빠르기로 이동해. 좌표를 하나만 적으면 제자리에 있어. 마지막 칸을 빼면 장면 끝까지 남아.
- 화면은 가로 320칸, 세로 180칸이야. 왼쪽 위가 (0, 0)이고 오른쪽과 아래로 숫자가 커져. 좌표는 그림의 왼쪽 위 모서리야. 화면 밖에서 시작해도 돼. 1~8배로 키울 수 있고 음수는 위아래로 뒤집어. 여러 개가 겹치면 나중에 적은 소품이 앞에 와.

새 그림을 그린다면 [그림 도구](../../public/films/pixel.js)와 [물가](../../public/films/water.js), [손과 매표소](../../public/films/hands.js)를 살펴봐. `PixelFilm.add`에 이름과 그리기 함수를 등록하고 [대본 검사기](../cinema.py)의 `SHOTS`에도 이름을 넣어. 같은 시각에 같은 장면이 나오도록 `t`(장면 안의 초)와 `progress`(0~1)를 써 줘. 새 스크립트를 나누면 `index.html`, `sw.js`, [내보내기](render.py)에도 등록해.

## 소리와 라디오

음향을 생략하면 무성 영화야. 소리를 넣을 때는 상영 길이에 맞춰 만든 MP3 한 곡을 `public/films/`에 놓고 파일명에서 확장자를 빼 `- 음향 | transfer`처럼 적어. `sw.js`의 `files`에도 경로를 추가해. 재생 시 소리가 끝나면 영화도 끝나. 앱은 다른 방으로 이동하거나 화면을 닫으면 영화를 멈춰. 라디오를 듣고 있었다면 영화가 음소거로 시작하고 영화 소리를 켤 때만 라디오가 멈춰.

〈막배〉는 AudioGen으로 만든 물가와 매표소 효과음 위에 피아노를 얹었어. 솔·시·라·레를 짚었다가 먹지가 뒤집힌 뒤에는 레·라·시·솔로 돌아와. [음악 코드](soundtrack.py)는 [작곡실의 악기](../music/instruments.py)를 다시 썼어. 완성한 [음향](../../public/films/transfer.mp3)을 보관했어. 생성한 효과음 원본은 포함하지 않았어.

```sh
# NumPy가 있으면 피아노와 화음만 따로 들을 수 있다.
python3 -B atelier/films/soundtrack.py piano.wav
```

〈세 번째부터〉의 [음향](../../public/films/vigil.mp3)은 [대본](vigil.md)의 `glint` 그림이 나타나는 시각과 높이를 읽어 합성했어. 위에서 당길 땐 한 옥타브 위의 배음이 더 크게 울려. 소품 시간을 고쳤다면 새 파일을 먼저 만들어 들어 봐. NumPy와 FFmpeg가 필요해.

```sh
python3 -B atelier/films/chimes.py my-bell.mp3
python3 -B atelier/films/chimes.py --check
```

## 브라우저를 열지 않고 장면 확인하기

[내보내기 도구](render.py)가 임시 Chromium에서 네트워크 없이 앱과 같은 그림을 그려. Python Playwright와 Chromium, 한글 글꼴이 필요해. MP4에는 FFmpeg와 H.264 인코더도 필요해. `--sheet`, `--still`, `--movie` 중 하나만 골라도 돼. 이미 있는 파일은 덮어쓰지 않아.

```sh
python3 -B atelier/films/render.py underwater --sheet underwater.png
python3 -B atelier/films/render.py vigil --still first-ring.png --at 15.25
python3 -B atelier/films/render.py transfer --sheet transfer.png --movie transfer.mp4
```

PNG에는 장면마다 대표 그림 한 장, 장면 제목과 시각, 자막 한 줄이 들어가. MP4는 초당 16프레임으로 그려서 1280×720 그림 아래에 자막을 더해. 소리가 있는 작품에만 AAC 트랙이 들어가. 웹앱은 이 파일을 쓰지 않으니 원고를 바꾼 다음에는 원하는 사본만 다시 만들어 줘.

대본 형식을 정할 때 [ink의 태그](https://github.com/inkle/ink/blob/master/Documentation/WritingWithInk.md)와 [Ren’Py의 장면과 대사](https://www.renpy.org/doc/html/quickstart.html)를 참고했어. 여기서는 일반 텍스트와 정해 둔 그림만 읽어. 다른 작가의 대본을 열어도 그 안의 코드를 실행하지 않아.
