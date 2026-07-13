# Architecture

## Objectives

The stack must support a small reproducible pilot on one laptop and preserve a
credible path to a national, multi-year grid. Scale is achieved through open
formats, partitioning, and distributed execution—not by changing the public
data contract between pilot and production.

## Storage zones

| Zone | Mutability | Typical content | Access |
| --- | --- | --- | --- |
| `landing` | append-only | source downloads and transfer manifests | data engineering |
| `raw` | immutable | source-native rasters, vectors, tables | restricted by license |
| `standardized` | versioned | harmonized CRS, units, dates, classifications | internal |
| `feature` | rebuildable | travel times, zonal statistics, exposure surfaces | internal |
| `curated` | immutable releases | COG, GeoParquet, score tables | controlled |
| `published` | immutable releases | aggregation-safe assets and API products | public or partner |

Object storage owns large immutable assets. PostGIS owns queryable geometries,
scenario definitions, and compact score records. STAC connects both worlds.

## Execution model

Each pipeline run records:

- source URL or agreement identifier;
- source checksum and retrieval time;
- container or environment lock;
- Git commit and configuration checksum;
- spatial/temporal coverage;
- row, cell, and nodata counts;
- output checksums and STAC item IDs;
- quality gates and reviewer decision.

Dask task graphs should partition primarily by time and spatial tile. Avoid one
task per pixel or per database row. A worker writes a temporary object, validates
it, then atomically publishes the final object key and STAC item.

## Serving path

The first release serves GeoJSON for a deliberately tiny pilot. National scale
should replace this endpoint with vector tiles from PostGIS or PMTiles while
keeping the same property names. COG assets can be exposed through TiTiler or a
compatible range-request service without rewriting the source COG.

## Security boundaries

- Only the API service can reach PostGIS with write-capable pipeline credentials.
- Dashboard users receive read-only, aggregation-safe fields.
- Object-store raw zones are private; published prefixes may be public.
- QGIS production connections use the `spi_reader` role or an equivalent SSO role.
- Secrets stay in environment or a secret manager and never enter STAC metadata.

## Production additions

Before national deployment add pgSTAC + a STAC API, an open vector-tile service,
an orchestrator such as Dagster or Prefect, object versioning, observability,
backups, a data catalog, and formal privacy/quality approval gates. These are
intentionally outside the first runnable repository boundary.
