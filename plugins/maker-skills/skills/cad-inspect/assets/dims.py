"""Dimensions you can confirm: a registry of every number in a design, with where it came from and how far it can be off.

    from dims import Dims
    d = Dims("Wall shelf", process="cnc_router", material="ply_mr")
    T  = d.given("T", 18, "Ply thickness", tol=d.material_tol())   # the user said or measured it
    W  = d.open("W", 600, "Outside width")                          # our guess: the user should confirm or correct
    SL = d.derived("slot", T + d.fit("slot_over_t"), "Slot width", f"T + {d.fit('slot_over_t')} fit")
    d.hdim("W", 0, W, -25)                                          # an SVG dimension line, coloured by status
    checks = [d.stack("Tab fits slot", plus=["slot"], minus=["T"], need=(0.2, 2.0))]   # need=(lo, float('inf')) for 'at least lo'
    page += d.panel_html()                                          # the Dimensions table + "Copy for Claude"
    summary["dims"] = d.to_json()                                   # the inspector shows the same table

Statuses: given (true, from the user), open (our guess, unconfirmed), derived (follows from others), fit (an
allowance from tolerances.json). Every dimension still unconfirmed is drawn amber with a "?" in each view, so the user
can say which numbers are true. Tolerances are rules of thumb unless the user measured them; say so.
"""
import html
import json
import pathlib

TOL = json.loads((pathlib.Path(__file__).with_name("tolerances.json")).read_text())
STATUS = {"given": "true", "open": "unconfirmed", "derived": "follows", "fit": "allowance"}


def _n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Dims:
    def __init__(self, title, process=None, material=None, tick=4):
        """tick = dimension end-tick half-length in SVG units. For big drawings also set --dim-font / --dim-stroke
        on :root in the page CSS (defaults 4.6px / .5, sized for mm sheets around 200 mm)."""
        self.title, self.items, self.tick = title, {}, tick
        self.process = TOL["processes"].get(process, {}) if process else {}
        self.material = TOL["materials"].get(material, {}) if material else {}
        self.pname, self.mname = process, material

    # ---- recording
    def _add(self, key, v, what, status, tol=(0.0, 0.0), why=""):
        self.items[key] = dict(key=key, v=float(v), what=what, status=status, tol=[float(tol[0]), float(tol[1])], why=why)
        return v

    def given(self, key, v, what, tol=(0, 0), why="from you"):
        return self._add(key, v, what, "given", tol, why)

    def open(self, key, v, what, tol=(0, 0), why="our guess"):
        return self._add(key, v, what, "open", tol, why)

    def derived(self, key, v, what, why, tol=None):
        return self._add(key, v, what, "derived", tol or (0, 0), why)

    def fit(self, name):
        """A clearance from the process table (tolerances.json), recorded as a 'fit' dimension."""
        f = self.process["fits"][name]
        self._add(f"fit:{name}", f["v"], f["what"], "fit", (0, 0), f"{self.pname}, rule of thumb")
        return f["v"]

    def material_tol(self):
        return tuple(self.material.get("t_tol", (0, 0)))

    def process_tol(self):
        return tuple(self.process.get("position_tol", (0, 0)))

    def place(self, key, a, b):
        """Where the dimension sits in the 3D model (two [x, y, z] points, model mm): the inspector draws it there."""
        self.items[key]["at"] = [list(map(float, a)), list(map(float, b))]

    def confirm(self, *keys):
        """Mark dimensions the user has said are true (paste their 'Copy for Claude' answer, then call this)."""
        for k in keys:
            self.items[k]["status"], self.items[k]["why"] = "given", "confirmed by you"

    # ---- checks
    def stack(self, name, plus, minus, need):
        """Worst-case stack: sum(plus) - sum(minus) must stay within need=(lo, hi) at both tolerance extremes."""
        it = self.items
        lo = sum(it[k]["v"] + it[k]["tol"][0] for k in plus) - sum(it[k]["v"] + it[k]["tol"][1] for k in minus)
        hi = sum(it[k]["v"] + it[k]["tol"][1] for k in plus) - sum(it[k]["v"] + it[k]["tol"][0] for k in minus)
        nom = sum(it[k]["v"] for k in plus) - sum(it[k]["v"] for k in minus)
        ok = lo >= need[0] and hi <= need[1]
        unconf = [k for k in plus + minus if it[k]["status"] == "open"]
        want = f"at least {_n(need[0])}" if need[1] >= 1e6 else f"{_n(need[0])} to {_n(need[1])}"
        detail = f"{_n(nom)} nominal, {_n(lo)} to {_n(hi)} worst case; need {want}"
        if unconf:
            detail += f" · rests on unconfirmed {', '.join(unconf)}"
        return dict(name=name, ok=ok, detail=detail)

    # ---- drawing (SVG user units = mm)
    def label(self, key):
        d = self.items[key]
        t = _n(d["v"])
        if d["tol"] != [0.0, 0.0]:
            t += f" ({_n(d['tol'][0])}/+{_n(d['tol'][1])})"
        return t + ("?" if d["status"] == "open" else "")

    def _cls(self, key):
        return f'dimc s-{self.items[key]["status"]}'

    def hdim(self, key, x0, x1, y, text=None, fs=None):
        t = html.escape(text or self.label(key))
        st, k = (f' style="font-size:{fs}px"' if fs else ""), self.tick
        return (f'<g class="{self._cls(key)}" data-dim="{html.escape(key)}"><title>{html.escape(self.items[key]["what"])}</title>'
                f'<path d="M{x0} {y}H{x1}M{x0} {y-k}v{2*k}M{x1} {y-k}v{2*k}"/>'
                f'<text x="{(x0+x1)/2}" y="{y-k}" text-anchor="middle"{st}>{t}</text></g>')

    def vdim(self, key, x, y0, y1, text=None, fs=None):
        t = html.escape(text or self.label(key))
        st, k = (f' style="font-size:{fs}px"' if fs else ""), self.tick
        return (f'<g class="{self._cls(key)}" data-dim="{html.escape(key)}"><title>{html.escape(self.items[key]["what"])}</title>'
                f'<path d="M{x} {y0}V{y1}M{x-k} {y0}h{2*k}M{x-k} {y1}h{2*k}"/>'
                f'<text x="{x-k}" y="{(y0+y1)/2}" text-anchor="end"{st}>{t}</text></g>')

    # ---- page
    def to_json(self):
        return dict(title=self.title, process=self.pname, material=self.mname, items=list(self.items.values()))

    def panel_html(self):
        """Self-contained Dimensions section for a lo-fi sheet (CSS + table + script). Place it after the views."""
        return f"<style>{PANEL_CSS}</style>" + PANEL_HTML + f"<script>const DIMS={json.dumps(self.to_json())};\n{PANEL_JS}</script>"


PANEL_CSS = """
svg .dimc path { fill: none; stroke: var(--ink-soft); stroke-width: var(--dim-stroke, .5); }
svg .dimc text { fill: var(--ink-soft); font-size: var(--dim-font, 4.6px); }
svg .dimc { cursor: pointer; }
svg .dimc.s-open path { stroke: var(--dim-open, #c26a00); stroke-dasharray: 2 1.2; }
svg .dimc.s-open text { fill: var(--dim-open, #c26a00); font-weight: 600; }
svg .dimc.s-given text, svg .dimc.ok text { fill: var(--ink); }
svg .dimc.ok path { stroke: var(--ink); stroke-dasharray: none; }
svg .dimc.ok text { font-weight: 400; }
svg .dimc.chg text { fill: var(--accent); }
svg .dimc.hl path { stroke-width: calc(var(--dim-stroke, .5) * 2.5); } svg .dimc.hl text { text-decoration: underline; }
.dims { background: var(--sheet); border: 1px solid var(--steel-edge); padding: 14px 16px; min-width: 0; }
.dims h2 { font: 700 20px/1.1 var(--display); letter-spacing: .04em; text-transform: uppercase; margin: 0 0 4px; }
.dims .lead { margin: 0 0 10px; color: var(--ink-soft); max-width: 70ch; }
.dims table { width: 100%; border-collapse: collapse; font-size: 14px; }
.dims td input { width: 6.5em; font: 13px var(--mono); padding: 3px 5px; border: 1px solid var(--steel-edge); background: var(--paper); color: var(--ink); }
.dims .st { font: 500 11px/1 var(--mono); padding: 3px 6px; border: 1px solid currentColor; white-space: nowrap; }
.dims .st-open { color: var(--dim-open, #c26a00); } .dims .st-given { color: var(--ink); } .dims .st-derived, .dims .st-fit { color: var(--ink-soft); }
.dims button { font: 13px var(--body); border: 1px solid var(--steel-edge); background: var(--paper); color: var(--ink); padding: 4px 10px; cursor: pointer; }
.dims button.on { background: var(--ink); color: var(--sheet); border-color: var(--ink); }
.dims .bar { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-top: 12px; }
.dims textarea { width: 100%; min-height: 4.5em; font: 13px var(--mono); margin-top: 10px; padding: 6px; border: 1px solid var(--steel-edge); background: var(--paper); color: var(--ink); }
.dims tr.hl td { background: color-mix(in srgb, var(--accent) 12%, transparent); }
.dims .why { color: var(--ink-soft); font-size: 12.5px; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --dim-open: #ffab4a; } }
:root[data-theme="dark"] { --dim-open: #ffab4a; }
"""

PANEL_HTML = """<section class="dims" id="dims"><h2>Dimensions</h2>
<p class="lead">Amber numbers with a <b>?</b> are our guesses. Tick the ones that are true, type the real value where
it's wrong, then press <b>Copy for Claude</b> and paste it back. Tap a dimension in a drawing to find it here.</p>
<div class="tblwrap"><table><thead><tr><th>Dimension</th><th>Value mm</th><th>Tolerance</th><th>Status</th><th>True?</th><th>Real value</th></tr></thead>
<tbody id="dimrows"></tbody></table></div>
<textarea id="dimnote" placeholder="Anything else that's fixed (a wall, a part you already own, a measurement)?"></textarea>
<div class="bar"><button id="dimcopy">Copy for Claude</button><span id="dimmsg" class="why"></span></div></section>"""

PANEL_JS = r"""
(() => {
  const KEY = "dims:" + DIMS.title, rows = document.getElementById("dimrows");
  let st = {}; try { st = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };
  const fmt = v => (+v.toFixed(2)).toString();
  const svgOf = k => document.querySelectorAll(`[data-dim="${CSS.escape(k)}"]`);
  function paint(k) {
    const s = st[k] || {};
    svgOf(k).forEach(g => { g.classList.toggle("ok", !!s.ok); g.classList.toggle("chg", !!s.val);
      const t = g.querySelector("text"); if (!t) return; if (!g.dataset.l) g.dataset.l = t.textContent;
      t.textContent = s.val ? s.val + " (was " + g.dataset.l.replace(/\?$/, "") + ")" : s.ok ? g.dataset.l.replace(/\?$/, "") : g.dataset.l; });
  }
  DIMS.items.forEach(d => {
    const tr = document.createElement("tr"); tr.id = "dim-" + d.key;
    const tol = d.tol[0] || d.tol[1] ? `${fmt(d.tol[0])} / +${fmt(d.tol[1])}` : "";
    tr.innerHTML = `<td><b></b><div class="why"></div></td><td class="mono">${fmt(d.v)}</td><td class="mono">${tol}</td>
      <td><span class="st st-${d.status}">${{given:"true",open:"unconfirmed",derived:"follows",fit:"allowance"}[d.status]}</span></td>
      <td></td><td></td>`;
    tr.querySelector("b").textContent = d.what; tr.querySelector(".why").textContent = d.key + " · " + d.why;
    if (d.status === "open" || d.status === "given") {
      const b = document.createElement("button"); b.textContent = "True"; b.type = "button";
      const inp = document.createElement("input"); inp.inputMode = "decimal"; inp.placeholder = fmt(d.v);
      const s = st[d.key] || {}; b.classList.toggle("on", !!s.ok); inp.value = s.val || "";
      b.onclick = () => { st[d.key] = {ok: !(st[d.key] || {}).ok}; inp.value = ""; b.classList.toggle("on", st[d.key].ok); paint(d.key); save(); };
      inp.oninput = () => { st[d.key] = {val: inp.value.trim()}; b.classList.remove("on"); paint(d.key); save(); };
      tr.children[4].appendChild(b); tr.children[5].appendChild(inp);
    }
    rows.appendChild(tr); paint(d.key);
    svgOf(d.key).forEach(g => g.addEventListener("click", () => {
      document.querySelectorAll(".hl").forEach(x => x.classList.remove("hl"));
      tr.classList.add("hl"); svgOf(d.key).forEach(x => x.classList.add("hl"));
      tr.scrollIntoView({behavior: "smooth", block: "center"});
    }));
  });
  const note = document.getElementById("dimnote"); note.value = st.__note || "";
  note.oninput = () => { st.__note = note.value; save(); };
  document.getElementById("dimcopy").onclick = async () => {
    const ok = [], chg = [], left = [];
    DIMS.items.forEach(d => { const s = st[d.key] || {};
      if (s.ok) ok.push(`${d.key}=${fmt(d.v)}`);
      else if (s.val) chg.push(`${d.key}: ${fmt(d.v)} -> ${s.val}`);
      else if (d.status === "open") left.push(`${d.key}=${fmt(d.v)}`); });
    let t = `Dimensions for ${DIMS.title}:\n`;
    if (ok.length) t += `True (lock these): ${ok.join(", ")}\n`;
    if (chg.length) t += `Change: ${chg.join("; ")}\n`;
    if (left.length) t += `Still unconfirmed: ${left.join(", ")}\n`;
    if (st.__note) t += `Also fixed: ${st.__note}\n`;
    const msg = document.getElementById("dimmsg");
    try { await navigator.clipboard.writeText(t); msg.textContent = "Copied. Paste it into the chat."; }
    catch (e) { note.value = t; msg.textContent = "Copy blocked: the text is in the box above."; }
  };
})();
"""
