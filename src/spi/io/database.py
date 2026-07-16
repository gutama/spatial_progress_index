import json

import geopandas as gpd
from sqlalchemy import create_engine, text


def load_grid(
    grid: gpd.GeoDataFrame,
    database_url: str,
    *,
    pipeline_version: str,
    config_sha256: str,
) -> tuple[int, str]:
    """Upsert the pilot grid into PostGIS and record the run in ``spi.data_run``."""

    engine = create_engine(database_url)
    upsert = text(
        """
        INSERT INTO spi.grid_cell
          (cell_id, zone, name, population, score_t, score_a, score_e, score_r, score_i, spi, geom)
        VALUES
          (:cell_id, :zone, :name, :population, :T, :A, :E, :R, :I, :spi,
           ST_SetSRID(ST_GeomFromText(:geometry_wkt), 4326))
        ON CONFLICT (cell_id) DO UPDATE SET
          zone = EXCLUDED.zone,
          name = EXCLUDED.name,
          population = EXCLUDED.population,
          score_t = EXCLUDED.score_t,
          score_a = EXCLUDED.score_a,
          score_e = EXCLUDED.score_e,
          score_r = EXCLUDED.score_r,
          score_i = EXCLUDED.score_i,
          spi = EXCLUDED.spi,
          geom = EXCLUDED.geom,
          updated_at = now()
        """
    )
    record_run = text(
        """
        INSERT INTO spi.data_run
          (pipeline_version, config_sha256, status, completed_at, metadata)
        VALUES
          (:pipeline_version, :config_sha256, 'succeeded', now(), CAST(:metadata AS jsonb))
        RETURNING run_id
        """
    )
    records: list[dict[str, object]] = [
        {
            **{str(key): value for key, value in row.drop(labels=["geometry"]).to_dict().items()},
            "geometry_wkt": row.geometry.wkt,
        }
        for _, row in grid.iterrows()
    ]
    with engine.begin() as connection:
        connection.execute(upsert, records)
        run_id = connection.execute(
            record_run,
            {
                "pipeline_version": pipeline_version,
                "config_sha256": config_sha256,
                "metadata": json.dumps({"cells": len(records), "loader": "spi bootstrap"}),
            },
        ).scalar_one()
    return len(records), str(run_id)
