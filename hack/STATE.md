# Hackathon state: QNX Global Hackathon

Mode: Standard (compressed). Autopilot overnight 14 Dec 03:58–04:35 IST
Deadline: Devpost closes 16 Dec 00:30 IST (15 Dec 14:00 EST). Internal deadline: **15 Dec 22:30 IST**
Current stage: **8 (Build)**. Host side done and tested; QNX guest running (VirtualBox) with SLM and QPLMS; real verdicts done 14 Dec (baseline EQUIVALENT 3/3, mutation NOT EQUIVALENT 3/3); UI done 15 Dec (report v2 + Studio, verified on the guest); next: finish review, Codex K1–K8, Pages, demo set and pitch (B11, B20+)
**Chosen concept: QShift**: SLM → QPLMS migration with on-target recovery equivalence proof
Runner-up: H "QParity" (Linux-vs-QNX output parity), used only if `plms` is missing on the guest. Last resort: A (host-only SLM checker)
Category: Developer Tooling & Host Tools. Bonus targets: Best Use of QNX-specific Technologies (primary), Best Codelab (secondary; only one bonus can stack)
Repo URL: — (create a new public repo from `qshift/`). Video: —

## Decisions (made on autopilot, **approved by the user 14 Dec morning**)
1. **Gate 4: concept = QShift (C)**, agreed by Claude and Codex after 3 rounds (`COLLAB.md`). The route was C → H → C:
   - Fresh research showed porting is the strongest pain (H).
   - Then we found **qnx-porter**: 62 libraries, about 54,000 upstream tests on QNX, AI patches, MCP, codelab and the same `strtod` finding. It makes H look like a feature of an existing entry.
   - Two entrants already run `plms` from the free SDP, so C is feasible.
   - Scores: C 77.6 vs H 76.0, and C wins the Technological Implementation tie-break. C has zero competing tools and fits the QNX-specific bonus.
2. **Gate 6: scope** (`06-scope.md`). Must = convert + ledger + obligations + verify on a QNX guest under both supervisors + HTML report + session-client demo with a one-word mutation. Won't = GUI, aarch64/hardware, timing claims, any safety-certification claim about our output.

## What exists now (all uncommitted)
- Discovery: `00-brief.md` → `07-design.md`, `09-pitch.md`, `COLLAB.md`, `research/*` (pain, market, competitors, QNX access, Codex rounds 1–3, blind judge red team, QPLMS and SLM references).
- Deck: `hack/deck/QShift-pitch.pptx` (+ PDF), 8 slides, validated. Generator: `hack/deck/build-deck.js`.
- Product: `qshift/`, Python stdlib only.
  - **21 tests pass.**
  - `convert`, `obligations`, `verify --replay` and the HTML report all work end to end on Codex's synthetic traces (EQUIVALENT baseline; mutation caught: "QPLMS kept client pid 4123").
  - The guest runner and SSH harness are written but **unverified until a QNX guest exists** (see VERIFY-ON-GUEST in `COLLAB.md`).

## Morning: user steps (in order, all need you personally)
1. **QNX licence (≈15 min active, up to 1 h wait).** Sign in at https://www.qnx.com/getqnx (create a myQNX account if needed). Request the free **QNX Everywhere non-commercial** licence, then in License Manager **accept and deploy** it to your own email. Allow up to 1 hour. If it hasn't appeared after about 90 min, email myqnx@blackberry.com.
2. **Disk space.** WSL (Kali) has only 9.3 GB free and the SDP needs about 6.4 GB of downloads. Install the SDP on **D:** (572 GB free) or E: (89 GB), and use a path **without spaces** (the Software Center rejects spaces), e.g. `D:\qnx800`.
3. **QNX Software Center**, version 2.0.4 or newer, from your myQNX account. Install SDP 8.0 at the **latest baseline (8.0.5 or newer, because `plms` needs it)** plus the x86_64 target. Make sure the packages **`com.qnx.qnx800.target.qplms`** and **`com.qnx.qnx800.target.qplms.utils`** are installed (search for them under Available if they aren't under Installed). Sign in with your myQNX account yourself.
4. **Emulator:** install QEMU for Windows, or VMware Workstation (free from Broadcom; sign-in needed). WSL has no `/dev/kvm`, so QEMU there would be slow software emulation. Tell Claude which one you installed; Claude will script `mkqnximage` and the guest boot.
5. Then tell Claude "guest is up". Claude and Codex run `qshift verify` for real, commit evidence, and record the video takes.

## Checkpoints (IST)
- [x] 14 Dec 04:45: concept decided (autopilot, Claude + Codex)
- [x] 14 Dec: licence requested (user); waiting for deployment
- [x] 14 Dec ~19:20 IST (late, but passed): guest boots under VirtualBox with all 4 tools; `plms -d` accepts QShift's config. Stay on C.
- [x] **14 Dec 13:00: HARD GATE**. Guest boots with `slm`, `slmctl`, `plms` and `plmsctrl`. If `plms` is missing → switch to H. If there's no guest at all → A.
- [ ] 14 Dec 20:00: demo path works on the guest (real evidence committed)
- [ ] 15 Dec 12:00: feature freeze; codelab published
- [ ] 15 Dec 18:00: video uploaded (YouTube, public, under 3 min); submission drafted
- [ ] 15 Dec 22:30: submitted, receipt confirmed

## Gate log
## Gate 0: Brief: GO (13 Dec). See the earlier entry in git history (7d1317e).
## Gate 1: Pain: GO (auto). S3 porters have the strongest evidence; chosen segment is S1 integrators (see 01-pain.md "Chosen segment").
Weakest point: no first-hand quote of a migration going wrong.
## Gate 2: Market: GO (auto). The why-now is QNX's own deprecation of HAF/HAM and its push to the safety-certified QPLMS.
## Gate 3: Competition: GO (auto). Zero SLM/HAF→QPLMS migration tools among entries.
## Gate 4: Concept: GO, QShift (autopilot; **confirmed by user 14 Dec**)
Evidence: 04-ideas.md (scores C 77.6 / H 76.0 / G 60 / A 52.8), judge-panel blind red team, Codex r3 "Vote C".
Weakest point: demand inferred from QNX's own guidance, not interviews.
## Gate 5: Value: GO (auto). See 05-value.md.
## Gate 6: Scope: GO (autopilot; **confirmed by user 14 Dec**). See 06-scope.md and the backlog in PRD.md.
## Gate 7: Design and architecture: GO (auto). See 07-design.md.

## Retro (after Gate 9)
- Worked:
- Change next time:
- Time split (planning / build / pitch):
