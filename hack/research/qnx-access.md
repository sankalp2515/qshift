# QNX 8.0 access: license, SDP, and a runnable target without hardware

Researched 14 Dec 2026 (web pages only; nothing signed up, installed or downloaded).
Deadline per Devpost: 15 Dec 2026, 2:00 PM ET (= 12:30 AM IST on 16 Dec). The brief said "evening IST"; the Devpost page says 2 PM EST. Use the Devpost time.

## Bottom line

- The license is free and self-service (myQNX account, accept, deploy). QNX says allow up to 1 hour for it to appear in the profile. Approval is not documented as instant; budget 1 hour of wall-clock risk.
- A first booted QNX shell is realistic in about 90 to 120 minutes from a standing start. The only fully documented WSL2 route (below) needs no KVM and booted in under 20 s once the image existed.
- The hackathon explicitly says QEMU is acceptable. No hardware needed.
- The long pole is the SDP download (several GB) after the license lands. Start the license request first thing.

## 1. License, Software Center, SDP 8.0

Sources:
- https://www.qnx.com/getqnx and https://www.qnx.com/products/everywhere/
- https://qnx.software/en/developers/get-started/qnx-everywhere (steps + FAQ)
- https://www.qnx.com/developers/docs/qnxeverywhere/introduction.html
- https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/about.html ("Get QNX" steps)

Official sequence: (1) create/log in to myQNX, (2) complete the QNX Everywhere license form, (3) receive license, then accept AND deploy it in myQNX License Manager, (4) install QNX Software Center (QSC), (5) install SDP 8.0 through QSC.

Human-only steps:
| Step | Human? | Notes |
|---|---|---|
| myQNX sign-up | yes | Email verification is standard for account creation; not explicitly documented on the pages I read. Support address for login problems: myqnx@blackberry.com |
| Complete license form, accept non-commercial terms (QDL) | yes | Terms: https://www.qnx.com/download/feature.html?programid=51624 . Non-commercial only; hackathon use is promoted by the organiser. |
| Wait for license | wait | FAQ: "allow up to 1 hour to see your QNX Everywhere, non-commercial license in your myQNX profile after initiating the deployment". One community post titled "no approvals or sales people needed" (https://forums.openqnx.com/t/topic/47580) suggests no manual review, but that is a forum claim. |
| Accept + deploy license in myQNX License Manager | yes | Accepting alone is not enough; deploy too (dev.to tutorial, below). Without it the CLI reports `Cannot read the array length because "allrepos" is null` (from the Devpost project qnx-agent-bridge). |
| Download QSC installer (needs login) | yes | The download is gated on having a license assigned; otherwise it asks for a product serial number. |
| Enter myQNX credentials into QSC | yes | Do not give the password to an agent; the human types it. |

Software Center on the two hosts:
- Linux/WSL: download the "Linux Hosts" installer `qnx-setup-<ver>-linux.run`, `chmod +x`, run as normal user (no sudo). Installs to `~/qnx/qnxsoftwarecenter`. SDP goes in `~/qnx800`. Source: https://qnx.software/en/blog/2026/using-qnx-sdp-with-wsl2-on-windows . Headless install is possible with `qnxsoftwarecenter_clt -myqnx.user ... -addLicenseKey ... -cleanInstall -mirrorBaseline qnx800 -installBaseline com.qnx.qnx800 -destination ~/qnx800`. GUI in WSL needs `sudo apt install -y default-jre libswt-gtk-4-java` and WSLg.
- Windows native also works (SDP 8.0 supports Windows and x86-64 Linux glibc hosts: https://public-docs.ferrocene.dev/main/targets/qnx8-manual/targets/x86_64-pc-qnx.html ). The Devpost project https://devpost.com/software/qnx-agent-bridge notes the QSC CLI rejects paths containing spaces, so use `C:\qnxws` / `C:\qnx800`, not `E:\Codex Projects\...`.
- Sizes (from https://practicaldev-herokuapp-com.freetls.fastly.net/adedayoke/run-qnx-80-on-windows-with-wsl2-and-capture-your-first-kernel-trace-5ekg ): QSC about 100 MB, SDP 8.0 installer lists 6.4 GB (3.5 GB on disk), qemu-system-x86 about 49 MB. The Quick Start QEMU package lists 20 GB; skip it unless you need the Developer Desktop.

Check the install: `source ~/qnx800/qnxsdp-env.sh; qcc` should print "cc: no files to process".

## 2. Fastest runnable target without hardware

Official host support table for mkqnximage (https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkqnximage.html): VMware on Windows x86-64; VirtualBox on Windows x86-64; QEMU on Ubuntu x86-64 and AArch64. The page header says mkqnximage "Runs on: Linux, Microsoft Windows". WSL2 Ubuntu is not listed but is the documented-by-QNX-blog host for SDP (https://qnx.software/en/blog/2026/using-qnx-sdp-with-wsl2-on-windows, which installs QEMU in WSL and says VMs can be made with mkqnximage).

| Option | Host needed | Time to first shell (estimate) | Notes |
|---|---|---|---|
| A. WSL2 Ubuntu 24.04 + `mkqnximage --type=qemu --arch=x86_64 --build`, launched with a custom QEMU command (TCG, no KVM, user-mode net, port 2222 forward) | WSL2 | After SDP installed: image build about 7 s, boot under 20 s. Whole tutorial about 90 min, mostly download | Only route with a written, replayed transcript on WSL (steps 4 to 7 replayed 9 Nov 2026). Image about 170 MB, VM 1 GB RAM, laptop with 8 GB RAM fine. Source: dev.to tutorial above, originally https://github.com/Adedayoke/kevlint/blob/main/docs/tutorial-qnx-wsl.md |
| B. mkqnximage `--type=vmware` / `--type=virtualbox` on Windows | Windows native SDP | Not timed. Needs Windows SDP install, VMware/VirtualBox installed | VMware is the only one with graphics. x86_64 only. Not verified by anyone I found on this machine type. |
| C. Quick Start Target Image for QEMU (Developer Desktop: XFCE, gcc/clang/python/cmake/git on target) | Ubuntu 22.04/24.04 (docs); KVM assumed | 20 GB package plus unpack script, then `mkqnximage --run` (default 8 CPUs, 4 GB RAM) | Docs: https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/getting_started.html and https://qnx.software/en/blog/2026/qnx-self-hosted-developer-desktop . Heavy for WSL2 without KVM (software emulation of 8 CPUs, graphics). Windows/macOS QEMU images are listed as "coming". Not recommended for tonight. |
| D. Native Windows QEMU with WHPX | Windows | Not timed | Precedent: qnx-agent-bridge (https://devpost.com/software/qnx-agent-bridge) boots the same QSTI QEMU image on Windows with WHPX falling back to TCG, user-mode net, builtin RNG, serial console, `Ctrl-A x` exits. Needs "Windows Hypervisor Platform" feature. Unofficial. |
| E. Raspberry Pi 4/5 QSTI | Needs a Pi 4 or 5 (8 GB recommended), 32 GB SD, HDMI, USB keyboard | N/A: no hardware confirmed | Package `com.qnx.qnx800.quickstart.rpi5` / `.rpi4`. Source: https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti/intro.html . Skip. |

Recommendation: Option A. The official `mkqnximage --run` uses bridge networking and, per the tutorial, the guest only got a 169.254.x.x address under WSL; use the user-mode networking script instead. The tutorial's launch command:

```
qemu-system-x86_64 -smp 2 --cpu max -m 1G \
  -drive file=output/disk-qemu.vmdk,if=ide,id=drv0 \
  -netdev user,id=net0,hostfwd=tcp::2222-:22 \
  -device virtio-net-pci,netdev=net0,mac=52:54:00:ff:98:86 \
  -pidfile output/qemu.pid -nographic -kernel output/ifs.bin -serial mon:stdio \
  -object rng-random,filename=/dev/urandom,id=rng0 -device virtio-rng-pci,rng=rng0
```

Build command: `mkqnximage --type=qemu --arch=x86_64 --ssh-ident=$HOME/.ssh/id_ed25519.pub --build` in a new empty directory (use `$HOME`, not `~`). `mkqnximage` refuses non-empty dirs. To enable SSH the tutorial appends to `local/snippets/ifs_env.custom` and `local/snippets/system_files.custom` (sshd-auth / sshd-session symlinks) and rebuilds; then runs its own sshd with `UsePAM no` from the console because the stock sshd memory-faults at boot.

If the QEMU window/console is enough, SSH is optional: the console is a root shell with no login, and files can be added to the image via mkqnximage snippets, so a binary can be baked in and run from the serial console.

## 3. What the free SDP 8.0 includes

Evidence level is low for most of this. The non-commercial license is for "the full QNX SDP 8.0 ... including the QNX OS, our advanced toolchain, and debugging utilities" (https://qnx.software/en/developers/get-started/getting-started-guide). I found no per-component entitlement list.

| Item | Finding | Source |
|---|---|---|
| PLMS (`plms`, `libplms`, `plmsctrl`) | Documented in the SDP 8.0 docs ("QNX SDP 8.0 PLMS User's Guide", page updated 5 Nov 2026). Release notes: "PLMS ... has been introduced" in SDP 8.0.5. Doc calls it "safety-certified". Components: plms binary, libplms, plmsctrl. Whether the free licence's QSC repo serves 8.0.5 or later is unverified. Check `ls ~/qnx800` / QSC "Installed" tab and look for `plms` under `target/qnx/*/bin` after install. | https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_overview.html ; https://www.qnx.com/developers/docs/relnotes8.0/com.qnx.doc.release_notes/topic/8.0.5_prod_release_notes/8.0.5_rn.html |
| `secpolgenerate` | Documented utility in SDP 8.0 utilities reference; "Runs on: QNX OS". Needs `libsecpol-gen.so.1` and a secpol-enabled boot image. Whether the tools ship in the free package and whether the QEMU mkqnximage image has a security policy enabled is unverified. | https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/secpolgenerate.html |
| `slm` | Utilities-reference page exists in 8.0 docs (content not read). Binary availability on the free SDP unverified. | https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/s/slm.html |
| `mkqnximage` | Confirmed in SDP (`~/qnx800/host/common/bin/mkqnximage` in tutorial). | dev.to tutorial |
| `qcc` | Confirmed (x86_64 Linux host). Cross targets x86_64 and aarch64le are supported by mkqnximage (`--arch=x86_64|aarch64le`). | mkqnximage page |
| `tracelogger`, `traceprinter`, instrumented kernel `procnto-smp-instr` | Confirmed present and working in the tutorial. | dev.to tutorial |
| gcov / valgrind | Not verified. Neither is confirmed in the SDP; valgrind and many tools exist as open-source ports (https://oss.qnx.com/, https://github.com/qnx-ports). | |
| Python on target | Not in the stock mkqnximage image as far as I could tell. The Developer Desktop QSTI includes Python, gcc, clang, cmake, git on target. Python 3 ports exist in qnx-ports. | https://qnx.software/en/blog/2026/qnx-self-hosted-developer-desktop |
| Hypervisor | Free licence also covers the QNX Hypervisor per Devpost. | https://qnx.devpost.com/ |

## 4. Hackathon-specific guidance

Sources: https://qnx.devpost.com/ , https://qnx.devpost.com/resources , https://qnx.devpost.com/updates (Devpost Rules page itself not re-read here).

- "No target hardware required; QEMU works, and so does a Raspberry Pi 5." Stated on the main page. A QEMU target is explicitly acceptable.
- Eligible project: runs on QNX 8.0 on any supported target including QEMU, OR a host tool that builds/tests/analyses/supports software targeting QNX 8.0.
- Submission must contain: public GitHub/GitLab/Bitbucket repo with open-source licence file detectable at top; build and run instructions stating QNX version, target (hardware or QEMU) and toolchain; description pointing reviewers to the QNX files/functions/output; demo video under 3 min on YouTube showing the project on the device it was built for; one category.
- Must "show that the project genuinely builds for or runs on QNX 8.0, not merely that QNX 8.0 is named". POSIX code, Python, ports and host tools are eligible when the connection is clear.
- Update posts: "One week left: your submission checklist" (https://qnx.devpost.com/updates/47609-one-week-left-your-submission-checklist) and "Avoid these common submission mistakes" (https://qnx.devpost.com/updates/47608-avoid-these-common-submission-mistakes). Resources and Discord: https://discord.gg/Jj4EkkrFTT (the QNX Everywhere docs also list https://discord.com/invite/nF3UE97RND).
- Resources page lists a recorded build session "Developing on QNX 8.0 with VS Code" (https://www.youtube.com/watch?v=wED19xeEhUg), sample projects (https://gitlab.com/qnx/projects, https://gitlab.com/qnx/sample-apps), Codelabs (https://qnx.github.io/codelabs/; the listing page rendered empty to my scraper, so I could not list specific codelabs).
- No provided downloadable hackathon image found. The "image" is the Quick Start Target Image from QSC.
- Bonus prizes: Best Codelab/Tutorial ($3,500, must be written during the submission period) and Best Use of QNX-specific Technologies (message passing, resource managers, microkernel, boot customization, real-time services, security policies).
- Precedent entries already online (for sense of bar and honest-evidence style): qnx-agent-bridge (host tool, Windows + WHPX), QNX Build Doctor (https://devpost.com/software/qnx-build-doctor-8r532c), Adedayoke/kevlint tutorial, Emart29/qnx-rtcheck (tracelogger-based timing checks in CI).

## 5. Known pitfalls

1. WSL2 and KVM: QNX's own QEMU guide only says Ubuntu 22.04/24.04 and does not mention WSL (noted explicitly by the dev.to author). The replayed tutorial used QEMU without KVM (TCG, `--cpu max`). Timings are not real-time measurements; fine for functional demo, bad for "microsecond" claims. Do not state latency numbers measured under TCG as real.
2. Nested virtualization in WSL2: `/dev/kvm` is possible on Windows 11 with nested virtualization enabled and the user in the `kvm` group (https://gist.github.com/startergo/4428c78ace77d229357b4a205f38a57a , https://stackoverflow.com/questions/62768439/cannot-instantiate-qemu-kvm-vm-inside-wsl2-windows-subsystem-for-linux-2-on-wi ), and the QNX WSL blog suggests `sudo usermod -aG kvm <user>`. Not tested with QNX images by anyone I found; try `ls -l /dev/kvm` and `kvm-ok`. If present, add `-enable-kvm -cpu host` to the QEMU line. If it fails, fall back to TCG.
3. Networking: `mkqnximage --run` bridge networking gave a 169.254.x.x address under WSL; use user-mode networking with `hostfwd=tcp::2222-:22`.
4. SSH: stock image `sshd` crashes at boot (PAM) and lacks `sshd-auth`. Workaround in tutorial steps 4 and 6. `mkqnximage --build` rebuilds all partitions including `/data`, erasing files placed there.
5. Paths with spaces break the QSC CLI (Windows SDP). Work in `~` inside WSL, not `/mnt/e/Codex Projects`; tutorial also says nothing was tested under `/mnt/c`.
6. Do not use `~` after `=` in `--ssh-ident=`; use `$HOME`.
7. Disk: need about 7 GB free in WSL for SDP; 20 GB more for the Quick Start QEMU package. Developer Desktop under TCG would be very slow.
8. SDP 8.0 needs `source ~/qnx800/qnxsdp-env.sh` in every new terminal.
9. Non-commercial licence: individual use. Do not use the free licence for anything commercial; the repo must be open source anyway.
10. License propagation delay of up to 1 hour; plan other work during it.

## Morning step list for the human (in order)

| # | Action | Who | Est. time |
|---|---|---|---|
| 1 | Open https://www.qnx.com/getqnx, create or log in to myQNX, verify email if asked, fill the QNX Everywhere form, accept terms | human | 10 min, plus mailbox check |
| 2 | In myQNX License Manager: accept and deploy the licence. Check the profile "Registered Products" | human | 5 min; wait up to 60 min for it to appear |
| 3 | While waiting: in WSL2 (Ubuntu 24.04), `sudo apt update`, install `qemu-system-x86 bridge-utils default-jre libswt-gtk-4-java`; `ssh-keygen -t ed25519`; check `ls -l /dev/kvm`; confirm 10 GB free; confirm `$DISPLAY` is set (WSLg) | human or agent | 15 min |
| 4 | Download QSC "Linux Hosts" `.run` from the QNX download page (needs login), copy to `~`, `chmod +x`, run it | human (login), agent can run the copy/chmod | 10 min |
| 5 | In QSC: sign in (human types password), install QNX SDP 8.0 into `~/qnx800`. Skip the 20 GB Quick Start image | human, then wait | 30 to 60 min download |
| 6 | Verify: `source ~/qnx800/qnxsdp-env.sh; which qcc mkqnximage; qcc` prints "no files to process" | agent | 2 min |
| 7 | Verify what the install contains: `find ~/qnx800 -name 'plms*' -o -name 'slm*' -o -name 'secpol*'`, `ls ~/qnx800/target/qnx/*/usr/bin | head`; record results in this file | agent | 5 min |
| 8 | Build and boot QEMU image: `mkdir ~/qnxvm && cd ~/qnxvm && mkqnximage --type=qemu --arch=x86_64 --ssh-ident=$HOME/.ssh/id_ed25519.pub --build`, apply the snippet appends, rebuild, run the script above | agent | 15 min |
| 9 | Hello world: `qcc -V gcc_ntox86_64 hello.c -o hello`, `scp -P 2222 hello root@localhost:/data/home/root/`, run on the console. Capture the terminal output and a screenshot as the "runs on QNX 8.0" evidence | agent + human for video | 15 min |

Fallback if the licence is not visible after 90 min: email myqnx@blackberry.com and post in the QNX Discord; in the meantime build host-side work and mock targets, but do not claim QNX runs.

## Unverified

- Whether licence approval is instant (documented wording is "up to 1 hour").
- Whether email verification is required at myQNX sign-up.
- Which SDP 8.0.x the free licence installs (needed for plms/libplms; PLMS was added in 8.0.5 per release notes).
- Whether `plms`, `plmsctrl`, `libplms.so`, `slm`, `secpolgenerate`/`secpolcompile` and `libsecpol-gen.so.1` are in the free SDP and whether the default mkqnximage QEMU image has the secpol machinery enabled.
- gcov, valgrind and Python availability on the host or target in the stock mkqnximage image.
- Whether `/dev/kvm` works in this machine's WSL2 and whether QNX boots under it.
- Whether the Windows-native WHPX route boots the mkqnximage (non-QSTI) image.
- Codelab list contents (page rendered empty) and any Discord-only announcements (not readable by me).
- The Devpost Rules page was not re-read; check it for any target-related rule beyond the main page.
- Exact Devpost deadline in IST: 2:00 PM ET = 00:30 on 16 Dec IST; confirm against your Devpost dashboard.
