# ADR 0001: Open formats first

Status: accepted — 2026-07-13

## Context

The index must remain usable across government, central-bank, academic, and
civic-technology environments without requiring one cloud or proprietary GIS.

## Decision

Use STAC for discovery, COG for rasters, GeoParquet for analytical vectors and
tables, PostGIS for spatial queries, Dask for parallel Python execution,
MapLibre for web maps, and QGIS for desktop analysis. Keep vendor-specific
services behind these contracts.

## Consequences

The stack is portable and auditable, but teams must actively test conformance.
Open formats do not remove governance, license, privacy, or operational duties.
