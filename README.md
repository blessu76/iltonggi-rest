# iltonggi.ipe.rest

일통기 웹사이트(GitHub Pages, 12개 언어: en ko ja zh-Hant es pt-BR fr de id th vi tr — 폴더 이름은 언어 태그, 목록은 ipe_web_kit languages 모듈). 페이지는 `content/*.json` 에서 `scripts/build_site.py` 로 생성한다(생성물은 손으로 고치지 않는다).

날씨: `scripts/fetch_weather.py` 가 Actions 에서 매시 `weather.json` 을 만든다(`regions.json` 24곳).

## 저널 (제작 과정 · 매일 오후 KST 자동 발행)
경로 `/journal/`(목록·10편씩 쪽 나누기 `/journal/page/N/`) · `/blog/<slug>/`(글) · `/blog/feed.xml`(RSS, 영어판). 새 글은 본문을 12개 언어로 싣는다. 2026-11-26 이전 게시 글은 해당 언어 원고가 있으면 사용하고, 빠진 언어에는 영어 본문을 표시한다. 글마다 같은 슬러그, canonical, 12개 언어 hreflang과 x-default, JSON-LD BlogPosting을 쓴다. 게시 시각은 `ipe-localtime`으로 표시한다. `scripts/build_site.py`가 `scripts/blog.py`를 호출해 저널을 생성한다.

**새 글 한 편 = 12개 파일** `en ko ja zh-Hant es pt fr de id th vi tr` `.md` (en·ko 원문, 나머지는 `translation_of: en|ko` → 「AI 번역」 표시 + 원문 링크). `pt.md`는 `/pt-BR/`에 빌드된다. front matter(한 줄씩 `키: 값`):
```
---
title: …
description: …            # 한 문장
date: 2026-10-30          # 대기열에서는 아무 날짜나 — 발행 때 오늘(KST)로 덮어씀
slug: my-slug             # 영문 kebab, 모든 언어 같게 · 폴더 이름과 같게
lang: ko                  # 파일 이름과 같게
copy_review: iris         # 카피 검수 표기
translation_of: en        # en·ko 원문에는 쓰지 않음
---
본문: 문단 · ## / ### 제목 · - 목록 · 1. 목록 · > 인용 · **굵게** · *기울임* · [글](/사이트내/경로) · ![설명](/assets/blog/파일.webp)
```
외부 링크·코드·표는 쓸 수 없다(`/assets/blog/` 그림은 파일을 같이 커밋).

**대기열에 넣는 법 (Quill 작성 → Dane 검수 끝난 글만)**
1. `content/blog/queue/<NNN>-<slug>/` 폴더를 만들고 12개 `.md`를 넣는다. 번호가 작은 것부터 하루 1편이 발행된다. 발행 스크립트가 `published:`를 붙인다.
2. `python3 scripts/blog.py`로 현재 원고의 front matter, 본문 문법, 안전 린트를 검사한 뒤 커밋한다. 12개 파일과 언어별 카피 검수는 발행기가 확인한다.
3. 대기열 폴더는 **발행 스크립트만 비운다**(사람은 더하기만). 이미 올라간 글을 고치려면 `content/blog/posts/<slug>/` 파일을 직접 고치고(`updated: …+09:00` 추가) 빌드.

**발행**은 `python3 scripts/publish_blog.py`로 실행한다. `pull --ff-only` 이후 대기열을 순서대로 훑어 12개 언어 파일과 각 파일의 Iris 검수 기록 `copy_review`가 모두 있는 **첫 글**을 발행한다. 앞 글에 파일이나 검수 기록이 빠지면 그 글은 건너뛰고(건너뛴 글과 이유를 stderr에 남긴다) 뒤 글을 이어서 검사한다. 건너뛴 글이 하나도 발행 가능하지 않으면 — 대기열이 빈 경우와 구분되는 종료코드로 — 실패한다(빈 대기열 75 = EX_TEMPFAIL, 발행 가능한 글 없음 66 = EX_NOINPUT; 둘 다 argparse 사용 오류의 2와 겹치지 않는다). 통과하면 글을 `posts/`로 옮기고 KST `date`와 `published`를 붙인 뒤 빌드, 검사, 테스트, 커밋, `push origin HEAD:main` 순서로 진행한다. 원격 경합으로 푸시가 거절되면 발행 커밋을 되돌리고 다음 슬롯에서 최신 원고를 다시 검사한다. `--dry-run`으로 미리 확인할 수 있고 `--no-push`, `--slug`, 같은 날 추가 발행용 `--force`를 지원한다.

**자동 실행**은 맥미니 launchd가 KST 12:00~17:59 중 하루 한 슬롯을 고른다. 당일 발행을 확인하기 전까지 18:45까지 15분 단위로 재시도한다. 당일 발행 없이 대기열이 비어 있으면 슬롯 게이트가 `STOCK`을 기록한다. 설치·확인은 `scripts/launchd/README.md`를 참고한다.

## 웹 킷 (ipe_web_kit)
회사 공통 웹 킷은 **비공개 레포**라 이 공개 레포에 소스를 커밋하지 않는다 — `vendor/ipe_web_kit.lock`(태그·커밋·MANIFEST 해시)만 커밋하고 `vendor/ipe_web_kit/` 는 gitignore. 쓰는 곳: `scripts/indexnow.py`(얇은 껍데기) · `scripts/blog.py`(ipe-localtime 스크립트). `vendor/` 는 배포(rsync)에서 빠진다.

```sh
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit   # lock 의 태그를 킷 클론에서 vendor/ipe_web_kit/ 로 설치(커밋·해시가 lock 과 다르면 거절)
python3 scripts/kit_lock.py check                                 # 설치본 == lock (킷이 없으면 설치 안내)
bash scripts/check.sh                                             # 0단계 kit check → 시험 → 생성물 최신
```

CI 는 `.github/actions/ipe-web-kit` 가 킷 레포를 lock 의 커밋으로 읽기 전용 deploy key(secret `IPE_WEB_KIT_DEPLOY_KEY`)로 체크아웃해 같은 `sync` 를 돈다. 새 태그로 옮기기: `python3 scripts/kit_lock.py sync --kit <클론> --update --tag vX.Y.Z` → `bash scripts/check.sh` → lock 커밋.
