#!/usr/bin/env bash
# Build and boot a small QNX 8.0 x86_64 guest under QEMU, from WSL2 Ubuntu or Linux.
#   build-qemu.sh build   create the image with mkqnximage (once; refuses an existing VM folder)
#   build-qemu.sh run     boot it with user-mode networking: guest port 22 -> host port 2222
#
# Based on QNX's mkqnximage reference and a replayed WSL tutorial (hack/research/qnx-access.md):
# - mkqnximage's own --run uses bridge networking, which gave the guest only a 169.254.x.x
#   address under WSL, so we launch QEMU ourselves with hostfwd instead.
# - Without /dev/kvm QEMU emulates the CPU (slow). QShift checks order and PIDs, never timing.
# VERIFY-ON-GUEST: not run by us yet. Windows-native VMware is the other route (see README.md).
#   QNX_SDP  SDP root (default $HOME/qnx800)   VM_DIR  image folder (default $HOME/qshift-vm)
set -euo pipefail

QNX_SDP=${QNX_SDP:-$HOME/qnx800}
VM_DIR=${VM_DIR:-$HOME/qshift-vm}
KEY_PUB=${KEY_PUB:-$HOME/.ssh/id_ed25519.pub}
die() { echo "build-qemu: $*" >&2; exit 1; }

case "${1:-}" in
build)
    [ -f "$QNX_SDP/qnxsdp-env.sh" ] || die "no $QNX_SDP/qnxsdp-env.sh. Set QNX_SDP."
    [ -e "$VM_DIR" ] && die "$VM_DIR exists. mkqnximage needs a new empty folder; a rebuild also wipes /data."
    [ -f "$KEY_PUB" ] || ssh-keygen -t ed25519 -N "" -f "${KEY_PUB%.pub}"
    # shellcheck disable=SC1091
    source "$QNX_SDP/qnxsdp-env.sh" >/dev/null
    mkdir -p "$VM_DIR" && cd "$VM_DIR"
    # Same options rearview-guard uses with this SDP: no graphics, 2 CPUs, 1 GB, 60 MB /data, root key.
    mkqnximage --type=qemu --arch=x86_64 --graphics=no --cpu=2 --ram=1G --data-size=60 \
        --ssh-ident="$KEY_PUB" --build
    echo "build-qemu: image built in $VM_DIR. Next: $0 run"
    ;;
run)
    [ -f "$VM_DIR/output/ifs.bin" ] || die "no image in $VM_DIR. Run: $0 build"
    command -v qemu-system-x86_64 >/dev/null || die "install QEMU: sudo apt install qemu-system-x86"
    accel=()
    if [ -w /dev/kvm ]; then accel=(-enable-kvm -cpu host); else accel=(-cpu max); echo "build-qemu: no /dev/kvm, using software emulation"; fi
    cd "$VM_DIR"
    echo "build-qemu: booting. Console here (Ctrl-A X quits). From another shell: ssh -p 2222 root@127.0.0.1"
    exec qemu-system-x86_64 -smp 2 "${accel[@]}" -m 1G \
        -drive file=output/disk-qemu.vmdk,if=ide,id=drv0 \
        -netdev user,id=net0,hostfwd=tcp:127.0.0.1:2222-:22 \
        -device virtio-net-pci,netdev=net0,mac=52:54:00:ff:98:86 \
        -pidfile output/qemu.pid -nographic -kernel output/ifs.bin -serial mon:stdio \
        -object rng-random,filename=/dev/urandom,id=rng0 -device virtio-rng-pci,rng=rng0
    ;;
*)
    die "usage: $0 build|run"
    ;;
esac
