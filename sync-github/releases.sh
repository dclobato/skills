#!/usr/bin/env bash
#  Copyright (c) 2026 The NOCA Authors (see AUTHORS)
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#
# Create a GitHub release for every pushed tag that lacks one, using that
# release commit's message body (the CHANGELOG section) as the notes.
# Idempotent: a tag that already has a release is skipped.
#
# Usage: releases.sh [--dry-run] <replica-path>

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"
DRY_RUN=0
if [ "${1:-}" = "--dry-run" ]; then DRY_RUN=1; shift; fi
[ "${1:-}" != '--' ] || shift
[ "$#" -eq 1 ] || fatal 'Usage: releases.sh [--dry-run] <replica-path>'
DST="$(repository_root "$1")"
SLUG="$(github_slug "$DST")"

# Ask the credential helper rather than parsing ~/.git-credentials, so this
# honours useHttpPath and whatever helper is configured.
TOKEN="$(printf 'protocol=https\nhost=github.com\npath=%s\n\n' "$SLUG" \
    | git credential fill 2>/dev/null | sed -n 's/^password=//p')"
[ -n "$TOKEN" ] || { echo "FATAL: no GitHub credential available for $SLUG"; exit 1; }

api() { curl -sS -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" "$@"; }

existing="$(api "https://api.github.com/repos/$SLUG/releases?per_page=100" \
    | grep -oP '"tag_name":\s*"\K[^"]+' || true)"

remote_tags="$(git -C "$DST" ls-remote --tags origin | grep -v '\^{}' | sed 's#.*refs/tags/##')"

created=0 skipped=0
# Ascending order, so the newest release is the one GitHub marks "latest".
for t in $(git -C "$DST" tag --sort=v:refname); do
    if ! grep -Fxq -- "$t" <<< "$remote_tags"; then
        printf '%-10s SKIP (tag not pushed — run: git -C %s push origin --tags)\n' "$t" "$DST"
        skipped=$((skipped+1)); continue
    fi
    if grep -Fxq -- "$t" <<< "$existing"; then
        printf '%-10s SKIP (release exists)\n' "$t"; skipped=$((skipped+1)); continue
    fi

    body="$(git -C "$DST" log -1 --format=%b "$t")"
    [ -n "${body//[[:space:]]/}" ] || body="$(git -C "$DST" log -1 --format=%s "$t")"

    if [ "$DRY_RUN" = 1 ]; then
        printf '%-10s would create (%s bytes of notes)\n' "$t" "${#body}"; continue
    fi

    payload="$(BODY="$body" TAG="$t" python3 -c '
import json, os
print(json.dumps({
    "tag_name": os.environ["TAG"],
    "name": os.environ["TAG"],
    "body": os.environ["BODY"].strip(),
    "draft": False,
    "prerelease": False,
    "make_latest": "true",
}))')"

    out="$(mktemp)"
    code="$(api -o "$out" -w '%{http_code}' -X POST -d "$payload" \
        "https://api.github.com/repos/$SLUG/releases")"
    if [ "$code" = "201" ]; then
        printf '%-10s created\n' "$t"; created=$((created+1))
    else
        printf '%-10s FAILED (HTTP %s)\n' "$t" "$code"
        grep -oP '"message":\s*"\K[^"]+' "$out" | head -2
        rm -f "$out"; exit 1
    fi
    rm -f "$out"
done

echo
echo "Releases created: $created, skipped: $skipped  (https://github.com/$SLUG/releases)"
