"""Drives the "Proxon" page in a real browser (Chrome through Playwright) for tests/test_panel_page.py.

Run as its own process (the Home Assistant test harness blocks sockets and threads that a browser needs):
    python tests/panel_page.py input.json
input.json holds the page's configuration, the entity states of a set-up test unit and the path of the script. The page
gets a stand-in for Home Assistant's `hass` object that records every action. The findings are printed as JSON; the test
decides what is right.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

HARNESS = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<style>html, body { margin: 0; }</style></head><body></body></html>"""

# a stand-in for Home Assistant: the states, a record of actions, and the hooks the page uses
BOOT = """([config, states, narrow]) => {
  window.calls = []; window.reject = {};
  const hass = {
    states, language: "de", themes: { darkMode: false }, user: { is_admin: true },
    callService: async (domain, service, data) => {
      window.calls.push([domain, service, data]);
      const why = window.reject[`${domain}.${service}:${data.entity_id}`];
      if (why) throw why;
    },
    formatEntityState: (st, s) => s ?? st.state,
    config: { currency: "EUR" },
    // a user who knows the page and has seen everything new (else the choice of the view opens)
    callWS: async msg => { window.ws.push(msg); return window.wsAnswer ? window.wsAnswer(msg)
      : msg.type === 'frontend/get_user_data' && msg.key === 'proxon_control_news' ? { value: Object.assign([], { includes: () => true }) } : {}; },
  };
  window.ws = [];
  window.hassFake = hass;
  const el = document.createElement("proxon-panel");
  el.narrow = narrow; el.panel = { config }; el.hass = hass;
  document.body.appendChild(el);
  window.panel = el; window.panelConfig = config;
}"""


SIZES = {"phone": ({"width": 375, "height": 812}, True), "wide": ({"width": 1100, "height": 800}, False)}


def run(data: dict, names: list[str]) -> dict:
    out: dict = {}
    script = Path(data["script"]).read_text(encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        try:
            for name in names:
                size, narrow = SIZES[name]
                page = browser.new_page(viewport=size, has_touch=narrow)
                errors: list[str] = []
                page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
                page.on("console", lambda m, errors=errors: errors.append(m.text) if m.type == "error" else None)
                page.set_content(HARNESS)
                page.add_script_tag(content=script)
                if data.get("card"):
                    page.add_script_tag(content=Path(data["card"]).read_text(encoding="utf-8"))
                page.evaluate(BOOT, [data["config"], data["states"], narrow])
                page.wait_for_timeout(300)
                out[name] = check(page, data)
                out[name]["errors"] = errors
                page.close()
        finally:
            browser.close()
    return out


def check(page, data: dict) -> dict:
    r: dict = {}
    js = lambda code, arg=None: page.evaluate(code, arg)  # noqa: E731
    root = "window.panel.shadowRoot"
    r["overflow_home"] = js("() => Math.max(document.documentElement.scrollWidth, window.panel.scrollWidth) - innerWidth")
    # a long line in the status row (three open windows) must not widen the cards; what opens is a link, what switches shows its switch
    r["heads"] = js(f"""() => {{ const R = {root}, card = R.getElementById('unit-card'), before = card.getBoundingClientRect().width;
      const chip = document.createElement('button'); chip.className = 'fchip run';
      chip.innerHTML = '<span class="fi"></span><b>Fenster offen: Heizen sperren</b><span class="ft">Wohnzimmer, Küche, Badezimmer, Schlafzimmer offen</span>';
      R.getElementById('status').append(chip); const after = card.getBoundingClientRect().width, fits = chip.getBoundingClientRect().right <= innerWidth; chip.remove();
      const seen = e => !!e && e.getBoundingClientRect().width > 0;
      return {{ grew: after - before, fits, opens: ['vent-open', 'hp-open', 't3-open', 'rooms-hist'].map(i => R.getElementById(i)).filter(seen).map(e =>
          [e.className, seen(e.querySelector('.chev-s')), !!e.querySelector('.switch')]),
        switches: ['boost', 'rod'].map(i => R.getElementById(i)).filter(seen).map(e => seen(e.querySelector('.switch'))) }}; }}""")
    # "Show less": the cards become short, saved for the user, no sheet opens; one alone on a phone, both while side by side
    r["fold"] = js(f"""async () => {{ const R = {root}, $ = i => R.getElementById(i), seen = e => e.getBoundingClientRect().height > 0, wait = () => new Promise(z => setTimeout(z, 150));
      const state = () => ['unit-card', 'water'].map(i => $(i).classList.contains('folded'));
      const saved = () => (window.ws.filter(m => m.type === 'frontend/set_user_data' && m.key === 'proxon_control_layout').pop() || {{ value: {{}} }}).value.fold;
      const tall = $('water').getBoundingClientRect().height, res = {{ start: state(), say: $('water-fold').textContent, pair: window.panel._foldPair() }};
      $('water-fold').click(); await wait();
      res.one = state(); res.saved = saved(); res.shorter = $('water').getBoundingClientRect().height < tall - 80; res.sheet = !$('sheet').hidden;
      res.say2 = [$('water-fold').textContent, $('water-fold').getAttribute('aria-expanded')];
      res.gone = [R.querySelector('.tankA'), $('w-chips'), $('w-t3-line')].some(seen); res.stay = [$('w-shower'), $('w-target')].every(seen);
      res.wide = document.documentElement.scrollWidth - innerWidth;
      if (!state()[0]) {{ $('unit-fold').click(); await wait(); }}
      res.both = state(); res.picture = seen(R.querySelector('#unit-card svg.diagram')); res.temps = [...R.querySelectorAll('#unit-card .unit-temps > div')].filter(seen).length;
      res.chips = seen(R.querySelector('#unit-card .unit-chips'));
      $('unit-fold').click(); await wait(); if (state()[1]) {{ $('water-fold').click(); await wait(); }}
      res.end = [state(), saved()]; return res; }}""")
    # side by side both fold together; one folded alone on a phone leaves both open there
    size = page.viewport_size
    # narrow phones: no value under − or + of its tile, in the tiles side by side and in the tile wall's grid; the tabs stay on the screen;
    # also with a wide font, as phones other than Apple's have one
    if size["width"] < 600:
        r["narrow"] = {}
        for w in (320, 340, 360, 375, 390):
            page.set_viewport_size({"width": w, "height": 812})
            page.wait_for_timeout(150)
            r["narrow"][w] = js(f"""() => {{ const p = window.panel, R = {root}, c = p._config, out = [], n = [];
              const look = l => {{ p._config = {{ ...c, look: l, tiles: {{ layout: 'grid', size: 'small' }} }}; p._update(); }};
              for (const [l, font] of [['soft', ''], ['soft', 'Verdana, "DejaVu Sans", sans-serif'], ['tiles', '']]) {{
                look(l); p.style.setProperty('--font', font); const rooms = [...R.querySelectorAll('#floors .room')];
                rooms.forEach(e => {{ const was = e.classList.contains('open'); if (l === 'tiles') e.classList.add('open');
                  const v = e.querySelector('.tv'), s = e.querySelector('.rs-v small'), old = [v.textContent, s.textContent];
                  v.textContent = '21,5°'; s.textContent = w <= 350 ? '15:48' : 'um 15:48';
                  const [a, b] = [...e.querySelectorAll('.rs-btn')].map(x => x.getBoundingClientRect());
                  for (const x of [v, s]) {{ const g = document.createRange(); g.selectNodeContents(x); const q = g.getBoundingClientRect(); n.push(1);
                    if (q.left < a.right || q.right > b.left) out.push([l + (font && ' wide'), x.textContent, Math.round(q.left - a.right), Math.round(b.left - q.right)]); }}
                  [v.textContent, s.textContent] = old; e.classList.toggle('open', was); }}); }}
              p.style.removeProperty('--font'); p._config = c; p._update(); const t = R.querySelector('.tabs').getBoundingClientRect();
              return [n.length > 0, out, t.left >= 0 && t.right <= innerWidth, document.documentElement.scrollWidth - innerWidth]; }}""".replace("w <= 350", f"{w} <= 350"))
        page.set_viewport_size(size)
        page.wait_for_timeout(200)
    fold = f"""() => ['unit-card', 'water'].map(i => {root}.getElementById(i).classList.contains('folded'))"""
    if size["width"] > 600:
        js(f"() => {root}.getElementById('water-fold').click()")
        page.set_viewport_size({"width": 1500, "height": 900})
        page.wait_for_timeout(300)
        r["fold_pair"] = [js("() => window.panel._foldPair()"), js(fold)]
        js(f"() => {root}.getElementById('unit-fold').click()")
        r["fold_pair"].append(js(fold))
        js(f"() => {root}.getElementById('water-fold').click()")
        r["fold_pair"].append(js(fold))
        page.set_viewport_size(size)
        page.wait_for_timeout(300)
    r["sliders"] = js(f"() => {root}.querySelectorAll('.slider, input[type=range]').length")
    # the four air temperatures: in the picture on wide screens, large below it on a phone
    r["unit_temps"] = js(f"""() => [getComputedStyle({root}.querySelector('.unit-temps')).display,
      [...{root}.querySelectorAll('.unit-temps b')].map(b => b.textContent), getComputedStyle({root}.getElementById('v-fresh').closest('.dg-end')).display]""")

    # a sideways swipe over the hot-water card and a room tile changes nothing
    for sel in ("#water", ".room"):
        box = js(f"(s) => {{ const e = {root}.querySelector(s); e.scrollIntoView({{block: 'center'}}); const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }}", sel)
        x, y = box[0] + box[2] * 0.2, box[1] + box[3] * 0.4
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + box[2] * 0.6, y + 6, steps=8)
        page.mouse.up()
    page.wait_for_timeout(900)
    r["calls_after_swipes"] = [c for c in js("() => window.calls") if c[1] in ("set_value", "set_temperature")]
    js(f"() => {root}.getElementById('sheet').hidden || window.panel._closeSheet()")
    page.wait_for_timeout(400)

    # + on the hot-water card: one degree more, sent once after the taps
    js("() => { window.calls = []; }")
    before = js(f"() => {root}.getElementById('w-target').textContent")
    js(f"() => {{ const b = {root}.getElementById('w-up'); b.click(); b.click(); }}")
    page.wait_for_timeout(900)
    r["water_step"] = {"before": before, "after": js(f"() => {root}.getElementById('w-target').textContent"),
                       "calls": js("() => window.calls"), "sheet_open": js(f"() => !{root}.getElementById('sheet').hidden")}

    # a refused action shows the page's own hint
    sw = data["config"]["entities"].get("SolarWarmwasser")
    if sw:
        js("(e) => { window.reject['switch.turn_on:' + e] = { message: 'Sensor fehlt' }; window.panel._toggle('SolarWarmwasser'); }", sw)
        page.wait_for_timeout(400)
        r["toast"] = js(f"() => [{root}.getElementById('toast').hidden, {root}.getElementById('toast-text').textContent]")

    # the fan level: four buttons, a tap sends that level (disabled while the unit chooses it itself)
    js(f"() => {{ window.calls = []; window.panel._sheetVentilation({root}.getElementById('unit')); }}")
    page.wait_for_timeout(500)
    r["level_eco"] = js(f"() => [...{root}.querySelectorAll('#level button')].every(b => b.disabled)")
    # another mode than ECO comfort: the level is chosen by hand
    mode = data["config"]["entities"].get("Betriebsart")
    js("""(e) => { const h = window.hassFake, st = h.states[e]; const other = (st.attributes.options || []).find(o => o !== 'eco_comfort' && o !== st.state);
                   h.states = { ...h.states, [e]: { ...st, state: other } }; window.panel.hass = { ...h }; }""", mode)
    page.wait_for_timeout(300)
    r["level"] = js(f"""() => {{
      const b = [...{root}.querySelectorAll('#level button')];
      const free = b.find(x => !x.disabled && x.getAttribute('aria-pressed') !== 'true');
      if (free) free.click();
      return {{ buttons: b.length, auto: b.every(x => x.disabled), chosen: free ? +free.dataset.n : null }};
    }}""")
    page.wait_for_timeout(300)
    r["level"]["calls"] = js("() => window.calls")
    js("() => window.panel._closeSheet()")
    page.wait_for_timeout(400)

    # a switched-on function: a chip in the status row that opens its settings
    leg = data["config"]["entities"].get("LegionellenGeplant")
    if leg:
        js("""(e) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: 'on' } }; window.panel.hass = { ...h }; }""", leg)
        page.wait_for_timeout(500)
        r["chips"] = js(f"() => [...{root}.querySelectorAll('#status .fchip')].map(c => c.getAttribute('aria-label'))")
        js(f"() => {root}.querySelector('#status .fchip').click()")
        page.wait_for_timeout(600)
        r["chip_opens"] = js("() => [window.panel._current, window.panel._section]")

    # the legionella check in the health check: a warning after 7 days, none while the check is switched off
    r["legCheck"] = js("""() => { const P = window.panel, hs = P._hass, c = P.id('LegionellenPruefung'), k = P.id('T300LegionellenZaehler'); if (!c || !k) return null;
        const at = check => { P.hass = { ...hs, states: { ...hs.states, [c]: { ...hs.states[c], state: check }, [k]: { ...hs.states[k], state: '240' } } };
            const h = P._health().find(x => x.k === 'T300LegionellenZaehler'); return h ? [h.lvl, Object.values(h).find(v => v === 'länger als 7 Tage her' || v === 'Prüfung ausgeschaltet')] : null; };
        const out = [at('on'), at('off')]; P.hass = hs; return out; }""")

    # energy: stacked columns per day (week, month) or month (year); earlier periods from Home Assistant's statistics
    js(f"() => {root}.getElementById('tab-energy').click()")
    page.wait_for_timeout(500)
    cols = f"() => [{root}.querySelectorAll('.e-col').length, {root}.getElementById('e-total').textContent, {root}.getElementById('e-empty').hidden]"
    r["energy"] = {"shown": js(f"() => !{root}.getElementById('v-energy').hidden"), "parts": js("() => window.panel._eParts().map(p => p.k)"),
                   "week": js(cols), "overflow": js("() => Math.max(document.documentElement.scrollWidth, window.panel.scrollWidth) - innerWidth")}
    for per in ("month", "year"):
        js(f"(p) => {root}.querySelector(`#e-per button[data-p='${{p}}']`).click()", per)
        page.wait_for_timeout(300)
        r["energy"][per] = js(cols)
    # the year before: without statistics empty (and no further back), with rows their sum
    js(f"() => {root}.getElementById('e-prev').click()")
    page.wait_for_timeout(300)
    r["energy_empty_year"] = js(f"() => [{root}.getElementById('e-title').textContent, {root}.getElementById('e-empty').hidden, {root}.getElementById('e-prev').disabled]")
    js("""() => {
      const y = new Date().getFullYear() - 1;
      window.wsAnswer = msg => Object.fromEntries(msg.statistic_ids.map(id => [id, [{ start: new Date(y, 0, 1).getTime(), change: 100 },
        { start: new Date(y, 5, 1).getTime(), change: 20.5 }]]));
      window.panel._eStats = {}; window.panel._updateEnergy();
    }""")
    page.wait_for_timeout(300)
    r["energy_year"] = js(f"""() => [{root}.getElementById('e-total').textContent, {root}.getElementById('e-key').textContent,
      [...{root}.querySelectorAll('.e-col')].filter(c => c.children.length).length]""")
    js(f"() => {{ window.wsAnswer = null; {root}.querySelector('#e-per button[data-p=week]').click(); }}")
    page.wait_for_timeout(300)
    # Home Assistant's time zone, not the browser's (Kiritimati, UTC+14, no daylight saving): last week's Monday row lands on
    # Monday; Monday had a cost sensor (1,00 €), Tuesday not yet (4 kWh at the fixed 25 ct = 1,00 €)
    js("""() => {
      const h = window.hassFake; h.config = { currency: 'EUR', time_zone: 'Pacific/Kiritimati' }; window.panel.hass = { ...h };
      window.panel._config.price = 25; window.panel._config.entities.Stromkosten = 'sensor.test_cost';
      const k = new Date(Date.now() + 14 * 3600e3), back = (k.getUTCDay() + 6) % 7 + 7;
      const mon = Date.UTC(k.getUTCFullYear(), k.getUTCMonth(), k.getUTCDate() - back) - 14 * 3600e3, tue = mon + 86400e3;
      const E = window.panel._config.entities;
      window.wsAnswer = msg => ({ [E.EnergieKompressor]: [{ start: mon, change: 10 }, { start: tue, change: 4 }],
        [E.EnergieGesamt]: [{ start: mon, change: 10 }, { start: tue, change: 4 }], 'sensor.test_cost': [{ start: mon, change: 1 }] });
      window.panel._eStats = {}; window.panel._eOff = -1; window.panel._updateEnergy();
    }""")
    page.wait_for_timeout(300)
    r["energy_tz"] = js(f"""() => ({{ cols: [...{root}.querySelectorAll('.e-col')].map(c => c.children.length), total: {root}.getElementById('e-total').textContent,
      sub: {root}.getElementById('e-sub').textContent }})""")
    # heat recovery over the period: the daily means as a line, their average and range
    r["recovery"] = js(f"""() => new Promise(done => {{
      const k = new Date(Date.now() + 14 * 3600e3), back = (k.getUTCDay() + 6) % 7 + 7;
      const mon = Date.UTC(k.getUTCFullYear(), k.getUTCMonth(), k.getUTCDate() - back) - 14 * 3600e3, tue = mon + 86400e3;
      const id = window.panel._config.entities.Waermerueckgewinnung, before = window.wsAnswer;
      window.wsAnswer = msg => msg.types && msg.types.includes('mean') ? {{ [id]: [{{ start: mon, mean: 80 }}, {{ start: tue, mean: 84 }}] }} : before(msg);
      window.panel._eRec = {{}}; window.panel._updateEnergy();
      setTimeout(() => done([{root}.getElementById('e-rec-card').hidden, {root}.getElementById('e-rec-avg').textContent,
        {root}.getElementById('e-rec-sub').textContent, {root}.querySelectorAll('#e-rec circle').length]), 300); }})""")
    # the shown period as a CSV download: one row per day, kWh per part and the total (German: ";" and a decimal comma)
    r["energy_csv"] = js(f"""async () => {{
      let blob = null, name = null; const make = URL.createObjectURL, click = HTMLAnchorElement.prototype.click;
      URL.createObjectURL = b => {{ blob = b; return 'blob:test'; }}; HTMLAnchorElement.prototype.click = function () {{ name = this.download; }};
      {root}.getElementById('e-csv').click();
      URL.createObjectURL = make; HTMLAnchorElement.prototype.click = click;
      return {{ name, text: blob ? await blob.text() : null }};
    }}""")
    # compared with the week before: a mark per column, the difference over finished days; the period as a table
    r["energy_cmp"] = js(f"""() => {{
      const E = window.panel._config.entities, shown = window.panel._ePeriod().start.getTime();
      window.wsAnswer = msg => {{ const s = new Date(msg.start_time).getTime(), mine = s === shown, day = 86400e3;
        return {{ [E.EnergieKompressor]: [{{ start: s + 3600e3, change: mine ? 10 : 5 }}, {{ start: s + day + 3600e3, change: mine ? 4 : 5 }}] }}; }};
      window.panel._eStats = {{}}; {root}.getElementById('e-cmp').click();
      return null;
    }}""")
    page.wait_for_timeout(400)
    r["energy_cmp"] = js(f"""() => ({{ pressed: {root}.getElementById('e-cmp').getAttribute('aria-pressed'), sub: {root}.getElementById('e-sub').textContent,
      marks: {root}.querySelectorAll('.e-pm').length, head: [...{root}.querySelectorAll('#e-table .e-tbl th')].map(x => x.textContent),
      total: [...{root}.querySelectorAll('.e-tbl tr.sum td')].map(x => [...x.childNodes].map(n => n.textContent).join(' ').trim()) }})""")
    r["energy_csv_cmp"] = js(f"""async () => {{
      let blob = null; const make = URL.createObjectURL, click = HTMLAnchorElement.prototype.click;
      URL.createObjectURL = b => {{ blob = b; return 'blob:test'; }}; HTMLAnchorElement.prototype.click = function () {{}};
      {root}.getElementById('e-csv').click();
      URL.createObjectURL = make; HTMLAnchorElement.prototype.click = click;
      return blob ? (await blob.text()).split('\\r\\n').slice(0, 3) : null;
    }}""")
    js(f"() => {{ {root}.getElementById('e-cmp').click(); }}")
    page.wait_for_timeout(200)
    r["energy_cmp_off"] = js(f"() => [{root}.querySelectorAll('.e-pm').length, {root}.getElementById('e-sub').textContent.includes('Vorwoche')]")
    # a failed query: said so, not "no values", and earlier periods stay reachable; tried again later
    js("() => { window.wsAnswer = () => { throw new Error('recorder down'); }; window.panel._eStats = {}; window.panel._updateEnergy(); }")
    page.wait_for_timeout(300)
    r["energy_failed"] = js(f"() => [{root}.getElementById('e-failed').hidden, {root}.getElementById('e-empty').hidden, {root}.getElementById('e-prev').disabled]")
    # the running period is fetched again every hour (its finished days change after midnight)
    js("() => { window.wsAnswer = null; window.panel._eOff = 0; window.panel._eStats = {}; window.panel._updateEnergy(); }")
    page.wait_for_timeout(200)
    r["energy_tags"] = js("() => Object.keys(window.panel._eStats)")
    js("""() => { const h = window.hassFake; h.config = { currency: 'EUR' }; delete window.panel._config.entities.Stromkosten;
                  window.panel._config.price = null; window.panel.hass = { ...h }; }""")
    page.wait_for_timeout(200)
    # costs: without a price a hint; with a fixed price (25 ct/kWh) so far and expected, worked out from the consumption
    cost = f"""() => ({{ hint: !{root}.getElementById('e-cost-none').hidden, rows: [...{root}.querySelectorAll('#e-cost-run .e-run')].map(r => r.innerText),
      today: window.panel._eSum(['EnergieGesamt'], 'Heute') }})"""
    r["cost_none"] = js(cost)
    today = data["config"]["entities"]["EnergieGesamtHeute"]
    js("""(e) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: '4.0' } }; window.panel.hass = { ...h };
                   window.panel._config.price = 25; window.panel._updateEnergy(); }""", today)
    page.wait_for_timeout(200)
    r["cost"] = js(cost)
    js("() => { window.panel._config.price = null; window.panel._updateEnergy(); }")
    page.wait_for_timeout(300)

    # the look "Relief" is the default (also for the retired glass): a heating room carries its class, the chosen tab is a
    # bright key that glides to its new place, the room's target sits in a well; nothing runs out sideways
    r["relief"] = js(f"""async () => {{ const p = window.panel, s = {root}, out = {{}}, css = (q, x, w) => getComputedStyle(s.querySelector(q), w)[x];
      out.on = [undefined, 'soft', 'glass'].map(l => {{ p._config.look = l; p.hass = {{ ...window.hassFake }}; return p.hasAttribute('softui'); }});
      out.others = ['desk', 'tiles'].map(l => {{ p._config.look = l; p.hass = {{ ...window.hassFake }}; return p.hasAttribute('softui'); }});
      p._config.look = 'soft'; p._tab('home', true); p.hass = {{ ...window.hassFake }};
      out.heat = [...p._rooms].map(([n, t]) => [t.el.classList.contains('heat'), p._room(n).element === 'heating']);
      out.key = css('#tab-home', 'boxShadow', '::before') !== 'none'; out.well = css('.room-step', 'boxShadow').includes('inset');
      s.getElementById('tab-energy').click(); await new Promise(z => requestAnimationFrame(() => requestAnimationFrame(z)));
      out.glide = s.getElementById('tab-energy').getAnimations({{ subtree: true }}).some(a => a.effect.pseudoElement === '::before');
      p._tab('home', true); p._tab('energy', true);  // settled: while a view slides in, the page counts as wider
      await new Promise(z => setTimeout(z, 200)); out.overflow = Math.max(document.documentElement.scrollWidth, p.scrollWidth) - innerWidth; return out; }}""")
    # the relief's colour, the glowing tank, and a value that rolls to its new figure (its text is right at once)
    r["life"] = js(f"""async () => {{ const p = window.panel, s = {root}, out = {{}}, acc = () => getComputedStyle(p).getPropertyValue('--accent').trim();
      p._config.look = 'soft'; p._tab('home', true); p.hass = {{ ...window.hassFake }};
      out.colors = [undefined, 'blue', 'amber', 'rose'].map(a => {{ p._config.accent = a; p.hass = {{ ...window.hassFake }}; return acc(); }}); p._config.accent = undefined;
      const h = window.hassFake, was = h.states, relay = p.id('T300RelaisKompressor'), tank = s.querySelector('.tankA'), hot = v => {{
        h.states = {{ ...h.states, [relay]: {{ ...h.states[relay], state: v }} }}; p.hass = {{ ...h }}; return tank.classList.contains('heat'); }};
      out.tank = relay ? [hot('on'), hot('off')] : null;
      const id = p.id('NBE1Thermostat') || p.id('NBE0Thermostat'), room = [...p._rooms].find(([n]) => p.id(`NBE${{n}}Thermostat`) === id)[1].el.querySelector('.rt-v'), a = h.states[id].attributes;
      const to = v => {{ h.states = {{ ...h.states, [id]: {{ ...h.states[id], attributes: {{ ...a, current_temperature: v }} }} }}; p.hass = {{ ...h }}; }};
      to(21.4); await new Promise(z => setTimeout(z, 700)); to(21.6);
      out.roll = [room.textContent, room.querySelectorAll('.roll').length]; await new Promise(z => setTimeout(z, 700));
      out.settled = [room.textContent, room.children.length];
      // the same in the room's window: the reading and the target (a tap on +); nothing rolls while it opens
      const n = [...p._rooms.keys()].find(k => p.id(`NBE${{k}}Thermostat`) === id), rolls = e => e.querySelectorAll('.roll').length; p._sheetRoom(n, null);
      const now = s.getElementById('r-now'), goal = s.getElementById('rt-out'); out.sheet = [rolls(now) + rolls(goal), s.getElementById('r-sub').textContent];
      await new Promise(z => setTimeout(z, 500)); to(21.9); out.sheet.push(now.textContent, rolls(now)); const g0 = goal.textContent;
      s.getElementById('rt-up').click(); out.sheet.push(goal.textContent !== g0, rolls(goal)); await new Promise(z => setTimeout(z, 520));
      out.sheet.push(now.children.length + goal.children.length);
      clearTimeout(p._roomTimers.get(n)); p._roomTimers.delete(n); p._pending.delete(n); p._closeSheet(); await new Promise(z => setTimeout(z, 400));
      h.states = was; p.hass = {{ ...h }}; return out; }}""")
    # the look "Leitstand" (control desk): its own home view - the page's diagram moved into the middle field, the air,
    # hot water and rooms as fields with their own controls; back in its card in the other looks; an unchanged update changes
    # nothing in the desk (iOS resets the scroll position on relayouts)
    js("() => { window.panel._config.look = 'desk'; window.panel.hass = { ...window.hassFake }; }")
    page.wait_for_timeout(300)
    r["desk"] = js(f"""() => new Promise(done => {{ const r = {root}, p = window.panel, out = {{}};
      out.on = p.hasAttribute('desk') && !r.getElementById('desk').hidden && r.getElementById('unit').parentElement.id === 'dk-unit';
      out.top = getComputedStyle(r.querySelector('.top')).display;
      out.supply = r.getElementById('dk-v-T1Zuluft').textContent; out.water = r.getElementById('dk-w-mid').textContent;
      out.channels = r.querySelectorAll('#dk-chan .dk-ch').length; out.rooms = r.querySelectorAll('#floors .room').length;
      out.overflow = Math.max(document.documentElement.scrollWidth, p.scrollWidth) - innerWidth;
      // the bar over the desk's pages (phone): a tap brings the page into view, the strip is as tall as that page
      const nav = r.getElementById('dk-nav'), box = r.getElementById('dk-pages'), cur = () => (nav.querySelector('[aria-current="true"]') || {{ dataset: {{}} }}).dataset.go;
      p._tab('home', true); p._dkPages(); out.nav = [nav.offsetWidth > 0, cur(), box.style.height];
      if (nav.offsetWidth) {{ box.scrollTo({{ left: box.scrollWidth, behavior: 'instant' }}); p._dkPages();
        const last = [...nav.children].filter(b => !b.hidden).sort((a, b) => a.style.order - b.style.order).pop().dataset.go;
        out.navLast = [cur() === last, box.style.height === `${{r.getElementById('dk-' + last).offsetHeight}}px`];
        box.scrollTo({{ left: 0, behavior: 'instant' }}); p._dkPages(); out.navFirst = cur() !== last;
        p._dkGo('water'); out.navGo = new Promise(z => setTimeout(() => z(cur()), 900)); }}
      window.calls = [];
      r.querySelector('#dk-levels button[data-n="3"]').click();
      out.level = window.calls.filter(c => c[0] === 'number').map(c => c[2].value);
      let n = 0; const seen = {{}};
      const mo = new MutationObserver(list => list.forEach(m => {{ if (m.target.closest && m.target.closest('#unit')) return;  // the diagram animates
        n++; const k = `${{m.type}}:${{m.attributeName || ''}}:${{m.target.id || m.target.className || m.target.nodeName}}`; seen[k] = (seen[k] || 0) + 1; }}));
      setTimeout(() => {{
        mo.observe(r.getElementById('desk'), {{ subtree: true, childList: true, characterData: true, attributes: true }});
        p.hass = {{ ...window.hassFake }}; p.hass = {{ ...window.hassFake }};
        setTimeout(() => {{ mo.disconnect(); out.quiet = n; out.seen = seen;
          p._config.look = 'soft'; p.hass = {{ ...window.hassFake }};
          out.back = !p.hasAttribute('desk') && r.getElementById('desk').hidden && !!r.getElementById('unit').closest('.top');
          Promise.resolve(out.navGo).then(v => {{ out.navGo = v; p._tab('energy', true); done(out); }}); }}, 300);
      }}, 1000);
    }})""")
    page.wait_for_timeout(200)

    # the look "Tile wall": the headline says whether everything runs, the unit as four tiles, a tap on a room opens it (- and +),
    # a second tap its details; the font comes from the integration's own files
    js(f"""() => {{ window.panel._config.look = 'tiles'; window.panel._config.static = '/proxon_control_static'; window.panel.hass = {{ ...window.hassFake }};
      {root}.getElementById('tab-home').click(); }}""")
    page.wait_for_timeout(300)
    r["tiles"] = js(f"""() => {{
      const room = {root}.querySelector('.rooms > .room'), sheet = {root}.getElementById('sheet');
      const before = [room.classList.contains('open'), getComputedStyle(room.querySelector('.rs-btn')).display];
      room.click();
      const opened = [room.classList.contains('open'), getComputedStyle(room.querySelector('.rs-btn')).display, sheet.hidden];
      room.querySelector('.room-temp').click();
      const closed = [room.classList.contains('open'), sheet.hidden];
      room.click(); room.querySelector('.room-name .nm').click();
      const details = !sheet.hidden; window.panel._closeSheet();
      return {{ on: window.panel.hasAttribute('tiles'), hero: {root}.getElementById('hero-h').textContent,
        heroShown: getComputedStyle({root}.getElementById('hero')).display, unit: getComputedStyle({root}.querySelector('.unit-temps')).display,
        picture: getComputedStyle({root}.querySelector('svg.diagram')).display, tint: room.style.getPropertyValue('--rt'), before, opened, closed, details,
        font: [...document.querySelectorAll('style')].some(x => x.textContent.includes('/proxon_control_static/fonts/antonio-latin.woff2')),
        overflow: Math.max(document.documentElement.scrollWidth, window.panel.scrollWidth) - innerWidth }};
    }}""")
    # the tile wall's options: all rooms in a grid, large tiles, a blue accent; the shower temperature from its entity
    r["tiles_opts"] = js(f"""() => {{
      window.panel._config.tiles = {{ layout: 'grid', size: 'large', accent: 'blue' }};
      const h = window.hassFake, te = window.panel._config.entities.DuschTemperatur;  // the shower temperature, as set on the page
      window.showerWas = h.states[te]; h.states = {{ ...h.states, [te]: {{ ...h.states[te], state: '38' }} }};
      window.panel.hass = {{ ...h }};
      const rooms = {root}.querySelector('.rooms'), cs = getComputedStyle(window.panel);
      return {{ display: getComputedStyle(rooms).display, width: cs.getPropertyValue('--tile-w').trim(), accent: cs.getPropertyValue('--accent').trim(),
        shower: {root}.getElementById('w-shower-wrap').textContent,
        overflow: Math.max(document.documentElement.scrollWidth, window.panel.scrollWidth) - innerWidth }};
    }}""")
    js("""() => { const h = window.hassFake, te = window.panel._config.entities.DuschTemperatur; h.states = { ...h.states, [te]: window.showerWas };
      window.panel._config.tiles = null; window.panel._config.look = 'soft'; window.panel.hass = { ...h }; }""")
    page.wait_for_timeout(200)
    # Settings → Look: the page's look is chosen here (admins), shown at once and saved through the integration's command;
    # a refused save puts the old look back
    r["look_page"] = js(f"""async () => {{
      const r = {root}, p = window.panel, out = {{ page: !!r.getElementById('page-look') }};
      window.ws = []; window.wsAnswer = m => ({{ look: m.look || 'soft', tiles: {{ layout: 'row', size: 'medium', accent: 'amber' }} }});
      r.querySelector('#look-look button[data-o=desk]').click();
      out.desk = p.hasAttribute('desk') && !p.hasAttribute('softui'); out.sent = window.ws.filter(m => m.type === 'proxon_control/look');
      out.tilesHidden = r.getElementById('look-tiles').hidden;
      await new Promise(res => setTimeout(res, 50));
      r.querySelector('#look-look button[data-o=tiles]').click();
      out.tiles = p.hasAttribute('tiles') && !r.getElementById('look-tiles').hidden;
      out.pressed = r.querySelector('#look-look button[aria-pressed=true]').dataset.o;
      await new Promise(res => setTimeout(res, 50));
      window.wsAnswer = () => {{ throw new Error('refused'); }};
      r.querySelector('#look-look button[data-o=soft]').click();
      await new Promise(res => setTimeout(res, 50));
      out.reverted = p.hasAttribute('tiles') && r.querySelector('#look-look button[aria-pressed=true]').dataset.o === 'tiles';
      window.wsAnswer = m => ({{ look: m.look || 'soft', tiles: {{ layout: 'row', size: 'medium', accent: 'amber' }} }});
      r.querySelector('#look-look button[data-o=soft]').click();
      await new Promise(res => setTimeout(res, 50));
      out.back = !p.hasAttribute('tiles') && p.hasAttribute('softui');
      window.wsAnswer = null;
      return out;
    }}""")

    # Settings → Look: the rooms as one line each, in every look: low, nothing cut off or too wide, - and + there at once
    r["rooms_small"] = js(f"""async () => {{
      const r = {root}, p = window.panel, out = {{}}, wait = ms => new Promise(res => setTimeout(res, ms));
      window.wsAnswer = m => ({{ rooms_size: m.rooms_size }}); window.ws = [];
      r.querySelector('#look-rooms_size button[data-o=compact]').click(); await wait(50);
      out.sent = window.ws.filter(m => m.type === 'proxon_control/look').map(m => m.rooms_size);
      out.pressed = r.querySelector('#look-rooms_size button[aria-pressed=true]').dataset.o;
      p._tab('home', true);
      for (const look of ['soft', 'desk', 'tiles']) {{
        p._config = {{ ...p._config, look }}; p._update(); p._drawLook(); await wait(150);
        const all = [...r.querySelectorAll(look === 'desk' ? '.dk-ch' : '.rooms > .room')].filter(e => e.offsetWidth);
        out[look] = {{ n: all.length, high: Math.max(...all.map(e => e.offsetHeight)), wide: Math.max(...all.map(e => e.scrollWidth - e.clientWidth)),
          keys: all.every(e => [...e.querySelectorAll('.rs-btn, .dk-ch-step button')].filter(b => b.offsetWidth > 30).length === 2),
          page: Math.max(document.documentElement.scrollWidth, p.scrollWidth) - innerWidth }};
        p.toggleAttribute('editing', true);  // arranging: the arrows leave the name free
        out[look].free = all.every(e => {{ const n = e.querySelector('.nm, .dk-ch-nm span').getBoundingClientRect(), b = e.querySelector('.ed-tools').getBoundingClientRect();
          return b.width > 90 && b.left >= n.right - 1 && b.right <= e.getBoundingClientRect().right; }});
        p.toggleAttribute('editing', false);
      }}
      out.rows = ['layout', 'size'].map(k => r.getElementById(`look-tiles_${{k}}`).closest('.row').hidden);
      p._config = {{ ...p._config, look: 'soft', rooms_size: 'normal' }}; p._update(); p._drawLook(); window.wsAnswer = null;
      out.back = !p.hasAttribute('rm-small'); p._tab('settings', true);
      return out;
    }}""")

    # settings: every section; the list stays in its column, nothing runs out sideways
    js(f"() => {root}.getElementById('tab-settings').click()")
    page.wait_for_timeout(400)
    sections = js(f"() => [...{root}.querySelectorAll('.sa-item')].map(b => b.dataset.p)")
    r["sections"] = sections
    r["settings"] = {}
    for sec in sections:
        js(f"(s) => {{ window.panel._closeSection(); {root}.querySelector(`.sa-item[data-p='${{s}}']`).click(); }}", sec)
        page.wait_for_timeout(450)
        r["settings"][sec] = js(f"""() => {{
          const r = {root}, list = r.querySelector('.sa-list').getBoundingClientRect(), page = r.getElementById('page-' + window.panel._section);
          const items = [...r.querySelectorAll('.sa-item')].map(i => i.getBoundingClientRect()).filter(b => b.width);
          const rows = [...page.querySelectorAll('.row, .day, .auto-head, .data-acts')].map(e => e.getBoundingClientRect()).filter(b => b.width);
          return {{
            overflow: Math.max(document.documentElement.scrollWidth, window.panel.scrollWidth) - innerWidth,
            items_out: items.filter(b => b.right > list.right + 1).length,
            rows_out: rows.filter(b => b.right > innerWidth + 1 || b.left < -1).length,
            rows: rows.length, shown: !page.hidden && page.getBoundingClientRect().width > 0,
            wide: [...r.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > innerWidth + 1)
              .slice(0, 5).map(e => `${{e.tagName}}.${{e.className}}#${{e.id}}`),  // what sticks out, for the message
          }};
        }}""")
    # next to the taller ventilation card the hot-water card has no empty strip below its target (wide screens)
    r["water_gap"] = js(f"""() => {{ const w = {root}.getElementById('water'), tiles = {root}.getElementById('w-chips'), set = tiles.hidden ? {root}.getElementById('w-set-wrap') : tiles;
      return Math.round(w.getBoundingClientRect().bottom - set.getBoundingClientRect().bottom); }}""")
    # cooling: a section with the release switch and its function chip while it is released; cooling with solar in the automations
    cool = data["config"]["entities"].get("GlobalKuehlungFreigabe")
    if cool:
        js("""(e) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: 'on' } }; window.panel.hass = { ...h }; }""", cool)
        page.wait_for_timeout(300)
        r["cool_chip"] = js(f"() => [...{root}.querySelectorAll('.fchip, .fn')].map(x => x.textContent.replace(/\\s+/g, ' ').trim()).filter(x => x.includes('Kühlung'))")
        js("""(e) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: 'off' } }; window.panel.hass = { ...h }; }""", cool)
        page.wait_for_timeout(200)
    # a room's key lock: a small lock in its tile (lit while locked) and a line in its sheet - shown, not switched
    lock_room = next((k[3:-12] for k in data["config"]["entities"] if k.startswith("NBE") and k.endswith("Tastensperre")), None)
    if lock_room:
        lid = data["config"]["entities"][f"NBE{lock_room}Tastensperre"]
        js("""(e) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: 'on' } }; window.panel.hass = { ...h }; }""", lid)
        page.wait_for_timeout(200)
        r["key_lock"] = js(f"""() => {{ const locks = [...{root}.querySelectorAll('.room .lock')].filter(l => !l.hidden);
          window.panel._sheetRoom({lock_room}, null); const line = {root}.getElementById('r-lock').textContent; window.panel._closeSheet();
          return {{ shown: locks.length, lit: locks.filter(l => l.classList.contains('on')).length, line, switch: !!{root}.getElementById('s-lock') }}; }}""")
        js("""(e) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: 'off' } }; window.panel.hass = { ...h }; }""", lid)
        page.wait_for_timeout(200)

    # the hot-water card: what really heats now (the T300 relays) while no automation heats
    relays = data["config"]["entities"]
    if "T300RelaisKompressor" in relays and "T300RelaisHeizstab" in relays:
        set_state = """([e, v]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: v } }; window.panel.hass = { ...h }; }"""
        said = f"() => {root}.getElementById('w-working').hidden ? null : {root}.getElementById('w-who').textContent"
        r["relay"] = []
        chip = f"() => {root}.getElementById('w-working').className"
        r["relay_class"] = []
        for pump, heater in (("on", "off"), ("off", "on"), ("off", "off")):
            js(set_state, [relays["T300RelaisKompressor"], pump])
            js(set_state, [relays["T300RelaisHeizstab"], heater])
            page.wait_for_timeout(150)
            r["relay"].append(js(said))
            r["relay_class"].append(js(chip))
        # while it heats: when it will probably be full
        full = data["config"]["entities"].get("WarmwasserVollUm")
        if full:
            js(set_state, [relays["T300RelaisKompressor"], "on"])
            js("""([e]) => { const h = window.hassFake, at = new Date(Date.now() + 40 * 60000).toISOString();
              h.states = { ...h.states, [e]: { ...(h.states[e] || { entity_id: e, attributes: {} }), state: at } }; window.panel.hass = { ...h }; }""", [full])
            page.wait_for_timeout(150)
            r["full_at"] = js(said)
            js(set_state, [full, "unknown"])
            js(set_state, [relays["T300RelaisKompressor"], "off"])
            page.wait_for_timeout(100)
        # a tap on the running chip: today's running time instead of the sheet; a second tap back
        js(set_state, [relays["T300RelaisKompressor"], "on"])
        page.wait_for_timeout(150)
        js(f"() => {root}.getElementById('w-who').click()")
        page.wait_for_timeout(100)
        r["relay_tap"] = [js(said), js(f"() => !{root}.getElementById('sheet').hidden")]
        js(f"() => {root}.getElementById('w-who').click()")
        page.wait_for_timeout(100)
        r["relay_tap"].append(js(said))
        js(set_state, [relays["T300RelaisKompressor"], "off"])
        page.wait_for_timeout(100)

    # the hot-water card: the litres warmer than the shower (from the shower supply's attribute), else from the charge
    sm = data["config"]["entities"].get("WarmwasserDuschminuten")
    if sm:
        attrs = """([e, a]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], attributes: { ...h.states[e].attributes, ...a } } }; window.panel.hass = { ...h }; }"""
        liters = f"() => [{root}.getElementById('w-liters').textContent, {root}.getElementById('w-liters-sub').textContent]"
        js(attrs, [sm, {"hot_liters": 75}])
        page.wait_for_timeout(150)
        r["hot_liters"] = [js(liters)]
        js(attrs, [sm, {"hot_liters": None}])
        page.wait_for_timeout(150)
        r["hot_liters"].append(js(liters))

    # the settings: automations in two groups, the shower supply in "Hot water", the cooling section jumps to its automations
    js(f"() => {root}.getElementById('tab-settings').click()")
    page.wait_for_timeout(300)
    # the unit not answering: a note with the time of its last answer (old values said to be old)
    la, ab = data["config"]["entities"].get("LetzteAbfrage"), data["config"]["entities"].get("T7Abluft")
    if la and ab:
        put = """([e, v]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: v } }; window.panel.hass = { ...h }; }"""
        note = f"() => {root}.getElementById('offline').hidden ? null : {root}.getElementById('offline-t').textContent"
        was = js(f"() => [window.hassFake.states['{la}'].state, window.hassFake.states['{ab}'].state]")
        # the demo: a note above everything, only with the simulated unit
        demo = f"() => [{root}.getElementById('demo').hidden, {root}.getElementById('demo').textContent.trim()]"
        r["demo_note"] = [js(demo)]
        js("() => { window.panel.panel = { config: { ...window.panel._config, demo: true } }; }")
        page.wait_for_timeout(100)
        r["demo_note"].append(js(demo))
        js("() => { window.panel.panel = { config: { ...window.panel._config, demo: false } }; }")
        page.wait_for_timeout(100)
        r["offline"] = []
        for at, extract in (("now", was[1]), ("20min", was[1]), ("now", "unavailable")):
            when = js("(m) => new Date(Date.now() - (m === '20min' ? 20 * 60000 : 0)).toISOString()", at)
            js(put, [la, when])
            js(put, [ab, extract])
            page.wait_for_timeout(100)
            r["offline"].append([js(note), js(f"() => {root}.getElementById('c-ok').textContent")])
        js(put, [la, was[0]])
        js(put, [ab, was[1]])
        page.wait_for_timeout(100)
    # the ports say how the supply and exhaust air compare with the extract air
    r["port_hints"] = js(f"() => [{root}.getElementById('by-v').textContent, {root}.getElementById('hp-label').textContent]")
    # the diagram: a callout opens Home Assistant's details of its value (not the ventilation sheet); said for screen readers
    js("() => { window.moreInfo = []; window.panel.addEventListener('hass-more-info', e => window.moreInfo.push(e.detail.entityId)); }")
    # a value opens the page's own history sheet (text values Home Assistant's dialog): which entity it shows; then cleared
    js(f"""() => {{ window.opened = () => {{ const r = {root}, s = r.getElementById('hsd'), v = s ? s.dataset.entity : (window.moreInfo[0] || null);
      r.getElementById('sheet-body').innerHTML = ''; window.moreInfo = []; return v; }}; }}""")
    r["dg_tap"] = js(f"""() => {{ const r = {root}, g = r.querySelector('[data-k=DrehzahlAbluft]');
      g.dispatchEvent(new MouseEvent('click', {{ bubbles: true, composed: true }}));
      return [[window.opened()], false, r.getElementById('unit-sr').textContent]; }}""")
    # with a mouse a ring marks the tappable part under the pointer (a fan here); not with a finger, gone on leaving
    hv_tab = js(f"() => {root}.querySelector('[role=tab][aria-selected=true]').id")
    js(f"() => {root}.getElementById('tab-home').click()")
    page.wait_for_timeout(200)
    r["dg_hover"] = js(f"""() => {{ const r = {root}, svg = r.querySelector('svg.diagram'), ring = r.getElementById('dg-hover');
      const fan = r.querySelector('[data-k=DrehzahlAbluft] circle'), c = fan.getBoundingClientRect(), out = [];
      const move = t => fan.dispatchEvent(new PointerEvent('pointermove', {{ bubbles: true, composed: true, pointerType: t, clientX: c.x + c.width / 2, clientY: c.y + c.height / 2 }}));
      move('touch'); out.push(ring.classList.contains('on'));
      move('mouse'); out.push(ring.classList.contains('on'), Math.round(+ring.getAttribute('width')), Math.round(+ring.getAttribute('height')));
      svg.dispatchEvent(new PointerEvent('pointerleave', {{ pointerType: 'mouse' }})); out.push(ring.classList.contains('on'));
      return out; }}""")
    js(f"() => {root}.getElementById('{hv_tab}').click()")
    page.wait_for_timeout(200)
    # the heat pump (compressor, coils, its chip) opens its own sheet: gauges for its values, today's cycles from the history
    js("() => { window.ws = []; window.wsAnswer = m => m.type === 'history/history_during_period' ? { [m.entity_ids[0]]: [{ s: '0', lu: Date.now() / 1000 - 7200 },"
       " { s: '4200', lu: Date.now() / 1000 - 3600 }, { s: '0', lu: Date.now() / 1000 - 1500 }] } : {}; }")
    r["hp_sheet"] = js(f"""async () => {{ const r = {root}, p = window.panel;
      r.querySelector('#hp-comp').dispatchEvent(new MouseEvent('click', {{ bubbles: true, composed: true }}));
      await new Promise(res => setTimeout(res, 150));
      const out = {{ open: !r.getElementById('sheet').hidden, title: r.querySelector('#sheet-body h3').textContent,
        gauges: [...r.querySelectorAll('.hpg button')].map(b => b.dataset.k), sub: r.getElementById('hps-sub').textContent,
        hist: window.ws.filter(m => m.type === 'history/history_during_period').length, bars: r.querySelectorAll('#hpd .bar').length,
        sum: r.getElementById('hps-sum').textContent }};
      window.moreInfo = []; r.querySelector('.hpg button').click(); out.tap = [window.opened()];
      p._closeSheet(); window.wsAnswer = null; return out; }}""")
    page.wait_for_function(f"() => {root}.getElementById('sheet').hidden", timeout=5000)  # the sheet has slid away
    # the hot-water card: its values open Home Assistant's details too (the rest of the card the hot-water sheet)
    r["water_tap"] = js(f"""() => {{ const r = {root}, out = [];
      for (const sel of ['.tankA', '[data-k=WarmwasserUntenTemperatur]', '#w-shower-wrap', '#w-charge-wrap']) {{
        window.moreInfo = []; r.querySelector('#water ' + sel).dispatchEvent(new MouseEvent('click', {{ bubbles: true, composed: true }}));
        out.push(window.opened()); }}
      return [out, false]; }}""")
    # the ventilation sheet has its own key in the card head (and on the control desk)
    r["vent_key"] = js(f"""async () => {{ const r = {root}, p = window.panel, out = [];
      for (const id of ['vent-open', 'dk-vent']) {{ r.getElementById(id).click(); await new Promise(res => setTimeout(res, 50));
        out.push(!r.getElementById('sheet').hidden && r.querySelector('#sheet-body h3').textContent); p._closeSheet(); }}
      return out; }}""")
    page.wait_for_function(f"() => {root}.getElementById('sheet').hidden", timeout=5000)
    # the chips under the diagram open their value's details; the compressor chip says its load
    r["chip_tap"] = js(f"""() => {{ const r = {root}, out = [];
      for (const id of ['ch-comp', 'ch-hot', 'ch-suc', 'ch-pw', 'by-wrap', 'rec-wrap']) {{
        window.moreInfo = []; r.getElementById(id).dispatchEvent(new MouseEvent('click', {{ bubbles: true, composed: true }}));
        out.push(window.opened()); }}
      return [out, false, r.getElementById('comp').textContent]; }}""")
    # the history sheet: the day as a step line, min / max / average, a day back asks for the day before, a binary value as bars
    js("() => { const d0 = new Date().setHours(0, 0, 0, 0) / 1000; window.ws = []; window.wsAnswer = m => m.type === 'history/history_during_period'"
       " ? { [m.entity_ids[0]]: [{ s: '20', lu: d0 }, { s: '22', lu: d0 + 600 }, { s: 'unavailable', lu: d0 + 1200 }, { s: 'on', lu: d0 + 1800 }] } : {}; }")
    r["hist"] = js(f"""async () => {{ const r = {root}, p = window.panel, E = p._config.entities, out = {{}};
      p._history(E.T7Abluft, r.getElementById('unit')); await new Promise(res => setTimeout(res, 100));
      out.title = r.querySelector('#sheet-body h3').textContent; out.day = r.getElementById('hs-day').textContent;
      out.sum = r.getElementById('hs-sum').textContent; out.line = !!r.querySelector('#hsd .val[d^=M]'); out.next = r.getElementById('hs-next').disabled;
      p._hsAt = 21; p._hsDraw(); out.cur = (r.querySelector('#hsd .curtx') || {{}}).textContent || ''; p._hsAt = null;
      const before = window.ws.length; r.getElementById('hs-prev').click(); await new Promise(res => setTimeout(res, 100));
      const q = window.ws.slice(before).find(m => m.type === 'history/history_during_period');
      out.back = q ? Math.round((Date.parse(q.end_time) - Date.parse(q.start_time)) / 36e5) : null; out.day2 = r.getElementById('hs-day').textContent;
      window.moreInfo = []; r.getElementById('hs-ha').click(); out.ha = window.moreInfo.slice();
      p._history(E.Bypass, r.getElementById('unit')); await new Promise(res => setTimeout(res, 100));
      out.bars = r.querySelectorAll('#hsd .onbar').length; out.bsum = r.getElementById('hs-sum').textContent;
      // what happened that day: marks and list, per value only what concerns it; two close together share a mark; a lit mark lights its row
      const h = window.hassFake, was = h.states, d0 = new Date(); d0.setHours(0, 0, 0, 0); d0.setDate(d0.getDate() - 1);
      const T = (hh, m = 0) => new Date(d0.getTime() + (hh * 60 + m) * 6e4).toISOString(), ev = out.ev = {{}};
      const c = (t, item, from, to, src = 'ha') => ({{ t, item, from, to, src }}), more = {{}};
      const put = (k, history) => {{
        if (E[k]) more[E[k]] = {{ ...(was[E[k]] || {{ state: 'unknown' }}), attributes: {{ ...(was[E[k]] || {{ attributes: {{}} }}).attributes, history,
          history_since: T(0) }} }}; }};
      put('LetzteAenderung', [c(T(21, 10), 'room1', 23, 21), c(T(21), 'room1', 21, 23, 'other'), c(T(18), 'Intensivlueftung', 0, 1), c(T(12), 'SollWassertemperatur', 50, 45),
        c(T(9), 'Luefterstufe', 2, 3),
        c(T(8), 'room2', 20, 21), c(T(-5), 'room1', 19, 21)]);
      put('LetzteWarmwasserLadung', [{{ start: T(5), end: T(6), from: 41, to: 50, pump: 3600, rod: 0, wh_pump: 500, wh_rod: 0, ct: 0 }}]);
      put('Stoerung', [{{ start: T(23, 30), end: T(23, 45), unit: [5], t300: [] }}]); put('FilterGewechselt', [{{ t: T(15), hours: 2400 }}]);
      h.states = {{ ...was, ...more }}; p.hass = {{ ...h }};
      const wait = () => new Promise(res => setTimeout(res, 100)), rows = () => [...r.querySelectorAll('#hs-ev-list li')].map(li => li.textContent);
      const marks = () => [r.querySelectorAll('#hsd .mk-c').length, [...r.querySelectorAll('#hsd .mk-n')].map(x => x.textContent),
        r.querySelectorAll('#hsd .mk-a').length, r.querySelectorAll('#hsd .bad .mk-c').length];
      p._sheetRoom(1, null); await wait(); ev.none = [r.getElementById('hs-ev').hidden, r.getElementById('hsd').getAttribute('viewBox')];
      r.getElementById('hs-prev').click(); await wait(); ev.room = [rows(), marks()];
      const svg = r.getElementById('hsd'), n = svg.querySelector('.mk-n').getBoundingClientRect();
      const fire = (el, type, x, y, pointerType = 'mouse') => el.dispatchEvent(new PointerEvent(type, {{ clientX: x, clientY: y, pointerType, bubbles: true, composed: true }}));
      fire(svg, 'pointermove', n.x + n.width / 2, n.y + n.height / 2); ev.above = r.getElementById('hs-lit').textContent;
      ev.lit = [r.querySelectorAll('#hs-ev-list .on').length, svg.querySelectorAll('.on .mk-c').length, !!svg.querySelector('.cur')];
      fire(svg, 'pointerleave', 0, 0); ev.off = r.querySelectorAll('#hs-ev .on').length;
      fire(svg, 'pointerdown', n.x + n.width / 2, n.y + n.height / 2, 'touch'); fire(svg, 'pointerleave', 0, 0, 'touch'); ev.tap = r.querySelectorAll('#hs-ev-list .on').length;
      p._sheetTimeline(null); await wait(); r.getElementById('hs-prev').click(); await wait(); ev.all = [rows(), marks(), r.getElementById('hs-ev-all').textContent];
      fire(svg.isConnected ? svg : r.getElementById('hsd'), 'pointerleave', 0, 0); p._hs.hit = [p._hsEvents().at(-1).k]; p._hsDraw();
      ev.last = [rows().length, r.querySelectorAll('#hs-ev-list .on.bad').length]; p._hs.hit = null;
      r.getElementById('hs-ev-all').click(); ev.open = [rows().length, r.getElementById('hs-ev-all').textContent];
      ev.over = document.documentElement.scrollWidth - innerWidth;
      if (E.WarmwasserIstTemperatur) {{ p._history(E.WarmwasserIstTemperatur, null); await wait(); r.getElementById('hs-prev').click(); await wait(); ev.water = rows(); }}
      p._history(E.T7Abluft, null); await wait(); r.getElementById('hs-prev').click(); await wait(); ev.air = rows();
      h.states = was; p.hass = {{ ...h }};
      p._closeSheet(); window.wsAnswer = null; return out; }}""")
    page.wait_for_function(f"() => {root}.getElementById('sheet').hidden", timeout=5000)
    # the heat pump's exchangers named, swapped while cooling
    op = data["config"]["entities"].get("AktuellerBetrieb")
    if op:
        names = f"() => [{root}.getElementById('hp-s-name').textContent, {root}.getElementById('hp-e-name').textContent]"
        was = js(f"() => window.hassFake.states['{op}'].state")
        r["hp_names"] = []
        for v in ("heating", "cooling"):
            js("""([e, v]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: v } }; window.panel.hass = { ...h }; }""", [op, v])
            page.wait_for_timeout(100)
            r["hp_names"].append(js(names))
        js("""([e, v]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: v } }; window.panel.hass = { ...h }; }""", [op, was])
    # the ventilation sheet says when the filters were changed and how long they still last
    fcid = data["config"]["entities"].get("FilterGewechselt")
    if fcid:
        r["filter_line"] = js(f"""() => {{ const h = window.hassFake;
          h.states = {{ ...h.states, '{fcid}': {{ entity_id: '{fcid}', state: '2026-12-03T10:00:00+00:00', attributes: {{ estimated: false }} }} }};
          window.panel.hass = {{ ...h }}; window.panel._sheetVentilation(null);
          const line = {root}.getElementById('v-filter').textContent; window.panel._closeSheet(); return line; }}""")
    # the bypass: drawn while open, said under the heat exchanger
    bp = data["config"]["entities"].get("Bypass")
    if bp:
        r["bypass"] = []
        for v in ("on", "off"):
            js("""([e, v]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: v } }; window.panel.hass = { ...h }; }""", [bp, v])
            page.wait_for_timeout(100)
            r["bypass"].append(js(f"() => [{root}.getElementById('bypass').style.display !== 'none', {root}.getElementById('hx-label').textContent, {root}.getElementById('by-v').textContent]"))
    # the diagram's filters: always drawn (G4 extract, F7 fresh air), amber while a change is coming up, red once due
    fw = data["config"]["entities"].get("FilterRestStunden_warning")
    fr = data["config"]["entities"].get("FilterRestStunden")
    if fw and fr:
        tab = js(f"() => {root}.querySelector('[role=tab][aria-selected=true]').id")
        js(f"() => {root}.getElementById('tab-home').click()")
        look = f"() => {{ const g = {root}.getElementById('filters'); return [g.classList.contains('soon'), g.classList.contains('now'), g.querySelector('.due').textContent]; }}"
        put = """([e, v]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: v } }; window.panel.hass = { ...h }; }"""
        was = js(f"() => [window.hassFake.states['{fw}'].state, window.hassFake.states['{fr}'].state]")
        r["filters"] = []
        for warn, rest in (("off", "2000"), ("on", "200"), ("on", "0")):
            js(put, [fw, warn])
            js(put, [fr, rest])
            page.wait_for_timeout(100)
            r["filters"].append(js(look))
        # the unit's own reminder (issue #8): due, even with hours left
        js(put, [fr, "200"])
        due = """([e, v]) => { const h = window.hassFake, a = { ...h.states[e].attributes, unit_reports_due: v };
          h.states = { ...h.states, [e]: { ...h.states[e], attributes: a } }; window.panel.hass = { ...h }; }"""
        js(due, [fw, True])
        page.wait_for_timeout(100)
        r["filters"].append(js(look))
        js(due, [fw, False])
        # the chip says the days left whatever unit the sensor is shown in (Home Assistant suggests days)
        unit = """([e, v, u]) => { const h = window.hassFake, a = { ...h.states[e].attributes, unit_of_measurement: u };
          h.states = { ...h.states, [e]: { ...h.states[e], state: v, attributes: a } }; window.panel.hass = { ...h }; }"""
        r["filter_days"] = []
        for v, u in (("2624", "h"), ("109.33", "d")):
            js(unit, [fr, v, u])
            page.wait_for_timeout(100)
            r["filter_days"].append(js(f"() => {root}.getElementById('f-left').textContent"))
        js(unit, [fr, was[1], "h"])
        js(put, [fw, was[0]])
        js(put, [fr, was[1]])
        page.wait_for_timeout(100)
        js(f"() => {root}.getElementById('{tab}').click()")  # back where the checks below expect it
        page.wait_for_timeout(200)
    r["shower_rows"] = js(f"() => ['DuschTemperatur', 'DuschDurchfluss'].map(k => !!{root}.querySelector('#sec-water #out-' + k) || !!{root}.getElementById('out-' + k))")
    # the shower supply's hint and range follow a changed shower at once (before: as built)
    r["shower_follow"] = js(f"""() => {{ const h = window.hassFake, e = window.panel._config.entities, te = e.DuschTemperatur, so = e.DuschvorratSoll;
      const was = [h.states[te], h.states[so]];
      h.states = {{ ...h.states, [te]: {{ ...h.states[te], state: '42' }}, [so]: {{ ...h.states[so], attributes: {{ ...h.states[so].attributes, min: 30, max: 50 }} }} }};
      window.panel.hass = {{ ...h }};
      const out = [{root}.getElementById('hint-DuschvorratSoll').textContent, {root}.getElementById('rng-DuschvorratSoll').textContent];
      h.states = {{ ...h.states, [te]: was[0], [so]: was[1] }}; window.panel.hass = {{ ...h }};
      return out; }}""")
    # the review for 2.5.0: a change and quickly back is sent both times, the heating rod's undo works before the unit answers,
    # the page is complete without the tank's charge, English says rpm, a running month is asked for again after an hour
    r["checked"] = js(f"""async () => {{ const p = window.panel, s = {root}, h0 = p._hass, wait = ms => new Promise(z => setTimeout(z, ms)), out = {{}};
      const sent = [], e = p._config.entities, base = {{ ...h0, callService: (d, sv, x) => {{ sent.push([sv, x.entity_id, x.value ?? x.temperature ?? null]); return Promise.resolve(); }} }};
      p.hass = base; const tab = s.querySelector('[role=tab][aria-selected=true]').id; s.getElementById('tab-home').click();
      const take = () => sent.splice(0).map(x => x[2] ?? x[0]);
      const r0 = p._room(0), T = r0.target; out.room0 = T;
      p._roomStep(0, 1); await wait(700); p._roomStep(0, -1); await wait(700); out.room = take();
      p._roomStep(0, 1); p._roomStep(0, -1); await wait(700); out.roomSame = take();
      const up = s.getElementById('w-up'), dn = s.getElementById('w-dn'); out.water0 = p.num(p._showerMode() ? 'DuschvorratSoll' : 'SollWassertemperatur');
      up.click(); await wait(700); dn.click(); await wait(700); out.water = take();
      const lv = p.num('Luefterstufe'), other = lv === 2 ? 3 : 2; out.lv = [lv, other];
      const press = n => s.querySelector(`#simple-fan .sf-lv [data-n="${{n}}"]`).click();
      press(other); press(other); press(lv); out.level = take();
      const rod = h0.states[e['E-Heizstab']];
      p.hass = {{ ...base, states: {{ ...h0.states, [e['E-Heizstab']]: {{ ...rod, state: 'off' }} }} }};
      p._rodToggle(); p._rodToggle(); s.getElementById('toast-undo').click(); await wait(20); out.rod = [take(), p.swOn('E-Heizstab')];
      p._undo = () => undefined; s.getElementById('toast-undo').click();
      const less = {{ ...h0.states }}; delete less[e.WarmwasserLadezustand];
      try {{ p.hass = {{ ...base, states: less }}; out.noCharge = [p._fill.target, !s.getElementById('w-charge-wrap').hidden]; }} catch (x) {{ out.noCharge = String(x); }}
      const asked = [], ws = x => {{ asked.push(x.start_time); return Promise.resolve({{}}); }}, now = Date.now;
      p.hass = {{ ...base, config: {{ ...base.config, time_zone: 'Pacific/Kiritimati' }}, callWS: ws }};
      const a = p._midnight(new Date(Date.UTC(2026, 11, 1))), b = new Date(now() + 864e5); out.zone = a.toISOString();
      const ask = () => !!p._eFetch('test|run', a, b, 'month'); const old = p._eStats, built = p._energyBuilt; p._eStats = {{}};
      ask(); await wait(10); ask(); const once = asked.length; Date.now = () => now() + 3700000; const kept = ask(); await wait(10); ask(); Date.now = now; out.again = [once, asked.length, kept];
      p._eStats = old; p._energyBuilt = built;
      p.hass = h0; s.getElementById(tab).click(); await wait(250);
      return out; }}""")
    # an update with the same values changes nothing in the settings (iOS resets the scroll position on every relayout)
    page.wait_for_timeout(800)  # the section's slide-in has ended
    r["quiet_update"] = js(f"""() => new Promise(done => {{ const v = {root}.getElementById('v-settings'); let n = 0;
      const seen = {{}}, name = m => m.target.id || (m.target.parentElement && m.target.parentElement.id) || m.target.nodeName;
      const mo = new MutationObserver(list => {{ n += list.length;  // which elements change, for the message
        list.forEach(m => {{ const k = `${{m.type}}:${{m.attributeName || ''}}:${{name(m)}}`; seen[k] = (seen[k] || 0) + 1; }}); window.seenMut = seen; }});
      mo.observe(v, {{ subtree: true, childList: true, characterData: true, attributes: true }});
      window.panel.hass = {{ ...window.hassFake }}; window.panel.hass = {{ ...window.hassFake }};
      setTimeout(() => {{ mo.disconnect(); done(n); }}, 300); }})""")
    r["seen"] = js("() => window.seenMut")
    # the same on the energy tab (iOS jumped back up at the end of the page on every update)
    js("() => window.panel._tab('energy')")
    page.wait_for_timeout(1500)
    r["quiet_energy"] = js(f"""() => new Promise(done => {{ const v = {root}.getElementById('v-energy'), seen = {{}}; let n = 0;
      const key = m => `${{m.type}}:${{m.attributeName || ''}}:${{m.target.id || m.target.nodeName}}`;
      const mo = new MutationObserver(list => {{ n += list.length; list.forEach(m => {{ seen[key(m)] = (seen[key(m)] || 0) + 1; }}); window.seenEnergy = seen; }});
      mo.observe(v, {{ subtree: true, childList: true, characterData: true, attributes: true }});
      window.panel.hass = {{ ...window.hassFake }}; window.panel.hass = {{ ...window.hassFake }};
      setTimeout(() => {{ mo.disconnect(); done(n); }}, 300); }})""")
    r["seen_energy"] = js("() => window.seenEnergy")
    r["savings"] = js(f"""() => {{ const R = {root}, q = id => R.getElementById(id), out = [q('sv-one').hidden, q('sv-d').textContent, q('sv-big').textContent];
      for (let k = 0; k < 6; k++) q('sv-dn').click();  // 0.5 °C a step: down to -3
      out.push(q('sv-d').textContent, q('sv-dn').disabled, q('sv-big').textContent);
      for (let k = 0; k < 8; k++) q('sv-up').click();
      out.push(q('sv-d').textContent, q('sv-big').textContent.startsWith('+'));
      for (let k = 0; k < 4; k++) q('sv-dn').click();
      return out; }}""")
    # with fewer than 14 heating days the calculator says why, with the days so far, instead of staying away
    r["savings_wait"] = js(f"""async () => {{ const p = window.panel, R = {root}, q = id => R.getElementById(id), e = p.id('COPWaermepumpeHeute'),
        st = window.hassFake.states[e], days = st.attributes.days.filter(d => d.t <= 16).slice(-7), tick = () => new Promise(z => setTimeout(z, 100));
      p.hass = {{ ...window.hassFake, states: {{ ...window.hassFake.states, [e]: {{ ...st, attributes: {{ ...st.attributes, days }} }} }} }}; await tick();
      const out = [q('sv-one').hidden, q('sv-row').hidden, getComputedStyle(q('sv-row')).display, q('sv-big').textContent + ' ' + q('sv-u').textContent, q('sv-hint').textContent];
      p.hass = {{ ...window.hassFake }}; await tick();
      out.push(q('sv-row').hidden, /^[−+–]/.test(q('sv-big').textContent)); return out; }}""")
    # the house check: heat a day at 0 °C, heating limit, heat a year, the class with the living area; the energy dashboard offered to admins
    r["house"] = js(f"""async () => {{ const p = window.panel, R = {root}, q = id => R.getElementById(id), e = p.id('HausHeizverlust');
        if (!e) return null;
        const st = window.hassFake.states;
        p.hass = {{ ...window.hassFake, states: {{ ...st, [e]: {{ entity_id: e, state: '104', attributes: {{ basis: 'heat_pump', day_kwh_0: 38.4, per_degree_kwh: 2.5, limit: 15.2,
          year_kwh: 4300, year_estimated: true, days: 40,
          area: 160, load: 1660, load_m2: 10.4, year_kwh_m2: 16.1, class: 'kfw40', class_to: 'kfw55', panels: 'power' }} }} }} }};
        await new Promise(z => setTimeout(z, 100));
        const out = [q('e-house-card').hidden, q('hs-big').textContent, q('hs-sub').textContent, q('hs-class').hidden, q('hs-class-t').textContent,
          q('hs-class-s').textContent, !!q('hs-area'), q('e-dash').hidden];
        const scale = [...q('hs-scale').children].map(x => x.classList.contains('on')), hint = q('hs-hint').textContent;
        window.calls = []; q('hs-area').value = '142'; q('hs-area').dispatchEvent(new Event('change'));
        await new Promise(z => setTimeout(z, 50));
        out.push(window.calls.some(c => c[0] === 'number' && c[1] === 'set_value' && c[2].value === 142 && c[2].entity_id === p.id('Wohnflaeche')));
        p.hass = {{ ...window.hassFake, states: {{ ...st, [e]: {{ entity_id: e, state: 'unknown', attributes: {{ days: 9 }} }} }} }};
        await new Promise(z => setTimeout(z, 100));
        out.push(q('hs-big').textContent, q('hs-hint').textContent, scale, hint);
        p.hass = {{ ...window.hassFake }}; await new Promise(z => setTimeout(z, 100));
        return out; }}""")
    # the wall tablet view (?kiosk): a second panel built with the query, the page's own parts hidden, the level stepped, the heater
    # one state everywhere, a real minus sign, whole numbers for speeds and ppm, the switch of all heaters off while only some are on
    r["polish"] = js("""() => {
        const P = window.panel, R = P.shadowRoot, q = id => R.getElementById(id), out = {}, health = P._health, hs = P._hass;
        const plain = { ...hs.states }, w = P.id('FilterRestStunden_warning'); if (w && plain[w]) plain[w] = { ...plain[w], state: 'off' };
        P._health = () => [{ k: 'starts', lvl: 'warn', v: '' }]; P.hass = { ...hs, states: plain }; out.warn = [q('c-ok').textContent, q('hero-h').textContent, P._head];
        P._health = () => []; P.hass = { ...hs, states: plain }; out.ok = [q('c-ok').textContent, q('hero-h').textContent];
        P._health = health; P.hass = hs;
        const said = (state, unit) => P._said({ state, attributes: { unit_of_measurement: unit } });
        out.said = [P.fmt(-1.24), said('4177.0', 'rpm'), said('630.0', 'ppm'), said('unavailable', 'W'), said('-3', '°C')];
        const sw = q('allel-sw'), rooms = [...P._rooms.keys()].map(n => P._room(n)).filter(Boolean), all = P.id('WaermeelementeAlle');
        const set = n => { const st = { ...hs.states, [all]: { ...hs.states[all], state: n === rooms.length ? 'on' : 'off' } };
            rooms.forEach((r, i) => { st[r.entity] = { ...st[r.entity], state: i < n ? 'heat' : 'auto' }; }); P.hass = { ...hs, states: st };
            return [q('allel-sw').className, q('allel-sw').getAttribute('aria-checked'), q('allel-sum').textContent.startsWith(String(n))]; };
        out.part = sw ? [set(0), set(1), set(rooms.length), rooms.length] : null; P.hass = hs;
        return out; }""")
    # all automatic functions held: said at the top with the end, started and ended with one tap
    r["pause"] = js("""() => {
        const P = window.panel, R = P.shadowRoot, hs = P._hass, was = P._config, q = id => R.getElementById(id), sent = [], out = {}, e = was.entities;
        const cfg = { ...was, entities: { ...e, AutomatikPause: 'switch.hold', SchimmelLueften: 'switch.mold', LegionellenSonne: 'switch.leg' } };
        const h = (on, until) => ({ ...hs, callService: (d, s, x) => { sent.push([d, s, x]); return Promise.resolve(); }, states: { ...hs.states, 'switch.mold': { state: 'on', attributes: {} },
          'switch.leg': { state: 'on', attributes: {} }, 'switch.hold': { state: on ? 'on' : 'off', attributes: { until: until || null } } } });
        const page = (on, until) => { P._config = cfg; P.hass = h(on, until); P._config = cfg; P._update(); };
        page(false); out.off = q('pausebar').hidden;
        page(true); out.open = [q('pausebar').hidden, q('pause-t').textContent];
        page(true, new Date(Date.now() + 3 * 86400000).toISOString()); out.until = q('pause-t').textContent; q('pause-go').click();
        for (const k of ['h2', 'tomorrow', 'open']) P._pauseStart(k); out.sent = sent;
        const built = P._settingsBuilt; P._buildSettings(); P._updateSettings();
        out.card = [!!q('ps-card'), q('ps-end').hidden, q('ps-leg').hidden, q('foot-mold') && q('foot-mold').textContent];
        P._config = was; P.hass = hs; P._buildSettings(); P._settingsBuilt = built; P._update(); if (built) P._updateSettings();
        return out; }""")
    # the review of all pages: a history keeps out of the house check, warnings count in the state, another language loads anew
    r["units"] = js("""() => {
        const P = window.panel, hs = P._hass, was = P._config, path = P._panelPath, el = P.shadowRoot.getElementById('h-unit'), out = { one: [el.hidden, P._layoutKey] };
        const page = (id, unit) => ({ config: { ...was, entry_id: id, unit, name: unit } }), pages = { proxon: page('one', 'Proxon'), 'proxon-einliegerwohnung': page('two', 'Einliegerwohnung') };
        const sent = [], h = { ...hs, panels: pages, callService: (d, s, x) => { sent.push([d, s, x]); return Promise.resolve(); } };
        P.panel = { url_path: 'proxon-einliegerwohnung', ...pages['proxon-einliegerwohnung'] }; P.hass = h; P._render && P._render();
        out.two = [el.hidden, el.textContent, P._layoutKey, P._short('Einliegerwohnung Bad'), P._short('Proxon Bad')];
        P.call('proxon_control', 'stop_quick_action', {}); P.call('number', 'set_value', { value: 1 }); out.sent = sent;
        // a tap on the name: all units with their state, a tap there opens that unit's page
        const R = P.shadowRoot, rows = () => [...R.querySelectorAll('.un-row')], st = hs.states, fault = was.entities.Stoerung, evac = was.entities.T7Abluft;
        const other = { ...was.entities, Stoerung: 'binary_sensor.flat_fault', T7Abluft: 'sensor.flat_t7' }; pages.proxon.config.entities = other;
        const flat = (f, t7) => ({ ...h, states: { ...st, 'binary_sensor.flat_fault': { ...st[fault], state: f }, 'sensor.flat_t7': { ...st[evac], state: t7 } } });
        P.hass = flat('off', '21'); el.click(); const own = P._health().filter(c => c.lvl === 'warn' || c.lvl === 'bad').length;
        const said = () => rows().map(b => b.querySelector('.hc-n').firstChild.textContent + '|' + b.querySelector('b').textContent + '|' + (b.getAttribute('aria-current') || ''));
        out.sw = { open: !R.getElementById('sheet').hidden, own, ok: said(), al: P._alerts.length };
        P.hass = flat('on', '21'); P._sheetRefresh(); out.sw.fault = said()[0]; P.hass = flat('off', 'unavailable'); P._sheetRefresh(); out.sw.gone = said()[0];
        out.sw.kept = [P._config.entry_id, P._alerts.length];
        const push = history.pushState, went = []; history.pushState = (a, b, to) => went.push(to); const heard = () => went.push('told'); window.addEventListener('location-changed', heard);
        rows()[1].click(); out.sw.stay = went.length; P._sheetUnits(el); rows()[0].click(); out.sw.went = went; history.pushState = push; window.removeEventListener('location-changed', heard);
        P._closeSheet(); P._sheetClosing = false; R.getElementById('sheet').hidden = true; P._sheetY.set(1);
        // a long name never runs into what stands beside it, in every look
        const long = 'Einliegerwohnung im Obergeschoss links 12', cfg = { ...was, entry_id: 'two', unit: long, name: long };
        out.fits = ['soft', 'desk', 'tiles'].map(look => { P.panel = { url_path: 'proxon-einliegerwohnung', config: { ...cfg, look } }; P.hass = { ...h }; P._update();
          const box = e => e.getBoundingClientRect(), head = P.shadowRoot.querySelector('.page > .head'), home = P.shadowRoot.getElementById('v-home'), a = box(head), b = box(home), u = box(el);
          const tabs = box(P.shadowRoot.querySelector('.tabs')), side = tabs.height && u.bottom > tabs.top && u.top < tabs.bottom;
          const apart = !b.width || a.bottom <= b.top + 1 || a.right <= b.left + 1;  // no width: another tab is open
          return [look, !el.hidden && u.width > 0, apart, u.right <= a.right + 1, !side || u.right <= tabs.left + 1 || tabs.right <= u.left,
            P.scrollWidth <= P.clientWidth]; });
        P.panel = { url_path: path, config: was }; P.hass = hs; P._render && P._render(); P._update(); return out; }""")
    r["review"] = js("""async () => {
        const P = window.panel, R = P.shadowRoot, q = id => R.getElementById(id), hs = P._hass, out = {}, wait = ms => new Promise(z => setTimeout(z, ms));
        const tab = P._current, before = q('hs-sub').textContent; P._history(P.id('T7Abluft'), null); await wait(100);
        out.hist = [q('hist-sub').textContent.length > 0, q('hs-sub').textContent === before]; P._closeSheet(); await wait(500);
        const n = P._health().filter(c => c.lvl === 'warn' || c.lvl === 'bad').length, e = P.id('NBE1Schimmelgefahr') || 'binary_sensor.mold_test', ents = P._config.entities;
        P._config.entities = { ...ents, NBE1Schimmelgefahr: e };
        P.hass = { ...hs, states: { ...hs.states, [e]: { entity_id: e, state: 'on', attributes: {} } } };
        out.mold = [P._health().filter(c => c.lvl === 'warn' || c.lvl === 'bad').length - n, q('c-chip').className.includes('ok')];
        P._sheetHealth(null); await wait(100); const row = R.querySelector('.hc-row[data-al="mold"]'); out.row = !!row; if (row) row.click();
        for (let i = 0; i < 30 && !q('sheet').hidden; i++) await wait(100);
        out.went = [P._current, q('sheet').hidden]; P._config.entities = ents; P.hass = hs; P._tab(tab, true);
        const ids = [...R.querySelectorAll('[id]')].map(x => x.id); out.twice = ids.filter((x, i) => ids.indexOf(x) !== i);
        let loads = 0; P._reload = () => { loads++; }; const kept = {};  // the test page has no storage of its own
        Object.defineProperty(window, 'sessionStorage', { configurable: true, value: { getItem: k => kept[k] ?? null, setItem: (k, v) => { kept[k] = v; } } });
        P.hass = { ...hs, language: 'en' }; P.hass = { ...hs, language: 'en' }; out.loads = loads; P.hass = hs; delete P._reload; delete window.sessionStorage;
        return out; }""")
    r["kiosk"] = js("""async () => {
        const el = document.createElement('proxon-panel'); el.kiosk = true; el.narrow = false; el.panel = { config: window.panelConfig }; el.hass = window.hassFake;
        document.body.appendChild(el); await new Promise(z => setTimeout(z, 150));
        const R = el.shadowRoot, q = id => R.getElementById(id), shown = e => e && getComputedStyle(e).display !== 'none';
        const out = { on: el.hasAttribute('kiosk'), time: q('k-time').textContent, line: q('k-line').textContent, sub: q('k-sub').textContent,
          head: shown(R.querySelector('.head')), home: shown(q('v-home')), lv: q('k-lv').textContent,
          rooms: [...R.querySelectorAll('.k-room')].map(b => [b.querySelector('.k-rn').textContent, b.querySelector('.k-rt').textContent,
            b.querySelector('.k-rn').getBoundingClientRect().bottom <= b.querySelector('.k-rt').getBoundingClientRect().top + 1]) };
        // the tank: its level and shower minutes, the glow while a T300 relay is on
        const rel = el.id('T300RelaisKompressor'), hs = window.hassFake,
          glow = v => { el.hass = { ...hs, states: { ...hs.states, [rel]: { ...hs.states[rel], state: v } } }; return q('k-tank').classList.contains('heat'); };
        out.tank = [q('k-fill').style.transform, q('k-min').textContent, q('k-tank').getBoundingClientRect().right <= q('k-min').getBoundingClientRect().left];
        out.glow = rel && hs.states[rel] ? [glow('on'), glow('off')] : null; el.hass = hs;
        window.calls = []; (+out.lv >= 4 ? q('k-dn') : q('k-up')).click(); q('k-rod').click(); await new Promise(z => setTimeout(z, 50));
        out.calls = window.calls.map(c => [c[0], c[1], c[2].entity_id === el.id('Luefterstufe') ? 'level' : c[2].entity_id === el.id('E-Heizstab') ? 'rod' : '?']);
        // the quick actions: a button each, the running one with its minutes left and "+15 min" (none without an end)
        const qe = el.id('Schnellaktion'), qs = (index, until) => ({ ...hs, states: { ...hs.states, [qe]: { entity_id: qe, state: index === null ? 'unknown' : 'Kochen', attributes: { index, until,
            actions: [{ id: 'a1', name: 'Kochen', minutes: 30, steps: [{ item: 'Luefterstufe', value: 4 }] }, { id: 'b2', name: 'Sauna', minutes: 0, steps: [{ item: 'room0', value: 24 }] }] } } } });
        const soon = () => new Date(Date.now() + 12 * 60000).toISOString(), names = () => [...q('k-qa').querySelectorAll('[data-i]')].map(b => b.textContent);
        const tap = async sel => { window.calls = []; q('k-qa').querySelector(sel).click(); await new Promise(z => setTimeout(z, 20)); return window.calls.map(c => [c[1], c[2]])[0]; };
        el.hass = qs(null, null); out.qa = [names(), q('k-air-h').textContent]; const run2 = await tap('[data-i="1"]');
        el.hass = qs(0, soon()); const first = q('k-qa').querySelector('[data-i="0"]');
        out.qa.push([first.firstChild.textContent, first.querySelector('small').textContent, q('k-qa').querySelector('[data-more]').textContent],
          run2, await tap('[data-i="0"]'), await tap('[data-more]'));
        el.hass = qs(0, null); out.qa.push([!!q('k-qa').querySelector('[data-more]'), !!q('k-qa').querySelector('small')]);
        out.qa.push(q('k-qa').scrollWidth <= q('k-qa').clientWidth + 1); el.hass = hs;
        // the editor: a phone for the message before the end; not for an open-ended action; one that is gone stays chosen
        const P = window.panel, row = P.shadowRoot.getElementById('qa-row'), eq = P.shadowRoot.getElementById('qa-edit'),
          was = [P._qaEdit, P._qaDirty], sel = i => eq.querySelector(`[data-a="${i}"][data-f="notify"]`);
        P._qaEdit = [{ id: 'a1', name: 'Kochen', minutes: 30, steps: [{ item: 'Luefterstufe', value: 4 }] },
          { id: 'b2', name: 'Sauna', minutes: 0, notify: 'mobile_app_altes', steps: [{ item: 'room0', value: 24 }] }];
        P.hass = { ...hs, services: { ...hs.services, notify: { notify: {}, mobile_app_flos_handy: {} } } }; P._drawQuickEdit();
        out.qaTell = [[...sel(0).options].map(o => o.textContent), !sel(0).disabled];
        sel(0).value = 'mobile_app_flos_handy'; sel(0).dispatchEvent(new Event('input', { bubbles: true })); out.qaTell.push(P._qaEdit[0].notify);
        sel(0).value = ''; sel(0).dispatchEvent(new Event('input', { bubbles: true })); out.qaTell.push('notify' in P._qaEdit[0], sel(1).value, sel(1).disabled);
        [P._qaEdit, P._qaDirty] = was; P.hass = hs; P._drawQuickEdit();
        P.hass = qs(0, soon()); window.calls = [];
        out.qaHome = [[...row.querySelectorAll('.qa-btn')].map(b => b.getAttribute('aria-pressed')), row.querySelector('[data-more]').textContent];
        row.querySelector('[data-more]').click(); await new Promise(z => setTimeout(z, 20)); out.qaHome.push(window.calls.map(c => [c[1], c[2]]));
        P.hass = qs(0, null); window.calls = []; out.qaHome.push([!!row.querySelector('[data-more]'), window.calls.length]); P.hass = hs;
        // at night: dimmed and dark, also with a light theme; a tap lifts the dimming only
        const look = () => [el.hasAttribute('dim'), el.hasAttribute('dark')];
        el._kNight = () => true; el._kWake = 0; el._updateKiosk(); out.night = [look()]; el.hass = { ...hs }; out.night.push(look());
        el.dispatchEvent(new PointerEvent('pointerdown')); out.night.push(look());
        el._kNight = () => false; el._updateKiosk(); out.night.push(look());
        el.remove();
        out.normal = !window.panel.hasAttribute('kiosk') && getComputedStyle(window.panel.shadowRoot.getElementById('kiosk')).display === 'none';
        return out; }""")
    # the immersion heater this month: energy, cost, hours, the boost's part, a bar per day, the hint when it runs often
    r["rod"] = js(f"""async () => {{ const p = window.panel, R = {root}, q = id => R.getElementById(id), e = p.id('HeizstabMonat'), c = p.id('COPWaermepumpeHeute');
        const now = new Date(), pre = `${{now.getFullYear()}}-${{String(now.getMonth() + 1).padStart(2, '0')}}-`, st = window.hassFake.states;
        const days = [1, 2, 3].map(i => ({{ d: pre + String(i).padStart(2, '0'), t: 1, rod: 1, rod_h: i === 2 ? 0 : 1.2, rod_kwh: i === 2 ? 0 : 1.8, rod_boost_h: i === 3 ? 1 : 0 }}));
        if (!e) return null;
        p.hass = {{ ...window.hassFake, states: {{ ...st, [e]: {{ entity_id: e, state: '3.6', attributes: {{ hours: 2.4, starts: 2, cost: 1.12, boost_share: 42, often_days: 5 }} }},
          [c]: {{ ...st[c], attributes: {{ ...(st[c] || {{}}).attributes, days }} }} }} }};
        await new Promise(z => setTimeout(z, 100));
        const out = [q('e-rod-card').hidden, q('rod-kwh').textContent, q('rod-sub').textContent, q('rod-days').children.length, q('rod-hint').hidden, q('rod-hint').textContent,
          !!q('data-save'), !!q('data-load')];
        p.hass = {{ ...window.hassFake }}; await new Promise(z => setTimeout(z, 100));
        return out; }}""")
    # the simple view: only status, fan level, rooms and hot water; the level as an action; left again by its link
    r["simple"] = js(f"""async () => {{ const p = window.panel, R = {root}, shown = id =>
        getComputedStyle(id === 'simple-exit' ? R.querySelector('p.simple-exit') : R.getElementById(id)).display !== 'none';
      p._tab('home'); const before = shown('simple-fan') || shown('simple-exit');
      R.getElementById('edit-btn').click(); R.getElementById('ed-simple').click(); await new Promise(z => setTimeout(z, 200));
      const res = {{ before, on: p.hasAttribute('simple'), tabs: getComputedStyle(R.querySelector('.tabs')).display, unit: shown('unit-card'), fan: shown('simple-fan'),
        saved: (window.ws.filter(m => m.type === 'frontend/set_user_data' && m.key === 'proxon_control_layout').pop() || {{ value: {{}} }}).value.simple }};
      window.calls = []; const b = [...R.querySelectorAll('.sf-lv button')].find(x => x.getAttribute('aria-pressed') === 'false' && !x.disabled);
      if (b) {{ b.click(); res.call = window.calls[0]; }}
      R.getElementById('simple-exit').click(); await new Promise(z => setTimeout(z, 200));
      res.off = !p.hasAttribute('simple') && shown('unit-card') && !shown('simple-fan') && !shown('simple-exit');
      p._tab('settings'); p._showSection('look', true); await new Promise(z => setTimeout(z, 200)); R.getElementById('simple-go').click(); await new Promise(z => setTimeout(z, 200));
      const sw = R.getElementById('simple-go');
      res.set = [p.hasAttribute('simple'), p._current || 'home', sw.getAttribute('aria-checked')]; R.getElementById('simple-exit').click(); await new Promise(z => setTimeout(z, 200));
      res.set.push(sw.getAttribute('aria-checked')); return res; }}""")
    r["milestones"] = js(f"""() => {{ const R = {root}; return [R.getElementById('e-ms-card').hidden, [...R.querySelectorAll('#ms-grid .ms-tile b')].map(b => b.textContent),
      R.getElementById('ms-next').textContent.replace(/\\s+/g, ' ').trim()]; }}""")
    # the energy tab's order: live values first, the setup hints at the end; past five milestones a "show all"
    r["energy_order"] = js(f"""() => {{ const R = {root}, P = R.host, ids = [...R.getElementById('v-energy').children].map(c => c.id || c.className);
      const st = P.st('Meilensteine'), a = st.attributes, keep = a.reached, vis = () => [...R.querySelectorAll('#ms-grid .ms-tile')].filter(t => getComputedStyle(t).display !== 'none').length;
      const review = [...R.getElementById('v-review').children].map(c => c.id);
      const res = {{ ids, review, two: R.getElementById('ms-all').hidden }};
      a.reached = Array.from({{ length: 7 }}, (_, i) => ({{ kind: 'heat', v: 1000 * (i + 1), d: '2026-0' + (i + 1) + '-01' }})); P._updateMilestones();
      res.before = [vis(), R.getElementById('ms-all').hidden, R.getElementById('ms-all').textContent];
      R.getElementById('ms-all').click(); res.after = [vis(), R.getElementById('ms-all').textContent];
      R.getElementById('ms-all').click(); a.reached = keep; P._msAll = false; P._updateMilestones(); return res; }}""")
    # the year in review: the teaser opens the sheet with its cards, and an update without new values rewrites none of them
    r["year"] = js(rf"""() => new Promise(done => {{ const R = {root}, b = R.getElementById('yr-open');
      const res = {{ enabled: !b.disabled, title: R.getElementById('yr-title').textContent }};
      b.click();
      setTimeout(() => {{ const t = R.getElementById('yr-track'); res.slides = t ? t.children.length : 0; res.dots = R.getElementById('yr-dots').children.length;
        let n = 0; const mo = new MutationObserver(l => {{ n += l.length; }});
        [t, R.getElementById('yr-dots'), R.getElementById('yr-h')].forEach(x => mo.observe(x, {{ subtree: true, childList: true, characterData: true, attributes: true }}));
        window.panel.hass = {{ ...window.hassFake }}; window.panel.hass = {{ ...window.hassFake }};
        setTimeout(async () => {{ mo.disconnect(); res.quiet = n;
          const b = await window.panel._yrPdfBytes(), txt = new TextDecoder("latin1").decode(b);
          res.pdf = [txt.slice(0, 8), txt.trimEnd().endsWith("%%EOF"), +(txt.match(/\/Count (\d+)/) || [])[1], (txt.match(/\/DCTDecode/g) || []).length];
          window.panel._closeSheet(0); done(res); }}, 300); }}, 800); }})""")
    page.wait_for_timeout(600)
    # the month in review next to it: the same cards for one month
    r["month"] = js(f"""() => new Promise(done => {{ const R = {root}, b = R.getElementById('mo-open');
      const res = {{ enabled: !b.disabled, title: R.getElementById('mo-title').textContent, since: R.getElementById('mo-since').textContent }};
      b.click();
      setTimeout(() => {{ const t = R.getElementById('yr-track'); res.slides = t ? t.children.length : 0; res.head = R.getElementById('yr-h').textContent;
        res.cover = t && t.children[0] ? t.children[0].textContent : ''; window.panel._closeSheet(0); done(res); }}, 800); }})""")
    page.wait_for_timeout(600)
    # and on the start page (iOS jumped back up at its end on every update)
    js("() => window.panel._tab('home')")
    page.wait_for_timeout(1500)
    r["quiet_home"] = js(f"""() => new Promise(done => {{ const v = {root}.getElementById('v-home'), seen = {{}}; let n = 0;
      const key = m => `${{m.type}}:${{m.attributeName || ''}}:${{m.target.id || m.target.nodeName}}`;
      const anim = m => ['transform', 'stroke-dashoffset', 'd'].includes(m.attributeName);  // fans, air flow, water wave: animated all the time
      const mo = new MutationObserver(list => {{ list.filter(m => !anim(m)).forEach(m => {{ n += 1; seen[key(m)] = (seen[key(m)] || 0) + 1; }}); window.seenHome = seen; }});
      mo.observe(v, {{ subtree: true, childList: true, characterData: true, attributes: true }});
      window.panel.hass = {{ ...window.hassFake }}; window.panel.hass = {{ ...window.hassFake }};
      setTimeout(() => {{ mo.disconnect(); done(n); }}, 300); }})""")
    r["seen_home"] = js("() => window.seenHome")
    js("() => window.panel._tab('settings')")
    r["auto_view"] = js(f"""() => {{ const p = window.panel, q = s => {root}.querySelector(s);
      const groups = [...{root}.querySelectorAll('#page-auto .auto-group')].map(h => h.textContent);
      const autos = [...{root}.querySelectorAll('#page-auto .auto-head')].map(h => h.id.slice(3));
      const showerInWater = !!q('#page-water #set-DuschvorratModus'), showerInAuto = !!q('#page-auto #set-DuschvorratModus');
      const summary = {root}.getElementById('navsum-auto').textContent;
      const tags = [...{root}.querySelectorAll('#page-auto .auto-head .tag')].length, switches = [...{root}.querySelectorAll('#page-auto .auto-head .switch')].length;
      p._showSection('coolrel', false); const jump = q('#page-coolrel .jump[data-open="pvcool"]'); if (jump) jump.click();
      const opened = q('#ah-pvcool') ? q('#ah-pvcool').getAttribute('aria-expanded') : null, page = !q('#page-auto').hidden;
      return {{ groups, autos, showerInWater, showerInAuto, summary, jump: !!jump, opened, page, tags, switches }}; }}""")
    js(f"() => {root}.getElementById('tab-home').click()")
    page.wait_for_timeout(200)

    # a room's target: a decimal only where there is one; the unit's picture cropped to the drawing on a phone
    r["targets"] = js(f"() => [...{root}.querySelectorAll('.rooms .tv')].map(x => x.textContent)")
    r["diagram_box"] = js(f"() => {root}.querySelector('svg.diagram').getAttribute('viewBox')")
    r["diagram_clip"] = js(f"() => getComputedStyle({root}.querySelector('svg.diagram')).overflow")

    # the hot water as a shower supply (switch in the automations): the card's label, value and − / + follow it
    E = data["config"]["entities"]
    if E.get("DuschvorratModus"):
        flip = """([e, on]) => { const h = window.hassFake; h.states = { ...h.states, [e]: { ...h.states[e], state: on } }; window.panel.hass = { ...h }; }"""
        card = f"() => [{root}.getElementById('w-set-t').textContent, {root}.getElementById('w-target').textContent, {root}.getElementById('w-up').getAttribute('aria-label')]"
        js("() => { window.calls = []; }")
        js(flip, [E["DuschvorratModus"], "on"])
        page.wait_for_timeout(200)
        r["shower_card"] = js(card)
        js(f"() => {root}.getElementById('w-up').click()")
        page.wait_for_timeout(900)
        r["shower_calls"] = [c for c in js("() => window.calls") if c[1] == "set_value"]
        js(flip, [E["DuschvorratModus"], "off"])
        page.wait_for_timeout(200)
        r["temp_card"] = js(card)
        r["shower_ids"] = [E["DuschvorratSoll"]]

    # names, options and states come from Home Assistant: anyone who can rename an entity must not get markup into the page
    r["escaped"] = js(f"""() => {{
      const bad = '<img src=x onerror="window.__xss=1">', h = window.hassFake, E = window.panel._config.entities;
      const room = Object.keys(h.states).find(e => e.startsWith('climate.'));
      const sel = E.Betriebsart;
      h.states = Object.fromEntries(Object.entries(h.states).map(([e, st]) => [e, {{ ...st, attributes: {{ ...st.attributes, friendly_name: bad + st.attributes.friendly_name,
        ...(e === sel ? {{ options: [...st.attributes.options, bad] }} : {{}}) }} }}]));
      window.panel.hass = {{ ...h }};
      const found = [];
      window.panel._sheetRoom(0, null); found.push({root}.querySelectorAll('#sheet-body img').length); window.panel._closeSheet();
      window.panel._sheetAll('unit', null); found.push({root}.querySelectorAll('#sheet-body img').length); window.panel._closeSheet();
      window.panel._sheetVentilation(null); found.push({root}.querySelectorAll('#sheet-body img').length); window.panel._closeSheet();
      h.states = Object.fromEntries(Object.entries(h.states).map(([e, st]) => [e, {{ ...st, attributes: {{ ...st.attributes, friendly_name: 'x' + bad }} }}]));
      window.panel.hass = {{ ...h }};
      return {{ found, label: window.panel._label('NichtUebersetzt'), img: {root}.querySelectorAll('img').length, xss: window.__xss || 0, room }};
    }}""")
    page.wait_for_timeout(300)
    r["escaped"]["xss"] = js("() => window.__xss || 0")
    # closing a sheet keeps the page where it was (focus went back to the opener and scrolled the page to it)
    r["sheet_keep"] = js(f"""async () => {{ const s = {root}, p = window.panel; p._config.look = 'soft'; p._update(); p._tab('home');
      const t = s.getElementById('by-wrap'); t.scrollIntoView({{block: 'end'}}); const top0 = Math.round(t.getBoundingClientRect().top);
      t.click(); await new Promise(r => setTimeout(r, 500)); const open = !s.getElementById('sheet').hidden;
      s.getElementById('sheet-close').click(); await new Promise(r => setTimeout(r, 600)); return [open, top0, Math.round(t.getBoundingClientRect().top)]; }}""")
    # a phone: a long sheet closes when pulled down anywhere while at its top (not only by its head)
    if page.viewport_size["width"] < 500:
        js("() => { const p = window.panel; p._sheetAll('unit', null); }")
        page.wait_for_timeout(500)
        g = js(f"""() => {{ const sh = {root}.getElementById('sheet'), b = sh.querySelector('#sheet-body').getBoundingClientRect();
          return [sh.classList.contains('scrolls'), b.x + b.width / 2, b.y + 140]; }}""")
        cdp = page.context.new_cdp_session(page)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": g[1], "y": g[2]}]})
        for i in range(1, 16):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": g[1], "y": g[2] + i * 25}]})
            page.wait_for_timeout(16)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        page.wait_for_timeout(700)
        r["sheet_pull"] = [g[0], js(f"() => {root}.getElementById('sheet').hidden")]
    # the review's changes: no outside chip while the picture shows it, a notice for a fault (none while all is well),
    # allowing the heating rod says so with undo, on a phone the T300 in one line instead of tiles
    r["ux"] = js(f"""async () => {{ const s = {root}, p = window.panel, h = window.hassFake, E = p._config.entities;
      p._config.look = 'soft'; p._update(); p._tab('home'); const shown = el => !!el && getComputedStyle(el).display !== 'none' && !el.hidden;
      const out = {{ outChip: s.getElementById('c-out-wrap').hidden, noAlert: !(p._alerts || []).some(a => a.k === 't300' || a.k === 'unit') }};
      const st0 = h.states[E.Stoerung];
      h.states = {{ ...h.states, [E.Stoerung]: {{ ...st0, state: 'on', attributes: {{ ...st0.attributes, hot_water_module: ['Hochdruckstörung'] }} }} }}; p.hass = {{ ...h }};
      out.alert = [...s.querySelectorAll('#alerts .alert')].map(a => a.textContent.trim());
      h.states = {{ ...h.states, [E.Stoerung]: st0 }}; p.hass = {{ ...h }};
      const rod = s.getElementById('rod'); if (rod && !rod.hidden) {{ rod.click(); await new Promise(r => setTimeout(r, 100)); }}
      out.toast = !s.getElementById('toast').hidden && s.getElementById('toast-text').textContent; out.undo = !s.getElementById('toast-undo').hidden;
      p._hideToast(); if (p._swPending) p._swPending.delete('E-Heizstab'); p._update();
      out.line = shown(s.getElementById('w-t3-line')); out.tiles = shown(s.getElementById('w-chips'));
      return out; }}""")
    # the T300's own heat pump: its sheet from the hot water card, a drawing with the values in place; the connection section
    r["t3"] = js(f"""async () => {{
      const s = {root}, p = window.panel; p._config.look = 'soft'; p._update(); p._tab('home');
      window.calls = []; const rod = s.getElementById('rod'), rodShown = !rod.hidden; rod.click(); await new Promise(r => setTimeout(r, 200));
      const rodCalls = window.calls.map(c => [c[0], c[1], c[2].entity_id === p.id('E-Heizstab')]), rodSheet = !s.getElementById('sheet').hidden;
      const tiles = [...s.querySelectorAll('#w-chips .chip:not([hidden])')].map(c => c.querySelector('b').textContent), fan = s.getElementById('w-fan-rpm').textContent;
      const btn = s.getElementById('t3-open'), shown = !btn.hidden; btn.click(); await new Promise(r => setTimeout(r, 300));
      const vals = [...s.querySelectorAll('.t3v')].filter(g => g.style.display !== 'none').map(g => s.getElementById('t3-' + g.dataset.k).textContent);
      const out = {{ rodShown, rodCalls, rodSheet, tiles, fan,
        shown, title: s.querySelector('#sheet-body h3').textContent, sub: s.getElementById('t3-sub').textContent, vals, today: s.getElementById('t3-today-hp').textContent }};
      p._closeSheet(); p._tab('settings'); p._showSection('conn', true); await new Promise(r => setTimeout(r, 300));
      const lk = p.id('HeimnetzWiederholt') || 'sensor.link_q', h0 = p._hass, e0 = p._config; out.link = [];
      p._config = {{ ...e0, entities: {{ ...e0.entities, HeimnetzWiederholt: lk }} }};
      for (const [level, sent_again] of [[null, 0], ['good', 12], ['some', 120], ['many', 900]]) {{
        p.hass = {{ ...h0, states: {{ ...h0.states, [lk]: {{ entity_id: lk, state: '1', attributes: {{ level, requests: 5700, sent_again }} }} }} }}; await new Promise(r => setTimeout(r, 60));
        const m = s.getElementById('link-more'), text = id => s.getElementById(id).textContent;
        out.link.push(m ? [text('link-val'), m.hidden, m.querySelectorAll('li').length, text('navsum-conn')] : null); }}
      out.linkFailed = []; for (const failed of [1, 12]) {{  // readings that stayed without an answer are named too
        p.hass = {{ ...h0, states: {{ ...h0.states, [lk]: {{ entity_id: lk, state: '0', attributes: {{ level: failed > 9 ? 'many' : 'some', requests: 5700, sent_again: 12, failed }} }} }} }};
        await new Promise(r => setTimeout(r, 60));
        out.linkFailed.push(s.getElementById('link-more').querySelector('.hint').textContent.split('. ').pop(), p._report().includes(`, ohne Antwort: ${{failed}}`)); }}
      // sending again switched off: says so instead of the share, no tips
      const sw = 'switch.link_again', most = {{ entity_id: lk, state: '16', attributes: {{ level: 'many', requests: 5700, sent_again: 900 }} }};
      p._config = {{ ...p._config, entities: {{ ...p._config.entities, AnfragenWiederholen: sw }} }};
      p.hass = {{ ...h0, states: {{ ...h0.states, [lk]: most, [sw]: {{ entity_id: sw, state: 'off', attributes: {{}} }} }} }}; await new Promise(r => setTimeout(r, 60));
      out.linkOff = [s.getElementById('link-val').textContent, s.getElementById('link-more').hidden, s.getElementById('navsum-conn').textContent.includes('wiederholt'),
        p._report().includes('Wiederholte Anfragen: ausgeschaltet')];
      out.linkWide = s.getElementById('page-conn').scrollWidth <= s.getElementById('page-conn').clientWidth + 1;
      p._config = e0; p.hass = h0; await new Promise(r => setTimeout(r, 60));
      // the report to copy: with the clipboard, by the old way without it, and by hand; rooms by number, never by name
      const clip = Object.getOwnPropertyDescriptor(navigator, 'clipboard'), exec = document.execCommand, rep = out.report = {{}}, rm = e0.rooms[0].n;
      const ids = {{ HeimnetzWiederholt: lk, [`NBE${{rm}}HeiztNicht`]: 'binary_sensor.rep_panel', [`NBE${{rm}}Schimmelgefahr`]: 'binary_sensor.rep_mold', Stoerung: 'binary_sensor.rep_fault' }};
      const on = (id, attributes = {{}}) => ({{ [id]: {{ entity_id: id, state: 'on', attributes }} }});
      p._config = {{ ...e0, unit: 'Haus Muster', version: '9.9.9', entities: {{ ...e0.entities, ...ids }} }};
      p.hass = {{ ...h0, config: {{ ...h0.config, version: '2026.12.3' }}, states: {{ ...h0.states, ...on('binary_sensor.rep_panel'), ...on('binary_sensor.rep_mold'),
        ...on('binary_sensor.rep_fault', {{ fault_1: '0x0000', fault_2: '0x0010', hot_water_module: [], last_fault: null,
          history: [{{ start: '2026-12-30T08:15:00+00:00', end: '2026-12-30T08:39:00+00:00', t300: [], t300_keys: [], unit: ['0:49 0x0004'] }},
            {{ start: '2026-11-02T08:15:00+00:00', end: '2026-11-02T08:39:00+00:00', t300: [], t300_keys: [], unit: ['0:50 0x0001'] }}] }}),
        [lk]: {{ entity_id: lk, state: '1', attributes: {{ level: 'good', requests: 5700, sent_again: 12 }} }} }} }};
      await new Promise(r => setTimeout(r, 60));
      const names = e0.rooms.map(x => (p._room(x.n) || {{}}).name).filter(Boolean), go = s.getElementById('report-copy'), said = () => s.getElementById('toast-text').textContent;
      rep.before = s.getElementById('report-text').hidden; let got = null;
      Object.defineProperty(navigator, 'clipboard', {{ configurable: true, value: {{ writeText: async x => {{ got = x; }} }} }});
      go.click(); await new Promise(r => setTimeout(r, 60));
      rep.when = new Date('2026-12-30T08:15:00+00:00').toLocaleTimeString('de', {{ hour: '2-digit', minute: '2-digit' }});
      rep.text = got; rep.shown = !s.getElementById('report-text').hidden && s.getElementById('report-text').textContent === got;
      rep.names = names.filter(x => got.includes(x)); rep.n = names.length; rep.said = [said()];
      Object.defineProperty(navigator, 'clipboard', {{ configurable: true, value: undefined }});
      let marked = null; document.execCommand = () => {{ const a = s.activeElement; marked = a && a.value; return true; }};
      go.click(); await new Promise(r => setTimeout(r, 60)); rep.old = marked === got; rep.said.push(said());
      document.execCommand = () => false; go.click(); await new Promise(r => setTimeout(r, 60)); rep.said.push(said());
      rep.left = s.querySelectorAll('textarea[readonly]').length;
      rep.wide = s.getElementById('page-conn').scrollWidth <= s.getElementById('page-conn').clientWidth + 1;
      document.execCommand = exec; if (clip) Object.defineProperty(navigator, 'clipboard', clip); else delete navigator.clipboard;
      p._hideToast(); s.getElementById('report-text').hidden = true; p._config = e0; p.hass = h0; await new Promise(r => setTimeout(r, 60));
      out.conn = [...s.querySelectorAll('.val-row')].map(b => [b.querySelector('.row-label').textContent, b.querySelector('.row-val').textContent]);
      p._tab('home'); await new Promise(r => setTimeout(r, 600)); return out;
    }}""")
    # the edit mode: hide the hot water, move the rooms to the top, hide a room; saved for the user, back to all with "Reset"
    # tiles and buttons lean towards a mouse, not towards a finger, and lie flat again when the mouse leaves; the hot water card stays flat
    r["tilt"] = js(f"""async () => {{
      const R = {root}, out = [], wait = ms => new Promise(d => setTimeout(d, ms));
      const move = async (el, type) => {{ const b = el.getBoundingClientRect();
        el.dispatchEvent(new PointerEvent('pointermove', {{ bubbles: true, composed: true, pointerType: type, clientX: b.left + 1, clientY: b.top + 1 }})); await wait(250); }};
      const room = R.querySelector('.rooms > .room'), chip = R.getElementById('c-chip'), water = R.getElementById('water');
      await move(room, 'touch'); out.push(room.style.transform);
      await move(room, 'mouse'); out.push(room.style.transform.includes('rotateX(-'));
      await move(chip, 'mouse'); out.push(chip.style.transform.includes('rotateX(-'));
      await move(water, 'mouse'); out.push(water.style.transform);
      await wait(900); out.push(room.style.transform + chip.style.transform); return out; }}""")
    r["edit"] = js(f"""async () => {{
      const s = {root}, p = window.panel, top = id => s.getElementById(id).getBoundingClientRect().top, shown = el => getComputedStyle(el).display !== 'none';
      p._config.look = 'soft'; p._update(); window.ws = [];
      const before = [shown(s.getElementById('edit-btn')), shown(s.getElementById('ed-banner')), shown(s.querySelector('.ed-bar'))];
      s.getElementById('edit-btn').click();
      const editing = [p.hasAttribute('editing'), shown(s.getElementById('ed-banner')), s.querySelectorAll('#v-home .ed-bar').length];
      s.querySelector('#water > .ed-bar .ed-vis').click();
      const bar = s.querySelector('#floors > .ed-bar [data-d="-1"]'); bar.click(); bar.click();
      const room = s.querySelector('.room'); room.querySelector('.ed-eye').click();
      const sheet = !s.getElementById('sheet').hidden;
      const collapsed = [shown(s.getElementById('water')), s.querySelector('#water .tankA').getClientRects().length > 0];
      s.getElementById('ed-done').click();
      const after = {{ water: shown(s.getElementById('water')), room: shown(room), roomsFirst: top('floors') < top('unit-card'),
        saved: window.ws.filter(m => m.type === 'frontend/set_user_data').map(m => m.value).pop() }};
      p._sheetRooms(null); after.chart = p._hs.rooms.map(r => r.n); p._closeSheet();
      // a favourite value, a room one place on, a hidden section of the energy tab
      s.getElementById('edit-btn').click(); s.querySelector('#favs .ed-pick').click();
      const pick = s.querySelector('.fav-pick'); pick.click(); p._closeSheet();
      const floorRooms = [...s.querySelector('.floor').querySelectorAll('.room')], ra = floorRooms[floorRooms.length - 2], rb = floorRooms[floorRooms.length - 1];
      const lastOff = rb.querySelector('[data-mv="1"]').disabled;
      ra.querySelector('[data-mv="1"]').click();
      s.getElementById('ed-done').click();
      const more = {{ fav: [...s.querySelectorAll('.fav')].map(f => f.dataset.k), favKey: pick.dataset.k, favsShown: shown(s.getElementById('favs')),
        lastOff, moved: +getComputedStyle(ra).order > +getComputedStyle(rb).order, movedLastOff: ra.querySelector('[data-mv="1"]').disabled }};
      p._tab('energy'); s.getElementById('edit-btn').click(); more.banner = s.getElementById('ed-banner').parentElement.id;
      s.querySelector('#e-cost > .ed-bar .ed-vis').click(); s.getElementById('ed-done').click();
      more.cost = shown(s.getElementById('e-cost')); more.energy = p._layout.energy;
      p._tab('review'); s.getElementById('edit-btn').click(); more.rbanner = s.getElementById('ed-banner').parentElement.id; s.getElementById('ed-done').click(); p._tab('home');
      after.more = more; p._setLayout(null);
      s.getElementById('edit-btn').click(); s.getElementById('ed-reset').click(); s.getElementById('ed-done').click();
      const reset = [shown(s.getElementById('water')), shown(room), top('floors') > top('unit-card')];
      return {{ before, editing, sheet, collapsed, after, reset }};
    }}""")
    # "New in version X": once after an update (remembered per user), never again once seen, never in the demo
    r["whats_new"] = js(f"""async () => {{ const p = window.panel, R = {root}, res = {{}};
      const conf = p._config; p._config = {{ ...conf, version: '2.0.0b2' }};
      window.ws = []; window.wsAnswer = m => m.type === 'frontend/get_user_data' ? {{ value: '1.3' }} : {{}};
      await p._whatsNew(); res.open = !R.getElementById('sheet').hidden; res.items = R.querySelectorAll('.nw-list li').length;
      res.saved = (window.ws.find(m => m.type === 'frontend/set_user_data') || {{}}).value;
      R.getElementById('nw-ok').click(); await new Promise(z => setTimeout(z, 900)); res.closed = R.getElementById('sheet').hidden;
      window.wsAnswer = m => m.type === 'frontend/get_user_data' ? {{ value: '2.0' }} : {{}};
      await p._whatsNew(); res.again = !R.getElementById('sheet').hidden;
      window.wsAnswer = null; p._config = {{ ...conf, version: '2.0.0', demo: true }};
      await p._whatsNew(); await new Promise(z => setTimeout(z, 300)); res.demo = !!R.getElementById('fv');  // first the choice of the view
      R.querySelector('.fv-pick[data-v=all]').click(); await new Promise(z => setTimeout(z, 1300));
      // the demo: the tour instead, through all its stops (switching tabs), back home at the end, remembered
      const tour = R.getElementById('tour'), seen = []; res.tour = !tour.hidden;
      for (let k = 0; k < 9 && !tour.hidden; k++) {{ seen.push([p._current || 'home', R.getElementById('tour-h').textContent]); R.getElementById('tour-next').click();
        await new Promise(z => setTimeout(z, 150)); }}
      res.tourSeen = seen; res.tourEnd = [tour.hidden, p._current || 'home', (window.ws.find(m => m.type === 'frontend/set_user_data' && m.key === 'proxon_control_tour') || {{}}).value];
      p._config = conf; window.wsAnswer = null; return res; }}""")
    # what's new since the last visit: a short tour over the unseen things (switching tab and settings section), skip remembers
    # them; a new user sees none (all marked seen)
    # the search in the settings: a name, another word for it, two words, something set elsewhere, nothing; a hit opens it
    r["find"] = js(f"""async () => {{ const p = window.panel, R = {root}, res = {{}}, wait = ms => new Promise(z => setTimeout(z, ms));
      p._tab('settings', true); p._closeSection(); await wait(400);
      const q = R.getElementById('sa-q');
      const type = v => {{ q.value = v; q.dispatchEvent(new Event('input')); return [...R.querySelectorAll('#sa-hits button')].map(b => [...b.querySelectorAll('b,small')].map(x => x.textContent)); }};
      res.shown = q.offsetHeight; res.label = type('bypass'); res.word = type('stromausfall'); res.two = type('stufe luftmenge');
      res.umlaut = type('KUHLEN').length;
      res.admin = type('aussenfuhler');
      const user = p._hass.user; p._hass.user = {{ ...user, is_admin: false }}; res.guest = type('aussenfuhler'); p._hass.user = user;
      res.none = [type('xyzzy').length, R.getElementById('sa-hits').textContent.length > 0, [...R.querySelectorAll('.sa-item')].filter(b => b.offsetWidth).length];
      type('luftmenge stufe 3'); R.querySelector('#sa-hits button').click(); await wait(700);
      const el = R.querySelector('.found'); res.open = [p._section, !!el && el.textContent.includes('Luftmenge Stufe 3')];
      p._closeSection(); await wait(300); type('boost unter'); const b = R.querySelector('#sa-hits button'); res.auto = !!b;
      if (b) {{ b.click(); await wait(700); res.auto = [p._section, R.getElementById('ah-boost').getAttribute('aria-expanded'), !!R.querySelector('.found')]; }}
      p._closeSection(); type(''); res.cleared = [R.getElementById('sa-hits').hidden, [...R.querySelectorAll('.sa-item')].filter(x => x.offsetWidth).length > 3];
      p._tab('home', true); return res; }}""")
    # why the level, the hot water or the cooling is as it is: an automation as a box with a way to its setting, else a line
    r["why"] = js(f"""async () => {{ const p = window.panel, R = {root}, h = window.hassFake, res = {{}}, wait = ms => new Promise(z => setTimeout(z, ms));
      const was = h.states, box = () => R.getElementById('why');
      const put = (k, state, attributes) => {{ const e = p.id(k); h.states = {{ ...h.states, [e]: {{ entity_id: e, state, attributes }} }}; p.hass = {{ ...h }}; }};
      p._tab('home', true); put('WarumLueftung', 'mold', {{ room: 0, humidity: 82, back: 2 }}); p._sheetVentilation(null); await wait(500);
      res.mold = [box().querySelector('small').textContent + box().querySelector('b').textContent, box().textContent];
      put('WarumLueftung', 'night_cooling', {{ inside: 25.1, outside: 18 }}); res.night = box().innerHTML;
      put('WarumLueftung', 'schedule', {{ until: '22:00' }}); res.schedule = box().textContent;
      put('WarumLueftung', 'set', {{ at: new Date().toISOString(), source: 'ha' }}); res.set = box().textContent;
      put('WarumLueftung', 'quick', {{ name: '<img src=x>', back: 2 }}); res.esc = box().querySelectorAll('img').length;
      put('IstLuefterstufe', '3', {{}}); put('LuftfeuchteRel', '28', {{}}); put('GrenzwertFeuchte', '30', {{}}); put('CurrentCO2', '1180', {{}}); put('GrenzwertCO2', '1100', {{}});
      put('WarumLueftung', 'auto', {{}}); res.auto = [box().textContent, (box().querySelector('.link') || {{ dataset: {{}} }}).dataset.sec];
      put('WarumLueftung', 'mold', {{ room: 0, humidity: 82, back: 2 }}); box().querySelector('.link').click(); await wait(900);
      res.go = [p._current, R.getElementById('ah-mold').getAttribute('aria-expanded'), R.getElementById('sheet').hidden];
      p._closeSection(); p._tab('home', true);
      put('WarumWarmwasser', 'solar', {{ value: 1850, since: new Date().toISOString(), back: 47 }}); p._sheetWater(null); await wait(400); res.water = box().textContent;
      put('WarumKuehlung', 'set', {{ at: new Date().toISOString(), source: 'ha' }}); p._sheetHeatPump(null); await wait(400); const none = box().hidden;
      put('WarumKuehlung', 'dew_point', {{ until: new Date().toISOString(), margin: 0.6 }}); res.cool = [none, box().textContent];
      h.states = was; p.hass = {{ ...h }}; p._closeSheet(); await wait(1200); res.closed = R.getElementById('sheet').hidden; return res; }}""")
    # a CO2 sensor of the house in place of the unit's: shown on the page, but not counted among what the unit measures
    r["co2"] = js(f"""async () => {{ const p = window.panel, R = {root}, h = window.hassFake, was = h.states, c = p._config, id = 'sensor.flur_co2',
        wait = ms => new Promise(z => setTimeout(z, ms)), own = p.id('CurrentCO2');
      const look = async () => {{ p.hass = {{ ...h }}; p._sheetAll('unit'); await wait(100);
        const listed = !!R.querySelector(`#sheet-body [data-e="${{p.id('CurrentCO2')}}"]`); p._closeSheet(); await wait(700);
        return [R.getElementById('air-wrap').hidden ||
          R.getElementById('co2-part').hidden ? null : R.getElementById('co2').textContent.replace(/\\s/g, ' '), p._secSummary('vent').includes('CO₂'), listed]; }};
      const res = {{ own: await look() }};
      h.states = {{ ...h.states, [id]: {{ entity_id: id, state: '812', attributes: {{ unit_of_measurement: 'ppm', friendly_name: 'Flur CO2' }} }} }};
      p._config = {{ ...c, co2_sensor: id, entities: {{ ...c.entities, CurrentCO2: id }} }}; res.house = await look();
      h.states = {{ ...h.states, [id]: {{ ...h.states[id], state: 'unavailable' }} }}; res.gone = await look();
      h.states = was; p._config = c; p.hass = {{ ...h }}; res.back = p.id('CurrentCO2') === own; return res; }}""")
    # the hot water log in the review tab and how the heat pump runs by outdoor temperature in its sheet
    r["runs"] = js(f"""async () => {{ const p = window.panel, R = {root}, h = window.hassFake, res = {{}}, wait = ms => new Promise(z => setTimeout(z, ms)), q = id => R.getElementById(id);
      const was = h.states, put = (k, state, attributes) => {{ const e = p.id(k); h.states = {{ ...h.states, [e]: {{ entity_id: e, state, attributes }} }}; p.hass = {{ ...h }}; }};
      const e = (d, rod, more) => {{ const t = Date.now() - d * 864e5; return {{ start: new Date(t).toISOString(), end: new Date(t + 7.2e6).toISOString(), from: 40.6, to: 50, low_from: 30, low_to: 47,
        pump: 7200, rod, wh_pump: 860, wh_rod: rod / 3600 * 1500, ct: 30, cut: false, ...more }}; }};
      p._tab('review', true); put('LetzteWarmwasserLadung', 'unknown', {{ history: [], history_since: new Date().toISOString(), running: null, speed: null }});
      p._updateEnergy(); res.none = [q('e-wl-card').hidden, q('wl-sub').textContent.length > 0, q('wl-list').children.length];
      put('LetzteWarmwasserLadung', new Date().toISOString(), {{ history: [e(1, 1800), e(2, 0), e(3, 0, {{ cut: true }}), e(4, 0), e(5, 0), e(6, 0), e(7, 0)], history_since: new Date().toISOString(),
        running: null, speed: {{ now: 3.3, before: 5, slower: true }} }});
      p._updateEnergy(); res.list = [...q('wl-list').children].slice(0, 3).map(x => x.querySelector('.fl-what').textContent + ' ' + x.querySelector('.fl-dur').textContent);
      res.sub = q('wl-sub').textContent; res.hint = q('wl-hint').textContent; const seen = () => [...q('wl-list').children].filter(x => x.offsetHeight).length;
      res.shown = seen(); q('wl-all').click(); res.all = seen(); q('wl-all').click();
      p._tab('home', true); put('KompressorLaufJeStart', '3.2', {{ classes: [{{ t: -4, h: 30, share: 100, starts: 0, per_day: 0, run_min: null }},
        {{ t: 12, h: 20, share: 20, starts: 12, per_day: 14.4, run_min: 20 }}],
        through_below: -2, short_from: 12, days: 9 }}); p._sheetHeatPump(null); await wait(400);
      res.bars = q('hp-runs').querySelectorAll('.bar').length; res.tip = q('hp-runs').querySelectorAll('title')[1].textContent; res.note = q('hp-runs-note').textContent;
      put('KompressorLaufJeStart', 'unknown', {{ classes: [], days: 0 }}); res.empty = [q('hp-runs').hasAttribute('hidden'), q('hp-runs-note').textContent.length > 0];
      h.states = was; p.hass = {{ ...h }}; p._closeSheet(); await wait(1200); return res; }}""")
    # the savings test: set up (a value that isn't the one now), running, paused, and its result
    r["trial"] = js(f"""async () => {{ const p = window.panel, R = {root}, h = window.hassFake, res = {{}}, q = id => R.getElementById(id), box = q('tr-body');
      const was = h.states, user = p._hass.user, call = p.call, acts = () => [...box.querySelectorAll('.tr-acts .chip')].map(b => b.textContent);
      const put = (state, attributes) => {{ const e = p.id('Sparversuch'); h.states = {{ ...h.states, [e]: {{ entity_id: e, state, attributes }} }}; p.hass = {{ ...h }}; p._updateTrial(); }};
      const kinds = {{ ventilation: {{ now: 2, min: 1, max: 4, len: 1, sections: 16, more: 8, blocker: null }}, water: {{ now: 47, min: 40, max: 55, len: 3, sections: 8, more: 4, blocker: null }},
        night: {{ now: 0, min: 0, max: 1, len: 1, sections: 16, more: 8, blocker: null }} }};
      const click = a => box.querySelector(a).click(), out = () => box.querySelector('output').textContent;
      p._tab('review', true); p._hass.user = {{ ...user, is_admin: true }}; h.user = p._hass.user; put('off', {{ kinds, last: null }});
      res.setup = [[...box.querySelectorAll('.seg button')].map(b => b.textContent), out()]; click('[data-act=up]'); res.setup.push(out()); click('[data-kind=water]'); res.setup.push(out());
      p.call = async (d, s, v) => {{ res.call = [s, v]; }}; click('[data-act=start]'); await new Promise(z => setTimeout(z, 50)); p.call = call;
      p._trKind = null; put('off', {{ kinds: {{ ...kinds, ventilation: {{ ...kinds.ventilation, blocker: 'schedule' }} }}, last: null }}); res.block = box.textContent;
      const next = new Date(Date.now() + 864e5).toISOString(), pt = i => ({{ side: 'ab'[i % 2], kwh: 6 - i % 2, t: i, start: next }});
      const run = {{ kinds, last: null, kind: 'ventilation', a: 2, b: 1, len: 1, sections: 16, side: 'b', next, why: null, repeats: 0, extended: false,
        points: [pt(0), pt(1), pt(2)], result: null, price_ct: 30 }};
      put('running', run); res.run = [box.querySelectorAll('.tr-days i').length, box.querySelectorAll('.tr-days i.on').length, box.querySelector('.tr-now').textContent];
      put('paused', {{ ...run, side: null, why: 'holiday' }}); res.paused = box.querySelector('.tr-now').textContent;
      const result = {{ diff: -0.8, range: 0.3, clear: true, slope: -0.3, t: 3, a: 6, b: 5.2, n: 6, co2: [690, 790] }}, done = {{ ...run, side: null, points: [0, 1, 2, 3, 4, 5].map(pt), result }};
      put('done', done); res.done = [box.querySelector('.tr-big').textContent, box.querySelectorAll('circle').length, acts()];
      res.wide = q('e-tr-card').scrollWidth <= q('e-tr-card').clientWidth + 1;
      put('done', {{ ...done, result: {{ ...result, clear: false, range: 1.2 }} }}); res.unclear = [box.querySelector('.tr-big').textContent, acts().length, acts()[2]];
      put('off', {{ kinds, last: null }}); click('[data-kind=night]'); res.night = [!box.querySelector('.stepper'), box.textContent.includes('mit Nachtabsenkung')];
      p.call = async (d, s, v) => {{ res.night.push([s, v]); }}; click('[data-act=start]'); await new Promise(z => setTimeout(z, 50)); p.call = call; p._trKind = null;
      put('done', {{ ...done, kind: 'night', a: 0, b: 1 }}); res.night.push(box.querySelector('.tr-big').textContent, acts(), [...box.querySelectorAll('thead th')].map(e => e.textContent));
      p._hass.user = {{ ...user, is_admin: false }}; h.user = p._hass.user; put('done', done); res.guest = [acts().length]; put('off', {{ kinds, last: null }}); res.guest.push(q('e-tr-card').hidden);
      h.user = user; h.states = was; p.hass = {{ ...h }}; p._tab('home', true); return res; }}""")
    r["news"] = js(f"""async () => {{ const p = window.panel, R = {root}, res = {{}}, tour = R.getElementById('tour'), wait = ms => new Promise(z => setTimeout(z, ms));
      const conf = p._config, saved = () => (window.ws.filter(m => m.type === 'frontend/set_user_data' && m.key === 'proxon_control_news').pop() || {{}}).value;
      p._config = {{ ...conf, demo: false }}; p._newsIds = [];
      let kept = ['energy', 'review', 'rooms', 'warm']; window.ws = []; window.wsAnswer = m => m.type === 'frontend/get_user_data' ? {{ value: m.key === 'proxon_control_news' ? kept : true }} : {{}};
      await p._newsFirst(); await wait(300);
      res.open = !tour.hidden; res.n = R.getElementById('tour-n').textContent; res.skip = R.getElementById('tour-skip').textContent;
      res.first = [p._current, R.getElementById('tour-h').textContent];
      R.getElementById('tour-next').click(); await wait(400);
      res.second = [p._current, p._section, R.getElementById('tour-h').textContent, !!p._tourEl && p._tourEl.id];
      R.getElementById('tour-skip').click(); await wait(200);
      res.end = [tour.hidden, p._current || 'home', saved()];
      kept = saved(); window.ws = []; await p._newsFirst(); await wait(100); res.again = !tour.hidden;
      window.ws = []; p._newsIds = []; window.wsAnswer = m => m.type === 'frontend/get_user_data' ? {{ value: null }} : {{}};
      await p._newsFirst(); await wait(400); res.fresh = [tour.hidden, saved()];
      // a new user chooses the view once: only what matters most (no tour), or everything with the tour; closed: as it is
      const sheet = R.getElementById('sheet'), pick = k => R.querySelector(`.fv-pick[data-v=${{k}}]`), lay = p._layout;
      const shut = async () => {{ for (let i = 0; i < 80 && !sheet.hidden; i++) await wait(50); await wait(100); }};  // the window slides frame by frame: slower on a busy computer
      const sv = k => window.ws.filter(m => m.type === 'frontend/set_user_data' && m.key === k).length;
      res.view = [!sheet.hidden, [...R.querySelectorAll('.fv-pick b')].map(b => b.textContent), sv('proxon_control_tour'), sheet.scrollWidth <= sheet.clientWidth + 1,
        [...R.querySelectorAll('.fv-pick')].every(b => b.scrollWidth <= b.clientWidth + 1)];
      pick('simple').click(); await shut(); res.viewSimple = [sheet.hidden, tour.hidden, p.hasAttribute('simple')]; p._setLayout({{ ...lay, simple: false }});
      await p._newsFirst(); await wait(400); pick('all').click(); await shut(); await wait(800); res.viewAll = [sheet.hidden, !tour.hidden, p.hasAttribute('simple')]; p._tourEnd(); await wait(100);
      await p._newsFirst(); await wait(400); p._closeSheet(); await shut(); res.viewShut = [sheet.hidden, tour.hidden, p.hasAttribute('simple')];
      p.toggleAttribute('kiosk', true); window.ws = []; await p._newsFirst(); await wait(200); res.viewKiosk = [sheet.hidden, sv('proxon_control_news')]; p.toggleAttribute('kiosk', false);
      window.wsAnswer = m => m.type === 'frontend/get_user_data' ? {{ value: m.key.startsWith('proxon_control_layout') ? {{ favs: [] }} : null }} : {{}};
      await p._newsFirst(); await wait(300); res.viewOwn = [sheet.hidden, sv('proxon_control_news')]; p._setLayout(lay);
      p._config = conf; window.wsAnswer = null; return res; }}""")
    # a heating panel without effect: a notice that opens the room; the room's limits (admins) as two number fields
    r["limits"] = js(f"""async () => {{ const p = window.panel, R = {root}, h = window.hassFake, wait = ms => new Promise(z => setTimeout(z, ms));
      const e = p.id('NBE0HeiztNicht'), res = {{ sensor: !!e }}; if (!e) return res;
      h.states = {{ ...h.states, [e]: {{ ...h.states[e], state: 'on' }} }}; p.hass = {{ ...h }}; await wait(100);
      const al = [...R.querySelectorAll('#alerts .alert')].find(b => b.textContent.includes('Wärmeelement'));
      res.alert = al ? al.textContent.trim() : null;
      if (al) {{ al.click(); await wait(500); }}
      res.sheet = !R.getElementById('sheet').hidden && !!R.getElementById('rl-lo');
      window.calls = []; const lo = R.getElementById('rl-lo'), hi = R.getElementById('rl-hi');
      if (lo) {{ lo.value = '18'; lo.dispatchEvent(new Event('change')); hi.value = ''; hi.dispatchEvent(new Event('change')); }}
      res.call = window.calls.filter(c => c[1] === 'set_room_limits').pop() || null;
      h.states = {{ ...h.states, [e]: {{ ...h.states[e], state: 'off' }} }}; p.hass = {{ ...h }};
      p._closeSheet(); await wait(500);
      // warm at: on the room's tile ("um 18:40") and in its sheet, while it is below its target and warming up
      const w = p.id('NBE0WarmUm'); res.warm = !!w;
      if (w) {{ const at = new Date(Date.now() + 75 * 60000), hm = at.toLocaleTimeString('de', {{ hour: '2-digit', minute: '2-digit' }});
        h.states = {{ ...h.states, [w]: {{ entity_id: w, state: at.toISOString(), attributes: {{}} }} }}; p.hass = {{ ...h }}; await wait(100);
        const tile = [...R.querySelectorAll('.room')].find(x => x.querySelector('.rs-v small') && x.querySelector('.rs-v small').textContent.includes(hm));
        res.warmTile = !!tile; p._sheetRoom(0, null); await wait(500); res.warmSheet = R.getElementById('r-sub').textContent.includes('warm ca. ' + hm);
        p._closeSheet(); await wait(500);
        h.states = {{ ...h.states, [w]: {{ entity_id: w, state: 'unknown', attributes: {{}} }} }}; p.hass = {{ ...h }}; await wait(100);
        res.warmGone = ![...R.querySelectorAll('.rs-v small')].some(x => x.textContent.includes(':')); }}
      // mould risk: a notice that opens the automation "more ventilation"
      const m = p.id('NBE0Schimmelgefahr'); res.mold = !!m;
      if (m) {{ h.states = {{ ...h.states, [m]: {{ ...h.states[m], state: 'on' }} }}; p.hass = {{ ...h }}; await wait(100);
        const ma = [...R.querySelectorAll('#alerts .alert')].find(b => b.textContent.includes('Schimmelgefahr'));
        res.moldAlert = ma ? ma.textContent.trim() : null; if (ma) {{ ma.click(); await wait(600); }}
        res.moldGo = [p._current, !!R.getElementById('ah-mold')];
        h.states = {{ ...h.states, [m]: {{ ...h.states[m], state: 'off' }} }}; p.hass = {{ ...h }}; p._tab('home', true); }}
      // settings that differ after a break: one is "ist 1 Einstellung", more are "sind 2 Einstellungen"
      const o = p.id('EinstellungenNachAusfall'); res.outage = [];
      if (o) {{ const was = h.states[o];
        for (const n of [1, 2]) {{ const attributes = {{ ...was.attributes, on: new Date().toISOString(), changes: Array(n).fill({{}}) }};
          h.states = {{ ...h.states, [o]: {{ ...was, state: 'on', attributes }} }}; p.hass = {{ ...h }}; await wait(100);
          const oe = [...R.querySelectorAll('#alerts .alert')].find(b => b.textContent.includes('Unterbrechung')); res.outage.push(oe ? oe.textContent.trim() : null); }}
        h.states = {{ ...h.states, [o]: was }}; p.hass = {{ ...h }}; }}
      return res; }}""")
    # an update while the page is open: the new build in the panel's config reloads the page once
    r["reload"] = js("""async () => { const p = window.panel; let n = 0; p._reload = () => { n += 1; };
      p._checkBuild('b1'); p._checkBuild('b1'); await new Promise(z => setTimeout(z, 1500)); const same = n;
      p._checkBuild('b2'); p._checkBuild('b2'); await new Promise(z => setTimeout(z, 1500));
      return [same, n, p._reloadFor]; }""")
    if data.get("card"):
        r["card"] = check_card(page, data)
    # last: it opens the energy tab with other values
    r["compare"] = js("""async () => {
        const P = window.panel, hs = P._hass, was = P._config, path = P._panelPath, out = {};
        // the T300's evaporator: no notice below 0 °C, one after 30 minutes below its own defrost limit, none without a limit
        const evap = P.id('T300Verdampfer'), rel = P.id('T300RelaisKompressor'), now = Date.now;
        const ice = (v, limit) => { P._iceSince = 0;
          P._hass = { ...hs, states: { ...hs.states, [rel]: { ...hs.states[rel], state: 'on' }, [evap]: { ...hs.states[evap], state: v, attributes: { defrost_below: limit } } } };
          P._alertList(); Date.now = () => now() + 31 * 60000;
          const a = P._alertList().find(x => x.k === 'ice'), h = P._health().find(x => x.k === 'T300Verdampfer'); Date.now = now; return [a ? a.text : null, h && h.lvl]; };
        out.ice = evap && rel ? [ice('-6', -15), ice('-16.5', -15), ice('-16.5', null)] : 'missing'; P._iceSince = 0; P._hass = hs;
        const sid = P.id('UeberhitzungIst'), goal = P.id('UeberhitzungSoll'), comp = P.id('DrehzahlKompressor'), mode = P.id('AktuellerBetrieb'), thaw = P.id('Abtauen');
        const heat = (v, s, min, defrost = 'off') => { const put = (e, x) => ({ [e]: { ...(hs.states[e] || { attributes: {} }), state: x } });
          P._shSince = 0; P._hass = { ...hs, states: { ...hs.states, ...put(sid, v), ...put(goal, s), ...put(comp, '3000'), ...put(mode, 'heating'), ...put(thaw, defrost) } };
          P._alertList(); Date.now = () => now() + min * 60000; P._alertList(); const h = P._health().find(x => x.k === 'UeberhitzungIst'); Date.now = now; P._hass = hs; return [h.lvl, h.note]; };
        out.superheat = sid && goal && thaw ? [heat('4.4', '8', 0), heat('4.4', '8', 31), heat('7', '8', 31), heat('4.4', '8', 31, 'on'), heat('-4.9', '300', 31)] : 'missing'; P._shSince = 0;
        // holiday: one switch starts at once, the other is the plan; dates and warm-up can only be changed while the plan is on
        { const hk = ['Urlaubsmodus', 'UrlaubGeplant', 'UrlaubAb', 'UrlaubBis', 'UrlaubVorlauf'].map(k => P.id(k)), $ = id => P.shadowRoot.getElementById(id);
        const day = n => new Date(Date.now() + n * 86400000).toISOString(), say = () => $('hol-plan').textContent;
        const rows = () => ['dt-UrlaubAb', 'dt-UrlaubBis', 'out-UrlaubVorlauf'].map(i => $(i).closest('.row').inert).join();
        let sent = []; const trip = (...v) => { sent = []; P._swPending = new Map();
          P.hass = { ...hs, callService: (d, s, x) => { sent.push([s, hk.indexOf(x.entity_id)]); return Promise.resolve(); },
            states: { ...hs.states, ...Object.fromEntries(hk.map((e, i) => [e, { ...(hs.states[e] || { attributes: {} }), state: String(v[i]) }])) } }; P._updateSettings(); };
        out.trip = []; P._tab('settings', true); P._showSection('holiday', true);
        trip('off', 'off', 'unknown', 'unknown', 6); out.trip.push(rows(), say()); P._toggle('Urlaubsmodus'); out.trip.push(sent.join());
        out.trip.push($('toast-text').textContent.startsWith('Urlaubsmodus läuft ab sofort')); $('toast-undo').click(); await new Promise(r => setTimeout(r, 20)); out.trip.push(sent.join());
        trip('off', 'on', 'unknown', 'unknown', 6); out.trip.push(rows(), say());
        trip('off', 'on', day(4), day(3), 6); out.trip.push(say().startsWith('Die Rückkehr liegt vor'));
        trip('off', 'on', day(4), day(4.1), 6); out.trip.push(say().startsWith('Die Reise ist kürzer'));
        trip('off', 'on', day(4), day(10), 6); out.trip.push(/^Beginnt am .+ und endet am .+ von selbst/.test(say())); P._toggle('UrlaubGeplant'); out.trip.push(sent.join());
        trip('on', 'on', day(-1), day(10), 6); out.trip.push(/^Läuft und endet am /.test(say()));
        P._swPending = new Map(); P.hass = hs; P._tab('home', true); }
        const page = (id, unit) => ({ config: { ...was, entry_id: id, unit, name: unit } }), pages = { proxon: page('one', 'Proxon'), 'proxon-einliegerwohnung': page('two', 'Einliegerwohnung') };
        const h = { ...hs, panels: pages };
        // the units side by side in the energy tab: the other unit has twice the power at half the COP
        const before = new Date(Date.now() - 30 * 86400000).toISOString().slice(0, 10);  // a day outside the running week
        const day = new Date().toISOString().slice(0, 10), e = was.entities, old = pages.proxon.config.entities, near = {}, far = {}, sts = { ...hs.states };
          const vals = { EnergieGesamtWoche: 100, EnergieWarmwasserWPWoche: 20, EnergieHeizstabWoche: 0, StromkostenWoche: 30, COPWaermepumpeHeute: 4 };
          for (const [k, v] of Object.entries(vals)) {
            near[k] = `sensor.near_${k}`; far[k] = `sensor.far_${k}`;
            const at = (cop, since) => (k === 'COPWaermepumpeHeute' ? { days: [{ d: before, kwh: 999, cop }], today: { d: day, kwh: 40, cop } } : { counting_since: since });
            sts[near[k]] = { state: String(v), attributes: at(4, '2020-01-01T00:00:00Z') };
            sts[far[k]] = { state: String(v * 2), attributes: at(2, new Date().toISOString()) };
          }
          const mine = pages['proxon-einliegerwohnung'].config; mine.entities = { ...e, ...near }; pages.proxon.config.entities = { ...e, ...far };
          P.panel = { url_path: 'proxon-einliegerwohnung', config: mine }; P.hass = { ...h, states: sts };
          P._tab('energy', true); P._cuPer = 'week'; P._updateUnits();
          const R = P.shadowRoot, card = R.getElementById('e-units-card');
          out.cu = { shown: !card.hidden, rows: [...R.querySelectorAll('#cu-tbl tbody tr')].map(r => [...r.cells].map(c => c.textContent)),
            hint: R.getElementById('cu-hint').textContent, say: R.getElementById('cu-say').hidden, wide: card.scrollWidth <= card.clientWidth + 1 };
          mine.entities = e; pages.proxon.config.entities = old;
          P.panel = { url_path: 'proxon-einliegerwohnung', config: mine }; P.hass = h; P._updateEnergy(); P._tab('home', true);
        P.panel = { url_path: path, config: was }; P.hass = hs; return { ...out.cu, ice: out.ice, superheat: out.superheat, trip: out.trip }; }""")
    return r


def check_card(page, data: dict) -> dict:
    """The dashboard card: its values, the fan level as an action, the small size, quiet updates, and without the page."""
    return page.evaluate("""async ([config]) => {
      const hass = { ...window.hassFake, panels: { proxon: { config } } }, res = {};
      const mk = c => { const e = document.createElement('proxon-card'); e.setConfig(c); e.hass = hass; document.body.appendChild(e); return e; };
      const big = mk({ show: ['aussen', 'zuluft', 'cop'] }), R = big.shadowRoot;
      res.tiles = [...R.querySelectorAll('.tv')].map(x => x.textContent);
      res.chip = R.getElementById('chip-t').textContent;
      res.look = big.getAttribute('look');
      const desk = mk({ show: ['zuluft'] }); desk.hass = { ...hass, themes: { darkMode: true }, panels: { proxon: { config: { ...config, look: 'desk' } } } };
      res.desk = [desk.getAttribute('look'), desk.hasAttribute('dark'), getComputedStyle(desk.shadowRoot.querySelector('ha-card')).borderTopLeftRadius,
        desk.style.getPropertyValue('--px-accent')]; desk.remove();
      res.water = R.getElementById('w-temp').textContent;
      res.fan = R.querySelectorAll('.fan button').length;
      window.calls = [];
      const off = [...R.querySelectorAll('.fan button')].find(b => b.getAttribute('aria-pressed') === 'false');
      off.click(); res.call = window.calls[0]; res.pressed = off.getAttribute('aria-pressed');
      let n = 0; const mo = new MutationObserver(l => { n += l.length; }); mo.observe(R, { subtree: true, childList: true, characterData: true, attributes: true });
      big.hass = { ...hass }; big.hass = { ...hass }; await new Promise(z => setTimeout(z, 100)); mo.disconnect(); res.quiet = n;
      const small = mk({ size: 'compact', show: ['zuluft'] });
      res.rows = [...small.shadowRoot.querySelectorAll('.row span')].map(x => x.textContent);
      res.smallFan = small.shadowRoot.querySelectorAll('.fan button').length;
      // the operating mode: only when wanted, the unit's own choices; a choice shows at once, is sent once, a failed one goes back
      { const id = config.entities.Betriebsart, s0 = hass.states[id], at = (o, more = {}) => ({ ...hass, ...more, states: { ...hass.states, [id]: { ...s0, state: o } } });
        const m = mk({ mode: true, show: ['zuluft'] }), M = m.shadowRoot, sel = () => M.getElementById('md'), other = s0.attributes.options.find(o => o !== 'eco_comfort');
        m.style.cssText = 'display:block;width:300px';
        const pick = o => { sel().value = o; sel().dispatchEvent(new Event('change')); }, fixed = () => [...M.querySelectorAll('.fan button')].every(b => b.disabled);
        m.hass = at('eco_comfort'); const md = res.mode = { grid: [big, small].map(e => e.getGridOptions().rows), plain: !R.getElementById('md'),
          n: sel().options.length, options: s0.attributes.options.length, other,
          eco: [sel().value === 'eco_comfort', fixed(), sel().options[0].textContent.length > 0], was: 'eco_comfort' };
        window.calls = []; pick(other); md.call = window.calls[0]; m.hass = at('eco_comfort'); md.held = [sel().value, fixed()];
        m.hass = at(other);
        m.hass = at('eco_comfort', { callService: () => Promise.reject(new Error('no')) }); pick(other); await new Promise(z => setTimeout(z, 30)); md.failed = sel().value;
        let q = 0; const mq = new MutationObserver(l => { q += l.length; }); mq.observe(M, { subtree: true, childList: true, characterData: true, attributes: true });
        m.hass = at('eco_comfort'); await new Promise(z => setTimeout(z, 60)); mq.disconnect(); md.quiet = q;
        const card = M.querySelector('ha-card'); md.wide = card.scrollWidth - card.clientWidth; m.remove();
        const k = mk({ size: 'compact', mode: true, show: [] }); md.row = [k.shadowRoot.querySelector('.row span').textContent, k.shadowRoot.getElementById('md-t').textContent]; k.remove(); }
      // the editor offers only what the unit has: no CO2 without a sensor
      { const { CurrentCO2, Betriebsart, ...few } = config.entities, ed = document.createElement('proxon-card-editor'), P0 = hass.panels.proxon;
        const offers = entities => { ed.setConfig({ show: ['co2'] }); ed.hass = { ...hass, panels: { ...hass.panels,
          proxon: { ...P0, config: { ...P0.config, entities } } } };
          const s = ed.firstChild.schema, vals = s.find(x => x.name === 'show').selector.select.options.map(o => o.value);
          return [vals.includes('co2'), s.some(x => x.name === 'mode'), s.some(x => x.name === 'water')]; };
        document.body.appendChild(ed); res.offers = [offers(config.entities), offers(few)]; ed.remove(); }
      const lost = document.createElement('proxon-card'); lost.setConfig({}); lost.hass = { ...window.hassFake, panels: {} }; document.body.appendChild(lost);
      res.missing = !!lost.shadowRoot.querySelector('.miss');
      res.stub = customElements.get('proxon-card').getStubConfig();
      res.picker = (window.customCards || []).map(c => c.type);
      // one room: − and + show at once and send one action, a room the unit doesn't have says so
      const rn = (config.rooms[0] || {}).n, rc = document.createElement('proxon-control-room-card'); rc.setConfig({ room: rn }); rc.hass = hass; document.body.appendChild(rc);
      const Q = rc.shadowRoot, val = () => Q.getElementById('r-v').textContent; window.calls = [];
      const first = val(), plus = Q.querySelectorAll('.r-step button')[1]; plus.click(); plus.click(); const shown = val();
      await new Promise(z => setTimeout(z, 800));
      let m = 0; const mo2 = new MutationObserver(l => { m += l.length; }); mo2.observe(Q, { subtree: true, childList: true, characterData: true, attributes: true });
      rc.hass = { ...hass }; rc.hass = { ...hass }; await new Promise(z => setTimeout(z, 60)); mo2.disconnect();
      const none = document.createElement('proxon-control-room-card'); none.setConfig({ room: 99 }); none.hass = hass; document.body.appendChild(none);
      res.room = { first, shown, calls: window.calls, quiet: m, temp: Q.getElementById('r-t').textContent, none: !!none.shadowRoot.querySelector('.miss'),
        stub: customElements.get('proxon-control-room-card').getStubConfig(hass).room === rn }; none.remove();
      // its heating panel: off, on, heating; a tap shows at once and is sent once, a failed one goes back; compact is one line; humidity
      { const cid = config.entities[`NBE${rn}Thermostat`], eid = config.entities[`NBE${rn}Waermeelement`], el = res.room.el = { shows: [] }, E = Q.getElementById('r-el');
      const say = (x, more) => ({ ...hass, ...more, states: { ...hass.states, 'sensor.hum': { state: '47.6', attributes: {} }, [eid]: { ...(hass.states[eid] || { attributes: {} }), state: x } } });
      for (const x of ['off', 'ready', 'heating', 'unavailable']) { rc.hass = say(x); el.shows.push([E.hidden, E.dataset.s, E.getAttribute('aria-pressed'), rc.hasAttribute('heat')]); }
      rc.hass = say('off'); window.calls = []; E.click(); el.tap = [E.dataset.s, window.calls.length, window.calls[0]]; el.own = window.calls[0][2].entity_id === cid;
      rc.hass = say('off'); el.held = E.dataset.s; rc.hass = say('ready'); window.calls = []; E.click(); el.back = [E.dataset.s, window.calls[0][2].hvac_mode]; rc.hass = say('off');
      rc.hass = say('off', { callService: () => Promise.reject(new Error('no')) }); E.click(); el.failing = E.dataset.s; await new Promise(z => setTimeout(z, 30)); el.failed = E.dataset.s;
      rc.setConfig({ room: rn, humidity: 'sensor.hum' }); rc.hass = say('heating'); const F = i => rc.shadowRoot.getElementById(i); el.hum = [F('r-h').hidden, F('r-h').textContent];
      rc.setConfig({ room: rn, element: false }); el.without = [F('r-el').hidden, F('r-fl').hasAttribute('hidden'), F('r-h').hidden];
      const tall = rc.getBoundingClientRect().height; rc.style.cssText = 'display:block;width:300px'; rc.setConfig({ room: rn, size: 'compact', humidity: 'sensor.hum' });
      el.small = [rc.getBoundingClientRect().height < tall, F('r-h').hidden, rc.shadowRoot.querySelector('ha-card').scrollWidth <= 300, F('r-name').clientWidth > 40, rc.getGridOptions().columns];
      for (const look of ['desk', 'tiles', 'soft']) { rc.setAttribute('look', look); el.small.push(rc.getBoundingClientRect().height < 72); }
      rc.style.cssText = ''; rc.setConfig({ room: rn }); rc.hass = hass;
      const ed = document.createElement('proxon-control-room-card-editor'), got = [];
      ed.addEventListener('config-changed', x => got.push(x.detail.config)); ed.setConfig({ room: rn }); ed.hass = hass; document.body.appendChild(ed);
      const send = v => ed.firstChild.dispatchEvent(new CustomEvent('value-changed', { detail: { value: v } }));
      send({ size: 'compact', element: false }); send({ size: 'normal', element: true, humidity: '' });
      el.edit = [ed.firstChild.schema.map(x => x.name), got.map(x => ({ ...x, room: x.room === rn }))]; ed.remove(); }
      // its temperature rolls to the new figure; all rooms, one floor
      const tid = config.entities[`NBE${rn}Thermostat`], was = hass.states[tid], big2 = Q.getElementById('r-t'),
        at = v => ({ ...hass, states: { ...hass.states, [tid]: { ...was, attributes: { ...was.attributes, current_temperature: v } } } });
      rc.hass = at(21.4); await new Promise(z => setTimeout(z, 600)); rc.hass = at(21.6); const mid = [big2.textContent, big2.querySelectorAll('.roll').length];
      await new Promise(z => setTimeout(z, 600)); res.room.roll = [...mid, big2.textContent, big2.children.length]; rc.remove();
      const all = document.createElement('proxon-rooms-card'); all.setConfig({}); all.hass = hass; document.body.appendChild(all);
      const cards = () => all.shadowRoot.querySelectorAll('proxon-control-room-card').length;
      res.room.rooms = [cards(), config.rooms.length]; all.setConfig({ size: 'compact' });
      res.room.lines = [cards(), all.shadowRoot.querySelectorAll('.rs-g.row1').length > 0,
        [...all.shadowRoot.querySelectorAll('proxon-control-room-card')].every(x => x.shadowRoot.querySelector('.rc.row1'))];
      const fl = config.rooms[0].floor; all.setConfig({ floor: String(fl) }); res.room.floor = [cards(), config.rooms.filter(x => x.floor === fl).length]; all.remove();
      // the hot water: its level, the glow while the heat pump charges, the target sent once
      const hw = document.createElement('proxon-water-card'); hw.setConfig({}); hw.hass = hass; document.body.appendChild(hw); const W = hw.shadowRoot, wa = res.room.water = {}; window.calls = [];
      wa.fill = W.getElementById('h-fill').style.transform; wa.first = W.getElementById('r-v').textContent; W.querySelector('.r-step button').click(); wa.shown = W.getElementById('r-v').textContent;
      await new Promise(z => setTimeout(z, 800)); wa.calls = window.calls;
      let k = 0; const mo3 = new MutationObserver(l => { k += l.length; }); mo3.observe(W, { subtree: true, childList: true, characterData: true, attributes: true });
      hw.hass = { ...hass }; await new Promise(z => setTimeout(z, 60)); mo3.disconnect(); wa.quiet = k;
      const rel = config.entities.T300RelaisKompressor, hot = v => { hw.hass = { ...hass, states: { ...hass.states, [rel]: { ...hass.states[rel], state: v } } }; return hw.hasAttribute('charging'); };
      wa.heat = rel && hass.states[rel] ? [hot('on'), hot('off')] : null; hw.remove();
      // energy: today from the sensors, the days before from the statistics (asked once), a failed answer is not asked again at once
      const en = document.createElement('proxon-energy-card'), day = new Date(), asked = []; day.setHours(0, 0, 0, 0); day.setDate(day.getDate() - 1);
      const stat = ok => ({ ...hass, callWS: x => { asked.push(x.type);
        return ok ? Promise.resolve({ [config.entities.EnergieGesamt]: [{ start: day.getTime(), change: 740.7 }],
          [config.entities.EnergieWarmwasserWP]: [{ start: day.getTime(), change: 246.9 }] }) : Promise.reject(new Error('no')); } });
      en.setConfig({ name: 'Strom' }); en.hass = stat(true); document.body.appendChild(en); await new Promise(z => setTimeout(z, 60));
      const N = en.shadowRoot, bars = [...N.querySelectorAll('#n-days > span')], ea = res.room.energy = {
        name: N.getElementById('n-name').textContent, kwh: N.getElementById('n-kwh').textContent, n: bars.length,
        yesterday: bars[5].querySelector('b').textContent, full: bars[5].querySelector('i').style.transform,
        hot: bars[5].querySelector('.hot').style.transform, key: !N.getElementById('n-hot').hidden,
        empty: bars[0].querySelector('b').textContent, now: bars[6].className,
        wide: en.scrollWidth - en.offsetWidth };
      let q0 = 0; const mo4 = new MutationObserver(l => { q0 += l.length; }); mo4.observe(N, { subtree: true, childList: true, characterData: true, attributes: true });
      en.hass = stat(true); await new Promise(z => setTimeout(z, 60)); mo4.disconnect(); ea.quiet = q0; ea.asked = asked.length; en.remove();
      const bad = document.createElement('proxon-energy-card'); bad.setConfig({}); asked.length = 0; bad.hass = stat(false); await new Promise(z => setTimeout(z, 30));
      bad.hass = stat(false); ea.retry = asked.length;
      const noE = { ...hass, states: { ...hass.states } }; delete noE.states[config.entities.EnergieGesamtHeute]; bad.hass = noE; ea.none = !!bad.shadowRoot.querySelector('.miss');
      // quick actions: buttons, the running one with its minutes and +15 min; one tap at a time; only the chosen ones; the editor
      const qe = config.entities.Schnellaktion, acts = [{ id: 'a1', name: 'Kochen', minutes: 30, steps: [] }, { id: 'b2', name: 'Sauna', minutes: 0, steps: [] }], sent = []; let let_go = () => {};
      const quick = (index, until, state = 'x', wait = false) => ({ ...hass, callService: (d, s, x) => { sent.push([s, x]); return wait ? new Promise(z => { let_go = z; }) : Promise.resolve(); },
        states: { ...hass.states, [qe]: { entity_id: qe, state, attributes: state === 'unavailable' ? {} : { index, until, actions: acts } } } });
      const qk = document.createElement('proxon-quick-card'), qR = qk.shadowRoot, end = new Date(Date.now() + 12 * 60000).toISOString(), nap = ms => new Promise(z => setTimeout(z, ms));
      const seen = () => [...qR.querySelectorAll('.q-b')].map(b => [b.firstChild.textContent, b.lastChild.textContent, b.getAttribute('aria-pressed')]);
      qk.setConfig({}); qk.hass = quick(null, null); document.body.appendChild(qk);
      const qa = res.room.quick = { idle: seen(), head: qR.getElementById('q-open').textContent };
      qR.querySelectorAll('.q-b')[1].click(); await nap(5); qk.hass = quick(0, end); qa.run = seen(); qa.more = [...qR.querySelectorAll('.q-m')].map(b => getComputedStyle(b).display !== 'none');
      qR.querySelector('.q-b').click(); await nap(5); qR.querySelector('.q-m').click(); await nap(5); qa.calls = [...sent]; qa.wide = qk.scrollWidth - qk.offsetWidth;
      for (let i = 0; i < 100 && (i < 10 || qR.querySelector('.roll')); i++) await nap(50);  // until the rolling figure has come to rest
      let q5 = 0; const mo5 = new MutationObserver(l => { q5 += l.length; }); mo5.observe(qR, { subtree: true, childList: true, characterData: true, attributes: true });
      qk.hass = quick(0, end); await nap(30); mo5.disconnect(); qa.quiet = q5;
      sent.length = 0; qk.hass = quick(0, end, 'x', true); qR.querySelector('.q-m').click(); qR.querySelector('.q-m').click(); await nap(5); qa.once = sent.length;
      let_go(); await nap(5);
      qk.hass = quick(0, null); qa.open = [seen()[0][1], getComputedStyle(qR.querySelector('.q-m')).display !== 'none'];
      sent.length = 0; qk.setConfig({ actions: ['b2'] }); qk.hass = quick(0, end); qa.one = seen(); qR.querySelector('.q-b').click(); await nap(5); qa.oneCall = sent[0];
      qk.setConfig({ actions: ['zz'] }); qa.gone = qR.querySelector('.miss').textContent;
      qk.hass = quick(0, end, 'unavailable'); qa.off = qR.querySelector('.miss').textContent; qk.remove();
      const qd = customElements.get('proxon-quick-card').getConfigElement(), out = []; qd.addEventListener('config-changed', e => out.push(e.detail.config));
      qd.setConfig({}); qd.hass = quick(null, null);
      for (const actions of [['b2'], []]) qd.firstChild.dispatchEvent(new CustomEvent('value-changed', { detail: { value: { actions } } }));
      qa.edit = [out[0].actions, 'actions' in out[1], qd.firstChild.schema[0].selector.select.options.map(o => o.label)];
      const ed = customElements.get('proxon-rooms-card').getConfigElement(); ed.setConfig({ floor: 'all' }); ed.hass = hass;
      let got = null; ed.addEventListener('config-changed', e => { got = e.detail.config; });
      ed.firstChild.dispatchEvent(new CustomEvent('value-changed', { detail: { value: { floor: '1' } } })); wa.edit = !!got && got.floor === '1';
      // two units: a card shows the chosen one, its actions and its link mean that one, without a choice the first; the choice in the editors
      const own = { ...config, entry_id: 'one', unit: 'Proxon' }, flat = { ...config, entry_id: 'two', unit: 'Einliegerwohnung' };
      const both = { ...quick(null, null), panels: { 'proxon-einliegerwohnung': { config: flat }, proxon: { config: own } } }, un = res.units = {};
      const pair = [{}, { unit: 'two' }].map(c => { const e = mk(c); e.hass = both; return e; });
      un.names = [...pair, big].map(e => e.shadowRoot.getElementById('u-name').textContent); un.paths = pair.map(e => e._page.url_path); pair.forEach(e => e.remove());
      const q2 = document.createElement('proxon-quick-card'); q2.setConfig({ unit: 'two' }); q2.hass = both; document.body.appendChild(q2);
      sent.length = 0; q2.shadowRoot.querySelector('.q-b').click(); await nap(5); un.call = sent[0]; q2.setConfig({ unit: 'gone' }); un.gone = !!q2.shadowRoot.querySelector('.miss'); q2.remove();
      un.edit = ['proxon-card', 'proxon-water-card'].map(n => [hass, both].map(h => {
        const e = customElements.get(n).getConfigElement(); e.setConfig({}); e.hass = h; const f = e.firstChild, x = f.schema.find(y => y.name === 'unit');
        return x ? [f.computeLabel(x), f.data.unit, x.selector.select.options.map(o => o.label)] : null; }));
      [big, small, lost].forEach(e => e.remove());
      return res; }""", [data["config"]])


if __name__ == "__main__":
    print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2:] or list(SIZES))))
