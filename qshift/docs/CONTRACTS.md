# QShift internal contracts (shared by Claude and Codex)

Python 3.10+, standard library only (optional `anthropic` for `assist.py`). Every module is importable as `qshift.<name>`. All JSON is UTF-8 with sorted keys and 2-space indent.

## Ownership
| Module | Owner |
|---|---|
| `slm.py`, `emit.py`, `rules.yaml` (stored as `rules.json` for stdlib-only loading), `lint.py`, `obligations.py`, `model.py`, `report.py`, `studio.py`, `mcp.py`, `cli.py`, `assist.py`, `web/` (UI source), `qshift/ui/app.html` (built UI) | Claude |
| `target.py`, `verdict.py`, `fixture/*`, `examples/*`, `tests/test_verdict.py`, `tests/test_target.py` | Codex |

Don't edit the other owner's files. Ask in `hack/COLLAB.md`.

## IR (`qshift.slm.parse(path) -> System`)
```python
@dataclass
class Depend:      name: str; state: str  # "session" | "stateless"
                   explicit: bool; line: int
@dataclass
class Wait:        kind: str  # "none" | "delay" | "pathname" | "exits" | "blocks"
                   data: str; poll_ms: int | None; timeout_ms: int | None; line: int
@dataclass
class Repair:      action: str  # "default" | "none" | "stop" | "restart"
                   backoff_s: int | None; line: int
@dataclass
class Stop:        mode: str  # "signal" | "none"
                   signal: str | None; child: bool; timeout_ms: int | None; line: int
@dataclass
class Component:   name: str; line: int; command: str; args: str | None
                   depends: list[Depend]; wait: Wait | None; repair: Repair | None
                   stop: Stop | None; env: list[str]; env_clear: str | None
                   user: str | None; priority: str | None; extra: dict[str, tuple[str, int]]  # other elements: tag -> (text, line)
@dataclass
class System:      components: dict[str, Component]; source: str
```

## Obligations (`qshift.obligations.derive(system, operation) -> list[dict]`)
`operation` is `{"op": "restart", "target": "server"}` (Must) or `{"op": "kill", "target": "server"}` (Should).
Each obligation:
```json
{"id": "O2", "kind": "term_before", "subject": "client", "other": "server",
 "phase": "after_marker", "from_slm_line": 7,
 "text": "client receives TERM before server after restart(server)"}
```
Kinds (verdict.py must implement all):
| kind | fields | meaning, evaluated on one trace |
|---|---|---|
| `started_before` | subject, other, phase=`before_marker` | first START(subject) precedes first START(other) |
| `term_before` | subject, other, phase=`after_marker` | TERM(subject, old pid) precedes TERM(other, old pid) |
| `relaunched` | subject, phase=`after_marker` | exactly one TERM(old pid) then one START(new pid ≠ old) after the marker, and the new pid is alive (liveness.txt) |
| `start_after` | subject, other, phase=`after_marker` | START(subject, new) after START(other, new) |
| `untouched` | subject, phase=`after_marker` | no TERM and no START for subject after the marker; the original pid is alive |

## Trace format (produced on the guest by the fixture, unchanged from `experiments/qplms-restart`)
Optional 4th column (15 Dec): monotonic milliseconds as a decimal, on any line including the marker (`RESTART\t\t\t1234.5`). All readers accept 3 or 4 columns; `verdict.py` ignores time.
`events.tsv`: one event per line, `EVENT\tcomponent\tpid` with EVENT in START|TERM, plus a single line `RESTART` (or `KILL`) as the operation marker.
`liveness.txt`: lines `component pid alive|dead`.

## Evidence directory (`target.py` writes; `verdict.py` and `report.py` read)
```
evidence/<run-id>/
  run.json        {"run_id", "created", "guest": {"uname", "sdp", "tools": {"slm": path,...}}, "operation", "replay": false}
  slm/   config.xml  events.tsv  liveness.txt  before.txt  after.txt  ctl.log  slog2.txt
  plms/  config.cfg  events.tsv  liveness.txt  before.txt  after.txt  ctl.log  slog2.txt
```
`run.json` must say `"synthetic": true` for any hand-made trace used in tests. The report prints SYNTHETIC in red for those. Real guest evidence never carries that flag.

## Verdict (`qshift.verdict.evaluate(obligations, evidence_dir) -> dict`)
```json
{"slm":  {"O1": "PASS", ...}, "plms": {"O1": "PASS", ...},
 "equivalent": true | false | null, "reasons": ["O3 relaunched(client): FAIL under plms: kept pid 4123"],
 "details": {"plms": {"O3": {"observed": "...", "events": [line numbers]}}}}
```
`equivalent` is null if either side has no trace (UNVERIFIED). A per-obligation status can be PASS, FAIL or MISSING.

## Ledger (`qshift.emit.convert(system) -> (cfg_text, ledger)`)
```json
[{"rule": "depend.state.explicit", "status": "EXACT", "component": "client",
  "slm_line": 7, "plms_line": 12, "slm": "<SLM:depend state=\"session\">server</SLM:depend>",
  "plms": "depend = [\"server:session\"]", "why": "...", "docs": ["https://..."]}]
```

## View model (`qshift.model.build(...) -> dict`, schema 1)
One dict feeds the HTML report, Studio and `verify --json`. Keys: `source` (slm, plms, plms_generated, plms_edited), `components`, `ledger`, `counts`, `lint`, `operation`, `obligations`, `verdict`, `headline` (state, title, sentence, failing), `run` (run.json as captured), `traces` (per side: events with line/kind/component/pid/t, liveness, files, truncated), `integrity` (digests from `run.json.files`), `evidence`. TypeScript mirror: `web/src/lib/types.ts`.

## Optional run.json fields the UI reads (15 Dec, Codex K3)
`host = {"sdp_path", "qconfig", "packages": {name: version}}` and `files = {"slm/events.tsv": "<sha256>", ...}`. Both optional; the report says so when they are absent.

## Progress (Codex K2)
`target.run(..., progress=None)`: `progress(stage, detail)` per stage. Stage names: connect, upload, slm.start, slm.ready, slm.op, slm.collect, slm.stop, plms.start, plms.ready, plms.op, plms.collect, plms.stop, download, done. The CLI and Studio detect the parameter by signature, so either side can land first.

## Agent provenance (`agent.json`, written by `qshift mcp`)

`qshift_verify` writes `agent.json` next to `run.json`: `{author: "agent", via: "MCP", client, rationale, submitted}`. `model.build` copies it to `model.provenance`, and the report shows it as "Config author". It records who proposed the config. It never affects the verdict.
