// Claude Deck auf dem Corsair Xeneon Edge. Oben reine Funktionen (getestet in test_xeneon.js), unten Anzeige und Verbindung.
const DECK = "https://deck.example.com"; // setzt das Claude Deck beim Herunterladen ein
const TAKT_MS = 5000, ZEITLIMIT_MS = 10000, WARTEN_MAX_MS = 30000, ALT_MS = 30 * 60000;
const SCHLUESSEL = /^[\w-]{43}$/; // Form der Schluessel aus auth.py: halb Getipptes gar nicht erst senden

const stufe = prozent => prozent >= 95 ? "voll" : prozent >= 80 ? "knapp" : "";
const kurz = n => n >= 1e6 ? (n / 1e6).toFixed(1).replace(".", ",") + " Mio" : n >= 1e4 ? Math.round(n / 1000) + " Tsd" : String(n);
const dollar = n => `${n < 99.995 ? n.toFixed(2).replace(".", ",") : n.toFixed(0)} $`;
const warten = versuche => Math.min(WARTEN_MAX_MS, 1000 * 2 ** versuche);
function dauer(ms) {
  const min = Math.max(0, Math.floor(ms / 60000)), std = Math.floor(min / 60), tage = Math.floor(std / 24);
  return tage ? `${tage} Tg ${std % 24} Std` : std ? `${std} Std ${min % 60} Min` : `${min} Min`;
}
// Was nach einer Antwort passiert: Lage der Anzeige und Pause bis zur naechsten Abfrage (null: erst auf Tippen oder neuen Schluessel).
function folge(code, versuche) {
  if (code === 200) return { lage: "live", pause: TAKT_MS };
  if (code === 401) return { lage: "schluessel", pause: null }; // ein falscher Schluessel wird nicht von selbst richtig
  return { lage: "weg", pause: warten(versuche) };
}

if (typeof module !== "undefined") module.exports = { stufe, kurz, dollar, dauer, folge, SCHLUESSEL };
else {
  const $ = id => document.getElementById(id), deck = document.querySelector(".deck"), gross = matchMedia("(min-height: 451px)");
  let schluessel = null, daten = null, zuletzt = 0, versuche = 0, naechster = 0, uhr = 0, anfrage = null;

  // Alle fremden Texte laufen ueber textContent, nie ueber innerHTML.
  function el(tag, klasse, ...inhalt) {
    const e = document.createElement(tag);
    if (klasse) e.className = klasse;
    e.append(...inhalt);
    return e;
  }
  function ring(name, limit) {
    const prozent = limit ? Math.round(limit.percent) : null, e = el("div", `ring ${limit ? stufe(prozent) : ""}${prozent ? "" : " null"}`), kreis = el("div", "kreis");
    kreis.innerHTML = '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="44"/><circle class="wert" cx="50" cy="50" r="44" pathLength="100"/></svg>';
    kreis.querySelector(".wert").setAttribute("stroke-dasharray", `${Math.min(100, prozent || 0)} 100`);
    kreis.append(el("div", "zahl", limit ? `${prozent} %` : "–"));
    const rest = limit ? Date.parse(limit.resets_at) - Date.now() : 0;
    e.append(kreis, el("div", "", el("div", "", name), el("div", "klein", !limit ? "keine Daten" : !limit.resets_at ? "kein Zeitfenster" : rest > 0 ? `Reset in ${dauer(rest).replaceAll(" ", "\u00a0")}` : "zurückgesetzt")));
    return e;
  }
  function balken(name, prozent) {
    const e = el("div", `balken ${stufe(prozent)}`, el("span", "", name), el("b", "", `${prozent} %`), el("i"));
    e.style.setProperty("--p", `${prozent}%`);
    return e;
  }
  function zeile(s) {
    const e = el("button", `zeile${s.busy ? " arbeitet" : ""}`, el("span", "punkt"),
      el("div", "", el("b", "", s.name || s.id.slice(0, 8)), el("span", "klein", `${s.busy ? "arbeitet" : "wartet"}${s.action ? " · " + s.action : ""}`)));
    if (s.context) e.append(el("div", "kontext", el("span", "klein", kurz(s.context)), el("span", "klein", "Kontext")));
    e.type = "button";
    e.onclick = () => oeffnen(`${DECK}/#chat/${encodeURIComponent(s.id)}`);
    return e;
  }
  function oeffnen(url) { // ueber das iCUE-Plugin im Browser des PCs, sonst laege die Seite im Widget
    if (typeof pluginLinkprovider_initialized !== "undefined" && pluginLinkprovider_initialized) window.plugins.Linkprovider.open(url);
    else window.open(url, "_blank", "noopener");
  }
  function zeichnen() {
    const limit = art => daten.limits.find(l => l.kind === art), alter = Date.now() - daten.limits_fetched;
    $("ringe").replaceChildren(...(daten.limits.length ? [ring("Session", limit("session")), ring("Woche", limit("weekly_all"))]
      : [el("p", "hinweis", "Claude Code meldet dem Deck gerade keine Limits.")]));
    $("limits-stand").textContent = daten.limits.length && alter > ALT_MS ? `Stand vor ${dauer(alter)}` : "";
    const scroll = $("liste").scrollTop, aktiv = daten.sessions.filter(s => s.busy).length;
    $("liste").replaceChildren(...(daten.sessions.length ? daten.sessions.map(zeile) : [el("p", "hinweis", "Keine Session läuft.")]));
    $("liste").scrollTop = scroll;
    $("sessions-zahl").textContent = `${aktiv} von ${daten.sessions.length} aktiv`;
    $("tag").replaceChildren(...[["Sessions", kurz(daten.today.sessions)], ["Nachrichten", kurz(daten.today.messages)], ["Tokens", kurz(daten.today.output)], ["Kosten", dollar(daten.today.cost)]]
      .map(([name, wert]) => el("div", "menge", el("b", "", wert), el("span", "klein", name))));
    $("last").replaceChildren(balken("CPU", daten.server.cpu), balken("RAM", daten.server.ram), balken("Platte", daten.server.disk));
    $("laufzeit").textContent = `läuft ${dauer(daten.server.uptime * 1000)}`;
  }
  const TEXTE = {
    start: ["Verbinde", "Claude Deck wird geladen"],
    leer: ["Schlüssel fehlt", "Im Claude Deck unter Konto → Xeneon Edge erzeugen und in den iCUE-Einstellungen dieses Widgets einfügen"],
    schluessel: ["Schlüssel ungültig", "Neuen Schlüssel im Claude Deck erzeugen und in iCUE einfügen. Tippen versucht es erneut."],
    weg: ["Keine Verbindung", "Das Claude Deck antwortet nicht. Das Widget versucht es von selbst wieder."] };
  function lage(neu) {
    deck.dataset.lage = neu;
    const zeigen = daten && (neu === "live" || neu === "weg" || neu === "start"); // letzte Werte bleiben bei Abbruch stehen
    $("flaeche").hidden = !zeigen;
    $("meldung").hidden = zeigen;
    if (!zeigen) [$("meldung-titel").textContent, $("meldung-text").textContent] = TEXTE[neu];
    statusText();
  }
  function statusText() {
    const l = deck.dataset.lage, sek = Math.max(0, Math.ceil((naechster - Date.now()) / 1000));
    $("status-text").textContent = l === "live" ? "Live" : l === "weg" ? (sek ? `Offline · ${sek} s` : "Verbinde …") : l === "start" ? "Verbinde …" : "Einrichten";
    $("status").setAttribute("aria-label", l === "weg" && zuletzt ? `Offline seit ${dauer(Date.now() - zuletzt)}, tippen verbindet neu` : $("status-text").textContent);
  }
  async function abfragen() {
    clearTimeout(uhr);
    if (anfrage) anfrage.abort();
    if (!SCHLUESSEL.test(schluessel)) { daten = null; lage(schluessel ? "schluessel" : "leer"); return; }
    const diese = anfrage = new AbortController(), zeit = setTimeout(() => diese.abort(), ZEITLIMIT_MS);
    let code = 0;
    try {
      const antwort = await fetch(`${DECK}/api/shortcut/xeneon`, { headers: { Authorization: `Bearer ${schluessel}` }, cache: "no-store", credentials: "omit", signal: diese.signal });
      const neu = antwort.ok ? await antwort.json() : null;
      if (anfrage !== diese) return;
      code = antwort.status;
      if (neu && neu.deck && gross.matches && window === top && !(typeof iCUE === "object" && iCUE.isPreview)) { // ab Groesse M das ganze Deck; der Schluessel hinter # geht nie an den Server
        location.href = `${DECK}/xeneon#${schluessel}`;
        return;
      }
      if (neu) { daten = neu; zuletzt = Date.now(); zeichnen(); }
    } catch (e) { console.warn("Claude Deck nicht erreichbar:", e); code = 0; }
    finally { clearTimeout(zeit); }
    if (anfrage !== diese) return; // inzwischen von einer neueren Abfrage ersetzt
    versuche = code === 200 ? 0 : versuche + 1;
    const f = folge(code, versuche);
    naechster = Date.now() + (f.pause || 0);
    lage(f.lage);
    if (f.pause) uhr = setTimeout(abfragen, f.pause);
  }
  function einstellungen() { // iCUE legt deckKey als globale Variable an und ruft bei jeder Aenderung hier an
    const neu = (typeof deckKey === "string" ? deckKey : "").trim();
    if (neu === schluessel) return;
    schluessel = neu; daten = null; versuche = 0;
    lage("start");
    abfragen();
  }
  function reiter(ziel) {
    deck.dataset.reiter = ziel;
    document.querySelectorAll("[data-ziel]").forEach(b => b.setAttribute("aria-pressed", b.dataset.ziel === ziel));
  }
  document.querySelectorAll("[data-ziel]").forEach(b => { b.onclick = () => reiter(b.dataset.ziel); });
  $("status").onclick = $("meldung").onclick = abfragen;
  addEventListener("online", abfragen);
  addEventListener("pageshow", e => { if (e.persisted) abfragen(); }); // zurueck aus dem ganzen Deck
  setInterval(() => { einstellungen(); statusText(); }, 1000); // iCUE setzt deckKey manchmal erst nach dem Start
  reiter("limits");
  icueEvents = { onDataUpdated: einstellungen, onICUEInitialized: einstellungen };
  einstellungen(); // iCUE kann schon fertig sein; ein spaeteres Ereignis holt den Schluessel nach
}
