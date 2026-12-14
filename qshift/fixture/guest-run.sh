#!/bin/sh
set -eu

fail() {
    printf 'qshift: %s\n' "$*" >&2
    exit 1
}

[ "$(uname -s)" = QNX ] || fail "Requires a QNX guest. No evidence was generated."
[ "$#" -ge 1 ] && [ "$#" -le 2 ] || fail "Usage: guest-run.sh RUN_DIR [restart]"
[ "${2:-restart}" = restart ] || fail "Only restart is supported on the guest."
for tool in slm slmctl plms plmsctrl awk sed cp sleep id; do
    command -v "$tool" >/dev/null || fail "Missing required utility: $tool"
done
[ "$(id -u)" = 0 ] || fail "The guest SSH user must have UID 0 for slmctl."

run_dir=$(CDPATH= cd -- "$1" && pwd -P) || fail "Cannot open run directory: $1"
case "$run_dir" in
    *[!A-Za-z0-9_./-]*) fail "Run directory must use plain path characters: $run_dir" ;;
esac
fixture=$run_dir/probe.sh
[ -r "$fixture" ] || fail "Missing fixture: $fixture"
[ -r "$run_dir/slm/config.xml" ] || fail "Missing slm/config.xml in $run_dir"
[ -r "$run_dir/plms/config.cfg" ] || fail "Missing plms/config.cfg in $run_dir"
for case_dir in "$run_dir/slm" "$run_dir/plms"; do
    [ ! -e "$case_dir/probe-events.tsv" ] || fail "Use a fresh run directory: $case_dir"
    [ ! -e "$case_dir/server.ready" ] || fail "Stale readiness path: $case_dir/server.ready"
done
umask 077

guest_uname=$(uname -a)
{
    printf 'uname=%s\n' "$guest_uname"
    for tool in slm slmctl plms plmsctrl; do
        printf '%s=%s\n' "$tool" "$(command -v "$tool")"
    done
    # VERIFY-ON-GUEST: the SDP version is optional. Confirm whether the image
    # exposes it via QNX_SDP_VERSION. uname identifies the kernel release.
    printf 'sdp=%s\n' "${QNX_SDP_VERSION:-}"
} > "$run_dir/guest.txt"

slm_path=/dev/qshift_slm_$$
instance=qshift_plms_$$
plms_path=/dev/$instance
[ ! -e "$slm_path" ] && [ ! -e "$plms_path" ] || fail "Control endpoint already exists."
supervisor=
daemon_pid=

wait_for_unmount() {
    remaining=10
    while [ -e "$1" ]; do
        [ "$remaining" -gt 0 ] || return 1
        sleep 1
        remaining=$((remaining - 1))
    done
}

stop_supervisor() {
    case "$supervisor" in
        slm)
            # VERIFY-ON-GUEST: verify that "stop all" and TERM of the launched
            # SLM PID (with -x all) stop the probes and remove the endpoint.
            # Observed on QNX 8.0 (14 Dec): after "restart server", "stop all" leaves the
            # stateless dependent running and SLM then hangs on TERM. Stopping each
            # component by name, last-listed first, shuts it down cleanly.
            if [ -e "$slm_path" ]; then
                slmctl -n "$slm_path" "stop all" >> "$case_dir/ctl.log" 2>&1 || :
                for comp in $(slmctl -n "$slm_path" listall 2>/dev/null | awk 'NF {n[++i] = $1} END {while (i) print n[i--]}'); do
                    slmctl -n "$slm_path" "stop $comp" >> "$case_dir/ctl.log" 2>&1 || :
                done
            fi
            kill -TERM "$daemon_pid" 2>/dev/null || :
            wait_for_unmount "$slm_path" || return 1
            ;;
        plms)
            # Observed on QNX 8.0 (14 Dec): this plmsctrl takes -i for the named
            # instance. Check the installed client and its /dev unmount behavior.
            if [ -e "$plms_path" ]; then
                plmsctrl -i "$instance" shutdown >> "$case_dir/ctl.log" 2>&1 || return 1
            else
                kill -TERM "$daemon_pid" 2>/dev/null || :
            fi
            wait_for_unmount "$plms_path" || return 1
            ;;
    esac
    if [ -n "$daemon_pid" ]; then
        remaining=10
        while kill -0 "$daemon_pid" 2>/dev/null; do
            [ "$remaining" -gt 0 ] || return 1
            sleep 1
            remaining=$((remaining - 1))
        done
        wait "$daemon_pid" 2>/dev/null || :
    fi
    supervisor=
    daemon_pid=
}

cleanup() {
    if [ -n "$supervisor" ]; then
        stop_supervisor || printf 'qshift: cleanup failed for %s, see %s\n' "$supervisor" "$case_dir" >&2
    fi
}
trap cleanup 0
trap 'exit 1' HUP INT TERM

wait_for_starts() {
    remaining=15
    while [ "$remaining" -gt 0 ]; do
        if awk -v expected="$1" '
            $1 == "START" {count++}
            END {exit !(count >= expected)}
        ' "$trace"; then
            return 0
        fi
        sleep 1
        remaining=$((remaining - 1))
    done
    return 1
}

slm_control() {
    slmctl -n "$slm_path" "$@"
}

plms_control() {
    plmsctrl -i "$instance" "$@"
}

run_case() {
    name=$1
    case_dir=$run_dir/$name
    trace=$case_dir/probe-events.tsv
    config=$case_dir/$2
    rendered=$case_dir/guest-$2
    control=${name}_control
    : > "$trace"
    : > "$case_dir/ctl.log"
    sed -e "s|@FIXTURE@|$fixture|g" \
        -e "s|@FIXTURE_DIR@|$case_dir|g" \
        -e "s|@TRACE@|$trace|g" \
        -e "s|@READY@|$case_dir/server.ready|g" \
        "$config" > "$rendered"

    if [ "$name" = slm ]; then
        slm -n "$slm_path" -s all -x all -v -V "$rendered" > "$case_dir/daemon.log" 2>&1 &
    else
        plms -d "$rendered" >> "$case_dir/ctl.log" 2>&1 ||
            fail "PLMS config rejected. See $case_dir/ctl.log."
        plms -i "$instance" -D term_timeout=3000 -v -s all "$rendered" > "$case_dir/daemon.log" 2>&1 &
    fi
    daemon_pid=$!
    supervisor=$name

    wait_for_starts 3 || fail "Timed out waiting for three $name STARTs. See $case_dir."
    "$control" "listall" > "$case_dir/before.txt" 2>&1 ||
        fail "Could not capture $name status before restart. See $case_dir/before.txt."
    printf 'RESTART\n' >> "$trace"
    if [ "$name" = slm ]; then
        slm_control "restart server" >> "$case_dir/ctl.log" 2>&1 ||
            fail "SLM restart failed. See $case_dir/ctl.log."
    else
        plms_control restart server >> "$case_dir/ctl.log" 2>&1 ||
            fail "PLMS restart failed. See $case_dir/ctl.log."
    fi
    # Capture even when the operation produces no new STARTs so it can fail
    # the verdict. A stateless client legitimately produces no new START.
    if wait_for_starts 5; then
        sleep 2
    fi
    "$control" "listall" > "$case_dir/after.txt" 2>&1 ||
        fail "Could not capture $name status after restart. See $case_dir/after.txt."

    # Freeze the trace before shutdown, which generates additional TERM rows.
    cp "$trace" "$case_dir/captured.tsv"
    awk '$1 == "START" && $3 ~ /^[1-9][0-9]*$/ {pid[$2] = $3}
        END {for (name in pid) print name, pid[name]}' "$case_dir/captured.tsv" > "$case_dir/pids.txt"
    while read -r component pid; do
        if kill -0 "$pid" 2>/dev/null; then
            printf '%s %s alive\n' "$component" "$pid"
        else
            printf '%s %s dead\n' "$component" "$pid"
        fi
    done < "$case_dir/pids.txt" > "$case_dir/liveness.txt"
    if command -v slog2info >/dev/null; then
        slog2info > "$case_dir/slog2.txt" 2>&1 || :
    fi
    stop_supervisor || fail "$name did not shut down cleanly. See $case_dir/ctl.log."
    cp "$case_dir/captured.tsv" "$case_dir/events.tsv"
}

run_case slm config.xml
run_case plms config.cfg
