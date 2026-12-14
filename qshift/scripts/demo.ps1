# QShift demo (backlog B11): the video's steps 1-5 in one run.
#   powershell -File scripts/demo.ps1                 # live on the guest (default alias qshift-qnx)
#   powershell -File scripts/demo.ps1 -Replay         # no guest: replay the bundled real evidence
param(
    [string]$Guest = "qshift-qnx",
    [string]$Python = "python",
    [switch]$Replay,
    [switch]$NoOpen
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$example = "examples/session-client/slm.xml"
$work = Join-Path $root "demo-out"
New-Item -ItemType Directory -Force $work | Out-Null
$clock = [System.Diagnostics.Stopwatch]::StartNew()

function Step($n, $text) { Write-Host ""; Write-Host ("[{0,5:n1}s] {1}. {2}" -f $clock.Elapsed.TotalSeconds, $n, $text) -ForegroundColor Cyan }
function Expect($code, $want, $what) {
    if ($code -ne $want) { throw "$what exited $code, expected $want" }
}

Step 1 "Convert the SLM config to QPLMS, with a line-by-line ledger"
& $Python -m qshift convert $example -o "$work/slm.plms.cfg" --ledger "$work/ledger.json"
Expect $LASTEXITCODE 0 "convert"

Step 2 "Derive the recovery obligations from SLM semantics only"
& $Python -m qshift obligations $example
Expect $LASTEXITCODE 0 "obligations"

Step 3 "Make the typical hand-migration mistake: client depends on server statelessly"
$cfg = Get-Content "$work/slm.plms.cfg" -Raw
$mut = [regex]::Replace($cfg, '(?ms)(component\s+"client"\s*\{.*?depend\s*=\s*\[)"server:session"', '$1"server:stateless"')
if ($mut -eq $cfg) { throw "mutation did not apply" }
[System.IO.File]::WriteAllText("$work/mutated.plms.cfg", $mut, (New-Object System.Text.UTF8Encoding $false))  # no BOM

if ($Replay) {
    Step 4 "Verify the generated config (replaying real QNX 8.0 evidence)"
    & $Python -m qshift verify $example --replay evidence/real-baseline --report "$work/baseline.html"
    Expect $LASTEXITCODE 0 "baseline verify"
    Step 5 "Verify the mistaken config (replaying real QNX 8.0 evidence)"
    & $Python -m qshift verify $example --replay evidence/real-mutated --report "$work/mutated.html"
    Expect $LASTEXITCODE 2 "mutated verify"
} else {
    Step 4 "Verify the generated config on $Guest (SLM, then QPLMS, restart server)"
    & $Python -m qshift verify $example --plms "$work/slm.plms.cfg" --guest $Guest --evidence "$work/evidence" --report "$work/baseline.html"
    Expect $LASTEXITCODE 0 "baseline verify"
    Step 5 "Verify the mistaken config on $Guest"
    & $Python -m qshift verify $example --plms "$work/mutated.plms.cfg" --guest $Guest --evidence "$work/evidence" --report "$work/mutated.html"
    Expect $LASTEXITCODE 2 "mutated verify"
}

$clock.Stop()
Write-Host ""
Write-Host ("Demo complete in {0:n1} s: baseline EQUIVALENT (exit 0), mistake NOT EQUIVALENT (exit 2)." -f $clock.Elapsed.TotalSeconds) -ForegroundColor Green
Write-Host "Reports: $work\baseline.html, $work\mutated.html"
if (-not $NoOpen) { Start-Process "$work\mutated.html" }
