# Global Microplastic Pollution

What can a global archive of microplastic samples really tell us? We cleaned and explored 29,075 NOAA records from 1972 to 2026, then turned them into four findings that people can act on.

**Main message:** understand how pollution was measured before deciding what the numbers mean.

## What we found

### 1. The ocean ranking flips when the comparison is fair

With all samples together, the Indian Ocean looks more polluted than the Atlantic. When tools, depth, period and location match, the order reverses.

![Ocean ranking before and after matching](figures/ocean_ranking_reversal.png)

### 2. The big rise came with new sampling tools

Typical concentration seems to grow 93 times, but the main sampling net changed in the same years. This archive cannot prove that pollution grew that much.

![Share of samples taken with each net](figures/switch_in_nets.png)

### 3. A few searches hold most of the reported pellets

Only 62 of 10,615 volunteer searches hold 81% of the summed pellet amounts. This shows where to look first, not who is responsible.

![Share of searches and pellet amounts](figures/pellet_concentration.png)

### 4. Pellet counts were higher after six storms

Typical counts rose after all six storms we checked. The season may explain part of this, so it is a lead to test and not proof.

![Pellet counts before and after storms](figures/storms_before_after.png)

## Interactive charts

Download a file from the `figures` folder and open it in a browser.

| File | What it shows |
|---|---|
| `explorer_map.html` | World map with filters for ocean, tool, region, study and year |
| `explorer_time.html` | Yearly values with the same filters |
| `trend_by_net.html` | The trend with and without splitting by net |
| `pellet_hotspot_map.html` | Pellet search sites in the United States |

## Project structure

| Folder | Contents |
|---|---|
| `notebooks` | Five notebooks, numbered in the order they run |
| `src` | Shared code used by the notebooks |
| `data/raw` | The original NOAA file |
| `data/processed` | Cleaned and analysis ready files |
| `data/reference` | Small tables that support the cleaning decisions |
| `docs` | Data dictionaries |
| `figures` | Final charts |

## How to run

```
pip install -r requirements.txt
jupyter notebook
```

Open the notebooks in order and choose **Run All**. The processed data is included, so each notebook also runs by itself.

## Good to know

* Ocean water, sediment, beach sand and pellet searches use different units, so they are never mixed.
* No measurement was invented. Unusual values are flagged and kept.
* Most samples come from the Atlantic, so the results do not describe every ocean equally.
* The findings show patterns, not proven causes.

## Data

[NOAA NCEI Marine Microplastics](https://www.ncei.noaa.gov/products/microplastics). Pellet searches come from the Nurdle Patrol volunteer program. The coastline comes from [Natural Earth](https://www.naturalearthdata.com).

