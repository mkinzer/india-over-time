# India over time

Interactive map of who controlled what from Afghanistan to Sri Lanka, every 25 years from 600 BCE to 1925, ending in 1947.
Users can play it as a time-lapse, pause on any frame and zoom in.

**See the map:** https://mkinzer.github.io/india-over-time/

**Status: draft.** Dates rest mostly on Wikipedia and many outlines are approximate. Open problems are listed in `data/qa/known_issues.csv`.

**Run it:** `python -m http.server 8733` in this folder, then open http://localhost:8733. Opening `index.html` directly won't work.
**Test it:** `node --test test/`

`CLAUDE.md` has the settled choices and next steps, and `HANDOFF.md` is the original brief. The reasoning is in `docs/research-brief.md`.

The map data and library come from others under their own licences: see `data/base/ATTRIBUTION.md` and `vendor/maplibre/LICENSE.txt`.
No licence has been chosen yet for the rest of this repository.

| File | What it is |
|---|---|
| `index.html`, `src/` | The map page. `src/frames.js` picks the records for a frame; `src/app.js` draws them |
| `HANDOFF.md` | Prompt for Claude Code: goal, settled choices, next steps, open questions |
| `docs/research-brief.md` | Research brief: border treatment, data sources, map law, build design |
| `img/style-preview.png` | Hard borders compared with the proposed soft borders. Drawn before the map was cut at 1947, so ignore its 1950 panel |
| `data/base/cliopatria_south_asia.geojson` | Base layer, 3,435 records. Do not edit by hand |
| `data/derived/` | Made by the scripts: land, sea, rivers, colours, soft-edged shapes (`bands.json`), today's borders and cities |
| `data/curated/records.geojson` | Records the map lays over the base. Ids starting `ps-` are the 125 princely state records, made by `build_princely.py`; `fx-` are 326 corrections and added states, made by `build_history.py`. Edit the scripts, not the rows |
| `data/base/ATTRIBUTION.md` | Licence, citation and list of changes |
| `data/frames.json` | 103 frames with labels and default edge width, plus 17 optional key moments |
| `data/curated/schema.json` | Schema for corrected or added records |
| `data/curated/example_records.geojson` | Two example records without shapes |
| `data/qa/known_issues.csv` | 10 known errors and gaps still open |
| `data/qa/missing_polities.csv` | 42 states absent from the base layer, ranked 1 to 3; 17 have been added |
| `data/qa/coverage_by_frame.csv` | Share of land assigned to a named state on each frame |
| `data/qa/princely_check.csv` | Each princely state's area and its overlap with the 1914 atlas. The expected areas are from background knowledge |
| `data/evidence/ashokan_edicts.csv` | 32 edict sites; coordinates approximate and unverified |
| `scripts/build_base.py` | Rebuilds the base layer from the full Cliopatria file |
| `scripts/build_frames.py`, `build_physical.py`, `build_colours.py` | Rebuild the frame list, land and rivers, and colours |
| `scripts/princely_states.py`, `build_princely.py` | The list of princely states (shapes, dates, sources) and the script that builds them |
| `scripts/build_history.py` | Corrections to the base layer and the added states, with dates, sources and notes. Run it after `build_princely.py` |
| `scripts/build_bands.py` | Works out the soft edges in kilometres. Run it after any change to the base, curated records or frames; takes about a minute |
| `scripts/build_modern.py` | Today's borders and India's main cities |
| `scripts/audit_coverage.py` | Recomputes the coverage table |
| `scripts/make_style_preview.py` | Redraws the style preview. Needs the original base layer for its 1950 panel |

Python packages: pyproj, shapely 2, numpy and scipy. The style preview also needs geopandas, numpy, matplotlib and opencv-python.
Natural Earth files come from https://github.com/nvkelso/natural-earth-vector (`geojson/` folder).
