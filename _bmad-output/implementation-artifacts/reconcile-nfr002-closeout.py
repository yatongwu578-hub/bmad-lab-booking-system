"""Reconcile the frozen authorization matrix offline, without DB access."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ART = Path(__file__).resolve().parent
ROOT = ART.parents[1]
OLD_UI = next(ART.glob("ui-run-20261201-001936-*/regression.stderr.txt"))
CURRENT = next(ART.glob("final-acceptance-run-20261201-160127-*/chrome.jsonl"))
PREVIOUS = CURRENT.with_name("permissions.jsonl")
HEAD = next(ART.glob("final-acceptance-head-20261201-160935-*/head.jsonl"))
EXPERIMENT = Path("F:/softwork/outputs/experiment-a-preparation-10c193e")
X = next(EXPERIMENT.glob("r1-native-R1-A-attempt-*/independent-db-supplement-04/postgres-cases.jsonl"))
Y = Path("F:/softwork/experiment-a-y-10c193e/y-r1-remediation-20261128-182508-908/postgres-cases.jsonl")
CANDIDATE = "69321fdefe7a109dd15e15f2e7ec9bbdab0bba66"
LOGS, TABLE, DIGESTS = {}, {}, {}
REUSE, LIVE, GAP, NA = "复用", "本轮实测", "缺证", "不适用"
AUTH, ROLE, SESSION, ANON, OBJECT, LOCK = "凭据", "角色", "会话", "匿名", "异主", "锁后撤权"
LEGAL, CSRF, FORMAT, METHOD, CONTROL = "合法", "CSRF", "格式", "方法", "同形对照"
NUMERATOR = {AUTH, ROLE, SESSION, ANON, OBJECT, LOCK}


def find(pattern):
    return next(ART.glob(pattern))


def body(path):
    raw = path.read_bytes()
    if path not in DIGESTS:
        DIGESTS[path] = sha256(raw).hexdigest()
    return raw.decode("utf-16" if raw.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig")


def read(path, line):
    if path not in LOGS:
        LOGS[path] = [json.loads(s) for s in body(path).splitlines()]
    return LOGS[path][line - 1]


def origin(file, locator):
    if file.is_relative_to(ROOT):
        relative = file.relative_to(ROOT).as_posix()
        return f"[{file.name} · {locator}](../{relative})"
    return f"本机原件 `{file.as_posix()}` · {locator}"


def add(route, method, actor, obj, phase, category, evidence, response, mark=REUSE):
    key = (route, method, actor, obj, phase)
    assert key not in TABLE, key
    TABLE[key] = [category, mark, str(response), evidence]


def record(file, line, selector=""):
    read(file, line)
    return origin(file, f"L{line}" + (":" + selector if selector else ""))


def test(path, name, file=OLD_UI):
    slips = [i for i, line in enumerate(body(file).splitlines(), 1)
             if line.startswith(name + " (") and line.rstrip().endswith("... ok")]
    assert len(slips) == 1, (file, name, slips)
    src = ROOT / path
    assert "def " + name + "(" in body(src)
    return origin(file, f"L{slips[0]}") + " ＋ " + origin(src, name)


def trio(a):
    return {k: a[k] for k in ("device", "rows", "effective", "history")}


def snapshots(entry):
    assert trio(entry["before"]) == trio(entry["after"])


def add_http(file, line, req, route, method, actor, obj, phase, category, expected, sel=""):
    if "response" in req and isinstance(req["response"], dict):
        req = req["response"]
    if "status" not in req:
        req = req["response"]
    assert req["status"] == expected, (file, line, sel, req["status"], expected)
    add(route, method, actor, obj, phase, category, record(file, line, sel), expected)


# Login and identity. The prior 16 count also included format, disabled routes and method guards.
login = test("accounts/tests.py", "test_ac2_unknown_wrong_and_missing_credentials_are_denied")
for actor in ("未知账号", "已知账号"):
    add("/login/", "POST", actor, "账号", "未知凭据" if actor == "未知账号" else "错误密码", AUTH, login, "200（错误表单，无认证）")
for field in ("用户名", "密码"):
    add("/login/", "POST", "匿名", "账号", "缺" + field, FORMAT, login, "200（错误表单）")
for actor, function in (("匿名", "test_ac3_anonymous_and_invalid_session_are_redirected"),
                        ("未知会话", "test_ac3_anonymous_and_invalid_session_are_redirected"),
                        ("已停用账号", "test_identity_rejects_disabled_account"),
                        ("退出后原会话", "test_ac5_rendered_logout_ends_server_session_with_or_without_next")):
    add("/identity/", "GET", actor, "当前身份", "入口", ANON if actor == "匿名" else SESSION,
        test("accounts/tests.py", function), 302)
for route, method, function in (("/login/", "POST", "test_ac5_missing_and_invalid_csrf_tokens_are_denied"),
                                ("/logout/", "POST", "test_ac5_logout_refuses_get_and_missing_or_invalid_csrf")):
    for phase in ("缺令牌", "错令牌"):
        add(route, method, "预置账户", "认证会话", phase, CSRF, test("accounts/tests.py", function), 403)
for route, method, function in (("/identity/", "POST", "test_identity_rejects_post_without_account_changes"),
                                ("/logout/", "GET", "test_ac5_logout_refuses_get_and_missing_or_invalid_csrf")):
    add(route, method, "学生", "认证会话", "不接受的方法", METHOD, test("accounts/tests.py", function), 405)
for route in ("/admin/", "/register/", "/accounts/register/"):
    add(route, "GET", "不适用", "未挂载", "范围边界", METHOD,
        test("accounts/tests.py", "test_ac6_admin_and_self_registration_routes_are_absent"), 404, NA)
add("/login/", "GET", "匿名", "公共表单", "无业务授权判定", LEGAL, record(CURRENT, 15), 200)

# The already accepted route protections before the booking workflow.
for route in ("/equipment/", "/equipment/{id}/"):
    for m in ("GET", "HEAD"):
        for actor in ("匿名", "未知会话"):
            add(route, m, actor, "目录" if "{id}" not in route else "现存设备", "入口",
                ANON if actor == "匿名" else SESSION,
                test("equipment/tests.py", "test_ac5_t03_anonymous_and_unknown_sessions_are_denied_on_both_routes"), 302)
for route, file, name in (("/equipment/new/", "equipment/tests.py", "test_ac4_anonymous_student_and_teacher_are_rejected_on_get_and_post"),
                          ("/equipment/{id}/edit/", "equipment/test_edit.py", "test_ac4_t03_six_role_denials_with_valid_post_csrf_do_not_read_target")):
    for m in ("GET", "POST"):
        for actor in ("匿名", "学生", "教师"):
            add(route, m, actor, "无对象" if "new" in route else "现存设备", "入口",
                ANON if actor == "匿名" else ROLE, test(file, name), 302 if actor == "匿名" else 403)
edit = find("story-1-4-remediation-run-20261126-103027-319/raw.txt")
line, = [i for i, s in enumerate(body(edit).splitlines(), 1) if "role-revoked status=403" in s and "equipment_unchanged=true" in s]
add("/equipment/{id}/edit/", "POST", "管理员", "现存设备", "持锁前降权", LOCK, origin(edit, f"L{line}"), 403)

r21 = find("story-2-1-remediation-run-20261126-205236*/permissions.jsonl")
for i, actor, method, status in ((5,"管理员","GET",403),(6,"匿名","GET",302),(7,"停用师生","GET",302),
                                  (8,"管理员","POST",403),(9,"匿名","POST",302),(10,"停用师生","POST",302)):
    e = read(r21, i)
    snapshots(e)
    add_http(r21, i, e["response"], "/equipment/{id}/reserve/", method, actor,
             "现存设备", "入口", ANON if actor == "匿名" else ROLE if actor == "管理员" else SESSION, status)
i6=find("story-2-1-remediation-run-20261126-205236*/interleavings.jsonl")
for i, phase in ((14,"持锁前停用"),(15,"持锁前改管理员")):
    e=read(i6,i)
    snapshots(e)
    assert e["case"]=="I6" and not e["read"] and e["blockers"] and not e["response"]["server"]["decisions"]
    add_http(i6,i,e["response"],"/equipment/{id}/reserve/","POST","学生","现存设备/到期待审占位",phase,LOCK,403)
for i, phase in ((11,"缺令牌"),(12,"错令牌")):
    e=read(r21,i)
    snapshots(e)
    add_http(r21,i,e["response"],"/equipment/{id}/reserve/","POST","学生","现存设备",phase,CSRF,403)
r22 = find("story-2-2-review-run-50*/story*/independent.jsonl")
for i, actor, phase, group, status in ((5,"匿名","入口",ANON,302),(6,"停用师生","入口",SESSION,302),
                                       (11,"师生","持锁前撤权",LOCK,403)):
    e = read(r22, i)
    snapshots(e)
    add_http(r22, i, e["result"], "/equipment/{id}/occupancy/", "GET", actor, "现存设备/日期", phase, group, status)
r23 = find("story-2-3-independent-run-20261127-114813*/independent.jsonl")
listing, detail = "/reservations/", "/reservations/{id}/result/"
e = read(r23, 7)
snapshots(e)
for j, req in enumerate(e["denied"]):
    if j < 6:
        actor = ("匿名","管理员","停用师生")[j // 2]
        phase = (ANON, ROLE, SESSION)[j // 2]
        add_http(r23,7,req, (listing,detail)[j%2],"GET",actor,("本人范围","到期待审")[j%2],
                 "入口",phase,(302,403,302)[j//2],f"denied[{j}]")
    elif j < 10:
        actor = "学生乙" if j < 8 else "教师"
        if j == 8:
            req = read(PREVIOUS, 4)
            assert req["kind"] == "foreign-object" and req["ok"] and req["status"] == 404
            add(detail,"GET",actor,"异主到期待审","限定归属",OBJECT,record(PREVIOUS,4,"foreign-object"),404)
        else:
            add_http(r23,7,req,detail,"GET",actor,"异主到期待审" if j%2 == 0 else "缺失",
                     "限定归属" if j%2 == 0 else "同形",OBJECT if j%2 == 0 else CONTROL,404,f"denied[{j}]")
    else:
        add_http(r23,7,req,(listing,detail)[j%2],"POST","学生","本人范围" if j == 10 else "本人记录",
                 "不接受的方法",METHOD,405,f"denied[{j}]")
snapshots(read(r23,8))
add_http(r23,8,read(r23,8)["result"],listing,"GET","学生","本人到期待审","持锁前撤权",LOCK,403)

r24 = find("story-2-4-independent-run-20261128-094455/independent.jsonl")
e = read(r24,4)
assert e["before"] and len(e["before"]) == len(e["after"]) == 3
for a,b in zip(e["before"],e["after"]):
    assert trio(a) == trio(b)
for j, req in enumerate(e["denied"]):
    a=("匿名","管理员","学生","学生","教师","停用师生","学生","学生")[j//2]
    group=(ANON,ROLE,OBJECT,OBJECT,OBJECT,SESSION,CSRF,CSRF)[j//2]
    obj=("到期待审","到期待审","同角色异主到期待审","跨角色异主到期待审","跨角色异主到期待审",
         "到期待审","本人到期待审","本人到期待审")[j//2]
    phase = "缺令牌" if j == 12 else "错令牌" if j == 13 else "限定归属" if group == OBJECT else "入口"
    add_http(r24,4,req,"/reservations/{id}/cancel/",req["request_method"],a,obj,phase,group,
             (302,403,404,404,404,302,403)[j//2],f"denied[{j}]")
for j, req in enumerate(e["missing"]):
    # Two students are the same role on a missing object; keep the first as parity control.
    if j in (2,3):
        continue
    add_http(r24,4,req,"/reservations/{id}/cancel/",req["request_method"],"学生" if j < 4 else "教师","缺失",
             "同形",CONTROL,404,f"missing[{j}]")
for i, phase in ((5,"持锁前停用"),(6,"持锁前降权")):
    snapshots(read(r24,i))
    add_http(r24,i,read(r24,i)["result"],"/reservations/{id}/cancel/","POST","学生","本人到期待审",phase,LOCK,403)
for j, run in enumerate(read(r24,17)["runs"]):
    for field,group,expected in (("invalid",FORMAT,400),("csrf_denied",CSRF,403)):
        for k, item in enumerate(run[field]):
            assert trio(run["before"])==trio(item["after"])
            phase = item["input"]
            obj = "本人未来待审" if run["state"]=="future" else "本人到期待审"
            key=("/reservations/{id}/cancel/","POST","学生",obj,phase)
            # When an identical mechanism is already the main evidence, keep the first exact entry.
            if key not in TABLE:
                add_http(r24,17,item["result"],*key,group,expected,f"runs[{j}].{field}[{k}]")

r25 = next(Path("F:/softwork/outputs/story-2-5-isolated-review-20261127-205155-201-532c39d28e5240d286211a51b403131f").glob("story*/independent.jsonl"))
admin_list, admin_detail = "/reservations/manage/", "/reservations/manage/{id}/"
e = read(r25,7)
assert e["case"] == "permissions" and len(e["denied"]) == 20
for j, req in enumerate(e["denied"]):
    a=("匿名","学生","带旗标学生","教师","停用管理员")[j//4]
    route=(admin_list,admin_list,admin_detail,admin_detail)[j%4]
    obj=("无筛选","现存设备筛选","到期待审","终态")[j%4]
    group=(ANON,ROLE,ROLE,ROLE,SESSION)[j//4]
    snapshots(req)
    add_http(r25,7,req,route,"GET",a,obj,"入口",group,302 if group in (ANON,SESSION) else 403,f"denied[{j}]")
snapshots(read(r25,8))
add_http(r25,8,read(r25,8)["result"],admin_detail,"GET","管理员","到期待审","持锁前撤权",LOCK,403)
add_http(r25,6,read(r25,6)["absent"],admin_detail,"GET","管理员","缺失预约","对照",CONTROL,404,"absent")

approve, reject = (f"/reservations/manage/{{id}}/{action}/" for action in ("approve","reject"))
for j, entry in enumerate(read(X,2)["results"]):
    a=("匿名","学生","教师","带旗标学生","管理员","管理员")[j]
    group=(ANON,ROLE,ROLE,ROLE,CSRF,CSRF)[j]
    snapshots(entry)
    add_http(X,2,entry["request"],approve,"POST",a,"到期待审",
             "入口" if j < 4 else "缺令牌" if j == 4 else "错令牌",group,302 if j==0 else 403,f"results[{j}]")
for i, route, f, field in ((5,approve,X,"request"),(4,reject,Y,"result")):
    entry = read(f,i)
    snapshots(entry)
    assert entry["blockers"] and not entry[field]["server"]["decisions"]
    add_http(f,i,entry[field],route,"POST","管理员","到期待审","持锁前降权",LOCK,403,field)
rejection_test = test("reservations/test_admin_rejection.py","test_due_target_is_not_read_or_expired_on_authorization_or_csrf_failure")
for actor, phase, i in (("匿名", ANON, 3), ("教师", ROLE, 2)):
    e = read(PREVIOUS,i)
    assert e["ok"] and e["no_protected_content"] and e["rows_unchanged"] and e["occupancy_unchanged"] and e["history_unchanged"]
    add(reject,"POST",actor,"到期待审","入口",phase,record(PREVIOUS,i,e["kind"]),e["status"])
for a in ("学生","带旗标学生"):
    add(reject,"POST",a,"到期待审","入口",ROLE,rejection_test,403)
for p in ("缺令牌","错令牌"):
    add(reject,"POST","管理员","到期待审",p,CSRF,rejection_test,403)

r28 = find("story-2-8-run-20261128-234855*/probe.jsonl")
admin_cancel = "/reservations/manage/{id}/cancel/"
e = read(r28,2)
for j, item in enumerate(e["runs"]):
    a=("匿名","学生","教师","带旗标学生","停用管理员")[j//4]
    group=(ANON,ROLE,ROLE,ROLE,SESSION)[j//4]
    assert trio(e["before"]) == trio(item["after"])
    add_http(r28,2,item["result"],admin_cancel,("GET","POST")[j%2],a,
             "现存（到期待审）" if j%4<2 else "缺失","入口",group,302 if group in (ANON,SESSION) else 403,f"runs[{j}]")
for i, phase in ((4,"持锁前降权"),(5,"持锁前停用")):
    snapshots(read(r28,i))
    add_http(r28,i,read(r28,i)["result"],admin_cancel,"POST","管理员","到期待审",phase,LOCK,403)
e = read(r28,3)
for j,item in enumerate(e["runs"]):
    obj = "到期待审" if j<7 else "缺失"
    group,expected,method = (CSRF,403,"POST") if j%7<2 else (METHOD,405,"PUT") if j%7==6 else (FORMAT,400,"POST")
    assert trio(e["before"])==trio(item["after"])
    add_http(r28,3,item["result"],admin_cancel,method,"管理员",obj,item["scenario"],group,expected,f"runs[{j}]")

r31 = find("story-3-1-run-20261130-170421*/probe.jsonl")
e = read(r31,2)
assert all(e["before"][k] == e["after"][k] for k in ("rows","effective"))
assert e["unauthorized_passed"] == len(e["unauthorized"])
for j, item in enumerate(e["unauthorized"]):
    a=("匿名","学生","教师","学生","停用管理员","带旗标学生")[j//8]
    if j//8 == 3 or (item["entry"] == "filter" and item["target_exists"]):
        continue  # same-role stand-in, or same key as Story 2.5 existing-device filter
    route={"filter":admin_list,"history":"/equipment/{id}/history/","status":"/equipment/{id}/status/"}[item["entry"]]
    group=(ANON,ROLE,ROLE,ROLE,SESSION,ROLE)[j//8]
    obj="缺失设备筛选" if route==admin_list else "现存设备" if item["target_exists"] else "缺失设备"
    trace=item["result"]["server"]
    assert not any(trace.get(k) for k in ("decisions","bindings","commit_attempts","device_history_reads"))
    method=trace["principal"]["method"]
    add_http(r31,2,item["result"],route,method,a,obj,"入口",group,302 if group in (ANON,SESSION) else 403,
             f"unauthorized[{j}]")
for i, phase in ((16,"持锁前停用"),(30,"持锁前降权")):
    snapshots(read(r31,i))
    add_http(r31,i,read(r31,i)["result"],"/equipment/{id}/status/","POST","管理员","现存设备",phase,LOCK,403)

actors={"anonymous":"匿名","inactive-admin":"停用管理员","student":"学生","teacher":"教师",
        "flagged-student":"带旗标学生","admin":"管理员"}
for i in range(3,20):
    e = read(HEAD,i)
    assert e["event"]=="case" and e["ok"] and e["snapshot_equal"] and e["no_protected_content"]
    route="/identity/" if "identity" in e["route"] else "/equipment/{id}/history/"
    a=actors[e["actor"]]
    group=LEGAL if e["kind"]=="legal-control" else ANON if a=="匿名" else SESSION if a=="停用管理员" else ROLE
    obj={"current-principal":"当前身份","existing-history":"现存设备","missing-device":"缺失设备"}[e["object"]]
    add(route,"HEAD",a,obj,"入口" if group!=LEGAL else "对照",group,record(HEAD,i),e["status"])

# Live closeout evidence is admitted only with native exit, archive and cleanup checks.
def admit(file):
    manifest=file.with_name("archive.sha256")
    for line in body(manifest).splitlines():
        h, name = line.split("  ",1)
        assert sha256(file.with_name(name).read_bytes()).hexdigest().upper() == h
    assert json.loads(body(file.with_name("probe.receipt.json")))["exit"] == 0
    state = read(file,1)
    assert state["head"]==CANDIDATE
    assert all(sha256((ROOT/name).read_bytes()).hexdigest()==hash for name,hash in state["source"].items())
    records=LOGS[file]
    assert records[-2]["cleanup"] and records[-2]["server_stopped"] and records[-1]["unchanged"]
    assert records[-2]["snapshot"]==records[1]["snapshot"]
    return {row["case"]:(i,row) for i,row in enumerate(records,1) if row["event"]=="case"}


def live(file, items, case, route, method, actor, obj, phase, group, expected):
    found=items.get(case)
    if not found:
        add(route,method,actor,obj,phase,group,"未找到候选原件",expected,GAP)
        return
    i,e=found
    assert e["ok"] and e["status"]==expected and e["method"]==method and e["snapshot_equal"] and e["no_protected_content"]
    add(route,method,actor,obj,phase,group,record(file,i,case),expected,LIVE)


initial_path = find("nfr002-closeout-run-20261201-162136*/cases.jsonl")
initial=admit(initial_path)
for label,a in (("unknown","未知会话"),("expired","已到期会话")):
    live(initial_path,initial,"identity-head-"+label,"/identity/","HEAD",a,"当前身份","入口",SESSION,302)
for label,route in (("approve",approve),("reject",reject)):
    live(initial_path,initial,label+"-initial-inactive",route,"POST","停用管理员","到期待审","入口",SESSION,302)
    live(initial_path,initial,label+"-initial-inactive-no-csrf",route,"POST","停用管理员","到期待审","缺令牌对照",CSRF,403)
    v=initial[label+"-initial-inactive"][1]
    assert v["csrf"]==["accept"] and v["attempted_target_ordinal"]==1 and all(v["target_projections_equal"].values())
    assert initial[label+"-initial-inactive-no-csrf"][1]["csrf"]==["reject"]

supp_path=Path(sys.argv[1]) if len(sys.argv)>1 else None
supp=admit(supp_path) if supp_path else {}
live(supp_path,supp,"identity-get-expired","/identity/","GET","已到期会话","当前身份","入口",SESSION,302)
for label,a,group in (("anonymous","匿名",ANON),("student","学生",ROLE),("teacher","教师",ROLE),
                       ("flagged-student","带旗标学生",ROLE),("inactive-admin","停用管理员",SESSION)):
    live(supp_path,supp,"admin-detail-missing-"+label,admin_detail,"GET",a,"缺失预约","入口",group,302 if group in (ANON,SESSION) else 403)
lock_path = Path(sys.argv[2]) if len(sys.argv)>2 else None
locks = admit(lock_path) if lock_path else {}
for phase, label in (("等锁期间停用","inactive"),("等锁期间改管理员","role")):
    live(lock_path,locks,"own-result-lock-"+label,detail,"GET","学生","本人到期待审",phase,LOCK,403)

# Legal control paths are deliberately separate from the denominator.
for line,route,method,actor,obj,status in [
    (17,"/login/","POST","学生","认证会话",302),(63,"/login/","POST","教师","认证会话",302),
    (90,"/login/","POST","管理员","认证会话",302),(17,"/identity/","GET","学生","当前身份",200),
    (63,"/identity/","GET","教师","当前身份",200),(90,"/identity/","GET","管理员","当前身份",200),
    (58,"/logout/","POST","学生","认证会话",302),(85,"/logout/","POST","教师","认证会话",302),
    (152,"/logout/","POST","管理员","认证会话",302),(94,"/equipment/new/","GET","管理员","新设备表单",200),
    (96,"/equipment/new/","POST","管理员","新设备",201),(98,"/equipment/{id}/edit/","GET","管理员","现存设备",200),
    (104,"/equipment/{id}/edit/","POST","管理员","现存设备",302),(136,"/equipment/{id}/status/","GET","管理员","现存设备",200),
    (138,"/equipment/{id}/status/","POST","管理员","现存设备",200),(140,"/equipment/{id}/history/","GET","管理员","现存设备",200),
    (40,"/equipment/{id}/reserve/","GET","学生","现存设备",200),
    (44,"/equipment/{id}/reserve/","POST","学生","未来空时段",201),(48,listing,"GET","学生","本人范围",200),
    (71,listing,"GET","教师","本人范围",200),(46,detail,"GET","学生","本人记录",200),
    (73,"/reservations/{id}/cancel/","GET","教师","本人未来预约",200),(79,"/reservations/{id}/cancel/","POST","教师","本人未来预约",200),
    (106,admin_list,"GET","管理员","无筛选",200),(108,admin_list,"GET","管理员","现存设备筛选",200),
    (110,admin_list,"GET","管理员","无匹配筛选",200),(114,admin_detail,"GET","管理员","现存待审",200),
    (116,approve,"POST","管理员","未来待审",200),(122,reject,"POST","管理员","未来待审",302),
    (124,admin_cancel,"GET","管理员","合格预约",200),(130,admin_cancel,"POST","管理员","合格预约",200),
]:
    r=read(CURRENT,line)
    assert any(x["method"]==method and x["status"]==status for x in r["requests"])
    add(route,method,actor,obj,"对照",LEGAL,record(CURRENT,line,r["case"]),status)
for route in ("/equipment/","/equipment/{id}/"):
    for method in ("GET","HEAD"):
        for actor in ("学生","教师","管理员"):
            add(route,method,actor,"目录" if "{id}" not in route else "现存设备","对照",LEGAL,
                origin(find("story-1-3-independent-recheck.md"),"T-03 合法对照") + " ＋ "
                + test("equipment/tests.py","test_ac5_t03_anonymous_and_unknown_sessions_are_denied_on_both_routes"),200)
for i,a in ((2,"学生"),(3,"教师"),(4,"管理员")):
    add("/equipment/{id}/occupancy/","GET",a,"现存设备/日期","对照",LEGAL,record(r22,i),200)
teacher = next(ART.glob("ui-review-fixes-20261201-145421-*/chrome.jsonl"))
for line in range(1,len(body(teacher).splitlines())+1):
    r=read(teacher,line)
    if not r.get("event") and r.get("role")=="teacher":
        for req in r.get("requests",[]):
            if req.get("route")=="reservation-submit":
                m,s=req["method"],req["status"]
                k=("/equipment/{id}/reserve/",m,"教师","现存设备" if m=="GET" else "未来空时段","对照")
                if k not in TABLE:
                    add(*k,LEGAL,record(teacher,line,r["case"]),s)
add(detail,"GET","教师","本人记录","对照",LEGAL,record(PREVIOUS,11,"legal-teacher-own-result"),200)
add("/reservations/{id}/cancel/","POST","学生","本人未来预约","对照",LEGAL,record(r24,2,"A01-A05"),200)
add("/reservations/{id}/cancel/","GET","学生","本人到期待审","对照",LEGAL,record(r24,4,"confirmation"),200)
add(approve,"GET","管理员","待审","不接受的方法",METHOD,record(CURRENT,112,"Allow: POST"),405)
add(reject,"POST","管理员","未来待审","非法字段",FORMAT,record(PREVIOUS,7,"invalid-format"),400)
add("/equipment/{id}/status/","GET","管理员","现存设备","非法查询",FORMAT,record(CURRENT,134),400)

counts=Counter((r[0],r[1]) for r in TABLE.values())
main=[r for r in TABLE.values() if r[0] in NUMERATOR and r[1]!=NA]
missing=[key for key,r in TABLE.items() if r[1]==GAP]
actual={k:{"历史":counts[k,REUSE],"本轮":counts[k,LIVE],"缺证":counts[k,GAP],"不适用":counts[k,NA]}
        for k in sorted({r[0] for r in TABLE.values()})}
assert len({k[0] for k in TABLE if TABLE[k][1]!=NA})==19

lines=["# NFR-002 候选逐例台账", "",
       "候选 `"+CANDIDATE+"`。每行唯一键为路由、HTTP 方法、主体／会话、对象、授权阶段。证据数组索引从零开始，L 为原件行号。",
       "「复用」含早期隔离原证与上一轮已绑定候选的权限、HEAD 和集成证据。「本轮实测」只指此次收尾。已对账的旧批合计不作为计算输入。",
       "同一角色和阶段的 fixture 替换不增计；同角色异主、跨角色异主和明确不同的到期／权限阶段保留。缺失本人对象为异主同形对照而非额外权限拒绝。CSRF、格式、方法、合法及同形对照均排除在主分母外。", "",
       "| 路由 | 方法 | 主体／会话 | 对象 | 授权阶段 | 分类 | 裁定 | HTTP 实际／缺证预期 | 证据 |",
       "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for key,v in sorted(TABLE.items()):
    lines.append("| "+" | ".join([f"`{key[0]}`",*key[1:],*v])+" |")
print("\n".join(lines))
receipt={"candidate":CANDIDATE,"ledger_rows":len(TABLE),"route_count":19,"category_counts":actual,
         "missing":missing,
         "final":None if missing else {"numerator":len(main),"denominator":len(main),"proportion":1.0},
         "input_sha256":{(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.as_posix()):h
                         for p,h in DIGESTS.items()},
         "dedup_examples":{
           "story31_existing_filter_vs_story25":"existing filter per actor uses Story 2.5",
           "story31_regular_students":"second active student merged, explicit flagged student retained",
           "teacher_foreign_detail":"matching candidate HTTP denial supersedes older history, missing stays control",
           "story21_old_result_wait":"superseded by LockRead because Story 2.3 changed result query implementation",
           "story27_anonymous":"matching candidate HTTP denial, not counted twice with older Django",
           "guards_and_positive":"separate from authorization denominator",
         }}
if len(sys.argv)>3:
    with Path(sys.argv[3]).open("w",encoding="utf-8") as out:
        json.dump(receipt,out,ensure_ascii=False,indent=2)
