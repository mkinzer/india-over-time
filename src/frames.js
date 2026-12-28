// Pure helpers: which records are on a frame, who held a point, and how dates read. No map code here, so node can test it.
export const FIRST_YEAR = -600, LAST_YEAR = 1947;
const NEAR_KM = 25;   // a point this close outside a state counts as "near its edge"

const on = (f, year) => f.properties.from <= year && year <= f.properties.to;
const drawn = p => !p.aggregate && p.type === 'POLITY';
const under = p => p.control === 'subordinate' || p.control === 'contested' ? 1 : 0;
/** A curated record counts if it has a shape, or if it says a base record is wrong and should go. */
const counts = f => !!f.geometry || f.properties.removed === true;
/** Drawing order: large states first, then states under an overlord and contested land, which sit on top. */
const order = (a, b) => under(a.properties) - under(b.properties) || (b.properties.km2 ?? 0) - (a.properties.km2 ?? 0);

/** Records in force in a year, bottom to top. Curated records replace base records of the same polity. */
export function recordsForYear(base, curated, year) {
  const fixed = curated.filter(f => counts(f) && on(f, year));
  const replaced = new Set(fixed.map(f => f.properties.polity));
  return [...base.filter(f => on(f, year) && drawn(f.properties) && !replaced.has(f.properties.polity)), ...fixed.filter(f => f.geometry)].sort(order);
}

/** How soft a record's border is in a year. Must match edge_for in scripts/build_bands.py. */
export function edgeFor(p, year) {
  return p.edge ?? (year < 1200 ? 'wide' : year < 1775 ? 'medium' : year < 1875 ? 'narrow' : 'line');
}

/** [x0, y0, dx, dy, ...] in 1/200 degree -> [[lon, lat], ...] */
export function unpack(r) {
  const out = [];
  for (let i = 0, x = 0, y = 0; i < r.length; i += 2) out.push([(x += r[i]) / 200, (y += r[i + 1]) / 200]);
  return out;
}

/** Mixes a #rrggbb colour with white; amount 0 leaves it alone, 1 gives white. */
export function tint(hex, amount) {
  return '#' + [1, 3, 5].map(i => { const v = parseInt(hex.slice(i, i + 2), 16); return Math.round(v + (255 - v) * amount).toString(16).padStart(2, '0'); }).join('');
}

/** Distance in km from a point to a polygon; 0 inside it. */
function distance([lon, lat], geometry) {
  const kx = 111.32 * Math.cos(lat * Math.PI / 180), ky = 110.57;
  let best = Infinity, inside = false;
  for (const poly of geometry.type === 'Polygon' ? [geometry.coordinates] : geometry.coordinates) for (const ring of poly) {
    for (let i = 1; i < ring.length; i++) {
      const ax = (ring[i - 1][0] - lon) * kx, ay = (ring[i - 1][1] - lat) * ky, bx = (ring[i][0] - lon) * kx, by = (ring[i][1] - lat) * ky;
      if (ay > 0 !== by > 0 && ax + (0 - ay) * (bx - ax) / (by - ay) > 0) inside = !inside;
      const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy, t = l ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / l)) : 0;
      best = Math.min(best, Math.hypot(ax + t * dx, ay + t * dy));
    }
  }
  return inside ? 0 : best;
}

const boxes = new WeakMap();
function box(g) {
  if (!boxes.has(g)) {
    const b = [Infinity, Infinity, -Infinity, -Infinity];
    for (const poly of g.type === 'Polygon' ? [g.coordinates] : g.coordinates) for (const [x, y] of poly[0]) {
      b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y);
    }
    boxes.set(g, b);
  }
  return boxes.get(g);
}

/** Who held a point, from 600 BCE to 1947: [{ from, to, record or null, near }], in order and without gaps.
 *  Uses every record, not just the 25-year frames, so the dates are as fine as the data. */
export function timelineAt(base, curated, point) {
  const [x, y] = point, all = [];
  for (const [list, fixed] of [[base, false], [curated, true]]) for (const f of list) {
    const p = f.properties;
    if (!f.geometry || p.to < FIRST_YEAR || p.from > LAST_YEAR || !(fixed || drawn(p))) continue;
    const [w, s, e, n] = box(f.geometry);
    if (x < w - .4 || x > e + .4 || y < s - .3 || y > n + .3) continue;
    const km = distance(point, f.geometry);
    if (km <= NEAR_KM) all.push({ f, fixed, km });
  }
  // Base records dated 1947 already show the states after Partition; the map stops on the eve of it.
  const last = LAST_YEAR - 1, cuts = new Set([FIRST_YEAR]);
  for (const { properties: p } of [...all.map(a => a.f), ...curated.filter(counts)]) for (const c of [p.from, p.to + 1]) if (c > FIRST_YEAR && c <= last) cuts.add(c);
  const starts = [...cuts].sort((a, b) => a - b), out = [];
  starts.forEach((from, i) => {
    const to = i + 1 < starts.length ? starts[i + 1] - 1 : last;
    const replaced = new Set(curated.filter(f => counts(f) && on(f, from)).map(f => f.properties.polity));
    const now = all.filter(a => on(a.f, from) && (a.fixed || !replaced.has(a.f.properties.polity)));
    const inside = now.filter(a => a.km === 0).sort((a, b) => order(a.f, b.f)).at(-1);
    const hit = inside ?? now.sort((a, b) => a.km - b.km)[0], near = !!hit && !inside;
    const p = hit?.f.properties, prev = out.at(-1), q = prev?.record?.properties;
    if (prev && p?.polity === q?.polity && p?.overlord === q?.overlord && under(p ?? {}) === under(q ?? {})) { prev.to = to; prev.near &&= near; prev.record = hit?.f ?? null; }
    else out.push({ from, to, record: hit?.f ?? null, near });
  });
  out.at(-1).to = LAST_YEAR;
  return out;
}

/** First and last year of each state once corrections are applied: Map of polity -> [from, to]. */
export function lifetimes(base, curated) {
  const life = new Map(), fixes = Map.groupBy(curated.filter(counts), f => f.properties.polity);
  const add = (k, from, to) => { const s = life.get(k); life.set(k, s ? [Math.min(s[0], from), Math.max(s[1], to)] : [from, to]); };
  for (const { properties: p } of base) {
    if (!drawn(p)) continue;
    let left = [[p.from, p.to]];
    for (const { properties: c } of fixes.get(p.polity) ?? []) left = left.flatMap(([a, b]) => c.to < a || c.from > b ? [[a, b]] : [[a, c.from - 1], [c.to + 1, b]].filter(([x, y]) => x <= y));
    // The dataset's own span reaches past the years kept here, so use it where an end was not corrected.
    for (const [a, b] of left) add(p.polity, a === p.from && !fixes.has(p.polity) ? p.spanFrom ?? a : a, b === p.to && !fixes.has(p.polity) ? p.spanTo ?? b : b);
  }
  for (const { geometry, properties: p } of curated) if (geometry) add(p.polity, p.from, p.to);
  return life;
}

/** The frame that shows a stretch of years: the first one inside it, else the closest. */
export function nearestFrame(frames, from, to) {
  const i = frames.findIndex(f => f.data_year >= from && f.data_year <= to);
  if (i >= 0) return i;
  const gap = f => Math.min(Math.abs(f.data_year - from), Math.abs(f.data_year - to));
  return frames.reduce((best, f, k) => gap(f) < gap(frames[best]) ? k : best, 0);
}

export function formatYear(y) {
  if (y <= 0) return `${y === 0 ? 1 : -y} BCE`;
  return y < 1000 ? `${y} CE` : `${y}`;
}

export function formatSpan(from, to) {
  const about = from < 1775 ? 'c. ' : '';
  const end = to > LAST_YEAR ? `after ${LAST_YEAR}` : formatYear(to);
  const start = from < 0 && to <= 0 ? `${-from}` : formatYear(from);
  return `${about}${start} to ${end}`;
}
