SHELL := /bin/bash
.DEFAULT_GOAL := help

.PHONY: help setup up down bootstrap validate test lint web qgis clean

help: ## Show available commands
	@awk 'BEGIN {FS = ":.*##"; printf "\nSPI Indonesia developer commands:\n\n"} /^[a-zA-Z_-]+:.*?##/ {printf "  %-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Create local environment configuration
	@test -f .env || cp .env.example .env
	python -m venv .venv
	.venv/bin/pip install -e ".[dev]"
	cd apps/web && npm install

up: ## Start PostGIS, MinIO, Dask, API, and MapLibre
	@test -f .env || cp .env.example .env
	docker compose up --build -d

down: ## Stop the local stack
	docker compose down

bootstrap: ## Build pilot sample, COG, GeoParquet, STAC, and PostGIS rows
	docker compose exec api spi bootstrap --load-postgis

validate: ## Validate the STAC catalog, data contracts, and service health
	docker compose exec api spi validate

test: ## Run Python tests
	pytest

lint: ## Run Python and web linters
	ruff check .
	ruff format --check .
	mypy
	cd apps/web && npm run check

web: ## Start the MapLibre client only
	cd apps/web && npm run dev

qgis: ## Open the checked-in QGIS project
	qgis qgis/spi-pilot.qgs

clean: ## Remove generated local pilot data
	find data/curated -mindepth 1 ! -name .gitkeep -delete
