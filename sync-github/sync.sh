#!/usr/bin/env bash
#  Copyright (c) 2026 The NOCA Authors (see AUTHORS)
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#
# Replay release tags into the public GitHub replica, one squashed commit per
# release. Never pushes: the caller reviews and pushes.
#
# Usage: sync.sh [--dry-run] [--exclude relative-path]... <source-path> <replica-path>

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

DRY_RUN=0
EXCLUDES=()
PATHS=()
while [ "$#" -gt 0 ]; do
    case "$1" in
        --dry-run) DRY_RUN=1; shift ;;
        --exclude)
            [ "$#" -ge 2 ] || fatal '--exclude requires a repository-relative path'
            EXCLUDES+=("$2"); shift 2 ;;
        --) shift; PATHS+=("$@"); break ;;
        -*) fatal "Unknown option: $1" ;;
        *) PATHS+=("$1"); shift ;;
    esac
done
[ "${#PATHS[@]}" -eq 2 ] \
    || fatal 'Usage: sync.sh [--dry-run] [--exclude relative-path]... <source-path> <replica-path>'
for e in "${EXCLUDES[@]}"; do
    [[ "$e" != *$'\n'* && "$e" != *$'\r'* ]] \
        || fatal 'Exclusions cannot contain line breaks'
    [[ -n "$e" && "$e" != /* && "$e" != */ && "$e" != *//* ]] \
        || fatal "Exclusion must be a normalized relative path: $e"
    IFS=/ read -r -a components <<< "$e"
    for component in "${components[@]}"; do
        [[ "$component" != '.' && "$component" != '..' && "$component" != '.git' ]] \
            || fatal "Unsafe exclusion: $e"
    done
done
SRC="$(repository_root "${PATHS[0]}")"
DST="$(repository_root "${PATHS[1]}")"
[[ "$SRC" != "$DST" && "$SRC/" != "$DST/"* && "$DST/" != "$SRC/"* ]] \
    || fatal 'Source and replica must be separate, non-nested repositories'
SLUG="$(github_slug "$DST")"
BRANCH="$(git -C "$DST" symbolic-ref --quiet --short HEAD)" \
    || fatal 'Replica must be on a branch, not detached HEAD'
[ -z "$(git -C "$DST" status --porcelain --untracked-files=all --ignored)" ] \
    || fatal 'Replica must be clean, with no untracked or ignored files'
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

export_filtered() {  # $1 = tag, $2 = destination dir
    rm -rf -- "$2"; mkdir -p -- "$2"
    git -C "$SRC" archive "$1" | tar -x -C "$2"
    # Remove literal relative paths without following a symlinked parent.
    python3 - "$2" "${EXCLUDES[@]}" <<'PYFILTER'
from pathlib import Path
import shutil
import sys
root = Path(sys.argv[1])
for name in sys.argv[2:]:
    path = root / name
    if any(parent.is_symlink() for parent in path.parents if parent != root):
        continue
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
PYFILTER
}

# The last synced release is the newest tag the replica and the source share.
LAST=""
for t in $(git -C "$DST" tag --sort=v:refname); do
    git -C "$SRC" rev-parse -q --verify "refs/tags/$t" >/dev/null && LAST="$t"
done
[ -n "$LAST" ] || { echo "FATAL: no shared tag between $SRC and $DST"; exit 1; }

[ "$(git -C "$DST" rev-parse HEAD)" = "$(git -C "$DST" rev-parse "refs/tags/$LAST^{commit}")" ] \
    || fatal 'Replica HEAD must match its latest shared release tag'
PENDING=()
found=0
while IFS= read -r t; do
    if [ "$found" = 1 ]; then PENDING+=("$t"); fi
    if [ "$t" = "$LAST" ]; then found=1; fi
done < <(git -C "$SRC" tag --sort=v:refname)
previous="$LAST"
for t in "${PENDING[@]}"; do
    git -C "$DST" show-ref --verify --quiet "refs/tags/$t" \
        && fatal "Replica already has pending tag: $t"
    git -C "$SRC" merge-base --is-ancestor "refs/tags/$previous^{commit}" "refs/tags/$t^{commit}" \
        || fatal "Release tags must follow source ancestry: $previous -> $t"
    previous="$t"
done

# The replica must still match the release it claims, or a replay would bury
# whatever drifted in the next squashed commit.
export_filtered "$LAST" "$WORK/base"
if ! diff -rq --no-dereference -x '.git' "$WORK/base" "$DST" > "$WORK/drift.txt" 2>&1; then
    echo "FATAL: $DST does not match its own $LAST tag:"; head -20 "$WORK/drift.txt"; exit 1
fi

echo "Last synced: $LAST"
printf 'Target:      https://github.com/%s (%s)\n' "$SLUG" "$BRANCH"
printf 'To replay:  '; printf ' %s' "${PENDING[@]}"; printf '\n'
if [ "${#PENDING[@]}" -eq 0 ]; then echo 'Up to date.'; exit 0; fi
if [ "$DRY_RUN" = 1 ]; then echo "(dry run — nothing written)"; exit 0; fi

prev="$LAST"
for t in "${PENDING[@]}"; do
    v="${t#v}"
    export_filtered "$t" "$WORK/export"

    rsync -a --checksum --delete --exclude='/.git' "$WORK/export/" "$DST/"
    find "$DST" -mindepth 1 -depth -type d -empty -not -path "$DST/.git" -not -path "$DST/.git/*" -delete

    if ! diff -rq --no-dereference -x '.git' "$WORK/export" "$DST" > "$WORK/diff.txt" 2>&1; then
        echo "FATAL: tree mismatch at $t"; head -20 "$WORK/diff.txt"; exit 1
    fi

    # Body is that release's CHANGELOG section. A release the generator skipped
    # falls back to its commit subjects rather than shipping an empty message.
    {
        echo "chore(release): bump version to $v"
        echo
        git -C "$SRC" show "$t:CHANGELOG.md" > "$WORK/changelog.txt" 2>/dev/null || : > "$WORK/changelog.txt"
        section="$(awk -v ver="## [$v]" \
            'index($0,ver)==1{f=1;print;next} f&&/^## \[/{exit} f{print}' "$WORK/changelog.txt")"
        if [ -n "$section" ]; then
            printf '%s\n' "$section"
        else
            echo "## [$v]"
            echo
            echo "No CHANGELOG entry was generated for this release. Commits since $prev:"
            echo
            git -C "$SRC" log --reverse --format='- %s' "$prev..$t"
        fi
    } > "$WORK/msg.txt"

    date="$(git -C "$SRC" log -1 --format=%cI "$t")"
    git -C "$DST" add -A
    GIT_AUTHOR_DATE="$date" GIT_COMMITTER_DATE="$date" \
        git -C "$DST" commit -q --allow-empty -F "$WORK/msg.txt"
    # Annotated, not lightweight: `git push --follow-tags` ignores lightweight
    # tags, which silently leaves every replayed release untagged on the remote.
    GIT_COMMITTER_DATE="$date" git -C "$DST" tag -a "$t" -m "chore(release): bump version to $v"

    stat="$(git -C "$DST" show --shortstat --format='' HEAD | tr -d '\n' | sed 's/^ *//')"
    printf '%-10s %s  |  %s\n' "$t" "$date" "${stat:-EMPTY COMMIT}"
    prev="$t"
done

echo
printf 'Done. %s is at %s, unpushed. Review, then:\n' "$DST" "$prev"
printf 'git -C %q push origin %q --follow-tags\n' "$DST" "$BRANCH"
