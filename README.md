# iltonggi.ipe.rest — 일통기(一統記) 게임 소개 웹 + 제작 저널

삼국시대 땅따먹기 전략 게임 「일통기」(앱 레포 `foundry-f018`, 문서 F-018)의 공개 웹사이트다. 12개 언어 소개·지원 페이지, 날씨 데이터, 하루 한 편 자동 발행되는 제작 저널을 GitHub Pages 로 낸다.

| 항목 | 값 |
|---|---|
| 웹 주소 | https://iltonggi.ipe.rest (`CNAME`) |
| 호스팅 | GitHub Pages — `main` push 때 `.github/workflows/deploy.yml` 이 배포, 매시 :07 재배포(날씨 갱신) |
| 언어 | 12개 — en ko ja zh-Hant es pt-BR fr de id th vi tr (루트 `/` = 영어 = x-default) |
| 런타임 | Python 3.8+ 표준 라이브러리만(외부 패키지 없음) · Node 는 테스트 1개(`tests/test_lang_handoff.py`)에서만, 없으면 건너뜀 |
| 공용 킷 | `ipe_web_kit` v0.9.3 (비공개 · `vendor/ipe_web_kit.lock` 으로 고정) |
| 앱 | F-018 일통기 — 상태는 `_ipe/foundry/README.md` 레지스트리 기준(TestFlight 내부 테스트) |
| 저널 | 마지막 발행 확인: `git log -1 --format='%ad %s' --date=short -- content/blog/posts` |

## 개요 (Overview)

무엇을 하는 레포인가:
1. `content/<언어>.json` 의 문구로 홈·지원·법적 고지 안내 페이지를 12개 언어로 만든다(`scripts/build_site.py`).
2. `content/blog/` 의 원고로 `/journal/` 목록과 `/blog/<slug>/` 글, RSS(`/blog/feed.xml`), `llms.txt` 를 만든다(`scripts/blog.py`).
3. 대기열(`content/blog/queue/`)의 검수 끝난 원고를 하루 한 편 발행한다(`scripts/publish_blog.py` + 맥미니 launchd).
4. 배포할 때 MET Norway 에서 `regions.json` 24곳의 현재 날씨를 받아 `weather.json` 으로 함께 올린다(`scripts/fetch_weather.py`, 앱이 읽는 값).
5. 배포 뒤 IndexNow 통지와 최신 글 실서버 점검을 한다(실패해도 배포는 실패하지 않음).

하지 않는 것: 앱 코드·스토어 빌드(앱 레포 몫) · 서버 코드(정적 사이트뿐) · 개인정보처리방침·약관 본문(→ `privacy/`·`terms/` 는 ipe.rest 로 넘기는 안내 페이지) · 외부 링크·코드·표가 들어간 저널 글.

## 빠른 시작 (Quick start)

필요한 것: Python 3.8 이상, git, (선택) Node — 비공개 킷 클론 `~/Developer/ipe_web_kit` 접근 권한.

```sh
# 1) 비공개 웹 킷을 lock 의 태그로 설치(vendor/ipe_web_kit/ 는 gitignore)
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit
python3 scripts/kit_lock.py check

# 2) 페이지 생성(생성물은 손으로 고치지 않는다)
python3 scripts/build_site.py

# 3) 로컬에서 보기
python3 -m http.server 8000      # http://localhost:8000/ · /ko/ · /journal/

# 4) 그린 게이트(커밋 전 필수) — kit check → 단위 테스트 → 생성물 최신 여부 → geocheck
bash scripts/check.sh
```

## 폴더 구조 (Structure)

```
content/            원본 — 여기를 고친다
  <lang>.json       페이지 문구(12개: en ko ja zh-Hant es pt-BR fr de id th vi tr)
  blog/ui.json      저널 UI 문구(12개 언어)
  blog/posts/<slug>/<lang>.md   발행된 글
  blog/queue/<NNN>-<slug>/<lang>.md   발행 대기 원고(번호 작은 것부터)
scripts/
  build_site.py     사이트 생성기(진입점) · --check 로 커밋된 생성물 비교
  blog.py           저널 생성·린트(build_site.py 가 import · 단독 실행은 린트만)
  publish_blog.py   대기열 → posts 발행, 빌드·테스트·커밋·push
  check.sh          그린 게이트
  kit_lock.py       비공개 킷 고정(sync/check)
  fetch_weather.py  날씨 수집(CI 배포 단계)
  indexnow.py       IndexNow 통지(킷의 얇은 껍데기)
  check_blog_live.py 배포 뒤 최신 글 12개 언어 실서버 점검
  lang_resolve.js   언어 없는 주소의 언어 고르기(페이지에 그대로 붙음)
  launchd/          발행 래퍼 템플릿(iltonggi_blog_publish.sh)과 설치 안내 README
ops/
  slot_gate.py      오후 랜덤 슬롯 게이트(설치본 ~/.ipe/bin/iltonggi_slot_gate.py)
  rest.ipe.iltonggi-blog-publish.plist   launchd 템플릿(15분 간격)
tests/              unittest(blog·GA4·GEO·킷·언어 전달·슬롯 게이트·날씨·zh-Hant 존칭)
assets/             CSS(site.css)·아이콘·스크린샷·blog/ 그림(.webp)
.github/            deploy.yml(배포) · actions/ipe-web-kit(킷 설치)
vendor/             ipe_web_kit.lock 만 커밋(설치본은 gitignore)
regions.json        날씨 지역 24곳
robots.txt · CNAME · .nojekyll · <32 hex>.txt(IndexNow 키 파일 — 공개 키, 이름 바꾸지 말 것)
— 생성물(손대지 않음): index.html · 404.html · sitemap.xml · llms.txt · <lang>/ · blog/ · journal/ · support/ · privacy/ · terms/ · pt/(옛 주소 넘김)
```

## 아키텍처 (Architecture)

- **정적 생성**: `build_site.build()` 가 파일 이름 → 내용 사전을 만들고 디스크에 쓴다. `--check` 는 새로 만든 결과와 커밋된 파일을 비교해 다르면 실패한다(CI 그린 게이트). 저널에서 사라진 글의 남은 파일(orphan)도 잡는다.
- **언어**: 언어 목록·순서·이름은 킷 `ipe_web_kit.languages` 가 정본. 루트 `/` 는 영어이며, 언어 없는 주소는 `lang_resolve.js` 가 `?lang=` > 저장한 선택(localStorage) > 브라우저 언어 > 영어 순으로 고른다. 옛 `/pt/` 주소는 `/pt-BR/` 로 넘긴다. 저널 원고 파일 `pt.md` 는 `/pt-BR/` 에 빌드된다.
- **SEO/GEO**: 영어 정본은 루트(`/`, `/blog/<slug>/` …). `/en/` 페이지는 남아 있지만 canonical 이 루트 주소를 가리키고 `sitemap.xml` 에서 빠진다. 모든 언어 페이지의 hreflang `en` 과 `x-default` 는 루트 주소(`build_site.canonical_url`). 페이지마다 canonical·hreflang 12개 + x-default, 글마다 JSON-LD BlogPosting, `sitemap.xml`·RSS·`llms.txt` 생성. 게시 시각은 킷의 `ipe-localtime` 스크립트로 방문자 현지 시각 표시.
- **분석**: GA4 는 ipe.rest 속성 공유(측정 ID 는 `scripts/build_site.py` 의 `GA_MEASUREMENT_ID` — 공개 값). 내용 페이지에만 넣고 넘김 페이지·404 에는 넣지 않는다(`tests/test_ga4.py`).
- **날씨**: 배포 때마다 `fetch_weather.py` 가 실패한 지역은 이전 라이브 값을 유지하고, 전부 실패해도 이전 파일을 다시 낸다(배포를 막지 않음).
- **발행 흐름**: launchd(12:00~18:45 KST, 15분) → `ops/slot_gate.py`(오늘 랜덤 시각, 어제와 같은 시 제외) → 래퍼 `iltonggi_blog_publish.sh`(전용 클론 `~/.ipe/iltonggi-rest-publish` 를 origin/main 으로 맞춤) → `publish_blog.py` → `push origin HEAD:main` → Actions 배포. 자세히는 `scripts/launchd/README.md`.
- **외부 서비스**: GitHub Pages · MET Norway Locationforecast 2.0(키 없음, CC BY 4.0) · IndexNow · GA4.

## 저널 (제작 과정 · 매일 오후 KST 자동 발행)

경로 `/journal/`(목록·10편씩 쪽 나누기 `/journal/page/N/`) · `/blog/<slug>/`(글) · `/blog/feed.xml`(RSS, 영어판). 새 글은 본문을 12개 언어로 싣는다. 2026-11-26 이전 게시 글은 해당 언어 원고가 있으면 사용하고, 빠진 언어에는 영어 본문을 표시한다. 글마다 같은 슬러그, canonical, 12개 언어 hreflang과 x-default, JSON-LD BlogPosting을 쓴다.

**새 글 한 편 = 12개 파일** `en ko ja zh-Hant es pt fr de id th vi tr` `.md` (en·ko 원문, 나머지는 `translation_of: en|ko` → 「AI 번역」 표시 + 원문 링크). front matter(한 줄씩 `키: 값` — 파서는 `:` 뒤 줄 끝까지를 값으로 읽으므로 같은 줄에 설명·`#` 주석을 붙이지 않는다). 원문 `ko.md` 예:
```
---
title: 땅을 읽고 진군하기
description: 강과 산과 바닷길이 진군에 미치는 영향을 한 문장으로.
date: 2026-10-30
slug: my-slug
lang: ko
copy_review: iris 2026-12-22
---
본문 첫 문단 …
```
번역 파일(예: `ja.md`)은 `lang: ja` 로 바꾸고 `translation_of: ko`(또는 `en`) 한 줄을 더한다.
- `description` — 한 문장.
- `date` — `YYYY-MM-DD`. 대기열에서는 아무 날짜나 — 발행 때 오늘(KST)로 덮어쓴다.
- `slug` — 영문 kebab, 모든 언어 같게 · 폴더 이름의 `<slug>` 와 같게.
- `lang` — 파일 이름과 같게.
- `copy_review` — 카피 검수 표기. `<이름> YYYY-MM-DD` 꼴일 때만 통과(검수자가 넣는다).
- `translation_of` — 번역 파일에만(`en` 또는 `ko`). 원문 en·ko 에 쓰면 오류.

본문 문법: 문단 · `##`/`###` 제목 · `-` 목록 · `1.` 목록 · `>` 인용 · `**굵게**` · `*기울임*` · `[글](/사이트내/경로)` · `![설명](/assets/blog/파일.webp)`.
외부 링크·코드·표는 쓸 수 없다(`/assets/blog/` 그림은 파일을 같이 커밋). 원문(en/ko) 본문 길이: 300단어(CJK 500자) 미만은 오류, 400단어(800자) 미만은 경고(`scripts/blog.py` 의 `MIN_BODY`).

**대기열에 넣는 법 (작성 → 카피 검수 끝난 글만)**
1. `content/blog/queue/<NNN>-<slug>/` 폴더를 만들고 12개 `.md`를 넣는다. 번호가 작은 것부터 하루 1편이 발행된다. 발행 스크립트가 `published:`를 붙인다.
2. `python3 scripts/blog.py`로 front matter, 본문 문법, 안전 린트를 검사한 뒤 커밋한다. 12개 파일과 언어별 `copy_review` 는 발행기가 확인한다.
3. 대기열 폴더는 **발행 스크립트만 비운다**(사람은 더하기만). 이미 올라간 글을 고치려면 `content/blog/posts/<slug>/` 파일을 직접 고치고(`updated: …+09:00` 추가) 빌드.

**발행**은 `python3 scripts/publish_blog.py`. `pull --ff-only` 이후 대기열을 순서대로 훑어 12개 언어 파일과 `copy_review` 를 모두 갖춘 **첫 글**을 발행한다. 미완인 앞 글은 건너뛰고(이유는 stderr) 뒤 글을 본다. 종료코드: 빈 대기열 75(EX_TEMPFAIL) · 발행 가능한 글 없음 66(EX_NOINPUT) · 사용 오류 2. 통과하면 `posts/`로 옮기고 KST `date`·`published` 를 붙인 뒤 빌드 → `--check` → 테스트 → 커밋 → `push origin HEAD:main`. push 가 거절되면 발행 커밋을 되돌리고 다음 슬롯에서 다시 본다. 옵션: `--dry-run`(pull·파일 쓰기·커밋 없이 무엇을 올릴지만 출력) · `--no-push` · `--slug` · `--force`(같은 날 추가 발행).

## 테스트·품질 (Tests)

```sh
bash scripts/check.sh                          # 그린 게이트 = CI 와 같은 명령
python3 -m unittest discover -s tests -q       # 테스트만
python3 -m unittest tests.test_blog -q         # 한 파일만
python3 scripts/blog.py                        # 저널 원고 린트
python3 scripts/build_site.py --check          # 생성물 최신 여부만
PYTHONPATH=vendor python3 -m ipe_web_kit.geocheck . --host iltonggi.ipe.rest   # 킷 geocheck(페이지가 레포 루트에 있어 폴더는 .)
```
- 테스트 위치: `tests/` (2026-12-25 기준 153개, 1분 안팎).
- 수동 확인: UI·CSS 를 바꾸면 배포 전 375px·320px(+768/1280) 실제 렌더 확인 · 새 글은 배포 뒤 `python3 scripts/check_blog_live.py <slug>`.

## 빌드·배포 (Build & release)

- **배포 = `main` 에 push**. Actions `deploy.yml`: 킷 설치 → `bash scripts/check.sh` → 레포 파일(`.git .github content scripts tests vendor README.md AGENTS.md CLAUDE.md`)을 뺀 루트를 rsync → `weather.json` 수집 → Pages 업로드·배포 → IndexNow·실서버 점검(스케줄 실행 때는 생략).
- 생성물은 커밋한다 — `content/` 를 고치면 `python3 scripts/build_site.py` 로 다시 만든 결과를 같은 커밋에 넣어야 CI 가 통과한다.
- 버전 번호는 없다(웹). 앱 버전은 `pubspec.yaml`, 릴리즈 노트 정본은 앱 `assets/release_notes/`입니다(결정 0143). `_ipe/foundry/F-018_iltonggi/release-notes/`는 과거 기록입니다.
- 발행 자동화 설치·확인: `scripts/launchd/README.md`.

## 설정·비밀 (Config)

- `IPE_WEB_KIT_DEPLOY_KEY` — GitHub Actions secret(킷 레포 읽기 전용 deploy key). 값은 레포에 없다.
- 발행 래퍼·게이트 환경 변수: `ILTONGGI_BLOG_ANYTIME`(시간 가드 끄기 — 게이트가 씀) · `ILTONGGI_BLOG_CLONE`(전용 클론 경로) · `ILTONGGI_WEB_KIT`(킷 클론 경로) · `ILTONGGI_SKIPPED_FILE`(건너뜀 목록 파일) · `ILTONGGI_BLOG_ALERT_CMD`(실패 알림 훅) · `ILTONGGI_NOTIFY_CMD`(맥 알림 명령, 테스트용 대체).
- 레포 밖 상태: `~/.ipe/queue/iltonggi/slot.json` · `~/.ipe/logs/iltonggi-blog-publish.log` · `.ALERT`/`.SKIPPED` 표시 파일.
- push 자격은 맥미니의 키체인/gh 로그인(레포에 없음).

## 다국어·에셋 (i18n & assets)

- 페이지 문구 `content/<lang>.json` 12개, 저널 UI `content/blog/ui.json`. 키를 더하면 12개 언어 모두에 넣는다.
- zh-Hant 은 독자를 您 로 부른다(你 금지 — `tests/test_zh_hant_honorific.py`).
- 그림: `assets/` (스크린샷 `shot-*.webp`, 저널 그림 `assets/blog/*.webp`). 날씨 데이터 출처 MET Norway(CC BY 4.0).

## 결정 기록 (Decisions)

- 2026-11-13 — 저널은 하루 한 편, KST 12:00~17:59 랜덤 시각, 어제와 같은 시 제외(Davy).
- 2026-11-07 — 킷 없음으로 미발행 사고 → 래퍼가 매 틱 `kit_lock.py check`, 없으면 자동 sync.
- 2026-11-26 — 새 글부터 12개 언어 본문 필수(그 전 글은 빠진 언어에 영어 본문).
- 2026-12-06 — 건너뛴 원고 목록은 레포 밖 파일로(공개·커밋 방지), 반복 실패 알림은 한 번만.
- 웹 킷은 비공개라 소스 대신 lock 만 커밋(공개 레포).
- 알려진 문제: 전체 테스트를 여러 번 돌리면 드물게 1건이 실패했다가 다시 돌리면 통과한 적이 있다(2026-12-25, 4회 중 1회 · 원인 확인 필요).
- 기획·결정 문서 정본: `~/Developer/_ipe/foundry/F-018_iltonggi/`(웹 것은 `web/`).

## 웹 킷 (ipe_web_kit)

회사 공통 웹 킷은 **비공개 레포**라 이 공개 레포에 소스를 커밋하지 않는다 — `vendor/ipe_web_kit.lock`(태그·커밋·MANIFEST 해시)만 커밋하고 `vendor/ipe_web_kit/` 는 gitignore. 쓰는 곳: `scripts/build_site.py`(언어 목록) · `scripts/indexnow.py`(얇은 껍데기) · `scripts/blog.py`(ipe-localtime 스크립트). `vendor/` 는 배포(rsync)에서 빠진다.

```sh
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit   # lock 의 태그를 킷 클론에서 vendor/ipe_web_kit/ 로 설치(커밋·해시가 lock 과 다르면 거절)
python3 scripts/kit_lock.py check                                 # 설치본 == lock (킷이 없으면 설치 안내)
```

CI 는 `.github/actions/ipe-web-kit` 가 킷 레포를 lock 의 커밋으로 읽기 전용 deploy key(secret `IPE_WEB_KIT_DEPLOY_KEY`)로 체크아웃해 같은 `sync` 를 돈다. 새 태그로 옮기기: `python3 scripts/kit_lock.py sync --kit <클론> --update --tag vX.Y.Z` → `bash scripts/check.sh` → lock 커밋.

## AI 작업 안내 (For AI agents)

- [AGENTS.md](AGENTS.md) — Codex·Claude 공통 지침(명령·코드 지도·규칙·하지 말 것·완료 기준).
- [CLAUDE.md](CLAUDE.md) — Claude Code 용(첫 줄에서 AGENTS.md 를 불러온다).
