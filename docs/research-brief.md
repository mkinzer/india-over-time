# India over time: research and build brief

21 December 2026

> **Update, 27 December 2026.** Michael settled two points. The map now ends in 1947, on the eve of independence, and it includes
> Afghanistan. The brief below is as first written, so its counts (106 frames, 2,786 records), its range to 2025 and its
> coverage figures are out of date. Current ones are in `README.md` and `data/qa/`.

## Bottom line

An open dataset already covers all 106 frames, so the build can start now. Correcting the history is the bigger job.

- **Base data:** [Cliopatria](https://github.com/Seshat-Global-History-Databank/cliopatria), a peer-reviewed dataset that anyone can reuse with credit. I clipped it to South Asia: 2,786 records, about 340 KB compressed.
- **Borders:** edges fade in early frames and sharpen as surveys arrive. One short note on the opening screen replaces repeated caveats.
- **Biggest gap:** British India is one solid block. In 1901 the native states held 38.5% of the Indian Empire’s area.
- **Range:** 600 BCE to 2025.

### Decisions for you

The defaults below let the build start. Each can be changed later, though the first should be settled before anything is published.

| Decision | Default I used | Why it matters |
| --- | --- | --- |
| Disputed modern borders | Show who holds each side and hatch the disputed zones | This does not match Survey of India maps, and Indian law penalises maps of India that don’t. See “Modern borders and Indian map law”. |
| Area covered | The whole subcontinent: India, Pakistan, Bangladesh, Nepal, Bhutan and Sri Lanka | Most historical states cross today’s borders. The title may need “subcontinent” in it. |
| Corrections before launch | Known errors and 13 top-priority missing states first, princely states second | Launching on the raw data would show visible mistakes. |
| Kinds of control | Three: direct, subordinate, contested | More levels would be truer for some periods but harder to read in a time-lapse. |

## Showing borders without over-claiming

Put the uncertainty in the drawing, not in the captions. Two things vary: how firmly an edge is known, and what kind of control lay behind it.

### What the scholarship argues

- **Networks, not blocks.** Monica L. Smith (2005) argues that [ancient states are better modelled as networks](https://graph.architexturez.net/doc/10-1111/j-1467-8306-2005-00489-x) than as bounded territories. She compares the Inka, Mauryan and Sasanian cases.
- **Edicts show reach, not always rule.** Namita Sugandhi (2008) surveyed the area around the Nittur and Udegolam edicts and [found little evidence of direct Mauryan control](https://www.cambridge.org/core/product/536EE64A200503C4AFAD795EC0A8B83F/core-reader).
- **Royal power thinned with distance, but how much is disputed.** Burton Stein’s “segmentary state” gave the Cholas mostly ritual authority beyond their core. Hermann Kulke and B. D. Chattopadhyaya answered with an [integrative model](https://www.shivajicollege.ac.in/sPanel/uploads/econtent/fab9ed96d857427e1361e58769465c09.pdf) of states built up from local societies.
- **Territory still matters.** Michael E. Smith (2017) defends asking [whether an empire existed and how it was bounded](https://www.sociostudies.org/journal/articles/939254/). A pure network map would also be hard to read in a time-lapse.

### Rulers drew these distinctions themselves

Two-tone control isn’t a modern apology. It follows the inscriptions:

- [Ashoka’s Rock Edict II](https://www.livius.org/sources/content/ashoka-s-rock-edicts/) separates his own domain from the peoples beyond his borders, naming the Cholas, Pandyas, Satiyaputras and Keralaputras.
- [Samudragupta’s Allahabad inscription](https://epgp.inflibnet.ac.in/epgpdata/uploads/epgp_content/S000829IC/P001689/M022047/ET/1504072712P08-M33-AllahabadPillarInscriptionofSamudragupta-ET.pdf) separates northern kings he wiped out, southern kings he captured and reinstated, and frontier kingdoms that paid tribute.
- British paramountcy over the princely states is the same distinction in legal form.

### Recommended treatment

The first two panels use the same Mauryan data. The next two show borders firming up over time. The shapes are the uncorrected dataset, so they still contain errors.

![Four maps comparing a hard-edged Mauryan empire with soft-edged versions for 250 BCE and 1600, and firm lines for 1950](../img/style-preview.png)

| On the map | What it means | When |
| --- | --- | --- |
| Soft edge, wide to narrow | Control faded out somewhere here | Wide to about 1200, medium to 1775, narrow to 1875 |
| Firm line | Fixed by survey or treaty | From about 1875, or earlier where documented |
| Full colour | Ruled directly | Every period |
| Paler tint of the overlord’s colour | Own ruler, but owed tribute or allegiance | Every period, including princely states |
| Stripes of both colours | Contested, or claimed by more than one state | Every period, including Kashmir today |
| Plain land | People and local powers, but no state this map can place | Mostly early frames |

The period cut-offs are defaults, and any single record can override them. Blur is a sound choice: a [replication study](https://ica-abs.copernicus.org/articles/1/194/2019/ica-abs-1-194-2019.pdf) of MacEachren and colleagues (2012) names fuzziness as a highly intuitive sign of uncertainty.

### The note, shown once

> Before modern surveys, most rulers held towns, routes and revenues rather than lines on a map. Colours fade where their control did, and borders sharpen as surveys and treaties fix them. Plain land was lived in and governed locally, but no state can be placed there with confidence.

Tapping a state then gives one sentence, one of three labels (well documented, reconstructed, debated) and a source. Dates read “c. 250 BCE” until 1775.

### What to leave out

- Disclaimers on every frame, and numeric confidence scores.
- Borders that slide smoothly between frames. That invents a steady expansion; a cross-fade doesn’t.
- Modern borders as a backdrop. Use coast, rivers, relief and towns, with today’s borders as an optional overlay.
- Colours or period names based on religion, which would bring back the old Hindu, Muslim and British periodisation.

## Boundary data

Cliopatria is the right base, but it needs corrections and a second source for princely states. I downloaded it and tested every 25-year step.

*Chart in the online brief: Over half the frames leave a third or more of the land without a recorded ruler (My calculation from Cliopatria (November 2026 copy). Region: India, Pakistan, Bangladesh, Nepal, Bhutan, Sri Lanka.) Figures: `data/qa/coverage_by_frame.csv`.*

The blanks are partly real history and partly missing states. The dataset drops most states under [5,000 sq km or 50 years](https://pmc.ncbi.nlm.nih.gov/articles/PMC11822181/), but several large kingdoms are absent too.

### Sources compared

| Source | Licence | Use it for |
| --- | --- | --- |
| [Cliopatria](https://github.com/Seshat-Global-History-Databank/cliopatria) | CC BY 4.0 | The base layer. Reuse is fine with credit and a note of changes. |
| [India State Story](https://www.indiastatestory.in/datadownloads) | Not stated on its page | Best lead for princely states and provinces. I couldn’t open the files to see whether they contain shapes. |
| Imperial Gazetteer atlases, 1909 and 1931 ([Digital South Asia Library](https://dsal.uchicago.edu/maps)) | Probably public domain† | Tracing princely states if the source above has no shapes. |
| [OpenHistoricalMap](https://wiki.openstreetmap.org/wiki/OpenHistoricalMap/License) | CC0 by default | Filling individual gaps. A contributor says its [India coverage is thin](https://community.openstreetmap.org/t/indias-history-on-openhistoricalmap/124585). |
| Natural Earth | Public domain | Coast, rivers and disputed zones. It also has an India-viewpoint version. |
| Schwartzberg, *A Historical Atlas of South Asia* | [Written permission required](https://timelinesouthasianhistory.hsites.harvard.edu/copyright.md) | Checking our borders against. Don’t trace it. |
| [historical-basemaps](https://github.com/aourednik/historical-basemaps) | GPL-3.0 | Nothing directly: it lumps areas as “Hindu kingdoms”. Its border-precision field is worth copying. |

### Errors I found

The package lists 20 problems. These would be the most visible:

- **Mahajanapadas:** all 16 are near-identical blobs of about 5,000 sq km. They’re placeholders, not territories.
- **325 BCE:** Alexander’s empire is labelled “Ptolemaic Kingdom”.
- **250 BCE:** Kandahar, which has Ashokan edicts, falls about 100 km outside the Mauryan border.
- **1325:** the Khaljis still rule Delhi, five years after the Tughlaqs replaced them.†
- **1600:** Gorkha fills all of Nepal, though it was then one small hill state.†
- **1700:** the Marathas are missing altogether.
- **1800 to 1925:** Hyderabad, Mysore and other allied states are drawn as British territory.
- **1950:** Bhutan spills across Arunachal Pradesh, and Sikkim is already part of India.†

### States missing entirely

I searched for 38 states by name and found none of them. The 13 to add first are the Ahoms, Gujarat, Malwa, the Gajapatis, Mewar, Marwar, Amber, the Vengi Chalukyas, the Western Gangas, the Hindu Shahis, Travancore, Kandy and Sikkim.

† From background knowledge, not checked in this research.

## Timeline

Store each state with start and end years, then sample every 25 years. That makes it free to add frames between steps or change the interval later.

- **Frames:** 106, from 600 BCE to 2025. There is no year zero, so 25 BCE is followed by 1 CE.
- **Pace:** at 0.7 seconds a frame, the full run takes about 74 seconds. Offer half speed and double speed.
- **Key moments:** 25-year steps skip some famous turning points. The 1525 frame shows the Lodis, a year before Panipat. Nothing falls between 1925 and 1950. I listed 21 optional markers for the scrubber, such as 1757, 1858, 1947 and 1971.

### Where 25 years is finer than the evidence

- **Before about 325 BCE,** dates hang on the Buddha’s death. Proposals run from [about 486 to 368 BCE](https://buddhism.lib.ntu.edu.tw/FULLTEXT/JR-MISC/misc115791.htm), a spread of nearly five frames, and they [move the kings of Magadha and Kosala with them](https://www.cambridge.org/core/journals/bulletin-of-the-school-of-oriental-and-african-studies/article/new-publication1-on-the-date-and-historiography-of-the-buddhas-decease-nirvana-a-review-article/ADE91BA2B487D2616ADFDFCA94C6B642). Let these frames change slowly and label the Magadhan dynasties “debated”.
- **The early Satavahanas** are placed at either [about 225 BCE or about 70 BCE](https://ora.ox.ac.uk/objects/uuid:4ea809eb-b04d-4767-8bab-94ca294ed136/files/rh989r491p). Cliopatria uses the early date, which affects seven frames.

Switching chronologies on the map would be the pedantic option. Pick one, and let the tap-through text name the alternative.

## Modern borders and Indian map law

The 1950 to 2025 frames carry legal risk in India, so choose their treatment before publishing. This is background, not legal advice.

- **The law:** since 1990, [section 2(2) of the Criminal Law Amendment Act, 1961](https://www.uppolice.gov.in/Site-Content/uploaded-content/pdf/cl_amendment_act_1961.pdf) has covered anyone who publishes a map of India that doesn’t conform to Survey of India maps. The penalty is up to six months in prison, a fine or both. Courts can act only on a [complaint by the government](https://www.casemine.com/act/in/5a979daf4a93263ca60b7264).
- **Current guidance:** the national [geospatial guidelines](https://onlinemaps.surveyofindia.gov.in/GeospatialGuidelines.aspx) (paragraph 8, xiii) make Survey of India maps or digital boundaries the standard for political maps. They say this data must be free to download and display.
- **What our data shows:** Cliopatria draws who actually holds the ground. Gilgit and Muzaffarabad sit in Pakistan and Aksai Chin in China, so it doesn’t conform.

| Option | Strength | Cost |
| --- | --- | --- |
| Show control and hatch the disputes (default) | Most consistent with the rest of the map, which asks who controlled what | Doesn’t conform to the Indian standard |
| Use the Survey of India outline from 1950 | Conforms to the Indian standard | Misstates control, and other countries dispute it |
| End the time-lapse at 1947 | Avoids most of the problem | Loses Partition’s aftermath, 1971 and the present |

I haven’t found how the law treats clearly historical maps, or a site hosted abroad. Both matter if you publish or live in India, so they’re worth a lawyer’s quick answer.

## Build design

A static site on GitHub Pages is enough. The whole dataset is about 340 KB compressed, so it needs no server and no map tiles.

- **Map library:** MapLibre GL JS, which is open source and handles zooming well. It uses the Mercator projection, which draws Kashmir about 1.5 times too large by area compared with the far south. D3 would fix that but make zooming harder.
- **Two data layers:** an untouched base layer from Cliopatria, and our corrections on top. Corrections win where they overlap, so updates to Cliopatria won’t erase our work.
- **Soft edges:** work them out once, in kilometres, when the site is built. If the blur were set in screen pixels, zooming in would make a vague border look exact.
- **Zoom limit:** stop at regional scale for early frames. Rivers, relief and towns can carry more detail than the political layer.
- **Playback:** play, pause, scrub and step with the arrow keys. Cross-fade between frames, and never auto-play for people who prefer reduced motion.
- **Colour:** each state keeps one colour for its whole life, and subordinates take a tint of their overlord’s.

### Suggested order

1. Working map with the raw base layer, slider, playback and zoom.
2. Soft edges, the opening note and the tap-through panel.
3. The 20 known errors and 13 priority states, each with a source.
4. Princely states as subordinates, 1800 to 1947.
5. The other 25 missing states, then an optional evidence layer. The package has 32 Ashokan edict sites as a start.

## Confidence and gaps

- **Strong:** the coverage figures and most listed data errors. I computed them from the dataset itself, and a second run on the clipped file matched to within 0.1 points.
- **Moderate:** the scholarship. I read summaries, abstracts and search excerpts, not the full books and articles.
- **Weak until checked:** the dates for missing states, the key-moment dates and the edict coordinates. They come from background knowledge and are marked unverified in the files.
- **Not done:** the India State Story files on Harvard Dataverse didn’t open here. I also didn’t compare any border with Schwartzberg’s atlas.

## Sources

**Opened or used directly**

- [Cliopatria repository](https://github.com/Seshat-Global-History-Databank/cliopatria) and [the paper describing it](https://pmc.ncbi.nlm.nih.gov/articles/PMC11822181/) (Bennett and others, 2025; first part read)
- [historical-basemaps repository](https://github.com/aourednik/historical-basemaps)
- [Natural Earth data](https://github.com/nvkelso/natural-earth-vector)
- [Sugandhi 2008, *Antiquity* Project Gallery](https://www.cambridge.org/core/product/536EE64A200503C4AFAD795EC0A8B83F/core-reader)
- [Allahabad pillar inscription, teaching module](https://epgp.inflibnet.ac.in/epgpdata/uploads/epgp_content/S000829IC/P001689/M022047/ET/1504072712P08-M33-AllahabadPillarInscriptionofSamudragupta-ET.pdf)
- [Survey of India, geospatial guidelines](https://onlinemaps.surveyofindia.gov.in/GeospatialGuidelines.aspx)
- [India State Story, downloads page](https://www.indiastatestory.in/datadownloads)

**Read only as search excerpts**

- [Smith 2005 abstract](https://graph.architexturez.net/doc/10-1111/j-1467-8306-2005-00489-x) and [Smith 2017](https://www.sociostudies.org/journal/articles/939254/)
- [Kulke on ritual sovereignty and Stein](https://fid4sa-repository.ub.uni-heidelberg.de/4029/1/Ritual%20Sovereignty%20and%20Ritual%20Policy.pdf) and the [Delhi University unit on early medieval models](https://www.shivajicollege.ac.in/sPanel/uploads/econtent/fab9ed96d857427e1361e58769465c09.pdf)
- [Ashoka’s rock edicts, Dhammika translation](https://www.livius.org/sources/content/ashoka-s-rock-edicts/)
- [Dates of the Buddha compared](https://buddhism.lib.ntu.edu.tw/FULLTEXT/JR-MISC/misc115791.htm)
- [Bhandare on Satavahana chronology](https://ora.ox.ac.uk/objects/uuid:4ea809eb-b04d-4767-8bab-94ca294ed136/files/rh989r491p)
- [Native states’ share of area, 1901](https://icvtesting.nvli.in/system/files/digitalFilesICWeb/cslrepository/5008/AS-001247.pdf)
- [Criminal Law Amendment Act, 1961](https://www.uppolice.gov.in/Site-Content/uploaded-content/pdf/cl_amendment_act_1961.pdf)
- [Fuzziness as a sign of uncertainty](https://ica-abs.copernicus.org/articles/1/194/2019/ica-abs-1-194-2019.pdf)
- [OpenHistoricalMap licence](https://wiki.openstreetmap.org/wiki/OpenHistoricalMap/License)
- [Schwartzberg atlas copyright note](https://timelinesouthasianhistory.hsites.harvard.edu/copyright.md)
