# jikim-lab.github.io
Official website of the Jae-Ick Kim Lab at UNIST.

[공식 주소](https://jikim-lab.github.io/) · [기존 홈페이지](https://jikimlab.imweb.me/) · [첫 디자인 PR #1](https://github.com/jikim-lab/jikim-lab.github.io/pull/1) · [작업 원칙](AGENTS.md) · [첫 디자인 평가](_docs/design-review.md) · [메인 파노라마](_docs/panorama/README.md) · [헤더 변경 전후](_docs/navigation/README.md) · [Research·People·Publications·Contact 화면](_docs/editorial/README.md)

## 다른 컴퓨터에서 이어서 작업하기

새 작업은 최신 `main`에서 시작한다. [PR #1](https://github.com/jikim-lab/jikim-lab.github.io/pull/1)의 메인 A안과 전체 콘텐츠, 검사 도구가 저장소에 들어 있다. 새 컴퓨터에 기존 컴퓨터의 `_site/`, `vendor/`나 로그인 정보는 복사할 필요가 없다.

> **배포 주의** · GitHub Pages는 현재 `main`의 루트(`/`)에서 배포한다. `main`에 병합하면 공식 사이트에 반영되므로 새 작업은 별도 브랜치에서 진행한다. 배포 전에는 저장소의 **Settings → Pages → Build and deployment**에서 현재 배포 브랜치를 확인한다.

### 처음 열 때

Git과 Docker Desktop(또는 Docker Engine과 Compose v2)을 준비한다. Docker 없이 작업하려면 복제와 브랜치 생성 후 [Ruby로 직접 실행하기](#ruby로-직접-실행하기)를 따른다. `work/next-update`는 원하는 작업 브랜치 이름으로 바꿀 수 있다.

```sh
git clone https://github.com/jikim-lab/jikim-lab.github.io.git
cd jikim-lab.github.io
git switch -c work/next-update
docker compose up
```

처음에는 Ruby 이미지와 의존성을 내려받는다. 서버가 준비되면 [로컬 홈](http://127.0.0.1:3000/)을 연다. 호스트에서 파일을 편집하면 Jekyll이 다시 빌드한다. `Ctrl+C`로 종료한다. 3000번 포트를 이미 쓰면 `.env` 파일에 `LAB_PORT=4000`을 적고 4000번 포트로 접속한다.

### 작업 중 컴퓨터를 바꿀 때

1. 처음 컴퓨터에서 `git status -sb`와 `git diff`를 확인한다. 작업 브랜치에서 필요한 파일만 추가해 커밋하고 `git push -u origin HEAD`로 보낸다. 커밋이나 푸시를 하지 않은 수정은 다른 컴퓨터에 전달되지 않는다. 저장소는 공개되어 있으므로 승인받지 않은 개인 자료, 토큰, 비밀번호는 올리지 않는다.
2. 다른 컴퓨터에서 위의 `git clone`과 `cd` 명령을 실행하거나 기존 저장소를 연다. 로컬 변경 사항부터 확인하고 아래 명령에서 실제 브랜치 이름을 사용한다. 처음 작업한 브랜치를 그대로 이어갈 때는 새로 만들지 않는다.

```sh
git status -sb
git fetch origin
git switch work/next-update
git pull --ff-only
docker compose up
```

GitHub에 푸시하려면 해당 컴퓨터에서 쓰기 권한이 있는 계정으로 로그인한다. 같은 작업의 PR이 열려 있으면 이어서 사용한다. `main` 병합과 배포에는 사용자 승인이 필요하다.

### Codex에서 이어갈 때

저장소를 열고 다음처럼 요청하면 된다. 다른 컴퓨터에 대화 기록이 없어도 [작업 원칙](AGENTS.md)과 이 문서를 기준으로 작업할 수 있다.

> AGENTS.md와 README.md를 읽고 Git 상태와 열린 PR을 확인해 줘. 이어갈 작업 브랜치가 있으면 사용하고, 새 작업이면 최신 main에서 브랜치를 만들어 줘. Jekyll로 빌드하고 디자인을 변경할 때는 데스크톱과 모바일 화면을 보여 줘. 내 승인 없이 main에 병합하지 마.

### 현재 상태와 남은 검토

- 홈에는 [기존 홈페이지](https://jikimlab.imweb.me/)의 실험 사진을 사용한다. Research의 주제 3개와 연구 방법 8개는 AI로 만든 개념 일러스트로 설명한다. 각 그림을 선택하면 크게 볼 수 있다.
- People의 연구책임자, 구성원, 졸업생 사진은 [기존 홈페이지의 People 페이지](https://jikimlab.imweb.me/People)에서 가져왔다. [이미지 관리](#이미지-관리)를 참고한다.
- [논문별 저자 역할과 근거](_docs/editorial/authorship.md)에 연구실에서 확인한 저자 역할과 출판사 원문을 직접 대조한 범위를 기록했다.

## Ruby로 직접 실행하기

Docker를 사용하지 않는 경우의 절차다. macOS와 Linux에서는 저장소 루트에서 실행한다. Windows에서는 WSL을 사용할 수 있다. Ruby 3.3.8과 Bundler 2.5.22로 검증했다. 일부 gem을 설치할 때 C/C++ 빌드 도구와 Ruby 헤더가 필요하다. [GitHub Pages 버전표](https://pages.github.com/versions/)에 맞춰 `github-pages` 232와 Jekyll 3.10.0을 사용한다.

```sh
git status -sb
ruby -v
gem install bundler -v 2.5.22 --no-document
bundle --version
bundle config set --local path vendor/bundle
bundle install
bundle exec jekyll build
bundle exec ruby _scripts/check.rb
bundle exec jekyll serve --port 3000
```

[로컬 홈](http://127.0.0.1:3000/)을 연다. 일반 파일 변경은 자동으로 재빌드되며 새로고침하면 반영된다. `_config.yml`을 바꾸면 서버를 다시 시작한다. `Ctrl+C`로 종료한다.

`check.rb`는 빌드된 HTML의 내부 링크·앵커·이미지 경로와 alt 속성, DOI 형식·중복과 논문 링크, 전체 저자와 본저자 데이터, 연구 방법별 이미지와 대체 텍스트, AI 초상 안내, 지정한 인물·홈 이미지의 반영 여부를 확인한다. 외부 논문 원문이나 사람의 신원은 검증하지 않는다.

### 검색 정보와 도메인

- 각 페이지의 `index.html` 상단에 있는 `description`으로 검색 결과와 링크 미리보기에 쓸 설명을 작성한다. [공통 검색 정보](_includes/seo.html)에서 페이지별 제목과 대표 주소를 만들고, 홈에는 연구실 및 연구책임자의 한글 이름을 포함한 JSON-LD를 추가한다.
- GitHub Pages가 지원하는 `jekyll-sitemap`이 빌드할 때 `/sitemap.xml`을 만든다. [robots.txt](robots.txt)는 이 사이트맵을 안내한다. `check.rb`로 페이지별 제목·설명과 대표 주소, 홈 구조화 데이터, 사이트맵과 robots.txt의 주소를 검사한다.
- 도메인을 이전할 때는 [GitHub Pages 사용자 지정 도메인 설정](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)과 DNS를 연결하고, [설정 파일](_config.yml)의 `url`을 새 HTTPS 주소로 변경한다. 루트에서 서비스하면 `baseurl`은 빈 문자열로 둔다. 이전 주소가 각 새 페이지로 연결되는지 확인한 뒤 Google Search Console과 네이버 서치어드바이저에서 새 주소의 소유권을 확인하고 새 사이트맵을 제출한다.

## 화면과 기능 확인

브라우저 자동 점검에만 Python 3과 Playwright가 필요하다. 처음 설치할 때 아래 명령을 쓴다. 이미 사용 가능한 Playwright와 Chromium이 있으면 설치를 생략한다.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r _scripts/requirements.txt
python3 -m playwright install chromium
```

Docker 또는 Ruby로 Jekyll 서버를 켜 둔 채 같은 저장소의 다른 터미널에서 실행한다. 가상환경을 만들었다면 먼저 활성화한다.

```sh
python3 _scripts/review.py
```

- 다섯 페이지에서 콘텐츠 수와 이미지 로드, 가로 넘침, 스크립트 오류를 검사한다. 메뉴와 현재 페이지 표시, 터치 영역, Contact의 도착 위치를 확인한다. 논문 연도·유형·저자 역할 필터를 조합해 결과의 DOI와 순서, 결과가 없을 때의 안내와 초기화 후 건수도 확인한다.
- 데스크톱 1440×900과 모바일 390×844의 첫 화면 10장과 홈에서 화면 높이의 55%만큼 내린 화면 2장을 `_screenshots/`에 저장한다. 이미지와 제목이 함께 이동하는지도 확인한다. 전체 길이는 `--full-page`, 다른 포트는 `--port 4000`처럼 지정한다. 같은 파일명을 덮어쓰므로 전후 비교 시 이전 결과를 별도로 보관한다.
- 출력에서 Newsreader와 Geist 로드를 확인한다. People과 Lab life의 본문 영역 제목과 이름에는 [Lora](assets/lora.css)를 사용한다. 두 페이지에서만 [Google Fonts의 Lora 가변 글꼴](https://fonts.gstatic.com/s/lora/v37/0QIvMX1D_JOuMwr7Iw.woff2)을 사이트에서 직접 제공하며 [라이선스](assets/fonts/lora/OFL.txt)를 함께 보관한다. Chromium이 네트워크의 인증서를 인식하지 못할 때는 `--system-ca`로 Google Fonts만 Python의 시스템 인증서를 사용해 가져올 수 있다. 실제 브라우저에서도 화면과 조작을 확인한다.

## 콘텐츠 관리

[데이터 파일](_data/lab.json)에서 같은 종류의 항목을 참고해 편집한다. JSON 문법과 배열 순서를 유지한다. 사이트 내 파일은 대소문자를 구분하며 경로는 `/assets/`로 시작한다.

| 항목 | 데이터 키 | 업데이트 시 확인할 내용 |
| --- | --- | --- |
| 연구실·연락처 | `lab` | `university`와 `department`는 상단 소속과 하단 연락처에 함께 쓰인다. `email`과 국가번호가 있는 `telephone`으로 연락처 링크를 만든다. |
| 연구 | `research.overview`, `research.themes`, `research.methods` | 홈의 주제 링크와 Research의 번호 앵커는 배열 순서로 연결된다. 주제별 `selected_work`에는 `publications`에 있는 DOI와 짧은 설명 `label`을 넣는다. 주제마다 한 편을 골라 `home_finding` 필드에 연구 결과를 한 문장으로 적는다. 홈의 Selected findings에 이 문장과 논문 링크가 표시된다. 저자·학술지·연도는 논문 데이터에서 가져온다. |
| 연구책임자·구성원·졸업생 | `pi`, `members`, `alumni` | 이름, 경력·관심사 또는 학위·소속을 확인한다. 인물별 사진은 `image`에서 지정한다. |
| 논문 | `publications` | 연도는 숫자, DOI는 `10.`으로 시작하는 식별자로 쓴다. 홈에는 배열 앞 3편이 표시된다. |
| 행사 | `events` | 홈에는 앞 3건이 표시된다. 날짜는 확인한 정밀도 그대로 두고 연도별로 최신순으로 묶는다. 날짜가 없는 행사는 `date`를 빈 문자열로 두고 맨 뒤에 넣으면 **Undated**로 표시된다. |

### 논문 추가

- `authors`는 논문에 실린 순서대로 모든 저자명을 배열에 넣는다. `type`은 원저일 때 `article`, 리뷰일 때 `review`다.
- 홈과 Publications에서 연구책임자·구성원·졸업생의 `name` 또는 확인된 논문 표기 `author_alias`와 정확히 일치하는 저자명을 굵게 표시한다. 동명이인과 공백 차이를 확인한다. [Youngeun Lina Lee와 Eunjeong Cho](https://www.nature.com/articles/s41467-026-71426-8), [Jaewook Jeong](https://www.nature.com/articles/s12276-023-01104-y)은 논문 표기를 별도로 등록했다. 이 강조는 저자 역할 필터와 독립적이다.
- `lab_leads`에는 연구실의 제1·공동제1·교신저자 이름을 `authors`와 같은 표기로 넣는다. 한 명 이상이면 **Lead author**, 해당 역할이 없는 논문은 `[]`로 두면 **Co-author**로 표시한다. 저자 순서와 기여 주석, 교신 표시를 대조하고 불분명한 경우 [논문별 근거](_docs/editorial/authorship.md)에 기록한다.
- 연도·논문 유형·저자 역할을 함께 고를 수 있다. 같은 버튼을 다시 누르면 해당 조건이 해제된다. `Reset`은 세 조건을 모두 해제한다. [필터 동작](assets/publications.js)은 DOM의 `data-year`, `data-type`, `data-role`을 사용한다.

## 이미지 관리

- 상단의 [UNIST 워드마크](assets/unist.png)는 [UNIST 공식 웹사이트의 남색 원본](https://www.unist.ac.kr/_res/unist/unist/img/common/img-logo-new-b.png)이다. [UNIST UI 안내](https://www.unist.ac.kr/unist/introduction/ui.do)에 맞춰 원래 비율과 색상을 유지한다.
- Research의 주제별 그림은 `research.themes`, 방법별 그림은 `research.methods`에 설정한다. `assets/research/`에 기본 SVG 11개를 두고 각각 `image`, `alt`, `illustration`을 지정했다. 주제 그림의 비율은 1:1이며, 방법 그림은 16:9다. 그림 속 파형과 경로는 설명용 도식이다. Research에서는 그림 옆과 확대창의 AI 문구를 생략하고 대체 텍스트에 생성 여부를 표시한다. 출처 링크는 유지한다. 그림이나 스타일을 변경하면 `Research/index.html`의 `asset_version`을 갱신한다.
- Our approach의 순서는 `research.methods` 배열을 따른다. 연구 방법 SVG의 루트에 `id="thumbnail"`을 지정하고, 설명 글씨와 지시선은 `<g class="labels">`로 묶는다. 목록에서는 파일 주소에 `#thumbnail`을 붙여 `#thumbnail:target .labels { display: none; }`을 적용한다. 확대창은 같은 파일에서 `#thumbnail`을 뺀 주소로 설명을 표시한다. 그래프 축과 신호선은 설명 그룹 밖에 둔다.
- 기저핵 운동 회로는 기본 그림 외에 영역 이름과 범례가 있는 [확대용 SVG](assets/research/circuits-detail.svg)를 `detailImage`로 지정한다. 해부학적 구조는 Allen Institute for Brain Science의 [CCFv3 2017, 25 µm](https://download.alleninstitute.org/informatics-archive/current-release/mouse_ccf/annotation/ccf_2017/annotation_25.nrrd)와 [Wang 외, 2020](https://doi.org/10.1016/j.cell.2020.04.007)을 참고해 단순화했다. 직접경로를 포함한 운동 회로는 [Kreitzer와 Malenka, 2008 그림 1A](https://pmc.ncbi.nlm.nih.gov/articles/PMC2724179/#F1)를 참고했다. Research 하단에는 [Allen Institute 인용 지침](https://alleninstitute.org/legal/citation-policy)을 참고해 CCFv3와 25 µm 원본 데이터 링크만 표시한다. CCFv3 링크의 접근성 설명에는 Wang 외(2020)의 DOI를 포함한다. 두 논문의 출처는 해당 주제의 `credit`과 SVG 설명에 보관한다.
- 인물 사진은 `assets/people/`에 저장하고 `pi`, `members`, `alumni`의 해당 인물 `image`에 경로를 넣는다. 기존 홈페이지에서 가져온 사진은 색상과 해상도를 유지하고 촬영·편집 메타데이터를 제거했다. 화면에서는 4:5로 표시한다. 빈 값이면 공통 AI 초상과 임시 이미지 안내가 나온다. 교체 후에는 이름과 사진, 잘림, AI 안내가 사라졌는지 확인한다.
- 이전 Research의 [세밀화 B안](_docs/research/README.md)과 연구 방법 사진은 보관했다. 기존 홈페이지의 [02번](https://cdn.imweb.me/upload/S20210916db508cab1b177/5a6b1ad4ca940.png)은 `assets/approaches/confocal.png`, [06번](https://cdn.imweb.me/upload/S20210916db508cab1b177/a5754e948a9ce.jpg)은 `assets/approaches/tracing.jpg`다. 실제 사진을 사용할 때는 `image`, `width`, `height`, `alt`를 지정하고 `illustration`을 `false`로 설정한다.
- 홈에는 Our Project [10번](https://cdn.imweb.me/upload/S20210916db508cab1b177/8b89a3e439f59.jpg)을 사용한다. `lab.heroImage`에 경로를, `lab.heroAlt`에 대체 텍스트를 넣고 실제 사진은 `lab.heroIllustration`을 `false`로 설정한다. 초점 위치는 `assets/site.css`의 `.hero-art img`에서 조정한다. 경로가 비어 있으면 이미지 없이 질문부터 표시한다.
- Lab life의 행사 삽화를 [기존 홈페이지의 행사 사진](https://jikimlab.imweb.me/LifeintheLab)으로 교체했다. 사진은 촬영 정보와 위치 정보를 제거하고 원래 해상도의 WebP로 변환해 `assets/lab-life/`에 저장했다. 각 행사의 `images` 배열에 표시 순서대로 경로(`src`), 픽셀 크기(`width`, `height`), 영문 설명(`alt`)을 넣는다. 사진이 없으면 빈 배열로 둔다. 공개 전에는 사진 속 명찰과 개인정보, 행사 제목과 사진 순서, 모바일 확대 화면을 확인한다.
- 레이아웃과 탐색은 `_layouts/default.html`, 반복되는 논문·인물 표시는 `_includes/`, 스타일은 `assets/site.css`에서 관리한다. `_scripts/`, `_docs/`, `_screenshots/`는 배포 페이지에 포함되지 않는다.
