[CmdletBinding()]
param([ValidateSet('Initial','Supplement','LockRead')][string]$Scope = 'Initial')

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
. (Join-Path $PSScriptRoot 'story-2-5-review-support/w01-log-contract.ps1')
Set-W01WireEncoding
$mutex = [Threading.Mutex]::new($false, 'Local\LabBookingUiIsolated5433')
$locked = $false
$original = @{}
try {
    try { $locked = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $locked = $true }
    if (-not $locked) { throw 'An isolated acceptance batch already holds the lock.' }
    foreach ($name in @('DJANGO_SETTINGS_MODULE','LAB_BOOKING_DB_MODE','PGPASSFILE','LAB_BOOKING_SECRET_KEY',
                         'PYTHONUTF8','PYTHONIOENCODING')) {
        $original[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
    }
    $env:DJANGO_SETTINGS_MODULE = 'lab_booking.settings'
    $env:LAB_BOOKING_DB_MODE = 'test'
    if (-not $env:PGPASSFILE) { $env:PGPASSFILE = Join-Path $env:LOCALAPPDATA 'LabBooking/PostgreSQL17/pgpass.conf' }
    $env:LAB_BOOKING_SECRET_KEY = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $directory = 'nfr002-closeout-run-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '-' + [guid]::NewGuid().ToString('N')
    $out = (New-Item -ItemType Directory -Path (Join-Path $PSScriptRoot $directory)).FullName
    Write-Host "NFR-002 evidence: $out"
    $python = Join-Path $root '.venv/Scripts/python.exe'
    $probe = Join-Path $PSScriptRoot 'verify-nfr002-closeout.py'
    $argsForProbe = @('-B',$probe,(Join-Path $out 'cases.jsonl'),$Scope)
    [ordered]@{cwd=$root; executable=$python; argv=$argsForProbe; started=(Get-Date -Format o);
        launcher_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash} |
        ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $out 'probe.command.json')
    $stdout = Join-Path $out 'probe.stdout.txt'
    $stderr = Join-Path $out 'probe.stderr.txt'
    $process = Start-W01Redirected $python $root $argsForProbe $stdout $stderr
    Write-W01NativeReceipt (Join-Path $out 'probe.receipt.json') $stdout $stderr $process.ExitCode 'Utf8' 'Utf8_or_raw_native'
    Get-ChildItem -LiteralPath $out -File | Sort-Object Name | ForEach-Object {
        "$((Get-FileHash -LiteralPath $_.FullName).Hash)  $($_.Name)"
    } | Set-Content -Encoding UTF8 (Join-Path $out 'archive.sha256')
    if ($process.ExitCode -eq 0) { Get-Content -Encoding UTF8 $stdout }
    exit $process.ExitCode
} finally {
    foreach ($name in $original.Keys) { [Environment]::SetEnvironmentVariable($name, $original[$name], 'Process') }
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
