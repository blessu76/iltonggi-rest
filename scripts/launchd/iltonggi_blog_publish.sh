#!/bin/bash
# iltonggi.ipe.rest blog publisher wrapper — template copy; the live one is ~/.ipe/bin/iltonggi_blog_publish.sh (see README.md here).
# ops/slot_gate.py (launchd every 15 min 12:00-18:45 KST) calls this once today's random slot has come, with ILTONGGI_BLOG_ANYTIME=1 (the gate owns the time window). Without the gate it still exits outside 12:00-17:59 KST.
# It refreshes a dedicated clone and runs scripts/publish_blog.py (one post per KST day, so the retries are harmless). Extra args pass through (--dry-run).
set -u
ARGS="$*"
H="$(TZ=Asia/Seoul date +%H)"; H=$((10#$H))
if [ "${ILTONGGI_BLOG_ANYTIME:-0}" != "1" ] && { [ "$H" -lt 12 ] || [ "$H" -gt 17 ]; }; then exit 0; fi
CLONE="${ILTONGGI_BLOG_CLONE:-$HOME/.ipe/iltonggi-rest-publish}"
REMOTE="https://github.com/blessu76/iltonggi-rest.git"
# A failed run must never be silent (Davy 2026-10-29): macOS notification + ALERT file + ALERT history line (radar reads ~/.ipe/logs/*.ALERT) + optional hook (ILTONGGI_BLOG_ALERT_CMD gets the message as $1).
alert() {
  [ "$ARGS" = "--dry-run" ] && return 0
  local MSG="$2 (exit $1) $(TZ=Asia/Seoul date '+%F %H:%M') KST - see ~/.ipe/logs/iltonggi-blog-publish.log"
  echo "ALERT $MSG"; mkdir -p "$HOME/.ipe/logs"; echo "$MSG" > "$HOME/.ipe/logs/iltonggi-blog-publish.ALERT"
  echo "$MSG" >> "$HOME/.ipe/logs/iltonggi-blog-publish.ALERT.history"
  # A recurring failure (e.g. nothing publishable for a day) must not ping every 15 minutes: the macOS notification and the
  # ALERT_CMD hook fire once per distinct message, tracked by a marker in ~/.ipe/logs. A different message notifies again;
  # a successful publish clears the marker (2026-12-06 W2). The ALERT file/history line still updates every tick for the radar.
  local NOTED="$HOME/.ipe/logs/iltonggi-blog-publish.ALERT.alerted"
  if [ -f "$NOTED" ] && [ "$(cat "$NOTED" 2>/dev/null)" = "$MSG" ]; then return 0; fi
  "${ILTONGGI_NOTIFY_CMD:-osascript}" -e "display notification \"$MSG\" with title \"iltonggi blog\"" >/dev/null 2>&1 || true
  [ -n "${ILTONGGI_BLOG_ALERT_CMD:-}" ] && $ILTONGGI_BLOG_ALERT_CMD "$MSG" || true
  printf '%s' "$MSG" > "$NOTED"
}
echo "=== $(TZ=Asia/Seoul date '+%Y-%m-%d %H:%M:%S') KST blog publish tick"
if [ ! -d "$CLONE/.git" ]; then
  git clone --quiet "$REMOTE" "$CLONE" || { echo "ERROR clone failed"; alert 1 "clone failed"; exit 1; }
fi
for operation in MERGE_HEAD rebase-merge rebase-apply; do
  if [ -e "$CLONE/.git/$operation" ]; then
    echo "ERROR merge or rebase in progress"; alert 1 "clone merge or rebase in progress"; exit 1
  fi
done
git -C "$CLONE" fetch --quiet origin main && git -C "$CLONE" checkout --quiet main && git -C "$CLONE" reset --hard --quiet origin/main \
  || { echo "ERROR could not sync clone to origin/main"; alert 1 "clone sync to origin/main failed"; exit 1; }
[ -f "$CLONE/scripts/publish_blog.py" ] || { echo "publish_blog.py is not on main yet - nothing to do"; exit 0; }
cd "$CLONE" || exit 1
# The private ipe_web_kit is NOT in this public repo (vendor/ipe_web_kit/ is gitignored): on every tick make sure the clone has the kit
# that vendor/ipe_web_kit.lock pins, copying it from the local kit clone when missing or when the lock moved (2026-11-07 outage: kit absent -> every tick exit 1).
KIT="${ILTONGGI_WEB_KIT:-$HOME/Developer/ipe_web_kit}"
if ! python3 scripts/kit_lock.py check >/dev/null 2>&1; then
  echo "ipe_web_kit missing or off-lock - syncing from $KIT"
  python3 scripts/kit_lock.py sync --kit "$KIT" || { echo "ERROR kit sync failed"; alert 1 "ipe_web_kit sync failed"; exit 1; }
fi
python3 scripts/publish_blog.py "$@"; rc=$?
# Exit 75 (publish_blog.py EMPTY_QUEUE_RC = sysexits EX_TEMPFAIL) = the queue is empty: a non-zero failure the gate retries,
# but not a crash worth a 15-minute notification spam. Log a clear STOCK line and leave it in the ALERT history for the radar,
# without the macOS alert. 75 is deliberately not 2, so an argparse usage error (argparse exits 2) is never read as an empty
# queue and swallowed. Any other non-zero code - 66 (NO_PUBLISHABLE_RC, queue non-empty but nothing passes) or 1 - is a real
# failure and alerts.
if [ "$rc" -eq 75 ]; then
  echo "STOCK blog queue is empty ($(TZ=Asia/Seoul date '+%F') KST) - refill content/blog/queue"
  mkdir -p "$HOME/.ipe/logs"; echo "queue is empty $(TZ=Asia/Seoul date '+%F %H:%M') KST" >> "$HOME/.ipe/logs/iltonggi-blog-publish.ALERT.history"
elif [ "$rc" -ne 0 ]; then alert "$rc" "blog publish FAILED"; fi
# A post the publisher passed over (bad format, missing translations, unreviewed `copy_review`) must not be silent just
# because a later post published fine. warn_skips raises a one-off alert for it and keeps a .SKIPPED marker; the marker and
# this alert survive a successful publish and are lifted once the publisher reports no skips (2026-12-06 W1). The skip
# record is out of the repo (~/.ipe, or ILTONGGI_SKIPPED_FILE, matching publish_blog.py) so it is never committed or
# published (2026-12-06 C1).
SKIPPED_FILE="${ILTONGGI_SKIPPED_FILE:-$HOME/.ipe/queue/iltonggi/blog-skipped.txt}"
SKIP_MARKER="$HOME/.ipe/logs/iltonggi-blog-publish.SKIPPED"
warn_skips() {
  [ -f "$SKIPPED_FILE" ] || return 0
  local MSG="blog publish skipped a queued post $(TZ=Asia/Seoul date '+%F %H:%M') KST - $(tr '\n' ' ' < "$SKIPPED_FILE" | cut -c1-160) - see ~/.ipe/logs/iltonggi-blog-publish.log"
  echo "SKIPPED $MSG"; mkdir -p "$HOME/.ipe/logs"; echo "$MSG" > "$SKIP_MARKER"
  if [ ! -f "$HOME/.ipe/logs/iltonggi-blog-publish.SKIPPED.alerted" ]; then
    echo "$MSG" >> "$HOME/.ipe/logs/iltonggi-blog-publish.ALERT.history"
    "${ILTONGGI_NOTIFY_CMD:-osascript}" -e "display notification \"$MSG\" with title \"iltonggi blog\"" >/dev/null 2>&1 || true
    : > "$HOME/.ipe/logs/iltonggi-blog-publish.SKIPPED.alerted"
  fi
  [ -n "${ILTONGGI_BLOG_ALERT_CMD:-}" ] && $ILTONGGI_BLOG_ALERT_CMD "$MSG" || true
}
if [ -f "$SKIPPED_FILE" ]; then
  [ "$rc" -eq 0 ] && { [ "$ARGS" = "--dry-run" ] || warn_skips; }   # a success that skipped a post still warns (never on --dry-run)
else
  # No skip record: lift the lasting warning (a dry run writes nothing, so leave its state alone - 2026-12-06 W5).
  [ "$ARGS" = "--dry-run" ] || rm -f "$SKIP_MARKER" "$HOME/.ipe/logs/iltonggi-blog-publish.SKIPPED.alerted"
fi
# The wrapper only clears .ALERT and its "already notified" marker after a confirmed success; any other outcome (including
# exit 75 and the pre-flight exits above) leaves last run's stale ALERT/marker in place for the radar (2026-12-06 W5/W3).
if [ "$rc" -eq 0 ] && [ "$ARGS" != "--dry-run" ]; then rm -f "$HOME/.ipe/logs/iltonggi-blog-publish.ALERT" "$HOME/.ipe/logs/iltonggi-blog-publish.ALERT.alerted"; fi
exit $rc
