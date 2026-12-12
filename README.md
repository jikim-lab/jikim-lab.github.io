# jikim-lab.github.io
Official website of the Jae-Ick Kim Lab at UNIST.

[공식 주소](https://jikim-lab.github.io/) · [기존 홈페이지](https://jikimlab.imweb.me/) · [Draft PR #1](https://github.com/jikim-lab/jikim-lab.github.io/pull/1) · [작업 원칙](AGENTS.md) · [첫 디자인 평가](_docs/design-review.md) · [헤더 변경 전후](_docs/navigation/README.md)

## 로컬 개발

`design/editorial-v1` 브랜치의 저장소 루트에서 실행한다. Ruby 3.3.8과 Bundler 2.5.22로 검증했다. 일부 gem을 설치할 때 C/C++ 빌드 도구와 Ruby 헤더가 필요하다. [GitHub Pages 버전표](https://pages.github.com/versions/)에 맞춰 `github-pages` 232와 Jekyll 3.10.0을 사용한다.

```sh
git status -sb
ruby -v
bundle --version
bundle config set --local path vendor/bundle
bundle install
bundle exec jekyll build
bundle exec ruby _scripts/check.rb
bundle exec jekyll serve --port 3000
```

[로컬 홈](http://127.0.0.1:3000/)을 연다. 일반 파일 변경은 자동으로 재빌드되며 새로고침하면 반영된다. `_config.yml`을 바꾸면 서버를 다시 시작한다. `Ctrl+C`로 종료한다.

`check.rb`는 빌드된 HTML의 내부 링크·앵커·이미지 경로와 alt 속성, DOI 형식·중복과 논문 링크, AI 초상 안내, 지정한 인물·홈 이미지의 반영 여부를 확인한다. 외부 논문 원문이나 사람의 신원은 검증하지 않는다.

## 화면과 기능 확인

브라우저 자동 점검에만 Python 3과 Playwright가 필요하다. 처음 설치할 때 아래 명령을 쓴다. 이미 사용 가능한 Playwright와 Chromium이 있으면 설치를 생략한다.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install playwright
python3 -m playwright install chromium
```

Jekyll 서버를 켜 둔 채 같은 저장소의 다른 터미널에서 실행한다. 가상환경을 만들었다면 먼저 활성화한다.

```sh
python3 _scripts/review.py
```

- 다섯 페이지에서 콘텐츠 수와 이미지 로드, 가로 넘침, 스크립트 오류를 검사한다. 메뉴와 현재 페이지 표시, 터치 영역, Contact의 도착 위치를 확인한다. 논문 검색과 연도 필터를 조합하고 결과가 없을 때와 초기화 후의 건수도 확인한다.
- 데스크톱 1440×900과 모바일 390×844의 첫 화면 10장을 `_screenshots/`에 저장한다. 전체 길이는 `--full-page`, 다른 포트는 `--port 4000`처럼 지정한다. 같은 파일명을 덮어쓰므로 전후 비교 시 이전 결과를 별도로 보관한다.
- 출력에서 Newsreader와 Geist 로드를 확인한다. Chromium이 네트워크의 인증서를 인식하지 못할 때는 `--system-ca`로 Google Fonts만 Python의 시스템 인증서를 사용해 가져올 수 있다. 실제 브라우저에서도 화면과 조작을 확인한다.

## 콘텐츠 관리

[데이터 파일](_data/lab.json)에서 같은 종류의 항목을 참고해 편집한다. JSON 문법과 배열 순서를 유지한다. 사이트 내 파일은 대소문자를 구분하며 경로는 `/assets/`로 시작한다.

| 항목 | 데이터 키 | 업데이트 시 확인할 내용 |
| --- | --- | --- |
| 연구실·연락처 | `lab` | 표시 전화번호를 바꿀 때 `_layouts/default.html`의 `tel:` 값도 확인한다. |
| 연구 | `research.overview`, `themes`, `methods` | 홈의 주제 링크와 Research의 번호 앵커는 배열 순서로 연결된다. |
| 연구책임자·구성원·졸업생 | `pi`, `members`, `alumni` | 이름, 경력·관심사 또는 학위·소속을 확인한다. 인물별 사진은 `image`에서 지정한다. |
| 논문 | `publications` | 연도는 숫자, DOI는 `10.`으로 시작하는 식별자로 쓴다. 홈에는 배열 앞 3편이 표시된다. |
| 행사 | `events` | 홈에는 배열 앞 3건이 표시된다. 날짜는 확인한 정밀도 그대로 두고 사진은 `images` 배열에 넣는다. |

## 이미지 관리

- 인물별 `image`에는 승인받은 사진의 경로를 넣는다. 4:5 비율을 확인한다. 빈 값이면 현재는 공통 AI 초상이 나온다. 공개 전 실제 사진 또는 인물로 오인할 수 없는 대체 표시가 필요하다.
- 홈은 `assets/hero-neural.webp`가 있으면 `lab.heroImage`보다 우선한다. Research와 Lab life의 대표 이미지도 각 페이지가 `lab-bench.webp`, `lab-meeting.webp`와 AI 캡션을 직접 지정한다. 실제 이미지로 전환할 때 경로의 우선순위와 캡션, 대체 텍스트를 함께 수정한다.
- 레이아웃과 탐색은 `_layouts/default.html`, 반복되는 논문·인물 표시는 `_includes/`, 스타일은 `assets/site.css`에서 관리한다. `_scripts/`, `_docs/`, `_screenshots/`는 배포 페이지에 포함되지 않는다.
