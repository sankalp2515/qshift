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
[ -f "$config" ] || { printf 'Config not found: %s\n' "$config" >&2; exit 1; }

work=${config%/*}/.qshift-mutate.$$
(umask 077; mkdir "$work")
trap 'rm -f "$work/config"; rmdir "$work"' 0
trap 'exit 1' HUP INT TERM
cp -p "$config" "$work/config"
sed '/^[[:space:]]*component[[:space:]][[:space:]]*"client"[[:space:]]*{/,/^}/ {
    /^[[:space:]]*depend[[:space:]]*=/s/"server:session"/"server:stateless"/
}' "$config" > "$work/config"
if cmp -s "$config" "$work/config"; then
    printf 'No server:session dependency on client in %s\n' "$config" >&2
    exit 1
fi
mv "$work/config" "$config"
