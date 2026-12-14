const pptxgen = require("pptxgenjs");
const path = require("path");
const { applyTheme } = require(path.join(
  "C:/Users/sanka/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/local-agent-mode-sessions/skills-plugin/aa457664-cd70-41c3-8c8a-f7adcaed06c6/c1b42f62-e211-4378-80ad-b1227abb7e3c/skills/pptx/scripts/apply_theme.js"));

const OUT = process.argv[2];
const THEME = {
  name: "QShift Instrument",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "0F172A", lt1: "FFFFFF", dk2: "334155", lt2: "F1F5F9",
    accent1: "0E7C86", accent2: "15803D", accent3: "B42318", accent4: "B54708",
    accent5: "64748B", accent6: "CBD5E1", hlink: "0E7C86", folHlink: "0B5E66",
  },
};
const H = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.author = "QShift team";
pres.title = "QShift: QNX Global Hackathon pitch";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK",
  background: { color: H.dk1 },
  objects: [],
  slideNumber: { x: 12.4, y: 6.95, w: 0.6, h: 0.3, color: "94A3B8", fontSize: 10 },
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: H.lt1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.9,
      fontFace: THEME.headFontFace, fontSize: 32, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: "QShift · QNX Global Hackathon 2026 · Developer Tooling & Host Tools",
      options: { x: 0.6, y: 6.95, w: 9, h: 0.3, fontSize: 10, color: "64748B", fontFace: THEME.bodyFontFace, margin: 0 } } },
  ],
  slideNumber: { x: 12.4, y: 6.95, w: 0.6, h: 0.3, color: "64748B", fontSize: 10 },
});

function txt(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: THEME.bodyFontFace, color: C.text1, fontSize: 16, valign: "top" }, o));
}
function card(slide, x, y, w, h, fill, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill }, objectName: name,
    shadow: { type: "outer", color: "94A3B8", opacity: 0.25, blur: 6, offset: 2, angle: 90 } });
}
function dot(slide, x, y, d, fill, label, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name });
  if (label) txt(slide, label, { x, y, w: d, h: d, align: "center", valign: "middle", color: "FFFFFF", bold: true, fontSize: 14 });
}

// Timeline helper: lane with events; each event {t (0..1), kind: "start"|"term"|"keep", label}
function lane(slide, x, y, w, title, events, prefix) {
  txt(slide, title, { x, y: y - 0.05, w: 1.7, h: 0.4, fontSize: 14, bold: true, color: "E2E8F0" });
  slide.addShape(pres.shapes.LINE, { x: x + 1.8, y: y + 0.17, w: w - 1.8, h: 0, line: { color: "475569", width: 1.5 }, objectName: prefix + "-axis" });
  events.forEach((e, i) => {
    const cx = x + 1.8 + e.t * (w - 1.8);
    const col = e.kind === "start" ? H.accent2 : e.kind === "term" ? "F59E0B" : H.accent3;
    slide.addShape(pres.shapes.OVAL, { x: cx - 0.13, y: y + 0.04, w: 0.26, h: 0.26, fill: { color: col }, line: { color: col }, objectName: `${prefix}-ev${i}` });
    txt(slide, e.label, { x: cx - 0.9, y: y + 0.36, w: 1.8, h: 0.3, fontSize: 11, align: "center", color: "CBD5E1" });
  });
}

// ---------- Slide 1: Title ----------
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
txt(s, "QShift", { x: 0.8, y: 1.6, w: 8, h: 1.2, fontFace: THEME.headFontFace, fontSize: 66, bold: true, color: "FFFFFF" });
txt(s, "Move to QNX's safety-certified launcher\nwithout changing how your system heals", { x: 0.8, y: 2.95, w: 8.5, h: 1.2, fontSize: 26, color: "CBD5E1" });
txt(s, "Converts SLM startup configs to QPLMS · explains every change · proves recovery is the same on QNX 8.0", { x: 0.8, y: 4.45, w: 8.6, h: 0.6, fontSize: 16, color: "5EEAD4" });
txt(s, "QNX Global Hackathon 2026 · Developer Tooling & Host Tools", { x: 0.8, y: 6.3, w: 8, h: 0.4, fontSize: 14, color: "94A3B8" });
// motif: two stacked supervisor chips
dot(s, 10.0, 1.9, 1.5, H.accent1, "SLM", "chip-slm");
s.addShape(pres.shapes.RIGHT_ARROW, { x: 10.35, y: 3.55, w: 0.8, h: 0.6, rotate: 90, fill: { color: "334155" }, line: { color: "334155" }, objectName: "arrow" });
dot(s, 10.0, 4.4, 1.5, H.accent2, "QPLMS", "chip-qplms");
s.addNotes("Hook line: QNX is moving its customers to QPLMS, its safety-certified process launcher. QShift makes that move provable.");

// ---------- Slide 2: The problem ----------
pres.addSection({ title: "Problem" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Problem" });
txt(s, "Booted fine. Recovered wrong", { x: 0.8, y: 0.5, w: 11.5, h: 0.9, fontFace: THEME.headFontFace, fontSize: 38, bold: true, color: "FFFFFF" });
txt(s, "Same three services, same restart of the server. One dependency word differs.", { x: 0.8, y: 1.35, w: 11.5, h: 0.5, fontSize: 18, color: "CBD5E1" });
txt(s, "SLM  ·  client depends on server with state=\"session\"", { x: 0.8, y: 2.2, w: 11, h: 0.4, fontSize: 15, bold: true, color: "5EEAD4" });
lane(s, 0.8, 2.8, 11.6, "server", [{ t: 0.05, kind: "start", label: "START" }, { t: 0.55, kind: "term", label: "TERM" }, { t: 0.7, kind: "start", label: "START (new)" }], "a1");
lane(s, 0.8, 3.55, 11.6, "client", [{ t: 0.15, kind: "start", label: "START" }, { t: 0.45, kind: "term", label: "TERM first" }, { t: 0.85, kind: "start", label: "START (new)" }], "a2");
txt(s, "Migrated QPLMS config  ·  \"server:stateless\" (a one-word slip)", { x: 0.8, y: 4.5, w: 11, h: 0.4, fontSize: 15, bold: true, color: "FCA5A5" });
lane(s, 0.8, 5.1, 11.6, "server", [{ t: 0.05, kind: "start", label: "START" }, { t: 0.55, kind: "term", label: "TERM" }, { t: 0.7, kind: "start", label: "START (new)" }], "b1");
lane(s, 0.8, 5.85, 11.6, "client", [{ t: 0.15, kind: "start", label: "START" }, { t: 0.85, kind: "keep", label: "old process, stale session" }], "b2");
s.addNotes("Illustrative timeline of documented semantics (SLM and QPLMS depend docs). The video replaces this with the real trace captured on a QNX 8.0 guest. No PIDs are shown here because none have been measured yet.");

// ---------- Slide 3: Why now ----------
pres.addSection({ title: "Why now" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Why now" });
s.addText("QNX is moving customers to QPLMS, unguarded", { placeholder: "title" });
const why = [
  ["Deprecated", "HAF/HAM, QNX's high-availability framework, is deprecated in favour of QPLMS", "QNX SDP 8.0 discontinuation notice"],
  ["Certified", "\"QPLMS is a safety-certified process launcher\" (new in SDP 8.0.5)", "QPLMS overview, QNX docs"],
  ["Unmapped", "The migration guide moves launch from \"boot script, shell script, slm\" to plms, but maps HAF scenarios only, with no SLM mapping", "QPLMS migration guide"],
];
why.forEach((w, i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 1.75, 3.85, 4.3, H.lt2, "why-card-" + i);
  dot(s, x + 0.35, 2.05, 0.7, [H.accent3, H.accent2, H.accent4][i], String(i + 1), "why-dot-" + i);
  txt(s, w[0], { x: x + 0.35, y: 2.95, w: 3.2, h: 0.6, fontFace: THEME.headFontFace, fontSize: 26, bold: true });
  txt(s, w[1], { x: x + 0.35, y: 3.65, w: 3.2, h: 1.7, fontSize: 16, color: C.text2 });
  txt(s, w[2], { x: x + 0.35, y: 5.45, w: 3.2, h: 0.4, fontSize: 11, italic: true, color: "64748B" });
});
txt(s, "And a translation mistake doesn't fail at boot. It fails the first time something has to recover.", { x: 0.6, y: 6.3, w: 12.1, h: 0.45, fontSize: 16, bold: true, color: C.accent1 });
s.addNotes("Sources: qnx.com/developers/docs/relnotes8.0 discontinuation notice; com.qnx.doc.plms plms_overview.html; plms_migration_guide.html. Make no claim about SLM's certification status.");

// ---------- Slide 4: Alternatives ----------
pres.addSection({ title: "Alternatives" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Alternatives" });
s.addText("Nothing today converts SLM and proves recovery", { placeholder: "title" });
const hdr = ["", "Converts SLM → QPLMS", "Explains meaning changes", "Exercises recovery", "Runs on QNX 8.0"];
const rows = [
  ["Official migration guide (manual)", "—", "HAF only", "—", "—"],
  ["Boot test after hand translation", "by hand", "—", "—", "✓"],
  ["15+ boot / SLM linters in this contest", "—", "partly", "—", "some"],
  ["Restart demos (Recovery Lab, Faultline…)", "—", "—", "✓", "✓"],
  ["QShift", "✓", "✓ (cited)", "✓ both supervisors", "✓"],
];
const tableRows = [hdr.map((h) => ({ text: h, options: { bold: true, color: "FFFFFF", fill: { color: H.dk1 }, fontSize: 14 } }))];
rows.forEach((r, i) => tableRows.push(r.map((c, j) => ({ text: c, options: {
  fontSize: 14, bold: i === rows.length - 1, color: i === rows.length - 1 ? "FFFFFF" : H.dk1,
  fill: { color: i === rows.length - 1 ? H.accent1 : (i % 2 ? "FFFFFF" : H.lt2) }, align: j === 0 ? "left" : "center" } }))));
s.addTable(tableRows, { x: 0.6, y: 1.75, w: 12.1, colW: [3.9, 2.05, 2.05, 2.05, 2.05], rowH: 0.62, fontFace: THEME.bodyFontFace, border: { type: "solid", color: "E2E8F0", pt: 1 }, valign: "middle" });
txt(s, "Contest field checked 14 Dec 2026: zero SLM/HAF→QPLMS migration tools found among entries. Entrants already run QPLMS (Safety Island, rearview-guard), but none migrates to it.", { x: 0.6, y: 5.75, w: 12.1, h: 0.7, fontSize: 14, color: "475569" });

// ---------- Slide 5: How it works ----------
pres.addSection({ title: "How it works" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "How it works" });
s.addText("The old config is the specification", { placeholder: "title" });
const steps = [
  ["convert", "SLM XML → QPLMS config + a ledger: EXACT / CHANGED / UNSUPPORTED, each with QNX doc links"],
  ["derive", "Recovery obligations from SLM semantics only (start order, TERM order, relaunch, untouched)"],
  ["verify", "Fixture services on a QNX 8.0 guest: run under slm, then under plms, restart the server, capture events"],
  ["report", "Side-by-side timelines, a verdict per obligation, raw slmctl/plmsctrl evidence, a rerun command"],
];
steps.forEach((st, i) => {
  const x = 0.6 + i * 3.1;
  card(s, x, 1.8, 2.85, 3.3, i === 2 ? H.accent1 : H.lt2, "step-card-" + i);
  dot(s, x + 0.3, 2.05, 0.6, i === 2 ? H.dk1 : H.accent1, String(i + 1), "step-dot-" + i);
  txt(s, "qshift " + st[0], { x: x + 0.3, y: 2.85, w: 2.4, h: 0.5, fontFace: "Courier New", fontSize: 18, bold: true, color: i === 2 ? "FFFFFF" : H.dk1 });
  txt(s, st[1], { x: x + 0.3, y: 3.4, w: 2.35, h: 1.6, fontSize: 14, color: i === 2 ? "E2E8F0" : H.dk2 });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.88, y: 3.3, w: 0.2, h: 0.3, fill: { color: "94A3B8" }, line: { color: "94A3B8" }, objectName: "step-arrow-" + i });
});
card(s, 0.6, 5.35, 12.1, 1.25, H.lt2, "qnx-strip");
txt(s, "QNX technologies used: slm · slmctl · plms (QPLMS) · plmsctrl · slog2info · pidin · qcc · mkqnximage (QEMU x86_64 guest)", { x: 0.9, y: 5.5, w: 11.6, h: 0.45, fontSize: 15, bold: true });
txt(s, "Replay mode re-evaluates committed QNX evidence without a licence. AI (optional) drafts hard mappings with citations; only a run on QNX can say \"equivalent\".", { x: 0.9, y: 5.95, w: 11.6, h: 0.55, fontSize: 14, color: C.text2 });

// ---------- Slide 6: Demo ----------
pres.addSection({ title: "Demo" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Demo" });
txt(s, "Demo: one word, caught", { x: 0.8, y: 0.5, w: 11.5, h: 0.9, fontFace: THEME.headFontFace, fontSize: 38, bold: true, color: "FFFFFF" });
const demo = [
  ["$ qshift convert slm.xml", "QPLMS config + mapping ledger", "5EEAD4"],
  ["$ qshift verify --guest qnx8", "SLM ✓  QPLMS ✓  EQUIVALENT   (uname: QNX 8.0)", "86EFAC"],
  ["edit: server:session → server:stateless", "still parses · still boots", "FCD34D"],
  ["$ qshift verify --guest qnx8", "NOT EQUIVALENT · client kept its old process after server restart", "FCA5A5"],
  ["$ qshift report", "side-by-side timelines · raw evidence · rerun command", "CBD5E1"],
];
demo.forEach((d, i) => {
  const y = 1.65 + i * 0.95;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y, w: 11.7, h: 0.78, rectRadius: 0.06, fill: { color: "1E293B" }, line: { color: "334155" }, objectName: "demo-row-" + i });
  txt(s, d[0], { x: 1.05, y: y + 0.2, w: 5.2, h: 0.4, fontFace: "Courier New", fontSize: 16, color: "F8FAFC" });
  txt(s, d[1], { x: 6.4, y: y + 0.2, w: 6.0, h: 0.4, fontSize: 16, bold: i === 3, color: d[2] });
});
s.addNotes("Live in the video. Replace the right-hand column with the exact text the tool prints on the guest run; don't speak any number the tool hasn't printed.");

// ---------- Slide 7: Impact ----------
pres.addSection({ title: "Impact" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Impact" });
s.addText("Who it helps, and why it matters to QNX", { placeholder: "title" });
const imp = [
  ["Platform integrators", "Attach a rerunnable equivalence report to every SLM → QPLMS migration review. Catch recovery regressions before vehicle-level test."],
  ["QNX", "Faster, safer adoption of its safety-certified launcher. Fewer customers stuck on deprecated HAF/HAM."],
  ["Community", "Open source (Apache-2.0), with a codelab and replay mode so anyone can learn QPLMS semantics hands-on."],
];
imp.forEach((it, i) => {
  const y = 1.75 + i * 1.45;
  dot(s, 0.6, y + 0.1, 0.75, [H.accent1, H.accent2, H.accent4][i], String(i + 1), "imp-dot-" + i);
  txt(s, it[0], { x: 1.6, y, w: 4.2, h: 0.5, fontFace: THEME.headFontFace, fontSize: 22, bold: true });
  txt(s, it[1], { x: 1.6, y: y + 0.5, w: 6.3, h: 0.85, fontSize: 15, color: C.text2 });
});
card(s, 8.4, 1.75, 4.3, 4.6, H.lt2, "metrics-card");
txt(s, "How we measure it", { x: 8.7, y: 1.95, w: 3.8, h: 0.5, fontFace: THEME.headFontFace, fontSize: 20, bold: true });
txt(s, [
  { text: "North star: recovery obligations verified equivalent per migrated subsystem", options: { bullet: true, breakLine: true } },
  { text: "Guardrail: never \"equivalent\" without a QNX target trace", options: { bullet: true, breakLine: true } },
  { text: "Model: open-source CLI; paid CI integration and evidence bundles for teams", options: { bullet: true, breakLine: true } },
  { text: "Honest limit: demand inferred from QNX's own deprecation guidance, not interviews", options: { bullet: true } },
], { x: 8.7, y: 2.55, w: 3.8, h: 3.6, fontSize: 14, color: C.text2, paraSpaceAfter: 8 });

// ---------- Slide 8: Next + close ----------
pres.addSection({ title: "Close" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Close" });
txt(s, "Move to the certified launcher without changing how your system heals", { x: 0.8, y: 0.8, w: 11.7, h: 1.4, fontFace: THEME.headFontFace, fontSize: 34, bold: true, color: "FFFFFF" });
const next = [
  ["Now", "SLM → QPLMS conversion, ledger, restart obligations, verified on a QNX 8.0 QEMU guest"],
  ["Next", "Crash (kill -9) obligations · HAF ham_* input · aarch64 hardware · CI action"],
  ["Ask", "Try replay mode, then run it on one real subsystem and tell us which mapping surprised you"],
];
next.forEach((n, i) => {
  const y = 2.6 + i * 1.15;
  dot(s, 0.8, y, 0.8, [H.accent1, "475569", H.accent2][i], String(i + 1), "next-dot-" + i);
  txt(s, n[0], { x: 1.85, y: y + 0.05, w: 1.6, h: 0.6, fontFace: THEME.headFontFace, fontSize: 22, bold: true, color: "FFFFFF" });
  txt(s, n[1], { x: 3.4, y: y + 0.1, w: 9.0, h: 0.7, fontSize: 17, color: "CBD5E1" });
});
txt(s, "Open source · Apache-2.0  ·  QNX SDP 8.0, x86_64 QEMU guest, qcc", { x: 0.8, y: 6.3, w: 11, h: 0.4, fontSize: 14, color: "94A3B8" });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
