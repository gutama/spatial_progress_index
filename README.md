# Indonesia Spatial Progress Index

Open, auditable geospatial infrastructure for measuring whether people gain
time, access, environmental quality, resilience, and spatial inclusion—not
only whether output grows.

> **Status:** alpha infrastructure prototype. The committed Bogor corridor is
> fictional and contains simulated values. It tests interfaces, data contracts,
> lineage, and computation; it is not an official statistic.

## What is included

| Layer | Open-source component | Repository role |
| --- | --- | --- |
| Catalog | [STAC 1.x](https://stacspec.org/) | Discovery, asset metadata, lineage entrypoint |
| Raster | Cloud Optimized GeoTIFF | Range-readable earth-observation outputs |
| Vector/table | [GeoParquet 1.1](https://geoparquet.org/) | Efficient grid and indicator interchange |
| Spatial database | PostgreSQL 16 + PostGIS 3.5 | Stable grid, indicators, scenarios, aggregation |
| Parallel compute | [Dask Distributed](https://docs.dask.org/en/stable/deploying.html) | Local-to-cluster execution model |
| Web map | [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/) | Browser exploration without proprietary SDKs |
| Analyst desktop | [QGIS LTR](https://qgis.org/resources/installation-guide/) | QA, cartography, and analyst investigation |
| Object storage | MinIO / S3-compatible | Local COG, GeoParquet, and published assets |
| API | FastAPI | Read-only grid, metadata, and static STAC access |

## Architecture

```mermaid
flowchart TD
    A["Open data & agreements"] --> B["Landing / raw"]
    B --> C["Dask pipelines"]
    C --> D["COG + GeoParquet"]
    D --> E["STAC catalog"]
    C --> F["PostGIS scores"]
    E --> G["Read API"]
    F --> G
    G --> H["MapLibre dashboard"]
    D --> I["QGIS workspace"]
    F --> I
```

The source of truth is not the dashboard. A published number is traceable to a
grid cell, an indicator definition, a data run, a scenario, and immutable COG
or GeoParquet assets.

## Quick start

Prerequisites: Docker with Compose, 8 GB RAM, and ports 5173, 5432, 8000,
8786–8787, and 9000–9001 available.

```bash
cp .env.example .env
docker compose up --build -d
docker compose exec api spi bootstrap --load-postgis
docker compose exec api spi validate
```

Then open:

- MapLibre client: <http://localhost:5173>
- API documentation: <http://localhost:8000/docs>
- STAC root: <http://localhost:8000/stac/catalog.json>
- Dask dashboard: <http://localhost:8787/status>
- MinIO console: <http://localhost:9001>

The QGIS project at `qgis/spi-pilot.qgs` opens the committed sample without
containers. See `qgis/README.md` for live PostGIS and COG connections.

## Repository map

```text
apps/api/        read-only FastAPI service
apps/web/        TypeScript + MapLibre client
catalog/         self-contained STAC catalog
config/          versioned indicator and scenario definitions
data/sample/     tiny fictional sample committed for zero-data startup
docs/            architecture, contracts, operations, and ADRs
qgis/            QGIS project and portable style
sql/             PostGIS schema and least-privilege role
src/spi/         scoring, I/O adapters, and Dask pipelines
tests/           unit and contract tests
```

## Data flow

1. Register source metadata and licensing before ingest.
2. Preserve source bytes in the raw zone; never overwrite them.
3. Convert rasters to validated COG and grid tables to GeoParquet.
4. Register assets in STAC and attach a run/version identifier.
5. Compute 0–100 indicator and pillar scores on a stable grid with Dask.
6. Upsert curated grid results into PostGIS.
7. Publish individual indicators beside composite SPI values.
8. Serve only aggregation-safe outputs to MapLibre and QGIS users.

## Five pillars

The default composite uses equal weights:

\[
SPI_i = 0.2T_i + 0.2A_i + 0.2E_i + 0.2R_i + 0.2I_i
\]

where `T` is time efficiency, `A` service access, `E` environmental quality,
`R` risk resilience, and `I` spatial inclusion. Weights and normalization
anchors are versioned in `config/`; the dashboard must always expose the
underlying indicators.

## Development without Docker

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
spi bootstrap
spi validate
pytest
cd apps/web && npm install && npm run build
```

## Design decisions

- National products use a stable equal-area grid and boundary crosswalks.
- COG/GeoParquet assets are immutable; corrections create new versions.
- PostGIS holds query-ready results, not the only copy of source assets.
- Dask is optional for tiny jobs but preserves the same task graph at scale.
- The API is read-only by default and the browser receives no database secret.
- QGIS is a workbench, not the publishing system of record.
- AI-derived indicators require validation and cannot silently replace missing
  mobility, affordability, or financial-access data.

See [Architecture](docs/ARCHITECTURE.md), [Data contracts](docs/DATA-CONTRACTS.md),
and [Development](docs/DEVELOPMENT.md) before adding a new source or indicator.

## Open-source governance

Code is licensed under Apache-2.0. Dataset licenses remain attached to each
STAC collection and asset; do not assume the code license applies to source
data. Contributions must preserve lineage, privacy thresholds, and individual
indicator visibility. See [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md).
