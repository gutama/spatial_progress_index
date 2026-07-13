# Data contracts

## Stable grid

`cell_id` is a permanent key, not a row number or boundary code. Geometry is
WGS84 for exchange and should be computed in an Indonesia-appropriate equal-area
CRS before publication. Administrative membership is maintained through dated
crosswalk tables rather than embedded in the cell identifier.

Required grid fields:

| Field | Type | Constraint |
| --- | --- | --- |
| `cell_id` | string | unique, stable, non-null |
| `geometry` | polygon | valid, no self-intersection |
| `population` | integer | non-negative, source/version recorded |
| `zone` | enum | `city`, `suburb`, or `village` in the pilot |
| `T`, `A`, `E`, `R`, `I` | float | inclusive range 0–100 |
| `spi` | float | inclusive range 0–100 |

## GeoParquet

- Specification: GeoParquet 1.1.
- Geometry encoding: WKB.
- CRS metadata is mandatory.
- Partition national outputs by reference year and coarse spatial key.
- Use statistics and row groups sized for analytical scans.
- Do not write shapefile-style truncated field names.

## COG

- Internal tiling and overviews are mandatory.
- Use lossless compression for analytical rasters.
- Explicitly record nodata, CRS, transform, band names, and units.
- Validate with `rio cogeo validate` before publication.
- Prefer HTTP/S3 range requests; do not require full-file downloads.

## STAC

- Catalog and collection IDs are stable and lowercase kebab-case.
- One item represents one spatial-temporal observation or published result unit.
- Assets include media type, roles, title, checksum, and data license.
- Custom fields use the `spi:` namespace until an extension is formalized.
- STAC describes assets; it does not make restricted data public.

## Score record

Every score requires `cell_id`, `indicator_code`, `period`, observed value,
normalized score, run ID, definition version, and uncertainty/status where
available. Null observations remain null. They are never converted to zero.

## Compatibility policy

Additive nullable fields are a minor version. Renames, unit changes, CRS changes,
or scoring semantics are a major version and require a migration plus dual-read
period. Published outputs retain at least the previous major version during the
transition.
