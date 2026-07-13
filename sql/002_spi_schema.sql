CREATE TABLE IF NOT EXISTS spi.data_run (
  run_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  pipeline_version text NOT NULL,
  config_sha256 text NOT NULL,
  git_commit text,
  started_at timestamptz NOT NULL DEFAULT now(),
  completed_at timestamptz,
  status text NOT NULL CHECK (status IN ('running', 'succeeded', 'failed')),
  metadata jsonb NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS spi.grid_cell (
  cell_id text PRIMARY KEY,
  zone text NOT NULL CHECK (zone IN ('city', 'suburb', 'village')),
  name text NOT NULL,
  population integer NOT NULL CHECK (population >= 0),
  score_t numeric(5,2) NOT NULL CHECK (score_t BETWEEN 0 AND 100),
  score_a numeric(5,2) NOT NULL CHECK (score_a BETWEEN 0 AND 100),
  score_e numeric(5,2) NOT NULL CHECK (score_e BETWEEN 0 AND 100),
  score_r numeric(5,2) NOT NULL CHECK (score_r BETWEEN 0 AND 100),
  score_i numeric(5,2) NOT NULL CHECK (score_i BETWEEN 0 AND 100),
  spi numeric(5,2) NOT NULL CHECK (spi BETWEEN 0 AND 100),
  geom geometry(Polygon, 4326) NOT NULL,
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS grid_cell_geom_gix ON spi.grid_cell USING gist (geom);
CREATE INDEX IF NOT EXISTS grid_cell_zone_idx ON spi.grid_cell (zone);

CREATE TABLE IF NOT EXISTS spi.indicator_definition (
  indicator_code text PRIMARY KEY,
  pillar text NOT NULL CHECK (pillar IN ('T', 'A', 'E', 'R', 'I')),
  name_id text NOT NULL,
  unit text NOT NULL,
  higher_is_better boolean NOT NULL,
  policy_floor numeric NOT NULL,
  policy_target numeric NOT NULL,
  source_tier text NOT NULL CHECK (source_tier IN ('open', 'agreement', 'restricted')),
  definition_version text NOT NULL
);

CREATE TABLE IF NOT EXISTS spi.indicator_value (
  cell_id text NOT NULL REFERENCES spi.grid_cell(cell_id) ON DELETE CASCADE,
  indicator_code text NOT NULL REFERENCES spi.indicator_definition(indicator_code),
  period date NOT NULL,
  observed_value numeric,
  score numeric(5,2) CHECK (score BETWEEN 0 AND 100),
  uncertainty numeric,
  run_id uuid REFERENCES spi.data_run(run_id),
  PRIMARY KEY (cell_id, indicator_code, period)
);

CREATE TABLE IF NOT EXISTS spi.scenario (
  scenario_id text PRIMARY KEY,
  name_id text NOT NULL,
  weight_t numeric(5,4) NOT NULL,
  weight_a numeric(5,4) NOT NULL,
  weight_e numeric(5,4) NOT NULL,
  weight_r numeric(5,4) NOT NULL,
  weight_i numeric(5,4) NOT NULL,
  published boolean NOT NULL DEFAULT false,
  CHECK (abs(weight_t + weight_a + weight_e + weight_r + weight_i - 1.0) < 0.0001)
);

INSERT INTO spi.scenario
  (scenario_id, name_id, weight_t, weight_a, weight_e, weight_r, weight_i, published)
VALUES
  ('equal', 'Bobot setara', 0.2, 0.2, 0.2, 0.2, 0.2, true),
  ('access', 'Prioritas akses', 0.15, 0.35, 0.15, 0.15, 0.2, true),
  ('resilience', 'Prioritas iklim', 0.1, 0.15, 0.25, 0.35, 0.15, true)
ON CONFLICT (scenario_id) DO NOTHING;

CREATE OR REPLACE VIEW spi.zone_summary AS
SELECT
  zone,
  sum(population) AS population,
  round(sum(spi * population) / nullif(sum(population), 0), 2) AS spi_population_weighted,
  round(avg(score_t), 2) AS score_t,
  round(avg(score_a), 2) AS score_a,
  round(avg(score_e), 2) AS score_e,
  round(avg(score_r), 2) AS score_r,
  round(avg(score_i), 2) AS score_i
FROM spi.grid_cell
GROUP BY zone;
