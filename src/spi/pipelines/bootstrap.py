from dataclasses import dataclass
from pathlib import Path
from warnings import warn

from spi.config import Settings
from spi.io.database import load_grid
from spi.io.sample import (
    build_pilot_grid,
    write_demo_cog,
    write_geojson,
    write_geoparquet,
    write_indicator_table,
)
from spi.io.stac import build_catalog


@dataclass(frozen=True)
class BootstrapResult:
    cells: int
    geoparquet: Path
    indicator_parquet: Path
    cog: Path
    geojson: Path
    catalog: Path
    postgis_rows: int


def run_bootstrap(settings: Settings, *, load_postgis: bool = False) -> BootstrapResult:
    """Generate the complete small-area reference dataset and catalog."""

    client = None
    try:
        from dask.distributed import Client

        if settings.dask_scheduler_address:
            client = Client(settings.dask_scheduler_address)
        else:
            client = Client(processes=False, n_workers=2, threads_per_worker=2)
        grid = client.submit(build_pilot_grid).result()
    except Exception as error:
        warn(f"Dask unavailable; running the small bootstrap synchronously: {error}", stacklevel=2)
        grid = build_pilot_grid()

    try:
        geoparquet = write_geoparquet(grid, settings.curated_dir / "spi_grid.geoparquet")
        indicators = write_indicator_table(grid, settings.curated_dir / "indicator_scores.parquet")
        geojson = write_geojson(grid, settings.curated_dir / "spi_grid.geojson")
        cog = write_demo_cog(grid, settings.curated_dir / "access_score.tif")
        catalog = build_catalog(grid, settings.catalog_dir, cog, geoparquet)
        rows = load_grid(grid, settings.database_url) if load_postgis else 0
    finally:
        if client is not None:
            client.close()

    return BootstrapResult(
        cells=len(grid),
        geoparquet=geoparquet,
        indicator_parquet=indicators,
        cog=cog,
        geojson=geojson,
        catalog=catalog,
        postgis_rows=rows,
    )
