@AGENTS.md

# Claude Code 메모 (iltonggi-rest)

- 시작하면 `python3 scripts/kit_lock.py check` — 킷이 없으면 `sync --kit ~/Developer/ipe_web_kit` 부터(없으면 테스트·빌드가 전부 실패한다).
- 테스트는 1분 안팎 걸린다. 하위 에이전트로 돌릴 땐 워크트리 경로를 주고 `bash scripts/check.sh` 의 마지막 줄 `GREEN` 을 근거로 받는다. 남의 「통과」는 커밋 전에 직접 다시 돌린다.
- 저널 원고 작업: 쓰기 전에 `content/blog/posts/` 의 발행글과 `content/ko.json` 을 읽어 사실을 맞추고, 겹치는 주제가 있는지 `grep -ril <낱말> content/blog` 로 본다.
- 자주 틀린 점:
  - `content/` 만 고치고 `python3 scripts/build_site.py` 를 안 돌려 CI `--check` 가 실패.
  - 저널 파일 이름은 `pt.md`(폴더 `/pt-BR/` 아님) · front matter 에 `---` 중복.
  - `copy_review` 를 작성자가 넣음(검수자 몫) · 날짜 없는 값은 미검수로 건너뜀.
  - 발행기가 매일 `main` 에 push 하므로 병합 전 `origin/main` 을 합치지 않으면 대기열 번호가 어긋난다.
- UI 변경 확인은 Playwright(375·320·768·1280)로 `python3 -m http.server` 를 띄워 본다.
- 문서(기획·결과 보고)는 이 레포가 아니라 `~/Developer/_ipe/foundry/F-018_iltonggi/web/` 에 쓴다.
