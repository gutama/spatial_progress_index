import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from spi import __version__
from spi.config import get_settings

settings = get_settings()
app = FastAPI(
    title="Indonesia Spatial Progress Index API",
    version=__version__,
    description="Read-only API for published SPI grid scores and STAC metadata",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.api_cors_origins.split(",")],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.get("/api/v1/meta")
def metadata() -> dict[str, object]:
    return {
        "name": "Indonesia Spatial Progress Index",
        "status": "prototype",
        "data_status": "simulated",
        "grid": "1 km demonstration",
        "pillars": ["T", "A", "E", "R", "I"],
        "score_range": [0, 100],
    }


@app.get("/api/v1/grid")
def grid() -> JSONResponse:
    path = settings.curated_dir / "spi_grid.geojson"
    if not path.exists():
        sample = settings.project_root / "data" / "sample" / "spi_grid.geojson"
        path = sample
    if not path.exists():
        raise HTTPException(status_code=404, detail="Run `spi bootstrap` to generate the grid")
    return JSONResponse(content=json.loads(path.read_text(encoding="utf-8")))


@app.get("/stac/catalog.json", response_class=FileResponse)
def stac_catalog() -> Path:
    path = settings.catalog_dir / "catalog.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Run `spi bootstrap` to generate STAC")
    return path
