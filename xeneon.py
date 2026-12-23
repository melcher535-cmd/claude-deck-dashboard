"""Widget fuer den Corsair Xeneon Edge: Daten fuer das Widget und das fertige iCUE-Paket.
Die Quelldateien liegen in xeneon-widget/ und enthalten nur einen Platzhalter statt der echten Domain."""
import datetime
import io
import os
import threading
import time
import zipfile

PATH = "/api/shortcut/xeneon"
SHELL = "/xeneon"
LOGIN = "/xeneon/login"
DOWNLOAD = "/claude-deck.icuewidget"
SCOPES = ("xeneon", "deck")
PLACEHOLDER = "deck.example.com"
FILES = ("icon.svg", "index.html", "manifest.json", "widget.js")
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "xeneon-widget")
SHELL_FILE = os.path.join(os.path.dirname(SOURCE), "xeneon.html")
SHELL_HEADERS = [("Referrer-Policy", "no-referrer"), ("Content-Security-Policy", "frame-ancestors 'none'")]
LIMITS = ("session", "weekly_all")
TODAY_SECONDS = 60  # die Tageszahlen lesen alle Verlaeufe (ueber 1 s), der Rest ist billig
CORS = [("Access-Control-Allow-Origin", "*")]  # iCUE laedt das Widget von einer fremden Herkunft; ohne Cookies, nur mit Schluessel im Kopf
PREFLIGHT = CORS + [("Access-Control-Allow-Headers", "Authorization"), ("Access-Control-Allow-Methods", "GET"), ("Access-Control-Max-Age", "86400")]


def package(domain):
    """Das .icuewidget ist ein unkomprimiertes ZIP, genau wie es Corsairs icuewidget-cli schreibt."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as z:
        for name in FILES:
            with open(os.path.join(SOURCE, name), encoding="utf-8") as f:
                z.writestr(name, f.read().replace(PLACEHOLDER, domain))
    return buffer.getvalue()


class Xeneon:
    def __init__(self, deps, clock=time.monotonic):
        self.d, self.clock = deps, clock
        self.lock, self.today_at, self.today_value = threading.Lock(), None, {}

    def today(self):
        with self.lock:
            if self.today_at is None or self.clock() - self.today_at > TODAY_SECONDS:
                date = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
                day = dict(self.d.sessions_data()["daily"]).get(date, {})
                self.today_value = {k: day.get(k, 0) for k in ("sessions", "messages", "output")}
                self.today_value["cost"] = dict(self.d.costs_data()["daily"]).get(date, 0)
                self.today_at = self.clock()
            return self.today_value

    def usage(self):
        u = self.d.usage_data()
        return [{k: l[k] for k in ("kind", "percent", "resets_at")} for l in u["limits"] if l["kind"] in LIMITS], u["fetched"]

    def data(self):
        """Nur was das Widget zeigt: keine Pfade, Prozesse oder Chat-Inhalte."""
        limits, fetched = self.usage()
        s = self.d.system_data()
        live = sorted(self.d.live_data()["live"], key=lambda r: (r["status"] != "busy", -(r["updatedAt"] or 0)))
        return {
            "limits": limits, "limits_fetched": fetched,
            "sessions": [{"id": r["sessionId"], "name": r["name"], "busy": r["status"] == "busy", "action": r["action"], "context": r["context"]} for r in live],
            "today": self.today(),
            "server": {"cpu": min(100, round(s["load"][0] / s["cpus"] * 100)), "ram": round((1 - s["mem_available"] / s["mem_total"]) * 100),
                       "disk": round(s["disk_used"] / s["disk_total"] * 100), "uptime": s["uptime"]}}
