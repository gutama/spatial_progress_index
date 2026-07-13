# QGIS analyst workspace

Open `spi-pilot.qgs` with a current QGIS Long Term Release. The checked-in
project reads `data/sample/spi_grid.geojson`, so it works before containers or
Python dependencies are installed.

For the live PostGIS layer:

1. Run `make up` and `make bootstrap`.
2. In QGIS, create a PostgreSQL connection to `localhost:5432`, database `spi`,
   user `spi`, and the local password from `.env`.
3. Add `spi.grid_cell` and `spi.zone_summary` through the Browser panel.
4. Apply `spi-grid.qml` to `spi.grid_cell`.

For the generated COG, add `data/curated/access_score.tif` as a raster layer.
For the GeoParquet output, add `data/curated/spi_grid.geoparquet` through the
Data Source Manager. QGIS is an analyst workbench; published values remain
owned by the pipeline and PostGIS schema.
