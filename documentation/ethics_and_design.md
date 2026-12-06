# Part 5. Ethics and Design

**Evidence notebook:** `Ocean_Microplastics_Ethics.ipynb`
**Charts:** `figures/ethics/`

This data is easy to turn into a dramatic but wrong story. Our main ethical duty was to avoid that, and to make every chart readable by everyone who will see it.

---

## 1. Misleading representation

### The traps we found, and what we did instead

| Trap | The misleading version | What we show instead | Evidence |
|---|---|---|---|
| **Mixing different nets in one trend** | Ocean plastic looks 93 times higher than before 2010 | Each net on its own: the older net never rises more than 4 times, the newer net drifts down, and one study using one net for 22 years shows no trend | Ethics chart x1, explanatory Charts 3 to 6 |
| **Dividing by team size** | Pellets per volunteer minute makes solo searchers look 138 times better than teams of 11 or more | Pellets per search, where the real gap is 5 times | Ethics chart x2 |
| **Using the average** | The average ocean water sample is 50 pieces per m³ | The typical sample (median) is 0.011. Only 2.1% of samples reach the average | Explanatory Chart 17 |
| **Comparing oceans that are really studies** | "Pacific beaches are the dirtiest" | Beach values split by study. In the Atlantic alone, two studies report 26 and 21,840 | Explanatory Chart 9 |
| **Same label, different meaning** | A "High" class compared across settings | "High" starts at about 1 in ocean water and 31,600 on beaches, so classes are never compared across settings | EDA Section 6.3 |

### Design rules we followed in every chart

* The title states the finding, and every number in it is calculated by code, with a numbers check table at the end of each notebook.
* Bars start at zero. Log scales are labelled in plain words ("each step is 10 times more").
* Every chart shows how many samples it rests on.
* Settings with different units are never put on one scale.
* Empty areas on maps are left empty, not shown as low pollution.
* We kept results that complicate our story. In Chart 7, small ocean patches explain 68% of the differences, close to the study's 75%, and we say why instead of hiding the bar.
* Uncertain results are labelled as such. The hurricane chart says "a strong hint, not proof".

---

## 2. Accessibility

* **Colour blind safe palette.** We used the Okabe Ito palette throughout. A simulation of the three main types of colour blindness shows our colours stay distinct (ethics chart x3).
* **We found and fixed one problem.** The Part 3 skewness chart used red next to green, which become two similar browns for red or green colour blind readers. We made a colour safe copy with values written on the bars (ethics chart x4). The original file is unchanged.
* **Colour is never the only signal.** Values are written on bars, lines differ by dash and marker shape, and legends sit next to the data.
* **Readable text.** All text colours pass the WCAG AA contrast standard of 4.5 to 1: black titles 21.0, dark grey subtitles 9.7, grey source notes 5.7, white labels on blue bars 5.2.
* **Plain language.** No jargon on charts. "Typical" replaces "median", and "older net" and "newer net" replace the technical net names. Statistical terms appear only in the report's methods.
* **Interactive charts have static copies.** Each interactive chart is also saved as a PNG for print and for readers who cannot use hover.

---

## 3. Privacy

* The files contain **no personal information**. A check of every column found no names, emails, phone numbers or addresses. Nurdle Patrol records only how many volunteers took part.
* Locations are beaches and sampling points, not homes. We report results by site or region, never by individual search.
* **Fairness to named places.** We name industrial sites such as the Texas City dike as pellet hotspots. Their site names point to industry, but our data cannot prove which company or activity caused the pellets, and we say so.

---

## 4. Bias and limits

| Bias | How big it is | What it means |
|---|---|---|
| **Where samples come from** | 71% from the Atlantic, which is 24% of the world's ocean. The Southern Ocean has 27 samples | A "global" picture is mostly the North Atlantic and the US coast |
| **One study dominates** | Law et al. 2010 is 36% of all ocean water samples | Pooled results lean heavily on one survey area |
| **Thin early years** | Each five year period before 2010 rests on 1 to 5 studies | Early values describe a few surveys, not the ocean |
| **Volunteer choices** | Texas went from 71% of searches in 2019 to 7% in 2025, and volunteers choose when to search | Trends and storm effects can reflect who searched, not the beach |
| **What the nets can catch** | Pieces smaller than the mesh are never counted | Low values do not mean no plastic |
| **Freshwater inside a marine dataset** | 1,387 Nurdle Patrol searches are at lakes and rivers | Marked as unknown ocean and kept out of ocean comparisons |

---

## 5. What we can and cannot claim

**We can say**
* The apparent rise in ocean water plastic comes from a change of nets.
* Plastic gathers in the latitudes of the great swirling currents (gyres), within each net.
* Pellet pollution piles up at a small number of Gulf Coast industrial sites.

**We cannot say**
* That ocean plastic is not increasing. Our data cannot measure the increase either way.
* That any specific company caused a hotspot.
* That beaches are getting cleaner.

---

## 6. Alt text for the main charts

| Chart | Alt text |
|---|---|
| 1 | Bar chart of samples in four settings: ocean water 16,987, Nurdle Patrol 10,615, seafloor mud 580, beach sand 406. |
| 2 | Three small charts: ocean plastic rising sharply after 2010, volunteer pellet counts falling after 2019, and Pacific beaches with the highest bar. |
| 3 | Line chart on a log scale. The mixed line rises about 93 times from the late 1980s to 2020 to 2024. The older net line stays low, and the newer net line is high but drifts down after 2010. |
| 4 | Stacked bars by five year period. The older net is 94% to 100% of samples before 2010 and 4% in 2020 to 2024, while the newer net rises to 78%. |
| 5 | Line chart of one study from 1987 to 2008. The typical value stays between 0 and 0.007 pieces per m³ with no upward trend. |
| 6 | Three bars: newer net reads 24.2 times higher when all samples are mixed, 2.7 times in the same areas years apart, and 1.1 times in the same areas in the same year. |
| 7 | Bars showing how much each fact explains: study 75%, small ocean patch 68%, tool 65%, year 31%, ocean 2%. |
| 10 | Two bar charts by latitude band. For both nets the highest bar is in a 20 to 40 degree band. For the newer net, 20 to 40 degrees north is 3.3 times any other band. |
| 11 | Paired bars. Searches finding more than 1,000 pellets are 0.6% of searches but hold 81% of all pellets. |
| 12 | Map of the United States with dots for search sites. The largest, darkest orange dots cluster on the Texas and Louisiana coast, where 25 of the 29 worst sites are. |
| 14 | Paired bars for six hurricanes. In every case the typical pellet count in the 30 days after landfall is higher than in the 30 days before. |
| 16 | Paired bars comparing share of samples with share of ocean area. The Atlantic has 71% of samples but 24% of the area. The Southern Ocean has 0.1% of samples. |
| 17 | Two bars. The average ocean water sample is 50 pieces per m³, while the typical sample is 0.011, too small to see. |
