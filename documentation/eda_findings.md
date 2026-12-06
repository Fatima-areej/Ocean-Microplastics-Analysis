# EDA Findings Log

This is a running record of what the exploratory analysis found. Each finding lists its evidence and its status, so the report and presentation only use results we have actually checked.

**Notebook:** `Ocean_Microplastics_EDA.ipynb`
**Charts:** `figures/eda/`

**Status key**
* **Confirmed** means the chart and numbers clearly support it.
* **Needs care** means it holds but comes with caveats we must state.
* **Rejected** means the data did not support it.
* **To test** means it is a lead that a later section will check.

---

## Section 1. What do we have?

| # | Finding | Evidence | Status |
|---|---|---|---|
| 1.1 | Ocean water and Nurdle Patrol make up 96% of the data. Sediment (580) and Beach (406) are small. | Samples per setting chart, overview table | Confirmed |
| 1.2 | A few studies dominate. Law et al. 2010 alone is 36% of ocean water samples, and two papers make up half. One study is 51% of Beach. | Top studies chart, dominance table | Confirmed |
| 1.3 | The settings cover different time windows. Ocean water spans 1972 to 2024, while Nurdle Patrol (2018 to 2026), Sediment and Beach (2015 to 2022) are recent. Early ocean water years are thin. | Samples per year chart, decade table | Confirmed |
| 1.4 | Coverage is very uneven. The Atlantic holds about two thirds of all samples and the Southern Ocean only 27. Country is never recorded for ocean water. | Sample map, ocean and latitude tables | Confirmed |
| 1.5 | Nurdle Patrol is centred on Texas (40% of its samples) and includes 1,387 freshwater samples from the Great Lakes and nearby rivers, which is why their ocean is unknown. | State table, site names | Confirmed |

**What this means for later sections**
* Trends must weight studies fairly, using the study month summary.
* Every chart shows sample counts.
* Geography is grouped by ocean or latitude band, never by country.
* Beach and Sediment results are supporting evidence only.
* Nurdle Patrol freshwater sites should be labelled or analysed separately.

**For the ethics and limitations section:** study dominance, Atlantic and US coverage bias, thin early years, and freshwater sites inside a marine dataset.

---

## Section 2. What do the values look like?

| # | Finding | Evidence | Status |
|---|---|---|---|
| 2.1 | Values span up to 8 orders of magnitude. The ocean water mean is about 4,600 times its median, so medians and log scales are required. | Raw versus log chart, summary table | Confirmed |
| 2.2 | Ocean water is several method distributions stacked together. Typical non zero values range from about 0.02 (Neuston net) to about 6 (pump) pieces per m³. Several methods come from a single study, so method and study cannot always be separated. | Method histograms, method table | Confirmed |
| 2.3 | Zeros mean different things in different studies. The zero share ranges from 0% to 61% by study, and the water checked per sample ranges from about 1 m³ to about 1,500 m³. The link between the two is weak (correlation minus 0.33). | Zero share chart, resolution scatter | Needs care |
| 2.4 | The highest ocean water values all come from very fine mesh studies (0.02 to 0.075 mm), so they are real measurements. Medians do not follow mesh size neatly, because mesh is tangled with study and method. | Top values table, mesh box plot | Needs care |
| 2.5 | Nurdle Patrol follows a consistent protocol (74% of searches last 10 minutes, 64% by one volunteer). Counts show only mild rounding. Timestamps hold the date only, with no real time of day. | Recording charts, rounding check | Confirmed |
| 2.6 | Nurdle pellets are extremely concentrated. 62 searches (0.6%) hold 81% of all pellets counted. The biggest hauls come from industrial sites such as rail lines, a barge canal, the Texas City dike and port areas. | Top counts table, site name check | Confirmed (the industrial link is a pointer, not proof) |

**For the ethics and limitations section:** zeros are not comparable across studies, method and study are inseparable for several methods, means would badly mislead, and Nurdle Patrol has no usable time of day.

---

## Section 3. Does how you measure matter?

| # | Finding | Evidence | Status |
|---|---|---|---|
| 3.1 | Method and study are tangled. 12 of the 18 largest studies used a single method, and 11 of 17 methods come from only one study. Only Manta and Neuston nets are used widely. | Study by method heatmap | Confirmed |
| 3.2 | Who measured explains far more than which ocean. Study alone explains 75% of the variation in log concentration, method 65%, year 31%, ocean basin 2%. Inside studies, local place explains the most (41%). | Lollipop chart of explained variation | Confirmed (association, not cause) |
| 3.3 | The Manta versus Neuston gap is mostly about where and when. Pooled, Manta reads 24 times higher. In 18 grid cells sampled by both nets in the same year, the typical ratio is about 1.1. Gaps grow when the nets were used years apart. | Bar chart of the gap in three comparisons, table of 45 overlap cells | Confirmed |
| 3.4 | Sample volume alone can create a 30 times gap. In Kanhai et al. 2018 (Arctic), the CTD bottle reports in steps of 21 and the pump in steps of 0.5 at the same 8 m depth. Within the CTD, depth shows no clear pattern, so an apparent rise with depth is really a change of tool. | Bar charts by tool and by depth, value steps | Confirmed (single study) |

**Correction to an earlier remark.** The early look suggested Arctic values rise with depth. That was a change of tool, not of depth.

**For the ethics and limitations section:** method comparisons are usually study comparisons in disguise, sample volume sets what a tool can report, and pooled comparisons across tools or studies can be wrong by factors of 20 to 2,000.

---

## Section 4. Is plastic in the ocean increasing?

| # | Finding | Evidence | Status |
|---|---|---|---|
| 4.1 | Pooled, the ocean water median rises about 90 times, from 0.002 to 0.004 pieces per m³ before 2010 to 0.25 in 2020 to 2024. Before 2010 each period rests on only 1 to 5 studies. | Line chart with sample count bars | Confirmed (as a description of the pooled data) |
| 4.2 | The tools changed at the same moment. Neuston nets were 94% to 100% of samples before 2010 and 4% in 2020 to 2024, while Manta nets rose to 78%. | 100% stacked bar chart | Confirmed |
| 4.3 | Within each tool the rise mostly disappears. Neuston rises a few times at most, Manta falls. The pooled rise is a Simpson's paradox caused by the switch in tools. | Line chart, pooled versus each net | Confirmed |
| 4.4 | The jump survives when every study month is weighted equally, so it is not caused by one giant study. | Line chart, raw versus Part 3 summary | Confirmed |
| 4.5 | Law et al. 2010, with the same net, mesh and area for over twenty years (6,135 samples), shows no trend. Correlation with year is minus 0.02 and the zero share stays steady. | Line chart with percentile band, zero share line | Confirmed |
| 4.6 | In 8 of 10 studies that ran four years or more, the trend is flat or falling. The strongest rise (Goldstein et al. 2013) comes from a study that switched nets. Law et al. 2014 rises only through a jump in its final year. | Bar chart of correlations | Confirmed (rough guide, sampling places vary by year) |

**Key framing.** This does not show that plastic pollution is not growing. It shows that these data, gathered with changing tools, cannot measure that growth.

**For the ethics and limitations section:** the pooled trend is exactly the misleading chart a careless report would publish, early periods rest on one to five studies, and the absence of a trend in a 0.335 mm net does not rule out growth in smaller particles.

---

## Section 5. Place, season and hotspots

| # | Finding | Evidence | Status |
|---|---|---|---|
| 5.1 | Within each net, the subtropical gyre latitudes (20 to 40 degrees) have the highest values. For Manta nets, 20 to 40 degrees north has a median of 0.93 pieces per m³ (1,630 samples, 16 studies), over three times any other band. | Bar charts by latitude band, per net | Confirmed (northern band includes the Mediterranean) |
| 5.2 | Nurdle Patrol has a real summer dip. Under controlled conditions (Texas, one volunteer, 10 minutes, 3,053 searches) July is lowest at 7 pellets and September and October highest at 30. | Line chart, year by month heatmap | Confirmed (about two to four times, not six) |
| 5.3 | The Nurdle Patrol decline is partly the programme changing. Texas went from 71% of searches (2019) to 7% (2025) and solo searches from 84% to about 50 to 60%. But the controlled Texas line also fell from 32 to about 8 to 10 before partly recovering. | Two panel line chart, state table | Needs care |
| 5.4 | Bigger teams find fewer pellets in total (15 alone, 3 for six or more), so pellets per volunteer minute exaggerates the gap more than a hundred times. | Bar charts by team size | Confirmed |
| 5.5 | Hotspots cluster around Galveston Bay and the Texas and Louisiana industrial coast. The Texas City dike has a median of 16,135 pellets per search. | Interactive hotspot map, top sites table | Confirmed |
| 5.6 | After all six Gulf hurricanes checked (Hanna, Laura, Ida, Nicholas, Beryl, Francine), median pellets per search were higher in the 30 days after landfall, mostly two to three times. Landfall dates come from NOAA and National Weather Service records. | Grouped bar chart, storm table | Needs care (small samples, volunteers choose when to search) |

**Correction to an earlier remark.** Texas does not have the most pellets per search. New York, Louisiana, South Carolina and Oregon are higher (states with 100+ searches, checked again in the explanatory notebook). Texas does have far more than Florida, Alabama, California and the other states the programme expanded into.

**For the ethics and limitations section:** per volunteer minute rates mislead across team sizes, a citizen science programme whose reach changes cannot measure trends, and volunteers choosing when to search can bias storm comparisons.

---

## Section 6. Structure, classes and coverage

| # | Finding | Evidence | Status |
|---|---|---|---|
| 6.1 | Year, mesh size and sample depth moved together (mesh vs year minus 0.68, depth vs year 0.43). Concentration correlates with year (0.43) and mesh (minus 0.42) about equally, so their effects cannot be separated. Month correlates with nothing. | Spearman correlation heatmap | Confirmed |
| 6.2 | The Part 3 PCA captures sampling era and tool, not pollution. PC1 (27%) lines up with year (minus 0.69), mesh (0.73) and concentration (minus 0.62), and its median falls from 2.38 in the 1970s to minus 0.77 in the 2020s. PC2 (16%) is latitude (0.83). | PCA scatter coloured by method, correlation table | Confirmed |
| 6.3 | Concentration classes are separate number bins for each setting. The cut off for High is about 1 in ocean water, 41 in Nurdle Patrol, 155 in sediment and 31,600 on beaches. Very Low means zero in ocean water and Nurdle Patrol. | Bar chart of High cut offs, stacked bar of class shares, class range table | Confirmed |
| 6.4 | Sediment and Beach repeat the protocol lesson. Sediment medians range from about 5 (stainless steel corer) to 576 (metal spoon) pieces per kg. Beach study medians range from 0 to 21,840, and each ocean is mostly one or two studies. | Box plots by tool and by study, ocean tables | Confirmed (small samples) |
| 6.5 | Before 2010 only the Atlantic (about 6,100 samples) and Pacific (about 2,400) are covered, and the Pacific has only 72 samples from the 1970s to the 1990s. The Indian, Arctic and Southern Oceans start in 2010, and the Southern Ocean has 27 samples in total. Possible replicates are 14% of Beach, and about 10% of ocean water values are flagged as extreme. | Ocean by decade heatmap, quality flag table | Confirmed |

**For the ethics and limitations section:** PC1 must not be presented as a pollution score, class labels must not be compared across settings, "global" trends really describe the North Atlantic and parts of the Pacific, and empty areas on maps must be shown as missing rather than low.

---

## Leads still to test

| Lead | Where it gets tested | Current status |
|---|---|---|
| The apparent rise in ocean water concentration after 2010 mostly reflects a switch from Neuston nets to Manta nets, and the real rate of increase cannot be established from this data | Section 4 | **Confirmed** (see 4.2 to 4.6) |
| Differences between studies and sampling protocols explain more of the variation than place or time | Section 3 | **Confirmed** (see 3.2 and 3.3) |
| Nurdle Patrol finds fewer pellets in summer, in most years | Section 5 | **Confirmed** (about two to four times under controlled conditions) |
| The drop in Nurdle Patrol numbers from 2019 onwards reflects who takes part rather than cleaner beaches | Section 5 | **Partly confirmed** (Texas alone also fell) |
| Nurdle hotspots cluster around industrial and shipping sites on the Gulf Coast | Section 5 | **Confirmed** |

---

## Deeper questions planned for the next sections

**Section 3. Does how you measure matter?**
* How much of the variation in ocean water is explained by study, by method, by mesh, by year and by ocean? A variance comparison tells us which matters most.
* Natural experiment. Where two different methods sampled the same area in the same years, do they still disagree?
* Does concentration fall with depth inside studies that sampled several depths?

**Section 4. Is plastic in the ocean increasing?**
* Naive trend versus the trend with each study month weighted equally versus the trend within each method.
* Law et al. 2010 sampled the same North Atlantic area every year from 1986 to 2008. Does a trend appear inside that single, consistent study?
* Are the same places resampled over time, and do those repeat sites show change?

**Section 5. Place, season and hotspots**
* Do the subtropical latitudes where ocean gyres collect floating debris show higher values, within the same method?
* Are coastal samples higher than open ocean samples?
* Nurdle Patrol seasonality, checked year by year and in Texas only.
* Does the summer dip come from different beaches being visited, or from the same beaches changing?
* Do larger volunteer teams find fewer pellets per person?
* A hotspot map of Nurdle Patrol, and how often the same sites are revisited.
* Do pellet counts jump after major Gulf storms?

**Section 6. Structure, classes and coverage**
* What PCA separates, coloured by method and study.
* Are concentration classes consistent with the numbers in every setting?
* Ocean by decade coverage gaps, and how many possible replicate rows sit in each study.
