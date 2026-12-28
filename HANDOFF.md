> **Original handoff, kept for reference.** Steps 1, 2 and 4 are done. The map now ends in 1947 and includes Afghanistan, so the frame count and
> the 2025 end date below are out of date. `CLAUDE.md` has the current state.

# Handoff prompt

Continuing a project from a Claude chat.

**Goal:** build a static, interactive map showing who controlled which parts of the Indian subcontinent every 25 years
from 600 BCE to 2025, with a time-lapse that can be paused at any frame and zoomed.

**Files:** see README.md.

**Done so far**
- Tested open boundary datasets; clipped Cliopatria (CC BY 4.0) to South Asia.
- Measured coverage on all 106 frames; listed 20 errors and 38 missing states.
- Designed and mocked up a way to show uncertain borders (`img/style-preview.png`).
- Researched map law, licences and chronology problems (`docs/research-brief.md`).

**Keep**
- Data model: records have start and end years; frames are sampled from them. Never store one file per frame.
- Base layer stays untouched. Corrections go in `data/curated/` using the schema and win over base records.
- Filter out `aggregate: true` records: they duplicate their members.
- Three kinds of control: direct, subordinate (paler tint of the overlord), contested (stripes).
- Edge softness is computed at build time in kilometres, never in screen pixels. Coasts stay crisp:
  blur the polity mask and divide by the same blur of the land mask (see `make_style_preview.py`).
- Cross-fade between frames. Do not morph shapes.
- One short note on the opening screen, then details on tap. No repeated disclaimers.
- No modern borders on historical frames by default. No colours or period names based on religion.
- MapLibre GL JS on GitHub Pages. The base layer is about 340 KB compressed, so no server or tiles.
- Rejected: historical-basemaps (GPL-3.0, vague labels); tracing Schwartzberg's atlas (needs written permission).

**Next**
1. Build a working map from the base layer: 106-frame slider, play, pause, step, zoom, tap for name and dates.
   Load both GeoJSON files once and filter by year. Use two fill layers and swap opacity for the cross-fade.
2. Add soft edges, the opening note and the details panel.
3. Work through `known_issues.csv` (high priority first) and the 13 priority-1 rows of `missing_polities.csv`.
   Dates marked background or unverified need a source before they go live. Ask Michael about contested calls.
4. Open https://doi.org/10.7910/DVN/2ES4C1 (India State Story, princely states). Check whether it has polygons and what
   the licence allows. If it has no shapes, trace the 1909 Imperial Gazetteer atlas. Add princely states as
   subordinate, 1800-1947.
5. Add the remaining missing states, then the optional evidence layer.

**Open questions for Michael**
- Disputed modern borders: control plus hatching (default), the Survey of India outline, or stop at 1947?
  Settle this before publishing. See "Modern borders and Indian map law" in the brief.
- Title: "India" or "the Indian subcontinent"?
- Where should it live: its own GitHub repository, or beside the Great Books site?

First, write a CLAUDE.md from the above. If git is installed and this folder isn't a repo yet, initialize one and
commit. Then do step 1.
