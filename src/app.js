import * as maplibregl from '../vendor/maplibre/maplibre-gl.mjs';
import { recordsForYear, edgeFor, unpack, tint, timelineAt, nearestFrame, lifetimes, formatYear, formatSpan, FIRST_YEAR, LAST_YEAR } from './frames.js';

const FRAME_MS = 700;           // one frame at normal speed
const PAPER = '#f4f3ef', SEA = '#dfe8eb', LAND = '#f7f5ee', NEUTRAL = '#d6d3ca';
const PALETTE = ['#cf8a66', '#86a9bf', '#b9b562', '#a792bd', '#d9ad5f', '#7fb0a0', '#c98a9b', '#94a86f', '#8f9ccb', '#c4a083', '#6fa7b5', '#d59f8f'];
const HOME = [[60, 5.2], [97.6, 39]];
const EDGE = [56, 3, 101, 42];  // where the data is clipped
const FONT = ['Segoe UI', 'Helvetica Neue', 'Arial', 'sans-serif'];
const CONFIDENCE = {
  'well-documented': ['Well documented', 'Extent and dates are well recorded.'],
  reconstructed: ['Reconstructed', 'Pieced together from later sources, so the outline is approximate.'],
  debated: ['Debated', 'Historians disagree about the extent or the dates.'],
};
const $ = id => document.getElementById(id);
const empty = { type: 'FeatureCollection', features: [] };
const still = matchMedia('(prefers-reduced-motion: reduce)');
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };

const get = async path => {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.json();
};

/** A tile of diagonal stripes in two colours. */
function hatch(colours, size = 24) {
  const rgb = colours.map(c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16))), data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) data.set([...rgb[(x + y) % size < size / 2 ? 0 : 1], 255], (y * size + x) * 4);
  return { width: size, height: size, data };
}

/** Rings of paper colour that fade the map out before the clipped edge of the data. */
function veil() {
  const [w, s, e, n] = EDGE, steps = 12;
  return { type: 'FeatureCollection', features: Array.from({ length: steps }, (_, i) => {
    const t = i / (steps - 1), W = w + .1 + 3 * t, S = s + .1 + 1.6 * t, E = e - .1 - 2.6 * t, N = n - .1 - 2 * t;
    return { type: 'Feature', properties: { a: i ? .25 : 1 }, geometry: { type: 'Polygon', coordinates: [
      [[-179, -80], [179, -80], [179, 84], [-179, 84], [-179, -80]],
      [[W, S], [W, N], [E, N], [E, S], [W, S]]] } };
  }) };
}

function framePadding() {
  const small = innerWidth <= 640;
  return { top: 16, left: small ? 4 : 16, right: small ? 4 : 16, bottom: innerHeight - $('dock').getBoundingClientRect().top + 10 };
}

/** The opening note: shown on a first visit, then only when asked for. */
function openingNote() {
  const box = $('about'), KEY = 'india-over-time:note';
  let seen = false;
  try { seen = localStorage.getItem(KEY) === '1'; } catch { /* storage blocked: show it */ }
  box.addEventListener('close', () => { try { localStorage.setItem(KEY, '1'); } catch { /* fine */ } });
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
  $('sources-open').addEventListener('click', () => $('sources').showModal());
  if (!seen) box.showModal();
}

async function start() {
  openingNote();
  new ResizeObserver(() => document.body.style.setProperty('--dock', `${$('dock').offsetHeight}px`)).observe($('dock'));
  const [timeline, base, curated, bands, colours, cities] = await Promise.all([
    'data/frames.json', 'data/base/cliopatria_south_asia.geojson', 'data/curated/records.geojson', 'data/derived/bands.json',
    'data/derived/colours.json', 'data/derived/cities.geojson'].map(get));
  const frames = timeline.frames, nameOf = new Map([...base.features, ...curated.features.filter(f => f.geometry)].map(f => [f.properties.polity, f.properties.name]));
  const life = lifetimes(base.features, curated.features);
  const plain = polity => PALETTE[colours[polity]] ?? NEUTRAL;
  const colourOf = p => p.control === 'subordinate' ? tint(plain(p.overlord), .58) : plain(p.colour ?? p.polity);
  const pairOf = p => p.control === 'contested' ? p.claimants.map(plain) : null;

  // Each buffer holds one whole frame. A record shows only once it is switched on, so a buffer can fill unseen.
  // Each outline adds strength from `p` (below it) to `a`. `on` fades a record in. `off` fades out one that is being replaced by a
  // newer version of the same state, so that the two always add up to one: borders that did not move do not pulse.
  const on = ['coalesce', ['feature-state', 'on'], 0], off = ['coalesce', ['feature-state', 'off'], 0], a = ['get', 'a'], p = ['get', 'p'];
  const strength = ['case', ['>', off, 0],
    ['-', 1, ['/', ['*', ['-', 1, a], ['-', 1, ['*', off, p]]], ['*', ['-', 1, ['*', off, a]], ['-', 1, p]]]],
    ['/', ['*', on, ['-', a, p]], ['-', 1, ['*', on, p]]]];
  const stripes = { id: '', type: 'fill', filter: ['has', 'stripe'], paint: { 'fill-pattern': ['get', 'stripe'], 'fill-opacity': strength, 'fill-antialias': false } };
  const border = .6, borderStrength = ['case', ['>', off, 0], ['/', ['*', border, ['-', 1, off]], ['-', 1, ['*', border, off]]], ['*', border, on]];
  const buffer = id => [
    { id, type: 'fill', source: id, filter: ['has', 'fill'], paint: { 'fill-color': ['get', 'fill'], 'fill-opacity': strength, 'fill-antialias': false } },
    { ...stripes, id: `${id}-stripe`, source: id },
    { id: `${id}-line`, type: 'line', source: id, filter: ['==', ['get', 'line'], true], layout: { 'line-join': 'round' },
      paint: { 'line-color': '#5e6468', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, .5, 7, 1.3], 'line-opacity': borderStrength } }];
  const modern = { source: 'modern', type: 'line', layout: { visibility: 'none', 'line-join': 'round' } };

  const map = new maplibregl.Map({
    container: 'map', bounds: HOME, fitBoundsOptions: { padding: framePadding() }, minZoom: 2, maxZoom: 7,
    renderWorldCopies: false, dragRotate: false, pitchWithRotate: false, touchPitch: false, keyboard: false, attributionControl: false,
    style: {
      version: 8,
      sources: {
        land: { type: 'geojson', data: 'data/derived/land.geojson' }, sea: { type: 'geojson', data: 'data/derived/sea.geojson' },
        rivers: { type: 'geojson', data: 'data/derived/rivers.geojson' }, veil: { type: 'geojson', data: veil() },
        a: { type: 'geojson', data: empty, promoteId: 'key' }, b: { type: 'geojson', data: empty, promoteId: 'key' }, names: { type: 'geojson', data: empty },
        modern: { type: 'geojson', data: 'data/derived/modern.geojson' }, cities: { type: 'geojson', data: cities },
      },
      layers: [
        { id: 'bg', type: 'background', paint: { 'background-color': SEA } },
        { id: 'land', type: 'fill', source: 'land', paint: { 'fill-color': LAND } },
        ...buffer('a'), ...buffer('b'),
        // Drawn over the states, so a coarse outline never spills into the water.
        { id: 'sea', type: 'fill', source: 'sea', paint: { 'fill-color': SEA } },
        { id: 'coast', type: 'line', source: 'land', paint: { 'line-color': '#93a5ab', 'line-width': .7 } },
        { id: 'rivers', type: 'line', source: 'rivers', paint: { 'line-color': '#7fa3b5', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, .5, 7, 1.6], 'line-opacity': .75 } },
        { ...modern, id: 'modern-state', filter: ['==', ['get', 'kind'], 'state'], paint: { 'line-color': '#3a4247', 'line-opacity': .34, 'line-width': .7 } },
        { ...modern, id: 'modern-country', filter: ['==', ['get', 'kind'], 'country'], paint: { 'line-color': '#2b3236', 'line-opacity': .55, 'line-width': 1.2 } },
        { ...modern, id: 'modern-disputed', filter: ['==', ['get', 'kind'], 'disputed'], paint: { 'line-color': '#2b3236', 'line-opacity': .55, 'line-width': 1.2, 'line-dasharray': [3, 2.5] } },
        { id: 'veil', type: 'fill', source: 'veil', paint: { 'fill-color': PAPER, 'fill-opacity': ['get', 'a'], 'fill-antialias': false } },
        { id: 'modern-dots', type: 'circle', source: 'cities', layout: { visibility: 'none' },
          paint: { 'circle-radius': 2.6, 'circle-color': '#2b3236', 'circle-stroke-color': '#fff', 'circle-stroke-width': 1 } },
        { id: 'modern-cities', type: 'symbol', source: 'cities',
          layout: { visibility: 'none', 'text-field': ['get', 'name'], 'text-font': FONT, 'text-size': 11.5, 'text-variable-anchor': ['left', 'right', 'top', 'bottom'],
            'text-radial-offset': .5, 'text-justify': 'auto', 'symbol-sort-key': ['-', 0, ['get', 'pop']] },
          paint: { 'text-color': '#3a4247', 'text-halo-color': 'rgba(255,255,255,.8)', 'text-halo-width': 1.3 } },
        { id: 'names', type: 'symbol', source: 'names',
          // A name appears once its state is wide enough on screen to hold it.
          filter: ['>=', ['*', ['get', 'r'], ['^', 2, ['zoom']]], 11],
          layout: { 'text-field': ['get', 'name'], 'text-font': FONT, 'text-max-width': 8, 'text-padding': 4,
            'text-size': ['interpolate', ['linear'], ['get', 'r'], 1, 12, 7, 18], 'symbol-sort-key': ['-', 0, ['get', 'km2']] },
          paint: { 'text-color': ['case', ['get', 'main'], '#23272a', '#6f716c'], 'text-halo-color': 'rgba(255,255,255,.75)', 'text-halo-width': 1.4 } },
      ],
    },
  });
  map.touchZoomRotate.disableRotation();
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
  await new Promise(done => map.once('load', done));
  // Contested land is striped in the colours of the states that claimed it.
  const stripeOf = p => `stripe:${pairOf(p).join('')}`;
  for (const f of curated.features) if (pairOf(f.properties) && !map.hasImage(stripeOf(f.properties))) map.addImage(stripeOf(f.properties), hatch(pairOf(f.properties)), { pixelRatio: 2 });

  // ---- Frames ----
  const shapes = new Map();
  /** The stacked outlines of one record, faint to full, plus a border line once borders are firm. */
  function shapesOf(f, key, line) {
    if (!shapes.has(key)) {
      const paint = pairOf(f.properties) ? { stripe: stripeOf(f.properties) } : { fill: colourOf(f.properties) };
      let a = 0;
      shapes.set(key, (bands[key] ?? []).flatMap(([step, polys]) => {
        const coordinates = polys.map(rings => rings.map(unpack));
        const p = a;
        a = 1 - (1 - a) * (1 - step);
        const out = [{ type: 'Feature', properties: { key, ...paint, a, p }, geometry: { type: 'MultiPolygon', coordinates } }];
        if (line) out.push({ type: 'Feature', properties: { key, line }, geometry: { type: 'MultiLineString', coordinates: coordinates.flat() } });
        return out;
      }));
    }
    return shapes.get(key);
  }
  function frameData(i) {
    const year = frames[i].data_year, records = recordsForYear(base.features, curated.features, year);
    const keys = records.map(f => `${f.properties.id}|${edgeFor(f.properties, year)}`);
    return { records, keys: new Map(keys.map((k, n) => [k, records[n].properties.polity])), features: records.flatMap((f, k) => shapesOf(f, keys[k], keys[k].endsWith('|line'))) };
  }

  const ready = id => new Promise(done => {
    const t0 = performance.now();
    (function look() { map.isSourceLoaded(id) || performance.now() - t0 > 1500 ? done() : setTimeout(look, 16); })();
  });
  const light = (source, keys, on, off = 0) => { for (const id of keys) map.setFeatureState({ source, id }, { on, off }); };

  // A frame takes a moment to load, so the next one along is loaded into the hidden buffer ahead of time.
  const holds = { a: -1, b: -1 }, pending = {};
  function load(id, i, features) {
    if (holds[id] === i) return;
    holds[id] = i;
    map.removeFeatureState({ source: id });
    pending[id] = map.getSource(id).setData({ type: 'FeatureCollection', features });
  }

  let index = -1, front = 'b', live = new Map(), job = 0, timer = 0, playing = false, finish = null;

  /** Records on both frames change buffer in a single redraw, so they never flicker. Arriving ones fade in over leaving ones,
   *  and states that leave the map fade out last. */
  async function show(i, ms = 500) {
    if (i === index) return;
    index = i;
    const mine = ++job, f = frames[i], { records, keys, features } = frameData(i);
    $('slider').value = i;
    $('slider').setAttribute('aria-valuetext', f.label);
    $('year').textContent = f.label;
    $('note').textContent = f.note ?? '';
    $('prev').disabled = i === 0;
    $('next').disabled = i === frames.length - 1;
    drawPanel();
    finish?.();
    const back = front === 'a' ? 'b' : 'a';
    load(back, i, features);
    await pending[back];
    await ready(back);
    if (mine !== job) return;
    for (const l of [back, `${back}-stripe`, `${back}-line`]) map.moveLayer(l, 'sea');
    const old = front, stay = [...keys.keys()].filter(k => live.has(k)), come = [...keys.keys()].filter(k => !live.has(k));
    const now = new Set(come.map(k => keys.get(k))), gone = [...live.keys()].filter(k => !keys.has(k));
    const swap = gone.filter(k => now.has(live.get(k))), leave = gone.filter(k => !now.has(live.get(k)));
    light(back, stay, 1); light(old, stay, 0);
    front = back; live = keys;
    map.getSource('names').setData({ type: 'FeatureCollection', features: records.filter(x => x.properties.label).map(x => {
      const { name, label, km2, region } = x.properties;
      return { type: 'Feature', properties: { name, km2, r: label[2], main: region ?? true }, geometry: { type: 'Point', coordinates: label.slice(0, 2) } };
    }) });
    const d = still.matches ? 0 : ms, t0 = performance.now();
    await new Promise(done => {
      finish = () => { finish = null; light(back, come, 1); light(old, gone, 0); done(); };
      const mix = finish;
      (function step() {
        if (finish !== mix) return;
        const t = d ? (performance.now() - t0) / d : 1;
        if (t >= 1) return mix();
        const half = Math.min(1, t * 2);
        light(back, come, half); light(old, swap, half < 1 ? 1 : 0, half < 1 ? half : 0); light(old, leave, Math.min(1, 2 - t * 2));
        requestAnimationFrame(step);
      })();
    });
    if (mine === job && i + 1 < frames.length) load(old, i + 1, frameData(i + 1).features);
  }

  const gap = () => FRAME_MS / Number($('speed').value);
  function setPlaying(on) {
    playing = on;
    clearTimeout(timer);
    $('play').classList.toggle('on', on);
    $('play').setAttribute('aria-label', on ? 'Pause' : 'Play');
    if (on) tick(index === frames.length - 1 ? 0 : index + 1);
  }
  async function tick(i) {
    const t0 = performance.now();
    await show(i, Math.min(500, gap() * .7));
    if (!playing || index !== i) return;
    if (i === frames.length - 1) return setPlaying(false);
    timer = setTimeout(() => tick(i + 1), Math.max(0, gap() - (performance.now() - t0)));
  }
  const go = i => { setPlaying(false); show(Math.max(0, Math.min(frames.length - 1, i))); };

  // ---- Details panel and the timeline of one place ----
  let place = null;    // { lngLat, title, rows }
  const pin = new maplibregl.Marker({ color: '#2f5d73', scale: .8 });
  const colourFor = r => {
    const c = r && pairOf(r.properties);
    return c ? `repeating-linear-gradient(135deg,${c[0]} 0 3px,${c[1]} 3px 6px)` : r ? colourOf(r.properties) : 'transparent';
  };
  const called = k => { const n = nameOf.get(k); return /Empire|Kingdom|Dynasty|Raj|Company|Republic/.test(n) ? `the ${n}` : n; };
  const both = p => p.claimants.map(called).join(' and ');

  function placeName({ lng, lat }) {
    let best = null;
    for (const c of cities.features) {
      const [x, y] = c.geometry.coordinates, km = Math.hypot((x - lng) * 111.32 * Math.cos(lat * Math.PI / 180), (y - lat) * 110.57);
      if (km < 60 && (!best || km < best.km)) best = { km, name: c.properties.name };
    }
    const spot = `${Math.abs(lat).toFixed(1)}° ${lat < 0 ? 'S' : 'N'}, ${Math.abs(lng).toFixed(1)}° E`;
    return best ? `${best.km < 15 ? 'At' : 'Near'} ${best.name} (${spot})` : spot;
  }

  function pick(lngLat) {
    setPlaying(false);
    place = { title: placeName(lngLat), rows: timelineAt(base.features, curated.features, [lngLat.lng, lngLat.lat]) };
    pin.setLngLat(lngLat).addTo(map);
    const span = LAST_YEAR - FIRST_YEAR, names = nameOf;
    $('strip').replaceChildren(...place.rows.map(r => {
      const s = el('span', { title: `${r.record?.properties.name ?? 'No state recorded'}, ${formatSpan(r.from, r.to)}` });
      s.style.cssText = `width:${100 * (r.to + 1 - r.from) / (span + 1)}%;background:${colourFor(r.record)}`;
      return s;
    }), el('i'));
    $('history').replaceChildren(...place.rows.map(r => {
      const p = r.record?.properties, dot = el('span', { className: p ? 'dot' : 'dot none' });
      dot.style.background = colourFor(r.record);
      const who = el('span', { className: 'who' }, p?.name ?? 'No state recorded');
      if (p?.control === 'contested') who.append(el('small', {}, `contested by ${both(p)}`));
      if (p?.control === 'subordinate') who.append(el('small', {}, `under the ${names.get(p.overlord)}`));
      if (r.near) who.append(el('small', {}, 'near the edge of its territory'));
      const b = el('button', { type: 'button' }, dot, who, el('span', { className: 'years' }, formatSpan(r.from, r.to)));
      b.addEventListener('click', () => go(nearestFrame(frames, r.from, r.to)));
      return el('li', {}, b);
    }));
    $('panel').hidden = false;
    drawPanel();
    $('panel').scrollTop = 0;
    // Keep the chosen place in view if the panel would cover it.
    const q = map.project(lngLat), r = $('panel').getBoundingClientRect(), move = { duration: still.matches ? 0 : 300 };
    if (q.x > r.left - 20 && q.x < r.right && q.y > r.top - 10 && q.y < r.bottom) {
      if (innerWidth <= 640) map.panBy([0, q.y - r.top / 2 - 20], move);
      else map.panBy([q.x - r.left + 60, 0], move);
    }
  }

  /** The top of the panel follows the frame on screen; the timeline below stays put. */
  function drawPanel() {
    if (!place) return;
    const year = frames[index].data_year, k = place.rows.findIndex(r => r.from <= year && year <= r.to), row = place.rows[k], p = row.record?.properties;
    $('place').textContent = place.title;
    $('who').textContent = p?.name ?? 'No state recorded';
    const out = [];
    if (p) {
      out.push(el('p', { className: 'dates' }, formatSpan(...life.get(p.polity))));
      if (p.control === 'subordinate') out.push(el('p', {}, `Had its own ruler, under the ${nameOf.get(p.overlord)}.`));
      if (p.control === 'contested') out.push(el('p', {}, `Contested by ${both(p)}.`));
      if (row.near) out.push(el('p', {}, 'This place is just outside the recorded border, so control here is uncertain.'));
      if (p.summary) out.push(el('p', {}, p.summary));
      if (p.dateNote) out.push(el('p', {}, p.dateNote));
      const [label, means] = CONFIDENCE[p.confidence] ?? ['Not checked yet', 'Taken straight from the dataset, which has known errors.'];
      out.push(el('p', { className: 'trust' }, el('b', {}, label), ` ${means}`));
      const src = el('p', { className: 'sources' }, 'Sources: '), links = p.sources ?? [...(p.wikipedia ? [`https://en.wikipedia.org/wiki/${encodeURIComponent(p.wikipedia.replaceAll(' ', '_'))}`] : []), 'Outline: Cliopatria (CC BY 4.0)'];
      links.forEach((s, i) => {
        if (i) src.append('; ');
        src.append(/^https:/.test(s) ? el('a', { href: s, target: '_blank', rel: 'noopener' }, /wikisource/.test(s) ? 'Encyclopædia Britannica, 1911' : `Wikipedia: ${decodeURIComponent(s.split('/').at(-1)).replaceAll('_', ' ')}`) : s);
      });
      out.push(src);
    } else out.push(el('p', {}, 'People lived here and were governed locally, but the data names no state.'));
    $('about-state').replaceChildren(...out);
    [...$('history').children].forEach((li, i) => { li.firstChild.classList.toggle('now', i === k); li.firstChild.setAttribute('aria-current', i === k); });
    $('strip').lastChild.style.left = `${100 * (year - FIRST_YEAR) / (LAST_YEAR - FIRST_YEAR)}%`;
  }
  function closePanel() { place = null; pin.remove(); $('panel').hidden = true; }
  $('panel-close').addEventListener('click', closePanel);

  map.on('click', e => {
    const [w, s, x, n] = EDGE, { lng, lat } = e.lngLat;
    if (lng < w || lng > x || lat < s || lat > n || map.queryRenderedFeatures(e.point, { layers: ['sea'] }).length) return;
    pick(e.lngLat);
  });
  map.getCanvas().style.cursor = 'pointer';

  // ---- Controls ----
  $('modern').addEventListener('change', e => {
    for (const id of ['modern-state', 'modern-country', 'modern-disputed', 'modern-dots', 'modern-cities']) map.setLayoutProperty(id, 'visibility', e.target.checked ? 'visible' : 'none');
  });
  $('slider').max = frames.length - 1;
  $('slider').addEventListener('input', e => { setPlaying(false); show(Number(e.target.value), 150); });
  $('prev').addEventListener('click', () => go(index - 1));
  $('next').addEventListener('click', () => go(index + 1));
  $('play').addEventListener('click', () => setPlaying(!playing));
  addEventListener('keydown', e => {
    if (document.querySelector('dialog[open]') || e.ctrlKey || e.metaKey || e.altKey || e.target.matches?.('select')) return;
    const act = { ArrowLeft: () => go(index - 1), ArrowRight: () => go(index + 1), Home: () => go(0), End: () => go(frames.length - 1) }[e.key]
      ?? (e.key === 'Escape' && place ? closePanel : null)
      ?? (e.key === ' ' && !e.target.matches('button, a, input[type=checkbox]') ? () => setPlaying(!playing) : null);
    if (act) { e.preventDefault(); act(); }
  });
  for (const y of [-600, -300, 1, 300, 600, 900, 1200, 1500, 1947]) {
    const i = frames.findIndex(f => f.year === y), s = el('span', {}, y === 1 ? '1 CE' : y < 1000 && y > 0 ? `${y}` : formatYear(y));
    s.style.left = `${100 * i / (frames.length - 1)}%`;
    $('ticks').append(s);
  }

  // Open on Ashoka's reign: a full map says more than the sparse first frame.
  await show(frames.findIndex(f => f.year === -250), 0);
}

start().catch(err => {
  console.error(err);
  $('error').textContent = 'The map could not load. Try reloading the page.';
  $('error').hidden = false;
});
