# India over time

Static, interactive map of who controlled what from Afghanistan to Sri Lanka, every 25 years from 600 BCE, ending in 1947.
Play, pause, step and zoom. Reasoning is in `docs/research-brief.md`; `HANDOFF.md` is the original brief.

## Run and check
- Serve: `python -m http.server 8733` here (on Michael's PC use the full interpreter path; bare `python` can be a broken stub).
- Tests: `node --test test/`. Run them after any change to `src/frames.js` or `data/`.
- Rebuild the data, in this order (sources are not in the repo; see `data/base/ATTRIBUTION.md`):
  `build_frames.py`, `build_base.py`, `build_physical.py`, `build_princely.py`, `build_history.py`, `build_colours.py`, `build_bands.py`, `build_modern.py`,
  `audit_coverage.py`. Each script's header gives its arguments. After any change to a shape or date, rerun `build_colours.py`, `build_bands.py` and `audit_coverage.py`; they can run at the same time.

## Decided by Michael
- **Public since 29 December 2026.** Code: https://github.com/mkinzer/india-over-time. Map: https://mkinzer.github.io/india-over-time/, served by
  GitHub Pages from `main`, so **every push to `main` updates the live map**. Run the tests before pushing.
- **Ends at 1947.** This avoids the disputed modern borders and Indian map law. The last frame shows the eve of independence:
  it reads the data for 1946, because Cliopatria's 1947 rows already show the states after Partition. Add no later frames.
- **Afghanistan is part of the map**, including in the coverage figures.
- **Princely states are shown during the Raj**, and under the Company from their treaties on.
- **Today's borders and cities are a toggle, off by default.** Lines follow who holds the ground, dashed where disputed. This does not match
  Survey of India maps, so raise it again before publishing (see "Modern borders and Indian map law" in the brief).
- **Aksai Chin is striped** for Jammu and Kashmir and China, 1846 to 1947, because no border there was agreed. Gilgit turns British from 1935.
- **Arunachal follows who governed:** no state before 1914, then British India. Tawang stays Tibetan, with a note about the 1914 line.
- **Satavahanas start in the first century BCE** (70 BCE here), with the other dates on tap. Wikipedia says most scholars now prefer the late second century BCE, so ask Michael again if this is revisited.
- **No title box, subtitle or "About this map" link.** A Sources link at the bottom opens the credits.
- **Tapping any place shows who held it from 600 BCE to 1947.** It uses every record, not just the 25-year frames.

## Keep
- Records have start and end years; frames are sampled from them. Never store one file per frame.
- Never hand-edit `data/base/`. Corrections go in `scripts/build_history.py`, which writes `data/curated/records.geojson`. They follow `schema.json`
  and win over base records of the same polity in the same years. A record with no shape and `removed: true` hides a wrong base row.
- Filter out `aggregate: true` records: they duplicate their members.
- Three kinds of control: direct, subordinate (paler tint of the overlord), contested (stripes).
- Edge softness is computed at build time in kilometres, never in screen pixels. Coasts stay crisp: blur the polity mask and
  divide by the same blur of the land mask (see `make_style_preview.py`).
- Cross-fade between frames, never morph shapes. Records on both frames switch buffer in one redraw, and a state's old and new shapes always add
  up to the same strength, so borders that did not move don't pulse. `edgeFor` in `src/frames.js` must match `edge_for` in `build_bands.py`.
- One short note on the opening screen, then details on tap. No repeated disclaimers.
- No modern borders by default; only through the toggle. No colours or period names based on religion. Each state keeps one colour for its whole life.
- MapLibre GL JS, vendored in `vendor/maplibre/`. No server, tiles or outside requests. The Sources link must stay visible: the licences need the credits.
- Rejected: historical-basemaps (GPL-3.0, vague labels); tracing Schwartzberg's atlas (needs written permission).

## Next
1. ~~Working map from the base layer.~~ Done 27 December 2026.
2. ~~Soft edges, the opening note and the details panel.~~ Done 27 December 2026, with the toggle and the place timeline.
3. ~~Known errors and the 13 top-priority missing states.~~ Done 27 December 2026, sourced mostly from Wikipedia. What is still open is in
   `known_issues.csv`; check the sources against scholarly works before publishing. Ask Michael about contested calls.
4. ~~Princely states.~~ Done 27 December 2026 from OpenHistoricalMap, DataMeet districts and Joppen's 1914 atlas. India State Story was not
   checked: Harvard Dataverse refuses automated requests. Still to do: the `princely-*` rows of `known_issues.csv`.
5. Add the 25 remaining missing states, then the optional evidence layer.

## Still open for Michael
- Title: only the browser tab says "India over time" now.
- A licence for the project's own code.
