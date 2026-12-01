#!/bin/sh
set -eu

if [ "$#" -lt 3 ]; then
    printf 'Usage: run-check.sh <checkout> <full-sha> <command> [args...]\n' >&2
    exit 125
fi

checkout=$(CDPATH= cd -- "$1" && pwd -P) || exit 125
expected_commit=$2
shift 2

verify_checkout() {
    root=$(git -C "$checkout" rev-parse --show-toplevel) || return 1
    actual_commit=$(git -C "$checkout" rev-parse --verify HEAD) || return 1
    if [ "$root" != "$checkout" ] || [ "$actual_commit" != "$expected_commit" ]; then
        printf 'Invalid checkout. Expected repository root at detached commit %s, found %s at %s.\n' \
            "$expected_commit" "$actual_commit" "$root" >&2
        return 1
    fi

    if git -C "$checkout" symbolic-ref --quiet HEAD >/dev/null; then
        printf 'Invalid checkout. Detach HEAD at %s.\n' "$expected_commit" >&2
        return 1
    fi

    changes=$(git -C "$checkout" status --porcelain=v1 --untracked-files=no --ignore-submodules=none) || return 1
    if [ -n "$changes" ]; then
        printf 'Invalid checkout. Tracked files differ from %s.\n' "$expected_commit" >&2
        return 1
    fi
}

verify_checkout || exit 125

check_status=0
(cd "$checkout" && "$@") || check_status=$?

verify_checkout || exit 125
printf 'Verified checkout %s. Check exit status %s.\n' "$expected_commit" "$check_status" >&2
exit "$check_status"
