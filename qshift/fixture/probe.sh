#!/bin/sh
set -eu

component=$1
trace=$2
ready=$3

record() {
    printf '%s\t%s\t%s\n' "$1" "$component" "$$" >> "$trace"
}

on_term() {  # not "stop": QNX sh aliases stop to kill -STOP
    if [ "$component" = server ]; then
        rm -f "$ready"
    fi
    record TERM
    exit 0
}

trap on_term TERM
record START
if [ "$component" = server ]; then
    : > "$ready"
fi
while :; do
    sleep 1
done
