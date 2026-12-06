# Investor Fears Index monitor

The daily Investor Fears Index of Bollerslev and Todorov (2011), computed from
E-mini S&P 500 options and futures. The index (eq. 32) is the left-tail variance risk
premium less the right-tail one, each the physical less the risk-neutral expectation
of jump variation beyond a 10% move. It moves down when investors pay more to insure
against crashes than against rallies.

```{raw} html
<style>
  .fi-monitor { --ink: #1f2933; --muted: #6b7785; --grid: #e3e7eb; --surface: #ffffff;
    --blue: #2a78d6; --blue-soft: #9ec2ee; --orange: #eb6834; font-family: inherit; }
  @media (prefers-color-scheme: dark) {
    .fi-monitor { --ink: #e8ecf0; --muted: #98a4b0; --grid: #38424d; --surface: #1b2127;
      --blue: #5b9ae6; --blue-soft: #35597f; --orange: #f08a5d; }
  }
  .fi-monitor .tiles { display: flex; flex-wrap: wrap; gap: 12px; margin: 16px 0; }
  .fi-monitor .tile { flex: 1 1 160px; border: 1px solid var(--grid); border-radius: 6px;
    padding: 10px 14px; }
  .fi-monitor .tile .label { font-size: 0.8em; color: var(--muted); }
  .fi-monitor .tile .value { font-size: 1.7em; font-weight: 600; color: var(--ink); }
  .fi-monitor .tile .note { font-size: 0.8em; color: var(--muted); }
  .fi-monitor figure { margin: 24px 0; position: relative; }
  .fi-monitor figcaption { font-size: 0.9em; color: var(--muted); margin-top: 4px; }
  .fi-monitor h3 { margin: 0 0 4px; font-size: 1.05em; }
  .fi-monitor svg { width: 100%; height: auto; display: block; overflow: visible; }
  .fi-monitor svg text { fill: var(--muted); font-size: 11px; }
  .fi-monitor svg .tick { stroke: var(--grid); stroke-width: 1; }
  .fi-monitor .legend { display: flex; gap: 16px; font-size: 0.85em; color: var(--ink);
    margin: 4px 0; flex-wrap: wrap; }
  .fi-monitor .legend i { display: inline-block; width: 18px; height: 0; margin-right: 6px;
    vertical-align: middle; border-top: 2px solid; }
  .fi-monitor .tip { position: absolute; pointer-events: none; display: none; z-index: 5;
    background: var(--surface); color: var(--ink); border: 1px solid var(--grid);
    border-radius: 4px; padding: 6px 9px; font-size: 0.8em; white-space: nowrap;
    box-shadow: 0 2px 8px rgba(0,0,0,.15); }
  .fi-monitor table { border-collapse: collapse; font-size: 0.85em; margin-top: 8px; }
  .fi-monitor th, .fi-monitor td { border-bottom: 1px solid var(--grid); padding: 3px 12px;
    text-align: right; }
  .fi-monitor th:first-child, .fi-monitor td:first-child { text-align: left; }
  .fi-monitor #fi-status { color: var(--muted); }
</style>

<div class="fi-monitor">
  <div id="fi-status">Loading the latest values...</div>
  <div class="tiles" id="fi-tiles" hidden>
    <div class="tile"><div class="label">Investor Fears Index</div>
      <div class="value" id="tile-fi"></div><div class="note" id="tile-date"></div></div>
    <div class="tile"><div class="label">22-day average</div>
      <div class="value" id="tile-ma"></div><div class="note">of the daily index</div></div>
    <div class="tile"><div class="label">Left-tail premium</div>
      <div class="value" id="tile-left"></div><div class="note">physical less risk-neutral</div></div>
    <div class="tile"><div class="label">Right-tail premium</div>
      <div class="value" id="tile-right"></div><div class="note">physical less risk-neutral</div></div>
  </div>

  <figure id="fig-fi" hidden>
    <h3>Investor Fears Index</h3>
    <div class="legend">
      <span><i style="border-color: var(--blue-soft)"></i>daily</span>
      <span><i style="border-color: var(--blue)"></i>22-day average</span>
    </div>
    <svg role="img" aria-label="Daily Investor Fears Index and its 22-day average"></svg>
    <div class="tip"></div>
    <figcaption>Difference of the left-tail and right-tail variance risk premia, one
      value for each trading day with enough option quotes.</figcaption>
  </figure>

  <figure id="fig-tails" hidden>
    <h3>The two tail premia</h3>
    <div class="legend">
      <span><i style="border-color: var(--blue)"></i>left tail (crashes)</span>
      <span><i style="border-color: var(--orange); border-top-style: dashed"></i>right tail (rallies)</span>
    </div>
    <svg role="img" aria-label="Left-tail and right-tail variance risk premia by day"></svg>
    <div class="tip"></div>
    <figcaption>Each premium is the physical less the risk-neutral expectation of
      jump variation in that tail; the index is the left one minus the right one.</figcaption>
  </figure>

  <details id="fi-table" hidden>
    <summary>Table of the latest values</summary>
    <table><thead><tr><th>Date</th><th>Index</th><th>22-day average</th>
      <th>Left tail</th><th>Right tail</th></tr></thead><tbody></tbody></table>
  </details>
</div>

<script>
(function () {
  // The nightly job (.github/workflows/update_monitor.yml) commits the derived
  // values to this branch; no option quotes or prices are published.
  var CSV_URL = "https://raw.githubusercontent.com/lsanborn0/p07_bollerslev_todorov_2011/monitor_history/monitor_history.csv";
  var root = document.querySelector(".fi-monitor");
  var status = root.querySelector("#fi-status");

  function parse(text) {
    var lines = text.trim().split(/\r?\n/);
    var head = lines[0].split(",");
    return lines.slice(1).map(function (line) {
      var cells = line.split(","), row = {};
      head.forEach(function (name, i) { row[name] = cells[i]; });
      var d = row.date.split("-");
      return {
        date: new Date(Date.UTC(+d[0], +d[1] - 1, +d[2])),
        label: row.date,
        fi: parseFloat(row.fi),
        ma: row.fi_ma22 === "" ? NaN : parseFloat(row.fi_ma22),
        left: parseFloat(row.vrp_p_left) - parseFloat(row.vrp_q_left),
        right: parseFloat(row.vrp_p_right) - parseFloat(row.vrp_q_right)
      };
    }).filter(function (r) { return isFinite(r.fi); });
  }

  function fmt(x) { return isFinite(x) ? x.toFixed(4) : "n/a"; }

  var W = 720, H = 280, M = { l: 56, r: 16, t: 10, b: 28 };
  var NS = "http://www.w3.org/2000/svg";
  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function niceTicks(lo, hi, n) {
    var span = hi - lo, step = Math.pow(10, Math.floor(Math.log10(span / n)));
    [1, 2, 5, 10].some(function (m) { if (span / (step * m) <= n) { step *= m; return true; } });
    var out = [];
    for (var v = Math.ceil(lo / step) * step; v <= hi + 1e-12; v += step) out.push(v);
    return out;
  }

  function lineChart(fig, rows, series) {
    var svg = fig.querySelector("svg"), tip = fig.querySelector(".tip");
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.innerHTML = "";
    var t0 = rows[0].date.getTime(), t1 = rows[rows.length - 1].date.getTime();
    if (t1 === t0) t1 = t0 + 864e5;
    var vals = [];
    series.forEach(function (s) { rows.forEach(function (r) { if (isFinite(r[s.key])) vals.push(r[s.key]); }); });
    var lo = Math.min.apply(null, vals.concat([0])), hi = Math.max.apply(null, vals.concat([0]));
    var pad = (hi - lo) * 0.06 || 0.01; lo -= pad; hi += pad;
    function x(t) { return M.l + (t - t0) / (t1 - t0) * (W - M.l - M.r); }
    function y(v) { return H - M.b - (v - lo) / (hi - lo) * (H - M.t - M.b); }

    niceTicks(lo, hi, 5).forEach(function (v) {
      el("line", { x1: M.l, x2: W - M.r, y1: y(v), y2: y(v), "class": "tick",
        "stroke-width": v === 0 ? 1.5 : 1 }, svg);
      el("text", { x: M.l - 6, y: y(v) + 4, "text-anchor": "end" }, svg).textContent = v.toFixed(3);
    });
    var months = [], d = new Date(t0);
    d = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 1));
    var every = Math.ceil(((t1 - t0) / 2.6e9) / 6) || 1, k = 0;
    for (; d.getTime() <= t1; d = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, 1)), k++) {
      if (k % every) continue;
      el("text", { x: x(d.getTime()), y: H - 8, "text-anchor": "middle" }, svg).textContent =
        d.toISOString().slice(0, 7);
    }
    series.forEach(function (s) {
      var path = "", pen = false;
      rows.forEach(function (r) {
        if (!isFinite(r[s.key])) { pen = false; return; }
        path += (pen ? "L" : "M") + x(r.date.getTime()).toFixed(1) + " " + y(r[s.key]).toFixed(1);
        pen = true;
      });
      el("path", { d: path, fill: "none", stroke: s.color, "stroke-width": s.width,
        "stroke-linejoin": "round", "stroke-dasharray": s.dash || "" }, svg);
    });
    var cross = el("line", { y1: M.t, y2: H - M.b, stroke: "var(--muted)", "stroke-width": 1,
      visibility: "hidden" }, svg);
    var dots = series.map(function (s) {
      return el("circle", { r: 4, fill: s.color, stroke: "var(--surface)", "stroke-width": 2,
        visibility: "hidden" }, svg);
    });
    var hit = el("rect", { x: M.l, y: M.t, width: W - M.l - M.r, height: H - M.t - M.b,
      fill: "transparent" }, svg);
    hit.addEventListener("mousemove", function (ev) {
      var box = svg.getBoundingClientRect(), scale = W / box.width;
      var t = t0 + ((ev.clientX - box.left) * scale - M.l) / (W - M.l - M.r) * (t1 - t0);
      var best = 0;
      rows.forEach(function (r, i) {
        if (Math.abs(r.date.getTime() - t) < Math.abs(rows[best].date.getTime() - t)) best = i;
      });
      var r = rows[best], px = x(r.date.getTime());
      cross.setAttribute("x1", px); cross.setAttribute("x2", px);
      cross.setAttribute("visibility", "visible");
      var text = r.label;
      series.forEach(function (s, i) {
        var on = isFinite(r[s.key]);
        dots[i].setAttribute("visibility", on ? "visible" : "hidden");
        if (on) { dots[i].setAttribute("cx", px); dots[i].setAttribute("cy", y(r[s.key])); }
        text += "<br>" + s.name + ": " + fmt(r[s.key]);
      });
      tip.innerHTML = text;
      tip.style.display = "block";
      var figBox = fig.getBoundingClientRect();
      var left = ev.clientX - figBox.left + 14;
      if (left + tip.offsetWidth > figBox.width) left = ev.clientX - figBox.left - tip.offsetWidth - 14;
      tip.style.left = left + "px";
      tip.style.top = (ev.clientY - figBox.top - 10) + "px";
    });
    hit.addEventListener("mouseleave", function () {
      cross.setAttribute("visibility", "hidden");
      dots.forEach(function (c) { c.setAttribute("visibility", "hidden"); });
      tip.style.display = "none";
    });
  }

  function show(rows) {
    var last = rows[rows.length - 1];
    root.querySelector("#tile-fi").textContent = fmt(last.fi);
    root.querySelector("#tile-date").textContent = "on " + last.label;
    root.querySelector("#tile-ma").textContent = fmt(last.ma);
    root.querySelector("#tile-left").textContent = fmt(last.left);
    root.querySelector("#tile-right").textContent = fmt(last.right);
    root.querySelector("#fi-tiles").hidden = false;
    var figFi = root.querySelector("#fig-fi"), figTails = root.querySelector("#fig-tails");
    figFi.hidden = false; figTails.hidden = false;
    lineChart(figFi, rows, [
      { key: "fi", name: "daily", color: "var(--blue-soft)", width: 1.2 },
      { key: "ma", name: "22-day average", color: "var(--blue)", width: 2.2 }
    ]);
    lineChart(figTails, rows, [
      { key: "left", name: "left tail", color: "var(--blue)", width: 1.8 },
      { key: "right", name: "right tail", color: "var(--orange)", width: 1.8, dash: "5 3" }
    ]);
    var body = root.querySelector("#fi-table tbody");
    rows.slice(-15).reverse().forEach(function (r) {
      var tr = document.createElement("tr");
      [r.label, fmt(r.fi), fmt(r.ma), fmt(r.left), fmt(r.right)].forEach(function (c) {
        var td = document.createElement("td"); td.textContent = c; tr.appendChild(td);
      });
      body.appendChild(tr);
    });
    root.querySelector("#fi-table").hidden = false;
    status.textContent = rows.length + " trading days, " + rows[0].label + " to " + last.label + ".";
  }

  fetch(CSV_URL).then(function (res) {
    if (!res.ok) throw new Error("HTTP " + res.status);
    return res.text();
  }).then(function (text) {
    var rows = parse(text);
    if (!rows.length) throw new Error("the history is empty");
    show(rows);
  }).catch(function (err) {
    status.textContent = "The monitor's data could not be loaded (" + err.message + ").";
  });
})();
</script>
```
