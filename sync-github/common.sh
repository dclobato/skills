#!/usr/bin/env bash
# Shared validation for the release-replica scripts.

fatal() { printf 'FATAL: %s\n' "$*" >&2; exit 1; }

repository_root() {
    local root
    root="$(git -C "$1" rev-parse --show-toplevel 2>/dev/null)" \
        || fatal "Not a working-tree repository: $1"
    (cd "$root" && pwd -P)
}

github_slug() {
    local url slug
    url="$(git -C "$1" remote get-url origin 2>/dev/null)" \
        || fatal 'Replica has no origin remote'
    case "$url" in
        https://github.com/*) slug="${url#https://github.com/}" ;;
        git@github.com:*) slug="${url#git@github.com:}" ;;
        ssh://git@github.com/*) slug="${url#ssh://git@github.com/}" ;;
        *) fatal 'Replica origin must be an HTTPS or SSH github.com repository URL' ;;
    esac
    slug="${slug%/}"
    slug="${slug%.git}"
    [[ "$slug" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] \
        || fatal 'Replica origin must contain exactly owner/repository, without credentials or query parameters'
    [[ "${slug#*/}" != '.' && "${slug#*/}" != '..' ]] || fatal 'Invalid repository name'
    printf '%s\n' "$slug"
}
