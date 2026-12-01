[CmdletBinding()]
param([switch]$Preview, [switch]$Polish, [switch]$MobileTable, [switch]$ReviewFixes)

$ErrorActionPreference = 'Stop'
if ($ReviewFixes -and ($Preview -or $Polish -or $MobileTable)) { throw 'ReviewFixes must run on its own.' }
if ($MobileTable) { $Polish = $true }
if ($Preview -and $Polish) { throw 'Select either Preview or Polish, not both.' }
$artifacts = $PSScriptRoot
$root = (Resolve-Path -LiteralPath (Join-Path $artifacts '../..')).Path
$python = Join-Path $root '.venv\Scripts\python.exe'
$powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$psql = 'C:\Program Files\PostgreSQL\17\bin\psql.exe'
$passfile = if ($env:PGPASSFILE) { $env:PGPASSFILE } else { Join-Path $env:LOCALAPPDATA 'LabBooking\PostgreSQL17\pgpass.conf' }
$baseline = '49f0b94b236a70073e20e5fe10f883ed6e11f62c'
. (Join-Path $artifacts 'story-2-5-review-support\w01-log-contract.ps1')
Set-W01WireEncoding

$batchPrefix = if ($ReviewFixes) { 'ui-review-fixes-' } elseif ($Preview) { 'ui-preview-' } elseif ($MobileTable) { 'ui-mobile-table-' } elseif ($Polish) { 'ui-polish-' } else { 'ui-run-' }
$batch = $batchPrefix + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + [guid]::NewGuid().ToString('N')
$out = (New-Item -ItemType Directory -Path (Join-Path $artifacts $batch)).FullName
Write-Host "UI evidence: $out"

function Invoke-Phase([string]$Name, [string]$File, [string[]]$Argv, [switch]$AllowFailure) {
    $stdout = Join-Path $out "$Name.stdout.txt"
    $stderr = Join-Path $out "$Name.stderr.txt"
    [ordered]@{ executable=$File; cwd=$root; argv=$Argv; started=(Get-Date -Format o) } |
        ConvertTo-Json -Depth 3 | Set-Content -LiteralPath (Join-Path $out "$Name.command.json") -Encoding UTF8
    $process = Start-W01Redirected $File $root $Argv $stdout $stderr
    Write-W01NativeReceipt (Join-Path $out "$Name.receipt.json") $stdout $stderr $process.ExitCode 'Utf8' 'Utf8_or_raw_native'
    if ($AllowFailure) { return $process.ExitCode }
    if ($process.ExitCode -ne 0) { throw "$Name exited $($process.ExitCode). See the raw evidence in $out." }
}

function Get-UiInputHashes {
    $inputs = & git -C $root ls-files --cached --others --exclude-standard -- accounts audit equipment lab_booking reservations manage.py requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Unable to enumerate UI inputs.' }
    $inputs += @('_bmad-output/implementation-artifacts/run-ui-isolated.ps1',
        '_bmad-output/implementation-artifacts/preflight-story-2-1.ps1',
        '_bmad-output/implementation-artifacts/story-2-5-review-support/w01-log-contract.ps1')
    foreach ($file in ($inputs | Sort-Object -Unique)) {
        "$((Get-FileHash -LiteralPath (Join-Path $root $file) -Algorithm SHA256).Hash)  $file"
    }
}

function Get-UiRegressionSummary([string[]]$Stdout, [string[]]$Stderr, [int]$ExitCode, [int]$Expected = 172) {
    $methods = [ordered]@{}
    $reportedFailures = [Collections.Generic.List[object]]::new()
    $summary = @{}
    $ran = $null
    $discovered = $null
    $footer = $null
    foreach ($line in $Stdout) {
        if ($line -cmatch '^Found (?<count>\d+) test\(s\)\.$') { $discovered = [int]$Matches['count'] }
    }
    foreach ($line in $Stderr) {
        if ($line -cmatch '^test_\w+ \((?<id>[\w.]+)\) \.\.\.(?: (?<state>ok|FAIL|ERROR|skipped\b.*))?\s*$') {
            $id = $Matches.id
            $state = [string]$Matches.state
            if ($state -clike 'skipped*') { $state = 'skipped' }
            $methods[$id] = $state
        } elseif ($line -cmatch '^(?<state>FAIL|ERROR): test_\w+ \((?<id>[\w.]+)\)(?<case> .*)?$') {
            $id = $Matches.id
            $state = $Matches.state
            $reportedFailures.Add([ordered]@{id=$id; state=$state; subtest=([string]$Matches.case).Trim()})
            if ($methods.Contains($id) -and $methods[$id] -cne 'ERROR') { $methods[$id] = $state }
        } elseif ($line -cmatch '^Ran (?<count>\d+) tests? in ') {
            $ran = [int]$Matches['count']
        } elseif ($line -cmatch '^(?<state>OK|FAILED)(?: \((?<parts>[^()]*)\))?$') {
            $footer = $Matches.state
            foreach ($item in ([string]$Matches.parts -split ', ')) {
                if ($item -cmatch '^(?<name>[a-z ]+)=(?<count>\d+)$') {
                    $summary[$Matches.name] = [int]$Matches['count']
                }
            }
        }
    }
    $chromeId = 'equipment.tests.EquipmentCatalogTests.test_ac2_description_keeps_multiline_literal_text_in_chrome'
    $passed = @($methods.Values | Where-Object { $_ -ceq 'ok' }).Count
    $failed = @($methods.Values | Where-Object { $_ -ceq 'FAIL' }).Count
    $errors = @($methods.Values | Where-Object { $_ -ceq 'ERROR' }).Count
    $skipped = @($methods.Values | Where-Object { $_ -ceq 'skipped' }).Count
    $consistent = ($null -ne $ran -and $null -ne $footer -and
        $discovered -eq $ran -and $methods.Count -eq $ran -and
        ($passed + $failed + $errors + $skipped) -eq $ran)
    [ordered]@{exit=$ExitCode; expected=$Expected; discovered=$discovered; ran=$ran; footer=$footer;
        passed=$passed; failed_methods=$failed; error_methods=$errors; skipped=$skipped;
        failure_assertions=[int]$summary['failures']; error_assertions=[int]$summary['errors'];
        consistent=[bool]$consistent; legacy_chrome=$methods[$chromeId]; findings=$reportedFailures.ToArray()}
}

function Write-PolishReuse([string[]]$Current, [string]$Head) {
    $prior = Join-Path $artifacts 'ui-run-20261201-001936-406-bd8b8648edfa4af39c251da65d676733'
    $manifest = Join-Path $prior 'archive.sha256'
    $members = @(Read-W01Lines $manifest)
    foreach ($line in $members) {
        if ($line -cnotmatch '^(?<hash>[A-F0-9]{64})  (?<file>[a-z0-9.-]+)$') { throw 'Malformed prior archive member.' }
        $expected = $Matches.hash
        if ((Get-FileHash -LiteralPath (Join-Path $prior $Matches.file)).Hash -cne $expected) { throw 'Prior archive hash mismatch.' }
    }
    $before = @(Read-W01Lines (Join-Path $prior 'source-before.sha256'))
    $after = @(Read-W01Lines (Join-Path $prior 'source-after.sha256'))
    $oldCounts = Read-W01Text (Join-Path $prior 'regression-counts.json') | ConvertFrom-Json
    $oldChrome = Read-W01Text (Join-Path $prior 'chrome.receipt.json') | ConvertFrom-Json
    $oldEnvironment = Read-W01Text (Join-Path $prior 'environment.json') | ConvertFrom-Json
    $oldRegression = Read-W01Text (Join-Path $prior 'regression.receipt.json') | ConvertFrom-Json
    $oldMarker = @(Read-W01Lines (Join-Path $prior 'outcome.txt'))
    if ($members.Count -ne 65 -or $before.Count -ne 115 -or
        ($before -join "`n") -cne ($after -join "`n") -or $Head -cne $oldEnvironment.head -or
        $oldMarker.Count -ne 1 -or $oldMarker[0] -cne 'UI_ISOLATED_BATCH_OK' -or
        $oldCounts.passed -ne 172 -or $oldCounts.failed_methods -or $oldCounts.error_methods -or $oldCounts.skipped -or
        $oldCounts.legacy_chrome -cne 'ok' -or $oldRegression.exit -ne 0 -or $oldChrome.exit -ne 0) {
        throw 'Prior evidence does not meet the recorded full-batch contract.'
    }
    $allowed = @('accounts/templates/accounts/login.html','accounts/templates/ui/_styles.html',
        'equipment/templates/equipment/detail.html','reservations/templates/reservations/admin_list.html',
        'reservations/templates/reservations/list.html','reservations/management/commands/verify_ui.py',
        '_bmad-output/implementation-artifacts/run-ui-isolated.ps1')
    $oldByPath = @{}
    foreach ($entry in $before) {
        $parts = $entry -split '  ',2
        $oldByPath[$parts[1]] = $parts[0]
    }
    if ($Current.Count -ne $before.Count) { throw 'Different number of source files. Do not reuse the full-batch evidence.' }
    $changed = @(foreach ($entry in $Current) {
        $parts = $entry -split '  ',2
        $path = $parts[1]
        if (-not $oldByPath.ContainsKey($path)) { throw "Unrecorded source input: $path" }
        if ($oldByPath[$path] -cne $parts[0]) {
            if ($path -cnotin $allowed) { throw "Unexpected source change outside polish scope: $path" }
            $path
        }
        $oldByPath.Remove($path)
    })
    if ($oldByPath.Count -ne 0) { throw 'Missing source inputs.' }
    [ordered]@{prior_batch=(Split-Path -Leaf $prior); prior_manifest_sha256=(Get-FileHash -LiteralPath $manifest).Hash;
        prior_regression_sha256=(Get-FileHash -LiteralPath (Join-Path $prior 'regression-counts.json')).Hash;
        prior_chrome_sha256=(Get-FileHash -LiteralPath (Join-Path $prior 'chrome.jsonl')).Hash;
        checked_members=$members.Count; unchanged_inputs=$before.Count-$changed.Count; changed_inputs=$changed} |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $out 'polish-reuse.json') -Encoding UTF8
}

function Write-ReviewReuse([string[]]$Current, [string]$Head) {
    $prior = Join-Path $artifacts 'ui-mobile-table-20261201-111437-903-39d49d75ced14c98a8c4f29755494f41'
    $manifest = Join-Path $prior 'archive.sha256'
    $digest = (Get-FileHash -LiteralPath $manifest).Hash
    if ($Head -cne $baseline -or $digest -cne '124009C55A8441855BF976DEA33B8DD0C223643F2E8D907E95681A6E7D9DBD65') {
        throw 'Review fixes must reuse the verified mobile-table candidate and its Git baseline.'
    }
    $members = @(Read-W01Lines $manifest)
    foreach ($line in $members) {
        if ($line -cnotmatch '^(?<hash>[A-F0-9]{64})  (?<file>[a-z0-9.-]+)$') { throw 'Malformed mobile-table archive.' }
        $expected = $Matches.hash
        if ((Get-FileHash -LiteralPath (Join-Path $prior $Matches.file)).Hash -cne $expected) { throw 'Mobile-table archive member changed.' }
    }
    $before = @(Read-W01Lines (Join-Path $prior 'source-before.sha256'))
    $after = @(Read-W01Lines (Join-Path $prior 'source-after.sha256'))
    if ($members.Count -ne 30 -or $before.Count -ne $Current.Count -or ($before -join "`n") -cne ($after -join "`n") -or
        (Get-FileHash -LiteralPath (Join-Path $prior 'source-after.sha256')).Hash -cne '49AF4DC7882EDA4D3726932891ECD943B2FD5BE9D26A2A6ACD206E06F0CA7D7B') {
        throw 'Prior source inventory does not match the independently reviewed candidate.'
    }
    $changes = @(Compare-Object -ReferenceObject $before -DifferenceObject $Current -CaseSensitive |
        ForEach-Object { ($_.InputObject -split '  ',2)[1] } | Sort-Object -Unique)
    $allowed = @('equipment/templates/equipment/detail.html','reservations/templates/reservations/admin_detail.html',
        'reservations/management/commands/verify_ui.py','_bmad-output/implementation-artifacts/run-ui-isolated.ps1')
    if ($changes.Count -ne $allowed.Count -or @($changes | Where-Object { $_ -cnotin $allowed }).Count) {
        throw 'Unexpected source difference in the independent-review remediation.'
    }
    [ordered]@{prior_batch=(Split-Path -Leaf $prior); prior_manifest_sha256=$digest; checked_members=$members.Count;
        unchanged_inputs=$before.Count-$changes.Count; changed_inputs=$changes} |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $out 'review-reuse.json') -Encoding UTF8
}

function Write-MobileTableReuse([string[]]$Current) {
    $prior = Join-Path $artifacts 'ui-polish-20261201-090753-142-52edbd080808424e8f85d6ccca5f9fef'
    $manifest = Join-Path $prior 'archive.sha256'
    # Bind reuse to the previously inspected record, including its raw outputs and 16 PNGs.
    $digest = (Get-FileHash -LiteralPath $manifest).Hash
    if ($digest -cne 'E01D85062090A89474D7BEF4162388C7BD6B809DACA166CDC0F1534E52374ED1') {
        throw 'Previous polish archive is not the inspected batch.'
    }
    foreach ($line in @(Read-W01Lines $manifest)) {
        if ($line -cnotmatch '^(?<hash>[A-F0-9]{64})  (?<file>[a-z0-9.-]+)$') { throw 'Malformed polish archive.' }
        $expected = $Matches.hash
        if ((Get-FileHash -LiteralPath (Join-Path $prior $Matches.file)).Hash -cne $expected) { throw 'Polish archive member changed.' }
    }
    $before = @(Read-W01Lines (Join-Path $prior 'source-before.sha256'))
    $after = @(Read-W01Lines (Join-Path $prior 'source-after.sha256'))
    if ($before.Count -ne $Current.Count -or ($before -join "`n") -cne ($after -join "`n")) {
        throw 'Prior polish source inventory does not match.'
    }
    $changes = @(Compare-Object -ReferenceObject $before -DifferenceObject $Current -CaseSensitive |
        ForEach-Object { ($_.InputObject -split '  ',2)[1] } | Sort-Object -Unique)
    $allowed = @('accounts/templates/ui/_styles.html','reservations/management/commands/verify_ui.py',
        '_bmad-output/implementation-artifacts/run-ui-isolated.ps1')
    if ($changes.Count -ne 3 -or @($changes | Where-Object { $_ -cnotin $allowed }).Count) {
        throw 'Source scope is not the mobile table CSS plus its verification tools.'
    }
    [ordered]@{prior_batch=(Split-Path -Leaf $prior); prior_manifest_sha256=$digest;
        unchanged_inputs=$before.Count-$changes.Count; changed_inputs=$changes} |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $out 'mobile-table-reuse.json') -Encoding UTF8
}

$mutexName = 'Local\LabBookingUiIsolated5433'
$mutex = [Threading.Mutex]::new($false, $mutexName)
$locked = $false
$scope = if ($ReviewFixes) { 'review-fixes' } elseif ($Preview) { 'preview' } elseif ($MobileTable) { 'mobile-table' } elseif ($Polish) { 'polish' } else { 'full' }
$lockPath = Join-Path $out 'lock.json'
$lockReceipt = [ordered]@{mutex=$mutexName; launcher_pid=$PID; scope=$scope;
    attempted_at=(Get-Date -Format o); status='not-acquired'; abandoned=$false}
$original = @{}
foreach ($envName in @('LAB_BOOKING_DB_MODE','PGPASSFILE','LAB_BOOKING_R1_CHROME','LAB_BOOKING_SECRET_KEY','PYTHONUTF8','PYTHONIOENCODING','NO_COLOR')) {
    $original[$envName] = [Environment]::GetEnvironmentVariable($envName, 'Process')
}
try {
    try { $locked = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] {
        $locked = $true
        $lockReceipt.abandoned = $true
    }
    if (-not $locked) {
        $lockReceipt.status = 'busy'
        throw 'Another UI verification batch holds the named mutex. If a preview is open, return to its original console and press Enter; wait for fixture cleanup before retrying.'
    }
    $lockReceipt.status = 'acquired'
    $lockReceipt | ConvertTo-Json | Set-Content -LiteralPath $lockPath -Encoding UTF8
    $env:LAB_BOOKING_DB_MODE = 'test'
    $env:PGPASSFILE = $passfile
    $env:LAB_BOOKING_R1_CHROME = $chrome
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $env:NO_COLOR = '1'
    if ($Preview -or -not $env:LAB_BOOKING_SECRET_KEY) { $env:LAB_BOOKING_SECRET_KEY = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N') }
    $sha = & git -C $root rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Unable to read the worktree SHA.' }
    [ordered]@{baseline=$baseline; head=$sha; machine=$env:COMPUTERNAME; os=[Environment]::OSVersion.VersionString;
        started=(Get-Date -Format o); mode='test'; chrome=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion} |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $out 'environment.json') -Encoding UTF8
    $hashes = @(Get-UiInputHashes)
    $hashes | Set-Content -LiteralPath (Join-Path $out 'source-before.sha256') -Encoding UTF8
    if ($Polish) { Write-PolishReuse -Current $hashes -Head $sha }
    if ($MobileTable) { Write-MobileTableReuse -Current $hashes }
    if ($ReviewFixes) { Write-ReviewReuse -Current $hashes -Head $sha }
    $preflight = Join-Path $artifacts 'preflight-story-2-1.ps1'
    Invoke-Phase 'preflight' $powershell @('-NoProfile','-ExecutionPolicy','Bypass','-File',$preflight,
        '-ProbeIsolatedDatabase','-Passfile',$passfile,'-Chrome',$chrome,'-Psql',$psql)
    $identity = @(Read-W01Lines (Join-Path $out 'preflight.stdout.txt'))
    Assert-W01Marker $identity 0 'STORY21_PREFLIGHT_OK'
    if ('isolated_identity=test_lab_booking|lab_booking_test|127.0.0.1|5433|170012' -cnotin $identity) {
        throw 'The actual database identity has not been proven.'
    }
    if ($Polish -or $ReviewFixes) {
        # Read-only: reject lingering connections or any fixture rows, including after an abandoned launch.
        $snapshotSql = @(
            'SELECT current_database(),current_user,host(inet_server_addr()),inet_server_port(),'
            "(SELECT count(*) FROM pg_catalog.pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid() AND backend_type='client backend'),"
            '(SELECT count(*) FROM public.django_migrations),(SELECT count(*) FROM public.accounts_user),'
            '(SELECT count(*) FROM public.django_session),(SELECT count(*) FROM public.equipment_equipment),'
            '(SELECT count(*) FROM public.reservations_reservation),(SELECT count(*) FROM public.audit_operationhistory)'
        ) -join ' '
        Invoke-Phase 'recovery-baseline' $psql @('-X','-w','-q','-A','-t','-F','|',
            '-h','127.0.0.1','-p','5433','-U','lab_booking_test','-d','test_lab_booking',
            '-v','ON_ERROR_STOP=1','-c',$snapshotSql)
        Assert-W01Marker @(Read-W01Lines (Join-Path $out 'recovery-baseline.stdout.txt')) 0 'test_lab_booking|lab_booking_test|127.0.0.1|5433|0|19|0|0|0|0|0'
    }
    if ($Preview) {
        # Do not redirect the interactive terminal or capture fixture credentials.
        Write-Host "Preview owns the UI mutex (launcher PID $PID). Press Enter in this console after browsing to clean up and release it."
        Push-Location -LiteralPath $root
        try {
            & $python -B manage.py verify_ui --preview --evidence-dir $out
            $previewExit = $LASTEXITCODE
        } finally { Pop-Location }
        if ($previewExit -ne 0) { throw "UI preview exited $previewExit." }
        'UI_PREVIEW_CLEANUP_OK' | Set-Content -LiteralPath (Join-Path $out 'outcome.txt') -Encoding UTF8
        return
    }
    $testArgs = @('-B','manage.py','test','--keepdb','--parallel','1','-v','2')
    $expectedCount = 172
    if ($ReviewFixes) {
        $labels = @(
            'equipment.tests.EquipmentCatalogTests.test_ac2_catalog_links_and_direct_detail_match_each_target_for_each_role',
            'reservations.test_admin_reservations.AdminReservationTests.test_detail_keeps_history_order_actor_identity_and_validated_navigation',
            'reservations.tests.ReservationTests.test_ac1_both_roles_follow_detail_submit_with_csrf_and_read_own_result'
        )
        $expectedCount = $labels.Count
        $testArgs += $labels
    } elseif ($Polish) {
        $labels = @(
            'accounts.tests.AccountLoginTests.test_ac1_preset_roles_log_in_and_refresh',
            'accounts.tests.AccountLoginTests.test_ac2_unknown_wrong_and_missing_credentials_are_denied',
            'accounts.tests.AccountLoginTests.test_ac5_missing_and_invalid_csrf_tokens_are_denied',
            'reservations.test_occupancy.EquipmentOccupancyTests.test_ac5_three_roles_use_detail_entry_and_only_see_interval_projection',
            'reservations.test_occupancy.EquipmentOccupancyTests.test_ac7_empty_and_past_do_not_imply_reservable_and_submit_rechecks',
            'reservations.test_admin_reservations.AdminReservationTests.test_full_list_keeps_five_states_with_dual_status_and_persisted_reason',
            'reservations.test_own_reservations.OwnReservationsTests.test_ac1_five_states_and_complete_fields_on_both_pages'
        )
        if ($MobileTable) { $labels = @($labels | Where-Object { $_ -clike 'reservations.test_admin_reservations.*' }) }
        $expectedCount = $labels.Count
        $testArgs += $labels
    } else {
        Invoke-Phase 'check' $python @('-B','manage.py','check')
        Invoke-Phase 'migration-drift' $python @('-B','manage.py','makemigrations','--check','--dry-run')
    }
    $regExit = Invoke-Phase -Name 'regression' -File $python -Argv $testArgs -AllowFailure
    $reg = Get-UiRegressionSummary -ExitCode $regExit -Expected $expectedCount -Stdout @(Read-W01Lines (Join-Path $out 'regression.stdout.txt')) `
        -Stderr @(Read-W01Lines (Join-Path $out 'regression.stderr.txt'))
    $reg | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $out 'regression-counts.json') -Encoding UTF8
    if ($reg.exit -ne 0 -or -not $reg.consistent -or $reg.footer -cne 'OK' -or
        $reg.passed -ne $expectedCount -or $reg.failure_assertions -or $reg.error_assertions -or
        (-not ($Polish -or $ReviewFixes) -and $reg.legacy_chrome -cne 'ok')) {
        throw "Django regression not accepted (exit=$regExit, ran=$($reg.ran), passed=$($reg.passed), failed_methods=$($reg.failed_methods), error_methods=$($reg.error_methods), skipped=$($reg.skipped), legacy_chrome=$($reg.legacy_chrome)). See the raw logs and regression-counts.json."
    }
    $chromeArgs = @('-B','manage.py','verify_ui','--evidence-dir',$out)
    if ($ReviewFixes) { $chromeArgs += '--review-fixes' } elseif ($MobileTable) { $chromeArgs += '--mobile-table' } elseif ($Polish) { $chromeArgs += '--polish' }
    $chromeMarker = if ($ReviewFixes) { 'UI_REVIEW_FIXES_CHROME_OK' } elseif ($MobileTable) { 'UI_MOBILE_TABLE_CHROME_OK' } elseif ($Polish) { 'UI_POLISH_CHROME_OK' } else { 'UI_CHROME_OK routes=19 templates=25 total_templates=36' }
    Invoke-Phase 'chrome' $python $chromeArgs
    Assert-W01Marker @(Read-W01Lines (Join-Path $out 'chrome.stdout.txt')) 0 $chromeMarker
    $after = @(Get-UiInputHashes)
    $after | Set-Content -LiteralPath (Join-Path $out 'source-after.sha256') -Encoding UTF8
    if (($after -join "`n") -cne ($hashes -join "`n")) { throw 'UI source changed during verification.' }
    $outcome = if ($ReviewFixes) { 'UI_REVIEW_FIXES_BATCH_OK' } elseif ($MobileTable) { 'UI_MOBILE_TABLE_BATCH_OK' } elseif ($Polish) { 'UI_POLISH_BATCH_OK' } else { 'UI_ISOLATED_BATCH_OK' }
    $outcome | Set-Content -LiteralPath (Join-Path $out 'outcome.txt') -Encoding UTF8
    Write-Host $outcome
} catch {
    $_.Exception.Message | Set-Content -LiteralPath (Join-Path $out 'failure.txt') -Encoding UTF8
    throw
} finally {
    try {
        foreach ($envName in $original.Keys) { [Environment]::SetEnvironmentVariable($envName, $original[$envName], 'Process') }
    } finally {
        try {
            if ($locked) {
                $mutex.ReleaseMutex()
                $lockReceipt.status = 'released'
                $lockReceipt['released_at'] = (Get-Date -Format o)
            }
        } finally { $mutex.Dispose() }
    }
    $lockReceipt | ConvertTo-Json | Set-Content -LiteralPath $lockPath -Encoding UTF8
    Get-ChildItem -LiteralPath $out -File | Sort-Object Name | ForEach-Object {
        "$((Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash)  $($_.Name)"
    } | Set-Content -LiteralPath (Join-Path $out 'archive.sha256') -Encoding UTF8
}
