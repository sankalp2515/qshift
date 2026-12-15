#!/bin/sh
set -eu

component=$1
trace=$2
ready=$3

record() {
    if [ -x "${0%/*}/qts" ]; then
        "${0%/*}/qts" record "$trace" "$trace.slog2" "$1" "$component" "$$"
        return
    fi
    printf '%s\t%s\t%s\n' "$1" "$component" "$$" >> "$trace"
}

on_term() {  # not "stop": QNX sh aliases stop to kill -STOP
    trap '' TERM
    if [ "$component" = server ] || [ "$component" = driver ]; then
        rm -f "$ready"
    fi
    record TERM
    exit 0
}

trap on_term TERM
record START
if [ "$component" = server ] || [ "$component" = driver ]; then
    : > "$ready"
fi
while :; do
    sleep 1
done
