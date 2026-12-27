#!/usr/bin/env bash
set -euo pipefail

repo=${1:?Usage: measure-build.sh PATH_TO_REPO [REF]}
ref=$(git -C "$repo" rev-parse --verify --end-of-options "${2:-HEAD}^{commit}")
echo "Wiki commit $ref"
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
git -C "$repo" archive "$ref" | tar -x -C "$stage"
cd "$stage"

node --version
pnpm --version
/usr/bin/time -f 'install elapsed=%e s maxrss=%M KiB' pnpm install --frozen-lockfile --prefer-offline
/usr/bin/time -f 'precheck elapsed=%e s maxrss=%M KiB' bash -ec '
  node scripts/check-agents.mjs
  python3 -I pipeline/check_prose.py
  python3 -I pipeline/check_profile.py
  python3 -I pipeline/check_pairs.py
'
/usr/bin/time -f 'build elapsed=%e s maxrss=%M KiB' pnpm build > "$stage/build.log" 2>&1 || {
  tail -80 "$stage/build.log"
  exit 1
}
tail -30 "$stage/build.log"
du -sb dist
du -sb dist/_astro dist/pagefind
find dist -name '*.html' -printf '.' | wc -c
/usr/bin/time -f 'check fresh cache elapsed=%e s maxrss=%M KiB' pnpm check
/usr/bin/time -f 'check reused cache elapsed=%e s maxrss=%M KiB' pnpm check
