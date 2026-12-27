import * as maplibregl from '../vendor/maplibre/maplibre-gl.mjs';
import { recordsForYear, formatSpan } from './frames.js';

const FRAME_MS = 700;           // one frame at normal speed
const PAPER = '#f4f3ef', SEA = '#dfe8eb', LAND = '#f7f5ee', NEUTRAL = '#d6d3ca';
const PALETTE = ['#cf8a66', '#86a9bf', '#b9b562', '#a792bd', '#d9ad5f', '#7fb0a0', '#c98a9b', '#94a86f', '#8f9ccb', '#c4a083', '#6fa7b5', '#d59f8f'];
const HOME = [[60, 5.2], [97.6, 39]];
const EDGE = [56, 3, 101, 42];  // where the data is clipped
const $ = id => document.getElementById(id);
const empty = { type: 'FeatureCollection', features: [] };
const still = matchMedia('(prefers-reduced-motion: reduce)');

const get = async path => {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.json();
};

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
  return { top: small ? 90 : 16, left: small ? 4 : 16, right: small ? 4 : 16, bottom: innerHeight - $('controls').offsetTop + 10 };
}

async function start() {
  const [timeline, base, curated, colours] = await Promise.all([
    'data/frames.json', 'data/base/cliopatria_south_asia.geojson', 'data/curated/records.geojson', 'data/derived/colours.json'].map(get));
  const frames = timeline.frames;

  const map = new maplibregl.Map({
    container: 'map', bounds: HOME, fitBoundsOptions: { padding: framePadding() }, minZoom: 2, maxZoom: 7,
    renderWorldCopies: false, dragRotate: false, pitchWithRotate: false, touchPitch: false, keyboard: false, attributionControl: false,
    style: {
      version: 8,
      sources: {
        land: { type: 'geojson', data: 'data/derived/land.geojson' }, sea: { type: 'geojson', data: 'data/derived/sea.geojson' },
        rivers: { type: 'geojson', data: 'data/derived/rivers.geojson' }, veil: { type: 'geojson', data: veil() },
        a: { type: 'geojson', data: empty }, b: { type: 'geojson', data: empty }, names: { type: 'geojson', data: empty },
      },
      layers: [
        { id: 'bg', type: 'background', paint: { 'background-color': SEA } },
        { id: 'land', type: 'fill', source: 'land', paint: { 'fill-color': LAND } },
        ...['a', 'b'].map(id => ({ id, type: 'fill', source: id, paint: { 'fill-color': ['get', 'fill'], 'fill-opacity': 0 } })),
        // Drawn over the states, so a coarse outline never spills into the water.
        { id: 'sea', type: 'fill', source: 'sea', paint: { 'fill-color': SEA } },
        { id: 'coast', type: 'line', source: 'land', paint: { 'line-color': '#93a5ab', 'line-width': .7 } },
        { id: 'rivers', type: 'line', source: 'rivers', paint: { 'line-color': '#7fa3b5', 'line-width': ['interpolate', ['linear'], ['zoom'], 3, .5, 7, 1.6], 'line-opacity': .75 } },
        { id: 'veil', type: 'fill', source: 'veil', paint: { 'fill-color': PAPER, 'fill-opacity': ['get', 'a'], 'fill-antialias': false } },
        { id: 'names', type: 'symbol', source: 'names',
          // A name appears once its state is wide enough on screen to hold it.
          filter: ['>=', ['*', ['get', 'r'], ['^', 2, ['zoom']]], 16],
          layout: { 'text-field': ['get', 'name'], 'text-font': ['Segoe UI', 'Helvetica Neue', 'Arial', 'sans-serif'], 'text-max-width': 8, 'text-padding': 4,
            'text-size': ['interpolate', ['linear'], ['get', 'r'], 1, 12, 7, 18], 'symbol-sort-key': ['-', 0, ['get', 'km2']] },
          paint: { 'text-color': ['case', ['get', 'main'], '#23272a', '#6f716c'], 'text-halo-color': 'rgba(255,255,255,.75)', 'text-halo-width': 1.4 } },
      ],
    },
  });
  map.touchZoomRotate.disableRotation();
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
  await new Promise(done => map.once('load', done));

  const cache = new Map();
  function frameData(i) {
    if (!cache.has(i)) cache.set(i, recordsForYear(base.features, curated.features, frames[i].data_year).map(f => {
      const c = colours[f.properties.polity] ?? -1;
      return { ...f, properties: { ...f.properties, fill: c < 0 ? NEUTRAL : PALETTE[c] } };
    }));
    return cache.get(i);
  }

  const ready = id => new Promise(done => {
    const t0 = performance.now();
    (function look() { map.isSourceLoaded(id) || performance.now() - t0 > 600 ? done() : setTimeout(look, 16); })();
  });
  const fade = (id, opacity, duration, delay = 0) => {
    map.setPaintProperty(id, 'fill-opacity-transition', { duration, delay });
    map.setPaintProperty(id, 'fill-opacity', opacity);
  };

  let index = -1, front = 'b', job = 0, timer = 0, playing = false;
  const popup = new maplibregl.Popup({ maxWidth: '260px' });

  // The new frame fades in on top, then the old one fades out beneath it. Land that keeps its ruler never flickers.
  async function show(i, ms = 500) {
    if (i === index) return;
    index = i;
    const mine = ++job, f = frames[i], features = frameData(i);
    $('slider').value = i;
    $('slider').setAttribute('aria-valuetext', f.label);
    $('year').textContent = f.label;
    $('note').textContent = f.note ?? '';
    $('prev').disabled = i === 0;
    $('next').disabled = i === frames.length - 1;
    popup.remove();
    const back = front === 'a' ? 'b' : 'a';
    fade(back, 0, 0);
    map.moveLayer(back, 'sea');
    await map.getSource(back).setData({ type: 'FeatureCollection', features });
    await ready(back);
    if (mine !== job) return;
    const d = still.matches ? 0 : ms;
    fade(back, 1, d / 2);
    fade(front, 0, d / 2, d / 2);
    front = back;
    map.getSource('names').setData({ type: 'FeatureCollection', features: features.filter(x => x.properties.label).map(x => {
      const { name, label, km2, region } = x.properties;
      return { type: 'Feature', properties: { name, km2, r: label[2], main: region ?? true }, geometry: { type: 'Point', coordinates: label.slice(0, 2) } };
    }) });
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
    if (!playing) return;
    if (i === frames.length - 1) return setPlaying(false);
    timer = setTimeout(() => tick(i + 1), Math.max(0, gap() - (performance.now() - t0)));
  }
  const go = i => { setPlaying(false); show(Math.max(0, Math.min(frames.length - 1, i))); };

  $('slider').max = frames.length - 1;
  $('slider').addEventListener('input', e => { setPlaying(false); show(Number(e.target.value), 150); });
  $('prev').addEventListener('click', () => go(index - 1));
  $('next').addEventListener('click', () => go(index + 1));
  $('play').addEventListener('click', () => setPlaying(!playing));
  addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.target.matches('select')) return;
    const act = { ArrowLeft: () => go(index - 1), ArrowRight: () => go(index + 1), Home: () => go(0), End: () => go(frames.length - 1) }[e.key]
      ?? (e.key === ' ' && !e.target.matches('button, a') ? () => setPlaying(!playing) : null);
    if (act) { e.preventDefault(); act(); }
  });
  for (const y of [-600, -300, 1, 300, 600, 900, 1200, 1500, 1947]) {
    const i = frames.findIndex(f => f.year === y), s = document.createElement('span');
    s.textContent = y === -600 ? '600 BCE' : y < 0 ? `${-y} BCE` : y === 1 ? '1 CE' : y;
    s.style.left = `${100 * i / (frames.length - 1)}%`;
    $('ticks').append(s);
  }

  map.on('click', e => {
    const hit = map.queryRenderedFeatures(e.point, { layers: [front] })[0];
    if (!hit || map.queryRenderedFeatures(e.point, { layers: ['sea'] }).length) return;
    setPlaying(false);
    const p = hit.properties, box = document.createElement('div');
    const name = document.createElement('strong'), when = document.createElement('span');
    name.textContent = p.name;
    when.textContent = formatSpan(p.spanFrom ?? p.from, p.spanTo ?? p.to);
    box.append(name, when);
    popup.setLngLat(e.lngLat).setDOMContent(box).addTo(map);
  });
  for (const id of ['a', 'b']) {
    map.on('mousemove', id, () => { map.getCanvas().style.cursor = 'pointer'; });
    map.on('mouseleave', id, () => { map.getCanvas().style.cursor = ''; });
  }

  // Open on Ashoka's reign: a full map says more than the sparse first frame.
  await show(frames.findIndex(f => f.year === -250), 0);
}

start().catch(err => {
  console.error(err);
  $('error').textContent = 'The map could not load. Try reloading the page.';
  $('error').hidden = false;
});
