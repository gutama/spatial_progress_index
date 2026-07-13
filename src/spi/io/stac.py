from datetime import UTC, datetime
from os.path import relpath
from pathlib import Path

import geopandas as gpd
import pystac
from shapely.geometry import mapping


def build_catalog(
    grid: gpd.GeoDataFrame,
    catalog_dir: Path,
    cog_path: Path,
    geoparquet_path: Path,
) -> Path:
    """Create a self-contained STAC 1.0 catalog for the generated pilot assets."""

    catalog_dir.mkdir(parents=True, exist_ok=True)
    catalog = pystac.Catalog(
        id="spi-indonesia",
        description="Open assets for the Indonesia Spatial Progress Index prototype",
        title="Indonesia Spatial Progress Index",
    )
    collection = pystac.Collection(
        id="spi-bogor-pilot",
        description="Fictional city–suburban–village corridor for integration testing",
        extent=pystac.Extent(
            spatial=pystac.SpatialExtent([grid.total_bounds.tolist()]),
            temporal=pystac.TemporalExtent([[datetime(2025, 1, 1, tzinfo=UTC), None]]),
        ),
        license="Apache-2.0",
        title="SPI Bogor pilot",
    )
    collection.add_link(
        pystac.Link(
            rel="license",
            target="https://www.apache.org/licenses/LICENSE-2.0",
            media_type="text/html",
        )
    )
    catalog.add_child(collection)

    item_directory = catalog_dir / collection.id / "spi-bogor-pilot-2025"

    def portable_href(path: Path) -> str:
        return Path(relpath(path.resolve(), item_directory.resolve())).as_posix()

    footprint = grid.geometry.union_all().convex_hull
    item = pystac.Item(
        id="spi-bogor-pilot-2025",
        geometry=mapping(footprint),
        bbox=list(footprint.bounds),
        datetime=datetime(2025, 1, 1, tzinfo=UTC),
        properties={
            "spi:status": "simulated",
            "spi:grid_size": "1 km demonstration",
            "spi:score_version": "0.1.0",
        },
    )
    item.add_asset(
        "access-score-cog",
        pystac.Asset(
            href=portable_href(cog_path),
            media_type=pystac.MediaType.COG,
            roles=["data"],
            title="Demonstration access score COG",
        ),
    )
    item.add_asset(
        "grid-geoparquet",
        pystac.Asset(
            href=portable_href(geoparquet_path),
            media_type="application/vnd.apache.parquet",
            roles=["data"],
            title="SPI grid scores as GeoParquet 1.1",
        ),
    )
    sample_grid = geoparquet_path.parent.parent / "sample" / "spi_grid.geojson"
    if sample_grid.exists():
        item.add_asset(
            "sample-grid",
            pystac.Asset(
                href=portable_href(sample_grid),
                media_type=pystac.MediaType.GEOJSON,
                roles=["data"],
                title="Small committed GeoJSON used before bootstrap",
            ),
        )
    collection.add_item(item)
    catalog.normalize_hrefs(str(catalog_dir))
    catalog.save(catalog_type=pystac.CatalogType.SELF_CONTAINED)
    return catalog_dir / "catalog.json"
