#!/usr/bin/env bash
# Install the supervisors QShift compares onto a running QNX 8.0 x86_64 guest, then check them.
#
# Why: the image mkqnximage builds does not contain QPLMS (plms, plmsctrl, libplms.so.1). They
# come from the SDP packages com.qnx.qnx800.target.qplms and com.qnx.qnx800.target.qplms.utils
# and are copied here, as rearview-guard does (github.com/Yeahoon-Kim/rearview-guard, scripts/plms_put.sh).
# SLM (slm, slmctl) is copied too if the guest lacks it. Nothing from the SDP is stored in this repo.
#
# Runs from Git Bash on Windows or from WSL/Linux. Needs ssh, scp and python on the host.
#   QNX_SDP   SDP root (default: $HOME/qnx800)   e.g. /d/qnx800 in Git Bash, /mnt/d/qnx800 in WSL
#   GUEST     user@host of the guest (default: root@127.0.0.1)
#   PORT      SSH port (default: 2222, the QEMU user-network forward from build-qemu.sh)
#   KEY       private key file (optional)
#   SSH_EXTRA extra ssh/scp options (optional), e.g. "-o Ciphers=aes128-ctr -o MACs=hmac-sha2-256" for the
#             VirtualBox NAT + virtio "Corrupted MAC on input" problem
#
# Result: tools in /data/qshift/bin on the guest, /data/qshift/env.sh to source,
# guest facts in qshift/guest/last-check.txt, and a plms -d dry run of the example config.
# Tested 14 Dec on QNX 8.0 under VirtualBox 7.2.22 (Route 3 in README.md).
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
project=$(cd "$here/.." && pwd)
QNX_SDP=${QNX_SDP:-$HOME/qnx800}
GUEST=${GUEST:-root@127.0.0.1}
PORT=${PORT:-2222}
REMOTE=/data/qshift
T="$QNX_SDP/target/qnx/x86_64"

opts=(-o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new)
[ -n "${KEY:-}" ] && opts+=(-i "$KEY")
# shellcheck disable=SC2206
[ -n "${SSH_EXTRA:-}" ] && opts+=($SSH_EXTRA)
g_ssh() { ssh "${opts[@]}" -p "$PORT" -n "$GUEST" "$@"; }
g_scp() { scp "${opts[@]}" -P "$PORT" "$@"; }
die() { echo "put-tools: $*" >&2; exit 1; }

# 1. Host side: find the binaries in the SDP.
[ -d "$T" ] || die "no x86_64 target tree at $T. Set QNX_SDP to the SDP root (no spaces in the path)."
need=("$T/usr/sbin/plms" "$T/usr/sbin/plmsctrl" "$T/usr/lib/libplms.so.1")
for f in "${need[@]}"; do
    [ -f "$f" ] || die "missing $f
  QPLMS ships from SDP 8.0.5. In QNX Software Center install com.qnx.qnx800.target.qplms
  and com.qnx.qnx800.target.qplms.utils, or update the SDP baseline. If it cannot be installed,
  this is the 13:00 fallback trigger (switch to H) in hack/STATE.md."
done
find_in_sdp() { find "$T" -type f -name "$1" 2>/dev/null | head -1; }

# 2. Guest side: reachable, and really QNX?
os=$(g_ssh uname -s) || die "cannot ssh to $GUEST port $PORT. Is the guest running? (see qshift/guest/README.md)"
[ "$os" = QNX ] || die "$GUEST reports '$os', not QNX."
[ "$(g_ssh id -u)" = 0 ] || die "the guest user must be root (slmctl needs UID 0)."

# 3. Copy QPLMS, and SLM only if the image lacks it.
g_ssh "mkdir -p $REMOTE/bin"
g_scp "${need[@]}" "$GUEST:$REMOTE/bin/" >/dev/null
for tool in slm slmctl; do
    if g_ssh "command -v $tool" >/dev/null 2>&1; then
        echo "  $tool already on the guest: $(g_ssh "command -v $tool")"
    else
        src=$(find_in_sdp "$tool")
        [ -n "$src" ] || die "$tool is neither on the guest nor in $T"
        g_scp "$src" "$GUEST:$REMOTE/bin/" >/dev/null
        echo "  $tool copied from ${src#"$QNX_SDP"/}"
    fi
done
g_ssh "chmod 755 $REMOTE/bin/* && cat > $REMOTE/env.sh <<'EOF'
PATH=$REMOTE/bin:\$PATH; export PATH
LD_LIBRARY_PATH=$REMOTE/bin\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}; export LD_LIBRARY_PATH
EOF
sync"
# Non-interactive SSH on the mkqnximage guest has PATH=/proc/boot:/system/bin and no
# LD_LIBRARY_PATH, so link the tools into /system/bin and the library into /system/lib
# (tested 14 Dec). Only tools that came from the SDP copy in $REMOTE/bin are linked.
g_ssh "for t in slm slmctl plms plmsctrl; do [ -x $REMOTE/bin/\$t ] && [ ! -e /system/bin/\$t -o -L /system/bin/\$t ] && ln -sf $REMOTE/bin/\$t /system/bin/\$t; done; ln -sf $REMOTE/bin/libplms.so.1 /system/lib/libplms.so.1; :"

# 4. Record what the guest now has (this file is evidence for the README environment block).
check=$(g_ssh ". $REMOTE/env.sh; uname -a; for t in slm slmctl plms plmsctrl; do printf '%s=' \$t; command -v \$t || echo MISSING; done; df -k /data | tail -1")
{ echo "checked: $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "guest: $GUEST:$PORT"; echo "sdp_root: $QNX_SDP"; echo "$check"; } \
    | tee "$here/last-check.txt"
grep -q MISSING <<<"$check" && die "a supervisor is still missing on the guest (see above)."

# 5. Dry run: does plms accept the config QShift generates? (backlog B09)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(cd "$project" && python -m qshift --no-color convert examples/session-client/slm.xml -o "$tmp/qshift.cfg" >/dev/null)
sed -e "s|@FIXTURE_DIR@|$REMOTE/dryrun|g" -e "s|@FIXTURE@|$REMOTE/dryrun/probe.sh|g" \
    -e "s|@TRACE@|$REMOTE/dryrun/events.tsv|g" -e "s|@READY@|$REMOTE/dryrun/server.ready|g" \
    "$tmp/qshift.cfg" > "$tmp/dryrun.cfg"
g_ssh "mkdir -p $REMOTE/dryrun"
g_scp "$tmp/dryrun.cfg" "$GUEST:$REMOTE/dryrun/" >/dev/null
out=$(g_ssh ". $REMOTE/env.sh; plms -d $REMOTE/dryrun/dryrun.cfg 2>&1; echo plms_dry_run_rc=\$?")
echo "$out"
grep -q '^plms_dry_run_rc=0$' <<<"$out" || die "plms rejected the generated config (see above). Fix the emitter (B09)."
echo "put-tools: OK. SLM and QPLMS are on $GUEST, and plms accepts QShift's generated config."
