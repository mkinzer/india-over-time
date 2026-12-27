# India over time

Interactive map of who controlled what from Afghanistan to Sri Lanka, every 25 years from 600 BCE to 1925, ending in 1947.
Users can play it as a time-lapse, pause on any frame and zoom in.

**Run it:** `python -m http.server 8733` in this folder, then open http://localhost:8733. Opening `index.html` directly won't work.
**Test it:** `node --test test/`

Start with `HANDOFF.md`. The reasoning is in `docs/research-brief.md`.

| File | What it is |
|---|---|
| `index.html`, `src/` | The map page. `src/frames.js` picks the records for a frame; `src/app.js` draws them |
| `HANDOFF.md` | Prompt for Claude Code: goal, settled choices, next steps, open questions |
| `docs/research-brief.md` | Research brief: border treatment, data sources, map law, build design |
| `img/style-preview.png` | Hard borders compared with the proposed soft borders. Drawn before the map was cut at 1947, so ignore its 1950 panel |
| `data/base/cliopatria_south_asia.geojson` | Base layer, 3,435 records. Do not edit by hand |
| `data/derived/` | Land, sea, rivers and colours, made by the scripts |
| `data/curated/records.geojson` | Corrections the map loads. Empty so far |
| `data/base/ATTRIBUTION.md` | Licence, citation and list of changes |
| `data/frames.json` | 103 frames with labels and default edge width, plus 17 optional key moments |
| `data/curated/schema.json` | Schema for corrected or added records |
| `data/curated/example_records.geojson` | Two example records without shapes |
| `data/qa/known_issues.csv` | 26 errors found in the base layer, with fixes |
| `data/qa/missing_polities.csv` | 42 states absent from the base layer, ranked 1 to 3 |
| `data/qa/coverage_by_frame.csv` | Share of land assigned to a named state on each frame |
| `data/evidence/ashokan_edicts.csv` | 32 edict sites; coordinates approximate and unverified |
| `scripts/build_base.py` | Rebuilds the base layer from the full Cliopatria file |
| `scripts/build_frames.py`, `build_physical.py`, `build_colours.py` | Rebuild the frame list, land and rivers, and colours |
| `scripts/audit_coverage.py` | Recomputes the coverage table |
| `scripts/make_style_preview.py` | Redraws the style preview. Needs the original base layer for its 1950 panel |

Python packages: pyproj and shapely 2. The style preview also needs geopandas, numpy, matplotlib and opencv-python.
Natural Earth files come from https://github.com/nvkelso/natural-earth-vector (`geojson/` folder).
