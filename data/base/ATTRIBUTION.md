# Attribution

`cliopatria_south_asia.geojson` is adapted from **Cliopatria** (Seshat Global History Databank), CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Repository copy with last commit 24 November 2026.

Cite: Bennett, J.S., Mutch, E., Tollefson, A. et al. Cliopatria - A geospatial database of world-wide political
entities from 3400BCE to 2024CE. Scientific Data 12, 247 (2025). https://doi.org/10.1038/s41597-025-04516-9

**Changes made:** clipped to 56-101E, 3-42N; records ending before 600 BCE or starting after 1947 removed; outlines simplified (0.02 degrees)
and rounded to 3 decimals; fields renamed; `id`, `polity`, `aggregate`, `spanFrom`, `spanTo`, `region`, `km2` and `label` added. No historical content was changed.

The live site must show this credit, the licence link and a note that changes were made. They are behind the Sources link at the bottom of the page.
Soft edges (`data/derived/bands.json`) are worked out from these outlines and the princely states below.

## Princely states (`data/curated/records.geojson`)
- **OpenHistoricalMap**, https://www.openhistoricalmap.org/, CC0. Relation numbers are in `scripts/princely_states.py`. Fetched 27 December 2026.
- **DataMeet India community**, 2011 district shapes, https://github.com/datameet/maps (`Districts/Census_2011`). The repository states CC BY 4.0
  and the districts folder CC BY 2.5 India; both need credit. Changes: districts merged into states, simplified.
- **C. Joppen, *Historical Atlas of India* (1914)**, plate 33, public domain, traced in https://github.com/amananandrai/historical-atlas-of-india.
  Tracing: MIT License, Copyright (c) 2026 Aman Anand Rai. The full licence text is in `LICENSE-atlas-tracings.txt`.
- Dates: the Wikipedia page, or the *Encyclopaedia Britannica* (1911) article on Wikisource, listed on each record.

## Corrections and added states (ids starting `fx-`)
Made by `scripts/build_history.py` from Cliopatria rows (copied and cut), OpenHistoricalMap, DataMeet 2011 districts, Natural Earth provinces
(Afghanistan, Pakistan, Nepal, Sri Lanka) and the tracings of Joppen's atlas for 1398 and 1525 (same licence as above).
Some shapes are circles or simple hand-drawn areas; `Outline:` in each record's sources says which source was used.

Coast, rivers, today's borders and cities (`data/derived/`): Natural Earth (public domain). Map library (`vendor/maplibre/`): MapLibre GL JS 6.23.1, BSD-3-Clause.
