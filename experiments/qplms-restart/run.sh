#!/bin/sh
set -eu

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

[ "$(uname -s)" = QNX ] || fail "Requires a QNX target. No evidence was generated."
[ "${1:-}" = --disposable-target ] || fail "Use a disposable development VM and pass --disposable-target."
for tool in plms plmsctrl mktemp awk cmp; do
    command -v "$tool" >/dev/null || fail "Missing required utility: $tool"
done

source_dir=$(cd "$(dirname "$0")" && pwd)
umask 077
work=$(mktemp -d /tmp/qplms-restart.XXXXXX)
trace=$work/events.tsv
instance=

cleanup() {
    if [ -n "$instance" ]; then
        plmsctrl -i "$instance" shutdown >> "$case_dir/shutdown.log" 2>&1 || :
    fi
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

printf 'Evidence directory: %s\n' "$work"
uname -a > "$work/target.txt"
command -v plms plmsctrl >> "$work/target.txt"
cp "$source_dir/probe.sh" "$work/probe.sh"

component() {
    name=$1
    dependency=$2
    printf 'component "%s" {\n' "$name"
    if [ -n "$dependency" ]; then
        printf '    depend = ["server:%s"]\n' "$dependency"
    fi
    cat <<EOF
    task "main" {
        command = "/bin/sh"
        args = "$work/probe.sh $name $trace $work/server.ready"
        exec()
EOF
    if [ "$name" = server ]; then
        printf '        waitfor_pathname("%s/server.ready", 100, 5000)\n' "$work"
    fi
    cat <<EOF
    }
    task "stop" {
        signal = 15
    }
    start_sequence = [main]
    stop_sequence = [stop]
}
EOF
}

wait_for_starts() {
    expected=$1
    for attempt in 1 2 3 4 5 6 7 8 9 10; do
        if awk -v expected="$expected" '$1 == "START" {count++} END {exit !(count >= expected)}' "$trace"; then
            return
        fi
        sleep 1
    done
    fail "Timed out waiting for fixture starts. See $case_dir and $trace."
}

wait_for_unmount() {
    for attempt in 1 2 3 4 5; do
        [ -e "/dev/$instance" ] || return 0
        sleep 1
    done
    fail "Named PLMS instance did not shut down. See $case_dir/shutdown.log."
}

run_case() {
    case_name=$1
    mode=$2
    case_dir=$work/$case_name
    mkdir "$case_dir"
    rm -f "$work/server.ready"
    : > "$trace"
    config=$case_dir/plms.cfg
    {
        component server ""
        component client "$mode"
        component control stateless
    } > "$config"

    plms -d "$config" > "$case_dir/parse.log" 2>&1
    candidate="qplms_lab_${work##*.}_$case_name"
    [ ! -e "/dev/$candidate" ] || fail "PLMS instance already exists: $candidate"
    instance=$candidate
    plms -i "$instance" -D term_timeout=3000 -v -s all "$config" > "$case_dir/plms.log" 2>&1 &
    wait_for_starts 3
    plmsctrl -i "$instance" listall > "$case_dir/before.txt" 2>&1
    printf 'RESTART\n' >> "$trace"
    plmsctrl -i "$instance" restart server > "$case_dir/restart.log" 2>&1
    wait_for_starts 4
    sleep 2
    plmsctrl -i "$instance" listall > "$case_dir/after.txt" 2>&1
    cp "$trace" "$case_dir/events.tsv"
    awk '$1 == "START" {pid[$2] = $3} $1 == "TERM" {delete pid[$2]}
        END {for (name in pid) print name, pid[name]}' "$case_dir/events.tsv" |
        while read -r name pid; do
            kill -0 "$pid" || fail "Expected $name (pid $pid) to be alive. See $case_dir."
            printf '%s %s alive\n' "$name" "$pid"
        done > "$case_dir/liveness.txt"
    if command -v slog2info >/dev/null; then
        slog2info -b plms > "$case_dir/slog2.txt" 2>&1 || :
    fi
    plmsctrl -i "$instance" shutdown > "$case_dir/shutdown.log" 2>&1
    wait_for_unmount
    instance=
}

run_case baseline session
run_case mutated stateless
run_case restored session
cmp "$work/baseline/plms.cfg" "$work/restored/plms.cfg"
sed 's/"server:session"/"server:stateless"/' "$work/baseline/plms.cfg" > "$work/expected-mutation.cfg"
cmp "$work/expected-mutation.cfg" "$work/mutated/plms.cfg"
for case_name in baseline mutated restored; do
    mode=session
    [ "$case_name" != mutated ] || mode=stateless
    printf '\n%s\n' "$case_name"
    awk -v mode="$mode" -f "$source_dir/check.awk" "$work/$case_name/events.tsv"
done
