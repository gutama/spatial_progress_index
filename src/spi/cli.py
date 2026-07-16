import json

import pyarrow.parquet as parquet
import pystac
import typer
from rio_cogeo.cogeo import cog_validate

from spi.config import get_settings
from spi.io.sample import write_sample_geojson
from spi.pipelines.bootstrap import run_bootstrap

app = typer.Typer(no_args_is_help=True, help="Indonesia Spatial Progress Index toolkit")


@app.command()
def bootstrap(
    load_postgis: bool = typer.Option(False, help="Also upsert rows into PostGIS"),
) -> None:
    """Build deterministic pilot assets for end-to-end stack testing."""

    result = run_bootstrap(get_settings(), load_postgis=load_postgis)
    typer.echo(json.dumps({key: str(value) for key, value in result.__dict__.items()}, indent=2))


@app.command()
def validate() -> None:
    """Validate generated STAC, COG, and GeoParquet artifacts."""

    settings = get_settings()
    catalog_path = settings.catalog_dir / "catalog.json"
    geoparquet_path = settings.curated_dir / "spi_grid.geoparquet"
    cog_path = settings.curated_dir / "access_score.tif"
    required = [catalog_path, geoparquet_path, cog_path]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise typer.BadParameter(f"Missing generated assets: {missing}. Run `spi bootstrap` first.")

    catalog = pystac.Catalog.from_file(str(catalog_path))
    catalog.validate_all()
    metadata = parquet.read_metadata(geoparquet_path).metadata or {}  # type: ignore[no-untyped-call]
    if b"geo" not in metadata:
        raise typer.BadParameter("GeoParquet file does not contain GeoParquet metadata")
    valid_cog, errors, warnings = cog_validate(cog_path)
    if not valid_cog:
        raise typer.BadParameter(f"COG validation failed: {errors}; warnings={warnings}")
    typer.echo("STAC, GeoParquet, and COG validation passed")


@app.command("write-sample")
def write_sample() -> None:
    """Regenerate the committed zero-data sample from the pilot generator."""

    settings = get_settings()
    path = write_sample_geojson(settings.project_root / "data" / "sample" / "spi_grid.geojson")
    typer.echo(f"Wrote {path}")


@app.command("print-config")
def print_config() -> None:
    """Print non-secret paths and endpoints useful for local diagnostics."""

    settings = get_settings()
    safe = {
        "project_root": str(settings.project_root),
        "catalog_dir": str(settings.catalog_dir),
        "curated_dir": str(settings.curated_dir),
        "s3_endpoint_url": settings.s3_endpoint_url,
        "s3_bucket": settings.s3_bucket,
        "dask_scheduler_address": settings.dask_scheduler_address,
    }
    typer.echo(json.dumps(safe, indent=2))


if __name__ == "__main__":
    app()
