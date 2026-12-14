// Shared sample data and SVG builders for the design mockups. Colours come from CSS variables (--cosc, --stat,
// --math, --phys) so each style themes the same charts. Numbers are illustrative, shaped like the model's output.
const LETTERS = ["F", "D", "C-", "C", "C+", "B-", "B", "B+", "A-", "A", "A+"];
const TARGET = 6; // index of B (72%)
const COURSES = [
  { id: "cosc", code: "COSC 121", hours: 1, days: 5, mu: 7.1, p: [0.586, 0.621, 0.635, 0.644, 0.647, 0.648] },
  { id: "stat", code: "STAT 230", hours: 1, days: 5, mu: 6.2, p: [0.486, 0.516, 0.528, 0.536, 0.539, 0.54] },
  { id: "math", code: "MATH 100", hours: 2, days: 7, mu: 5.5, p: [0.383, 0.421, 0.448, 0.465, 0.475, 0.482] },
  { id: "phys", code: "PHYS 111", hours: 0, days: 9, mu: 2.8, p: null },
];
const dist = (mu, sd = 1.45) => {
  const v = LETTERS.map((_, i) => Math.exp(-((i - mu) ** 2) / (2 * sd * sd)));
  const s = v.reduce((a, b) => a + b);
  return v.map((x) => x / s);
};
const above = (c) => Math.round(dist(c.mu).slice(TARGET).reduce((a, b) => a + b) * 100);
const smooth = (pts) => {
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
    d += `C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)},${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)},${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d;
};

/** Ridgeline: one smooth grade distribution per course, stacked, with the 0 h curve as a ghost and the target line. */
function ridge({ w, h, pad = [40, 150, 24, 8], amp = 1.45 }) {
  const [t, r, b, l] = pad, iw = w - l - r, row = (h - t - b) / COURSES.length, x = (i) => l + (i / 10) * iw;
  const max = 0.3;
  let s = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><defs>`;
  for (const c of COURSES) s += `<linearGradient id="g-${c.id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--${c.id})" stop-opacity=".55"/><stop offset="1" stop-color="var(--${c.id})" stop-opacity="0"/></linearGradient>`;
  s += `</defs>`;
  const tx = x(TARGET - 0.5);
  s += `<line class="target" x1="${tx}" x2="${tx}" y1="${t - 30}" y2="${h - b}"/><text class="lbl" x="${tx + 6}" y="${t - 22}">target B, 72%</text>`;
  COURSES.forEach((c, k) => {
    const base = t + (k + 1) * row, y = (v) => base - Math.min(row * amp, (v / max) * row * amp);
    const pts = dist(c.mu).map((v, i) => [x(i), y(v)]), ghost = dist(c.mu - 0.5).map((v, i) => [x(i), y(v)]);
    const line = smooth(pts);
    s += `<path class="ghost" d="${smooth(ghost)}"/><path d="${line}L${x(10)},${base}L${x(0)},${base}Z" fill="url(#g-${c.id})"/><path class="ridge" d="${line}" stroke="var(--${c.id})"/>`;
    s += `<line class="axis" x1="${l}" x2="${l + iw}" y1="${base}" y2="${base}"/>`;
    s += `<text class="name" x="${l + iw + 18}" y="${base - 18}">${c.code}</text><text class="lbl" x="${l + iw + 18}" y="${base - 3}">${above(c)} in 100 at B or above</text>`;
  });
  LETTERS.forEach((L, i) => (s += `<text class="tick" x="${x(i)}" y="${h - 8}" text-anchor="middle">${L}</text>`));
  return s + `</svg>`;
}

/** Small multiple: one course's grade distribution as bars; bars at or above the target are solid. */
function bars(c, { w, h }) {
  const d = dist(c.mu), bw = (w - 10 * 3) / 11, max = 0.3, ih = h - 18;
  let s = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">`;
  d.forEach((v, i) => {
    const bh = Math.max(2, (v / max) * ih), X = i * (bw + 3);
    s += `<path d="M${X},${ih}V${ih - bh + 3}a3,3 0 0 1 3,-3h${bw - 6}a3,3 0 0 1 3,3V${ih}Z" fill="var(--${c.id})" opacity="${i >= TARGET ? 1 : 0.28}"/>`;
    if (i % 2 === 0 || i === 10) s += `<text class="tick" x="${X + bw / 2}" y="${h - 3}" text-anchor="middle">${LETTERS[i]}</text>`;
  });
  const tx = TARGET * (bw + 3) - 1.5;
  return s + `<line class="target" x1="${tx}" x2="${tx}" y1="0" y2="${ih}"/></svg>`;
}

/** Icon array: 100 students like you, one dot each, stacked by letter grade. */
function dots(c, { w, h, r = 3.2 }) {
  const d = dist(c.mu), col = w / 11, step = r * 2 + 2.4, base = h - 18;
  let left = 100, s = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">`;
  d.forEach((v, i) => {
    const n = i === 10 ? Math.max(0, left) : Math.min(left, Math.round(v * 100));
    left -= n;
    for (let k = 0; k < n; k++) {
      const cx = i * col + col / 2 + ((k % 2) - 0.5) * step, cy = base - r - Math.floor(k / 2) * step;
      s += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}" fill="var(--${c.id})" opacity="${i >= TARGET ? 1 : 0.3}"/>`;
    }
    s += `<text class="tick" x="${i * col + col / 2}" y="${h - 3}" text-anchor="middle">${LETTERS[i]}</text>`;
  });
  return s + `</svg>`;
}

/** The course map: today at the centre, courses around it, each with its modules and its exam (linked to the modules it covers). */
function courseMap({ w, h, glow = false, spread = 1 }) {
  const cx = w / 2, cy = h / 2, ang = [-150, -30, 30, 150], RX = w * 0.31, RY = h * 0.3;
  const states = { cosc: "hhphhpl", stat: "hlphplp", math: "hhlphpl", phys: "llplplp" }, rad = (a) => (a * Math.PI) / 180;
  const nodes = [{ id: "you", x: cx, y: cy, r: 9, kind: "you" }], edges = [];
  COURSES.forEach((c, k) => {
    const a = rad(ang[k]), x = cx + Math.cos(a) * RX, y = cy + Math.sin(a) * RY;
    nodes.push({ id: c.id, x, y, r: 15, kind: "course", c });
    edges.push({ a: "you", b: c.id, c: c.id, kind: "trunk" });
    const ex = { id: c.id + "-exam", x: x + Math.cos(a) * 92 * spread, y: y + Math.sin(a) * 60 * spread, r: 8, kind: "exam", c };
    nodes.push(ex);
    edges.push({ a: c.id, b: ex.id, c: c.id, kind: "trunk" });
    for (let m = 0; m < 7; m++) {
      const t = rad(ang[k] + (m - 3) * 34 + (m % 2 ? 6 : -4)), R = (m % 2 ? 62 : 84) * spread;
      const n = { id: `${c.id}-m${m}`, x: x + Math.cos(t) * R * 1.25, y: y + Math.sin(t) * R * 0.95, r: 4 + ((m * 7 + k * 3) % 4), kind: "module", c, state: states[c.id][m], m };
      nodes.push(n);
      edges.push({ a: c.id, b: n.id, c: c.id, kind: "leaf" });
      if (m >= 2 && m <= 5) edges.push({ a: ex.id, b: n.id, c: c.id, kind: "covers" });
    }
  });
  const at = Object.fromEntries(nodes.map((n) => [n.id, n]));
  let s = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">`;
  if (glow) s += `<defs><filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="9"/></filter></defs>`;
  for (const e of edges) {
    const A = at[e.a], B = at[e.b];
    s += `<line class="edge ${e.kind}" x1="${A.x.toFixed(1)}" y1="${A.y.toFixed(1)}" x2="${B.x.toFixed(1)}" y2="${B.y.toFixed(1)}" stroke="var(--${e.c})"/>`;
  }
  for (const n of nodes) {
    const col = n.c ? `var(--${n.c.id})` : "var(--you)";
    if (glow && n.kind !== "module") s += `<circle cx="${n.x}" cy="${n.y}" r="${n.r * 1.5}" fill="${col}" opacity=".7" filter="url(#glow)"/>`;
    if (n.kind === "module") {
      const cls = n.state === "h" ? "high" : n.state === "l" ? "low" : "pred";
      s += `<circle class="node module ${cls}" cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${n.r}" style="--col:${col}"/>`;
    } else if (n.kind === "exam") {
      s += `<rect class="node exam" x="${n.x - n.r}" y="${n.y - n.r}" width="${n.r * 2}" height="${n.r * 2}" rx="3" transform="rotate(45 ${n.x} ${n.y})" style="--col:${col}"/>`;
      s += `<text class="lbl" x="${n.x}" y="${n.y + (n.y > cy ? 30 : -22)}" text-anchor="middle">final in ${n.c.days} d</text>`;
    } else if (n.kind === "course") {
      s += `<circle class="node course" cx="${n.x}" cy="${n.y}" r="${n.r}" style="--col:${col}"/>`;
      s += `<text class="name" x="${n.x}" y="${n.y + (n.y > cy ? -24 : 36)}" text-anchor="middle">${n.c.code}</text>`;
    } else {
      s += `<circle class="node you" cx="${n.x}" cy="${n.y}" r="${n.r}"/><text class="name" x="${n.x}" y="${n.y + 28}" text-anchor="middle">Today</text>`;
    }
  }
  return s + `</svg>`;
}

/** The trade-off: expected average against expected stress tomorrow as today's total hours go from 0 to 8, with the three priorities marked. */
function frontier({ w, h, pad = [16, 16, 30, 40] }) {
  const [t, r, b, l] = pad, iw = w - l - r, ih = h - t - b;
  const pts = Array.from({ length: 9 }, (_, k) => ({ k, s: 0.44 + 0.0125 * k + 0.0009 * k * k, g: 71.4 + 4.9 * (1 - Math.exp(-k / 2.4)) }));
  const x = (s) => l + ((s - 0.43) / 0.18) * iw, y = (g) => t + (1 - (g - 71) / 5.6) * ih;
  let s = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">`;
  for (const g of [72, 74, 76]) s += `<line class="grid" x1="${l}" x2="${w - r}" y1="${y(g)}" y2="${y(g)}"/><text class="tick" x="${l - 8}" y="${y(g) + 4}" text-anchor="end">${g}%</text>`;
  s += `<path class="curve" d="${smooth(pts.map((p) => [x(p.s), y(p.g)]))}"/>`;
  const marks = { 2: "Wellbeing first", 4: "Balanced", 6: "Grades first" };
  for (const p of pts) {
    const on = marks[p.k];
    s += `<circle class="pt ${on ? "on" : ""} ${p.k === 4 ? "now" : ""}" cx="${x(p.s)}" cy="${y(p.g)}" r="${on ? 5.5 : 3}"/>`;
    if (on) s += p.k === 2 ? `<text class="lbl" x="${x(p.s) + 10}" y="${y(p.g) + 15}">${on}, 2 h</text>` : p.k === 4 ? `<text class="name" x="${x(p.s) - 4}" y="${y(p.g) - 13}" text-anchor="end">${on}, 4 h</text>` : `<text class="lbl" x="${x(p.s) + 4}" y="${y(p.g) + 20}" text-anchor="middle">${on}, 6 h</text>`;
  }
  s += `<text class="tick" x="${l}" y="${h - 6}">calmer</text><text class="tick" x="${w - r}" y="${h - 6}" text-anchor="end">more expected stress tomorrow</text>`;
  return s + `</svg>`;
}

const LADDER = [
  { n: "1st hour", c: "math", gain: 3.8 }, { n: "2nd hour", c: "cosc", gain: 3.5 }, { n: "3rd hour", c: "stat", gain: 3.0 },
  { n: "4th hour", c: "math", gain: 2.7 }, { n: "5th hour", c: "stat", gain: 1.2, skipped: true },
];
/** Where each hour of today goes, in the order the plan fills it, and what it adds per 100 students like you. */
function ladder() {
  return LADDER.map((s) => {
    const c = COURSES.find((x) => x.id === s.c);
    return `<div class="rung ${s.skipped ? "skipped" : ""}"><span class="rung-n">${s.n}</span><span class="rung-c"><i style="background:var(--${s.c})"></i>${c.code}</span><span class="rung-bar"><i style="width:${(s.gain / 4) * 100}%;background:var(--${s.c})"></i></span><span class="rung-g">+${s.gain.toFixed(1)}</span></div>`;
  }).join("");
}

/** Study rhythm: four weeks of days per course, shaded by time logged that day (the timer's spacing count). */
function rhythm() {
  const seed = { cosc: 3, stat: 7, math: 11, phys: 5 }, level = { cosc: "high", stat: "med", math: "low", phys: "low" };
  return COURSES.map((c) => {
    let cells = "";
    for (let d = 0; d < 28; d++) {
      const v = ((d * seed[c.id] + (d % 7) * 5 + seed[c.id]) % 9) / 8, on = c.id === "math" ? v > 0.75 : c.id === "phys" ? v > 0.85 : v > 0.42;
      cells += `<i style="${on ? `background:var(--${c.id});opacity:${(0.45 + v * 0.55).toFixed(2)}` : ""}"></i>`;
    }
    return `<div class="rhythm-row"><span class="rhythm-c">${c.code}</span><span class="rhythm-cells">${cells}</span><span class="rhythm-l">${level[c.id]}</span></div>`;
  }).join("");
}

/** Six dots for the six actions of one course, raised by chance, the planned one filled. */
function spark(c, { w = 84, h = 26 } = {}) {
  if (!c.p) return `<svg width="${w}" height="${h}"></svg>`;
  const lo = Math.min(...c.p) - 0.02, hi = Math.max(...c.p) + 0.02, x = (i) => 5 + (i / 5) * (w - 10), y = (v) => h - 5 - ((v - lo) / (hi - lo)) * (h - 10);
  let s = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><path class="spark-line" d="${smooth(c.p.map((v, i) => [x(i), y(v)]))}" stroke="var(--${c.id})"/>`;
  c.p.forEach((v, i) => (s += `<circle cx="${x(i)}" cy="${y(v)}" r="${i === c.hours ? 4 : 2}" fill="${i === c.hours ? `var(--${c.id})` : "var(--dot)"}"/>`));
  return s + `</svg>`;
}
const pct = (c) => (c.p ? Math.round(c.p[c.hours] * 100) : null);
