#!/bin/bash
# Green gate for iltonggi-rest — run before every commit. Exit 0 = green.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 0/4 kit"; python3 scripts/kit_lock.py check
echo "== 1/4 unit tests"; python3 -m unittest discover -s tests -q
echo "== 2/4 committed pages up to date"; python3 scripts/build_site.py --check
# The pages are committed at the repo root (no _site/), so the site folder is "." — geocheck skips vendor/ and 404 stubs by itself.
# No geo.json in this repo: --host pins the canonical host instead. Any problem fails the gate (fix the generator, don't skip rules).
echo "== 3/4 geocheck"; PYTHONPATH=vendor python3 -m ipe_web_kit.geocheck . --host iltonggi.ipe.rest
echo GREEN
