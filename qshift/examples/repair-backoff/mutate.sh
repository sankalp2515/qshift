#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
    printf 'Usage: sh mutate.sh PLMS_CONFIG\n' >&2
    exit 1
fi

case "$1" in
    /*|[A-Za-z]:/*) config=$1 ;;
    [A-Za-z]:\\*) config=$(printf '%s' "$1" | tr '\134' '/') ;;
    *) config=./$1 ;;
esac
work=$(mktemp "$config.XXXXXX")
trap 'rm -f "$work"' 0
trap 'exit 1' HUP INT TERM
cp -p "$config" "$work"
sed '/^component "server" {/,/^}/ {
    /task "recovery" {/,/^    }/ {
        s/repair = "RESTART"/repair = "NONE"/
        /^[[:space:]]*max_tries[[:space:]]*=/d
        /^[[:space:]]*wait_time[[:space:]]*=/d
    }
}' "$config" > "$work"
if cmp -s "$config" "$work"; then
    printf 'No restart repair on server in %s\n' "$config" >&2
    exit 1
fi
mv "$work" "$config"
