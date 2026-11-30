param([switch]$PrepareOnly,[string]$ResumeAdminFrom)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$root='F:\softwork\outputs'
$verifiedRunner=Join-Path $root 'experiment-a-preparation-10c193e\integration-prep-20261128\run-formal-detail-26-27.ps1'
$w=Join-Path $PSScriptRoot 'story-2-5-review-support'
$independent=Join-Path $PSScriptRoot 'story-3-1-run-20261130-170421-398-139772ea01dd433dbd36c6d2a958d00e'
$pass='C:\Users\15860\AppData\Local\LabBooking\PostgreSQL17\pgpass.conf'
$accounts='C:\Users\15860\AppData\Local\LabBooking\Protected\accounts.json'
$chrome='C:\Program Files\Google\Chrome\Application\chrome.exe'
$psql='C:\Program Files\PostgreSQL\17\bin\psql.exe'
$python=Join-Path $repo '.venv\Scripts\python.exe'
$node=(Get-Command node.exe -CommandType Application).Source
$port=8007
. (Join-Path $w 'w01-log-contract.ps1')
Set-W01WireEncoding
$utf8=[Text.UTF8Encoding]::new($false)
if ((Get-FileHash -LiteralPath $verifiedRunner).Hash -cne '4AEF188527D66702BBAB0DABAC653EE36A20556ECB9F29F290F504CBD967138D') {
    throw 'Verified W01 adapter host differs from the accepted source.'
}
$tokens=$null; $errors=$null
$ast=[Management.Automation.Language.Parser]::ParseFile($verifiedRunner,[ref]$tokens,[ref]$errors)
if ($errors.Count) { throw 'Verified runner could not be parsed.' }
foreach($name in @('Need','ReadJson','Sha','Start-Log','Record','Native','Check-GuardReady','Launch-Chrome')){
    $defs=@($ast.EndBlock.Statements | Where-Object {$_ -is [Management.Automation.Language.FunctionDefinitionAst] -and $_.Name -ceq $name})
    if($defs.Count -ne 1){throw "Missing verified function $name"}
    . ([scriptblock]::Create($defs[0].Extent.Text))
}

function Swap31([string]$text,[string]$from,[string]$to){
    Need ([regex]::Matches($text,[regex]::Escape($from)).Count -eq 1) "W01 adapter anchor changed: $from"
    $text.Replace($from,$to)
}
function Sources31 {
    $manifest=Join-Path $independent 'source-before.sha256'
    Need ((Sha (Join-Path $independent 'archive.sha256')) -ceq '8E013FE0634E84786B92285A7A47A07909277F662CE0C9D3487D88C875F611BA' -and
        (Sha $manifest) -ceq '66852E3BB0DCFC9C51498E18A0CA8CB438B2DD67FA14AE0346EBF141BBC1B730' -and
        (Sha (Join-Path $independent 'source-after.sha256')) -ceq (Sha $manifest)) 'Independent archive inputs do not match.'
    $entries=@(Read-W01Lines $manifest)
    Need ($entries.Count -eq 24) 'Incomplete independent source list.'
    foreach($line in $entries){
        Need ($line -cmatch '^([0-9A-F]{64})  (.+)$') 'Invalid independent input manifest.'
        $hash,$rel=$Matches[1],$Matches[2]
        if($rel -ceq '_bmad-output/implementation-artifacts/spec-3-1-equipment-status.md'){continue}
        Need ((Sha (Join-Path $repo $rel)) -ceq $hash) "Verified input drift: $rel"
    }
}
function Compact($value){ConvertTo-Json -InputObject $value -Depth 20 -Compress}
function Rows31($rows,[string]$label){
    if($rows -isnot [array]){
        $keys=@($rows.PSObject.Properties.Name | Sort-Object)
        Need (($keys -join ',') -ceq 'Count,value' -and $rows.value -is [array] -and
            $rows.Count -eq $rows.value.Count) "Invalid archived array: $label"
        $rows=$rows.value
    }
    $plain=[object[]]::new($rows.Count)
    [Array]::Copy($rows,$plain,$rows.Count)
    ,$plain
}
function CompareMigrationLedger31($actual,$expected){
    # PS 5.1 can serialize a top-level ConvertFrom-Json array as {value,Count}.
    # Compare the ordered text fields themselves, not their PSObject envelope.
    Need ($actual -is [array] -and $expected -is [array] -and
        $actual.Count -eq 19 -and $expected.Count -eq 19) 'Formal migration ledger must contain exactly 19 rows.'
    for($j=0;$j -lt 19;$j++){
        $a=$actual[$j]; $b=$expected[$j]
        Need ($a -is [array] -and $b -is [array] -and $a.Count -eq 2 -and $b.Count -eq 2 -and
            $a[0] -is [string] -and $a[1] -is [string] -and $b[0] -is [string] -and $b[1] -is [string]) "Invalid migration row shape at index $j."
        Need ($a[0] -ceq $b[0] -and $a[1] -ceq $b[1]) "Formal migration row $($j+1) differs: actual '$($a[0]).$($a[1])'; expected '$($b[0]).$($b[1])'."
    }
}
function CheckStructure31($catalog,$expectedTables){
    $names=@($catalog.tables)
    Need ($names.Count -eq $expectedTables.Count) 'Formal public table count differs.'
    for($j=0;$j -lt $names.Count;$j++){
        Need ($names[$j] -ceq $expectedTables[$j][0]) "Formal public table at row $($j+1) differs: '$($names[$j])'."
    }
    $status=@($catalog.columns | Where-Object {$_.table -ceq 'equipment_equipment' -and $_.name -ceq 'status'})
    $equipmentFk=@($catalog.columns | Where-Object {$_.table -ceq 'audit_operationhistory' -and $_.name -ceq 'equipment_id'})
    $statusCheck=@($catalog.constraints | Where-Object {$_.table -ceq 'equipment_equipment' -and $_.name -ceq 'equipment_status_valid' -and $_.type -ceq 'c' -and $_.valid})
    $objectCheck=@($catalog.constraints | Where-Object {$_.table -ceq 'audit_operationhistory' -and $_.name -ceq 'history_exactly_one_matching_object' -and $_.type -ceq 'c' -and $_.valid})
    Need ($status.Count -eq 1 -and $status[0].type -ceq 'character varying(16)' -and $status[0].required -and
        $equipmentFk.Count -eq 1 -and $equipmentFk[0].type -ceq 'bigint' -and !$equipmentFk[0].required -and
        $statusCheck.Count -eq 1 -and $objectCheck.Count -eq 1 -and $catalog.equipment_fk -eq $true) 'Formal equipment or history schema differs.'
}
function ReadAccess([string]$label,[switch]$Ready){
    $flag=if($Ready){'true'}else{'false'}
    Native $label $psql @('-X','-w','-q','-A','-t','-h','127.0.0.1','-p','5433','-U','lab_booking_app','-d','lab_booking',
        '-v','ON_ERROR_STOP=1','-v','w01_capture=true','-v',("story31_select="+$flag),'-f',$inspectSql) 'complete|STORY25_W01_SQL_READONLY_OK'
    $data=[ordered]@{}
    foreach($line in Read-W01Lines (Join-Path $run "$label.stdout.txt")){
        Need ($line -cmatch '^([a-z_]+)\|(.+)$') 'Unexpected W01 readback line.'
        $tag,$value=$Matches[1],$Matches[2]
        Need (!$data.Contains($tag)) "Duplicate readback key $tag"
        $data[$tag]=if($tag -cin @('complete','snapshot_complete')){$value}else{ConvertFrom-Json -InputObject $value}
        if($tag -cin @('migration_ledger','history_columns','history_explicit')){$data[$tag]=Rows31 $data[$tag] $tag}
    }
    $i=$data.identity; $h=$data.history_table; $e=$data.equipment_acl
    Need ($i.database -ceq 'lab_booking' -and $i.login -ceq 'lab_booking_app' -and $i.role -ceq $i.login -and
        $i.host -ceq '127.0.0.1' -and $i.port -eq 5433 -and $i.version -ceq '170012' -and
        $i.isolation -ceq 'repeatable read' -and $i.read_only -ceq 'on') 'Unexpected runtime-role readback target.'
    Need ($h.owner -ceq 'lab_booking_migrator' -and !$h.caller_owns -and
        !($h.select -or $h.select_grantable -or $h.insert -or $h.update -or $h.delete -or $h.truncate -or $h.references -or $h.trigger -or $h.maintain) -and
        $e.owner -ceq $h.owner -and !$e.role_owns -and !$e.table_effective -and
        @($data.existing_rights.PSObject.Properties | Where-Object {-not $_.Value}).Count -eq 0 -and
        $data.snapshot_complete -ceq 'STORY25_W01_SNAPSHOT_OK') 'Baseline table ACL, runtime projections or business snapshot differ.'
    $historyBase=@('id','reservation_id','action','actor_type','reason','actor_id','before_status','after_status','decision_at','recorded_at')
    $editBase=@('name','category','location','description')
    $hc=@($data.history_columns); $ec=@($e.columns)
    Need ($hc.Count -eq 12 -and $ec.Count -eq 7) 'Unexpected schema column count.'
    foreach($x in $hc){
        Need ($x.column -cin ($historyBase+@('equipment_id','object_type')) -and !$x.select_grantable -and !$x.insert_grantable -and
            !$x.update -and !$x.references -and $x.insert -eq ($x.column -cne 'id') -and
            ($x.column -ceq 'equipment_id' -or $x.select -eq ($x.column -cin $historyBase))) 'Unexpected effective history column ACL.'
    }
    foreach($x in $ec){
        Need ($x.column -cin ($editBase+@('id','number','status')) -and $x.select -and !$x.references -and !$x.grantable -and
            $x.insert -eq ($x.column -cne 'id') -and ($x.column -ceq 'status' -or $x.update -eq ($x.column -cin $editBase))) 'Unexpected effective equipment column ACL.'
    }
    $missing=@(
        if(!($ec | Where-Object {$_.column -ceq 'status' -and $_.update})){'equipment-update'}
        if(!($hc | Where-Object {$_.column -ceq 'equipment_id' -and $_.select})){'history-select'}
    )
    $baseline=(ReadJson (Join-Path $independent 'baseline-before.json')).schema
    CompareMigrationLedger31 $data.migration_ledger $baseline[1]
    CheckStructure31 $data.table_structure $baseline[0]
    if($Ready){Need (!$missing.Count -and $data.device_samples -and $data.history_equipment_digest) 'Required after-grant readback is incomplete.'}
    $data.missing=$missing
    $data.acl_result=if($missing.Count){'MISSING_COLUMNS'}else{'EXACT_COLUMNS_PRESENT'}
    $data.desired_port=$port
    $data.port_in_use_at_inspection=$false
    if($Ready){$data.samples | Add-Member NoteProperty story31_devices $data.device_samples}
    $data | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $run "$label.json") -Encoding UTF8
    [pscustomobject]$data
}
function ExplicitKeys($rows){foreach($r in $rows){"$($r.column)|$($r.grantee)|$($r.grantor)|$($r.privilege)|$($r.grantable)"}}
function CompareAccess($first,$last,[string[]]$added){
    foreach($category in @('reservations','equipment','history_projected','account_security')){
        Need ((Compact $first.business_snapshot.$category) -ceq (Compact $last.business_snapshot.$category)) "Business snapshot drift: $category"
    }
    CompareMigrationLedger31 $last.migration_ledger $first.migration_ledger
    foreach($category in @('identity','history_table','existing_rights','table_structure')){
        Need ((Compact $first.$category) -ceq (Compact $last.$category)) "Readback drift: $category"
    }
    Need ($first.equipment_acl.table_acl -ceq $last.equipment_acl.table_acl -and !$last.missing.Count) 'Table ACL changed or column permissions are missing.'
    foreach($table in @('equipment-update','history-select')){
        if($table -ceq 'equipment-update'){
            $before=@(ExplicitKeys $first.equipment_acl.explicit); $after=@(ExplicitKeys $last.equipment_acl.explicit)
            $prefix="status|$($first.identity.role_oid)|"; $suffix='\|UPDATE\|False$'
        }else{
            $before=@(ExplicitKeys $first.history_explicit); $after=@(ExplicitKeys $last.history_explicit)
            $prefix="equipment_id|$($first.identity.role_oid)|"; $suffix='\|SELECT\|False$'
        }
        $extra=@($after | Where-Object {$_ -cnotin $before})
        $removed=@($before | Where-Object {$_ -cnotin $after})
        $wanted=[int]($table -cin $added)
        Need (!$removed.Count -and $extra.Count -eq $wanted -and
            !@($extra | Where-Object {!$_.StartsWith($prefix,[StringComparison]::Ordinal) -or $_ -cnotmatch $suffix}).Count) "Unexpected explicit ACL delta: $table"
    }
    if($first.history_equipment_digest){
        Need ((Compact $first.history_equipment_digest) -ceq (Compact $last.history_equipment_digest)) 'Equipment association digest drift.'
    }
}
function Key31($x){"$($x.method)|$($x.path)|$($x.query_sha256)|$($x.status)"}
function ReadEvents31([string]$file){Read-W01Lines $file | ForEach-Object {ConvertFrom-Json -InputObject $_}}
function VerifyRoutes31($events,$documents,$deviceIds){
    $serverDocs=@($events | Where-Object event -CEQ 'document')
    Need ($events[-1].event -ceq 'stop' -and $documents.Count -gt 0 -and
        (($serverDocs | ForEach-Object {Key31 $_} | Sort-Object)-join '|') -ceq
        (($documents | ForEach-Object {Key31 $_} | Sort-Object)-join '|')) 'Chrome and guard routes differ.'
    $paths=@('/login/','/logout/','/identity/')
    foreach($id in $deviceIds){$paths+=@("/equipment/$id/","/equipment/$id/status/","/equipment/$id/history/")}
    foreach($r in $serverDocs){
        Need (!$r.guard_blocked.Count -and $r.path -cin $paths -and
            ($r.method -cne 'POST' -or $r.path -cin @('/login/','/logout/')) -and
            'business-lock' -cnotin $r.business_sql_categories) 'Unexpected request, business POST or SQL.'
    }
}
function RetainedAdmin31([string]$path){
    $prior=(Resolve-Path -LiteralPath $path).Path
    Need ((Split-Path -Parent $prior) -ieq $root -and (Split-Path -Leaf $prior) -cmatch '^story-3-1-formal-[0-9-]+-[0-9a-f]{8}$') 'Unexpected prior formal path.'
    $manifest=Join-Path $prior 'SHA256SUMS'
    $archive=@(Read-W01Lines $manifest)
    foreach($line in $archive){
        Need ($line -cmatch '^([0-9A-F]{64})  ([a-z0-9.-]+)$') 'Invalid prior formal manifest row.'
        $hash,$leaf=$Matches[1],$Matches[2]
        Need ((Sha (Join-Path $prior $leaf)) -ceq $hash) "Prior formal artifact changed: $leaf"
    }
    foreach($phase in @('grant','before-acl-readonly','before-browser-readonly','after-browser-readonly','accounts-readonly','server','cdp-anonymous','cdp-student','cdp-teacher','cdp-admin')){
        $native=ReadJson (Join-Path $prior "$phase.native.json")
        $code=if($phase -ceq 'cdp-admin'){1}else{0}
        Need ($native.exit -eq $code -and $native.stdout_sha256 -ceq (Sha (Join-Path $prior "$phase.stdout.txt")) -and
            $native.stderr_sha256 -ceq (Sha (Join-Path $prior "$phase.stderr.txt"))) "Prior native receipt differs: $phase"
    }
    Assert-W01Marker @(Read-W01Lines (Join-Path $prior 'grant.stdout.txt')) 0 'STORY31_FORMAL_GRANT_COMMITTED'
    $priorInitial=ReadJson (Join-Path $prior 'before-acl-readonly.json')
    $priorBefore=ReadJson (Join-Path $prior 'before-browser-readonly.json')
    $priorAfter=ReadJson (Join-Path $prior 'after-browser-readonly.json')
    foreach($readback in @($priorInitial,$priorBefore,$priorAfter)){
        foreach($key in @('migration_ledger','history_columns','history_explicit')){$readback.$key=Rows31 $readback.$key $key}
    }
    Need (($priorInitial.missing -join ',') -ceq 'equipment-update,history-select' -and !$priorBefore.missing.Count -and !$priorAfter.missing.Count) 'Prior grant was not exactly the approved two columns.'
    CompareAccess $priorInitial $priorBefore $priorInitial.missing
    CompareAccess $priorBefore $priorAfter @()
    $priorIds=@($priorBefore.device_samples.populated,$priorBefore.device_samples.empty | Where-Object {$_})
    $passed=@(foreach($r in @('anonymous','student','teacher')){
        Assert-W01Marker @(Read-W01Lines (Join-Path $prior "cdp-$r.stdout.txt")) 0 'STORY25_CHROME_CAPTURE_OK'
        $group=@(ReadEvents31 (Join-Path $prior "$r.chrome.jsonl"))
        Need ($group[-1].event -ceq 'capture-stop' -and !$group[-1].body_errors -and !$group[-1].aborted -and !$group[-1].pending) "Prior $r capture is incomplete."
        $group | Where-Object event -CEQ 'document'
    })
    $partial=@(ReadEvents31 (Join-Path $prior 'admin.chrome.jsonl'))
    Need ($partial[-1].event -ceq 'capture-error' -and
        @(Read-W01Lines (Join-Path $prior 'cdp-admin.stderr.txt')) -ccontains 'STORY25_W01_BROWSER_FAILED: CDP receipt timed out for Page.navigate.') 'Prior admin timeout is not the expected recovery case.'
    VerifyRoutes31 @(ReadEvents31 (Join-Path $prior 'server.jsonl')) ($passed+@($partial | Where-Object event -CEQ 'document')) $priorIds
    [pscustomobject]@{path=$prior; manifest_sha256=(Sha $manifest); prior_after=$priorAfter; ids=$priorIds;
        archived_count=$archive.Count; retained_docs=$passed.Count; committed_columns=@($priorInitial.missing)}
}

$baseOut=if($PrepareOnly){[IO.Path]::GetTempPath()}else{$root}
$run=Join-Path $baseOut ('story-3-1-formal-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff')+'-'+[Guid]::NewGuid().ToString('N').Substring(0,8))
[void](New-Item -ItemType Directory -Path $run)
Write-Host "Story 3.1 formal evidence: $run"
$guardBase=Join-Path $w 'serve-story-2-5-w01-smoke.py'
$guard=Join-Path $run 'guard.generated.py'
$generated=Join-Path $run 'capture.generated.mjs'
$inspectSql=Join-Path $run 'inspect.generated.sql'
$planPath=Join-Path $run 'approved-scope.json'
$events=Join-Path $run 'server.jsonl'
$stop=Join-Path $run 'server-stop.flag'
$names=@('PGPASSFILE','PGCLIENTENCODING','PGCONNECT_TIMEOUT','LAB_BOOKING_DB_MODE','LAB_BOOKING_SECRET_KEY','DJANGO_SETTINGS_MODULE','PYTHONUTF8','PYTHONIOENCODING','PYTHONDONTWRITEBYTECODE')
$old=@{};foreach($n in $names){$old[$n]=[Environment]::GetEnvironmentVariable($n,'Process')}
$roles=@('anonymous','student','teacher','admin')
$retained=$null
$server=$null; $before=$null; $after=$null; $failure=$null
try {
    Sources31
    if($ResumeAdminFrom){
        $retained=RetainedAdmin31 $ResumeAdminFrom
        $roles=@('admin')
        $retained | Select-Object path,manifest_sha256,ids,archived_count,retained_docs,committed_columns |
            ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $run 'reuse-admin.receipt.json') -Encoding UTF8
    }
    $raw=(Read-W01Text (Join-Path $w 'story-2-5-w01-inspect.sql')).Replace([string][char]13,'')
    $survey=[regex]::Match($raw,'(?ms)^-- Sample survey runs.*?(?=^\\if :w01_capture)')
    Need $survey.Success 'W01 sample projection anchor changed.'
    $safeSurvey=@'
SELECT 'samples|' || json_build_object(
    'safe_until',clock_timestamp()+interval '20 minutes',
    'active_roles',(SELECT json_object_agg(g.role,g.n)
                    FROM (SELECT role,count(*) n FROM public.accounts_user WHERE is_active GROUP BY role) g));
'@
    $raw=Swap31 $raw $survey.Value ($safeSurvey+[char]10)
    $raw=Swap31 $raw 'ROLLBACK;' ((Read-W01Text (Join-Path $PSScriptRoot 'story-3-1-formal-readback.sql'))+[char]10+'ROLLBACK;')
    [IO.File]::WriteAllText($inspectSql,$raw,$utf8)
    Copy-Item -LiteralPath (Join-Path $w 'story-2-5-w01-snapshot.sql') -Destination $run
    $g=(Read-W01Text $guardBase).Replace([string][char]13,'')
    $oldPaths=[regex]::Match($g,'(?ms)^    manageable = .*?(?=^    account_paths =)')
    $oldScope=[regex]::Match($g,'(?ms)^        def scoped\(path, raw\):\n.*?(?=^        def guard\()')
    Need ($oldPaths.Success -and $oldScope.Success) 'W01 guard scope anchors changed.'
    $paths=@'
    ids = {x for x in sample["story31_devices"].values() if x is not None}
    need(ids and all(re.fullmatch(r"[1-9][0-9]*", x) for x in ids), "Invalid device scope")
    detail_paths = {f"/equipment/{pk}/" for pk in ids}
    protected = {p + suffix for p in detail_paths for suffix in ("status/", "history/")}
'@
    $scope=@'
        def scoped(path, raw):
            if path == "/login/" and raw:
                params = parse_qs(raw, keep_blank_values=True, strict_parsing=True, max_num_fields=1)
                return any(params == {"next": [item]} for item in protected)
            return not raw and path in (account_paths | detail_paths | protected)

'@
    $g=Swap31 $g $oldPaths.Value ($paths+[char]10)
    $g=Swap31 $g $oldScope.Value ($scope+[char]10)
    $g=Swap31 $g 'str(Path(__file__).resolve().parents[3])' 'os.getcwd()'
    $g=Swap31 $g 'if kind == "blocked":' 'if kind in {"blocked", "business-lock"}:'
    $g=Swap31 $g 'method in {"GET", "HEAD", "POST"}' 'method in {"GET", "POST"} and (method != "POST" or not query)'
    # Log a rejected attempt at any business route too; admission still uses scoped().
    $g=Swap31 $g 'r"/reservations/manage/(?:\d+/)?"' 'r"/(?:equipment|reservations)/.*"'
    $g=Swap31 $g 'from wsgiref.simple_server import WSGIRequestHandler, make_server' @'
from socketserver import ThreadingMixIn
from threading import Lock
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server


class ThreadedServer(ThreadingMixIn, WSGIServer):
    # A speculative Chrome connection must not block document requests.
    daemon_threads = False
'@
    $g=Swap31 $g '        def event(payload):' ("        event_lock = Lock()"+[char]10+"        def event(payload):")
    $g=Swap31 $g @'
            stream.write(json.dumps({"at": utcnow().isoformat(), **payload}, ensure_ascii=False) + "\n")
            stream.flush()
'@ @'
            with event_lock:
                stream.write(json.dumps({"at": utcnow().isoformat(), **payload}, ensure_ascii=False) + "\n")
                stream.flush()
'@
    $g=Swap31 $g '        class Quiet(WSGIRequestHandler):' @'
        class Quiet(WSGIRequestHandler):
            def setup(self):
                super().setup()
                self.connection.settimeout(5)

'@
    # Ensure request threads drain while the JSONL stream remains open. The
    # existing finally is inside the socket context, so wait before emitting stop.
    $g=Swap31 $g 'handler_class=Quiet) as server:' 'server_class=ThreadedServer, handler_class=Quiet) as server:'
    $g=Swap31 $g '                event({"event":"stop"})' ("                server.server_close()"+[char]10+'                event({"event":"stop"})')
    [IO.File]::WriteAllText($guard,$g,$utf8)
    $js=Read-W01Text (Join-Path $w 'capture-story-2-5-browser.mjs')
    $js=Swap31 $js '\/reservations\/manage\/(?:\d+\/)?' '\/equipment\/\d+\/(?:status\/|history\/)?'
    $start=$js.IndexOf('async function drive() {',[StringComparison]::Ordinal)
    $end=[regex]::Match($js,'(?m)^try \{\r?\n    await new Promise\(\(resolve, reject\) => \{')
    Need ($start -gt 0 -and $end.Success -and $end.Index -gt $start) 'W01 browser driver anchors changed.'
    $drive=Read-W01Text (Join-Path $PSScriptRoot 'story-3-1-formal-browser-drive.mjs')
    [IO.File]::WriteAllText($generated,$js.Substring(0,$start)+$drive+[Environment]::NewLine+$js.Substring($end.Index),$utf8)
    Native 'driver-syntax' $node @('--check',$generated) ''
    if($PrepareOnly){Write-Output "STORY31_FORMAL_PREPARED_ONLY. Evidence: $run";return}

    foreach($secret in @($pass,$accounts)){ $f=[IO.File]::Open($secret,'Open','Read','ReadWrite');$f.Dispose() }
    Need (!@(Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue).Count) 'Formal browser port is occupied.'
    Need (!@('PGHOST','PGHOSTADDR','PGPORT','PGDATABASE','PGUSER','PGPASSWORD','PGSERVICE','PGSERVICEFILE','PGOPTIONS' |
        Where-Object {[Environment]::GetEnvironmentVariable($_,'Process')}).Count) 'Conflicting PostgreSQL environment.'
    $env:PGPASSFILE=$pass; $env:PGCONNECT_TIMEOUT='5'; $env:PGCLIENTENCODING='UTF8'
    $env:LAB_BOOKING_DB_MODE='runtime'; $env:DJANGO_SETTINGS_MODULE='lab_booking.settings'
    $env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; $env:PYTHONDONTWRITEBYTECODE='1'
    $env:LAB_BOOKING_SECRET_KEY=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
    Native 'python-version' $python @('--version') 'Python 3.13.17'
    if(!$retained){$initial=ReadAccess 'before-acl-readonly'}
    Native 'accounts-readonly' $python @('-B',$guardBase,'--check-accounts',$accounts) 'STORY25_W01_ACCOUNTS_READONLY_OK'
    $grantCount=if($retained){0}else{@($initial.missing).Count}
    if(!$retained -and $grantCount){
        try{
            Native 'grant' $psql @('-X','-w','-q','-A','-t','-h','127.0.0.1','-p','5433','-U','lab_booking_migrator','-d','lab_booking',
                '-v','ON_ERROR_STOP=1','-v',('expected_missing='+($initial.missing -join ',')),'-f',
                (Join-Path $PSScriptRoot 'story-3-1-formal-acl.sql')) 'STORY31_FORMAL_GRANT_COMMITTED'
        }catch{
            $grantFailure=$_
            try{$null=ReadAccess 'grant-result-readonly'}catch{}
            throw $grantFailure
        }
    }
    $before=ReadAccess 'before-browser-readonly' -Ready
    if($retained){CompareAccess $retained.prior_after $before @()}
    else{CompareAccess $initial $before $initial.missing}
    $ids=@($before.device_samples.populated,$before.device_samples.empty | Where-Object {$_})
    Need ($ids.Count -gt 0 -and !@($ids | Where-Object {$_ -cnotmatch '^[1-9][0-9]*$'}).Count) 'No safe existing device. No fixture was created.'
    if($retained){Need (($ids -join ',') -ceq ($retained.ids -join ',')) 'Device sample scope changed; no prior document evidence was combined.'}
    $deadline=[string]$before.samples.safe_until
    Need ([DateTimeOffset]::UtcNow.AddMinutes(2) -lt [DateTimeOffset]::Parse($deadline)) 'Inspected window is too short.'
    [IO.File]::WriteAllText($planPath,(Compact $before)+[Environment]::NewLine,$utf8)
    $server=Start-Log 'server' $python @('-B',$guard,'--inspection',$planPath,'--events',$events,'--stop-file',$stop) -Async
    $httpPid=Wait-W01HttpReady $server $port
    $ready=Read-W01SharedFirstLine $events | ConvertFrom-Json
    Check-GuardReady $server $ready $httpPid $port $planPath $guard $python $deadline (Join-Path $run 'guard-readiness-receipt.json')
    $listener=@(Get-NetTCPConnection -State Listen -LocalAddress '127.0.0.1' -LocalPort $port)
    Need ($listener.Count -eq 1 -and $listener[0].OwningProcess -eq [int]$ready.pid) 'Listener is not the verified worker.'
    foreach($role in $roles){Launch-Chrome $role}
}catch{$failure=$_}
finally{
    try{
        if($server){
            [IO.File]::WriteAllText($stop,'stop',$utf8)
            Need ($server.WaitForExit(12000)) 'Guard did not stop; no unknown process was terminated.'
            $code=$server.ExitCode; Record 'server' $code; $server.Dispose()
            Assert-W01Marker @(Read-W01Lines (Join-Path $run 'server.stdout.txt')) $code 'STORY25_W01_SMOKE_READY'
        }
    }catch{if(!$failure){$failure=$_}}
    try{if($before){$after=ReadAccess 'after-browser-readonly' -Ready; CompareAccess $before $after @()}}
    catch{if(!$failure){$failure=$_}}
    finally{foreach($n in $names){[Environment]::SetEnvironmentVariable($n,$old[$n],'Process')}}
    if($PrepareOnly){
        Get-ChildItem -LiteralPath $run -File | Sort-Object Name | ForEach-Object {"$(Sha $_.FullName)  $($_.Name)"} |
            Set-Content -LiteralPath (Join-Path $run 'SHA256SUMS') -Encoding UTF8
    }
}
try {
    if($failure){throw $failure}
    Need ($before -and $after) 'Formal before/after evidence is missing.'
    $rows=@(ReadEvents31 $events)
    $chromeDocs=@(foreach($role in $roles){ Read-W01Lines (Join-Path $run "$role.chrome.jsonl") |
        ForEach-Object {ConvertFrom-Json -InputObject $_} | Where-Object event -CEQ 'document' })
    VerifyRoutes31 $rows $chromeDocs $ids
    Sources31
    $retainedDocs=if($retained){$retained.retained_docs}else{0}
    [ordered]@{status='pass';finished=(Get-Date -Format o);migrations_checked=19;columns_added=$grantCount;
        retained_committed_columns=$retained.committed_columns; retained_document_count=$retainedDocs; new_document_count=$chromeDocs.Count;
        populated_history_tested=[bool]$before.device_samples.populated;empty_history_tested=[bool]$before.device_samples.empty;
        document_count=($chromeDocs.Count+$retainedDocs);business_posts=0;business_writes=0;acl_and_business_snapshot_match=$true} |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $run 'formal-receipt.json') -Encoding UTF8
    'STORY31_FORMAL_SMOKE_OK' | Set-Content -LiteralPath (Join-Path $run 'batch-marker.txt') -Encoding UTF8
    Write-Output "STORY31_FORMAL_SMOKE_OK. Evidence: $run"
}catch{
    $_.Exception.Message | Set-Content -LiteralPath (Join-Path $run 'failure.txt') -Encoding UTF8
    throw
}finally{
    Get-ChildItem -LiteralPath $run -File | Sort-Object Name | ForEach-Object {"$(Sha $_.FullName)  $($_.Name)"} |
        Set-Content -LiteralPath (Join-Path $run 'SHA256SUMS') -Encoding UTF8
}
