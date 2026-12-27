import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { recordsForYear, formatYear, formatSpan } from '../src/frames.js';

const load = p => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const { frames, key_moments } = load('data/frames.json');
const base = load('data/base/cliopatria_south_asia.geojson').features;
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

test('every state drawn on any frame has a colour', () => {
  for (const f of frames) for (const r of recordsForYear(base, [], f.data_year)) assert.ok(r.properties.polity in colours, r.properties.id);
});
