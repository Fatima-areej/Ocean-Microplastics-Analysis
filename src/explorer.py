"""Write the interactive explorers as single HTML pages."""
from pathlib import Path
import json

import numpy as np

from src.matching import STUDY, VALUE, coastline_lines

PELLETS = "standardized_nurdle_amount"
UNITS = {"Ocean water": "pieces/m³ of water", "Ocean sediment": "pieces/kg dry sediment",
         "Beach": "pieces/m³ of sand", "Nurdle Patrol": "standardized pieces/10 min"}
TEMPLATE = Path(__file__).with_name("explorer_template.html")


def outline(coastline_path):
    """Return a light version of the coastline for the map background."""
    xs, ys = [], []
    for line in coastline_lines(coastline_path):
        if len(line) < 5:
            continue
        preview = line[np.unique(np.r_[np.arange(0, len(line), 18), len(line) - 1])]
        for i, (lon, lat) in enumerate(preview):
            if i and abs(lon - preview[i - 1, 0]) > 180:
                xs.append(None); ys.append(None)
            xs.append(round(float(lon), 3)); ys.append(round(float(lat), 3))
        xs.append(None); ys.append(None)
    return xs, ys


def write_explorer(settings, coastline_path, path, title, temporal=False):
    """Embed the samples in the page so the filters work without a server."""
    records = {}
    for setting, frame in settings.items():
        value = PELLETS if setting == "Nurdle Patrol" else VALUE
        fields = ["ocean", "sampling_method", "sample_year", "cell_x", "cell_y", STUDY, value]
        use = frame.dropna(subset=fields)
        if temporal:
            use = use.loc[~use.date_review_flag]
        records[setting] = use.assign(region=use.region.fillna("Unknown"))[fields + ["region"]].to_numpy().tolist()
    xs, ys = outline(coastline_path)
    payload = json.dumps(dict(records=records, units=UNITS, x=xs, y=ys, temporal=temporal),
                         separators=(",", ":")).replace("</", "<\\/")
    page = TEMPLATE.read_text(encoding="utf-8").replace("__TITLE__", title).replace("__DATA__", payload)
    Path(path).write_text(page, encoding="utf-8")
