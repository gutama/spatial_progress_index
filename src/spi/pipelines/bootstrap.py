from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from warnings import warn

from spi import __version__
from spi.config import Settings
from spi.io.database import load_grid
from spi.io.sample import (
    build_pilot_grid,
    write_demo_cog,
    write_geojson,
    write_geoparquet,
    write_pillar_table,
)
from spi.io.stac import build_catalog


@dataclass(frozen=True)
class BootstrapResult:
    cells: int
    geoparquet: Path
    pillar_parquet: Path
    cog: Path
    geojson: Path
    catalog: Path
    postgis_rows: int
    run_id: str | None


def indicator_config_sha256(settings: Settings) -> str:
    """Checksum the versioned indicator definitions for run provenance."""

    config_path = settings.project_root / "config" / "indicators.yml"
    content = config_path.read_bytes() if config_path.exists() else b""
    return sha256(content).hexdigest()


def run_bootstrap(settings: Settings, *, load_postgis: bool = False) -> BootstrapResult:
    """Generate the complete small-area reference dataset and catalog."""

    client = None
    try:
        from dask.distributed import Client

        if settings.dask_scheduler_address:
            client = Client(settings.dask_scheduler_address)  # type: ignore[no-untyped-call]
        else:
            client = Client(  # type: ignore[no-untyped-call]
                processes=False, n_workers=2, threads_per_worker=2
            )
        grid = client.submit(build_pilot_grid).result()
    except Exception as error:
        warn(f"Dask unavailable; running the small bootstrap synchronously: {error}", stacklevel=2)
        grid = build_pilot_grid()

    try:
        geoparquet = write_geoparquet(grid, settings.curated_dir / "spi_grid.geoparquet")
        pillars = write_pillar_table(grid, settings.curated_dir / "pillar_scores.parquet")
        geojson = write_geojson(grid, settings.curated_dir / "spi_grid.geojson")
        cog = write_demo_cog(grid, settings.curated_dir / "access_score.tif")
        catalog = build_catalog(grid, settings.catalog_dir, cog, geoparquet)
        rows = 0
        run_id: str | None = None
        if load_postgis:
            rows, run_id = load_grid(
                grid,
                settings.database_url,
                pipeline_version=__version__,
                config_sha256=indicator_config_sha256(settings),
            )
    finally:
        if client is not None:
            client.close()  # type: ignore[no-untyped-call]

    return BootstrapResult(
        cells=len(grid),
        geoparquet=geoparquet,
        pillar_parquet=pillars,
        cog=cog,
        geojson=geojson,
        catalog=catalog,
        postgis_rows=rows,
        run_id=run_id,
    )
