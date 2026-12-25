# AGENTS.md — iltonggi-rest (Codex·Claude 공통 지침)

일통기 게임 소개 웹 + 제작 저널(https://iltonggi.ipe.rest). 정적 사이트, Python 3.8+ 표준 라이브러리만. 사람용 설명은 [README.md](README.md).

## 명령 (Commands)

```sh
# 설치 — 비공개 웹 킷을 lock 의 태그로(없으면 build·test 가 실패한다)
python3 scripts/kit_lock.py sync --kit ~/Developer/ipe_web_kit
python3 scripts/kit_lock.py check

# 생성 — content/ 를 고친 뒤 반드시
python3 scripts/build_site.py
python3 scripts/build_site.py --check        # 커밋된 생성물 == 새 빌드

# 검사·테스트 — 커밋 전 그린 게이트(CI 와 같음, 마지막 줄 GREEN)
bash scripts/check.sh
python3 -m unittest discover -s tests -q
python3 scripts/blog.py                      # 저널 원고 린트(대기열 + 발행글)

# 로컬 보기
python3 -m http.server 8000

# 발행(보통은 맥미니 launchd 가 돌린다 — 손으로 돌릴 땐 dry-run 먼저)
python3 scripts/publish_blog.py --dry-run      # 발행기 단독: pull·쓰기·커밋 없이 무엇을 올릴지만 출력
# ops/slot_gate.py·설치 래퍼는 --dry-run 이어도 전용 클론을 reset --hard 한다 — 로컬 확인에 쓰지 않는다

# 배포 = main 에 push → .github/workflows/deploy.yml
```

## 코드 지도 (Code map)

- 페이지 문구: `content/<lang>.json` (en ko ja zh-Hant es pt-BR fr de id th vi tr) · 저널 UI: `content/blog/ui.json`.
- 생성기: `scripts/build_site.py`(홈·지원·법적 넘김·404·sitemap) → `scripts/blog.py`(저널·RSS·llms.txt).
- 저널 원고: 발행글 `content/blog/posts/<slug>/<lang>.md` · 대기열 `content/blog/queue/<NNN>-<slug>/<lang>.md`(언어 파일 `pt.md` → `/pt-BR/`).
- 발행: `scripts/publish_blog.py` · 래퍼 템플릿 `scripts/launchd/iltonggi_blog_publish.sh` · 게이트 `ops/slot_gate.py` · plist `ops/rest.ipe.iltonggi-blog-publish.plist`.
- 배포 부속: `scripts/fetch_weather.py`(+`regions.json`) · `scripts/indexnow.py` · `scripts/check_blog_live.py`.
- 언어 고르기 JS: `scripts/lang_resolve.js`(ES5, 페이지에 그대로 붙음).
- 새 페이지·섹션: `build_site.build()` 의 `files` 사전에 추가하고 문구 키를 12개 json 모두에 넣는다.
- 새 저널 글: 대기열 폴더에 12개 `.md` 추가(README「저널」의 front matter 꼴).
- **손대지 말 생성물**: `index.html` `404.html` `sitemap.xml` `llms.txt` `<lang>/` `blog/` `journal/` `support/` `privacy/` `terms/` `pt/` — 원본을 고치고 다시 생성한다.

## 규칙 (Rules)

- 영어 정본은 루트: `/en/` 은 canonical → 루트 · sitemap 제외, hreflang `en`·`x-default` = 루트(`tests/test_canonical.py`). geocheck 규칙은 끄지 않고 생성기를 고친다.
- 사실만 쓴다. 게임 수치·기능은 `content/*.json` 과 발행글에 있는 것만, 확정 안 된 값은 「개발 중인 값」.
- 문구를 바꾸면 12개 언어 모두. zh-Hant 은 您(你 금지). 루트 `/` 는 영어.
- 저널 본문: 외부 링크·코드·표 금지, 사이트 안 링크와 `/assets/blog/*.webp` 그림만. 원문 en/ko 300단어(CJK 500자) 미만 오류.
- `copy_review: <이름> YYYY-MM-DD` 가 12개 파일 모두에 있어야 발행된다 — 작성자가 임의로 넣지 않는다(검수자 몫).
- 대기열은 더하기만 한다(비우기는 발행기만). 발행된 글 수정은 `posts/` 에서 `updated: …+09:00` 추가.
- 스크립트는 표준 라이브러리만(새 의존성 금지). 기능을 고치면 `tests/` 에 테스트를 더한다.
- UI·CSS 변경은 375px·320px(+768/1280) 실제 렌더로 확인하고, 정적 자원은 `?v=` 캐시버스팅.
- 커밋 메시지: 영어 한 줄 요약(예: `blog: queue six new posts 042-047`) + 방 작업이면 트레일러 `Room:` · `Room-Task:`.

## 하지 말 것 (Don't)

- `vendor/ipe_web_kit/` 소스 커밋·수정(비공개 킷 — lock 만 커밋, 킷 수정은 킷 레포에서).
- 생성물 손으로 고치기 · `--check` 실패한 채 커밋.
- IndexNow 키 파일(루트 `<32 hex>.txt`) 이름·내용 바꾸기 · `CNAME` 바꾸기.
- 비밀값 커밋(`IPE_WEB_KIT_DEPLOY_KEY` 는 Actions secret) · 강제 push · `main` 에 그린 아닌 커밋.
- 운영 파일(`~/.ipe/bin/*`, `~/.ipe/queue/iltonggi/slot.json`, LaunchAgents) 직접 수정 — 템플릿을 고치고 `scripts/launchd/README.md` 대로 설치.
- 코드 레포에 기획·설계 문서(.md) 새로 만들기 — 문서 정본은 `~/Developer/_ipe/foundry/F-018_iltonggi/web/`.

## 완료 기준 (Definition of done)

- `bash scripts/check.sh` 마지막 줄 `GREEN`(kit OK · 테스트 통과 · 생성물 최신 · geocheck 0 문제).
- 저널 원고면 `python3 scripts/blog.py` 오류 0.
- 바뀐 동작은 README·이 파일에 같은 커밋으로 반영.
- `git diff --stat` 로 의도하지 않은 삭제 0 확인 · 근거(명령 출력·커밋 해시·스크린샷 경로)를 보고에 붙인다.

## 브랜치·커밋

- 방 작업은 그룹 브랜치 `feature/room-<방>_base` 에 쌓고(멤버 브랜치 → fast-forward 통합), 앱 TestFlight 뒤 `main` 에 병합한다.
- `main` 에는 발행기도 매일 push 한다 — 병합 전 `git fetch origin && git merge origin/main` 으로 최신을 합치고 `check.sh` 를 다시 돈다.
- 강제 push 금지. 충돌이면 그룹 브랜치에서 풀고 커밋한다.
