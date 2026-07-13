import geopandas as gpd
from sqlalchemy import create_engine, text


def load_grid(grid: gpd.GeoDataFrame, database_url: str) -> int:
    """Upsert the pilot grid into the stable PostGIS schema."""

    engine = create_engine(database_url)
    statement = text(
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
    records = [
        {**row.drop(labels=["geometry"]).to_dict(), "geometry_wkt": row.geometry.wkt}
        for _, row in grid.iterrows()
    ]
    with engine.begin() as connection:
        connection.execute(statement, records)
    return len(records)
