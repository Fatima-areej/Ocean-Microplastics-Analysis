"""Compare oceans only where their sampling conditions overlap."""
from pathlib import Path
from zipfile import ZipFile
import io

import numpy as np
import pandas as pd
import shapefile
from scipy.spatial import cKDTree

STUDY = "ncei_accession_number"
VALUE = "microplastics_measurement"
EARTH_KM = 6371.0088
COAST_BINS = [-1, 10, 50, 100, 500, np.inf]
CONDITIONS = ["sampling_method", "mesh_band", "period", "depth_band", "latitude_zone", "coast_band"]


def equal_area(latitude, longitude, nx=72, ny=24):
    """Regular longitude × sin(latitude) bins have constant spherical area."""
    x = np.floor(((longitude + 180) % 360) / 360 * nx).astype(int)
    y = np.clip(np.floor((np.sin(np.radians(latitude)) + 1) / 2 * ny).astype(int), 0, ny - 1)
    return x, y


def add_context(data):
    """Add map cells and the bands used to match samples."""
    data = data.copy()
    assert data.latitude.between(-90, 90).all() and data.longitude.between(-180, 180).all()
    data["cell_x"], data["cell_y"] = equal_area(data.latitude, data.longitude)
    data["period"] = data.sample_year // 5 * 5
    if "mesh_size_mm" in data:
        data["mesh_band"] = pd.cut(data.mesh_size_mm, [0, .1, .25, .30, .36, .50, 1, np.inf])
    if "water_sample_depth_m" in data:
        data["depth_band"] = pd.cut(data.water_sample_depth_m, [-1, 0, 10, 200, np.inf])
    data["latitude_zone"] = pd.cut(data.latitude, [-91, -60, -40, -20, 0, 20, 40, 60, 91])
    return data


def sphere_xyz(lon_lat):
    lon, lat = np.radians(np.asarray(lon_lat)).T
    return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def coastline_lines(path):
    with ZipFile(path) as archive:
        name = next(name for name in archive.namelist() if name.endswith(".shp"))
        with shapefile.Reader(shp=io.BytesIO(archive.read(name))) as reader:
            for shape in reader.iterShapes():
                edges = list(shape.parts) + [len(shape.points)]
                for start, end in zip(edges, edges[1:]):
                    line = np.asarray(shape.points[start:end])
                    # natural earth includes a synthetic null island at (0°, 0°)
                    if len(line) == 5 and np.abs(line).max() < .01:
                        continue
                    yield line


def coastline_distance(path, locations):
    """Nearest spherical coast distance, sampled every ≤2 km along great-circle segments."""
    points = []
    for line in coastline_lines(path):
        xyz = sphere_xyz(line)
        starts, ends = xyz[:-1], xyz[1:]
        angle = 2 * np.arcsin(np.clip(np.linalg.norm(ends - starts, axis=1) / 2, 0, 1))
        pieces = np.maximum(1, np.ceil(angle * EARTH_KM / 2).astype(int))
        points.append(xyz)
        for steps in np.unique(pieces[pieces > 1]):
            mask = pieces == steps
            a, b, theta = starts[mask], ends[mask], angle[mask, None]
            for t in np.arange(1, steps) / steps:
                points.append((np.sin((1-t)*theta)*a + np.sin(t*theta)*b) / np.sin(theta))
    tree = cKDTree(np.concatenate(points))
    chord, _ = tree.query(sphere_xyz(locations[["longitude", "latitude"]]))
    return 2 * EARTH_KM * np.arcsin(np.clip(chord / 2, 0, 1))


def add_coast_band(data, coastline_path):
    """Add the distance from each sample to the nearest coast, in bands."""
    data = data.copy()
    spots = data[["latitude", "longitude"]].drop_duplicates()
    spots["coast_km"] = coastline_distance(coastline_path, spots)
    data["coast_km"] = data.merge(spots, on=["latitude", "longitude"], how="left",
                                  validate="many_to_one").coast_km.to_numpy()
    data["coast_band"] = pd.cut(data.coast_km, COAST_BINS)
    return data


def weight_median(values, weights):
    """Median where each value counts in proportion to its weight."""
    order = np.argsort(values, kind="stable")
    running = np.cumsum(np.asarray(weights)[order])
    return np.asarray(values)[order][np.searchsorted(running, running[-1] / 2)]


def matched_medians(data, pair, keys, minimum=5):
    """Compare two oceans using only the conditions both of them share.

    Every shared combination of conditions gets the same weight, and needs at
    least `minimum` samples from each ocean. With no keys, all samples are pooled.
    """
    sample = data[data.ocean.isin(pair)].dropna(subset=keys).copy()
    if not keys:
        groups = sample.groupby("ocean")
        return {o: dict(n=len(g), studies=g[STUDY].nunique(), median=g[VALUE].median()) for o, g in groups}
    sample["stratum"] = list(map(tuple, sample[keys].to_numpy()))
    support = sample.groupby(["stratum", "ocean"]).size().unstack(fill_value=0).reindex(columns=pair, fill_value=0)
    shared = support.index[support.ge(minimum).all(axis=1)]
    sample = sample[sample.stratum.isin(shared)]
    result = {}
    for ocean in pair:
        part = sample[sample.ocean.eq(ocean)]
        weights = 1 / part.groupby("stratum")[VALUE].transform("size")
        median = weight_median(part[VALUE], weights) if len(part) else np.nan
        result[ocean] = dict(n=len(part), studies=part[STUDY].nunique(), median=median)
    return result
