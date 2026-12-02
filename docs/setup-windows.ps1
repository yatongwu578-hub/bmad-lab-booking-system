# Local Windows setup for this checkout. Prepare is only for a new disposable cluster.
[CmdletBinding()]
param(
    [ValidateSet('Prepare','Serve','Connect','Stop')][string]$Phase = 'Prepare',
    [string]$BasePython = (Join-Path $env:LOCALAPPDATA 'Programs/Python/Python313/python.exe'),
    [string]$PgBin = 'C:/Program Files/PostgreSQL/17/bin'
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$evidence = Join-Path $env:LOCALAPPDATA 'LabBooking/SetupLogs'
$private = Join-Path $env:LOCALAPPDATA 'LabBooking/LocalSetup'
$data = Join-Path $private 'pgdata'
$ready = Join-Path $private 'setup-ready'
$venv = Join-Path $repo '.venv/Scripts/python.exe'
$pg = Join-Path $PgBin 'psql.exe'
$ctl = Join-Path $PgBin 'pg_ctl.exe'
$psqlCommon = @('-X','-w','-h','127.0.0.1','-p','5433','-v','ON_ERROR_STOP=1')
$utf8 = [Text.UTF8Encoding]::new($false)
$OutputEncoding = $utf8
[Console]::OutputEncoding = $utf8
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PGCLIENTENCODING = 'UTF8'
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
$log = Join-Path $evidence ("{0}-{1}.txt" -f (Get-Date -Format yyyyMMdd-HHmmss-fff), $Phase)

function Note([string]$Line) {
    $Line | Tee-Object -FilePath $log -Append
}

function AfterNative([string]$Step,[int]$Code) {
    Note ("{0:o} {1} exit={2}" -f [DateTimeOffset]::Now,$Step,$Code)
    if ($Code -ne 0) { throw "Stopped at $Step (exit=$Code). See the stage log." }
}

function Native([string]$Step,[string]$Tool,[string[]]$Argv) {
    $null = Get-Command $Tool -CommandType Application -ErrorAction Stop
    $oldPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & $Tool @Argv | Tee-Object -FilePath $log -Append
        $code = $LASTEXITCODE
    } finally { $ErrorActionPreference = $oldPreference }
    AfterNative $Step $code
}

function Sql([string]$Step,[string]$Role,[string]$Database,[string]$Text,[switch]$Transaction,[switch]$PrivateInput) {
    $opts = $psqlCommon + @('-U',$Role,'-d',$Database,'-f','-')
    if ($Transaction) { $opts += '--single-transaction' }
    $oldPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        if ($PrivateInput) {
            # Bootstrap SQL contains locally generated secrets. Capture only its exit, never SQL or native diagnostics.
            $Text | & $pg @opts *> $null
        } else {
            $Text | & $pg @opts | Tee-Object -FilePath $log -Append
        }
        $code = $LASTEXITCODE
    } finally { $ErrorActionPreference = $oldPreference }
    AfterNative $Step $code
}

function New-Secret {
    $random = [Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $bytes = [byte[]]::new(24)
        $random.GetBytes($bytes)
        -join ($bytes | ForEach-Object {$_.ToString('x2')})
    } finally { $random.Dispose() }
}

function Get-Listeners([int[]]$Ports) {
    # Enumerate before filtering. A failed inspection must not be treated as an unused port.
    Get-NetTCPConnection -State Listen -ErrorAction Stop | Where-Object { $_.LocalPort -in $Ports }
}

function Assert-ManagedListener {
    $pidFile = Join-Path $data 'postmaster.pid'
    $lines = @(Get-Content -LiteralPath $pidFile -TotalCount 4)
    $postmaster = 0
    if ($lines.Count -lt 4 -or -not [int]::TryParse($lines[0], [ref]$postmaster) -or
        $postmaster -le 0 -or $lines[3] -ne '5433' -or
        [IO.Path]::GetFullPath($lines[1]) -ine [IO.Path]::GetFullPath($data)) {
        throw 'The managed PostgreSQL data directory, PID file, or port does not match.'
    }
    $listeners = @(Get-Listeners @(5433))
    if ($listeners.Count -ne 1 -or $listeners[0].LocalAddress -ne '127.0.0.1' -or
        $listeners[0].OwningProcess -ne $postmaster) {
        throw 'Port 5433 is not the loopback listener of the PostgreSQL cluster managed by this script.'
    }
    Note "managed PostgreSQL listener=127.0.0.1:5433 pid=$postmaster"
}

function Record-Checkout {
    $head = & git -C $repo rev-parse HEAD
    $code = $LASTEXITCODE
    AfterNative 'git checkout identity' $code
    $changes = & git -C $repo status --porcelain -- accounts audit equipment lab_booking reservations manage.py requirements.txt
    $code = $LASTEXITCODE
    AfterNative 'git clean checkout' $code
    if ($changes) { throw 'Application files differ from HEAD. Start from a clean checkout.' }
    Note "head=$head"
}

function IdentitySql([string]$Database,[string]$Role) {
@"
DO `$`$ BEGIN
  IF current_database() <> '$Database' OR current_user <> '$Role' OR session_user <> '$Role'
     OR host(inet_server_addr()) IS DISTINCT FROM '127.0.0.1'
     OR inet_server_port() IS DISTINCT FROM 5433 OR current_setting('server_version_num') <> '170012'
     OR current_setting('transaction_isolation') <> 'read committed'
  THEN RAISE EXCEPTION 'Unexpected database target, version, or isolation'; END IF;
END `$`$;
SELECT current_database() AS db, current_user AS role, session_user AS login, host(inet_server_addr()) AS host,
       inet_server_port() AS port, current_setting('server_version_num') AS server_version_num,
       current_setting('transaction_isolation') AS isolation;
"@
}

$migrationAudit = @'
DO $$ BEGIN
    IF (SELECT count(*) FROM public.django_migrations) <> 19
       OR (SELECT count(*) FROM pg_tables WHERE schemaname='public') <> 12 THEN
       RAISE EXCEPTION 'Unexpected migration or table count';
    END IF;
END $$;
SELECT app, name FROM public.django_migrations ORDER BY app, name;
'@

$aclAudit = @'
DO $acl$
DECLARE a name := 'lab_booking_app'; r record; c record; p text; allowed boolean;
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname IN ('lab_booking_app','lab_booking_migrator','lab_booking_test')
               AND (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls))
       OR EXISTS (SELECT 1 FROM pg_auth_members
                  WHERE member IN ('lab_booking_app'::regrole::oid,'lab_booking_migrator'::regrole::oid,'lab_booking_test'::regrole::oid))
       OR NOT has_database_privilege(a,'lab_booking','CONNECT')
       OR has_database_privilege(a,'lab_booking','CREATE,TEMP')
       OR has_database_privilege(a,'test_lab_booking','CONNECT')
       OR has_database_privilege('lab_booking_migrator','test_lab_booking','CONNECT')
       OR has_database_privilege('lab_booking_test','lab_booking','CONNECT')
       OR NOT has_database_privilege('lab_booking_test','test_lab_booking','CONNECT')
       OR NOT has_schema_privilege(a,'public','USAGE') OR has_schema_privilege(a,'public','CREATE')
    THEN RAISE EXCEPTION 'Role, cross-database isolation, or schema privileges differ'; END IF;
    FOR r IN SELECT cl.oid, cl.relname, cl.relkind, cl.relowner FROM pg_class AS cl
             JOIN pg_namespace AS n ON n.oid=cl.relnamespace
             WHERE n.nspname='public' AND cl.relkind IN ('r','S') LOOP
        IF r.relowner <> 'lab_booking_migrator'::regrole::oid THEN
            RAISE EXCEPTION 'Unexpected object owner: %', r.relname; END IF;
        IF r.relkind='S' THEN
            IF has_sequence_privilege(a,r.oid,'USAGE,SELECT,UPDATE') THEN
                RAISE EXCEPTION 'Unexpected sequence grants: %',r.relname; END IF;
            CONTINUE;
        END IF;
        FOREACH p IN ARRAY ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER','MAINTAIN'] LOOP
            allowed := (r.relname IN ('accounts_user','django_migrations') AND p='SELECT')
                        OR (r.relname='django_session' AND p IN ('SELECT','INSERT','UPDATE','DELETE'));
            IF has_table_privilege(a,r.oid,p) IS DISTINCT FROM allowed
               OR has_table_privilege(a,r.oid,p||' WITH GRANT OPTION') THEN
                RAISE EXCEPTION 'Unexpected table privilege: % %',r.relname,p; END IF;
        END LOOP;
        FOR c IN SELECT attnum, attname FROM pg_attribute WHERE attrelid=r.oid AND attnum>0 AND NOT attisdropped LOOP
            FOREACH p IN ARRAY ARRAY['SELECT','INSERT','UPDATE','REFERENCES'] LOOP
                allowed := CASE r.relname
                  WHEN 'accounts_user' THEN p='SELECT' OR (p='UPDATE' AND c.attname IN ('last_login','password'))
                  WHEN 'django_migrations' THEN p='SELECT'
                  WHEN 'django_session' THEN p IN ('SELECT','INSERT','UPDATE')
                  WHEN 'equipment_equipment' THEN
                       (p='SELECT' AND c.attname IN ('id','number','name','category','location','description','status'))
                    OR (p='INSERT' AND c.attname IN ('number','name','category','location','description','status'))
                    OR (p='UPDATE' AND c.attname IN ('name','category','location','description','status'))
                  WHEN 'reservations_reservation' THEN
                       (p='SELECT' AND c.attname IN ('id','applicant_id','equipment_id','start_at','end_at','status','applied_at'))
                    OR (p='INSERT' AND c.attname IN ('applicant_id','equipment_id','start_at','end_at','status','applied_at'))
                    OR (p='UPDATE' AND c.attname='status')
                  WHEN 'audit_operationhistory' THEN
                       (p='INSERT' AND c.attname IN ('object_type','reservation_id','equipment_id','action','before_status','after_status','actor_type','actor_id','reason','decision_at','recorded_at'))
                    OR (p='SELECT' AND c.attname IN ('id','reservation_id','equipment_id','action','before_status','after_status','actor_type','actor_id','reason','decision_at','recorded_at'))
                  ELSE false END;
                IF has_column_privilege(a,r.oid,c.attnum,p) IS DISTINCT FROM allowed
                   OR has_column_privilege(a,r.oid,c.attnum,p||' WITH GRANT OPTION') THEN
                    RAISE EXCEPTION 'Unexpected column privilege: %.% %',r.relname,c.attname,p; END IF;
            END LOOP;
        END LOOP;
    END LOOP;
END
$acl$;
SELECT 'LOCAL_ACL_EXACT' AS receipt;
'@

if ($Phase -eq 'Connect') {
    Record-Checkout
    $curl = (Get-Command curl.exe -CommandType Application).Source
    $status = & $curl --noproxy '*' --silent --show-error --max-time 10 --output NUL --write-out '%{http_code}' 'http://127.0.0.1:8000/login/'
    $code = $LASTEXITCODE
    AfterNative 'loopback login readiness' $code
    Note "GET /login/ HTTP=$status"
    if ($status -cne '200') { throw 'Login readiness did not return HTTP 200.' }
    Note "Open http://127.0.0.1:8000/login/. Manual login and screenshots are separate evidence."
    return
}

if ($Phase -eq 'Stop') {
    if (-not (Test-Path -LiteralPath (Join-Path $data 'PG_VERSION'))) { throw 'Managed local cluster is missing.' }
    if (@(Get-Listeners @(8000)).Count -ne 0) {
        throw 'Stop the Django server first. No listener was terminated.'
    }
    Assert-ManagedListener
    Native 'stop managed local cluster' $ctl @('stop','-D',$data,'-m','fast','-w','-t','30')
    return
}

$conflicts = @('PGHOST','PGHOSTADDR','PGPORT','PGDATABASE','PGUSER','PGPASSWORD','PGSERVICE','PGSERVICEFILE','PGOPTIONS') |
    Where-Object {Test-Path "Env:$_"}
if ($conflicts) { throw "Remove conflicting settings in this PowerShell: $($conflicts -join ', ')" }
$env:PGPASSFILE = Join-Path $private 'pgpass.conf'
$env:DJANGO_SETTINGS_MODULE = 'lab_booking.settings'
$env:LAB_BOOKING_SECRET_KEY = New-Secret

if ($Phase -eq 'Serve') {
    Record-Checkout
    if (@(Get-Listeners @(8000)).Count -ne 0) {
        throw 'Port 8000 is already occupied. No listener was stopped.'
    }
    if (-not (Test-Path -LiteralPath $ready -PathType Leaf) -or
        -not (Test-Path -LiteralPath (Join-Path $data 'PG_VERSION') -PathType Leaf) -or
        -not (Test-Path -LiteralPath $env:PGPASSFILE -PathType Leaf) -or
        -not (Test-Path -LiteralPath $venv -PathType Leaf)) {
        throw 'Managed setup is missing or incomplete. See the preparation log or follow the existing-environment instructions.'
    }
    & $ctl status -D $data
    $code = $LASTEXITCODE
    Note "managed PostgreSQL status exit=$code"
    if ($code -eq 3) {
        if (@(Get-Listeners @(5433)).Count -ne 0) {
            throw 'Port 5433 is occupied by another instance. No listener was stopped.'
        }
        Native 'start managed local cluster' $ctl @('start','-D',$data,'-l',(Join-Path $private 'postgres-start.log'),'-w','-t','30')
    } elseif ($code -ne 0) { throw 'Could not identify the managed local PostgreSQL cluster.' }
    Assert-ManagedListener
    $env:LAB_BOOKING_DB_MODE = 'runtime'
    Sql 'runtime identity before startup' 'lab_booking_app' 'lab_booking' (IdentitySql 'lab_booking' 'lab_booking_app')
    Sql 'runtime migration inventory before startup' 'lab_booking_app' 'lab_booking' $migrationAudit
    Sql 'runtime effective ACL before startup' 'lab_booking_app' 'lab_booking' $aclAudit
    Push-Location -LiteralPath $repo
    try {
        Note 'Starting foreground Django on 127.0.0.1:8000. Leave this window open. Run Connect in another window.'
        Native 'Django foreground process shutdown' $venv @('-B','-u','manage.py','runserver','127.0.0.1:8000','--noreload')
    } finally { Pop-Location }
    return
}

if ((Test-Path -LiteralPath (Join-Path $repo '.venv')) -or (Test-Path -LiteralPath $private)) {
    throw 'Prepare requires a new venv and private cluster directory. No existing files will be overwritten.'
}
if (@(Get-Listeners @(5433,8000)).Count -ne 0) {
    throw 'Port 5433 or 8000 is occupied. Do not repurpose or stop another instance.'
}
$os = Get-CimInstance Win32_OperatingSystem
Note "os=$($os.Caption) version=$($os.Version) architecture=$($os.OSArchitecture)"
Native 'git version' 'git.exe' @('--version')
Native 'Python version and bitness' $BasePython @('-c','import struct, sys; assert sys.version_info[:3] == (3, 13, 17) and struct.calcsize(chr(80)) == 8; print(sys.version.split()[0], struct.calcsize(chr(80)) * 8)')
$pgVersion = & $pg --version
$code = $LASTEXITCODE
AfterNative 'psql version' $code
if ($pgVersion -notmatch '^psql \(PostgreSQL\) 17\.12\s*$') { throw "Expected psql 17.12. Actual: $pgVersion" }
Note $pgVersion
Native 'PostgreSQL binary version' (Join-Path $PgBin 'postgres.exe') @('--version')
Record-Checkout
Push-Location -LiteralPath $repo
try {
    Native 'create fresh venv' $BasePython @('-m','venv','.venv')
    Native 'install locked dependencies' $venv @('-m','pip','install','--only-binary=:all:','-r','requirements.txt')
    Native 'pip check' $venv @('-m','pip','check')
    Native 'pinned versions actually installed' $venv @('-m','pip','freeze')

    New-Item -ItemType Directory -Path $private | Out-Null
    $sid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    & icacls.exe $private '/inheritance:r' '/grant:r' "*${sid}:(OI)(CI)F" '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' *> $null
    $code = $LASTEXITCODE
    AfterNative 'protect local credential and cluster directory' $code
    $bootstrapSecret = New-Secret
    $migratorSecret = New-Secret
    $appSecret = New-Secret
    $testSecret = New-Secret
    $pw = Join-Path $private 'initdb.tmp'
    $bootstrap = Join-Path $private 'bootstrap.pgpass'
    try {
        [IO.File]::WriteAllText($pw, $bootstrapSecret + [Environment]::NewLine, $utf8)
        try {
            Native 'initdb new SCRAM cluster' (Join-Path $PgBin 'initdb.exe') @('-D',$data,'--username=postgres','--encoding=UTF8','--locale=C','--auth=scram-sha-256',"--pwfile=$pw")
        } finally {
            if (Test-Path -LiteralPath $pw) { Remove-Item -LiteralPath $pw -Force }
        }
        $localConfig = @'

# This project cluster is local and disposable.
listen_addresses = '127.0.0.1'
port = 5433
timezone = 'UTC'
password_encryption = 'scram-sha-256'
'@
        [IO.File]::AppendAllText((Join-Path $data 'postgresql.conf'),$localConfig + [Environment]::NewLine,$utf8)
        Native 'start dedicated PostgreSQL' $ctl @('start','-D',$data,'-l',(Join-Path $private 'postgres-start.log'),'-w','-t','30')
        Native 'readiness on designated port' (Join-Path $PgBin 'pg_isready.exe') @('-h','127.0.0.1','-p','5433','-t','5')
        Assert-ManagedListener
        [IO.File]::WriteAllLines($bootstrap,@("127.0.0.1:5433:postgres:postgres:$bootstrapSecret"),$utf8)
        # Keep an encrypted machine/user-bound recovery copy outside the clone. Never add it to evidence.
        ConvertTo-SecureString $bootstrapSecret -AsPlainText -Force | ConvertFrom-SecureString |
            Set-Content -Path (Join-Path $private 'postgres-bootstrap.dpapi') -Encoding ASCII
        $env:PGPASSFILE = $bootstrap
        $clusterName = (& $pg @psqlCommon -U postgres -d postgres -At -c 'SHOW data_directory')
        $code = $LASTEXITCODE
        AfterNative 'bootstrap actual cluster location' $code
        if ([IO.Path]::GetFullPath($clusterName) -ine [IO.Path]::GetFullPath($data)) { throw 'Unrelated PostgreSQL instance.' }
        Sql 'bootstrap actual PostgreSQL identity' 'postgres' 'postgres' (IdentitySql 'postgres' 'postgres')
        $bootstrapSql = @"
CREATE ROLE lab_booking_migrator LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD '$migratorSecret';
CREATE ROLE lab_booking_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD '$appSecret';
CREATE ROLE lab_booking_test LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD '$testSecret';
CREATE DATABASE lab_booking OWNER lab_booking_migrator TEMPLATE template0 ENCODING 'UTF8';
CREATE DATABASE test_lab_booking OWNER lab_booking_test TEMPLATE template0 ENCODING 'UTF8';
REVOKE ALL ON DATABASE lab_booking, test_lab_booking, postgres, template1 FROM PUBLIC;
GRANT CONNECT ON DATABASE lab_booking TO lab_booking_app;
"@
        Sql 'create isolated roles and databases' 'postgres' 'postgres' $bootstrapSql -PrivateInput
        [IO.File]::WriteAllLines((Join-Path $private 'pgpass.conf'),@(
            "127.0.0.1:5433:lab_booking:lab_booking_migrator:$migratorSecret",
            "127.0.0.1:5433:lab_booking:lab_booking_app:$appSecret",
            "127.0.0.1:5433:test_lab_booking:lab_booking_test:$testSecret"
        ),$utf8)
    } finally {
        if (Test-Path -LiteralPath $bootstrap) { Remove-Item -LiteralPath $bootstrap -Force }
        $env:PGPASSFILE = Join-Path $private 'pgpass.conf'
        $bootstrapSecret = $migratorSecret = $appSecret = $testSecret = $bootstrapSql = $null
    }

    foreach ($spec in @(
        @{mode='migration'; db='lab_booking'; role='lab_booking_migrator'},
        @{mode='test'; db='test_lab_booking'; role='lab_booking_test'}
    )) {
        Assert-ManagedListener
        $sql = (IdentitySql $spec.db $spec.role) + "`nREVOKE ALL ON SCHEMA public FROM PUBLIC;"
        Sql "$($spec.mode) identity and dedicated schema" $spec.role $spec.db $sql -Transaction
        $env:LAB_BOOKING_DB_MODE = $spec.mode
        Native "$($spec.mode) Django check" $venv @('-B','manage.py','check')
        Native "$($spec.mode) migration drift" $venv @('-B','manage.py','makemigrations','--check','--dry-run')
        Native "$($spec.mode) migration plan" $venv @('-B','manage.py','migrate','--plan')
        $answer = Read-Host "Verify this new database, role and migration plan. Type $($spec.db) to migrate it"
        if ($answer -cne $spec.db) { throw 'Migration not executed.' }
        Native "$($spec.mode) apply migrations" $venv @('-B','manage.py','migrate','--noinput')
        Native "$($spec.mode) empty post-migration plan" $venv @('-B','manage.py','migrate','--plan')
        Sql "$($spec.mode) actual migration inventory" $spec.role $spec.db $migrationAudit
    }

    $grant = @'
GRANT USAGE ON SCHEMA public TO lab_booking_app;
GRANT SELECT ON TABLE public.accounts_user, public.django_migrations TO lab_booking_app;
GRANT UPDATE (last_login,password) ON TABLE public.accounts_user TO lab_booking_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public.django_session TO lab_booking_app;
GRANT SELECT (id,number,name,category,location,description,status),
      INSERT (number,name,category,location,description,status),
      UPDATE (name,category,location,description,status)
ON TABLE public.equipment_equipment TO lab_booking_app;
GRANT SELECT (id,applicant_id,equipment_id,start_at,end_at,status,applied_at),
      INSERT (applicant_id,equipment_id,start_at,end_at,status,applied_at), UPDATE (status)
ON TABLE public.reservations_reservation TO lab_booking_app;
GRANT SELECT (id,reservation_id,equipment_id,action,before_status,after_status,actor_type,actor_id,reason,decision_at,recorded_at),
      INSERT (object_type,reservation_id,equipment_id,action,before_status,after_status,actor_type,actor_id,reason,decision_at,recorded_at)
ON TABLE public.audit_operationhistory TO lab_booking_app;
'@
    Assert-ManagedListener
    Sql 'grant exact runtime ACL on fresh demo database' 'lab_booking_migrator' 'lab_booking' ((IdentitySql 'lab_booking' 'lab_booking_migrator') + "`n" + $grant + "`n" + $aclAudit) -Transaction
    Sql 'effective independent application-role ACL' 'lab_booking_app' 'lab_booking' ((IdentitySql 'lab_booking' 'lab_booking_app') + "`n" + $aclAudit)
    $manifest = Join-Path $private 'accounts.json'
    $fixture = @(
        @{username='demo-student';role='student';password=(New-Secret)},
        @{username='demo-student-b';role='student';password=(New-Secret)},
        @{username='demo-teacher';role='teacher';password=(New-Secret)},
        @{username='demo-admin';role='admin';password=(New-Secret)}
    )
    [IO.File]::WriteAllText($manifest,($fixture | ConvertTo-Json),$utf8)
    $fixture = $null
    $env:LAB_BOOKING_DB_MODE = 'migration'
    Assert-ManagedListener
    Native 'seed only local demonstration accounts' $venv @('-B','manage.py','seed_accounts','--manifest',$manifest)
    Sql 'verify synthetic account roles without passwords' 'lab_booking_app' 'lab_booking' @'
DO $$ BEGIN
    IF (SELECT count(*) FROM public.accounts_user WHERE is_active AND NOT is_staff AND NOT is_superuser) <> 4
       OR (SELECT count(*) FROM public.accounts_user) <> 4
       OR (SELECT count(*) FROM public.accounts_user WHERE role='student') <> 2
       OR (SELECT count(*) FROM public.accounts_user WHERE role='teacher') <> 1
       OR (SELECT count(*) FROM public.accounts_user WHERE role='admin') <> 1
    THEN RAISE EXCEPTION 'Unexpected demonstration accounts'; END IF;
END $$;
SELECT role, count(*) FROM public.accounts_user GROUP BY role ORDER BY role;
'@
    Sql 'independent test database stays empty' 'lab_booking_test' 'test_lab_booking' @'
DO $$ BEGIN
    IF EXISTS (SELECT 1 FROM public.accounts_user) OR EXISTS (SELECT 1 FROM public.django_session)
    THEN RAISE EXCEPTION 'Test database cannot contain demonstration accounts or sessions'; END IF;
END $$;
SELECT 'TEST_EMPTY_READY' AS receipt;
'@
    [IO.File]::WriteAllText($ready, ("setup complete {0:o}" -f [DateTimeOffset]::Now), $utf8)
    Note 'Preparation completed. Login not yet verified. Next: run this script with -Phase Serve.'
} finally {
    Pop-Location
    Remove-Item Env:LAB_BOOKING_SECRET_KEY -ErrorAction SilentlyContinue
}
