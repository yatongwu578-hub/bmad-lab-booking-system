"""Chrome walkthrough of the actual UI, on the same guarded fixture DB as Story 3.1."""

from base64 import b64decode
from contextvars import ContextVar
from datetime import timedelta
import json
from os import getpid
from pathlib import Path
from secrets import token_urlsafe
from threading import Thread
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4
from wsgiref.simple_server import make_server

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.exceptions import BadRequest
from django.core.management.base import BaseCommand, CommandError
from django.core.wsgi import get_wsgi_application
from django.db import connections, transaction
from django.db.models import Q
from django.template import Template
from django.test import override_settings
from django.urls import Resolver404, get_resolver, resolve, reverse
from django.utils import timezone

from audit.models import OperationHistory
from equipment import views as equipment_views
from equipment.models import Equipment, EquipmentStatus
from lab_booking.database_config import HOST
from lab_booking.test_runner import IsolatedPostgresRunner
from reservations import views as reservation_views
from reservations.models import Reservation, ReservationStatus

from ._chrome_probe import chrome, poll
from .verify_admin_reservations import database_snapshot
from .verify_reservation_transactions import QuietHandler, ThreadedServer, query, require, target


FORM = 'main form'
BASELINE_TEMPLATES = {
    "accounts/login.html", "accounts/identity.html",
    *("equipment/" + name + ".html" for name in (
        "_create_link", "catalog", "catalog_base", "create_form", "create_result", "detail",
        "edit_form", "edit_result", "history", "not_found", "status_form", "status_result",
    )),
    *("reservations/" + name + ".html" for name in (
        "_reject_form", "admin_approval_result", "admin_cancel", "admin_detail", "admin_list",
        "admin_reject", "cancel", "form", "list", "occupancy", "result",
    )),
}
UI_TEMPLATES = {
    "400.html", "403.html", "403_csrf.html", "404.html", "500.html",
    "ui/base.html", "ui/plain_base.html", "ui/error.html",
    "ui/_badge.html", "ui/_catalog_filter.html", "ui/_styles.html",
}


class UiHandler(QuietHandler):
    def setup(self):
        self.request.settimeout(12)
        super().setup()


def path(name, *args):
    return reverse(name, args=args)


class Walkthrough:
    def __init__(self, base, request_log, evidence, out):
        self.base = base
        self.origin = urlsplit(base)
        self.requests = request_log
        self.log = evidence
        self.out = out
        self.viewport = None
        self.role = None
        self.events = []

    def dimensions(self, width, height):
        self.viewport = (width, height)
        self.browser.call("Emulation.setDeviceMetricsOverride", width=width, height=height,
                          deviceScaleFactor=1, mobile=False, screenWidth=width, screenHeight=height)

    def browser_event(self, event):
        kind = event.get("method")
        details = event.get("params", {})
        if kind == "Runtime.exceptionThrown":
            self.events.append("runtime-exception")
        elif kind == "Log.entryAdded" and details["entry"]["level"] == "error":
            self.events.append("network-log" if details["entry"]["source"] == "network" else "console-error")
        elif kind == "Runtime.consoleAPICalled" and details["type"] == "error":
            self.events.append("console-error")
        elif kind == "Network.loadingFailed" and not details.get("canceled"):
            self.events.append("resource-failed")
        elif kind == "Network.requestWillBeSent":
            if not self.local_url(details["request"]["url"]):
                self.events.append("non-local-request")
        elif kind == "Network.responseReceived":
            response = details["response"]
            if not self.local_url(response["url"]):
                self.events.append("non-local-response")
            if details["type"] != "Document" and response["status"] >= 400:
                self.events.append("resource-http-error")

    def local_url(self, url):
        if url.startswith("data:"):
            return True
        address = urlsplit(url)
        return (address.scheme, address.netloc) == (self.origin.scheme, self.origin.netloc)

    def start(self, browser, role, width=1440, height=900, *, native=False):
        self.browser = browser
        self.role = role
        browser.on_event = self.browser_event
        browser.call("Log.enable")
        browser.call("Runtime.enable")
        if native:
            self.viewport = tuple(browser.evaluate("[innerWidth, innerHeight]"))
        else:
            self.dimensions(width, height)
        self.log(event="browser", role=role, product=browser.call("Browser.getVersion")["product"])

    def run_step(self, name, expected_path, status, perform, *, text=None, snap=False, post=None):
        prior_document = self.browser.evaluate("performance.timeOrigin")
        self.browser.documents.clear()
        self.events.clear()
        start = len(self.requests)
        self.log(event="case-start", case=name, role=self.role, viewport=self.viewport, expected=expected_path,
                 status=status)
        perform()
        wanted = self.base + expected_path
        expression = """(() => {
            const m = document.querySelector('main');
            if (!m || performance.timeOrigin === PRIOR_DOCUMENT) return null;
            return {
              width:document.documentElement.clientWidth,
              scroll:document.documentElement.scrollWidth,
              viewport:[innerWidth,innerHeight],
              h1:document.querySelectorAll('h1').length,
              styled:getComputedStyle(document.body).backgroundColor === 'rgb(244, 246, 249)',
              tables:[...document.querySelectorAll('.table-scroll')].map(e => ({
                scroll:e.scrollWidth, width:e.clientWidth, overflow:getComputedStyle(e).overflowX
              })),
              badges:[...m.querySelectorAll('.badge')].map(e => e.textContent.trim()).filter(Boolean).length,
            };
        })()""".replace("PRIOR_DOCUMENT", json.dumps(prior_document))
        try:
            metrics = self.browser.document(wanted, status, expression)
        except (CommandError, OSError):
            self.log(event="document-missing", case=name, role=self.role, viewport=self.viewport,
                     requests=self.requests[start:], documents=self.browser.documents)
            raise
        text_ok = not text or self.browser.evaluate(
            f"document.querySelector('main').innerText.includes({json.dumps(text)})"
        )
        requests = self.requests[start:]
        target_url = urlsplit(expected_path)
        matched = [x for x in requests if (x["path"], x["query"], x["status"]) ==
                   (target_url.path, target_url.query, status)]
        actual_posts = [(x["path"], x["query"], x["status"]) for x in requests if x["method"] == "POST"]
        expected_posts = [] if post is None else [(urlsplit(post[0]).path, urlsplit(post[0]).query, post[1])]
        unexpected = sorted(set(self.events) - ({"network-log"} if status >= 400 else set()))
        problems = [
            label for ok, label in (
                (tuple(metrics["viewport"]) == self.viewport, "viewport"),
                (metrics["styled"] and metrics["h1"] == 1, "style/title"),
                (metrics["scroll"] <= metrics["width"] + 1, "page overflow"),
                (text_ok, "visible feedback"),
                (len(matched) == 1, "matching HTTP receipt"),
                (actual_posts == expected_posts, "explicit POST receipt"),
                (not unexpected, "unexpected browser events"),
            ) if not ok
        ]
        screenshot = None
        if snap or problems:
            screenshot = f"{self.role}-{name}-{self.viewport[0]}x{self.viewport[1]}.png"
            image = self.browser.call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
            (self.out / screenshot).write_bytes(b64decode(image["data"]))
        self.log(case=name, role=self.role, status=status, viewport=self.viewport, metrics=metrics,
                 screenshot=screenshot, requests=requests, expected_http_logs=self.events.count("network-log"),
                 unexpected=unexpected, problems=problems, style_delivery="same-document, no asset server")
        require(not problems, f"Chrome case {name} failed: {', '.join(problems)}")
        return matched[0]

    def go(self, name, url, status=200, **kwargs):
        # The proven Story 3.1 pattern acknowledges scheduling separately from the real document.
        # No second navigation or submission is attempted when the HTTP/DOM receipt is missing.
        def schedule():
            dest = json.dumps(self.base + url)
            require(self.browser.evaluate(
                f"(() => {{ setTimeout(() => location.assign({dest}), 0); return true; }})()"
            ) is True, f"Could not schedule {name}")
        return self.run_step(name, url, status, schedule, **kwargs)

    def fields(self, selector, values):
        done = self.browser.evaluate(f"""(() => {{
          const f=document.querySelector({json.dumps(selector)});
          if (!f) return false;
          for (const [k,v] of Object.entries({json.dumps(values)})) {{
            const field=f.elements.namedItem(k);
            if (!field) return false;
            field.value=v;
            if (field.value !== v) return false;
            field.dispatchEvent(new Event('input', {{bubbles:true}}));
          }}
          return f.checkValidity();
        }})()""")
        require(done, "Native rendered form did not accept the fixture input")

    def submit(self, name, url, status=200, *, form=FORM, values=None, post=None, **kwargs):
        if values is not None:
            self.fields(form, values)
        self.run_step(name, url, status, lambda: self.browser.click(form + ' button[type="submit"]'),
                      post=post, **kwargs)

    def login(self, user, password, *, snap=False):
        login, identity = path("login"), path("identity")
        self.go("login", login, text="登录实验室设备预约系统", snap=snap)
        self.submit("identity", identity, values={"username": user.username, "password": password},
                    post=(login, 302), text=user.get_role_display(), snap=True)

    def logout(self):
        self.go("return-identity", path("identity"))
        self.submit("logout", path("login"), post=(path("logout"), 302))

    def key(self, key, *, shift=False):
        virtual = {"Tab": 9, "Enter": 13, "ArrowRight": 39, "Shift": 16}
        params = dict(key=key, code=key, windowsVirtualKeyCode=virtual[key], modifiers=8 if shift else 0)
        if shift:
            self.browser.call("Input.dispatchKeyEvent", type="rawKeyDown", key="Shift", code="ShiftLeft",
                              windowsVirtualKeyCode=virtual["Shift"], modifiers=8)
        try:
            extra = {"text": "\r", "unmodifiedText": "\r"} if key == "Enter" else {}
            self.browser.call("Input.dispatchKeyEvent", type="keyDown" if extra else "rawKeyDown", **params, **extra)
            self.browser.call("Input.dispatchKeyEvent", type="keyUp", **params)
        finally:
            if shift:
                self.browser.call("Input.dispatchKeyEvent", type="keyUp", key="Shift", code="ShiftLeft",
                                  windowsVirtualKeyCode=virtual["Shift"], modifiers=0)

    def focus_state(self, selector):
        return self.browser.evaluate("""(() => {
          const el = document.activeElement;
          if (!el) return null;
          const rect = el.getBoundingClientRect(), css = getComputedStyle(el);
          const x = rect.left + rect.width / 2, y = rect.top + rect.height / 2;
          const hit = document.elementFromPoint(x, y);
          return {tag: el.tagName, id: el.id, label: el.getAttribute('aria-label') ||
                    (el.matches('a,button') ? el.textContent.trim() : ''),
                  match: el.matches(SELECTOR), focusVisible: el.matches(':focus-visible'),
                  outline: [css.outlineStyle, css.outlineWidth, css.outlineColor],
                  width: rect.width, height: rect.height, centerHit: hit === el || el.contains(hit)};
        })()""".replace("SELECTOR", json.dumps(selector)))

    def keyboard_target(self, case, selector, *, action=False):
        def visible(state):
            return state["focusVisible"] and state["outline"][0] == "solid" and state["outline"][1] == "3px"

        self.browser.call("Page.bringToFront")
        poll(lambda: self.browser.evaluate("document.hasFocus()"), "foreground browser document")
        entry = self.focus_state(selector)
        require(entry and entry["tag"] == "BODY", "Keyboard walk did not start at the document entry")
        trace = []
        for _ in range(28):
            self.key("Tab")
            state = self.focus_state(selector)
            require(state, "Tab did not give a measurable focus state")
            trace.append(dict(key="Tab", **state))
            if len(trace) == 1:
                require(state["label"] == "跳到主要内容" and visible(state), "Entry skip link focus was not visible")
            if state["match"]:
                break
        require(trace[-1]["match"], "Keyboard did not reach the intended control from the page entry")
        self.key("Tab", shift=True)
        back = self.focus_state(selector)
        trace.append(dict(key="Shift+Tab", **back))
        self.key("Tab")
        target = self.focus_state(selector)
        trace.append(dict(key="Tab", **target))
        self.log(event="keyboard-trace", case=case, role=self.role, browser_zoom=2, viewport=self.viewport,
                 entry=entry, steps=trace)
        require(not back["match"] and visible(back) and target["match"] and visible(target),
                "Reverse/forward keyboard focus was incorrect or invisible")
        if action:
            require(target["height"] >= 44 and target["width"] >= 44 and target["centerHit"],
                    "Rendered 44 CSS px action target is clipped or has insufficient clickable area")

    def capture(self, filename):
        image = self.browser.call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
        (self.out / filename).write_bytes(b64decode(image["data"]))
        return filename

    def focus_and_filter(self):
        browser = self.browser
        require(browser.evaluate("!document.querySelector('#catalog-controls').hidden"), "Local filter did not start")
        browser.evaluate("document.querySelector('#catalog-term').focus()")
        for event in ("keyDown", "keyUp"):
            browser.call("Input.dispatchKeyEvent", type=event, key="Tab", code="Tab", windowsVirtualKeyCode=9)
        require(browser.evaluate("""document.activeElement.id === 'catalog-status' &&
                    getComputedStyle(document.activeElement).outlineStyle === 'solid'"""), "Keyboard focus was not visible")
        count = len(self.requests)
        require(browser.evaluate("""(() => {
             const s=document.querySelector('#catalog-status'); s.value='disabled';
             s.dispatchEvent(new Event('change')); return document.querySelectorAll('tbody tr:not([hidden])').length === 1;
          })()"""), "Local status filter incorrect")
        require(browser.evaluate("""(() => {
             const t=document.querySelector('#catalog-term'); t.value='no-match-fixture';
             t.dispatchEvent(new Event('input')); return !document.querySelector('#catalog-no-match').hidden;
          })()"""), "Local no-match branch missing")
        browser.click("#catalog-clear")
        require(browser.evaluate("document.querySelectorAll('tbody tr:not([hidden])').length === 3"),
                "Clearing local filter did not restore rows")
        require(len(self.requests) == count, "Local filter unexpectedly requested the server")
        self.log(case="catalog-keyboard-filter", role=self.role, viewport=self.viewport, requests=[])


class Command(BaseCommand):
    help = "Record UI Chrome evidence against only the already prepared isolated PostgreSQL database."

    def add_arguments(self, parser):
        parser.add_argument("--evidence-dir", required=True, type=Path)
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument("--preview", action="store_true", help="Use guarded loopback fixtures for manual browsing")
        mode.add_argument("--polish", action="store_true", help="Retest and capture only the visually adjusted pages")
        mode.add_argument("--mobile-table", action="store_true", help="Capture the manager reservation table at three widths")
        mode.add_argument("--review-fixes", action="store_true", help="Capture native Chrome zoom and teacher submission evidence")

    def handle(self, *args, **options):
        if options["preview"]:
            with override_settings(SESSION_COOKIE_NAME="lab_ui_preview_session", CSRF_COOKIE_NAME="lab_ui_preview_csrf"):
                return self.run_ui(options)
        return self.run_ui(options)

    def run_ui(self, options):
        require(settings.LAB_BOOKING_DB_MODE == "test" and list(connections) == ["default"],
                "UI evidence requires the guarded test database")
        preview = options["preview"]
        polish = options["polish"]
        mobile_table = options["mobile_table"]
        review_fixes = options["review_fixes"]
        out = options["evidence_dir"]
        connection = connections["default"]
        runner = IsolatedPostgresRunner(verbosity=0, parallel=1, keepdb=True)
        ident = target(connection)
        require(query(connection, "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
                      "AND backend_type = 'client backend' AND pid <> pg_backend_pid()") == (0,),
                "The prebuilt test database must be exclusive")
        runner.setup_databases(aliases={"default": True})
        before = database_snapshot(connection, runner)
        require(len(before["schema"][1]) == 19 and all(r["count"] == 0 for r in before["rows"].values()),
                "The expected isolated baseline was not empty or migrated")
        prefix = f"UI-{uuid4().hex[:8]}-"
        users = {}
        requests = []
        out.mkdir(exist_ok=True)
        with (out / "chrome.jsonl").open("x", encoding="utf-8") as evidence:
            def log(**record):
                evidence.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
                evidence.flush()

            log(event="isolated-before", database=ident[:-1], snapshot=before)
            try:
                password = token_urlsafe(24)
                for role in ("student", "teacher", "admin"):
                    users[role] = get_user_model().objects.create_user(username=prefix + role, password=password, role=role)
                app = get_wsgi_application()
                known_templates = BASELINE_TEMPLATES | UI_TEMPLATES
                current = ContextVar("ui_request_templates", default=None)
                old_render = Template._render

                def track_render(template, context):
                    name = template.origin.template_name
                    rendered = current.get()
                    if rendered is not None and name in known_templates:
                        rendered.add(name)
                    return old_render(template, context)

                def track_request(environ, start_response):
                    rendered = set()
                    url = environ["PATH_INFO"]
                    method = environ["REQUEST_METHOD"]
                    try:
                        name = resolve(url).url_name
                    except Resolver404:
                        name = None
                    if preview and method not in {"GET", "HEAD"} and not (
                        method == "POST" and name in {"login", "logout"}
                    ):
                        body = "这是隔离浏览预览。请返回上一页，业务提交不会执行。".encode("utf-8")
                        start_response("403 Forbidden", [
                            ("Content-Type", "text/plain; charset=utf-8"),
                            ("Content-Length", str(len(body))),
                            ("Cache-Control", "no-store"),
                        ])
                        return [body]

                    def responding(status, headers, exc_info=None):
                        public_headers = {key.lower(): value for key, value in headers
                                          if key.lower() in {"allow", "cache-control", "content-type"}}
                        requests.append(dict(method=environ["REQUEST_METHOD"], path=url, route=name,
                                             query=environ["QUERY_STRING"],
                                             status=int(status.split()[0]), templates=sorted(rendered),
                                             headers=public_headers))
                        return start_response(status, headers, exc_info)
                    token = current.set(rendered)
                    try:
                        return app(environ, responding)
                    finally:
                        current.reset(token)

                with make_server(HOST, 0, track_request, server_class=ThreadedServer, handler_class=UiHandler) as server:
                    tour = Walkthrough(f"http://{HOST}:{server.server_port}", requests, log, out)
                    log(event="loopback-ready", pid=getpid(), origin=tour.base)
                    thread = Thread(target=server.serve_forever, daemon=True, name="ui-loopback")
                    thread.start()
                    try:
                        with patch.object(Template, "_render", track_render):
                            if preview:
                                self.preview(tour, users, prefix, password)
                            elif review_fixes:
                                self.walk_review_fixes(tour, users, prefix, password)
                            elif polish:
                                self.walk_polish(tour, users, prefix, password)
                            elif mobile_table:
                                self.walk_mobile_table(tour, users, prefix, password)
                            else:
                                self.walk(tour, users, prefix, password)
                    finally:
                        server.shutdown()
                        thread.join(10)
                        require(not thread.is_alive(), "UI loopback server did not stop")
                log(event="loopback-stopped", pid=getpid())
                if not preview:
                    seen = set().union(*(set(req["templates"]) for req in requests))
                    routes = {r["route"] for r in requests if r["route"]}
                    declared_routes = {r.name for r in get_resolver().url_patterns}
                    log(event="coverage", scope="review-fixes" if review_fixes else "mobile-table" if mobile_table
                        else "polish" if polish else "full",
                        baseline_templates=sorted(seen & BASELINE_TEMPLATES),
                        templates=sorted(seen), missing_templates=sorted(known_templates - seen), routes=sorted(routes),
                        missing_routes=sorted(declared_routes - routes))
                    if review_fixes:
                        require({"equipment-detail", "equipment-status", "admin-reservation-list",
                                 "admin-reservation-detail", "admin-reservation-cancel", "reservation-submit",
                                 "reservation-result"} <= routes and
                                {"equipment/detail.html", "reservations/admin_list.html", "reservations/admin_detail.html",
                                 "reservations/form.html", "reservations/result.html"} <= seen,
                                "Review-fix route/template coverage incomplete")
                    elif mobile_table:
                        require("admin-reservation-list" in routes and
                                {"reservations/admin_list.html", "ui/_styles.html"} <= seen,
                                "Management table coverage incomplete")
                    elif polish:
                        required = {"accounts/login.html", "equipment/detail.html", "reservations/occupancy.html",
                                    "reservations/admin_list.html", "reservations/list.html", "ui/_styles.html"}
                        require(required <= seen, "Focused template coverage incomplete")
                    else:
                        require(len(declared_routes) == 19 and routes == declared_routes and known_templates == seen,
                                "Route/template coverage incomplete")
            finally:
                try:
                    with transaction.atomic():
                        user_ids = [u.pk for u in users.values()]
                        dev_ids = list(Equipment.objects.filter(number__startswith=prefix).values_list("pk", flat=True))
                        bookings = Reservation.objects.filter(equipment_id__in=dev_ids, applicant_id__in=user_ids)
                        OperationHistory.objects.filter(
                            Q(reservation_id__in=bookings.values("pk")) | Q(equipment_id__in=dev_ids)
                        ).delete()
                        bookings.delete()
                        Equipment.objects.filter(pk__in=dev_ids).delete()
                        for session in Session.objects.iterator():
                            if session.get_decoded().get("_auth_user_id") in {str(i) for i in user_ids}:
                                Session.objects.filter(pk=session.pk).delete()
                        get_user_model().objects.filter(pk__in=user_ids).delete()
                finally:
                    after = database_snapshot(connection, runner)
                    log(event="isolated-after", cleanup=after == before, snapshot=after)
                    require(after == before, "Isolated UI baseline changed; inspect the evidence before rerun")
        marker = ("UI_PREVIEW_CLEANUP_OK" if preview else "UI_REVIEW_FIXES_CHROME_OK" if review_fixes else
                  "UI_MOBILE_TABLE_CHROME_OK" if mobile_table else
                  "UI_POLISH_CHROME_OK" if polish else
                  "UI_CHROME_OK routes=19 templates=25 total_templates=36")
        self.stdout.write(marker)

    def sample(self, users, prefix):
        equipment = Equipment.objects.create(
            number=prefix + "camera", name="相机与图像采集设备", category="共享实验设备",
            location="隔离预览场地", description="供浏览预览使用。\n此设备不是正式业务数据。",
        )
        for key, label, status in (
            ("service", "设备维修样本", EquipmentStatus.MAINTENANCE),
            ("disabled", "设备停用样本", EquipmentStatus.DISABLED),
        ):
            Equipment.objects.create(number=prefix + key, name=label, category="共享实验设备",
                                     location="隔离预览场地", status=status)
        date = timezone.localtime().replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        for role, hour, status in (
            ("student", 0, ReservationStatus.PENDING), ("teacher", 2, ReservationStatus.APPROVED)
        ):
            start = date + timedelta(hours=hour)
            Reservation.objects.create(applicant=users[role], equipment=equipment, start_at=start,
                                       end_at=start + timedelta(hours=1), status=status, applied_at=timezone.now())
        return equipment, date

    def preview(self, tour, users, prefix, password):
        """Keep credentials at the interactive terminal, out of the evidence log."""
        _, date = self.sample(users, prefix)
        self.stdout.write(f"在 Chrome 无痕窗口打开 {tour.base}{path('login')}")
        self.stdout.write("临时账号：" + "，".join(f"{user.get_role_display()} {user.username}" for user in users.values()))
        self.stdout.write(f"本次临时密码（请勿保存或分享）：{password}")
        self.stdout.write(f"占用查询示例日期（北京时间）：{date.date().isoformat()}")
        try:
            input("浏览结束后回到本窗口按 Enter，停止服务并核验隔离夹具清理。")
        except (EOFError, KeyboardInterrupt):
            pass

    def native_zoom(self, client, tour):
        # The browser's temporary profile owns this setting. Do not emulate display metrics,
        # set CSS zoom, or change the visual viewport scale for the 200% walk.
        measure = "({screen:[outerWidth,outerHeight], layout:[innerWidth,innerHeight]," \
                  " dpr:devicePixelRatio, visualScale:visualViewport.scale})"
        before = client.evaluate(measure)
        client.call("Page.navigate", url="chrome://settings/appearance")
        poll(lambda: client.evaluate("location.origin === 'chrome://settings' && "
                                     "typeof chrome.settingsPrivate?.setDefaultZoom === 'function'"),
             "native Chrome Page zoom setting")
        response = client.call("Runtime.evaluate", awaitPromise=True, returnByValue=True, expression="""
          new Promise(resolve => chrome.settingsPrivate.getDefaultZoom(previous =>
            chrome.settingsPrivate.setDefaultZoom(2, () =>
              chrome.settingsPrivate.getDefaultZoom(current => resolve({previous, current})))))
        """)
        preference = response.get("result", {}).get("value")
        require(preference == {"previous": 1, "current": 2}, "Native Chrome Page zoom was not set to 200%")
        client.call("Page.navigate", url=tour.base + path("login"))
        after = poll(lambda: client.evaluate(
            f"location.origin === {json.dumps(tour.base)} && document.readyState === 'complete' && ({measure})"
        ), "native-zoom local page")
        require(before["dpr"] and abs(after["dpr"] / before["dpr"] - 2) < .01 and
                abs(after["layout"][0] * 2 - before["layout"][0]) <= 2 and
                before["screen"] == after["screen"] and after["visualScale"] == 1,
                "200% native browser zoom did not reflow at a fixed window size")
        tour.log(event="native-page-zoom", role="admin", mechanism="Chrome Settings Page zoom",
                 preference=preference, before=before, after=after)

    def walk_review_fixes(self, tour, users, prefix, password):
        equipment, start = self.sample(users, prefix)
        end = start + timedelta(hours=1)
        # Use a third independent hour. The original student and approved teacher samples remain intact.
        start, end = start + timedelta(hours=4), end + timedelta(hours=4)
        detail, submit = (path(name, equipment.pk) for name in ("equipment-detail", "reservation-submit"))

        with chrome() as client:
            tour.start(client, "teacher", 1280, 800)
            tour.login(users["teacher"], password)
            tour.go("teacher-detail", detail, snap=True)
            tour.run_step("teacher-application", submit, 200,
                          lambda: client.click("main a[href=" + json.dumps(submit) + "]"), snap=True)
            tour.submit("teacher-created", submit, 201, post=(submit, 201), text="申请已提交，当前待审核。", snap=True,
                        values={"start_at": start.strftime("%Y-%m-%dT%H:%M"),
                                "end_at": end.strftime("%Y-%m-%dT%H:%M")})
            row = Reservation.objects.get(applicant=users["teacher"], equipment=equipment, start_at=start)
            require(row.status == ReservationStatus.PENDING and row.end_at == end,
                    "Teacher submission did not persist this exact interval and state")
            expected = {
                "记录编号": str(row.pk), "设备": f"{equipment.number} · {equipment.name}",
                "时段（北京时间）": f"{start:%Y-%m-%d %H:%M} 至 {end:%Y-%m-%d %H:%M}", "提交时状态": "待审核",
            }
            facts = client.evaluate("""Object.fromEntries([...document.querySelectorAll('main .facts dt')].map(
                dt => [dt.innerText.trim(), dt.nextElementSibling.innerText.trim()]))""")
            require(facts == expected, "The teacher's HTTP 201 page lacks the full rendered booking facts")
            tour.log(event="teacher-201-facts", role="teacher", reservation_id=row.pk, equipment_id=equipment.pk,
                     equipment_number=equipment.number, start_beijing=start.isoformat(), end_beijing=end.isoformat(),
                     http=201, method="POST", rendered=facts)
            result = path("reservation-result", row.pk)
            tour.run_step("teacher-own-result", result, 200, lambda: client.click(
                "main a[href=" + json.dumps(result) + "]"), text="待审核", snap=True)
            require(client.evaluate("document.querySelector('main .facts dd').innerText.trim()") == str(row.pk),
                    "The result link did not show the teacher's newly submitted reservation")
            tour.logout()

        with chrome() as client:
            self.native_zoom(client, tour)
            tour.start(client, "admin", native=True)
            tour.login(users["admin"], password)
            status = path("equipment-status", equipment.pk)
            tour.go("zoom-equipment-detail", detail)
            tour.keyboard_target("equipment-status-link", "main a[href=" + json.dumps(status) + "]", action=True)
            tour.log(event="keyboard-screenshot", case="equipment-status-link", browser_zoom=2,
                     screenshot=tour.capture("admin-zoom-200-equipment-status-focus.png"))
            tour.run_step("zoom-equipment-confirm", status, 200, lambda: tour.key("Enter"),
                          text="确认变更设备状态", snap=True)

            tour.go("zoom-reservation-list", path("admin-reservation-list"))
            tour.keyboard_target("reservation-table", ".table-scroll")
            scroll = """(() => {
              const e=document.querySelector('.table-scroll');
              return {local:e.scrollLeft, width:e.clientWidth, content:e.scrollWidth,
                      page:document.scrollingElement.scrollLeft, focused:document.activeElement===e,
                      hint:!!document.getElementById('management-scroll-hint').getClientRects().length};
            })()"""
            initial = client.evaluate(scroll)
            for _ in range(3):
                tour.key("ArrowRight")
            def moved():
                state = client.evaluate(scroll)
                if state["local"] > initial["local"]:
                    return state
            final = poll(moved, "keyboard horizontal table scrolling")
            require(final["focused"] and final["hint"] and final["content"] > final["width"] and
                    initial["page"] == final["page"] == 0, "Scroll escaped the table or the visible hint was lost")
            tour.log(event="keyboard-table-scroll", case="reservation-table", browser_zoom=2, key="ArrowRight",
                     before=initial, after=final, screenshot=tour.capture("admin-zoom-200-table-keyboard-scroll.png"))
            admin_detail = path("admin-reservation-detail", row.pk)
            self.follow_table_detail(tour, admin_detail)
            cancel = path("admin-reservation-cancel", row.pk)
            tour.keyboard_target("admin-cancel-link", "main a[href=" + json.dumps(cancel) + "]", action=True)
            tour.log(event="keyboard-screenshot", case="admin-cancel-link", browser_zoom=2,
                     screenshot=tour.capture("admin-zoom-200-cancel-focus.png"))
            tour.run_step("zoom-admin-cancel-confirm", cancel, 200, lambda: tour.key("Enter"),
                          text="确认取消预约", snap=True)
            row.refresh_from_db()
            equipment.refresh_from_db()
            require(row.status == ReservationStatus.PENDING and equipment.status == EquipmentStatus.AVAILABLE,
                    "Opening a confirmation changed the reservation or equipment")
            tour.logout()

    def follow_table_detail(self, tour, url):
        selector = "main .management-grid a[href=" + json.dumps(url) + "]"
        for tab_count in range(1, 16):
            tour.key("Tab")
            state = tour.focus_state(selector)
            if state["match"]:
                break
        require(state["match"] and state["focusVisible"] and state["outline"][0] == "solid",
                "Keyboard could not reach the intended reservation detail from the table")
        tour.log(event="keyboard-table-detail", tab_count=tab_count, result=state, browser_zoom=2,
                 screenshot=tour.capture("admin-zoom-200-table-detail-focus.png"))
        tour.run_step("zoom-reservation-detail", url, 200, lambda: tour.key("Enter"))

    def walk_polish(self, tour, users, prefix, password):
        equipment, date = self.sample(users, prefix)
        login, detail, occupancy, own, admin = (
            path("login"), path("equipment-detail", equipment.pk), path("equipment-occupancy", equipment.pk),
            path("reservation-list"), path("admin-reservation-list"),
        )
        day = date.date().isoformat()

        def check_labels(browser):
            require(browser.evaluate("""(() => {
              const p = document.querySelector('input[type=password]');
              return p?.name === 'password' && p.labels.length === 1 &&
                     p.labels[0].textContent.trim() === '密码' &&
                     document.querySelector('main form').method === 'post';
            })()"""), "Login password label is not associated with its field")

        def check_scroll(browser):
            require(browser.evaluate("""(() => {
              const table = document.querySelector('.table-scroll');
              const hint = document.getElementById(table.getAttribute('aria-describedby'));
              if (!hint?.getClientRects().length || !hint.textContent.includes('左右滑动')) return false;
              table.scrollLeft = 90;
              const result = table.scrollWidth > table.clientWidth && table.scrollLeft > 0;
              table.scrollLeft = 0;
              return result;
            })()"""), "Narrow table hint or local horizontal scrolling failed")

        def check_date_row(browser):
            require(browser.evaluate("""(() => {
              const input = document.querySelector('main input[type=date]').getBoundingClientRect();
              const button = document.querySelector('main form button').getBoundingClientRect();
              return Math.abs(button.bottom - input.bottom) <= 2 ||
                     (button.top >= input.bottom + 6 && Math.abs(button.left - input.left) <= 2);
            })()"""), "Date toolbar control and button are not aligned")

        with chrome() as client:
            tour.start(client, "student", 1440, 900)
            tour.go("polish-login", login, snap=True)
            check_labels(client)
            tour.submit("polish-login-error", login, values={"username": users["student"].username, "password": "invalid"},
                        post=(login, 200), snap=True)
            require(client.evaluate("!!document.querySelector('main .errorlist')"), "Login error disappeared")
            tour.login(users["student"], password)
            tour.go("polish-detail", detail, snap=True)
            require(client.evaluate("""(() => {
              const field = document.querySelector('main input[type=date]').getBoundingClientRect();
              const button = document.querySelector('main form button').getBoundingClientRect();
              return button.top - field.bottom >= 8;
            })()"""), "Device detail date field is touching the submit button")
            tour.submit("polish-occupancy", occupancy + "?date=" + day, values={"date": day}, snap=True)
            check_date_row(client)
            tour.go("polish-own-list", own, text="待审核", snap=True)
            tour.dimensions(390, 844)
            tour.go("polish-mobile-detail", detail, snap=True)
            tour.go("polish-mobile-occupancy", occupancy + "?date=" + day, snap=True)
            check_date_row(client)
            tour.go("polish-mobile-own-list", own, snap=True)
            check_scroll(client)
            tour.logout()
            tour.go("polish-mobile-login", login, snap=True)
            check_labels(client)

        with chrome() as client:
            tour.start(client, "teacher", 1280, 800)
            tour.login(users["teacher"], password)
            tour.go("polish-teacher-own-list", own, text="已批准", snap=True)
            tour.logout()

        with chrome() as client:
            tour.start(client, "admin", 1280, 800)
            tour.login(users["admin"], password)
            tour.go("polish-admin-list", admin, text="设备当前状态", snap=True)
            require(client.evaluate("""(() => {
              const table = document.querySelector('main .management-grid');
              return [...table.querySelectorAll('thead th:nth-child(6), thead th:nth-child(7), tbody td:nth-child(5)')]
                .every(el => getComputedStyle(el).whiteSpace === 'nowrap');
            })()"""), "Management status headings or timestamps still break mid-value")
            filtered = admin + "?equipment=" + equipment.number
            tour.submit("polish-affected-list", filtered, values={"equipment": equipment.number},
                        text="受影响预约", snap=True)
            tour.dimensions(390, 844)
            tour.go("polish-mobile-admin-list", admin, snap=True)
            check_scroll(client)
            tour.logout()

    def walk_mobile_table(self, tour, users, prefix, password):
        equipment, _ = self.sample(users, prefix)
        login, admin = path("login"), path("admin-reservation-list")
        with chrome() as client:
            tour.start(client, "admin", 1440, 900)
            tour.go("table-login", login)
            tour.submit("table-identity", path("identity"),
                        values={"username": users["admin"].username, "password": password}, post=(login, 302))
            for width, height in ((1440, 900), (1280, 800), (390, 844)):
                tour.dimensions(width, height)
                tour.go("mobile-table-list", admin, text="预约管理", snap=True)
                layout = client.evaluate("""(() => {
                  const table = document.querySelector('main .management-grid');
                  const region = table.closest('.table-scroll');
                  const hint = document.getElementById(region.getAttribute('aria-describedby'));
                  const row = table.tBodies[0].rows[0];
                  const widths = [row.cells[1], row.cells[2]].map(el => el.getBoundingClientRect().width);
                  const minimums = [row.cells[1], row.cells[2]].map(el => getComputedStyle(el).minInlineSize);
                  const range = document.createRange();
                  range.selectNodeContents(row.cells[1]);
                  const accountLines = new Set(Array.from(range.getClientRects(), rect => Math.round(rect.top))).size;
                  region.scrollLeft = 100;
                  const moved = region.scrollLeft > 0;
                  region.scrollLeft = 0;
                  return {widths, minimums, accountLines, moved, hint: !!hint.getClientRects().length};
                })()""")
                tour.log(event="management-grid-layout", viewport=[width, height], layout=layout)
                if width == 390:
                    require(layout["widths"][0] >= 159.5 and layout["widths"][1] >= 223.5 and
                            0 < layout["accountLines"] <= 2 and layout["hint"] and layout["moved"],
                            "Narrow admin table is still squeezed or cannot scroll")
                    require(client.evaluate("""(() => {
                      const table = document.querySelector('.management-grid');
                      const region = table.closest('.table-scroll');
                      const device = table.tBodies[0].rows[0].cells[2];
                      region.scrollLeft += device.getBoundingClientRect().left -
                                           region.getBoundingClientRect().left - region.clientLeft;
                      return region.scrollLeft > 0;
                    })()"""), "Could not bring the device column into view")
                    screenshot = "admin-mobile-table-device-column-390x844.png"
                    image = client.call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
                    (tour.out / screenshot).write_bytes(b64decode(image["data"]))
                    tour.log(event="mobile-device-column-visible", viewport=[width, height], screenshot=screenshot)
                else:
                    require(not layout["hint"] and layout["minimums"] != ["160px", "224px"],
                            "Mobile-only styling affected the desktop table")
                table_text = client.evaluate("document.querySelector('.management-grid tbody').innerText")
                require(isinstance(table_text, str) and all(
                            value in table_text for value in
                            (equipment.number, users["student"].username, users["teacher"].username)),
                        "The full account names or device number are missing")
                if width == 1280:
                    tour.submit("mobile-table-filtered", admin + "?equipment=" + equipment.number,
                                values={"equipment": equipment.number}, text="受影响预约", snap=True)
            tour.logout()

    def walk(self, tour, users, prefix, password):
        cat = path("equipment-catalog")
        own = path("reservation-list")
        admin = path("admin-reservation-list")
        equipment = {}
        tomorrow = timezone.localtime().replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        yesterday = tomorrow - timedelta(days=2)
        details = {"category": "共享实验设备", "location": "隔离测试场地"}

        def booking(role, *, start=tomorrow, status=ReservationStatus.PENDING, device=None):
            return Reservation.objects.create(applicant=users[role], equipment=device or equipment["camera"],
                                              start_at=start, end_at=start + timedelta(hours=1),
                                              status=status, applied_at=timezone.now())

        with chrome() as client:
            tour.start(client, "student")
            tour.go("unmapped", "/ui-missing-page/", 404, text="未找到页面", snap=True)
            tour.go("csrf-source", path("login"))
            client.evaluate("document.querySelector('[name=csrfmiddlewaretoken]').remove()")
            tour.submit("csrf-block", path("login"), 403,
                        values={"username": users["student"].username, "password": "invalid"},
                        post=(path("login"), 403), text="表单安全验证未通过", snap=True)
            tour.go("login-invalid", path("login"))
            tour.submit("invalid-credentials", path("login"), values={"username": users["student"].username, "password": "invalid"},
                        post=(path("login"), 200))
            tour.login(users["student"], password, snap=True)
            tour.go("empty-catalog", cat, text="暂无设备")
            tour.go("empty-own", own, text="暂无本人预约记录")
            for key, state, title in (("camera", EquipmentStatus.AVAILABLE, "相机与图像采集设备"),
                                      ("service", EquipmentStatus.MAINTENANCE, "维修状态测试设备"),
                                      ("disabled", EquipmentStatus.DISABLED, "停用状态测试设备")):
                equipment[key] = Equipment.objects.create(number=prefix + key, status=state, name=title,
                    description="此说明仅用于隔离界面验证。\n第二行  保留  空格及符号 <验证>。", **details)
            device = equipment["camera"]
            booking("teacher", start=yesterday, status=ReservationStatus.APPROVED)
            booking("teacher")
            tour.go("catalog", cat, snap=True)
            tour.focus_and_filter()
            missing = device.pk + 100000
            tour.go("equipment-missing", path("equipment-detail", missing), 404, text="设备不存在")
            detail, occ, reserve = (path(name, device.pk) for name in ("equipment-detail", "equipment-occupancy", "reservation-submit"))
            with patch.object(equipment_views, "get_equipment_detail", side_effect=BadRequest("isolated UI fault")):
                tour.go("framework-bad-request", detail, 400, text="请求格式无效")
            with patch.object(equipment_views, "get_equipment_detail", side_effect=RuntimeError("isolated UI fault")):
                tour.go("framework-failure", detail, 500, text="系统暂时无法处理请求", snap=True)
            tour.go("equipment-detail", detail, snap=True)
            require(client.evaluate("""(() => {
                const d=document.querySelector('#equipment-description');
                return getComputedStyle(d).whiteSpace==='pre-wrap' && d.innerText.includes('第二行  保留') && !d.children.length;
            })()"""), "Equipment description lost literal multiline text")
            day = tomorrow.date().isoformat()
            tour.submit("occupancy", occ + "?date=" + day, values={"date": day}, text="待审核（未开始）", snap=True)
            tour.go("occupancy-history", occ + "?date=" + yesterday.date().isoformat(), text="历史预约区间", snap=True)
            tour.go("occupancy-invalid", occ + "?date=bad", 400, text="请输入有效日期")
            tour.go("reserve", reserve, snap=True)
            hours = lambda start: {"start_at": start.strftime("%Y-%m-%dT%H:%M"),
                                   "end_at": (start + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M")}
            tour.submit("conflict", reserve, 409, values=hours(tomorrow), post=(reserve, 409), text="有效预约冲突", snap=True)
            tour.submit("submitted", reserve, 201, values=hours(tomorrow + timedelta(hours=2)), post=(reserve, 201),
                        text="申请已提交", snap=True)
            row = Reservation.objects.get(applicant=users["student"], equipment=device)
            tour.go("own-detail", path("reservation-result", row.pk), text="预约状态", snap=True)
            tour.go("own-list", own, text="待审核", snap=True)
            tour.dimensions(390, 844)
            tour.go("mobile-own-list", own, snap=True)
            tour.go("mobile-reserve", reserve, snap=True)
            tour.go("mobile-occupancy", occ + "?date=" + day, snap=True)
            tour.logout()

        with chrome() as client:
            tour.start(client, "teacher", 1280, 800)
            tour.login(users["teacher"], password)
            tour.go("teacher-forbidden-equipment", path("equipment-create"), 403, text="没有访问权限")
            teacher_row = Reservation.objects.get(applicant=users["teacher"], start_at=tomorrow)
            tour.go("teacher-catalog", cat)
            tour.go("teacher-occupancy", occ + "?date=" + day)
            tour.go("teacher-own", own)
            cancel = path("reservation-cancel", teacher_row.pk)
            tour.go("own-cancel-confirm", cancel, text="不取消", snap=True)
            tour.run_step("own-cancel-abandon", path("reservation-result", teacher_row.pk), 200,
                          lambda: client.click("main a[href=" + json.dumps(path("reservation-result", teacher_row.pk)) + "]"))
            teacher_row.refresh_from_db()
            require(teacher_row.status == ReservationStatus.PENDING, "Abandon changed the booking")
            tour.go("own-cancel-confirm-again", cancel)
            tour.submit("own-cancel-done", cancel, post=(cancel, 200), text="预约已取消", snap=True)
            tour.go("teacher-forbidden", admin, 403, text="无权查询管理员预约记录")
            tour.logout()

        with chrome() as client:
            tour.start(client, "admin", 1280, 800)
            tour.login(users["admin"], password)
            tour.go("admin-detail-equipment", detail, text="筛选此设备的受影响预约")
            create = path("equipment-create")
            tour.go("equipment-new", create, snap=True)
            tour.submit("equipment-created", create, 201, values={"number": prefix + "new", "name": "验证用设备",
                        "description": "安全隔离样本", **details}, post=(create, 201), text="设备已新增", snap=True)
            new = Equipment.objects.get(number=prefix + "new")
            edit, new_detail = path("equipment-edit", new.pk), path("equipment-detail", new.pk)
            tour.go("equipment-edit", edit, snap=True)
            with patch.object(equipment_views, "edit_equipment", side_effect=equipment_views.EquipmentEditUnknown):
                tour.submit("equipment-edit-unknown", edit, 503, values={"name": "已编辑的验证设备"},
                            post=(edit, 503), text="待核查", snap=True)
            tour.go("equipment-edit-reopen", edit)
            tour.submit("equipment-edited", new_detail, values={"name": "已编辑的验证设备"},
                        post=(edit, 302), text="已编辑的验证设备")
            tour.go("admin-list", admin, snap=True)
            filter_url = admin + "?equipment=" + device.number
            tour.submit("affected-list", filter_url, values={"equipment": device.number}, text="受影响预约", snap=True)
            tour.go("admin-filter-empty", admin + "?equipment=" + new.number, text="未找到符合筛选条件的预约")
            approval = path("admin-reservation-approve", row.pk)
            method = tour.go("approve-method", approval, 405, text="不支持此请求方式")
            require(method["headers"].get("allow") == "POST", "Approval method contract changed")
            tour.go("admin-approval-detail", path("admin-reservation-detail", row.pk), text="待审核")
            tour.submit("admin-approved", approval, form="main form[action=" + json.dumps(approval) + "]",
                        post=(approval, 200), text="预约已批准", snap=True)
            case = booking("student", start=tomorrow + timedelta(hours=4), device=new)
            reject = path("admin-reservation-reject", case.pk)
            rejected_detail = path("admin-reservation-detail", case.pk)
            reason_form = "main form[action=" + json.dumps(reject) + "]"
            tour.go("admin-reject-detail", rejected_detail)
            tour.submit("admin-reject-invalid", reject, 400, form=reason_form, values={"reason": "   "},
                        post=(reject, 400), text="请输入拒绝原因", snap=True)
            tour.submit("admin-rejected", rejected_detail, form=reason_form, values={"reason": "隔离验证：时段需求调整"},
                        post=(reject, 302), text="已拒绝", snap=True)
            admin_cancel = path("admin-reservation-cancel", row.pk) + "?equipment=" + device.number
            tour.go("admin-cancel-confirm", admin_cancel, text="取消原因对申请人可见", snap=True)
            with patch.object(reservation_views, "cancel_admin_reservation", side_effect=reservation_views.ReservationUnknown):
                tour.submit("admin-cancel-unknown", admin_cancel, 503, values={"reason": "隔离验证原因"},
                            post=(admin_cancel, 503), text="待核查", snap=True)
                require(client.evaluate("!document.querySelector('main form')"), "Unknown result made a repeat form available")
            tour.go("admin-cancel-reopen-for-success-case", admin_cancel)
            tour.submit("admin-cancelled", admin_cancel, values={"reason": "隔离验证：管理员取消"},
                        post=(admin_cancel, 200), text="预约已取消", snap=True)
            status, history = (path(name, device.pk) for name in ("equipment-status", "equipment-history"))
            tour.go("equipment-empty-history", history, text="暂无设备状态变更记录")
            tour.go("status-bad-query", status + "?invalid=1", 400, text="设备状态请求格式无效")
            tour.go("status-confirm", status, text="不会自动处理已有预约", snap=True)
            tour.submit("status-changed", status, values={"status": EquipmentStatus.MAINTENANCE},
                        post=(status, 200), text="状态已从", snap=True)
            tour.go("status-history", history, text="判定时刻", snap=True)
            tour.dimensions(390, 844)
            tour.go("mobile-admin-list", admin, snap=True)
            require(client.evaluate("""(() => {
                const table=document.querySelector('.table-scroll'); table.scrollLeft=90;
                return table.scrollWidth>table.clientWidth && table.scrollLeft>0;
            })()"""), "Mobile table did not scroll locally")
            tour.go("mobile-equipment-status", status, snap=True)
            tour.go("mobile-detail", detail, snap=True)
            tour.dimensions(320, 720)
            tour.go("small-admin-history", history)
            tour.logout()
