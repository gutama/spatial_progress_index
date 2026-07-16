import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_bounds
from rio_cogeo.cogeo import cog_translate
from rio_cogeo.profiles import cog_profiles
from shapely.geometry import box

from spi.core.scoring import PILLARS, spatial_progress_index

ZONE_BASE = {
    "city": {"T": 43, "A": 91, "E": 45, "R": 53, "I": 88},
    "suburb": {"T": 61, "A": 75, "E": 62, "R": 59, "I": 79},
    "village": {"T": 73, "A": 51, "E": 86, "R": 74, "I": 56},
}
ZONE_LABELS = {"city": "Kota", "suburb": "Suburban", "village": "Desa"}


def build_pilot_grid() -> gpd.GeoDataFrame:
    """Create a deterministic fictional Bogor corridor for plumbing tests."""

    records: list[dict[str, object]] = []
    origin_x, origin_y = 106.68, -6.67
    cell_size = 0.02
    cell_id = 1
    for column in range(9):
        zone = "city" if column < 3 else "suburb" if column < 6 else "village"
        for row in range(3):
            x0 = origin_x + column * cell_size
            y0 = origin_y + (row + column * 0.22) * cell_size
            jitter = ((column * 7 + row * 3) % 9) - 4
            scores = {
                pillar: max(0, min(100, value + jitter + index))
                for index, (pillar, value) in enumerate(ZONE_BASE[zone].items())
            }
            records.append(
                {
                    "cell_id": f"BG-{cell_id:03d}",
                    "zone": zone,
                    "name": f"{ZONE_LABELS[zone]} {column + 1}-{row + 1}",
                    "population": int(900 + (9 - column) * 520 + row * 130),
                    **scores,
                    "spi": spatial_progress_index(scores),
                    "geometry": box(x0, y0, x0 + cell_size, y0 + cell_size),
                }
            )
            cell_id += 1
    return gpd.GeoDataFrame(records, crs="EPSG:4326")


def build_sample_grid() -> gpd.GeoDataFrame:
    """Return the nine-cell committed subset: the first row of every pilot column."""

    return build_pilot_grid().iloc[::3].reset_index(drop=True)


def sample_feature_collection() -> dict[str, object]:
    """Build the committed zero-data GeoJSON sample from the pilot generator."""

    features: list[dict[str, object]] = []
    for _, cell in build_sample_grid().iterrows():
        exterior = [
            [round(float(x), 6), round(float(y), 6)] for x, y in cell.geometry.exterior.coords
        ]
        features.append(
            {
                "type": "Feature",
                "id": str(cell["cell_id"]),
                "properties": {
                    "cell_id": str(cell["cell_id"]),
                    "zone": str(cell["zone"]),
                    "name": str(cell["name"]),
                    "population": int(cell["population"]),
                    **{pillar: int(cell[pillar]) for pillar in PILLARS},
                    "spi": float(cell["spi"]),
                },
                "geometry": {"type": "Polygon", "coordinates": [exterior]},
            }
        )
    return {
        "type": "FeatureCollection",
        "name": "spi_bogor_fictional_sample",
        "features": features,
    }


def write_sample_geojson(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(sample_feature_collection(), ensure_ascii=False, indent=2)
    output_path.write_text(payload + "\n", encoding="utf-8")
    return output_path


def write_geoparquet(grid: gpd.GeoDataFrame, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    grid.to_parquet(output_path, index=False, schema_version="1.1.0")
    return output_path


def write_geojson(grid: gpd.GeoDataFrame, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    grid.to_file(output_path, driver="GeoJSON")
    return output_path


def write_pillar_table(grid: gpd.GeoDataFrame, output_path: Path) -> Path:
    """Write the long-format pillar (not per-indicator) scores for analysts."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = grid.melt(
        id_vars=["cell_id", "zone", "population"],
        value_vars=list(PILLARS),
        var_name="pillar",
        value_name="score",
    )
    pd.DataFrame(rows).to_parquet(output_path, index=False)
    return output_path


def write_demo_cog(grid: gpd.GeoDataFrame, output_path: Path) -> Path:
    """Create a tiny COG used only to exercise raster storage and STAC assets."""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    bounds = grid.total_bounds
    width, height = 256, 128
    x_gradient = np.linspace(35, 92, width, dtype=np.float32)
    data = np.tile(x_gradient, (height, 1))
    temporary = output_path.with_suffix(".source.tif")
    profile = {
        "driver": "GTiff",
        "height": height,
        "width": width,
        "count": 1,
        "dtype": "float32",
        "crs": "EPSG:4326",
        "transform": from_bounds(*bounds, width, height),
        "nodata": -9999.0,
        "compress": "deflate",
    }
    with rasterio.open(temporary, "w", **profile) as dataset:
        dataset.write(data, 1)
        dataset.set_band_description(1, "demo_access_score")
    cog_profile = cog_profiles.get("deflate")  # type: ignore[no-untyped-call]
    cog_translate(temporary, output_path, cog_profile, quiet=True)
    temporary.unlink(missing_ok=True)
    return output_path
