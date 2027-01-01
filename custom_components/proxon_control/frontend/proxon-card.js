// Proxon Control: cards for your own dashboards: the unit ("custom:proxon-card"), one room ("custom:proxon-control-room-card"),
// all rooms ("custom:proxon-rooms-card"), the hot water ("custom:proxon-water-card"), energy ("custom:proxon-energy-card")
// and the quick actions ("custom:proxon-quick-card"). The room card had the name "proxon-room-card" up to 2.4.0: proxon-room-card.js. Loaded on every page of Home Assistant by the integration, so it needs no resource and no download of its own. It reads the unit's entity IDs and the chosen look from
// the unit's "Proxon" page (cardPage: of several units the one chosen in the card, else the first), and changes things only through the entities' normal actions.
// Every update writes only what changed (no jumping on phones).

const CARD_TEXT = {
  de: {
    name: "Proxon", desc: "Anlage auf einen Blick: Betrieb, Temperaturen, Lüfterstufe und Warmwasser. Ein Tipp öffnet die Proxon-Seite.",
    out: "Außen", sup: "Zuluft", ext: "Abluft", cop: "COP heute", co2: "CO₂", hum: "Feuchte", power: "Leistung",
    level: "Lüfterstufe", mode: "Betriebsart", auto: "Stufe wählt die Anlage", boost: "Intensivlüftung", water: "Warmwasser", shower: "reicht für ca. {m} Min. Duschen",
    fault: "Störung an der Anlage", filter: "Filter bald wechseln", filterDue: "Filter wechseln: fällig", offline: "Keine Verbindung zur Anlage",
    noPage: "Die Proxon-Seite fehlt. Bitte die Integration Proxon Control einrichten.", levelN: "Stufe {n}", open: "Proxon-Seite öffnen",
    room: { name: "Proxon Raum", desc: "Ein Raum: Temperatur und Soll mit − und +, glüht beim Heizen.", target: "Soll", at: "um {t}", none: "Diesen Raum gibt es an der Anlage nicht.", colder: "kälter", warmer: "wärmer", pick: "Raum", title: "Name (leer: wie in Proxon)", el: "Wärmeelement", els: { off: "aus", ready: "ein, Raum warm genug", heating: "heizt" }, showEl: "Knopf für das Wärmeelement", hum: "Luftfeuchte (Sensor, nur bei Normal)", humidity: "Luftfeuchte" },
    rooms: { name: "Proxon Räume", desc: "Alle Räume auf einmal, auf Wunsch nur ein Stockwerk.", pick: "Stockwerk", all: "Alle", none: "Hier gibt es keine Räume.", floors: { "0": "Erdgeschoss", "1": "Obergeschoss", "-1": "Keller" } },
    hot: { name: "Proxon Warmwasser", desc: "Der Speicher: Füllstand, Duschminuten und Soll mit − und +, glüht beim Laden.", none: "Die Anlage meldet kein Warmwasser.", shower: "Duschen bei {t} °C", mid: "Mitte", low: "unten",
      charge: "{n} % geladen", pump: "Wärmepumpe läuft", rod: "Heizstab heizt", full: "voll ca. {t}", supply: "Duschvorrat", less: "weniger", more: "mehr", title: "Name (leer: Warmwasser)" },
    energy: { name: "Proxon Energie", desc: "Strom und Wärme von heute, COP und die letzten sieben Tage.", head: "Energie heute", power: "Strom", hot: "davon Warmwasser {v}", heat: "Wärme", cop: "COP Wärmepumpe", days: "Strom der letzten sieben Tage", none: "Die Anlage meldet keinen Stromverbrauch.", title: "Name (leer: Energie heute)" },
    quick: { name: "Proxon Schnellaktionen", desc: "Deine Schnellaktionen als Knöpfe, mit Restzeit und +15 min.", head: "Schnellaktionen", none: "Noch keine Schnellaktion. Anlegen auf der Proxon-Seite unter Einstellungen, Schnellaktionen.", gone: "Diese Schnellaktionen gibt es nicht mehr. Bitte im Karten-Editor neu wählen.",
      left: "noch {n} min", on: "läuft", min: "{n} min", more: "+15 min", longer: "{a} 15 Minuten verlängern", end: "{a} beenden", start: "{a} starten", pick: "Aktionen (keine gewählt: alle)", title: "Name (leer: Schnellaktionen)" },
    e: { unit: "Anlage", size: "Größe", normal: "Normal", compact: "Kompakt", show: "Werte", water: "Warmwasser zeigen", fan: "Lüfterstufen zeigen", mode: "Betriebsart zeigen" },
  },
  en: {
    name: "Proxon", desc: "The unit at a glance: operation, temperatures, fan level and hot water. A tap opens the Proxon page.",
    out: "Outdoor", sup: "Supply", ext: "Extract", cop: "COP today", co2: "CO₂", hum: "Humidity", power: "Power",
    level: "Fan level", mode: "Operating mode", auto: "The unit chooses the level", boost: "Boost ventilation", water: "Hot water", shower: "enough for about {m} min of showering",
    fault: "Unit fault", filter: "Change the filters soon", filterDue: "Change the filters: due", offline: "No connection to the unit",
    noPage: "The Proxon page is missing. Set up the Proxon Control integration.", levelN: "Level {n}", open: "Open the Proxon page",
    room: { name: "Proxon room", desc: "One room: temperature and target with − and +, glows while heating.", target: "Target", at: "at {t}", none: "The unit has no such room.", colder: "colder", warmer: "warmer", pick: "Room", title: "Name (empty: as in Proxon)", el: "Heating panel", els: { off: "off", ready: "on, room warm enough", heating: "heating" }, showEl: "Button for the heating panel", hum: "Humidity (sensor, Normal only)", humidity: "Humidity" },
    rooms: { name: "Proxon rooms", desc: "All rooms at once, or one floor only.", pick: "Floor", all: "All", none: "There are no rooms here.", floors: { "0": "Ground floor", "1": "Upper floor", "-1": "Basement" } },
    hot: { name: "Proxon hot water", desc: "The tank: how full it is, shower minutes and target with − and +, glows while heating up.", none: "The unit reports no hot water.", shower: "showering at {t} °C", mid: "middle", low: "bottom",
      charge: "{n} % charged", pump: "Heat pump running", rod: "Immersion heater on", full: "full around {t}", supply: "Shower supply", less: "less", more: "more", title: "Name (empty: Hot water)" },
    energy: { name: "Proxon energy", desc: "Today's electricity and heat, COP and the last seven days.", head: "Energy today", power: "Electricity", hot: "hot water {v}", heat: "Heat", cop: "COP heat pump", days: "Electricity of the last seven days", none: "The unit reports no electricity use.", title: "Name (empty: Energy today)" },
    quick: { name: "Proxon quick actions", desc: "Your quick actions as buttons, with the time left and +15 min.", head: "Quick actions", none: "No quick action yet. Add one on the Proxon page under Settings, Quick actions.", gone: "These quick actions no longer exist. Choose again in the card's editor.",
      left: "{n} min left", on: "running", min: "{n} min", more: "+15 min", longer: "Extend {a} by 15 minutes", end: "End {a}", start: "Start {a}", pick: "Actions (none chosen: all)", title: "Name (empty: Quick actions)" },
    e: { unit: "Unit", size: "Size", normal: "Normal", compact: "Compact", show: "Values", water: "Show hot water", fan: "Show fan levels", mode: "Show operating mode" },
  },
};

// the values a card can show: key of the panel's entity map, label, decimals, unit (null: the sensor's own)
const CARD_VALUES = {
  aussen: ["T3Frischluft", "out", 1, "°"], zuluft: ["T1Zuluft", "sup", 1, "°"], abluft: ["T7Abluft", "ext", 1, "°"],
  cop: ["COPWaermepumpeHeute", "cop", 1, ""], co2: ["CurrentCO2", "co2", 0, null], feuchte: ["LuftfeuchteRel", "hum", 0, " %"],
  leistung: ["LeistungGesamt", "power", 0, null],
};
const CARD_DEFAULT_SHOW = ["aussen", "zuluft", "cop"];
const CARD_ACCENT = { desk: ["#086a8a", "#5cc8e8"], amber: ["#965508", "#e8a33d"], blue: ["#1f6fb2", "#5da2dc"], green: ["#297247", "#6cc08b"], rose: ["#b2456a", "#e58ba6"] };

// the relief's colour (Settings → Look): light, dark, and the ink on the bright key in light and dark
const CARD_RELIEF = { green: ["#125c4f", "#3cc3ab", "#125c4f", "#0d5a43"], blue: ["#0b53ae", "#6db0ff", "#0b53ae", "#0a4a9c"], amber: ["#8a3a0c", "#f59a62", "#8a3a0c", "#7c340b"], rose: ["#a01548", "#ff86a8", "#a01548", "#911341"] };

// the tile wall's condensed face, served with the page (loaded once, like the page does)
let cardFontDone = false;
function cardFont(base) {
  if (cardFontDone || !base || [...document.fonts].some(f => f.family.replace(/"/g, "") === "Antonio")) { cardFontDone = true; return; }
  cardFontDone = true;
  const st = document.createElement("style");
  st.textContent = `@font-face { font-family: "Antonio"; font-weight: 400 700; font-display: swap; src: url("${base}/fonts/antonio-latin.woff2") format("woff2"); }`;
  document.head.appendChild(st);
}
// the pages of the units, the first unit's first; a card shows the unit chosen in it (by its entry id), else the first
const cardPages = hass => Object.entries((hass || {}).panels || {}).filter(([k, p]) => /^proxon(-|$)/.test(k) && p && p.config && p.config.entities).map(([k, p]) => ({ ...p, url_path: k }))
  .sort((a, b) => (b.url_path === "proxon") - (a.url_path === "proxon") || a.url_path.localeCompare(b.url_path));
const cardPage = (hass, cfg) => { const all = cardPages(hass), unit = (cfg || {}).unit; return unit ? all.find(p => p.config.entry_id === unit) : all[0]; };
const cardFill = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => (v[k] ?? ""));
const cardSet = (el, prop, v) => { if (el && el[prop] !== v) el[prop] = v; };
const cardAttr = (el, a, v) => { if (!el) return; const s = v === false || v === null || v === undefined ? null : String(v === true ? "" : v);
  if (el.getAttribute(a) !== s) { if (s === null) el.removeAttribute(a); else el.setAttribute(a, s); } };

// a changed value: its new digits roll in, as on the page (rollText there). The text is right at once, only its picture moves;
// the first value, hidden places and reduced motion just change
const cardCalm = matchMedia("(prefers-reduced-motion: reduce)");
function cardRoll(el, s) {
  const old = el ? el.textContent : s;
  if (old === s) return;
  el.textContent = s;
  if (cardCalm.matches || document.hidden || !/\d/.test(old) || !/\d/.test(s) || !el.offsetWidth) return;
  const val = x => Number(x.replace("−", "-").replace(/[^\d.,-]/g, "").replace(",", ".")), up = !(val(s) < val(old)), a = [...old], b = [...s], runs = [];
  const parts = b.map((ch, i) => {
    const o = a[i - b.length + a.length];
    if (!/\d/.test(ch) || !/\d/.test(o || "") || o === ch) return ch;
    const box = document.createElement("span"), one = document.createElement("span");
    box.className = up ? "roll" : "roll down"; one.dataset.o = o; one.textContent = ch; box.append(one); runs.push(one); return box;
  });
  if (!runs.length) return;
  el.replaceChildren(...parts);
  const turn = el._roll = {};
  Promise.all(runs.map(x => x.animate([{ transform: `translateY(${up ? 100 : -100}%)` }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2, .8, .2, 1)" }).finished))
    .then(() => { if (el._roll === turn) el.textContent = el.textContent; }, () => {});
}
const CARD_FLAME = '<path d="M14 0C20 12 28 16 26 28 24 37 4 37 2 28 0 19 8 14 14 0Z" fill="#ff6a2b"/><path d="M14 13C16 19 21 22 19 28 18 32 10 32 9 28 8 23 13 20 14 13Z" fill="#ffd166"/>';

const CARD_ELEMENT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="w" d="M7.5 8c-1.3-1.6 1.3-2.9 0-4.5M12 8c-1.3-1.6 1.3-2.9 0-4.5M16.5 8c-1.3-1.6 1.3-2.9 0-4.5"/><path d="M4 11.5h16M4 18.5h16M5 11.5v9M9.7 11.5v7M14.3 11.5v7M19 11.5v9"/></svg>';

class ProxonCard extends HTMLElement {
  constructor() { super(); this.attachShadow({ mode: "open" }); this._cfg = {}; this._sig = ""; }
  static getConfigElement() { return document.createElement("proxon-card-editor"); }
  static getStubConfig() { return { size: "normal", show: [...CARD_DEFAULT_SHOW] }; }
  setConfig(c) { this._cfg = { size: "normal", show: CARD_DEFAULT_SHOW, water: true, fan: true, ...(c || {}) }; this._sig = ""; if (this._hass) this._render(); }
  set hass(h) { this._hass = h; this._render(); }
  get t() { return CARD_TEXT[((this._hass && this._hass.language) || "en").startsWith("de") ? "de" : "en"]; }
  getCardSize() { return this._cfg.size === "compact" ? 2 : 5; }
  getGridOptions() { return this._cfg.size === "compact" ? { columns: 6, rows: "auto", min_columns: 4 } : { columns: 12, rows: "auto", min_columns: 6 }; }  // as high as its content

  get _page() { return cardPage(this._hass, this._cfg); }
  _id(k) { return (((this._page || {}).config || {}).entities || {})[k]; }
  _st(k) { const e = this._id(k); return e ? this._hass.states[e] : undefined; }
  _num(k) { const s = this._st(k), v = s ? parseFloat(s.state) : NaN; return Number.isFinite(v) ? v : null; }
  _fmt(v, d) { return v === null ? "–" : Number(v).toLocaleString(this._hass.language || undefined, { minimumFractionDigits: d, maximumFractionDigits: d }).replace("-", "−"); }
  _on(k) { return (this._st(k) || {}).state === "on"; }

  _render() {
    if (!this._hass) return;
    const t = this.t, c = this._cfg, compact = c.size === "compact";
    const show = (Array.isArray(c.show) ? c.show : CARD_DEFAULT_SHOW).filter(k => CARD_VALUES[k] && this._id(CARD_VALUES[k][0]));
    const hasFan = c.fan !== false && !compact && !!this._id("Luefterstufe");
    const hasWater = c.water !== false && !!this._st("WarmwasserIstTemperatur");
    const modes = c.mode === true ? ((this._st("Betriebsart") || {}).attributes || {}).options || [] : [];  // the unit's own choices
    const sig = [this._page ? 1 : 0, compact, show.join(), hasFan, hasWater, modes.join(), this._hass.language].join("|");
    if (sig !== this._sig) { this._sig = sig; this._build(show, hasFan, hasWater, compact, modes); }
    if (this._page) this._update(show, hasFan, hasWater, compact);
  }

  _modeName(o) { const s = this._st("Betriebsart"); return s && this._hass.formatEntityState ? this._hass.formatEntityState(s, o) : o; }

  _build(show, hasFan, hasWater, compact, modes) {
    const t = this.t;
    const tiles = show.map(k => `<button class="tile" data-k="${CARD_VALUES[k][0]}"><span class="tl">${t[CARD_VALUES[k][1]]}</span><b class="tv" data-v="${k}">–</b></button>`).join("");
    const rows = show.map(k => `<button class="row" data-k="${CARD_VALUES[k][0]}"><span>${t[CARD_VALUES[k][1]]}</span><b data-v="${k}">–</b></button>`).join("");
    this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card>${!this._page ? `<div class="miss">${t.noPage}</div>` : `
      <div class="head"><button class="name" id="open" aria-label="${t.open}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h11a3 3 0 1 0-3-3M3 15h15a3 3 0 1 1-3 3M3 12h8"/></svg><span id="u-name"></span></button>
        <span class="chip" id="chip"><i id="dot"></i><span id="chip-t">–</span></span></div>
      <div class="notice" id="notice" hidden></div>
      ${compact ? `<div class="rows">${rows}${modes.length ? `<button class="row" data-k="Betriebsart"><span>${t.mode}</span><b id="md-t">–</b></button>` : ""}${hasWater ? `<button class="row" id="w-row"><span>${t.water}</span><b id="w-short">–</b></button>` : ""}</div>` : `
      ${show.length ? `<div class="tiles" style="--n:${Math.min(show.length, 4)}">${tiles}</div>` : ""}
      ${modes.length ? `<label class="md"><span>${t.mode}</span><span class="ms"><select id="md">${modes.map(() => "<option></option>").join("")}</select><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></span></label>` : ""}
      ${hasFan ? `<div class="lvl"><div class="ll"><span>${t.level}</span><small id="lvl-note"></small></div>
        <div class="fan" role="group" aria-label="${t.level}">${[1, 2, 3, 4].map(n => `<button data-n="${n}" aria-pressed="false">${n}</button>`).join("")}</div></div>` : ""}
      ${hasWater ? `<button class="water" id="water"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/></svg>
        <span class="wt"><span><b id="w-temp">–</b> ${t.water}<span id="w-shower"></span></span><span class="bar"><i id="w-bar"></i></span></span>
        <svg class="go" viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></button>` : ""}`}`}
    </ha-card>`;
    const R = this.shadowRoot;
    R.querySelectorAll("[data-k]").forEach(b => b.addEventListener("click", () => this._more(b.dataset.k)));
    R.querySelectorAll(".fan button").forEach(b => b.addEventListener("click", () => this._level(+b.dataset.n)));
    const md = R.getElementById("md");
    if (md) { modes.forEach((o, i) => { md.options[i].value = o; md.options[i].textContent = this._modeName(o); }); md.addEventListener("change", () => this._setMode(md.value)); }
    ["open", "water", "w-row"].forEach(id => { const el = R.getElementById(id); if (el) el.addEventListener("click", () => this._go()); });
  }

  // the look, light or dark and the colour, as chosen for the page "Proxon"
  _paint() {
    const c = this._page.config || {}, el = this.shadowRoot.getElementById("u-name"); if (el) cardSet(el, "textContent", cardPages(this._hass).length > 1 && c.unit ? c.unit : this.t.name);
    const look = c.look === "tiles" || c.look === "desk" ? c.look : "soft", dark = !!(this._hass.themes && this._hass.themes.darkMode);
    const relief = CARD_RELIEF[c.accent] || CARD_RELIEF.green;
    const color = (look === "soft" ? relief : CARD_ACCENT[look === "desk" ? "desk" : (c.tiles || {}).accent] || CARD_ACCENT.amber)[dark ? 1 : 0];
    for (const [k, v] of [["--px-accent", color], ["--px-cap-ink", relief[dark ? 3 : 2]]]) if (this.style.getPropertyValue(k) !== v) this.style.setProperty(k, v);
    cardAttr(this, "look", look); cardAttr(this, "dark", dark);
    if (look === "tiles") cardFont(c.static);
  }

  _update(show, hasFan, hasWater, compact) {
    const t = this.t, R = this.shadowRoot, $ = id => R.getElementById(id);
    this._paint();
    const ref = this._st("T1Zuluft") || this._st("T3Frischluft"), offline = !ref || ref.state === "unavailable";
    const fault = this._on("Stoerung"), fw = this._st("FilterRestStunden_warning"), filter = (fw || {}).state === "on";
    const due = filter && (this._num("FilterRestStunden") === 0 || ((fw || {}).attributes || {}).unit_reports_due === true);
    const boost = this._on("Intensivlueftung"), lvl = this._num("IstLuefterstufe") ?? this._num("Luefterstufe");
    const op = this._st("AktuellerBetrieb");
    const opText = op && op.state !== "unavailable" && op.state !== "unknown" ? (this._hass.formatEntityState ? this._hass.formatEntityState(op) : op.state) : null;
    const chip = offline ? t.offline : fault ? t.fault : [opText, boost ? t.boost : lvl === null ? null : cardFill(t.levelN, { n: Math.round(lvl) })].filter(Boolean).join(", ") || "–";
    cardSet($("chip-t"), "textContent", compact && !offline && !fault ? (boost ? t.boost : lvl === null ? opText || "–" : cardFill(t.levelN, { n: Math.round(lvl) })) : chip);
    cardAttr($("chip"), "data-s", offline || fault ? "bad" : filter ? "warn" : "ok");
    const note = offline ? null : fault ? null : filter ? (due ? t.filterDue : t.filter) : null;
    cardAttr($("notice"), "hidden", !note); if (note) cardSet($("notice"), "textContent", note);
    show.forEach(k => {
      const [key, , d, unit] = CARD_VALUES[k], s = this._st(key), v = this._num(key);
      const u = unit === null ? ((s || {}).attributes || {}).unit_of_measurement : unit;
      R.querySelectorAll(`[data-v="${k}"]`).forEach(el => cardRoll(el, v === null ? "–" : `${this._fmt(v, d)}${u === null || u === undefined ? "" : u.startsWith(" ") || u === "°" || u === "" ? u : ` ${u}`}`));
    });
    const mode = this._mode(), md = $("md");
    if (md) { cardSet(md, "value", mode); cardAttr(md, "disabled", offline); }
    if ($("md-t")) cardSet($("md-t"), "textContent", mode && mode !== "unavailable" && mode !== "unknown" ? this._modeName(mode) : "–");
    if (hasFan) {
      const fixed = mode === "eco_comfort" || boost;
      const set = this._pending && Date.now() - this._pending.at < 8000 && this._num("Luefterstufe") !== this._pending.n ? this._pending.n : this._num("Luefterstufe");
      if (this._pending && set !== this._pending.n) this._pending = null;
      R.querySelectorAll(".fan button").forEach(b => { cardAttr(b, "aria-pressed", !fixed && +b.dataset.n === set ? "true" : "false"); cardAttr(b, "disabled", fixed || offline); });
      cardSet($("lvl-note"), "textContent", boost ? t.boost : fixed ? t.auto : "");
    }
    if (hasWater) {
      const w = this._num("WarmwasserIstTemperatur"), sh = this._num("WarmwasserDuschminuten"), ch = this._num("WarmwasserLadezustand");
      if (compact) cardRoll($("w-short"), [w === null ? "–" : `${this._fmt(w, 0)}°`, sh === null ? null : `${this._fmt(sh, 0)} min`].filter(Boolean).join("\u2002\u2002"));
      else {
        cardRoll($("w-temp"), w === null ? "–" : `${this._fmt(w, 0)}°`);
        cardSet($("w-shower"), "textContent", sh === null ? "" : `, ${cardFill(this.t.shower, { m: this._fmt(sh, 0) })}`);
        const pct = `${Math.max(0, Math.min(100, ch ?? (w === null ? 0 : (w - 20) / 35 * 100))).toFixed(0)}%`;
        if ($("w-bar").style.width !== pct) $("w-bar").style.width = pct;
      }
    }
  }

  _more(key) { const id = this._id(key); if (id) this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true })); }
  _go() { history.pushState(null, "", `/${(this._page || {}).url_path || "proxon"}`); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); }
  // the operating mode: what was chosen is shown at once, for at most 8 s until the unit reports it; a failed change goes back
  _mode() {
    const now = (this._st("Betriebsart") || {}).state, w = this._wantMode;
    if (w && (w.o === now || Date.now() - w.at > 8000)) this._wantMode = null;
    return this._wantMode ? this._wantMode.o : now;
  }
  _setMode(o) {
    if (o === this._mode()) return;
    this._wantMode = { o, at: Date.now() }; this._render();
    this._hass.callService("select", "select_option", { entity_id: this._id("Betriebsart"), option: o }).catch(() => { this._wantMode = null; this._render(); });
  }
  _level(n) {
    if (n === (this._pending ? this._pending.n : this._num("Luefterstufe"))) return;  // a quick change back counts
    this._pending = { n, at: Date.now() }; this._render();
    this._hass.callService("number", "set_value", { entity_id: this._id("Luefterstufe"), value: n }).catch(() => { this._pending = null; this._render(); });
  }
}

// a card with a target between − and +: shown at once, sent once 0.6 s after the last tap. _target() says what is set:
// { id, value, min, max, step, send } or null; _draw() shows it
class ProxonStepCard extends ProxonCard {
  setConfig(c) { this._cfg = { ...(c || {}) }; this._sig = ""; if (this._hass) this._render(); }
  _stepHtml(label, less, more) { return `<div class="r-step" id="r-step"><button data-d="-1" aria-label="${less}">−</button><span><small id="r-l">${label}</small><b id="r-v">–</b></span><button data-d="1" aria-label="${more}">+</button></div>`; }
  _stepWire() { this.shadowRoot.querySelectorAll(".r-step button").forEach(b => b.addEventListener("click", () => this._step(+b.dataset.d))); }
  _value(g) {
    const w = this._want;
    if (w && (w.id !== g.id || Math.abs(g.value - w.v) < .01 || Date.now() - w.at > 8000)) this._want = null;
    return this._want ? this._want.v : g.value;
  }
  _drawStep(g, text) {
    const R = this.shadowRoot, v = g ? this._value(g) : NaN, ok = Number.isFinite(v), [dn, up] = R.querySelectorAll(".r-step button");
    cardRoll(R.getElementById("r-v"), ok ? text(v) : "–");
    cardAttr(dn, "disabled", !ok || v <= g.min); cardAttr(up, "disabled", !ok || v >= g.max);
  }
  _step(d) {
    const g = this._target(), base = g ? this._value(g) : NaN; if (!Number.isFinite(base)) return;
    const v = Math.min(g.max, Math.max(g.min, Math.round((base + d * g.step) / g.step) * g.step));
    this._want = { id: g.id, v, at: Date.now() }; this._draw(); clearTimeout(this._timer);
    this._timer = setTimeout(() => {
      this._want = { id: g.id, v, at: Date.now() };
      g.send(v).catch(() => { this._want = null; this._render(); });
    }, 600);
  }
  _clock(key) {  // "18:40" while the time of this sensor lies ahead, else null
    const at = Date.parse((this._st(key) || {}).state);
    return at > Date.now() ? new Date(at).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" }) : null;
  }
}

// one room, like its tile on the page; a tap opens its details
class ProxonRoomCard extends ProxonStepCard {
  static getConfigElement() { return document.createElement("proxon-control-room-card-editor"); }
  static getStubConfig(hass) { return { room: (cardRooms(hass)[0] || {}).n ?? 1 }; }
  getCardSize() { return this._small ? 1 : 3; }
  getGridOptions() { return this._small ? { columns: 12, rows: "auto", min_columns: 8 } : { columns: 6, rows: "auto", min_columns: 4 }; }
  get _small() { return this._cfg.size === "compact"; }
  get _n() { return this._cfg.room ?? (cardRooms(this._hass, this._cfg)[0] || {}).n; }

  _render() {
    if (!this._hass) return;
    const t = this.t, state = !this._page ? "page" : !this._st(`NBE${this._n}Thermostat`) ? "room" : "ok", sig = [state, this._n, this._small, this._hass.language].join("|");
    if (sig !== this._sig) {
      this._sig = sig;
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card class="rc${this._small && state === "ok" ? " row1" : ""}">${state !== "ok" ? `<div class="miss">${state === "page" ? t.noPage : t.room.none}</div>` : `
        <button class="r-top" id="r-open"><span class="r-n"><span id="r-name"></span><svg class="r-fl" id="r-fl" viewBox="0 0 28 37" role="img" aria-label="${t.room.els.heating}" hidden>${CARD_FLAME}</svg></span><span class="r-now"><b class="r-t" id="r-t">–</b><small id="r-h" aria-label="${t.room.humidity}" hidden></small></span></button>
        <button class="r-el" id="r-el" aria-label="${t.room.el}" hidden>${CARD_ELEMENT}</button>
        ${this._stepHtml(t.room.target, t.room.colder, t.room.warmer)}`}</ha-card>`;
      this._stepWire();
      const open = this.shadowRoot.getElementById("r-open"); if (open) open.addEventListener("click", () => this._more(`NBE${this._n}Thermostat`));
      const el = this.shadowRoot.getElementById("r-el"); if (el) el.addEventListener("click", () => this._switchElement());
    }
    if (this._page) this._paint();
    if (state === "ok") this._draw();
  }

  _target() {
    const c = this._st(`NBE${this._n}Thermostat`); if (!c || c.state === "unavailable") return null;
    const a = c.attributes;
    return { id: c.entity_id, value: a.temperature, min: a.min_temp, max: a.max_temp, step: a.target_temp_step || .5,
      send: v => this._hass.callService("climate", "set_temperature", { entity_id: c.entity_id, temperature: v }) };
  }
  // the room's heating panel: "off", "ready" (on, the room is warm enough) or "heating"; a tap shows at once, the unit's answer follows
  _element() {
    const s = (this._st(`NBE${this._n}Waermeelement`) || {}).state, c = this._st(`NBE${this._n}Thermostat`), w = this._elWant;
    if (!c || c.state === "unavailable" || !["off", "ready", "heating"].includes(s)) return null;
    if (w && (w.on === (s !== "off") || Date.now() - w.at > 8000)) this._elWant = null;
    return this._elWant ? (this._elWant.on ? "ready" : "off") : s;
  }
  _switchElement() {
    const s = this._element(); if (!s) return;
    this._elWant = { on: s === "off", at: Date.now() }; this._draw();
    clearTimeout(this._elTimer); this._elTimer = setTimeout(() => this._render(), 8200);  // the unit didn't follow: show what it says
    this._hass.callService("climate", "set_hvac_mode", { entity_id: this._id(`NBE${this._n}Thermostat`), hvac_mode: s === "off" ? "heat" : "auto" })
      .catch(() => { this._elWant = null; this._render(); });
  }
  _draw() {
    const t = this.t, $ = id => this.shadowRoot.getElementById(id), c = this._st(`NBE${this._n}Thermostat`), a = c.attributes, g = this._target();
    const el = this._element(), heat = el === "heating", button = !!el && this._cfg.element !== false, at = g && this._clock(`NBE${this._n}WarmUm`);
    cardSet($("r-name"), "textContent", this._cfg.name || cardRoomName(this._hass, this._n, this._cfg));
    cardRoll($("r-t"), g && Number.isFinite(a.current_temperature) ? `${this._fmt(a.current_temperature, 1)}°` : "–");
    cardSet($("r-l"), "textContent", at ? cardFill(t.room.at, { t: at }) : t.room.target);
    cardAttr($("r-fl"), "hidden", !heat || button); cardAttr(this, "heat", heat);
    cardAttr($("r-el"), "hidden", !button); cardAttr(this, "el", button);
    if (button) { cardAttr($("r-el"), "data-s", el); cardAttr($("r-el"), "aria-pressed", el === "off" ? "false" : "true"); cardAttr($("r-el"), "title", `${t.room.el}: ${t.room.els[el]}`); }
    const hs = !this._small && this._cfg.humidity ? this._hass.states[this._cfg.humidity] : null, h = hs ? parseFloat(hs.state) : NaN;
    cardAttr($("r-h"), "hidden", !Number.isFinite(h)); if (Number.isFinite(h)) cardRoll($("r-h"), `${this._fmt(h, 0)} %`);
    this._drawStep(g, v => `${this._fmt(v, Number.isInteger(v) ? 0 : 1)}°`);
  }
}

// all rooms (or one floor) as room cards in a grid, under the names of the floors where there are several
class ProxonRoomsCard extends ProxonCard {
  static getConfigElement() { return document.createElement("proxon-rooms-card-editor"); }
  static getStubConfig() { return { floor: "all" }; }
  setConfig(c) { this._cfg = { floor: "all", ...(c || {}) }; this._sig = ""; if (this._hass) this._render(); }
  getCardSize() { return 6; }
  getGridOptions() { return { columns: "full", rows: "auto", min_columns: 6 }; }
  _render() {
    if (!this._hass) return;
    const t = this.t, want = String(this._cfg.floor ?? "all"), rooms = cardRooms(this._hass, this._cfg).filter(r => this._st(`NBE${r.n}Thermostat`) && (want === "all" || String(r.floor) === want));
    const floors = ["0", "1", "-1"].filter(f => rooms.some(r => String(r.floor) === f)), small = this._cfg.size === "compact", sig = JSON.stringify([!!this._page, rooms, small, this._cfg.element, this._hass.language]);
    if (sig !== this._sig) {
      this._sig = sig;
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style>${!rooms.length ? `<ha-card><div class="miss">${this._page ? t.rooms.none : t.noPage}</div></ha-card>`
        : floors.map(f => `${floors.length > 1 ? `<h3 class="rs-h">${t.rooms.floors[f]}</h3>` : ""}<div class="rs-g${small ? " row1" : ""}" data-f="${f}"></div>`).join("")}`;
      this._cards = rooms.map(r => {
        const e = document.createElement("proxon-control-room-card"); e.setConfig({ room: r.n, size: this._cfg.size, element: this._cfg.element, ...(this._cfg.unit ? { unit: this._cfg.unit } : {}) });
        this.shadowRoot.querySelector(`[data-f="${r.floor}"]`).append(e); return e;
      });
    }
    if (this._page) this._paint();
    this._cards.forEach(e => { e.hass = this._hass; });
  }
}

// the hot water: the tank with its level, shower minutes and the target (the shower supply where the unit is set by it)
class ProxonWaterCard extends ProxonStepCard {
  static getConfigElement() { return document.createElement("proxon-water-card-editor"); }
  static getStubConfig() { return {}; }
  getCardSize() { return 4; }
  getGridOptions() { return { columns: 6, rows: "auto", min_columns: 6 }; }
  get _supply() { return this._on("DuschvorratModus") && !!this._st("DuschvorratSoll"); }

  _render() {
    if (!this._hass) return;
    const t = this.t, h = t.hot, state = !this._page ? "page" : !this._st("WarmwasserIstTemperatur") ? "none" : "ok";
    const set = !!this._st("SollWassertemperatur") || this._supply, sig = [state, set, this._supply, this._hass.language].join("|");
    if (sig !== this._sig) {
      this._sig = sig; this._set = set;
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card class="rc">${state !== "ok" ? `<div class="miss">${state === "page" ? t.noPage : h.none}</div>` : `
        <button class="h-top" id="h-open"><span class="h-tank" aria-hidden="true"><i id="h-fill"></i></span>
          <span class="h-facts"><span class="r-n"><span id="h-name"></span><svg class="r-fl" id="h-fl" viewBox="0 0 28 37" aria-hidden="true" hidden>${CARD_FLAME}</svg></span>
            <b class="r-t" id="h-big">–</b><small id="h-sub"></small><small id="h-temps"><b id="h-mid">–</b> ${h.mid}<span id="h-low-w">, <b id="h-low">–</b> ${h.low}</span></small><small id="h-state"></small></span></button>
        ${set ? this._stepHtml(this._supply ? h.supply : t.room.target, this._supply ? h.less : t.room.colder, this._supply ? h.more : t.room.warmer) : ""}`}</ha-card>`;
      this._stepWire();
      const open = this.shadowRoot.getElementById("h-open"); if (open) open.addEventListener("click", () => this._go());
    }
    if (this._page) this._paint();
    if (state === "ok") this._draw();
  }

  _target() {
    const s = this._st(this._supply ? "DuschvorratSoll" : "SollWassertemperatur"); if (!s) return null;
    const a = s.attributes;
    return { id: s.entity_id, value: parseFloat(s.state), min: Number(a.min), max: Number(a.max), step: Number(a.step) || 1,
      send: v => this._hass.callService("number", "set_value", { entity_id: s.entity_id, value: v }) };
  }
  _draw() {
    const t = this.t, h = t.hot, $ = id => this.shadowRoot.getElementById(id), min = v => `${this._fmt(v, 0)} min`, deg = v => (v === null ? "–" : `${this._fmt(v, 1)}°`);
    const w = this._num("WarmwasserIstTemperatur"), low = this._num("WarmwasserUntenTemperatur"), sh = this._num("WarmwasserDuschminuten"), ch = this._num("WarmwasserLadezustand");
    const rod = this._on("T300RelaisHeizstab"), heat = rod || this._on("T300RelaisKompressor"), full = heat && this._clock("WarmwasserVollUm");
    cardSet($("h-name"), "textContent", this._cfg.name || t.water);
    cardRoll($("h-big"), sh === null ? deg(w) : min(sh));
    cardSet($("h-sub"), "textContent", sh === null ? h.mid : cardFill(h.shower, { t: this._fmt(((this._page.config || {}).shower || {}).temp ?? 40, 0) }));
    cardAttr($("h-temps"), "hidden", sh === null && low === null); cardAttr($("h-low-w"), "hidden", low === null);
    cardRoll($("h-mid"), deg(w)); cardRoll($("h-low"), deg(low));
    cardSet($("h-state"), "textContent", heat ? [rod ? h.rod : h.pump, full ? cardFill(h.full, { t: full }).replace(/ /g, "\u00a0") : null].filter(Boolean).join(", ") : ch === null ? "" : cardFill(h.charge, { n: this._fmt(ch, 0) }));
    cardAttr($("h-fl"), "hidden", !heat); cardAttr(this, "charging", heat);
    const move = `translateY(${(100 - Math.max(0, Math.min(100, ch ?? (w === null ? 0 : (w - 20) / 35 * 100)))).toFixed(1)}%)`;
    if ($("h-fill").style.transform !== move) $("h-fill").style.transform = move;
    if (this._set) this._drawStep(this._target(), v => (this._supply ? min(v) : `${this._fmt(v, Number.isInteger(v) ? 0 : 1)}°`));
  }
}

// today's electricity and heat, the COP and the last seven days (Home Assistant's own statistics, today live from the sensors)
const CARD_ENERGY = ["EnergieGesamt", "EnergieWarmwasserWP", "EnergieHeizstab"];
class ProxonEnergyCard extends ProxonCard {
  static getConfigElement() { return document.createElement("proxon-energy-card-editor"); }
  static getStubConfig() { return {}; }
  getCardSize() { return 4; }
  getGridOptions() { return { columns: 6, rows: "auto", min_columns: 6 }; }
  _sum(keys) { const v = keys.map(k => this._num(k)).filter(x => x !== null); return v.length ? v.reduce((a, b) => a + b, 0) : null; }

  _render() {
    if (!this._hass) return;
    const t = this.t, e = t.energy, state = !this._page ? "page" : !this._st("EnergieGesamtHeute") ? "none" : "ok";
    const hasHeat = !!this._st("WaermeWaermepumpeHeute"), hasCop = !!this._st("COPWaermepumpeHeute"), sig = [state, hasHeat, hasCop, this._hass.language].join("|");
    if (sig !== this._sig) {
      this._sig = sig;
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card class="rc">${state !== "ok" ? `<div class="miss">${state === "page" ? t.noPage : e.none}</div>` : `
        <button class="n-top" id="n-open"><span class="r-n"><span id="n-name"></span></span>
          <span class="n-vals"><span><small>${e.power}</small><b class="r-t" id="n-kwh">–</b></span>
            ${hasHeat ? `<span><small>${e.heat}</small><b class="n-v" id="n-heat">–</b></span>` : ""}${hasCop ? `<span><small>${e.cop}</small><b class="n-v" id="n-cop">–</b></span>` : ""}</span>
          <small class="n-hot" id="n-hot"><i></i><span id="n-hot-t"></span></small></button>
        <div class="n-days" id="n-days" role="img">${Array.from({ length: 7 }, () => "<span><b></b><u><i></i><i class=\"hot\"></i></u><small></small></span>").join("")}</div>`}</ha-card>`;
      const open = this.shadowRoot.getElementById("n-open"); if (open) open.addEventListener("click", () => this._go());
    }
    if (this._page) this._paint();
    if (state === "ok") { this._load(); this._draw(); }
  }

  _load() {  // the six days before today, once an hour
    const now = new Date(), key = `${now.toDateString()}${now.getHours()}${this._cfg.unit || ""}`;
    if (this._key === key || !this._hass.callWS || Date.now() < (this._retry || 0)) return;
    this._key = key;
    const start = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 6), ids = CARD_ENERGY.map(k => this._id(k)).filter(Boolean);
    this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), statistic_ids: ids, period: "day", types: ["change"] }).then(r => {
      const days = {}, unit = this._id(CARD_ENERGY[0]);  // per day: [everything, the hot water's part]
      ids.forEach(id => ((r || {})[id] || []).forEach(x => {
        const d = days[new Date(x.start).toDateString()] ||= [0, 0], v = Number.isFinite(x.change) ? x.change : 0;
        d[0] += v; if (id !== unit) d[1] += v;
      }));
      this._days = days; this._draw();
    }, () => { this._key = ""; this._retry = Date.now() + 60000; });  // not on every update
  }

  _draw() {
    const e = this.t.energy, $ = id => this.shadowRoot.getElementById(id), kwh = v => (v === null ? "–" : `${this._fmt(v, 1)} kWh`);
    const water = this._sum(["EnergieWarmwasserWPHeute", "EnergieHeizstabHeute"]), today = this._sum(["EnergieGesamtHeute", "EnergieWarmwasserWPHeute", "EnergieHeizstabHeute"]);
    cardSet($("n-name"), "textContent", this._cfg.name || e.head);
    cardRoll($("n-kwh"), kwh(today));
    cardRoll($("n-heat"), kwh(this._sum(["WaermeWaermepumpeHeute", "WaermeWaermetauscherHeute"])));
    const cop = this._num("COPWaermepumpeHeute"); cardRoll($("n-cop"), cop === null ? "–" : this._fmt(cop, 1));
    const now = new Date(), days = Array.from({ length: 7 }, (_, i) => new Date(now.getFullYear(), now.getMonth(), now.getDate() - 6 + i));
    const vals = days.map((d, i) => (i === 6 ? [today, water || 0] : (this._days || {})[d.toDateString()] || [null, 0])), top = Math.max(...vals.map(v => v[0] || 0), .1), lang = this._hass.language || undefined, hot = vals.some(v => v[1] >= .05);
    cardSet($("n-hot-t"), "textContent", hot ? cardFill(e.hot, { v: kwh(water || 0) }) : ""); cardAttr($("n-hot"), "hidden", !hot);
    const lift = (bar, v) => { const move = `translateY(${v ? +(100 - v / top * 100).toFixed(1) : 105}%)`; if (bar.style.transform !== move) bar.style.transform = move; };
    [...$("n-days").children].forEach((c, i) => {
      const [num, tube, day] = c.children, [all, part] = vals[i];
      cardSet(num, "textContent", all === null ? "–" : this._fmt(all, 1)); lift(tube.firstChild, all); lift(tube.lastChild, part);
      cardSet(day, "textContent", days[i].toLocaleDateString(lang, { weekday: "short" }).replace(".", "")); cardAttr(c, "class", i === 6 ? "now" : null);
    });
    cardAttr($("n-days"), "aria-label", `${e.days}: ${days.map((d, i) => `${d.toLocaleDateString(lang, { weekday: "long" })} ${kwh(vals[i][0])}${vals[i][1] >= .05 ? ` (${cardFill(e.hot, { v: kwh(vals[i][1]) })})` : ""}`).join(", ")}`);
  }
}

// the quick actions as buttons, all or the chosen ones (by their id, so a renamed or moved one stays); a tap on the running one ends it
const cardQuick = (hass, cfg) => { const id = ((cardPage(hass, cfg) || {}).config || {}).entities || {}, a = ((hass.states[id.Schnellaktion] || {}).attributes || {}).actions; return Array.isArray(a) ? a : []; };
class ProxonQuickCard extends ProxonCard {
  static getConfigElement() { return document.createElement("proxon-quick-card-editor"); }
  static getStubConfig() { return {}; }
  setConfig(c) { this._cfg = { ...(c || {}) }; this._sig = ""; if (this._hass) this._render(); }
  getCardSize() { return 2; }
  getGridOptions() { return { columns: 6, rows: "auto", min_columns: 4 }; }

  _render() {
    if (!this._hass) return;
    const t = this.t, q = t.quick, st = this._st("Schnellaktion"), all = cardQuick(this._hass, this._cfg), only = Array.isArray(this._cfg.actions) && this._cfg.actions.length ? this._cfg.actions : null;
    const list = only ? all.filter(a => only.includes(a.id)) : all;
    const state = !this._page ? "page" : !st || st.state === "unavailable" ? "off" : !all.length ? "none" : !list.length ? "gone" : "ok";
    const sig = [state, this._hass.language, JSON.stringify(list.map(a => [a.id, a.name, a.minutes]))].join("|");
    if (sig !== this._sig) {
      this._sig = sig;
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card class="rc">${state !== "ok" ? `<div class="miss">${{ page: t.noPage, off: t.offline, none: q.none, gone: q.gone }[state]}</div>` : `
        <button class="r-n q-top" id="q-open"></button><div class="q-row">${list.map(() => `<button class="q-b" aria-pressed="false"><b></b><small></small></button><button class="q-m" hidden>${q.more}</button>`).join("")}</div>`}</ha-card>`;
      const R = this.shadowRoot, open = R.getElementById("q-open"); if (open) open.addEventListener("click", () => this._go());
      R.querySelectorAll(".q-b").forEach((b, i) => { cardSet(b.firstChild, "textContent", list[i].name); b.addEventListener("click", () => this._tap(b, list[i].id)); });
      R.querySelectorAll(".q-m").forEach(b => b.addEventListener("click", () => this._send(b, "extend_quick_action", { minutes: 15 })));
    }
    if (this._page) this._paint();
    if (state === "ok") this._draw(list, all, st.attributes);
  }

  _draw(list, all, a) {
    const q = this.t.quick, R = this.shadowRoot, run = (all[a.index ?? -1] || {}).id, left = a.until ? Math.max(1, Math.round((new Date(a.until) - Date.now()) / 60000)) : null, more = R.querySelectorAll(".q-m");
    cardSet(R.getElementById("q-open"), "textContent", this._cfg.name || q.head);
    R.querySelectorAll(".q-b").forEach((b, i) => {
      const x = list[i], on = x.id === run, note = on ? (left === null ? q.on : cardFill(q.left, { n: left })) : x.minutes ? cardFill(q.min, { n: x.minutes }) : "";
      cardAttr(b, "aria-pressed", on ? "true" : "false"); cardAttr(b, "aria-label", `${cardFill(on ? q.end : q.start, { a: x.name })}${note ? `, ${note}` : ""}`);
      cardRoll(b.lastChild, note); cardAttr(b.lastChild, "hidden", !note);
      cardAttr(more[i], "hidden", !on || left === null); cardAttr(more[i], "aria-label", cardFill(q.longer, { a: x.name }));
    });
  }

  _tap(b, id) {
    const all = cardQuick(this._hass, this._cfg), i = all.findIndex(a => a.id === id); if (i < 0) return;
    if (((this._st("Schnellaktion") || {}).attributes || {}).index === i) this._send(b, "stop_quick_action", {}); else this._send(b, "run_quick_action", { action: i + 1 });
  }
  // a second tap waits until the unit took the first (Home Assistant itself says when something failed)
  _send(b, action, data) {
    if (this._busy) return;
    this._busy = true; cardAttr(b, "aria-busy", "true");
    const done = () => { this._busy = false; cardAttr(b, "aria-busy", null); };
    this._hass.callService("proxon_control", action, { ...(((this._page || {}).config || {}).entry_id ? { config_entry_id: this._page.config.entry_id } : {}), ...data }).then(done, done);
  }
}

const cardRooms = (hass, cfg) => ((cardPage(hass, cfg) || {}).config || {}).rooms || [];
const cardRoomName = (hass, n, cfg) => {
  const c = (cardPage(hass, cfg) || {}).config || {}, id = (c.entities || {})[`NBE${n}Thermostat`];
  const full = ((hass.states[id] || {}).attributes || {}).friendly_name || `NBE${n}`, own = [c.unit, c.device_name, c.name].find(u => u && full.startsWith(`${u} `));
  return own ? full.slice(own.length + 1) : full.replace(/^Proxon\s+(Demo\s+)?/, "");
};
// "Unit" in a card's editor, only where there are several
const cardUnitField = (hass, cfg) => {
  const all = cardPages(hass); if (all.length < 2 && !(cfg || {}).unit) return { schema: [], data: {} };
  return { data: { unit: (cfg || {}).unit || all[0].config.entry_id }, schema: [{ name: "unit", selector: { select: { mode: "dropdown", options: all.map(p => ({ value: p.config.entry_id, label: p.config.unit || p.title })) } } }] };
};
// the editor of a card: form(hass, t, config) gives { schema, labels, data }; clean() turns the form's values into the config
const cardEditor = (form, clean = c => c) => class extends HTMLElement {
  setConfig(c) { this._cfg = { ...(c || {}) }; this._draw(); }
  set hass(h) { this._hass = h; this._draw(); }
  _draw() {
    if (!this._hass || !this._cfg) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", e => {
        const next = clean({ ...this._cfg, ...e.detail.value }); if (!next.name) delete next.name;
        if (this._cfg.unit && next.unit !== this._cfg.unit) delete next.actions;  // the other unit has its own
        this._cfg = next; this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: next }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    const f = form(this._hass, CARD_TEXT[(this._hass.language || "en").startsWith("de") ? "de" : "en"], this._cfg);
    const u = cardUnitField(this._hass, this._cfg), e = CARD_TEXT[(this._hass.language || "en").startsWith("de") ? "de" : "en"].e;
    this._form.hass = this._hass; this._form.schema = [...u.schema, ...f.schema]; this._form.computeLabel = x => (x.name === "unit" ? e.unit : f.labels[x.name]); this._form.data = { ...u.data, ...f.data };
  }
};
const cardSizeField = t => ({ name: "size", selector: { select: { mode: "box", options: [{ value: "normal", label: t.e.normal }, { value: "compact", label: t.e.compact }] } } });
const cardRoomClean = c => { const next = { ...c }; if (next.size !== "compact") delete next.size; if (next.element !== false) delete next.element; if (!next.humidity) delete next.humidity; return next; };
const ProxonRoomCardEditor = cardEditor((hass, t, c) => ({ labels: { room: t.room.pick, name: t.room.title, size: t.e.size, element: t.room.showEl, humidity: t.room.hum }, data: { size: "normal", element: true, ...c, room: String(c.room ?? "") },
  schema: [{ name: "room", required: true, selector: { select: { mode: "dropdown", options: cardRooms(hass, c).map(r => ({ value: String(r.n), label: cardRoomName(hass, r.n, c) })) } } }, cardSizeField(t), { name: "element", selector: { boolean: {} } },
    { name: "humidity", selector: { entity: { domain: "sensor", device_class: "humidity" } } }, { name: "name", selector: { text: {} } }] }),
c => cardRoomClean({ ...c, room: Number(c.room) }));
const ProxonRoomsCardEditor = cardEditor((hass, t, c) => ({ labels: { floor: t.rooms.pick, size: t.e.size, element: t.room.showEl }, data: { size: "normal", element: true, ...c, floor: String(c.floor ?? "all") },
  schema: [{ name: "floor", required: true, selector: { select: { mode: "dropdown", options: [{ value: "all", label: t.rooms.all },
    ...["0", "1", "-1"].filter(f => cardRooms(hass, c).some(r => String(r.floor) === f)).map(f => ({ value: f, label: t.rooms.floors[f] }))] } } }, cardSizeField(t), { name: "element", selector: { boolean: {} } }] }), cardRoomClean);
const ProxonWaterCardEditor = cardEditor((hass, t, c) => ({ labels: { name: t.hot.title }, data: c, schema: [{ name: "name", selector: { text: {} } }] }));

const ProxonEnergyCardEditor = cardEditor((hass, t, c) => ({ labels: { name: t.energy.title }, data: c, schema: [{ name: "name", selector: { text: {} } }] }));

const ProxonQuickCardEditor = cardEditor((hass, t, c) => ({ labels: { actions: t.quick.pick, name: t.quick.title }, data: { ...c, actions: c.actions || [] },
  schema: [{ name: "actions", selector: { select: { multiple: true, mode: "list", options: cardQuick(hass, c).map(a => ({ value: a.id, label: a.name })) } } }, { name: "name", selector: { text: {} } }] }),
c => { const next = { ...c }; if (!(next.actions || []).length) delete next.actions; return next; });

const CARD_CSS = `
:host { --px-accent: #125c4f; display: block; }
ha-card { padding: 14px 16px; display: grid; gap: 12px; height: 100%; box-sizing: border-box; }
:host([look="tiles"]) .name, :host([look="tiles"]) .tv, :host([look="tiles"]) #w-temp { font-family: "Antonio", "Oswald", "Roboto Condensed", "Arial Narrow", sans-serif; letter-spacing: .02em; }
:host([look="tiles"]) .tv { font-size: 1.6rem; }
button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; text-align: left; }
button:focus-visible { outline: 2px solid var(--px-accent); outline-offset: 2px; border-radius: 8px; }
svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; flex: none; }
.head { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-width: 0; }
.name { display: flex; align-items: center; gap: 8px; font-size: 1.05rem; font-weight: 600; }
.name svg { color: var(--px-accent); }
.chip { display: inline-flex; align-items: center; gap: 6px; font-size: .8125rem; padding: 4px 10px; border-radius: 999px; min-width: 0;
  background: color-mix(in srgb, var(--px-accent) 14%, transparent); color: var(--px-accent); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.chip #chip-t { overflow: hidden; text-overflow: ellipsis; min-width: 0; }
.name { flex: none; }
.chip i { width: 7px; height: 7px; border-radius: 50%; background: currentColor; flex: none; }
.chip[data-s="warn"] { background: color-mix(in srgb, var(--warning-color, #c98a12) 16%, transparent); color: var(--warning-color, #a36b00); }
.chip[data-s="bad"] { background: color-mix(in srgb, var(--error-color, #c0392b) 14%, transparent); color: var(--error-color, #c0392b); }
.notice { font-size: .875rem; padding: 8px 10px; border-radius: 10px; background: color-mix(in srgb, var(--warning-color, #c98a12) 14%, transparent); }
.tiles { display: grid; grid-template-columns: repeat(var(--n), minmax(0, 1fr)); gap: 8px; }
.tile { display: grid; gap: 2px; padding: 8px 10px; border-radius: 12px; background: var(--px-tile, var(--secondary-background-color, rgba(127,127,127,.1))); min-width: 0; }
.tl { font-size: .75rem; color: var(--px-fg2, var(--secondary-text-color)); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tv { font-size: 1.25rem; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }
.lvl { display: grid; gap: 6px; }
.ll { display: flex; justify-content: space-between; gap: 8px; font-size: .75rem; color: var(--px-fg2, var(--secondary-text-color)); }
.md { display: flex; align-items: center; justify-content: space-between; gap: 12px; min-width: 0; font-size: .75rem; color: var(--px-fg2, var(--secondary-text-color)); }
.ms { position: relative; display: flex; align-items: center; min-width: 0; color: var(--px-fg, var(--primary-text-color)); }
.ms select { appearance: none; -webkit-appearance: none; font: inherit; font-size: .875rem; font-weight: 600; color: inherit; min-width: 0; max-width: 100%; min-height: 44px; margin: 0; border: 0; border-radius: 12px; padding: 0 36px 0 14px; cursor: pointer; text-overflow: ellipsis;
  background: var(--px-tile, var(--secondary-background-color, rgba(127,127,127,.1))); transition: color .15s; }
.ms select:focus-visible { outline: 2px solid var(--px-accent); outline-offset: 2px; } .ms select:disabled { cursor: default; opacity: .55; }
.ms option { color: var(--primary-text-color, #111); background: var(--card-background-color, #fff); }
.ms svg { position: absolute; right: 12px; width: 16px; height: 16px; pointer-events: none; }
@media (hover: hover) { .ms:hover select:not(:disabled) { color: var(--px-accent); } }
.fan { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
.fan button { text-align: center; padding: 8px 0; border-radius: 10px; font-weight: 600; background: var(--px-tile, var(--secondary-background-color, rgba(127,127,127,.1))); transition: background .15s, color .15s; }
.fan button[aria-pressed="true"] { background: var(--px-accent); color: var(--px-on, #fff); }
.fan button:disabled { cursor: default; opacity: .55; }
.water { display: flex; align-items: center; gap: 10px; padding-top: 10px; border-top: 1px solid var(--px-line, var(--divider-color, rgba(127,127,127,.2))); width: 100%; }
.water > svg:first-child { color: #d9822b; }
.wt { flex: 1; display: grid; gap: 6px; min-width: 0; font-size: .875rem; }
.wt > span:first-child { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar { height: 5px; border-radius: 3px; background: var(--px-track, var(--px-tile, var(--secondary-background-color, rgba(127,127,127,.15)))); overflow: hidden; }
.bar i { display: block; height: 100%; border-radius: 3px; background: #e0962f; transition: width .4s; }
.go { color: var(--px-fg2, var(--secondary-text-color)); }
.rows { display: grid; gap: 4px; }
.row { display: flex; justify-content: space-between; gap: 10px; font-size: .875rem; padding: 2px 0; }
.row span { color: var(--px-fg2, var(--secondary-text-color)); }
.row b { font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }
.miss { font-size: .875rem; color: var(--px-fg2, var(--secondary-text-color)); }
@media (hover: hover) {
  .name:hover, .tile:hover .tv, .row:hover b, .water:hover .go, .water:hover b { color: var(--px-accent); }
  .fan button:not(:disabled):not([aria-pressed="true"]):hover { color: var(--px-accent); }
}
@media (prefers-reduced-motion: reduce) { .fan button, .ms select, .bar i { transition: none; } }
.roll { display: inline-block; clip-path: inset(0 -.08em); } .roll > span { display: inline-block; position: relative; }
.roll > span::before { content: attr(data-o); position: absolute; left: 0; top: -100%; } .roll.down > span::before { top: 100%; }
/* all rooms */
.rs-g { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 170px), 1fr)); gap: 12px; }
@media (max-width: 600px) { .rs-g { grid-template-columns: repeat(auto-fill, minmax(min(100%, 150px), 1fr)); gap: 10px; } }
.rs-h { margin: 16px 4px 8px; font-size: 1rem; font-weight: 600; color: var(--primary-text-color); } .rs-h:first-of-type { margin-top: 0; }
/* the hot water: the tank left, its values right */
.h-top { display: flex; align-items: stretch; gap: 16px; min-width: 0; }
.h-tank { flex: none; align-self: center; position: relative; width: clamp(72px, 30%, 96px); aspect-ratio: 1 / 2.1; border-radius: 48px; background: var(--px-track, rgba(127,127,127,.15)); overflow: hidden; }
.h-tank i { position: absolute; inset: 0; background: linear-gradient(0deg, #1c64ad, #3a8fd6 55%, #6cb8ea); transition: transform .8s cubic-bezier(.2, .8, .2, 1); }
:host([dark]) .h-tank i { background: linear-gradient(0deg, #123f6e, #2466a3 55%, #4a95d2); }
.h-facts { position: relative; z-index: 1; display: grid; align-content: center; gap: 2px; min-width: 0; flex: 1; }
.h-facts small { font-size: .8125rem; line-height: 1.35; color: var(--px-fg2, var(--secondary-text-color)); } .h-facts small b { font-weight: 600; color: var(--px-fg); font-variant-numeric: tabular-nums; }
.h-facts [hidden] { display: none; }
@media (hover: hover) { .h-top:hover .r-t { color: var(--px-accent); } }
@media (prefers-reduced-motion: reduce) { .h-tank i { transition: none; } }
/* energy: today's figures, below them seven days */
.n-top { display: grid; gap: 2px; min-width: 0; width: 100%; }
.n-vals { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 6px 14px; } .n-vals > span { display: grid; gap: 1px; }
.n-top small { font-size: .8125rem; line-height: 1.35; color: var(--px-fg2, var(--secondary-text-color)); } .n-hot[hidden] { display: none; }
.n-v { font-size: 1.25rem; line-height: 1.7; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; } .n-vals .r-t { font-size: 1.75rem; white-space: nowrap; }
.n-days { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px; }
.n-days > span { display: grid; justify-items: center; gap: 4px; min-width: 0; font-size: .75rem; color: var(--px-fg2, var(--secondary-text-color)); }
.n-days b { font-weight: 500; font-variant-numeric: tabular-nums; } .n-days small { font-size: .75rem; }
.n-days u { position: relative; display: block; width: 100%; max-width: 30px; height: 112px; border-radius: 9px; background: var(--px-track, rgba(127,127,127,.15)); overflow: hidden; }
.n-days i { position: absolute; inset: 0; border-radius: 9px; background: color-mix(in srgb, var(--px-accent) 50%, var(--n-calm)); transition: transform .8s cubic-bezier(.2, .8, .2, 1); }
.n-days .now { color: var(--px-fg); } .n-days .now :is(b, small) { font-weight: 700; } .n-days .now i { background: var(--px-accent); }
.n-days i.hot { border-radius: 0; background: color-mix(in srgb, var(--n-hot) 62%, var(--n-calm)); box-shadow: 0 -2px 0 var(--n-gap); } .n-days .now i.hot { background: var(--n-hot); }
:host { --n-hot: #f07a3a; --n-calm: #c3cad1; --n-gap: #f3f5f7; } :host([dark]) { --n-hot: #f58a4c; --n-calm: #1b2128; --n-gap: #171d23; }
:host([look="tiles"]) { --n-hot: #d9412b; } :host([look="tiles"][dark]) { --n-hot: #ff6a4d; }  /* its own accent is amber */
.n-hot { display: flex; align-items: center; gap: 6px; } .n-hot i { width: 10px; height: 10px; border-radius: 3px; background: var(--n-hot); }
@media (hover: hover) { .n-top:hover .r-t { color: var(--px-accent); } }
@media (prefers-reduced-motion: reduce) { .n-days i { transition: none; } }
/* quick actions */
.q-top { width: 100%; }
.q-row { display: flex; flex-wrap: wrap; gap: 8px; }
.q-row button { min-height: 52px; min-width: 0; padding: 7px 12px; border-radius: 12px; text-align: center; font-weight: 600; background: var(--px-tile, var(--secondary-background-color, rgba(127,127,127,.1))); }
.q-b { flex: 1 1 112px; display: grid; align-content: center; gap: 1px; overflow-wrap: anywhere; } .q-b b { font-weight: 600; min-width: 0; } .q-m { flex: 0 1 auto; font-size: .875rem; white-space: nowrap; }
.q-b small { font-size: .75rem; font-weight: 500; font-variant-numeric: tabular-nums; color: var(--px-fg2, var(--secondary-text-color)); } .q-row [hidden] { display: none; }
:host .q-row .q-b[aria-pressed="true"] { background: var(--px-accent); border-color: var(--px-accent); color: var(--px-on); } .q-row .q-b[aria-pressed="true"] small { color: inherit; }
.q-row [aria-busy] { opacity: .55; }
:host { --px-on: #fff; } :host([dark]) { --px-on: #0d1418; }
@media (hover: hover) { .q-top:hover, .q-row button:not([aria-pressed="true"]):hover { color: var(--px-accent); } }
/* the room card */
.rc { gap: 10px; align-content: space-between; }
.r-top { display: grid; gap: 4px; min-width: 0; }
.r-n { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 26px; font-size: .9375rem; font-weight: 600; min-width: 0; }
.r-n span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.r-fl { height: 22px; stroke: none; } .r-fl[hidden] { display: none; }
.r-t { font-size: 2.125rem; line-height: 1.05; font-weight: 700; letter-spacing: -.03em; font-variant-numeric: tabular-nums; }
.r-step { position: relative; z-index: 1; display: flex; align-items: center; justify-content: space-between; gap: 6px; }
.r-step button { flex: none; width: 44px; height: 44px; border-radius: 50%; text-align: center; font-size: 1.25rem; background: var(--px-tile, rgba(127,127,127,.1)); transition: transform .12s, box-shadow .16s, color .16s; }
.r-step button:disabled { opacity: .35; cursor: default; }
.r-step button:not(:disabled):active { transform: scale(.94); }
.r-step > span { display: grid; justify-items: center; line-height: 1.2; min-width: 0; }
.r-step small { font-size: .75rem; color: var(--px-fg2, var(--secondary-text-color)); white-space: nowrap; }
.r-step b { font-weight: 600; font-variant-numeric: tabular-nums; }
@media (hover: hover) { .r-top:hover .r-t, .r-step button:not(:disabled):hover { color: var(--px-accent); } }
@media (prefers-reduced-motion: reduce) { .r-step button { transition: none; } }
.r-now { display: flex; align-items: baseline; gap: 10px; min-width: 0; } .r-now small { font-size: .875rem; white-space: nowrap; font-variant-numeric: tabular-nums; color: var(--px-fg2, var(--secondary-text-color)); } .r-now [hidden] { display: none; }
/* the button of the heating panel: grey without waves = off, the look's colour = on, orange = heating */
.rc .r-el { position: absolute; z-index: 2; top: 8px; right: 8px; flex: none; width: 44px; height: 44px; border-radius: 50%; display: grid; place-items: center; background: var(--px-tile, rgba(127,127,127,.1)); color: var(--px-accent); transition: transform .12s, color .16s; }
.rc .r-el[hidden] { display: none; } .r-el svg { width: 24px; height: 24px; stroke-width: 1.9; } .r-el:active { transform: scale(.94); }
.r-el[data-s="off"] { color: var(--px-fg2, var(--secondary-text-color)); } .r-el[data-s="off"] .w { display: none; } .rc .r-el[data-s="heating"] { background: #e2541b; color: #fff; }
:host([el]) .rc:not(.row1) .r-n { padding-right: 38px; }
/* compact: a room is one line */
.rc.row1 { display: flex; align-items: center; gap: 6px; padding: 8px 8px 8px 16px; } .row1 .r-top { flex: 1; gap: 0; } .row1 .r-n { min-height: 0; justify-content: flex-start; } .row1 .r-fl { height: 16px; }
:host([look]) .row1 .r-t { font: inherit; font-size: .9375rem; line-height: 1.35; font-weight: 500; letter-spacing: 0; color: var(--px-fg2, var(--secondary-text-color)); } .rc.row1 .r-el { position: static; }
.row1 .r-step { flex: none; gap: 0; } .row1 .r-step small { display: none; } .row1 .r-step > span { min-width: 44px; } :host([look="soft"]) .row1 .r-step { margin: 0; } .rs-g.rs-g.row1 { grid-template-columns: repeat(auto-fill, minmax(min(100%, 310px), 1fr)); gap: 8px 12px; }
@media (hover: hover) { .r-el:not([data-s="heating"]):hover { color: var(--px-accent); } .r-el[data-s="heating"]:hover { transform: scale(1.05); } }
@media (prefers-reduced-motion: reduce) { .rc .r-el { transition: none; } }
/* the page's looks: the card takes the look chosen for the page "Proxon" (surfaces, corners, type), light and dark */
:host([look]) ha-card { color: var(--px-fg); border: 0; position: relative; }
/* relief: a domed card, values and choices in wells, the chosen level is a bright key */
:host([look="soft"]) { --px-track: rgba(20,32,45,.1); --px-fg: #14202d; --px-fg2: #4b5866; --px-bg: #e1e6ec; --px-hi: #ffffffcc; --px-lo: #b4bec9; --px-up: #edf1f5; --px-dn: #d6dde4; --px-rim: #ffffffd0; --px-line: rgba(20,32,45,.08);
  --px-cap: linear-gradient(#ffffff, #eef2f5); --px-lift: 1px 1px 1px #14202d1f, 2px 3px 5px #14202d2b, 5px 8px 14px #14202d2e; }
:host([look="soft"][dark]) { --px-track: rgba(255,255,255,.1); --px-fg: #eef2f5; --px-fg2: #a3afbb; --px-bg: #20272f; --px-hi: #36414c80; --px-lo: #0c1014; --px-up: #2b343e; --px-dn: #181e24; --px-rim: #ffffff17; --px-line: rgba(255,255,255,.06);
  --px-cap: linear-gradient(#dfe5ea, #c6ced6); --px-lift: 1px 1px 1px #0006, 3px 4px 7px #0007, 5px 8px 14px #0006; }
:host([look="soft"]) ha-card { background: linear-gradient(145deg, var(--px-up), var(--px-dn)); border-radius: 28px; box-shadow: 4px 5px 14px #0000002e, inset 1px 1px 0 var(--px-rim); }
:host([look="soft"]) .tile, :host([look="soft"]) .fan { background: linear-gradient(145deg, var(--px-dn), var(--px-up)); border-radius: 16px; box-shadow: inset 3px 3px 8px var(--px-lo), inset -3px -3px 7px var(--px-hi); }
:host([look="soft"]) .fan { padding: 5px; gap: 4px; }
:host([look="soft"]) .fan button { background: none; border-radius: 12px; }
:host([look="soft"]) .ms select { background: linear-gradient(145deg, var(--px-dn), var(--px-up)); border-radius: 999px; box-shadow: inset 3px 3px 8px var(--px-lo), inset -3px -3px 7px var(--px-hi); }
:host([look="soft"]) .fan button[aria-pressed="true"] { background: var(--px-cap); color: var(--px-cap-ink); box-shadow: var(--px-lift); }
:host([look="soft"]) .fan button:not(:disabled):active { box-shadow: inset 2px 2px 5px #0000004d; transform: scale(.96); }
:host([look="soft"]) .bar { box-shadow: inset 1px 1px 2px var(--px-lo), inset -1px -1px 2px var(--px-hi); }
:host([look="soft"]) .r-step { padding: 4px; margin: 0 -4px; border-radius: 999px; background: linear-gradient(145deg, var(--px-dn), var(--px-up)); box-shadow: inset 3px 3px 8px var(--px-lo), inset -3px -3px 7px var(--px-hi); }
:host([look="soft"]) .r-step button { background: var(--px-cap); color: #14202d; box-shadow: var(--px-lift); }
:host([look="soft"]) .r-step button:disabled { box-shadow: none; }
:host([look="soft"]) .r-step button:not(:disabled):active { box-shadow: inset 2px 2px 5px #14202d4d; }
@media (hover: hover) { :host([look="soft"]) .r-step button:not(:disabled):hover { color: var(--px-cap-ink); } }
:host([look="soft"][heat]) ha-card { background: radial-gradient(130% 105% at 50% 110%, #ff6a2b, #ff6a2b94 40%, transparent 78%), linear-gradient(145deg, var(--px-up), var(--px-dn)); box-shadow: 4px 5px 14px #0000002e, 0 10px 36px -2px #ff6a2bd9, inset 1px 1px 0 var(--px-rim); }
:host(:is([look="desk"], [look="tiles"])[heat]) ha-card { background-image: radial-gradient(130% 90% at 50% 112%, #ff6a2bb8, #ff6a2b4d 42%, transparent 76%) !important; }
:host([look="tiles"][heat]) ha-card { box-shadow: 0 2px 14px #ff6a2b8c; } :host(:is([look="desk"], [look="tiles"])[heat]) .r-step small { color: var(--px-fg); }
:host(:is([look="desk"], [look="tiles"])) .h-tank { transition: box-shadow .9s; } :host(:is([look="desk"], [look="tiles"])[charging]) .h-tank { box-shadow: 0 0 24px 2px #ff6a2bb3; }
:host(:is([look="desk"], [look="tiles"])[charging]) .h-tank::after { content: ""; position: absolute; inset: 0; border-radius: inherit; background: radial-gradient(140% 36% at 50% 104%, #ff6a2b, #ff6a2b80 45%, transparent 100%); }
:host([look="soft"]) .h-tank { box-shadow: 0 0 0 5px var(--px-dn), 5px 6px 10px 3px var(--px-hi), -2px -2px 6px 4px var(--px-lo); margin: 5px; transition: box-shadow .9s; }
:host([look="soft"]) .h-tank::after { content: ""; position: absolute; inset: 0; border-radius: inherit; box-shadow: inset 3px 3px 8px #14202d59; }
:host([look="soft"][charging]) .h-tank { box-shadow: 0 0 0 5px var(--px-dn), 0 10px 34px 11px #ff6a2bd9, -2px -2px 6px 4px var(--px-lo); }
:host([look="soft"][charging]) .h-tank::after { background: radial-gradient(140% 42% at 50% 104%, #ff6a2b, #ff6a2b8c 45%, transparent 100%); }
:host([look="soft"]) .n-days u { box-shadow: inset 2px 2px 5px var(--px-lo), inset -2px -2px 5px var(--px-hi); }
:host([look="desk"]) .n-vals .r-t { font-size: 1.375rem; } :host([look="desk"]) .n-v { font-size: 1rem; } :host([look="desk"]) .n-vals { column-gap: 8px; }
:host([look="desk"]) .n-days :is(u, i) { border-radius: 2px; } :host([look="desk"]) :is(.n-v, .n-days > span) { font-family: var(--px-mono); }
:host([look="tiles"]) .n-v { font-family: "Antonio", "Oswald", "Roboto Condensed", "Arial Narrow", sans-serif; font-size: 1.6rem; line-height: 1.35; } :host([look="tiles"]) .n-vals .r-t { font-size: 2.125rem; line-height: 1.3; }
:host([look="desk"]) .h-tank { border-radius: 4px; border: 1px solid var(--px-line); }
:host([look="desk"]) .h-tank i { background: color-mix(in srgb, var(--px-accent) 62%, var(--px-line)); } :host([look="desk"]) .h-facts small { font-family: var(--px-mono); font-size: .75rem; }
:host([look="soft"]) .q-row { gap: 10px; } :host([look="soft"]) .q-row button { background: var(--px-cap); color: #14202d; box-shadow: var(--px-lift); border-radius: 16px; } :host([look="soft"]) .q-row .q-b[aria-pressed="false"] small { color: #4a5663; }
:host([look="soft"]) .q-row .q-b[aria-pressed="true"] { background: var(--px-accent); color: var(--px-on); box-shadow: inset 2px 2px 6px #00000047; } :host([look="soft"]) .q-row button:active { box-shadow: inset 2px 2px 5px #14202d4d; }
@media (hover: hover) { :host([look="soft"]) .q-row button:not([aria-pressed="true"]):hover { color: var(--px-cap-ink); } }
:host([look="desk"]) .q-row button { border: 1px solid var(--px-line); border-radius: 4px; font-family: var(--px-mono); font-size: .875rem; }
:host([look="soft"]) .r-fl { filter: drop-shadow(0 0 10px #ff6a2b); }
:host([look="desk"]) { --px-track: var(--px-line); --px-fg: #111619; --px-fg2: #4b555d; --px-tile: transparent; --px-line: #c9d0d5; --px-mono: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace; }
:host([look="desk"][dark]) { --px-fg: #e8edf0; --px-fg2: #a3afb8; --px-line: #262d33; }
:host([look="desk"]) ha-card { background: #f6f7f8; border: 1px solid var(--px-line); border-radius: 6px; box-shadow: none; }
:host([look="desk"][dark]) ha-card { background: #12161a; }
:host([look="desk"]) .name { font: 700 .875rem/1 var(--px-mono);  }
:host([look="desk"]) .tl, :host([look="desk"]) .ll, :host([look="desk"]) .row span { font-family: var(--px-mono); font-size: .6875rem;  }
:host([look="desk"]) .tv, :host([look="desk"]) .row b, :host([look="desk"]) #w-temp { font-family: var(--px-mono); font-weight: 600; }
:host([look="desk"]) .tile, :host([look="desk"]) .fan button { border: 1px solid var(--px-line); border-radius: 4px; }
:host([look="desk"]) .fan button { font-family: var(--px-mono); }
:host([look="desk"]) .md { font-family: var(--px-mono); } :host([look="desk"]) .ms select { border: 1px solid var(--px-line); border-radius: 4px; font-family: var(--px-mono); }
:host([look="desk"]) .chip, :host([look="desk"]) .notice { border-radius: 4px; font-family: var(--px-mono); font-size: .75rem; letter-spacing: .04em; }
:host([look="desk"]) .bar, :host([look="desk"]) .bar i { border-radius: 0; }
:host([look="tiles"]) { --px-fg: #12161c; --px-fg2: #3f4855; --px-tile: #eceef1; --px-line: rgba(18,22,28,.1); }
:host([look="tiles"][dark]) { --px-fg: #e9edf2; --px-fg2: #c3cad4; --px-tile: #0c0f14; --px-line: #1f2836; }
:host([look="tiles"]) ha-card { background: #ffffff; border: 1px solid var(--px-line); border-radius: 16px; box-shadow: none; }
:host([look="tiles"][dark]) ha-card { background: #12171e; }
:host([look="tiles"]) .r-t { font-family: "Antonio", "Oswald", "Roboto Condensed", "Arial Narrow", sans-serif; letter-spacing: 0; font-size: 2.75rem; }
:host([look="desk"]) .r-el { border: 1px solid var(--px-line); border-radius: 4px; } :host([look="desk"]) .r-step button { border: 1px solid var(--px-line); border-radius: 4px; } :host([look="desk"]) .r-t, :host([look="desk"]) .r-step b { font-family: var(--px-mono); font-weight: 600; }
:host([look="tiles"]) .name { letter-spacing: 0; }
:host([look="tiles"]) .tl, :host([look="tiles"]) .ll { font-size: .75rem; }
:host([look="tiles"]) .tile, :host([look="tiles"]) .fan button { border-radius: 10px; }
:host([look="tiles"]) .fan button { font-family: "Antonio", "Oswald", "Roboto Condensed", "Arial Narrow", sans-serif; font-size: 1.05rem; }
`;

class ProxonCardEditor extends HTMLElement {
  setConfig(c) { this._cfg = { ...ProxonCard.getStubConfig(), ...(c || {}) }; this._draw(); }
  set hass(h) { this._hass = h; this._draw(); }
  _draw() {
    if (!this._hass || !this._cfg) return;
    const t = CARD_TEXT[(this._hass.language || "en").startsWith("de") ? "de" : "en"];
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", e => {
        this._cfg = { ...this._cfg, ...e.detail.value };
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._cfg }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    const ids = ((cardPage(this._hass, this._cfg) || {}).config || {}).entities, has = k => !ids || !!ids[k];  // offered: only what this unit has
    const opts = Object.keys(CARD_VALUES).filter(k => has(CARD_VALUES[k][0])).map(k => ({ value: k, label: t[CARD_VALUES[k][1]] }));
    this._form.hass = this._hass;
    const u = cardUnitField(this._hass, this._cfg);
    this._form.schema = [
      ...u.schema,
      { name: "size", selector: { select: { mode: "box", options: [{ value: "normal", label: t.e.normal }, { value: "compact", label: t.e.compact }] } } },
      { name: "show", selector: { select: { multiple: true, mode: "list", options: opts } } },
      ...[["mode", "Betriebsart"], ["fan", "Luefterstufe"], ["water", "WarmwasserIstTemperatur"]].filter(([, k]) => has(k)).map(([name]) => ({ name, selector: { boolean: {} } })),
    ];
    this._form.computeLabel = s => t.e[s.name] || s.name;
    this._form.data = { fan: true, water: true, mode: false, ...u.data, ...this._cfg };
  }
}

for (const [type, cls] of Object.entries({ "proxon-card": ProxonCard, "proxon-card-editor": ProxonCardEditor, "proxon-control-room-card": ProxonRoomCard, "proxon-control-room-card-editor": ProxonRoomCardEditor,
  "proxon-rooms-card": ProxonRoomsCard, "proxon-rooms-card-editor": ProxonRoomsCardEditor, "proxon-water-card": ProxonWaterCard, "proxon-water-card-editor": ProxonWaterCardEditor,
  "proxon-energy-card": ProxonEnergyCard, "proxon-energy-card-editor": ProxonEnergyCardEditor,
  "proxon-quick-card": ProxonQuickCard, "proxon-quick-card-editor": ProxonQuickCardEditor }))
  if (!customElements.get(type)) customElements.define(type, cls);
window.customCards = window.customCards || [];
for (const [type, part] of [["proxon-card", null], ["proxon-control-room-card", "room"], ["proxon-rooms-card", "rooms"], ["proxon-water-card", "hot"], ["proxon-energy-card", "energy"], ["proxon-quick-card", "quick"]]) {
  if (window.customCards.some(c => c.type === type)) continue;
  const de = (navigator.language || "").startsWith("de"), text = CARD_TEXT[de ? "de" : "en"], own = part ? text[part] : text;
  window.customCards.push({ type, name: own.name, description: own.desc, preview: true,
    documentationURL: de ? "https://github.com/Olf1337/ha-proxon-control#dashboard-karte" : "https://github.com/Olf1337/ha-proxon-control/blob/main/README.en.md#dashboard-card" });
}
