# QNX guest for QShift (backlog B04)

`qshift verify` needs a QNX 8.0 x86_64 guest that has **both** supervisors: SLM (`slm`, `slmctl`) and QPLMS (`plms`, `plmsctrl`). The guest must also accept SSH as root.

**Status (14 Dec):** working on this PC with **Route 3, VirtualBox**. `put-tools.sh` passes against it. Routes 1 and 2 are still untested (VERIFY-ON-GUEST).

## One thing to know first
The image `mkqnximage` builds **does not include QPLMS**. Another hackathon entrant (rearview-guard) found this and copies `plms`, `plmsctrl` and `libplms.so.1` from the installed SDP into the guest. `put-tools.sh` does the same. These come from the SDP packages `com.qnx.qnx800.target.qplms` and `com.qnx.qnx800.target.qplms.utils` (SDP 8.0.5 or newer). If they're missing from your install, add them in QNX Software Center.

## Pick a route
| | Route 1: WSL or Linux + QEMU | Route 2: Windows + VMware Workstation |
|---|---|---|
| SDP install | Linux SDP inside WSL | Windows SDP at `D:\qnx800` |
| Documented by QNX | QEMU on Ubuntu | VMware on Windows x86-64 |
| Our problem | WSL has only 9.3 GB free; the SDP needs about 6.4 GB. No `/dev/kvm`, so QEMU is slow | Needs a VMware install and its sign-in |
| Recommendation | Use it if you move or enlarge WSL | **Default**, since the SDP goes on D: |

### Route 1: QEMU (WSL or Linux)
```bash
export QNX_SDP=$HOME/qnx800
bash qshift/guest/build-qemu.sh build     # once
bash qshift/guest/build-qemu.sh run       # leave this running; it is the console
# in a second shell:
GUEST=root@127.0.0.1 PORT=2222 bash qshift/guest/put-tools.sh
```

### Route 2: VMware (Windows)
In `cmd.exe` (VERIFY-ON-GUEST: commands from QNX's `mkqnximage` reference, not yet run here):
```bat
D:\qnx800\qnxsdp-env.bat
mkdir D:\qshift-vm && cd /d D:\qshift-vm
mkqnximage --type=vmware --arch=x86_64 --graphics=no --cpu=2 --ram=1G --data-size=60 --ssh-ident=%USERPROFILE%\.ssh\id_ed25519.pub --run
mkqnximage --getip
```
Then in Git Bash, with the address `--getip` printed:
```bash
QNX_SDP=/d/qnx800 GUEST=root@<guest ip> PORT=22 bash qshift/guest/put-tools.sh
```

### Route 3: VirtualBox 7.x on Windows (what we use; tested 14 Dec)
VMware wasn't installed here. VirtualBox 6.1.8 failed with `VERR_NEM_VM_CREATE_FAILED` because Hyper-V is on (Docker Desktop needs it), so we installed VirtualBox 7.2.22, which works alongside Hyper-V. In `cmd.exe`:
```bat
call D:\qnx800\qnxsdp-env.bat
set PATH=%PATH%;C:\Program Files\Oracle\VirtualBox
mkdir D:\qshift-vbox && cd /d D:\qshift-vbox
mkqnximage --type=vbox --arch=x86_64 --graphics=no --cpu=2 --ram=1G --data-size=200 --hostname=qshift --ssh-ident=C:/Users/<you>/.ssh/qshift_qnx.pub --build
VBoxManage modifyvm qshift --nic1 nat --natpf1 "ssh,tcp,127.0.0.1,2222,,22" --nested-hw-virt off
VBoxManage startvm qshift --type headless
```
`mkqnximage` asks for a host-only adapter that this VirtualBox doesn't have, hence the switch to NAT. Nested VT-x must be off under Hyper-V. Then, in Git Bash:
```bash
QNX_SDP=/d/qnx800 KEY=$HOME/.ssh/qshift_qnx \
SSH_EXTRA="-o Ciphers=aes128-ctr -o MACs=hmac-sha2-256 -o LogLevel=ERROR" \
bash qshift/guest/put-tools.sh
```
`put-tools.sh` also links the tools into `/system/bin`, because non-interactive SSH on this image has `PATH=/proc/boot:/system/bin`. `SSH_EXTRA` works around `Corrupted MAC on input`, which the default cipher hits over VirtualBox NAT with the virtio card. Stop the VM with `VBoxManage controlvm qshift acpipowerbutton`.

## What `put-tools.sh` checks (acceptance for B04 and B09)
1. SSH works, the guest says `QNX` and the user is root.
2. `plms`, `plmsctrl` and `libplms.so.1` are copied to `/data/qshift/bin`. `slm` and `slmctl` are copied only if the image lacks them.
3. `uname -a`, the four tool paths and the free space on `/data` are written to `qshift/guest/last-check.txt`. This becomes evidence for the README's environment block.
4. `plms -d` dry-runs the config QShift generates for the session-client example. If `plms` rejects it, we fix the emitter (B09).

Then run the real check. `qshift verify` takes an SSH alias, so put the key and cipher in `~/.ssh/config` (we use `Host qshift-qnx` with HostName 127.0.0.1, Port 2222, User root, IdentityFile ~/.ssh/qshift_qnx, Ciphers aes128-ctr, MACs hmac-sha2-256):
```bash
python -m qshift verify examples/session-client/slm.xml --guest qshift-qnx --port 2222 --report report.html
```

## Known traps (from other entrants and the QNX docs)
- `mkqnximage` refuses a non-empty folder, and `--build` wipes `/data`. Run `put-tools.sh` again after any rebuild.
- `/data` is small (about 60 MB). The QPLMS files are well under 1 MB.
- Use `$HOME`, not `~`, after `--ssh-ident=`. Keep SDP paths free of spaces.
- One WSL tutorial saw the stock `sshd` crash at boot. Rearview-guard did not. If SSH fails, use the QEMU console (a root shell) and see `hack/research/qnx-access.md`, section 5.
- Rearview-guard saw QEMU grow the `.vmdk` descriptor on each boot until `/system` failed to mount. If that happens, restore the descriptor from a backup copy.
- Rearview-guard reports that its SDP had no QPLMS examples, so it checked its config syntax with `plms -d`. We do the same.
- `plms -d` prints only "parsing failed". The real reason is in `slog2info | grep plms` on the guest. That's how we found that `term_timeout` must be a bare number and sequence entries must be quoted (fixed in `emit.py`, 14 Dec).

## Guest-specific behaviour we hit (14 Dec)
- QNX `/bin/sh` defines `alias stop='kill -STOP'`, so a shell function named `stop` is a syntax error.
- `plmsctrl` here takes `-i <instance>`, not `-t`.
- `slmctl "restart -s X"` treats stateless dependents as stateful. Use plain `restart X`.
- After a restart, SLM's `stop all` can leave a stateless dependent running and SLM then hangs on SIGTERM. Stop components by name first.
