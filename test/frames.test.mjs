import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { recordsForYear, formatYear, formatSpan, edgeFor, unpack, tint, timelineAt, nearestFrame } from '../src/frames.js';

const load = p => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const { frames, key_moments } = load('data/frames.json');
const base = load('data/base/cliopatria_south_asia.geojson').features;
const curated = load('data/curated/records.geojson').features;
const bands = load('data/derived/bands.json');
const colours = load('data/derived/colours.json');
const rec = (polity, from, to, extra = {}) => ({ geometry: {}, properties: { polity, from, to, km2: 1, type: 'POLITY', ...extra } });
const names = l => l.map(f => f.properties.polity);

test('frames run every 25 years from 600 BCE, then stop at 1947', () => {
  assert.equal(frames.length, 103);
  assert.equal(frames[0].year, -600);
  assert.equal(frames.at(-1).year, 1947);
  assert.equal(frames.at(-2).year, 1925);
  assert.ok(key_moments.items.every(k => k.year <= 1947));
});

test('the last frame shows the eve of independence, not the states after Partition', () => {
  const n = recordsForYear(base, [], frames.at(-1).data_year).map(f => f.properties.name);
  assert.ok(n.includes('British Raj') && n.includes('Kingdom of Afghanistan'));
  assert.ok(!n.some(x => /Pakistan|Republic of India/.test(x)));
});

test('Afghanistan is not cut off: data reaches past its northern tip (38.46 N)', () => {
  const lats = [];
  const walk = c => typeof c[0] === 'number' ? lats.push(c[1]) : c.forEach(walk);
  base.filter(f => f.properties.name === 'Kingdom of Afghanistan').forEach(f => walk(f.geometry.coordinates));
  assert.ok(lats.reduce((a, b) => Math.max(a, b)) > 38.3);
});

test('years are inclusive; umbrella and relation rows are left out', () => {
  const b = [rec('a', 1, 25), rec('b', 26, 50), rec('c', 1, 50, { aggregate: true }), rec('d', 1, 50, { type: 'RELATION' })];
  assert.deepEqual(names(recordsForYear(b, [], 25)), ['a']);
  assert.deepEqual(names(recordsForYear(b, [], 26)), ['b']);
});

test('a curated record replaces the base record only in its own years; shapeless ones are ignored', () => {
  const b = [rec('a', 1, 100)], c = [rec('a', 50, 60, { curated: true })];
  assert.equal(recordsForYear(b, c, 40)[0].properties.curated, undefined);
  const hit = recordsForYear(b, c, 55);
  assert.equal(hit.length, 1);
  assert.equal(hit[0].properties.curated, true);
  assert.equal(recordsForYear(b, [{ ...c[0], geometry: null }], 55)[0].properties.curated, undefined);
});

test('small states come last, so they draw on top', () => {
  assert.deepEqual(names(recordsForYear([rec('s', 1, 9, { km2: 5 }), rec('l', 1, 9, { km2: 500 })], [], 5)), ['l', 's']);
});

test('dates', () => {
  assert.equal(formatYear(-322), '322 BCE');
  assert.equal(formatYear(0), '1 BCE');
  assert.equal(formatYear(320), '320 CE');
  assert.equal(formatYear(1526), '1526');
  assert.equal(formatSpan(-322, -186), 'c. 322 to 186 BCE');
  assert.equal(formatSpan(-30, 375), 'c. 30 BCE to 375 CE');
  assert.equal(formatSpan(1859, 1947), '1859 to 1947');
  assert.equal(formatSpan(1775, 2013), '1775 to after 1947');
});

test('every state drawn on any frame has a colour and a soft-edge shape', () => {
  for (const f of frames) for (const { properties: p } of recordsForYear(base, curated, f.data_year)) {
    assert.ok((p.control === 'subordinate' ? p.overlord : p.polity) in colours, p.id);
    assert.ok(bands[`${p.id}|${edgeFor(p, f.data_year)}`]?.length, `${p.id} ${f.year}`);
  }
});

test('edges narrow over time, and a record can set its own', () => {
  assert.deepEqual([-250, 1199, 1200, 1774, 1775, 1874, 1875].map(y => edgeFor({}, y)), ['wide', 'wide', 'medium', 'medium', 'narrow', 'narrow', 'line']);
  for (const f of frames) assert.equal(edgeFor({}, f.data_year), f.default_edge, f.label);
  assert.equal(edgeFor({ edge: 'line' }, 100), 'line');
});

test('packed rings unpack to closed rings in degrees, and stacked steps add up to full colour', () => {
  assert.deepEqual(unpack([200, 400, 200, 0, 0, 200, -200, -200]), [[1, 2], [2, 2], [2, 3], [1, 2]]);
  for (const [k, b] of Object.entries(bands)) {
    for (const [, polys] of b) for (const rings of polys) for (const r of rings) {
      const c = unpack(r); assert.deepEqual(c[0], c.at(-1), k);
    }
    const left = b.reduce((a, [step]) => a * (1 - step), 1);
    assert.ok(left < .5, `${k} stays too faint`);
  }
});

test('a subordinate gets a paler tint of its overlord', () => {
  assert.equal(tint('#000000', .5), '#808080');
  assert.equal(tint('#ffffff', .5), '#ffffff');
});

const square = (polity, from, to, [w, s, e, n], extra) => ({ ...rec(polity, from, to, { id: `${polity}_${from}`, ...extra }),
  geometry: { type: 'Polygon', coordinates: [[[w, s], [e, s], [e, n], [w, n], [w, s]]] } });
const brief = l => l.map(e => [e.record?.properties.polity ?? null, e.from, e.to, !!e.near]);

test('timeline: runs of years merge, gaps show, and it stops at 1947', () => {
  const b = [square('a', -700, 100, [0, 0, 10, 10]), square('a', 101, 200, [0, 0, 11, 10]), square('b', 300, 2024, [0, 0, 10, 10])];
  assert.deepEqual(brief(timelineAt(b, [], [5, 5])), [['a', -600, 200, false], [null, 201, 299, false], ['b', 300, 1947, false]]);
});

test('timeline: a state under an overlord wins over the overlord; smaller wins over larger', () => {
  const b = [square('raj', 1800, 1946, [0, 0, 10, 10], { km2: 9 }), square('town', 1900, 1910, [4, 4, 6, 6], { km2: 1 })];
  const c = [square('jaipur', 1818, 1947, [0, 0, 8, 8], { km2: 50, control: 'subordinate', overlord: 'raj' })];
  assert.deepEqual(brief(timelineAt(b, c, [2, 2])).slice(1), [['raj', 1800, 1817, false], ['jaipur', 1818, 1947, false]]);
  assert.deepEqual(brief(timelineAt(b, [], [5, 5])).slice(1), [['raj', 1800, 1899, false], ['town', 1900, 1910, false], ['raj', 1911, 1947, false]]);
});

test('timeline: just outside a state counts as near its edge; a hole does not count as inside', () => {
  const b = [square('a', 1, 1947, [0, 0, 10, 10])];
  assert.deepEqual(brief(timelineAt(b, [], [10.1, 5])).at(-1), ['a', 1, 1947, true]);
  assert.deepEqual(brief(timelineAt(b, [], [12, 5])), [[null, -600, 1947, false]]);
  b[0].geometry.coordinates.push([[3, 3], [7, 3], [7, 7], [3, 7], [3, 3]]);
  assert.deepEqual(brief(timelineAt(b, [], [5, 5])), [[null, -600, 1947, false]]);
});

test('timeline: a curated record replaces its polity everywhere, even where it no longer reaches', () => {
  const b = [square('a', 1, 100, [0, 0, 10, 10])], c = [square('a', 1, 100, [20, 20, 30, 30])];
  assert.deepEqual(brief(timelineAt(b, c, [5, 5])), [[null, -600, 1947, false]]);
});

test('timeline agrees with the map at real places', () => {
  const at = (lon, lat, y) => timelineAt(base, curated, [lon, lat]).find(e => e.from <= y && y <= e.to).record?.properties.name;
  assert.equal(at(77.2, 28.6, -250), 'Maurya Empire');
  assert.equal(at(77.2, 28.6, 1600), 'Mughal Empire');
  assert.equal(at(75.8, 26.9, 1900), 'Jaipur');
  assert.equal(at(78.5, 17.4, 1900), 'Hyderabad');
  assert.equal(at(88.36, 22.57, 1900), 'British Raj');
  assert.equal(at(69.2, 34.5, 1946), 'Kingdom of Afghanistan');
  assert.ok(timelineAt(base, curated, [77.2, 28.6]).every((e, i, l) => !i || e.from === (l[i - 1].to === -1 ? 1 : l[i - 1].to + 1) || l[i - 1].to === 0));
});

test('princely states: under the Company, then the Raj; sourced; present on the last frame', () => {
  const ps = curated.filter(f => f.properties.control === 'subordinate');
  for (const { properties: p } of ps) {
    assert.ok(p.from <= p.to && p.to <= 1947, p.id);
    assert.equal(p.overlord, p.from >= 1859 ? 'british-raj' : 'british-east-india-company', p.id);
    assert.ok(p.sources.length >= 2 && !p.sources.some(s => /ADD SOURCE/.test(s)), p.id);
    assert.ok(p.summary.length <= 240, p.id);
  }
  const last = recordsForYear(base, curated, 1946).map(f => f.properties.name);
  for (const n of ['Hyderabad', 'Mysore', 'Jammu and Kashmir', 'Jodhpur', 'Baroda', 'Travancore', 'Sikkim']) assert.ok(last.includes(n), n);
  for (const n of ['Awadh', 'Nagpur', 'Satara', 'Coorg']) assert.ok(!last.includes(n), n);
});

test('nearest frame to a stretch of years: one inside it if there is one', () => {
  assert.equal(frames[nearestFrame(frames, 1526, 1857)].year, 1550);
  assert.equal(frames[nearestFrame(frames, 1540, 1545)].year, 1550);
  assert.equal(frames[nearestFrame(frames, 1940, 1947)].year, 1947);
});
