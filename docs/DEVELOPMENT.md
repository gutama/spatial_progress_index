# Development guide

## Branch and commit policy

- Branch from `main` using `feature/`, `fix/`, `data/`, or `docs/` prefixes.
- Keep code, configuration, and sample changes in the same pull request when
  they must be reviewed together.
- Never commit secrets, licensed source bytes, or person-level records.
- Generated COG and GeoParquet files are ignored; CI regenerates them.

## Local checks

```bash
ruff check .
ruff format --check .
mypy
pytest
spi bootstrap
spi validate
cd apps/web && npm run build
```

The committed sample at `data/sample/spi_grid.geojson` is generated, not
hand-edited: after changing the pilot generator run `spi write-sample` and
commit the result. A contract test fails if the file drifts from the
generator.

## Adding an indicator

1. Add its definition, unit, direction, anchors, and source tier to
   `config/indicators.yml`.
2. Add a versioned source adapter and fixture with no restricted data.
3. Implement normalization with boundary tests.
4. Add lineage and uncertainty fields.
5. Update the PostGIS definition seed and public documentation.
6. Verify MapLibre and QGIS expose the individual indicator.

## Data-review checklist

- License and redistribution rights recorded.
- Spatial and temporal coverage measured.
- Duplicates, nodata, topology, and outliers quantified.
- Reference grid and boundary crosswalk versions recorded.
- Population aggregation reconciled with an authoritative control total.
- Sensitive or unstable small-area estimates suppressed or coarsened.
- Reviewer can reproduce the exact output from a clean checkout.
