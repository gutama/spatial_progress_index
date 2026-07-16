FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install --no-install-recommends -y gdal-bin libgdal-dev libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY apps/api ./apps/api
COPY config ./config
COPY catalog ./catalog
COPY data/sample ./data/sample

# Editable install keeps the package rooted at /workspace/src so
# Settings.project_root resolves to /workspace, where compose mounts
# ./data and ./catalog. A regular install would anchor it in site-packages.
RUN pip install --no-cache-dir -e . \
    && useradd --create-home --uid 1000 spi \
    && chown -R spi:spi /workspace
USER spi

CMD ["uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
