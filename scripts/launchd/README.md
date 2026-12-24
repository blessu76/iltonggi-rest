# 저널(블로그) 자동 발행 (launchd + 랜덤 오후 슬롯 게이트)

사이트의 `/journal/`(= 옛 `/blog/` 목록, 글 주소는 `/blog/<slug>/` 그대로)에 **하루 한 편**. 시각은 **KST 12:00~17:59 중 랜덤, 어제와 같은 시(hour) 제외**(Davy 2026-11-13).
맥미니 launchd 는 **12:00~18:45 사이 15분마다** `ops/slot_gate.py`(설치본 `~/.ipe/bin/iltonggi_slot_gate.py`)를 부른다. 게이트는 `~/.ipe/queue/iltonggi/slot.json`
`{"date","time","prev_date","prev_time","published"}` 를 읽어: 오늘이 아니면 오늘 `time` 을 뽑고 어제 값을 `prev_*` 로 옮긴다 → `지금>=time` 이고 `published=false` 일 때만 `scripts/launchd/iltonggi_blog_publish.sh`(래퍼)를 `ILTONGGI_BLOG_ANYTIME=1` 로 실행(18시대 재시도가 래퍼의 12~17시 가드에 막히지 않게 — 시간창은 게이트가 지킨다). 래퍼가 종료코드 0을 반환하고 발행 로그가 오늘의 푸시 성공 또는 기존 발행을 확인하면 `published=true`로 기록한다. 큐가 비거나 실패하면 다음 15분 틱에 재시도한다. 실패 알림은 래퍼가 낸다. 이미 완료된 슬롯은 건너뛴다.
테스트는 `tests/test_slot_gate.py`에서 어제와 같은 시 제외, 날짜 넘김, 빈 큐와 실패 후 재시도, 당일 한 편 완료를 확인한다.
래퍼는 진행 중인 병합·리베이스를 확인하고 전용 클론 `~/.ipe/iltonggi-rest-publish` 를 `origin/main` 에 맞춘다. `scripts/publish_blog.py` 는 `pull --ff-only` 뒤 대기열을 순서대로 훑어 12개 언어와 `copy_review` 를 모두 갖춘 **첫 글**을 검사하고 `content/blog/posts/` 로 옮겨 `date`·`published` 를 기록한다. 앞 글이 미완이면 건너뛰고(이유를 stderr 에 남긴다) 뒤 글을 이어 본다. 빌드·`--check`·테스트·커밋이 끝나면 `push origin HEAD:main` 으로 GitHub Actions 배포가 시작된다. 원격이 앞서 push 가 거절되면 발행 커밋을 되돌리고 종료코드 1을 반환한다. 다음 슬롯에서 최신 원고를 다시 검사한다.
실패(종료코드≠0, 린트 오류 포함)하면 맥 알림 + `~/.ipe/logs/iltonggi-blog-publish.ALERT` 파일 + (선택) `ILTONGGI_BLOG_ALERT_CMD "<메시지>"` 훅. 예외는 빈 대기열뿐이다: 종료코드 75(`EMPTY_QUEUE_RC = EX_TEMPFAIL`)면 알림 없이 `STOCK` 만 남긴다. 75 는 argparse 사용 오류의 종료코드 2 와 겹치지 않으므로 사용 오류를 빈 대기열로 오인해 알림을 삼키지 않는다. 발행 가능한 글이 하나도 없으면 종료코드 66(`NO_PUBLISHABLE_RC`)으로 알림을 낸다. 원문(en/ko) 본문이 300단어(CJK 500자) 미만이면 오류로 발행 중단, 400단어(800자) 미만이면 경고. 로그: `~/.ipe/logs/iltonggi-blog-publish.log`. 대기열이 비어 있으면 "queue is empty" 만 남기고 끝낸다.

건너뛴 글(형식 미비·번역 누락·`copy_review` 미검수)은 발행이 성공해도 조용히 넘어가지 않는다: 발행기가 **레포 밖** 상태 파일 `~/.ipe/queue/iltonggi/blog-skipped.txt`(환경변수 `ILTONGGI_SKIPPED_FILE` 로 덮음 — 래퍼와 발행기가 같은 변수를 본다)에 건너뜀 목록을 남기면 래퍼가 `SKIPPED` 줄과 함께 맥 알림을 **한 번** 올리고 `~/.ipe/logs/iltonggi-blog-publish.SKIPPED` 표시를 남긴다(성공 시 `.ALERT` 를 지워도 이 표시는 남는다). 레포 안에 두지 않으므로 `git add -A` 로 커밋·push·공개되지 않고, 다음 틱에 지울 때도 「큐 밖 파일 삭제」 가드에 걸려 rc1 이 되풀이되지 않는다(2026-12-06 C1). 건너뛸 글이 없어지면 발행기가 파일을 지우고, 래퍼가 표시와 `.SKIPPED.alerted` 를 함께 지운다. `copy_review:` 값은 `<이름> YYYY-MM-DD` 형식일 때만 검수 통과로 본다 — 날짜 없는 `검수 대기` 같은 값은 미검수로 건너뛴다. `--dry-run` 은 아무것도 쓰지 않는다(건너뜀 파일도 쓰거나 지우지 않음 — 2026-12-06 C2). 반복 실패 알림은 같은 메시지 동안 맥 알림·훅을 한 번만 내보낸다(`.ALERT.alerted` 표시, 성공 시 지움) — `NO_PUBLISHABLE_RC`(66) 로 매 틱 반복돼도 15분마다 울리지 않는다(2026-12-06 W2).

## 설치 (레포 밖 파일 — 이 폴더는 템플릿 사본)
```
mkdir -p ~/.ipe/bin ~/.ipe/logs
mkdir -p ~/.ipe/queue/iltonggi
cp scripts/launchd/iltonggi_blog_publish.sh ~/.ipe/bin/ && chmod +x ~/.ipe/bin/iltonggi_blog_publish.sh
cp ops/slot_gate.py ~/.ipe/bin/iltonggi_slot_gate.py
sed -e "s|__HOME__|$HOME|g" ops/rest.ipe.iltonggi-blog-publish.plist > ~/Library/LaunchAgents/rest.ipe.iltonggi-blog-publish.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/rest.ipe.iltonggi-blog-publish.plist
launchctl print gui/$(id -u)/rest.ipe.iltonggi-blog-publish | head
```
`git push` 가 되는 자격(키체인/gh 로그인)이 필요하다. plist 템플릿은 `ops/` 에 있다(15분 간격 28개 슬롯). 내리기: `launchctl bootout gui/$(id -u)/rest.ipe.iltonggi-blog-publish`.

## 확인
`python3 ops/slot_gate.py --dry-run --now 2026-11-14T15:00:00+09:00 --state /tmp/s.json` — 게이트 한 틱(상태 파일은 쓰지 않는다 · 단 슬롯 시각이 지났으면 설치 래퍼를 `--dry-run` 으로 부르므로 아래 래퍼의 클론 동기화가 일어난다). `ILTONGGI_BLOG_ANYTIME=1 ~/.ipe/bin/iltonggi_blog_publish.sh --dry-run` — 발행기는 아무것도 쓰지 않고 무엇을 올릴지만 출력한다. 다만 래퍼는 그 전에 전용 클론(`ILTONGGI_BLOG_CLONE`, 기본 `~/.ipe/iltonggi-rest-publish`)을 없으면 clone, 있으면 `fetch` → `checkout main` → `reset --hard origin/main` 으로 맞추고, 킷이 없거나 lock 과 다르면 `sync` 한다 — 그 클론의 로컬 변경은 사라진다. 발행 내용만 미리 보려면 레포에서 `python3 scripts/publish_blog.py --dry-run`. 래퍼가 바뀌면 위 `cp` 를 다시(래퍼 파일 이름·경로는 그대로라 `cp` 줄은 안 바뀐다). 알림 명령은 `ILTONGGI_NOTIFY_CMD` 로 바꿀 수 있다(기본 `osascript` — 테스트가 이 변수로 가짜 알림을 끼운다).

킷: 래퍼가 매 틱 `scripts/kit_lock.py check` 를 하고, 킷(vendor/ipe_web_kit/, gitignore·비공개)이 없거나 lock 과 다르면 `~/Developer/ipe_web_kit`(또는 `ILTONGGI_WEB_KIT`)에서 자동 `sync` 한다. sync 실패·클론 실패도 ALERT(+`.ALERT.history` 누적). 2026-11-07 미발행 사고(킷 없음 → exit 1) 재발 방지.
