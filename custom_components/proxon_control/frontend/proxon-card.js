// Proxon Control: two cards for your own dashboards: the unit ("custom:proxon-card") and one room
// ("custom:proxon-room-card"). Loaded on every page of Home Assistant by the
// integration, so it needs no resource and no download of its own. It reads the unit's entity IDs and the chosen look from
// the "Proxon" page's configuration (hass.panels.proxon), and changes things only through the entities' normal actions.
// Every update writes only what changed (no jumping on phones).

const CARD_TEXT = {
  de: {
    name: "Proxon", desc: "Anlage auf einen Blick: Betrieb, Temperaturen, Lüfterstufe und Warmwasser. Ein Tipp öffnet die Proxon-Seite.",
    out: "Außen", sup: "Zuluft", ext: "Abluft", cop: "COP heute", co2: "CO₂", hum: "Feuchte", power: "Leistung",
    level: "Lüfterstufe", auto: "Stufe wählt die Anlage", boost: "Intensivlüftung", water: "Warmwasser", shower: "reicht für ca. {m} Min. Duschen",
    fault: "Störung an der Anlage", filter: "Filter bald wechseln", filterDue: "Filter wechseln: fällig", offline: "Keine Verbindung zur Anlage",
    noPage: "Die Proxon-Seite fehlt. Bitte die Integration Proxon Control einrichten.", levelN: "Stufe {n}", open: "Proxon-Seite öffnen",
    room: { name: "Proxon Raum", desc: "Ein Raum: Temperatur und Soll mit − und +, glüht beim Heizen.", target: "Soll", at: "um {t}", none: "Diesen Raum gibt es an der Anlage nicht.", colder: "kälter", warmer: "wärmer", heats: "heizt", pick: "Raum", title: "Name (leer: wie in Proxon)" },
    e: { size: "Größe", normal: "Normal", compact: "Kompakt", show: "Werte", water: "Warmwasser zeigen", fan: "Lüfterstufen zeigen" },
  },
  en: {
    name: "Proxon", desc: "The unit at a glance: operation, temperatures, fan level and hot water. A tap opens the Proxon page.",
    out: "Outdoor", sup: "Supply", ext: "Extract", cop: "COP today", co2: "CO₂", hum: "Humidity", power: "Power",
    level: "Fan level", auto: "The unit chooses the level", boost: "Boost ventilation", water: "Hot water", shower: "enough for about {m} min of showering",
    fault: "Unit fault", filter: "Change the filters soon", filterDue: "Change the filters: due", offline: "No connection to the unit",
    noPage: "The Proxon page is missing. Set up the Proxon Control integration.", levelN: "Level {n}", open: "Open the Proxon page",
    room: { name: "Proxon room", desc: "One room: temperature and target with − and +, glows while heating.", target: "Target", at: "at {t}", none: "The unit has no such room.", colder: "colder", warmer: "warmer", heats: "heating", pick: "Room", title: "Name (empty: as in Proxon)" },
    e: { size: "Size", normal: "Normal", compact: "Compact", show: "Values", water: "Show hot water", fan: "Show fan levels" },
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
const CARD_RELIEF = { green: ["#125c4f", "#3cc3ab", "#125c4f", "#0d5a43"], blue: ["#1a5488", "#6aaee6", "#1a5488", "#14497a"], amber: ["#774205", "#e8a33d", "#774205", "#6b3c05"], rose: ["#8c2f54", "#e58ba6", "#8c2f54", "#832a4f"] };

// the tile wall's condensed face, served with the page (loaded once, like the page does)
let cardFontDone = false;
function cardFont(base) {
  if (cardFontDone || !base || [...document.fonts].some(f => f.family.replace(/"/g, "") === "Antonio")) { cardFontDone = true; return; }
  cardFontDone = true;
  const st = document.createElement("style");
  st.textContent = `@font-face { font-family: "Antonio"; font-weight: 400 700; font-display: swap; src: url("${base}/fonts/antonio-latin.woff2") format("woff2"); }`;
  document.head.appendChild(st);
}
const cardFill = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => (v[k] ?? ""));
const cardSet = (el, prop, v) => { if (el && el[prop] !== v) el[prop] = v; };
const cardAttr = (el, a, v) => { if (!el) return; const s = v === false || v === null || v === undefined ? null : String(v === true ? "" : v);
  if (el.getAttribute(a) !== s) { if (s === null) el.removeAttribute(a); else el.setAttribute(a, s); } };

class ProxonCard extends HTMLElement {
  constructor() { super(); this.attachShadow({ mode: "open" }); this._cfg = {}; this._sig = ""; }
  static getConfigElement() { return document.createElement("proxon-card-editor"); }
  static getStubConfig() { return { size: "normal", show: [...CARD_DEFAULT_SHOW] }; }
  setConfig(c) { this._cfg = { size: "normal", show: CARD_DEFAULT_SHOW, water: true, fan: true, ...(c || {}) }; this._sig = ""; if (this._hass) this._render(); }
  set hass(h) { this._hass = h; this._render(); }
  get t() { return CARD_TEXT[((this._hass && this._hass.language) || "en").startsWith("de") ? "de" : "en"]; }
  getCardSize() { return this._cfg.size === "compact" ? 2 : 5; }
  getGridOptions() { return this._cfg.size === "compact" ? { columns: 6, rows: 2, min_columns: 4 } : { columns: 12, rows: 5, min_columns: 6 }; }

  get _page() { return ((this._hass && this._hass.panels) || {}).proxon; }
  _id(k) { return (((this._page || {}).config || {}).entities || {})[k]; }
  _st(k) { const e = this._id(k); return e ? this._hass.states[e] : undefined; }
  _num(k) { const s = this._st(k), v = s ? parseFloat(s.state) : NaN; return Number.isFinite(v) ? v : null; }
  _fmt(v, d) { return v === null ? "–" : Number(v).toLocaleString(this._hass.language || undefined, { minimumFractionDigits: d, maximumFractionDigits: d }); }
  _on(k) { return (this._st(k) || {}).state === "on"; }

  _render() {
    if (!this._hass) return;
    const t = this.t, c = this._cfg, compact = c.size === "compact";
    const show = (Array.isArray(c.show) ? c.show : CARD_DEFAULT_SHOW).filter(k => CARD_VALUES[k] && this._id(CARD_VALUES[k][0]));
    const hasFan = c.fan !== false && !compact && !!this._id("Luefterstufe");
    const hasWater = c.water !== false && !!this._st("WarmwasserIstTemperatur");
    const sig = [this._page ? 1 : 0, compact, show.join(), hasFan, hasWater, this._hass.language].join("|");
    if (sig !== this._sig) { this._sig = sig; this._build(show, hasFan, hasWater, compact); }
    if (this._page) this._update(show, hasFan, hasWater, compact);
  }

  _build(show, hasFan, hasWater, compact) {
    const t = this.t;
    const tiles = show.map(k => `<button class="tile" data-k="${CARD_VALUES[k][0]}"><span class="tl">${t[CARD_VALUES[k][1]]}</span><b class="tv" data-v="${k}">–</b></button>`).join("");
    const rows = show.map(k => `<button class="row" data-k="${CARD_VALUES[k][0]}"><span>${t[CARD_VALUES[k][1]]}</span><b data-v="${k}">–</b></button>`).join("");
    this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card>${!this._page ? `<div class="miss">${t.noPage}</div>` : `
      <div class="head"><button class="name" id="open" aria-label="${t.open}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h11a3 3 0 1 0-3-3M3 15h15a3 3 0 1 1-3 3M3 12h8"/></svg>${t.name}</button>
        <span class="chip" id="chip"><i id="dot"></i><span id="chip-t">–</span></span></div>
      <div class="notice" id="notice" hidden></div>
      ${compact ? `<div class="rows">${rows}${hasWater ? `<button class="row" id="w-row"><span>${t.water}</span><b id="w-short">–</b></button>` : ""}</div>` : `
      ${show.length ? `<div class="tiles" style="--n:${Math.min(show.length, 4)}">${tiles}</div>` : ""}
      ${hasFan ? `<div class="lvl"><div class="ll"><span>${t.level}</span><small id="lvl-note"></small></div>
        <div class="fan" role="group" aria-label="${t.level}">${[1, 2, 3, 4].map(n => `<button data-n="${n}" aria-pressed="false">${n}</button>`).join("")}</div></div>` : ""}
      ${hasWater ? `<button class="water" id="water"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11z"/></svg>
        <span class="wt"><span><b id="w-temp">–</b> ${t.water}<span id="w-shower"></span></span><span class="bar"><i id="w-bar"></i></span></span>
        <svg class="go" viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg></button>` : ""}`}`}
    </ha-card>`;
    const R = this.shadowRoot;
    R.querySelectorAll("[data-k]").forEach(b => b.addEventListener("click", () => this._more(b.dataset.k)));
    R.querySelectorAll(".fan button").forEach(b => b.addEventListener("click", () => this._level(+b.dataset.n)));
    ["open", "water", "w-row"].forEach(id => { const el = R.getElementById(id); if (el) el.addEventListener("click", () => this._go()); });
  }

  // the look, light or dark and the colour, as chosen for the page "Proxon"
  _paint() {
    const c = this._page.config || {}, look = c.look === "tiles" || c.look === "desk" ? c.look : "soft", dark = !!(this._hass.themes && this._hass.themes.darkMode);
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
      R.querySelectorAll(`[data-v="${k}"]`).forEach(el => cardSet(el, "textContent", v === null ? "–" : `${this._fmt(v, d)}${u === null || u === undefined ? "" : u.startsWith(" ") || u === "°" || u === "" ? u : ` ${u}`}`));
    });
    if (hasFan) {
      const fixed = (this._st("Betriebsart") || {}).state === "eco_comfort" || boost;
      const set = this._pending && Date.now() - this._pending.at < 8000 && this._num("Luefterstufe") !== this._pending.n ? this._pending.n : this._num("Luefterstufe");
      if (this._pending && set !== this._pending.n) this._pending = null;
      R.querySelectorAll(".fan button").forEach(b => { cardAttr(b, "aria-pressed", !fixed && +b.dataset.n === set ? "true" : "false"); cardAttr(b, "disabled", fixed || offline); });
      cardSet($("lvl-note"), "textContent", boost ? t.boost : fixed ? t.auto : "");
    }
    if (hasWater) {
      const w = this._num("WarmwasserIstTemperatur"), sh = this._num("WarmwasserDuschminuten"), ch = this._num("WarmwasserLadezustand");
      if (compact) cardSet($("w-short"), "textContent", [w === null ? "–" : `${this._fmt(w, 0)}°`, sh === null ? null : `${this._fmt(sh, 0)} min`].filter(Boolean).join("\u2002\u2002"));
      else {
        cardSet($("w-temp"), "textContent", w === null ? "–" : `${this._fmt(w, 0)}°`);
        cardSet($("w-shower"), "textContent", sh === null ? "" : `, ${cardFill(this.t.shower, { m: this._fmt(sh, 0) })}`);
        const pct = `${Math.max(0, Math.min(100, ch ?? (w === null ? 0 : (w - 20) / 35 * 100))).toFixed(0)}%`;
        if ($("w-bar").style.width !== pct) $("w-bar").style.width = pct;
      }
    }
  }

  _more(key) { const id = this._id(key); if (id) this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: id }, bubbles: true, composed: true })); }
  _go() { history.pushState(null, "", "/proxon"); window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } })); }
  _level(n) {
    if (n === this._num("Luefterstufe")) return;
    this._pending = { n, at: Date.now() }; this._render();
    this._hass.callService("number", "set_value", { entity_id: this._id("Luefterstufe"), value: n }).catch(() => { this._pending = null; this._render(); });
  }
}

// one room, like its tile on the page: − and + change the target (sent once, 0.6 s after the last tap), a tap opens its details
class ProxonRoomCard extends ProxonCard {
  static getConfigElement() { return document.createElement("proxon-room-card-editor"); }
  static getStubConfig(hass) { const r = ((((((hass || {}).panels || {}).proxon || {}).config || {}).rooms || [])[0]) || {}; return { room: r.n ?? 1 }; }
  setConfig(c) { this._cfg = { ...(c || {}) }; this._sig = ""; if (this._hass) this._render(); }
  getCardSize() { return 3; }
  getGridOptions() { return { columns: 6, rows: "auto", min_columns: 4 }; }
  get _n() { return this._cfg.room ?? (((this._page || {}).config || {}).rooms || [{}])[0].n; }

  _render() {
    if (!this._hass) return;
    const t = this.t, state = !this._page ? "page" : !this._st(`NBE${this._n}Thermostat`) ? "room" : "ok", sig = [state, this._n, this._hass.language].join("|");
    if (sig !== this._sig) {
      this._sig = sig;
      this.shadowRoot.innerHTML = `<style>${CARD_CSS}</style><ha-card class="rc">${state !== "ok" ? `<div class="miss">${state === "page" ? t.noPage : t.room.none}</div>` : `
        <button class="r-top" id="r-open"><span class="r-n"><span id="r-name"></span><svg class="r-fl" id="r-fl" viewBox="0 0 28 37" role="img" aria-label="${t.room.heats}" hidden>
          <path d="M14 0C20 12 28 16 26 28 24 37 4 37 2 28 0 19 8 14 14 0Z" fill="#ff6a2b"/><path d="M14 13C16 19 21 22 19 28 18 32 10 32 9 28 8 23 13 20 14 13Z" fill="#ffd166"/></svg></span><b class="r-t" id="r-t">–</b></button>
        <div class="r-step"><button data-d="-1" aria-label="${t.room.colder}">−</button><span><small id="r-l">${t.room.target}</small><b id="r-v">–</b></span><button data-d="1" aria-label="${t.room.warmer}">+</button></div>`}</ha-card>`;
      const R = this.shadowRoot;
      R.querySelectorAll(".r-step button").forEach(b => b.addEventListener("click", () => this._step(+b.dataset.d)));
      const open = R.getElementById("r-open"); if (open) open.addEventListener("click", () => this._more(`NBE${this._n}Thermostat`));
    }
    if (this._page) this._paint();
    if (state === "ok") this._draw();
  }

  _draw() {
    const t = this.t, R = this.shadowRoot, $ = id => R.getElementById(id), c = this._st(`NBE${this._n}Thermostat`), a = c.attributes, el = this._st(`NBE${this._n}Waermeelement`);
    if (this._want && (Math.abs(a.temperature - this._want.v) < .01 || Date.now() - this._want.at > 8000)) this._want = null;
    const ok = c.state !== "unavailable", v = this._want ? this._want.v : a.temperature, deg = (x, d) => (Number.isFinite(x) ? `${this._fmt(x, d)}°` : "–"), heat = ok && (el || {}).state === "heating";
    const at = Date.parse((this._st(`NBE${this._n}WarmUm`) || {}).state);
    cardSet($("r-name"), "textContent", this._cfg.name || (a.friendly_name || `NBE${this._n}`).replace(/^Proxon\s+(Demo\s+)?/, ""));
    cardSet($("r-t"), "textContent", ok ? deg(a.current_temperature, 1) : "–"); cardSet($("r-v"), "textContent", ok ? deg(v, Number.isInteger(v) ? 0 : 1) : "–");
    cardSet($("r-l"), "textContent", ok && at > Date.now() ? cardFill(t.room.at, { t: new Date(at).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" }) }) : t.room.target);
    cardAttr($("r-fl"), "hidden", !heat); cardAttr(this, "heat", heat);
    const [dn, up] = R.querySelectorAll(".r-step button"); cardAttr(dn, "disabled", !ok || v <= a.min_temp); cardAttr(up, "disabled", !ok || v >= a.max_temp);
  }

  _step(d) {
    const c = this._st(`NBE${this._n}Thermostat`), a = c.attributes, step = a.target_temp_step || .5, base = this._want ? this._want.v : a.temperature;
    if (!Number.isFinite(base)) return;
    const v = Math.min(a.max_temp, Math.max(a.min_temp, Math.round((base + d * step) / step) * step));
    this._want = { v, at: Date.now() }; this._draw(); clearTimeout(this._timer);
    this._timer = setTimeout(() => {
      this._want = { v, at: Date.now() };
      this._hass.callService("climate", "set_temperature", { entity_id: c.entity_id, temperature: v }).catch(() => { this._want = null; this._render(); });
    }, 600);
  }
}

class ProxonRoomCardEditor extends HTMLElement {
  setConfig(c) { this._cfg = { ...(c || {}) }; this._draw(); }
  set hass(h) { this._hass = h; this._draw(); }
  _draw() {
    if (!this._hass || !this._cfg) return;
    const t = CARD_TEXT[(this._hass.language || "en").startsWith("de") ? "de" : "en"].room, page = (((this._hass.panels || {}).proxon || {}).config) || {};
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", e => {
        const { room, name } = { ...this._cfg, ...e.detail.value }, next = { ...this._cfg, room: Number(room) };
        if (name) next.name = name; else delete next.name;
        this._cfg = next; this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: next }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    const label = n => ((((this._hass.states[(page.entities || {})[`NBE${n}Thermostat`]] || {}).attributes || {}).friendly_name) || `NBE${n}`).replace(/^Proxon\s+(Demo\s+)?/, "");
    this._form.hass = this._hass;
    this._form.schema = [{ name: "room", selector: { select: { mode: "dropdown", options: (page.rooms || []).map(r => ({ value: String(r.n), label: label(r.n) })) } } }, { name: "name", selector: { text: {} } }];
    this._form.computeLabel = s => (s.name === "room" ? t.pick : t.title);
    this._form.data = { ...this._cfg, room: String(this._cfg.room ?? "") };
  }
}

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
.fan { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
.fan button { text-align: center; padding: 8px 0; border-radius: 10px; font-weight: 600; background: var(--px-tile, var(--secondary-background-color, rgba(127,127,127,.1))); transition: background .15s, color .15s; }
.fan button[aria-pressed="true"] { background: var(--px-accent); color: #fff; }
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
@media (prefers-reduced-motion: reduce) { .fan button, .bar i { transition: none; } }
/* the room card */
.rc { gap: 10px; align-content: space-between; }
.r-top { display: grid; gap: 4px; min-width: 0; }
.r-n { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 26px; font-size: .9375rem; font-weight: 600; min-width: 0; }
.r-n span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.r-fl { height: 22px; stroke: none; } .r-fl[hidden] { display: none; }
.r-t { font-size: 2.125rem; line-height: 1.05; font-weight: 700; letter-spacing: -.03em; font-variant-numeric: tabular-nums; }
.r-step { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
.r-step button { flex: none; width: 44px; height: 44px; border-radius: 50%; text-align: center; font-size: 1.25rem; background: var(--px-tile, rgba(127,127,127,.1)); transition: transform .12s, box-shadow .16s, color .16s; }
.r-step button:disabled { opacity: .35; cursor: default; }
.r-step button:not(:disabled):active { transform: scale(.94); }
.r-step > span { display: grid; justify-items: center; line-height: 1.2; min-width: 0; }
.r-step small { font-size: .75rem; color: var(--px-fg2, var(--secondary-text-color)); white-space: nowrap; }
.r-step b { font-weight: 600; font-variant-numeric: tabular-nums; }
@media (hover: hover) { .r-top:hover .r-t, .r-step button:not(:disabled):hover { color: var(--px-accent); } }
@media (prefers-reduced-motion: reduce) { .r-step button { transition: none; } }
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
:host([look="soft"]) .fan button[aria-pressed="true"] { background: var(--px-cap); color: var(--px-cap-ink); box-shadow: var(--px-lift); }
:host([look="soft"]) .fan button:not(:disabled):active { box-shadow: inset 2px 2px 5px #0000004d; transform: scale(.96); }
:host([look="soft"]) .bar { box-shadow: inset 1px 1px 2px var(--px-lo), inset -1px -1px 2px var(--px-hi); }
:host([look="soft"]) .r-step { padding: 4px; margin: 0 -4px; border-radius: 999px; background: linear-gradient(145deg, var(--px-dn), var(--px-up)); box-shadow: inset 3px 3px 8px var(--px-lo), inset -3px -3px 7px var(--px-hi); }
:host([look="soft"]) .r-step button { background: var(--px-cap); color: #14202d; box-shadow: var(--px-lift); }
:host([look="soft"]) .r-step button:disabled { box-shadow: none; }
:host([look="soft"]) .r-step button:not(:disabled):active { box-shadow: inset 2px 2px 5px #14202d4d; }
@media (hover: hover) { :host([look="soft"]) .r-step button:not(:disabled):hover { color: var(--px-cap-ink); } }
:host([look="soft"][heat]) ha-card { background: radial-gradient(120% 95% at 50% 112%, #ff6a2bc7, #ff6a2b61 38%, transparent 72%), linear-gradient(145deg, var(--px-up), var(--px-dn)); box-shadow: 4px 5px 14px #0000002e, 0 10px 28px -6px #ff6a2b8c, inset 1px 1px 0 var(--px-rim); }
:host([look="soft"]) .r-fl { filter: drop-shadow(0 0 7px #ff6a2bcc); }
:host([look="desk"]) { --px-track: var(--px-line); --px-fg: #111619; --px-fg2: #4b555d; --px-tile: transparent; --px-line: #c9d0d5; --px-mono: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace; }
:host([look="desk"][dark]) { --px-fg: #e8edf0; --px-fg2: #a3afb8; --px-line: #262d33; }
:host([look="desk"]) ha-card { background: #f6f7f8; border: 1px solid var(--px-line); border-radius: 6px; box-shadow: none; }
:host([look="desk"][dark]) ha-card { background: #12161a; }
:host([look="desk"]) .name { font: 700 .875rem/1 var(--px-mono);  }
:host([look="desk"]) .tl, :host([look="desk"]) .ll, :host([look="desk"]) .row span { font-family: var(--px-mono); font-size: .6875rem;  }
:host([look="desk"]) .tv, :host([look="desk"]) .row b, :host([look="desk"]) #w-temp { font-family: var(--px-mono); font-weight: 600; }
:host([look="desk"]) .tile, :host([look="desk"]) .fan button { border: 1px solid var(--px-line); border-radius: 4px; }
:host([look="desk"]) .fan button { font-family: var(--px-mono); }
:host([look="desk"]) .chip, :host([look="desk"]) .notice { border-radius: 4px; font-family: var(--px-mono); font-size: .75rem; letter-spacing: .04em; }
:host([look="desk"]) .bar, :host([look="desk"]) .bar i { border-radius: 0; }
:host([look="tiles"]) { --px-fg: #12161c; --px-fg2: #3f4855; --px-tile: #eceef1; --px-line: rgba(18,22,28,.1); }
:host([look="tiles"][dark]) { --px-fg: #e9edf2; --px-fg2: #c3cad4; --px-tile: #0c0f14; --px-line: #1f2836; }
:host([look="tiles"]) ha-card { background: #ffffff; border: 1px solid var(--px-line); border-radius: 16px; box-shadow: none; }
:host([look="tiles"][dark]) ha-card { background: #12171e; }
:host([look="tiles"]) .r-t { font-family: "Antonio", "Oswald", "Roboto Condensed", "Arial Narrow", sans-serif; letter-spacing: 0; font-size: 2.75rem; }
:host([look="desk"]) .r-step button { border: 1px solid var(--px-line); border-radius: 4px; } :host([look="desk"]) .r-t, :host([look="desk"]) .r-step b { font-family: var(--px-mono); font-weight: 600; }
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
    const opts = Object.keys(CARD_VALUES).map(k => ({ value: k, label: t[CARD_VALUES[k][1]] }));
    this._form.hass = this._hass;
    this._form.schema = [
      { name: "size", selector: { select: { mode: "box", options: [{ value: "normal", label: t.e.normal }, { value: "compact", label: t.e.compact }] } } },
      { name: "show", selector: { select: { multiple: true, mode: "list", options: opts } } },
      { name: "fan", selector: { boolean: {} } }, { name: "water", selector: { boolean: {} } },
    ];
    this._form.computeLabel = s => t.e[s.name] || s.name;
    this._form.data = { fan: true, water: true, ...this._cfg };
  }
}

if (!customElements.get("proxon-card")) customElements.define("proxon-card", ProxonCard);
if (!customElements.get("proxon-card-editor")) customElements.define("proxon-card-editor", ProxonCardEditor);
if (!customElements.get("proxon-room-card")) customElements.define("proxon-room-card", ProxonRoomCard);
if (!customElements.get("proxon-room-card-editor")) customElements.define("proxon-room-card-editor", ProxonRoomCardEditor);
window.customCards = window.customCards || [];
for (const [type, room] of [["proxon-card", false], ["proxon-room-card", true]]) {
  if (window.customCards.some(c => c.type === type)) continue;
  const de = (navigator.language || "").startsWith("de"), text = CARD_TEXT[de ? "de" : "en"], own = room ? text.room : text;
  window.customCards.push({ type, name: own.name, description: own.desc, preview: true,
    documentationURL: de ? "https://github.com/Olf1337/ha-proxon-control#dashboard-karte" : "https://github.com/Olf1337/ha-proxon-control/blob/main/README.en.md#dashboard-card" });
}
