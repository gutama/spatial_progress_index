import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_committed_geojson_contract() -> None:
    collection = json.loads((ROOT / "data/sample/spi_grid.geojson").read_text())
    assert collection["type"] == "FeatureCollection"
    assert len(collection["features"]) == 9
    required = {"cell_id", "zone", "population", "T", "A", "E", "R", "I", "spi"}
    ids: set[str] = set()
    for feature in collection["features"]:
        properties = feature["properties"]
        assert required <= properties.keys()
        assert properties["cell_id"] not in ids
        ids.add(properties["cell_id"])
        assert properties["zone"] in {"city", "suburb", "village"}
        assert all(0 <= properties[field] <= 100 for field in ["T", "A", "E", "R", "I", "spi"])
        assert feature["geometry"]["type"] == "Polygon"


def test_committed_sample_matches_generator() -> None:
    from spi.io.sample import sample_feature_collection

    committed = json.loads((ROOT / "data/sample/spi_grid.geojson").read_text(encoding="utf-8"))
    assert committed == sample_feature_collection()


def test_stac_link_graph_and_assets() -> None:
    catalog = json.loads((ROOT / "catalog/catalog.json").read_text())
    collection = json.loads((ROOT / "catalog/spi-bogor-pilot/collection.json").read_text())
    item = json.loads(
        (
            ROOT / "catalog/spi-bogor-pilot/spi-bogor-pilot-2025/spi-bogor-pilot-2025.json"
        ).read_text()
    )
    assert catalog["stac_version"].startswith("1.")
    assert any(link["rel"] == "child" for link in catalog["links"])
    assert collection["license"] == "Apache-2.0"
    assert {"sample-grid", "access-score-cog", "grid-geoparquet"} <= item["assets"].keys()
    assert item["properties"]["spi:status"] == "simulated"


def test_postgis_schema_has_spatial_and_score_guards() -> None:
    schema = (ROOT / "sql/002_spi_schema.sql").read_text()
    assert "geometry(Polygon, 4326)" in schema
    assert "BETWEEN 0 AND 100" in schema
    assert "USING gist (geom)" in schema
    assert "spi.zone_summary" in schema
