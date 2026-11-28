// Interactive charts for /quakes/. Plain SVG, no chart library.
// All numbers come from /quakes/data/analysis.json (scripts/quakes/analyze.py).

const NS = 'http://www.w3.org/2000/svg';
const DAY = 864e5;
import { STATUS, statusIcon, regionDirection } from './quakes-status.js';


const svgEl = (tag, attrs = {}, parent, text) => {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text != null) n.textContent = text;
  parent?.appendChild(n);
  return n;
};
const h = (tag, cls, parent, text) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  parent?.appendChild(n);
  return n;
};

const date = (d) => new Date(d * DAY);
const fmtDate = (d) => date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric', timeZone: 'UTC' });
const fmtMonth = (d) => date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'short', timeZone: 'UTC' });
const fmtNum = (v, digits = 0) => v.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits });
const mag = (m) => `M${m.toFixed(1)}`;
const lin = (d0, d1, r0, r1) => (v) => r0 + ((v - d0) / (d1 - d0)) * (r1 - r0);

function niceTicks(max, count = 4) {
  const raw = max / count;
  const pow = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].find((s) => s * pow >= raw) * pow;
  const out = [];
  for (let v = 0; v <= max + 1e-9; v += step) out.push(Math.round(v * 1e6) / 1e6);
  return out;
}

function timeTicks(t0, t1) {
  const years = (t1 - t0) / 365.25;
  const out = [];
  if (years <= 2.5) {
    const d = date(t0);
    let y = d.getUTCFullYear(), m = d.getUTCMonth() + 1;
    const step = years <= 1.2 ? 2 : 3;
    for (;; m++) {
      if (m > 11) { m = 0; y++; }
      const t = Date.UTC(y, m, 1) / DAY;
      if (t > t1) break;
      if (m % step === 0) out.push({ t, label: m === 0 ? String(y) : date(t).toLocaleDateString('en-US', { month: 'short', timeZone: 'UTC' }) });
    }
    return out;
  }
  const step = years > 30 ? 10 : years > 12 ? 5 : 1;
  for (let y = date(t0).getUTCFullYear() + 1; ; y++) {
    const t = Date.UTC(y, 0, 1) / DAY;
    if (t > t1) break;
    if (y % step === 0) out.push({ t, label: String(y) });
  }
  return out;
}

// ---------------------------------------------------------------- chart frame

function figure(parent, title, sub, legend) {
  const fig = h('figure', 'viz keyline', parent);
  const cap = h('figcaption', 'viz-head', fig);
  h('span', 'viz-title', cap, title);
  if (sub) h('span', 'viz-sub', cap, sub);
  if (legend?.length) {
    const ul = h('ul', 'viz-legend', cap);
    for (const item of legend) {
      const li = h('li', '', ul);
      h('i', `qk-key ${item.cls}`, li);
      li.appendChild(document.createTextNode(item.label));
    }
  }
  const plot = h('div', 'qk-plot', fig);
  const tip = h('div', 'qk-tip', plot);
  tip.hidden = true;
  return { fig, plot, tip };
}

function frame(plot, height, margin) {
  const W = Math.max(280, plot.clientWidth);
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${height}`, width: W, height, role: 'img' }, plot);
  return { svg, W, H: height, x0: margin.l, x1: W - margin.r, y0: height - margin.b, y1: margin.t };
}

function showTip(tip, plot, px, py, rows) {
  tip.replaceChildren();
  rows.forEach(([text, cls]) => h('div', cls || '', tip, text));
  tip.hidden = false;
  const w = tip.offsetWidth, W = plot.clientWidth;
  tip.style.left = `${Math.min(Math.max(4, px + 12), W - w - 4)}px`;
  tip.style.top = `${Math.max(0, py - tip.offsetHeight - 10)}px`;
}

function xAxis(f, sx, t0, t1) {
  svgEl('line', { x1: f.x0, x2: f.x1, y1: f.y0, y2: f.y0, class: 'qk-base' }, f.svg);
  for (const tk of timeTicks(t0, t1)) {
    const x = sx(tk.t);
    svgEl('line', { x1: x, x2: x, y1: f.y0, y2: f.y0 + 4, class: 'qk-base' }, f.svg);
    svgEl('text', { x, y: f.y0 + 16, class: 'qk-tick', 'text-anchor': 'middle' }, f.svg, tk.label);
  }
}

function yGrid(f, sy, ticks, fmt) {
  for (const v of ticks) {
    const y = sy(v);
    svgEl('line', { x1: f.x0, x2: f.x1, y1: y, y2: y, class: 'qk-grid' }, f.svg);
    svgEl('text', { x: f.x0 - 6, y: y + 4, class: 'qk-tick', 'text-anchor': 'end' }, f.svg, fmt(v));
  }
}

const M = { l: 40, r: 14, t: 14, b: 26 };

// ---------------------------------------------------------------- timeline

function timeline(parent, r, st, now) {
  const t1 = now, t0 = Math.max(now - st.years * 365.25, r.first_bin);
  // Older years only carry the larger quakes, so longer views use that floor throughout.
  const floor = t0 < r.points_recent_from - 1 ? Math.max(st.th, r.points_older_min) : st.th;
  const { plot, tip } = figure(parent, 'Every earthquake, by size',
    `Magnitude ${floor}+ within 100 km of ${r.centre}. Each dot is one earthquake.${floor > st.th ? ` Views of 5 years or less go down to M${st.th}.` : ''}`,
    [{ cls: 'dot bg', label: 'Background' },
      ...(st.bgOnly ? [] : [{ cls: 'dot seq', label: 'Aftershock or swarm member' }])]);
  const f = frame(plot, 300, M);
  const pts = r.points.filter((p) => p[0] >= t0 && p[1] >= floor && (!st.bgOnly || p[2]));
  const top = Math.max(r.largest.mag, 5) + 0.6;
  const sx = lin(t0, t1, f.x0, f.x1), sy = lin(floor - 0.15, top, f.y0, f.y1);
  const ticks = [];
  for (let m = Math.ceil(floor); m <= top; m++) ticks.push(m);
  yGrid(f, sy, ticks, (v) => `M${v}`);
  xAxis(f, sx, t0, t1);
  const rad = (m) => 1.4 + Math.max(0, m - 2) * 1.5;
  const g = svgEl('g', {}, f.svg);
  for (const p of pts.slice().sort((a, b) => a[1] - b[1])) {
    svgEl('circle', { cx: sx(p[0]).toFixed(1), cy: sy(p[1]).toFixed(1), r: rad(p[1]).toFixed(1), class: p[2] ? 'qk-dot bg' : 'qk-dot seq' }, g);
  }
  // Labels: every M6+, the notable recent sequences, largest first; skip any that would collide.
  const named = [...r.m6, ...r.notable, r.largest].filter((s) => s.t >= t0 && s.mag >= floor);
  const seen = new Set(), boxes = [];
  for (const s of named.sort((a, b) => b.mag - a.mag)) {
    if (seen.has(s.id)) continue;
    seen.add(s.id);
    const text = `${mag(s.mag)} ${s.name}`;
    const w = text.length * 6.1, x = sx(s.t), y = sy(s.mag) - rad(s.mag) - 5;
    const anchor = x + w / 2 > f.x1 ? 'end' : x - w / 2 < f.x0 ? 'start' : 'middle';
    const left = anchor === 'end' ? x - w : anchor === 'start' ? x : x - w / 2;
    const box = [left - 3, y - 12, left + w + 3, y + 3];
    if (boxes.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1])) continue;
    boxes.push(box);
    svgEl('text', { x: anchor === 'middle' ? x : anchor === 'end' ? x + 4 : x - 4, y, class: 'qk-label', 'text-anchor': anchor }, f.svg, text);
  }
  const ring = svgEl('circle', { r: 0, class: 'qk-ring', visibility: 'hidden' }, f.svg);
  const hit = svgEl('rect', { x: f.x0, y: f.y1, width: f.x1 - f.x0, height: f.y0 - f.y1, fill: 'transparent' }, f.svg);
  const move = (e) => {
    const b = f.svg.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top;
    let best = null, bd = 28 * 28;
    for (const p of pts) {
      const dx = sx(p[0]) - mx, dy = sy(p[1]) - my, d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = p; }
    }
    if (!best) { tip.hidden = true; ring.setAttribute('visibility', 'hidden'); return; }
    const cx = sx(best[0]), cy = sy(best[1]);
    ring.setAttribute('cx', cx); ring.setAttribute('cy', cy); ring.setAttribute('r', rad(best[1]) + 3);
    ring.setAttribute('visibility', 'visible');
    showTip(tip, plot, cx, cy, [[`M${best[1].toFixed(1)}`, 'v'], [fmtDate(best[0])], ...(best[3] ? [[best[3]]] : []),
      [best[2] ? 'Background' : 'Part of a sequence', 'dim']]);
  };
  hit.addEventListener('pointermove', move);
  hit.addEventListener('pointerdown', move);
  hit.addEventListener('pointerleave', () => { tip.hidden = true; ring.setAttribute('visibility', 'hidden'); });
}

// ---------------------------------------------------------------- rolling 12-month count

function rolling(parent, r, st, now) {
  const key = String(st.th), m = r.monthly[key], band = r.bands[key]['12'];
  const t1 = now, t0 = Math.max(now - st.years * 365.25, r.first_bin);
  const n = m.background.length;
  const roll = (a) => a.map((_, i) => (i < 11 ? null : a.slice(i - 11, i + 1).reduce((x, y) => x + y, 0)));
  const bgRoll = roll(m.background), allRoll = roll(m.all);
  const tOf = (i) => r.first_bin + (i + 1) * r.bin_days;       // right edge of bin i
  const idx = [];
  for (let i = 11; i < n; i++) if (tOf(i) >= t0) idx.push(i);
  const bandFrom = Math.max(t0, tOf(r.first_band_bin + 11));
  const statusAt = (i) => (i < r.first_band_bin + 11 ? 'noise'
    : bgRoll[i] < band.lo997 || bgRoll[i] > band.hi997 ? 'signal'
      : bgRoll[i] < band.lo95 || bgRoll[i] > band.hi95 ? 'unusual' : 'noise');
  const { plot, tip } = figure(parent, `Background rate against its usual range`,
    `Magnitude ${st.th}+ earthquakes in the 12 months up to each point (square-root scale).`,
    [{ cls: 'line bg', label: 'Background' },
      ...(st.bgOnly ? [] : [{ cls: 'line all', label: 'All, with aftershocks and swarms' }]),
      { cls: 'band b95', label: 'Usual range: 95% of years' },
      { cls: 'band b997', label: '99.7% of years' },
      { cls: 'mark unusual', label: 'Outside the usual range' }]);
  const f = frame(plot, 240, M);
  const shown = idx.flatMap((i) => (st.bgOnly ? [bgRoll[i]] : [bgRoll[i], allRoll[i]]));
  const max = Math.max(band.hi997 * 1.15, ...shown, 4);
  const sx = lin(t0, t1, f.x0, f.x1);
  const sy = (v) => f.y0 + (Math.sqrt(Math.max(0, v)) / Math.sqrt(max)) * (f.y1 - f.y0);
  const cand = max > 1500 ? [0, 50, 200, 500, 1000, 2000, 3000] : max > 400 ? [0, 25, 100, 200, 400, 800, 1200] : max > 90 ? [0, 10, 25, 50, 100, 200, 300, 400] : max > 20 ? [0, 5, 10, 20, 40, 60, 80] : [0, 1, 2, 4, 8, 12, 16, 20];
  const bx = sx(bandFrom);
  svgEl('rect', { x: bx, width: f.x1 - bx, y: sy(band.hi997), height: sy(band.lo997) - sy(band.hi997), class: 'qk-b997' }, f.svg);
  svgEl('rect', { x: bx, width: f.x1 - bx, y: sy(band.hi95), height: sy(band.lo95) - sy(band.hi95), class: 'qk-b95' }, f.svg);
  yGrid(f, sy, cand.filter((v) => v <= max), (v) => fmtNum(v));
  svgEl('line', { x1: bx, x2: f.x1, y1: sy(band.mean), y2: sy(band.mean), class: 'qk-mean' }, f.svg);
  xAxis(f, sx, t0, t1);
  const path = (a) => idx.map((i, k) => `${k ? 'L' : 'M'}${sx(tOf(i)).toFixed(1)},${sy(a[i]).toFixed(1)}`).join('');
  if (!st.bgOnly) svgEl('path', { d: path(allRoll), class: 'qk-line all' }, f.svg);
  svgEl('path', { d: path(bgRoll), class: 'qk-line bg' }, f.svg);
  for (const i of idx) {
    const s = statusAt(i);
    if (s !== 'noise') svgEl('circle', { cx: sx(tOf(i)), cy: sy(bgRoll[i]), r: 2.5, class: `qk-mark ${s}` }, f.svg);
  }
  const last = idx[idx.length - 1];
  svgEl('circle', { cx: sx(tOf(last)), cy: sy(bgRoll[last]), r: 4, class: `qk-end ${statusAt(last)}` }, f.svg);
  const cross = svgEl('line', { y1: f.y1, y2: f.y0, class: 'qk-cross', visibility: 'hidden' }, f.svg);
  const hit = svgEl('rect', { x: f.x0, y: f.y1, width: f.x1 - f.x0, height: f.y0 - f.y1, fill: 'transparent' }, f.svg);
  const move = (e) => {
    const b = f.svg.getBoundingClientRect(), mx = e.clientX - b.left;
    let i = idx[0];
    for (const j of idx) if (Math.abs(sx(tOf(j)) - mx) < Math.abs(sx(tOf(i)) - mx)) i = j;
    const x = sx(tOf(i)), s = statusAt(i);
    cross.setAttribute('x1', x); cross.setAttribute('x2', x); cross.setAttribute('visibility', 'visible');
    showTip(tip, plot, x, sy(bgRoll[i]), [[`12 months to ${fmtMonth(tOf(i))}`, 'dim'],
      [`${fmtNum(bgRoll[i])} background`, 'v'],
      ...(st.bgOnly ? [] : [[`${fmtNum(allRoll[i])} in all`]]),
      [`Usual range ${band.lo95} to ${band.hi95}`, 'dim'],
      [i < r.first_band_bin + 11 ? `Before ${r.complete_from}: catalog less complete` : `${statusIcon(s, bgRoll[i] > band.hi95 ? 'high' : 'low')} ${STATUS[s].label}`, `st ${s}`]]);
  };
  hit.addEventListener('pointermove', move);
  hit.addEventListener('pointerdown', move);
  hit.addEventListener('pointerleave', () => { tip.hidden = true; cross.setAttribute('visibility', 'hidden'); });
}

// ---------------------------------------------------------------- largest quake each year

function yearlyMax(parent, r) {
  const gr = r.gr, ys = r.yearly_max.filter((y) => y.mag != null);
  if (!gr || !ys.length) return;
  const { plot, tip } = figure(parent, 'Largest earthquake in each 12 months',
    `Against the range expected from the long-run background rate and size mix, since ${r.complete_from}.`,
    [{ cls: 'dot plain', label: 'Largest that year' },
      { cls: 'band b95', label: 'Expected in 95% of years' },
      { cls: 'band b997', label: '99.7% of years' }]);
  const f = frame(plot, 220, M);
  const t0 = r.yearly_max[0].to - 365.25, t1 = r.yearly_max[r.yearly_max.length - 1].to + 120;
  const lo = Math.floor(Math.min(gr.lo997, ...ys.map((y) => y.mag)) - 0.2);
  const hi = Math.ceil(Math.max(Math.min(gr.hi997, 8), ...ys.map((y) => y.mag)) + 0.2);
  const sx = lin(t0, t1, f.x0, f.x1), sy = lin(lo, hi, f.y0, f.y1);
  const cl = (v) => Math.min(hi, Math.max(lo, v));
  svgEl('rect', { x: f.x0, width: f.x1 - f.x0, y: sy(cl(gr.hi997)), height: sy(cl(gr.lo997)) - sy(cl(gr.hi997)), class: 'qk-b997' }, f.svg);
  svgEl('rect', { x: f.x0, width: f.x1 - f.x0, y: sy(gr.hi95), height: sy(gr.lo95) - sy(gr.hi95), class: 'qk-b95' }, f.svg);
  const ticks = [];
  for (let m = lo; m <= hi; m++) ticks.push(m);
  yGrid(f, sy, ticks, (v) => `M${v}`);
  svgEl('line', { x1: f.x0, x2: f.x1, y1: sy(gr.median), y2: sy(gr.median), class: 'qk-mean' }, f.svg);
  xAxis(f, sx, t0, t1);
  const st = (v) => (v < gr.lo997 || v > gr.hi997 ? 'signal' : v < gr.lo95 || v > gr.hi95 ? 'unusual' : 'noise');
  for (const y of ys) {
    const x = sx(y.to - 182), cy = sy(y.mag), s = st(y.mag);
    const c = svgEl('circle', { cx: x, cy, r: 4.5, class: `qk-ydot ${s}`, tabindex: 0 }, f.svg);
    const big = r.m6.find((q) => Math.abs(q.t - y.t) < 1);
    if (big) svgEl('text', { x, y: cy - 9, class: 'qk-label', 'text-anchor': x > f.x1 - 60 ? 'end' : 'middle' }, f.svg, `${mag(big.mag)} ${big.name}`);
    const show = () => showTip(tip, plot, x, cy, [[mag(y.mag), 'v'], [fmtDate(y.t)], [y.place],
      [`Expected ${mag(gr.lo95)} to ${mag(gr.hi95)}`, 'dim'], [`${statusIcon(s, y.mag > gr.hi95 ? 'high' : 'low')} ${s === 'noise' ? 'Within the expected range' : s === 'unusual' ? 'Outside the 95% range' : 'Outside the 99.7% range'}`, `st ${s}`]]);
    c.addEventListener('pointerenter', show);
    c.addEventListener('focus', show);
    c.addEventListener('pointerleave', () => { tip.hidden = true; });
    c.addEventListener('blur', () => { tip.hidden = true; });
  }
}

// ---------------------------------------------------------------- b-value by period

function bChart(parent, r) {
  const ps = r.b.periods.filter((p) => p.b != null), g = r.gauges.find((x) => x.key === 'b');
  if (ps.length < 3 || !r.b.long) return;
  const { plot, tip } = figure(parent, 'Mix of small and large earthquakes',
    'b-value in each five-year period, with its sampling error. Lower means relatively more large quakes.',
    [{ cls: 'dot plain', label: 'b-value, ± 2 standard errors' }, { cls: 'line mean', label: `Whole period: ${r.b.long.b.toFixed(2)}` }]);
  const f = frame(plot, 180, M);
  const t0 = ps[0].from, t1 = ps[ps.length - 1].to;
  const lo = Math.min(...ps.map((p) => p.b - 2 * p.se), g ? g.lo95 : 9) - 0.05;
  const hi = Math.max(...ps.map((p) => p.b + 2 * p.se), g ? g.hi95 : 0) + 0.05;
  const sx = lin(t0, t1, f.x0, f.x1), sy = lin(lo, hi, f.y0, f.y1);
  const ticks = [];
  for (let v = Math.ceil(lo * 5) / 5; v <= hi; v += 0.2) ticks.push(Math.round(v * 10) / 10);
  yGrid(f, sy, ticks, (v) => v.toFixed(1));
  svgEl('line', { x1: f.x0, x2: f.x1, y1: sy(r.b.long.b), y2: sy(r.b.long.b), class: 'qk-mean' }, f.svg);
  xAxis(f, sx, t0, t1);
  for (const p of ps) {
    const x = sx((p.from + p.to) / 2);
    svgEl('line', { x1: x, x2: x, y1: sy(p.b - 2 * p.se), y2: sy(p.b + 2 * p.se), class: 'qk-whisk' }, f.svg);
    const c = svgEl('circle', { cx: x, cy: sy(p.b), r: 4.5, class: 'qk-ydot noise', tabindex: 0 }, f.svg);
    const show = () => showTip(tip, plot, x, sy(p.b), [[p.b.toFixed(2), 'v'], [`${fmtMonth(p.from)} to ${fmtMonth(p.to)}`],
      [`± ${(2 * p.se).toFixed(2)}, from ${fmtNum(p.n)} quakes`, 'dim']]);
    c.addEventListener('pointerenter', show);
    c.addEventListener('focus', show);
    c.addEventListener('pointerleave', () => { tip.hidden = true; });
    c.addEventListener('blur', () => { tip.hidden = true; });
  }
}

// ---------------------------------------------------------------- gauges

function directionText(g) {
  if (g.status === 'noise') return '';
  if (g.kind === 'interval') return g.direction === 'high' ? 'rising' : 'falling';
  if (g.key === 'b') return g.direction === 'low' ? g.low_means : g.high_means;
  return g.direction === 'high' ? 'above the usual range' : 'below the usual range';
}

function chip(parent, status, extra, dir) {
  const c = h('span', `qk-chip ${status}`, parent);
  h('span', 'ic', c, statusIcon(status, dir));
  c.appendChild(document.createTextNode(STATUS[status].label + (extra ? `: ${extra}` : '')));
  return c;
}

function gaugeBar(parent, g) {
  const W = 220, H = 34, pad = 8;
  const svg = svgEl('svg', { viewBox: `0 0 ${W} ${H}`, class: 'qk-gauge', role: 'img',
    'aria-label': `${fmtNum(g.value, g.digits)}; usual range ${fmtNum(g.lo95, g.digits)} to ${fmtNum(g.hi95, g.digits)}` }, parent);
  const interval = g.kind === 'interval';
  const lo = Math.min(g.lo997, g.value, interval ? 0 : g.lo997), hi = Math.max(g.hi997, g.value, interval ? 0 : g.hi997);
  const span = hi - lo || 1;
  const sx = lin(lo - span * 0.06, hi + span * 0.06, pad, W - pad);
  svgEl('rect', { x: sx(g.lo997), width: Math.max(1, sx(g.hi997) - sx(g.lo997)), y: 6, height: 10, rx: 2, class: 'qk-b997' }, svg);
  svgEl('rect', { x: sx(g.lo95), width: Math.max(1, sx(g.hi95) - sx(g.lo95)), y: 6, height: 10, rx: 2, class: 'qk-b95' }, svg);
  const ref = interval ? 0 : g.expected;
  svgEl('line', { x1: sx(ref), x2: sx(ref), y1: 3, y2: 19, class: interval ? 'qk-zero' : 'qk-mean' }, svg);
  svgEl('circle', { cx: sx(g.value), cy: 11, r: 5, class: `qk-gdot ${g.status}` }, svg);
  const f = (v) => (g.prefix || '') + fmtNum(v, g.digits);
  svgEl('text', { x: sx(g.lo95), y: 31, class: 'qk-tick', 'text-anchor': 'middle' }, svg, f(g.lo95));
  svgEl('text', { x: sx(g.hi95), y: 31, class: 'qk-tick', 'text-anchor': 'middle' }, svg, f(g.hi95));
  if (interval && Math.abs(sx(0) - sx(g.lo95)) > 16 && Math.abs(sx(0) - sx(g.hi95)) > 16) svgEl('text', { x: sx(0), y: 31, class: 'qk-tick', 'text-anchor': 'middle' }, svg, '0');
}

function gauges(parent, r) {
  const wrap = h('div', 'table-scroll', parent);
  const table = h('table', 'qk-gauges', wrap);
  const head = h('tr', '', h('thead', '', table));
  ['Measure', 'Now', 'Usual range', 'Verdict'].forEach((t) => h('th', '', head, t));
  const body = h('tbody', '', table);
  for (const g of r.gauges) {
    const tr = h('tr', '', body);
    const td = h('td', '', tr);
    h('div', 'g-label', td, g.label);
    h('div', 'g-note', td, g.note);
    const sign = g.kind === 'interval' && g.value > 0 ? '+' : '';
    h('td', 'g-value', tr, `${sign}${g.prefix || ''}${fmtNum(g.value, g.digits)}${g.unit === '% per year' ? '% / yr' : ''}`);
    gaugeBar(h('td', 'g-bar', tr), g);
    chip(h('td', '', tr), g.status, directionText(g), g.direction);
  }
}

// ---------------------------------------------------------------- sequences table

function ratio(x) {
  if (x > 0.7) return 'the same';
  const n = 1 / x, p = 10 ** Math.floor(Math.log10(n));
  const v = Math.round(n / p * (n < 100 ? 10 : 1)) / (n < 100 ? 10 : 1) * p;
  return `1/${v >= 1e6 ? `${fmtNum(v / 1e6, v < 1e7 ? 1 : 0)} million` : fmtNum(v, v < 10 ? 1 : 0)}`;
}
function every(y) {
  if (y == null || y > 50) return 'less than once in 50 years';
  if (y < 0.75) return `${fmtNum(1 / y, 1 / y < 3 ? 1 : 0)} times a year`;
  return y < 1.5 ? 'once a year' : `every ${fmtNum(y, y < 10 ? 1 : 0)} years`;
}
const KIND = { mainshock: 'Mainshock, aftershocks', swarm: 'Swarm', single: 'Single quake' };

function sequences(parent, r) {
  const fig = h('figure', 'viz keyline', parent);
  const cap = h('figcaption', 'viz-head', fig);
  h('span', 'viz-title', cap, 'Recent sequences against the big ones');
  h('span', 'viz-sub', cap, `Largest quakes and swarms of the last five years, then ${r.m6.length ? 'every M6+ of the last 50 years' : 'the largest quake of the last 50 years (no M6+ in that time)'}.`);
  const wrap = h('div', 'table-scroll', fig);
  const table = h('table', 'qk-seq', wrap);
  const head = h('tr', '', h('thead', '', table));
  ['When and where', 'Size', 'Sequence', 'Largest aftershock', `Energy vs ${mag(r.largest.mag)} ${r.largest.name}`, 'One this size or larger'].forEach((t) => h('th', '', head, t));
  const body = h('tbody', '', table);
  const section = (title, rows) => {
    if (!rows.length) return;
    const tr = h('tr', 'sec', body);
    const th = h('th', '', tr, title);
    th.colSpan = 6;
    for (const s of rows) {
      const row = h('tr', '', body);
      const where = h('td', '', row);
      h('div', 'g-label', where, fmtDate(s.t));
      h('div', 'g-note', where, s.place);
      h('td', 'num g-label', row, mag(s.mag));
      const seq = h('td', '', row);
      h('div', '', seq, KIND[s.kind]);
      if (s.n > 1) h('div', 'g-note', seq, `${fmtNum(s.n)} quakes M${r.min_mag}+ in ${s.days < 1.5 ? 'a day' : `${fmtNum(s.days)} days`}${s.ongoing ? ' so far' : ''}`);
      h('td', 'num', row, s.largest_after == null ? 'none' : mag(s.largest_after));
      const e = h('td', 'energy', row);
      const bar = h('span', 'e-bar', e);
      bar.style.width = `${Math.max(2, 100 * (s.mag - r.min_mag) / (r.largest.mag - r.min_mag))}%`;
      h('span', 'e-text', e, ratio(s.energy_vs_largest));
      h('td', '', row, every(s.every_years));
    }
  };
  const recentIds = new Set(r.notable.map((s) => s.id));
  section('Last five years', r.notable.slice().reverse());
  section(r.m6.length ? 'M6+ in the last 50 years' : 'Largest in the last 50 years',
    (r.m6.length ? r.m6 : [r.largest]).filter((s) => !recentIds.has(s.id)).slice().reverse());
  h('span', 'viz-source', fig, 'Energy bars are on a logarithmic (magnitude) scale. Aftershock columns count the first 30 days. "One this size or larger" is an average from the long-run background rate and size mix.');
}

// ---------------------------------------------------------------- page

const root = document.getElementById('quakes-app');
if (root) {
  const st = { region: (location.hash || '').slice(1), years: 50, bgOnly: false, th: null };
  let data = null, timer = null;

  const segmented = (parent, label, options, get, set) => {
    const g = h('div', 'qk-seg', parent);
    h('span', 'qk-seg-label', g, label);
    for (const [value, text] of options) {
      const b = h('button', '', g, text);
      b.type = 'button';
      b.setAttribute('aria-pressed', String(get() === value));
      b.addEventListener('click', () => { set(value); render(); });
    }
  };

  function render() {
    const r = data.regions.find((x) => x.id === st.region) || data.regions[0];
    st.region = r.id;
    if (!(String(st.th) in r.monthly)) st.th = r.min_mag;
    root.replaceChildren();
    const controls = h('div', 'qk-controls', root);
    segmented(controls, 'Region', data.regions.map((x) => [x.id, x.name]), () => st.region, (v) => { st.region = v; history.replaceState(null, '', `#${v}`); });
    segmented(controls, 'Period', [[50, '50 years'], [20, '20 years'], [5, '5 years'], [1, '1 year']], () => st.years, (v) => { st.years = v; });
    segmented(controls, 'Quakes', [[false, 'All'], [true, 'Background only']], () => st.bgOnly, (v) => { st.bgOnly = v; });
    segmented(controls, 'Size', Object.keys(r.monthly).map((k) => [Number(k), `M${k}+`]), () => st.th, (v) => { st.th = v; });

    const sum = h('p', 'qk-summary', root);
    chip(sum, r.status, '', regionDirection(r));
    const flagged = r.gauges.filter((g) => g.status !== 'noise');
    sum.appendChild(document.createTextNode(flagged.length
      ? ` ${flagged.length} of ${r.gauges.length} measures outside the usual range: ${flagged.map((g) => `${g.label.toLowerCase()} (${directionText(g)})`).join('; ')}.`
      : ` All ${r.gauges.length} measures are inside their usual range.`));

    h('h2', '', root, `${r.name}: signal or noise`);
    gauges(root, r);
    h('h2', '', root, 'Timeline');
    timeline(root, r, st, data.now);
    rolling(root, r, st, data.now);
    h('h2', '', root, 'Swarms and large quakes');
    sequences(root, r);
    h('h2', '', root, 'Sizes over the long run');
    yearlyMax(root, r);
    bChart(root, r);
    const src = h('p', 'meta', root);
    src.appendChild(document.createTextNode(`${fmtNum(r.events)} earthquakes of M${r.min_mag}+ since ${data.start.slice(0, 4)}; ${Math.round(r.background_share * 100)}% are background. Data: `));
    const a1 = h('a', '', src, 'our copy (CSV)'); a1.href = `/quakes/data/${r.id}.csv`;
    src.appendChild(document.createTextNode(' of the '));
    const a2 = h('a', '', src, 'USGS catalog query'); a2.href = r.source; a2.rel = 'noopener';
    src.appendChild(document.createTextNode('.'));
  }

  fetch('/quakes/data/analysis.json')
    .then((res) => { if (!res.ok) throw new Error(res.status); return res.json(); })
    .then((json) => {
      data = json;
      render();
      let width = root.clientWidth;
      new ResizeObserver(() => {
        if (root.clientWidth === width) return;
        width = root.clientWidth;
        clearTimeout(timer);
        timer = setTimeout(render, 150);
      }).observe(root);
      addEventListener('hashchange', () => { st.region = location.hash.slice(1); render(); });
    })
    .catch(() => { root.textContent = 'The charts could not load. The data files are linked below.'; });
}
