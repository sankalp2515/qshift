# QPLMS reference notes for builders (fetched 14 Dec 2026)

Sources:
- Config syntax: https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/config_plms.html (page updated 5 Nov 2026)
- depend: https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/depend.html
- plmsctrl: https://www.qnx.com/developers/docs/8.0/com.qnx.doc.plms/topic/plms_ctrl.html
- Overview: "QPLMS is a safety-certified process launcher" (plms_overview.html). SLM's certification status is NOT verified: make no claim about it.
- 8.0.5 release notes introduce PLMS under OS Services (no certification wording there).

## Config skeleton (verbatim structure from QNX docs)
```
include "path_to_include_file"
component "component_name" {
    depend      = ["comp1:session|stateless", "comp2:session|stateless"]
    coptions    = ["NOTIFY_ALL"]
    task "main" {
        command = "executable_path"
        args    = "executable args"
        env     = ["var1=value1"]
        options = ["PATHNAME", "CLEAR_ENV_LOGIN", "CLEAR_ENV_ALL", "CRITICAL"]
        exec()
        exec_waitfor_exit(timeout)
        exec_expect_exit(expected_exit_value, timeout)
        waitfor_pathname("path", poll_time, timeout)
        waitfor_attachname("path", timeout)
        waitfor_delay(delay)
    }
    task "stop"     { signal = n  term_timeout = t  options = [TERMINATE_CHILD, STOP_ON_CLIENT_TERMINATION] }
    task "recovery" { repair = "NONE|STOP|RESTART|FAULT|DSS"  max_tries = n  wait_time = t }
    task "monitor"  { interval = "t"  max_miss = n  start_delay = t }
    start_sequence = ["main"]
    stop_sequence  = ["stop"]
    on_fault       = "DSS|fault_task"
}
module "module_name" { "component_name1" "component_name2" }
```
Checked on a real guest (QNX 8.0, `plms -d`, 14 Dec): `term_timeout` is a bare number (a quoted value fails with "Error in consuming number"), and sequence entries are quoted strings (`[main]` fails with "Expected '\"' for keyword 'start_sequence'"). Parse errors go to `slog2info`, not stdout. Comments are `//`. Strings are ISO-8859-1 with no embedded quotes. Numbers are decimal, octal (leading 0) or hex (0x). Duplicate entries in a depend list cause the file to be rejected.

## Dependency semantics (from depend.html)
- `session`: if the prerequisite must be stopped or restarted, PLMS **first stops the dependent component**.
- `stateless`: the dependent is unaffected when the prerequisite stops or restarts.
- If comp_b depends on comp_a and comp_a has failed, starting comp_b **restarts comp_a even if comp_a's recovery says not to**. This differs from SLM and is a migration trap worth a rule.

## plmsctrl (debug utility, "not intended for production use")
`start|stop|restart <comp>`, `listall` (status + pid), `status <comp>`, `isdegraded <comp>`, `dag <file>`, `load <file>`, `verbosity n`, `-i <instance>`. As root it acquires the plms/control ability unless `-a` is given.

## Evidence that plms runs for free-licence entrants
- Safety Island: https://devpost.com/software/safety-island ("supervised it with QPLMS (plms, plmsctrl, fsp_plms_WatchdogHeartbeat)")
- rearview-guard: https://github.com/Yeahoon-Kim/rearview-guard
