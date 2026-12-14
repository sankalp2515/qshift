BEGIN { FS = "\t" }

$1 == "RESTART" && NF == 1 {
    markers++
    restart = NR
    next
}

NF != 3 || $3 !~ /^[1-9][0-9]*$/ ||
    ($2 != "server" && $2 != "client" && $2 != "control") {
    invalid = 1
    next
}

$1 == "START" && !markers {
    if ($2 in base) invalid = 1
    base[$2] = $3
    start_at[$2] = NR
    next
}

$1 == "TERM" && markers {
    if ($2 in stopped || base[$2] != $3) invalid = 1
    stopped[$2] = NR
    next
}

$1 == "START" && markers {
    if ($2 in relaunched || base[$2] == $3) invalid = 1
    relaunched[$2] = $3
    relaunched_at[$2] = NR
    next
}

{ invalid = 1 }

END {
    valid = !invalid && markers == 1 && base["server"] &&
        base["client"] && base["control"] &&
        start_at["server"] < start_at["client"] &&
        start_at["server"] < start_at["control"] &&
        restart < stopped["server"] && stopped["server"] < relaunched_at["server"] &&
        !("control" in stopped) && !("control" in relaunched)

    if (mode == "session") {
        valid = valid && restart < stopped["client"] && stopped["client"] < stopped["server"]
        if ("client" in relaunched) {
            valid = valid && relaunched_at["server"] < relaunched_at["client"]
        }
    } else if (mode == "stateless") {
        valid = valid && !("client" in stopped) && !("client" in relaunched)
    } else {
        valid = 0
    }

    if (!valid) {
        print "FAIL " mode " restart trace"
        exit 1
    }

    print "PASS " mode " server restart (" base["server"] " -> " relaunched["server"] ")"
    print "Control did not receive TERM (" base["control"] ")"
    if (mode == "session") {
        print "Session client received TERM before the server (" base["client"] ")"
        if ("client" in relaunched) {
            print "Session client relaunched after the server (" relaunched["client"] ")"
        } else {
            print "No session client relaunch observed during capture"
        }
    } else {
        print "Stateless client did not receive TERM (" base["client"] ")"
    }
}
