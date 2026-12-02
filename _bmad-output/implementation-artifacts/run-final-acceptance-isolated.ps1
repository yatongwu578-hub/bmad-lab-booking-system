[CmdletBinding()]
param([ValidateSet('All','Permissions','Integration')][string]$Scope = 'All')

$ErrorActionPreference = 'Stop'
$artifacts = $PSScriptRoot
$root = (Resolve-Path -LiteralPath (Join-Path $artifacts '../..')).Path
$candidate = '69321fdefe7a109dd15e15f2e7ec9bbdab0bba66'
$python = Join-Path $root '.venv/Scripts/python.exe'
$powershell = Join-Path $env:SystemRoot 'System32/WindowsPowerShell/v1.0/powershell.exe'
$chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
$psql = 'C:/Program Files/PostgreSQL/17/bin/psql.exe'
$passfile = if ($env:PGPASSFILE) { $env:PGPASSFILE } else { Join-Path $env:LOCALAPPDATA 'LabBooking/PostgreSQL17/pgpass.conf' }
. (Join-Path $artifacts 'story-2-5-review-support/w01-log-contract.ps1')
Set-W01WireEncoding

$name = 'final-acceptance-run-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + [guid]::NewGuid().ToString('N')
$out = (New-Item -ItemType Directory -Path (Join-Path $artifacts $name)).FullName
Write-Host "Final acceptance evidence: $out"
$probe = Join-Path $artifacts 'final-acceptance-probe.py'
$trackedScope = @('accounts','audit','equipment','lab_booking','reservations','manage.py','requirements.txt')
$mutex = [Threading.Mutex]::new($false, 'Local\LabBookingUiIsolated5433')
$locked = $false
$original = @{}

function Invoke-Phase([string]$Name, [string]$File, [string[]]$Argv) {
    $stdout = Join-Path $out "$Name.stdout.txt"
    $stderr = Join-Path $out "$Name.stderr.txt"
    # The preflight takes a protected passfile path, not the file contents.
    [ordered]@{ executable=$File; cwd=$root; argv=$Argv; started=(Get-Date -Format o) } |
        ConvertTo-Json -Depth 3 | Set-Content -LiteralPath (Join-Path $out "$Name.command.json") -Encoding UTF8
    $process = Start-W01Redirected $File $root $Argv $stdout $stderr
    Write-W01NativeReceipt (Join-Path $out "$Name.receipt.json") $stdout $stderr $process.ExitCode 'Utf8' 'Utf8_or_raw_native'
    if ($process.ExitCode -ne 0) { throw "$Name exited $($process.ExitCode). See its receipt." }
}

function Get-CandidateFiles {
    $head = & git -C $root rev-parse HEAD
    if ($LASTEXITCODE -ne 0 -or $head -cne $candidate) { throw 'Candidate HEAD mismatch.' }
    $sourceStatus = @(& git -C $root status --porcelain -uall -- @trackedScope)
    if ($LASTEXITCODE -ne 0 -or $sourceStatus.Count -ne 0) { throw 'Candidate source inputs are not clean.' }
    $files = @(& git -C $root ls-files -- @trackedScope)
    if ($LASTEXITCODE -ne 0 -or $files.Count -eq 0) { throw 'Could not enumerate candidate files.' }
    foreach ($file in $files) {
        "$((Get-FileHash -LiteralPath (Join-Path $root $file)).Hash)  $file"
    }
    foreach ($tool in @($PSCommandPath, $probe)) {
        "$((Get-FileHash -LiteralPath $tool).Hash)  $tool"
    }
}

try {
    try { $locked = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $locked = $true }
    if (-not $locked) { throw 'Another guarded browser or verification batch is active.' }
    foreach ($name in @('LAB_BOOKING_DB_MODE','PGPASSFILE','LAB_BOOKING_R1_CHROME','LAB_BOOKING_SECRET_KEY',
                         'PYTHONUTF8','PYTHONIOENCODING','NO_COLOR','DJANGO_SETTINGS_MODULE')) {
        $original[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
    }
    $env:LAB_BOOKING_DB_MODE = 'test'
    $env:DJANGO_SETTINGS_MODULE = 'lab_booking.settings'
    $env:PGPASSFILE = $passfile
    $env:LAB_BOOKING_R1_CHROME = $chrome
    $env:LAB_BOOKING_SECRET_KEY = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $env:NO_COLOR = '1'
    $hashes = @(Get-CandidateFiles)
    $hashes | Set-Content -LiteralPath (Join-Path $out 'source-before.sha256') -Encoding UTF8
    $tracking = & git -C $root rev-parse refs/remotes/origin/main
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the local origin/main tracking reference.' }
    [ordered]@{ head=$candidate; local_origin_main=$tracking; scope=$Scope;
        target='127.0.0.1:5433/test_lab_booking'; started=(Get-Date -Format o);
        os=[Environment]::OSVersion.VersionString; chrome=(Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion } |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $out 'environment.json') -Encoding UTF8
    Invoke-Phase 'preflight' $powershell @('-NoProfile','-ExecutionPolicy','Bypass','-File',
        (Join-Path $artifacts 'preflight-story-2-1.ps1'),'-ProbeIsolatedDatabase',
        '-Passfile',$passfile,'-Chrome',$chrome,'-Psql',$psql)
    if ($Scope -ne 'Integration') {
        Invoke-Phase 'permissions' $python @('-B',$probe,(Join-Path $out 'permissions.jsonl'))
    }
    if ($Scope -ne 'Permissions') {
        Invoke-Phase 'check' $python @('-B','manage.py','check')
        Invoke-Phase 'migration-drift' $python @('-B','manage.py','makemigrations','--check','--dry-run')
        $labels = @(
            'accounts.tests.AccountLoginTests.test_ac1_preset_roles_log_in_and_refresh',
            'equipment.tests.EquipmentCatalogTests.test_ac2_description_keeps_multiline_literal_text_in_chrome',
            'equipment.test_edit.EquipmentEditTests.test_ac4_t03_six_role_denials_with_valid_post_csrf_do_not_read_target',
            'reservations.tests.ReservationTests.test_ac1_both_roles_follow_detail_submit_with_csrf_and_read_own_result',
            'reservations.test_occupancy.EquipmentOccupancyTests.test_ac7_empty_and_past_do_not_imply_reservable_and_submit_rechecks',
            'reservations.test_own_reservations.OwnReservationsTests.test_ac1_five_states_and_complete_fields_on_both_pages',
            'reservations.test_admin_reservations.AdminReservationTests.test_detail_keeps_history_order_actor_identity_and_validated_navigation',
            'reservations.test_admin_approval.AdminApprovalTests.test_unauthorized_csrf_and_forged_principal_leave_all_data_untouched',
            'reservations.test_admin_rejection.AdminRejectionTests.test_rendered_csrf_form_rejects_and_shows_reason_to_applicant',
            'reservations.test_admin_cancellation.AdminCancellationTests.test_permissions_and_csrf_fail_before_target_access_or_expiry',
            'equipment.test_equipment_status.EquipmentStatusTests.test_unauthorized_matrix_with_existing_and_missing_objects',
            'equipment.test_equipment_status.EquipmentStatusTests.test_recovery_future_boundary_terminal_conflict_and_separate_labels'
        )
        $testArgs = @('-B','manage.py','test','--keepdb','--parallel','1','-v','2') + $labels
        Invoke-Phase 'targeted-django' $python $testArgs
        $testErr = @(Read-W01Lines (Join-Path $out 'targeted-django.stderr.txt'))
        if ($testErr -cnotcontains 'OK' -or @($testErr -match "^Ran $($labels.Count) tests in ").Count -ne 1) {
            throw 'Targeted Django count or no-skip summary did not match.'
        }
        Invoke-Phase 'chrome' $python @('-B','manage.py','verify_ui','--evidence-dir',$out)
        Assert-W01Marker @(Read-W01Lines (Join-Path $out 'chrome.stdout.txt')) 0 'UI_CHROME_OK routes=19 templates=25 total_templates=36'
    }
    "FINAL_ACCEPTANCE_ISOLATED_OK scope=$Scope" | Set-Content -LiteralPath (Join-Path $out 'outcome.txt') -Encoding UTF8
} catch {
    $_.Exception.Message | Set-Content -LiteralPath (Join-Path $out 'failure.txt') -Encoding UTF8
    throw
} finally {
    try {
        if ($hashes) {
            $after = @(Get-CandidateFiles)
            $after | Set-Content -LiteralPath (Join-Path $out 'source-after.sha256') -Encoding UTF8
            if (($hashes -join "`n") -cne ($after -join "`n")) { throw 'Candidate inputs changed during the run.' }
        }
    } finally {
        foreach ($name in $original.Keys) { [Environment]::SetEnvironmentVariable($name, $original[$name], 'Process') }
        if ($locked) { $mutex.ReleaseMutex() }
        $mutex.Dispose()
        Get-ChildItem -LiteralPath $out -File | Sort-Object Name | ForEach-Object {
            "$((Get-FileHash -LiteralPath $_.FullName).Hash)  $($_.Name)"
        } | Set-Content -LiteralPath (Join-Path $out 'archive.sha256') -Encoding UTF8
    }
}
Write-Host "FINAL_ACCEPTANCE_ISOLATED_OK scope=$Scope"
