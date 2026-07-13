CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS spi;

COMMENT ON SCHEMA spi IS
  'Versioned grid, indicator, scenario, and provenance records for the Spatial Progress Index';
