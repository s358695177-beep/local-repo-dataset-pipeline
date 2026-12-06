[CmdletBinding(PositionalBinding = $false)]
param(
    [Parameter(Mandatory, Position = 0)]
    [ValidateSet('setup', 'verify', 'sample', 'regenerate', 'ask-demo', 'export-alpaca',
                 'verify-reviewed', 'revise', 'petclinic')]
    [string]$Task,
    [string]$Repo,
    [string]$RunDir,
    [string]$OutputRoot
)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$flow = Join-Path $project '.flow-venv/Scripts/python.exe'
$formal = 'outputs/killbill-formal-release'
$reference = 'outputs/killbill-regeneration-reference'
$revision = 'outputs/killbill-reviewed-dataset'
$petclinicBatch = 'outputs/spring-petclinic-validation'
$commit = '5c549cbfbb0a961cca8c63b2a6c35fcc974cb2e9'
$origin = 'https://github.com/killbill/killbill.git'
if ($Task -eq 'petclinic') {
    $commit = '6b2ad3e46f086bcafdb102314a605e837f582e1e'
    $origin = 'https://github.com/spring-projects/spring-petclinic.git'
}

if ($Task -ne 'export-alpaca' -and -not $Repo) {
    throw "$Task requires -Repo with the local repository path."
}
if ($RunDir -and $Task -ne 'export-alpaca') {
    throw '-RunDir is only used by export-alpaca.'
}
$outputArgs = @()
if ($OutputRoot) {
    if ($Task -notin 'sample', 'regenerate', 'ask-demo', 'revise', 'petclinic') {
        throw '-OutputRoot is only used by tasks that generate a new run.'
    }
    $outputArgs = @('--output-root', $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputRoot))
}
if ($Repo) {
    $Repo = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Repo)
}
if ($RunDir) {
    $RunDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($RunDir)
} else {
    $RunDir = $formal
}

function Initialize-Repository {
    if (-not (Test-Path -LiteralPath $Repo)) {
        git clone --no-checkout $origin $Repo
        if ($LASTEXITCODE -ne 0) { throw "Clone failed for $origin." }
    }

    $gitArgs = @('--no-replace-objects', '-c', "safe.directory=$($Repo.Replace('\', '/'))", '-C', $Repo)
    $actualOrigin = git @gitArgs config --get remote.origin.url
    if ($LASTEXITCODE -ne 0 -or $actualOrigin -cne $origin) {
        throw "Set -Repo to a checkout of $origin or a new path."
    }
    git @gitArgs cat-file -e "$commit^{commit}" 2>$null
    if ($LASTEXITCODE -ne 0) {
        git @gitArgs fetch origin
        if ($LASTEXITCODE -ne 0) { throw "Fetch failed for $origin." }
        git @gitArgs cat-file -e "$commit^{commit}"
        if ($LASTEXITCODE -ne 0) { throw "Pinned commit $commit is missing in $Repo." }
    }
}

function Invoke-Flow {
    param([string[]]$FlowArgs, [switch]$CaptureRun)

    if ($CaptureRun) {
        $runDirFound = $null
        & $flow -B @FlowArgs | ForEach-Object {
            Write-Host $_
            if ($_ -match '^Run directory: (.+)$') { $runDirFound = $Matches[1] }
        }
    } else {
        & $flow -B @FlowArgs
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Python command failed (exit $LASTEXITCODE): $($FlowArgs -join ' ')"
    }
    if ($CaptureRun) {
        if (-not $runDirFound) { throw 'The generator did not report its run directory.' }
        # PowerShell 5.1 file cmdlets use the ordinary path outside the generator.
        if ($runDirFound.StartsWith('\\?\UNC\', [StringComparison]::OrdinalIgnoreCase)) {
            return '\\' + $runDirFound.Substring(8)
        }
        if ($runDirFound.StartsWith('\\?\')) { return $runDirFound.Substring(4) }
        return $runDirFound
    }
}

function Test-Delivery([string]$Directory) {
    Invoke-Flow -FlowArgs @('-m', 'data_pipeline.verify_release', '--repo', $Repo, '--run-dir', $Directory)
}

$pythonPathBefore = $env:PYTHONPATH
Push-Location -LiteralPath $project
try {
    $env:PYTHONPATH = Join-Path $project 'src'
    if ($Task -eq 'setup') {
        Initialize-Repository
        if (-not (Test-Path -LiteralPath $flow -PathType Leaf)) {
            py -3.14 -m venv .flow-venv
            if ($LASTEXITCODE -ne 0) { throw 'Could not create .flow-venv with Python 3.14.' }
        }
        & $flow -m pip install -r requirements-flow.txt
        if ($LASTEXITCODE -ne 0) { throw 'Pipeline dependencies failed to install.' }
        return
    }
    if (-not (Test-Path -LiteralPath $flow -PathType Leaf)) {
        throw "Pipeline Python is missing at $flow. Run the README setup command first."
    }

    $generate = @('-m', 'data_pipeline.generate_dataset', '--repo', $Repo, '--commit', $commit)
    switch ($Task) {
        'verify' { Test-Delivery $formal }
        'sample' { Invoke-Flow -FlowArgs ($generate + @('--auto-pilot', '1', '1') + $outputArgs) }
        'regenerate' {
            Invoke-Flow -FlowArgs @('-m', 'unittest', 'discover', '-s', 'tests', '-v')
            Test-Delivery $reference
            $run = Invoke-Flow -FlowArgs ($generate + @('--auto-pilot', '110', '50') + $outputArgs) -CaptureRun
            Test-Delivery $run
            $allMatch = $true
            foreach ($file in 'business-qa.jsonl', 'architecture-design.jsonl', 'dataset/train.jsonl', 'dataset/test.jsonl') {
                $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $run $file)).Hash
                $expected = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $reference $file)).Hash
                $match = $actual -eq $expected
                Write-Host "$file Match = $match"
                if (-not $match) {
                    $allMatch = $false
                    Write-Host "  Actual:   $actual"
                    Write-Host "  Expected: $expected"
                }
            }
            if (-not $allMatch) { throw "SHA-256 comparison failed for $run." }
        }
        'ask-demo' {
            $run = Invoke-Flow -FlowArgs ($generate + @('--question-file', 'docs/questions/uncancel-paraphrase.json') + $outputArgs) -CaptureRun
            $report = Get-Content -LiteralPath (Join-Path $run 'generation-report.json') -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($report.question_route -ne 'corpus_hit') { throw "Expected corpus_hit in $run/generation-report.json." }
            Write-Host 'Question route: corpus_hit'
            Test-Delivery (Join-Path $formal 'examples/uncancel-question')
        }
        'export-alpaca' {
            Invoke-Flow -FlowArgs @('-m', 'data_pipeline.split_dataset', '--run-dir', $RunDir, '--export-alpaca-only')
        }
        'verify-reviewed' { Test-Delivery $revision }
        'revise' {
            Invoke-Flow -FlowArgs (@('-m', 'data_pipeline.revise_dataset', '--repo', $Repo, '--run-dir', $formal,
                                      '--review-cases', 'docs/data-quality-revision-cases.json') + $outputArgs)
        }
        'petclinic' {
            Initialize-Repository
            Test-Delivery $petclinicBatch
            Invoke-Flow -FlowArgs ($generate + @('--auto-pilot', '2', '2') + $outputArgs)
        }
    }
} finally {
    $env:PYTHONPATH = $pythonPathBefore
    Pop-Location
}
