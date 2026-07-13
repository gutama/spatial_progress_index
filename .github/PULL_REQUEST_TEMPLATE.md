## What changed

<!-- Describe the smallest coherent change. -->

## Why

<!-- Explain the policy, data, or engineering need. -->

## Data and privacy

- [ ] No secrets or person-level data are included.
- [ ] Source license and redistribution rights are documented.
- [ ] Lineage/configuration version is preserved.
- [ ] Individual indicators remain visible beside composites.

## Validation

- [ ] `ruff check . && ruff format --check .`
- [ ] `pytest`
- [ ] `spi bootstrap && spi validate`
- [ ] `npm run build` in `apps/web`
