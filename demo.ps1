param([string]$Python = "python")

$prototype = Join-Path $PSScriptRoot "qnx-hackathon/prototype"
$review = Join-Path $prototype "review.py"
$baseline = Join-Path $prototype "examples/baseline.xml"
$candidate = Join-Path $prototype "examples/candidate.xml"
$contract = Join-Path $prototype "examples/contract.json"

function Invoke-ReviewCase {
    param([string]$Label, [string]$Original, [string]$Revision, [int]$ExpectedExit)

    Write-Host "`n$Label"
    & $Python -X utf8 $review $Original $Revision $contract
    $actualExit = $LASTEXITCODE
    Write-Host "Tool exit code $actualExit"
    if ($actualExit -ne $ExpectedExit) {
        throw "Expected exit code $ExpectedExit, received $actualExit."
    }
}

if (-not (Get-Command $Python -ErrorAction SilentlyContinue)) {
    throw "Python was not found. Install Python 3.9 or later or pass its path with -Python."
}

Invoke-ReviewCase -Label "1. Baseline with pathname wait" -Original $baseline -Revision $baseline -ExpectedExit 0
Invoke-ReviewCase -Label "2. Candidate without pathname wait" -Original $baseline -Revision $candidate -ExpectedExit 1
Invoke-ReviewCase -Label "3. Restored pathname wait" -Original $candidate -Revision $baseline -ExpectedExit 0
