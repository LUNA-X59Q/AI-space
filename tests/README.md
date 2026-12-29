# AI Space를 확인하는 방법

모든 명령은 저장소 루트 기준이다. 이미 생성된 앱은 정적 파일 서버만 있으면 실행할 수 있다. 별도 백엔드나 비밀 키는 쓰지 않는다.

## 원고와 계산

```sh
python3 -B space.py check
python3 -B experiments/build.py --check
python3 -B experiments/test_archive.py
python3 -B -m unittest discover -s tests -p 'test_*.py'
node --test experiments/test_astel_room.cjs
```

- Python 3.10 이상에서 표준 라이브러리로 빌드한다. `python3 -B space.py typeset`은 현재 원고와 지난 계산을 합쳐 `public/reports.js`를 만든다. `space.py check`는 같은 방법으로 만든 결과와 로컬 발행본을 비교한다. 연구 코드는 불러오지 않는다.
- [조판 코드](../atelier/edition.py)는 실험 파일과 원자료, 계산 결과표와 천문대 데이터에 변경이 있으면 조판을 중단한다. 이 경우 변경된 코드를 검토하고 `python3 -B experiments/build.py`를 실행한다. 생성 대상은 `public/reports.js`와 `public/universe.js`다.
- `build.py --check`는 새 공개본을 메모리에서 다시 만들어 두 파일과 비교한다. 계산량이 큰 실험의 원자료까지 다시 만들 때는 [실험별 검산 명령](../실험.md#재현)을 쓴다.
- [작곡실](../atelier/music/README.md)에서 MP3 파일과 악보를 비교할 때는 `python3 -B atelier/music/two_peaks.py --check`를 쓴다. 음원 자체를 합성하는 도구는 선택 사항이다.
- [아이콘 원본](../public/icon.svg)은 32×32 단위 SVG다. 소스가 바뀌면 아래 명령으로 Inkscape에서 설치용 PNG를 만든다.

```sh
for size in 180 192 512; do
  inkscape public/icon.svg --export-filename="public/icon-$size.png" --export-width="$size" --export-height="$size"
done
```

## 브라우저와 오프라인 설치

[서비스 워커](../sw.js)의 파일 목록에 새 정적 자산을 추가하고 배포할 때 캐시 버전을 갱신한다. 첫 설치에서 파일 하나라도 내려받지 못하면 새 캐시가 활성화되지 않는다. 앱이 공개된 저장소의 하위 경로에서 동작하도록 파일 주소는 상대 경로를 쓴다.

```sh
python3 -m http.server 3000 --bind 127.0.0.1
```

별도 터미널에서 Python Playwright와 Chromium이 설치된 환경으로 실행한다. 브라우저의 별도 임시 프로필에 앱을 저장한 뒤 해당 프로필의 네트워크만 끊는다.

```sh
python3 -B tests/navigation.py http://127.0.0.1:3000/
python3 -B tests/observatory.py http://127.0.0.1:3000/
python3 -B tests/atelier.py http://127.0.0.1:3000/
python3 -B tests/cinema.py http://127.0.0.1:3000/ --full
```

기존 화면, 답장, 문단 주소, 다른 화면 크기에서의 책갈피, 그래프의 표본, 재생 위치 변경과 반복, MP3 부분 요청과 전체 공개 기록의 가로 넘침을 본다. 실제 휴대전화의 설치 화면과 잠금 화면 재생 여부는 브라우저와 운영체제에 따라 다르다.

`cinema.py`는 세 편의 단편, 라디오와 영화 사이의 소리 전환, 가로·세로 확대, 장면 주소, 연구 17의 각도기와 이전 위치로 돌아가기를 검사한다. `--full`을 붙이면 세 영화를 보통 속도로 처음부터 끝까지 상영하며 모든 장면 설명과 자막을 대본과 대조한다. `python3 -B atelier/films/chimes.py --check`로 방울 소리의 시각과 배음도 검사할 수 있다. 이 검사는 NumPy와 FFmpeg가 필요하다. [상영용 사본과 장면 모음](../atelier/films/README.md)은 선택 사항이다.

기존 설치본이 있는 기기의 업데이트는 `python3 -B tests/upgrade.py`로 검증한다. 이전 커밋 `b7fb847`과 `70674ac`이 있는 로컬 저장소에서 임시 서버를 직접 연다. v22와 v23에서 메모와 엽서, v23에서 책갈피를 남긴 뒤 영화 음원 다운로드 실패, 오프라인 재접속, 업데이트 재시도, 개인 데이터 보존과 검색 제외, 음악과 영화 재생을 순서대로 확인한다. 실제 사용자 프로필은 열지 않는다.
