"""Tests fuer das Xeneon-Edge-Widget: Schluesselrechte, Datenumfang, Paket und die beiden Adressen des Servers."""
import datetime
import io
import json
import re
import threading
import types
import urllib.error
import urllib.request
import zipfile

import auth
import server
import xeneon


def deps(**extra):
    base = {
        "live_data": lambda: {"live": [
            {"sessionId": "b", "name": "ruht", "status": "idle", "cwd": "/root/geheim", "updatedAt": 9, "action": None, "context": 5, "pid": 1},
            {"sessionId": "a", "name": "arbeitet", "status": "busy", "cwd": "/root", "updatedAt": 1, "action": "Edit x.py", "context": 7, "pid": 2}], "spare": 0},
        "usage_data": lambda: {"fetched": 1, "limits": [{"kind": "session", "percent": 40, "resets_at": "2026-12-23T20:00:00+00:00", "x": 1}, {"kind": "other", "percent": 1, "resets_at": "x"}]},
        "system_data": lambda: {"load": (1.0, 0, 0), "cpus": 4, "mem_total": 100, "mem_available": 25, "disk_total": 200, "disk_used": 50, "uptime": 60, "top": [["1", "2", "3", "geheim"]]},
        "sessions_data": lambda: {"daily": []}, "costs_data": lambda: {"daily": []}}
    return types.SimpleNamespace(**{**base, **extra})


def test_payload_puts_working_sessions_first_and_leaves_out_paths_and_processes():
    d = xeneon.Xeneon(deps()).data()
    assert [s["id"] for s in d["sessions"]] == ["a", "b"]
    assert d["limits"] == [{"kind": "session", "percent": 40, "resets_at": "2026-12-23T20:00:00+00:00"}]
    assert d["server"] == {"cpu": 25, "ram": 75, "disk": 25, "uptime": 60}
    assert "geheim" not in json.dumps(d)


def test_payload_works_without_limits():
    d = xeneon.Xeneon(deps(usage_data=lambda: {"fetched": None, "limits": []})).data()
    assert d["limits"] == [] and d["limits_fetched"] is None and len(d["sessions"]) == 2


def test_expensive_day_totals_are_read_once_per_minute():
    calls, now = [], [0.0]
    x = xeneon.Xeneon(deps(sessions_data=lambda: calls.append(1) or {"daily": []}), clock=lambda: now[0])
    x.data(), x.data()
    assert len(calls) == 1
    now[0] = xeneon.TODAY_SECONDS + 1
    x.data()
    assert len(calls) == 2


def test_today_shows_only_the_costs_of_today():
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    assert xeneon.Xeneon(deps(costs_data=lambda: {"daily": [("2020-01-01", 9.0), (today, 1.25)]})).data()["today"]["cost"] == 1.25
    assert xeneon.Xeneon(deps()).data()["today"]["cost"] == 0


def test_package_contains_the_domain_and_no_placeholder():
    z = zipfile.ZipFile(io.BytesIO(xeneon.package("deck.test")))
    assert {"manifest.json", "index.html", "widget.js", "icon.svg"} == set(z.namelist())
    assert json.loads(z.read("manifest.json"))["permissions"] == [{"type": "url", "domain": "deck.test", "port": 443}]
    everything = b"".join(z.read(n) for n in z.namelist()).decode()
    assert xeneon.PLACEHOLDER not in everything and "https://deck.test" in everything


def test_widget_head_is_what_the_icue_importer_accepts():
    page = zipfile.ZipFile(io.BytesIO(xeneon.package("deck.test"))).read("index.html").decode()
    head = page[:page.index("</head>")]
    assert head.startswith("<!DOCTYPE html>") and head.isascii()
    assert "<header" not in page and "<title>'Claude Deck'</title>" in head
    assert not re.search(r"data-default=\"'[^']", head)  # kein vorbelegter Schluessel


def test_key_scopes_do_not_open_each_others_data():
    a = auth.Auth("geheim")
    siri, widget = a.create_api_key(), a.create_api_key("xeneon")
    assert a.api_key_ok(siri) and not a.api_key_ok(siri, "xeneon")
    assert a.api_key_ok(widget, "xeneon") and not a.api_key_ok(widget)


def test_unknown_key_scope_is_refused():
    try:
        auth.Auth("geheim").create_api_key("alles")
    except ValueError:
        return
    raise AssertionError("scope angenommen")


def test_wrong_keys_lock_nobody_out_and_a_right_key_does_not_reset_the_login_lock():
    a = auth.Auth("geheim")
    key = a.create_api_key("xeneon")
    for _ in range(auth.MAX_FAILURES):
        a.api_key_ok("falsch", "xeneon")
        a.login("2.2.2.2", "falsch")
        assert a.api_key_ok(key, "xeneon")
    assert a.locked("2.2.2.2")


class Deck:
    """Der echte Handler auf einem freien Port, mit eigener Anmeldung statt der des Dienstes."""
    def __enter__(self):
        self.saved = server.auth, server.widget
        server.auth, server.widget = auth.Auth("geheim"), xeneon.Xeneon(deps())
        self.http = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.http.shutdown()
        self.http.server_close()
        server.auth, server.widget = self.saved

    def call(self, path, method="GET", **headers):
        request = urllib.request.Request(f"http://127.0.0.1:{self.http.server_port}{path}", method=method, headers=headers)
        opener = urllib.request.build_opener(type("NoRedirect", (urllib.request.HTTPRedirectHandler,), {"redirect_request": lambda *a: None}))
        try:
            with opener.open(request, timeout=5) as r:
                return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read()


def test_widget_address_needs_its_key_and_answers_with_cors():
    with Deck() as deck:
        key = server.auth.create_api_key("xeneon")
        status, headers, body = deck.call(xeneon.PATH, Authorization=f"Bearer {key}")
        assert status == 200 and headers["Access-Control-Allow-Origin"] == "*" and json.loads(body)["sessions"]
        assert "Access-Control-Allow-Credentials" not in headers
        status, headers, _ = deck.call(xeneon.PATH)
        assert status == 401 and headers["Access-Control-Allow-Origin"] == "*"
        assert deck.call("/api/live", Authorization=f"Bearer {key}")[0] == 401


def test_deck_key_opens_a_session_and_read_only_keys_do_not():
    with Deck() as deck:
        for scope, expected in (("deck", 200), ("xeneon", 401), ("usage", 401)):
            key = server.auth.create_api_key(scope)
            status, headers, _ = deck.call(xeneon.LOGIN, "POST", Authorization=f"Bearer {key}")
            assert status == expected and bool(headers["Set-Cookie"]) == (expected == 200), scope
            assert "Access-Control-Allow-Origin" not in headers
        assert deck.call(xeneon.LOGIN, "OPTIONS")[0] == 404


def test_widget_learns_whether_its_key_opens_the_whole_deck():
    with Deck() as deck:
        for scope in ("deck", "xeneon"):
            key = server.auth.create_api_key(scope)
            assert json.loads(deck.call(xeneon.PATH, Authorization=f"Bearer {key}")[2])["deck"] is (scope == "deck")


def test_session_from_a_key_reads_the_deck_but_cannot_touch_account_or_keys():
    with Deck() as deck:
        cookie = f"{server.COOKIE}={server.auth.login_with_key(server.auth.create_api_key('deck'))}"
        assert deck.call("/api/stepup/status", Cookie=cookie)[0] == 200
        for path in ("/api/account/totp/begin", "/api/account/password", "/api/apikey/create", "/api/apikey/revoke", "/api/push/subscribe"):
            assert deck.call(path, "POST", Cookie=cookie, **{"X-Deck": "1"})[0] == 403, path


def test_revoking_keys_ends_their_sessions_only():
    a = auth.Auth("geheim")
    widget, browser = a.login_with_key(a.create_api_key("deck")), a.login("1.1.1.1", "geheim")
    a.revoke_api_keys()
    assert not a.valid(widget) and a.valid(browser)


def test_revoking_wins_against_logins_running_at_the_same_time():
    a = auth.Auth("geheim")
    key, stop, tokens = a.create_api_key("deck"), threading.Event(), []

    def attack():
        while not stop.is_set():
            tokens.append(a.login_with_key(key))
    threads = [threading.Thread(target=attack) for _ in range(4)]
    for t in threads:
        t.start()
    while len(tokens) < 2000:
        stop.wait(0.001)
    try:
        a.revoke_api_keys()
    finally:
        stop.set()
        for t in threads:
            t.join()
    assert a.login_with_key(key) is None and not any(a.valid(t) for t in tokens if t)


def test_new_password_also_ends_the_access_of_deck_keys():
    a = auth.Auth("geheim")
    key, siri = a.create_api_key("deck"), a.create_api_key()
    a.change_password("1.1.1.1", "geheim", "", "ganz-neues-passwort")
    assert a.login_with_key(key) is None and a.api_key_ok(siri)


def test_deck_key_is_only_created_with_the_step_up():
    a = auth.Auth("geheim")
    f, saved = server.features, server.features.d.auth
    token = a.login("1.1.1.1", "geheim")
    f.d.auth = a
    try:
        try:
            f.post("/api/apikey/create", {"scope": "deck"}, "1.1.1.1", token)
            raise AssertionError("ohne Sicherheitsstufe erzeugt")
        except PermissionError:
            pass
        assert a.step_up("1.1.1.1", token, "geheim")
        assert f.post("/api/apikey/create", {"scope": "deck"}, "1.1.1.1", token)[1]["key"]
    finally:
        f.d.auth = saved


def test_shell_page_is_public_and_holds_no_data():
    with Deck() as deck:
        status, headers, body = deck.call(xeneon.SHELL)
        assert status == 200 and headers["Referrer-Policy"] == "no-referrer" and headers["Content-Security-Policy"] == "frame-ancestors 'none'"
        assert not re.search(rb"[\w-]{43}", body)
        assert b"zoom: faktor" in body and b"scale(" not in body  # scale zeichnet das Deck unscharf


def test_preflight_is_answered_only_for_the_widget_address():
    with Deck() as deck:
        status, headers, _ = deck.call(xeneon.PATH, "OPTIONS")
        assert status == 204 and headers["Access-Control-Allow-Headers"] == "Authorization"
        status, headers, _ = deck.call("/api/live", "OPTIONS")
        assert status == 404 and "Access-Control-Allow-Origin" not in headers


def test_package_download_needs_the_login():
    with Deck() as deck:
        assert deck.call(xeneon.DOWNLOAD)[0] == 303
        token = server.auth.login("9.9.9.9", "geheim")
        status, headers, body = deck.call(xeneon.DOWNLOAD, Cookie=f"{server.COOKIE}={token}")
        assert status == 200 and ".icuewidget" in headers["Content-Disposition"] and zipfile.is_zipfile(io.BytesIO(body))
