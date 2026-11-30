param([string]$BatchDirectory, [string]$ResumeFaultsFrom)

$ErrorActionPreference = 'Stop'
$artifacts = $PSScriptRoot
$root = Split-Path -Parent (Split-Path -Parent $artifacts)
$python = Join-Path $root '.venv\Scripts\python.exe'
$shell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$psql = 'C:\Program Files\PostgreSQL\17\bin\psql.exe'
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$passfile = if ($env:PGPASSFILE) { $env:PGPASSFILE } else { Join-Path $env:LOCALAPPDATA 'LabBooking\PostgreSQL17\pgpass.conf' }
$priorRegression = Join-Path $artifacts 'story-2-8-run-20261128-234855-694\regression.stderr.txt'
. (Join-Path $artifacts 'story-2-5-review-support\w01-log-contract.ps1')
Set-W01WireEncoding

if (-not $BatchDirectory) {
    $name = 'story-3-1-run-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + [guid]::NewGuid().ToString('N')
    $out = (New-Item -ItemType Directory -Path (Join-Path $artifacts $name)).FullName
    Write-Host "Story 3.1 evidence directory: $out"
    $argv = @('-NoProfile','-ExecutionPolicy','Bypass','-File',$PSCommandPath,'-BatchDirectory',$out)
    if ($ResumeFaultsFrom) { $argv += @('-ResumeFaultsFrom', (Resolve-Path -LiteralPath $ResumeFaultsFrom).Path) }
    $stdout = Join-Path $out 'batch.stdout.txt'
    $stderr = Join-Path $out 'batch.stderr.txt'
    [ordered]@{ executable=$shell; argv=$argv; cwd=$root } | ConvertTo-Json -Depth 3 |
        Set-Content -LiteralPath (Join-Path $out 'batch.command.json') -Encoding UTF8
    try {
        $proc = Start-W01Redirected $shell $root $argv $stdout $stderr
        Write-W01NativeReceipt (Join-Path $out 'batch.receipt.json') $stdout $stderr $proc.ExitCode 'Utf8' 'Utf8_or_raw_native'
        if ($proc.ExitCode -eq 0) { Assert-W01Marker @(Read-W01Lines $stdout) $proc.ExitCode 'STORY31_ISOLATED_BATCH_OK' }
        else { Write-Host "Story 3.1 batch stopped with exit $($proc.ExitCode). See $stdout and $stderr." }
        exit $proc.ExitCode
    } finally {
        Get-ChildItem -LiteralPath $out -File | Sort-Object Name | ForEach-Object {
            "$((Get-FileHash -LiteralPath $_.FullName).Hash)  $($_.Name)"
        } | Set-Content -LiteralPath (Join-Path $out 'archive.sha256') -Encoding UTF8
    }
}

$out = (Resolve-Path -LiteralPath $BatchDirectory).Path
if ((Split-Path -Parent $out) -cne $artifacts -or (Split-Path -Leaf $out) -cnotmatch '^story-3-1-run-[0-9-]+-[0-9a-f]{32}$') {
    throw 'Unexpected Story 3.1 evidence directory.'
}

function Get-Story31Inputs {
    foreach ($path in @('audit/services.py','equipment/services.py','equipment/forms.py','equipment/views.py','equipment/urls.py',
        'equipment/templates/equipment/detail.html','equipment/templates/equipment/status_form.html',
        'equipment/templates/equipment/status_result.html','equipment/templates/equipment/history.html',
        'equipment/test_equipment_status.py','equipment/management/commands/verify_equipment_status.py',
        'reservations/services.py','reservations/management/commands/verify_reservation_transactions.py',
        'reservations/management/commands/verify_own_cancellation.py','reservations/management/commands/verify_admin_cancellation.py',
        'lab_booking/test_runner.py','lab_booking/database_config.py','lab_booking/settings.py',
        '_bmad-output/implementation-artifacts/spec-3-1-equipment-status.md',
        '_bmad-output/implementation-artifacts/story-3-1-checkpoint-1.md',
        '_bmad-output/implementation-artifacts/story-2-8-run-20261128-234855-694/regression.stderr.txt',
        '_bmad-output/implementation-artifacts/preflight-story-2-1.ps1',
        '_bmad-output/implementation-artifacts/story-2-5-review-support/w01-log-contract.ps1',
        '_bmad-output/implementation-artifacts/run-story-3-1-isolated.ps1')) {
        "$((Get-FileHash -LiteralPath (Join-Path $root $path)).Hash)  $path"
    }
}

function Invoke-Story31Stage($Name, $File, [string[]]$Argv, $Marker) {
    $stdout = Join-Path $out "$Name.stdout.txt"
    $stderr = Join-Path $out "$Name.stderr.txt"
    [ordered]@{ executable=$File; argv=$Argv; cwd=$root } | ConvertTo-Json -Depth 3 |
        Set-Content -LiteralPath (Join-Path $out "$Name.command.json") -Encoding UTF8
    $process = Start-W01Redirected $File $root $Argv $stdout $stderr
    Write-W01NativeReceipt (Join-Path $out "$Name.receipt.json") $stdout $stderr $process.ExitCode 'Utf8' 'Utf8_or_raw_native'
    if ($process.ExitCode -ne 0) {
        $script:Story31Exit = $process.ExitCode
        throw "$Name exited $($process.ExitCode). See $stdout and $stderr."
    }
    if ($Marker) { Assert-W01Marker @(Read-W01Lines $stdout) $process.ExitCode $Marker }
}

function Get-Story31TestIds([string[]]$Lines) {
    foreach ($line in $Lines) {
        if ($line -cmatch '^test_\w+ \(([\w.]+)\) \.\.\. (?:ok|skipped .+)$') { $Matches[1] }
    }
}

function Get-Story31RetainedRun($Path, [string[]]$CurrentInputs) {
    $prior = (Resolve-Path -LiteralPath $Path).Path
    if ((Split-Path -Parent $prior) -cne $artifacts -or (Split-Path -Leaf $prior) -cnotmatch '^story-3-1-run-[0-9-]+-[0-9a-f]{32}$') {
        throw 'Retained Story 3.1 archive must be a prior batch in this checkout.'
    }
    $archive = Join-Path $prior 'archive.sha256'
    $rawFiles = @(Read-W01Lines $archive)
    foreach ($line in $rawFiles) {
        if ($line -cnotmatch '^([A-F0-9]{64})  ([a-z0-9.-]+)$') { throw 'Invalid retained batch archive entry.' }
        $digest = $Matches[1]; $leaf = $Matches[2]
        if ((Get-FileHash -LiteralPath (Join-Path $prior $leaf)).Hash -cne $digest) { throw "Retained archive changed: $leaf" }
    }
    foreach ($leaf in @('batch','python-identity','preflight','baseline-before','check','migration-drift','regression','probe','baseline-after')) {
        $receipt = Get-Content -Raw -LiteralPath (Join-Path $prior "$leaf.receipt.json") -Encoding UTF8 | ConvertFrom-Json
        $expectedExit = if ($leaf -in @('batch','probe')) { 1 } else { 0 }
        if ($receipt.exit -ne $expectedExit) { throw "Unexpected original $leaf exit" }
    }
    $source = Join-Path $prior 'source-before.sha256'
    # Only this probe, this batch controller and the Markdown execution record may differ.
    $skip = '  (equipment/management/commands/verify_equipment_status\.py|_bmad-output/implementation-artifacts/(run-story-3-1-isolated\.ps1|spec-3-1-equipment-status\.md))$'
    $priorInputs = @(Read-W01Lines $source)
    if ($priorInputs.Count -ne $CurrentInputs.Count -or
        ((@($priorInputs | Where-Object { $_ -cnotmatch $skip })) -join "`n") -cne
        ((@($CurrentInputs | Where-Object { $_ -cnotmatch $skip })) -join "`n")) { throw 'Retained regression or product inputs no longer match.' }
    if ((@(Read-W01Lines (Join-Path $prior 'regression-counts.txt')) -join '') -cne 'discovered=172 passed=171 skipped=1 story31_passed=13') {
        throw 'Retained Django result does not meet the verified baseline.'
    }
    $records = @(Read-W01Lines (Join-Path $prior 'probe.jsonl') | ForEach-Object { ConvertFrom-Json $_ })
    $cases = @($records | Where-Object { $_.case } | ForEach-Object { $_.case })
    $inputBaseline = (Get-FileHash -LiteralPath (Join-Path $prior 'baseline-before.json')).Hash
    if ($records.Count -ne 41 -or $cases.Count -ne 39 -or @($cases | Sort-Object -Unique).Count -ne 39 -or
        ($cases -join '|') -cne ($records[-1].completed -join '|') -or $cases[-1] -cne 'real-end-booking-first' -or
        ($records[0].database[0..8] -join '|') -cne 'test_lab_booking|lab_booking_test|lab_booking_test|127.0.0.1|5433|170012|read committed|False|False' -or
        -not $records[-1].cleanup -or (Get-FileHash -LiteralPath (Join-Path $prior 'baseline-after.json')).Hash -cne $inputBaseline) {
        throw 'Retained probe coverage, guard identity, or cleanup is incomplete.'
    }
    [pscustomobject]@{ path=$prior; archive_sha256=(Get-FileHash -LiteralPath $archive).Hash; baseline_sha256=$inputBaseline;
        source_manifest_sha256=(Get-FileHash -LiteralPath $source).Hash; cases=$cases; records=$records }
}

$script:Story31Exit = 1
$leases = @()
try {
    $inputLines = @(Get-Story31Inputs)
    $inputs = $inputLines -join "`n"
    $inputs | Set-Content -LiteralPath (Join-Path $out 'source-before.sha256') -Encoding UTF8
    $retained = if ($ResumeFaultsFrom) { Get-Story31RetainedRun $ResumeFaultsFrom $inputLines }
    foreach ($id in @('story31','story28','story24','story25','story23','story22')) {
        $path = Join-Path ([IO.Path]::GetTempPath()) "LabBooking-test-127.0.0.1-5433-$id.lock"
        $leases += [IO.File]::Open($path, 'OpenOrCreate', 'ReadWrite', 'None')
    }
    foreach ($name in @('.story-2-1-remediation.lock','story-2-1-targeted-independent-recheck/.d041-release.lock')) {
        $path = Join-Path $artifacts $name
        if (Test-Path -LiteralPath $path -PathType Leaf) { $leases += [IO.File]::Open($path, 'Open', 'Read', 'None') }
    }
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:LAB_BOOKING_DB_MODE = 'test'
    $env:DJANGO_SETTINGS_MODULE = 'lab_booking.settings'
    $env:LAB_BOOKING_SECRET_KEY = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
    Invoke-Story31Stage 'python-identity' $python @('--version') 'Python 3.13.17'
    Invoke-Story31Stage 'preflight' $shell @('-NoProfile','-ExecutionPolicy','Bypass','-File',
        (Join-Path $artifacts 'preflight-story-2-1.ps1'),'-ProbeIsolatedDatabase','-Passfile',$passfile,'-Psql',$psql,'-Chrome',$chrome) 'STORY21_PREFLIGHT_OK'
    $env:PGPASSFILE = $passfile
    $before = Join-Path $out 'baseline-before.json'
    $after = Join-Path $out 'baseline-after.json'
    $probe = Join-Path $out 'probe.jsonl'
    Invoke-Story31Stage 'baseline-before' $python @('manage.py','verify_admin_reservations','--baseline-only','--evidence',$before) 'STORY25_BASELINE_OK'
    try {
        if ($retained) {
            if ((Get-FileHash -LiteralPath $before).Hash -cne $retained.baseline_sha256) { throw 'Isolated snapshot differs from the retained run.' }
            $retained | Select-Object path,archive_sha256,baseline_sha256,source_manifest_sha256,cases |
                ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $out 'reuse.receipt.json') -Encoding UTF8
        } else {
        Invoke-Story31Stage 'check' $python @('manage.py','check') 'System check identified no issues (0 silenced).'
        Invoke-Story31Stage 'migration-drift' $python @('manage.py','makemigrations','--check','--dry-run') 'No changes detected'
        Invoke-Story31Stage 'regression' $python @('manage.py','test','--keepdb','--parallel','1','-v','2')
        $stdout = @(Read-W01Lines (Join-Path $out 'regression.stdout.txt'))
        $testLog = @(Read-W01Lines (Join-Path $out 'regression.stderr.txt'))
        $new = @($testLog | Where-Object { $_ -cmatch '^test_\w+ \(equipment\.test_equipment_status\.EquipmentStatusTests\.test_\w+\) \.\.\. ok$' })
        $skips = @($testLog | Where-Object { $_ -cmatch '\.\.\. skipped ' })
        $newCount = @(Select-String -LiteralPath (Join-Path $root 'equipment/test_equipment_status.py') -Pattern '^    def test_').Count
        $testCount = 159 + $newCount
        $priorIds = @(Get-Story31TestIds @(Read-W01Lines $priorRegression))
        $actualIds = @(Get-Story31TestIds $testLog)
        if ($priorIds.Count -ne 159 -or $actualIds.Count -ne $testCount -or
            @($actualIds | Sort-Object -Unique).Count -ne $testCount -or
            @($priorIds | Where-Object { $actualIds -cnotcontains $_ }).Count) {
            throw 'The exact Story 2.8 baseline test names were not all present.'
        }
        if ($stdout -cnotcontains "Found $testCount test(s)." -or -not ($testLog -cmatch "^Ran $testCount tests? in ") -or
            $new.Count -ne $newCount -or $skips.Count -gt 1 -or
            ($skips.Count -eq 1 -and $skips[0] -cnotmatch 'Set LAB_BOOKING_R1_CHROME to opt in')) {
            throw 'Unexpected Django test count, Story 3.1 outcomes, or skip.'
        }
        "discovered=$testCount passed=$(($testCount - $skips.Count)) skipped=$($skips.Count) story31_passed=$($new.Count)" |
            Set-Content -LiteralPath (Join-Path $out 'regression-counts.txt') -Encoding UTF8
        }
        $expectedFaults = 'fault-status-write|fault-F1-history|fault-F2|fault-F3|fault-F4|client-only-disconnect'
        $cases = if ($retained) { 6 } else { 45 }
        $probeArgs = @('manage.py','verify_equipment_status','--evidence',$probe)
        if ($retained) { $probeArgs += '--faults-only' }
        Invoke-Story31Stage 'probe' $python $probeArgs "STORY31_PROBE_OK cases=$cases (F4 simulates confirmation loss after real COMMIT)"
        $records = @(Read-W01Lines $probe | ForEach-Object { ConvertFrom-Json $_ })
        $completed = @($records | Where-Object { $_.case } | ForEach-Object { $_.case })
        $authRecords = if ($retained) { $retained.records } else { $records }
        $allCases = if ($retained) { @($retained.cases) + $completed } else { $completed }
        $access = $authRecords[1]
        $revocations = @($authRecords | Where-Object { $_.case -in @('wait-revoke-role','wait-revoke-active') })
        if ($records.Count -ne ($cases + 2) -or -not $records[-1].cleanup -or
            @($completed | Sort-Object -Unique).Count -ne $cases -or
            ($completed -join '|') -cne ($records[-1].completed -join '|') -or
            ($retained -and ($completed -join '|') -cne $expectedFaults) -or
            @($allCases | Sort-Object -Unique).Count -ne 45 -or
            $access.case -ne 'history-and-access' -or $access.unauthorized_passed -ne 48 -or $access.unauthorized_total -ne 48 -or
            $revocations.Count -ne 2 -or @($revocations | Where-Object { $_.result.response.status -ne 403 }).Count -or
            ($records[0].database[0..8] -join '|') -cne 'test_lab_booking|lab_booking_test|lab_booking_test|127.0.0.1|5433|170012|read committed|False|False') {
            throw 'Probe identity, unique case count, authorization, or cleanup evidence mismatch.'
        }
        'unauthorized_http_passed=50 unauthorized_http_total=50 direct=48 post_lock_revocations=2' |
            Set-Content -LiteralPath (Join-Path $out 'permission-counts.txt') -Encoding UTF8
    } finally {
        # Exit 103 means the approved interpreter cannot run here. Stop without retry or substitution.
        if ($script:Story31Exit -ne 103) {
            Invoke-Story31Stage 'baseline-after' $python @('manage.py','verify_admin_reservations','--baseline-only','--evidence',$after) 'STORY25_BASELINE_OK'
            if ((Get-FileHash -LiteralPath $before).Hash -cne (Get-FileHash -LiteralPath $after).Hash) {
                throw 'Isolated database baseline changed.'
            }
        }
    }
    $afterInputs = @(Get-Story31Inputs) -join "`n"
    $afterInputs | Set-Content -LiteralPath (Join-Path $out 'source-after.sha256') -Encoding UTF8
    if ($inputs -cne $afterInputs) { throw 'Verification inputs changed during the batch.' }
    'STORY31_ISOLATED_BATCH_OK' | Set-Content -LiteralPath (Join-Path $out 'outcome.txt') -Encoding UTF8
    Write-Output 'STORY31_ISOLATED_BATCH_OK'
    exit 0
} catch {
    $_.ToString() | Set-Content -LiteralPath (Join-Path $out 'failure.txt') -Encoding UTF8
    [Console]::Error.WriteLine($_.ToString())
    exit $script:Story31Exit
} finally {
    foreach ($lease in $leases) { $lease.Dispose() }
}
