# GPU OTEL Demo v2: Fake DCGM Exporter -> OpenTelemetry Collector -> Databricks Zerobus

This package demonstrates a production-like GPU telemetry path without requiring real NVIDIA hardware.

Instead of emitting OTLP metrics directly from Python, this v2 demo simulates a **DCGM Exporter-style Prometheus endpoint** on port 9400. The OpenTelemetry Collector scrapes that endpoint with a Prometheus receiver and forwards the metrics to Databricks Zerobus.

## Architecture

`fake_dcgm_exporter.py -> /metrics on :9400 -> OTel Collector Prometheus receiver -> Databricks Zerobus`

## What is DCGM?

DCGM is NVIDIA Data Center GPU Manager. In real environments, `dcgm-exporter` exposes GPU telemetry like utilization, memory, temperature, power, and ECC errors in Prometheus format. This demo uses a fake exporter with realistic `DCGM_*` metric names so you can show the same pipeline shape without GPUs.

## Files

- `fake_dcgm_exporter.py` - Simulates a DCGM-style `/metrics` endpoint.
- `collector.yaml` - Scrapes the fake exporter with the Prometheus receiver and forwards to Databricks Zerobus.
- `databricks_sql.sql` - Table DDL, grants, and starter SQL queries.
- `.env.example` - Environment variable template.
- `pyproject.toml` - Python dependencies for the fake exporter.

## 1. Create and activate the environment with uv

```bash
uv venv
source .venv/bin/activate
uv sync
```

Windows PowerShell:

```powershell
uv venv
.venv\Scripts\Activate.ps1
uv sync
```

## 2. Configure the environment

```bash
cp .env.example .env
set -a
source .env
set +a
```

Fill in your Databricks values first.

## 3. Create the Databricks metrics table

Run `databricks_sql.sql` after replacing these placeholders:

- `<catalog>`
- `<schema>`
- `<prefix>`
- `<service-principal-uuid>`

## 4. Start the fake DCGM exporter

```bash
uv run python fake_dcgm_exporter.py
```

It will serve Prometheus-format metrics on `http://localhost:9400/metrics` by default.

## 5. Start the OpenTelemetry Collector

```bash
otelcol-contrib --config collector.yaml
```

Or with Docker:

```bash
docker run --rm -it \
  --env-file .env \
  -p 4317:4317 \
  -p 9400:9400 \
  -v "$(pwd)/collector.yaml:/etc/otelcol-contrib/config.yaml" \
  otel/opentelemetry-collector-contrib:latest \
  --config /etc/otelcol-contrib/config.yaml
```

## 6. Validate in Databricks

Use the SQL in `databricks_sql.sql` to confirm metrics are arriving. Because Prometheus metrics are translated by the Collector, the metric names in Databricks will typically preserve the DCGM-style names such as:

- `DCGM_FI_DEV_GPU_UTIL`
- `DCGM_FI_DEV_GPU_TEMP`
- `DCGM_FI_DEV_POWER_USAGE`
- `DCGM_FI_DEV_FB_USED`
- `DCGM_FI_DEV_FB_FREE`
- `DCGM_FI_PROF_PCIE_TX_BYTES`
- `DCGM_FI_PROF_PCIE_RX_BYTES`
- `DCGM_FI_DEV_ECC_DBE_VOL_TOTAL`

## Talking track for the customer

- Real NVIDIA environments usually use DCGM and `dcgm-exporter` as the GPU metrics source.
- `dcgm-exporter` typically exposes metrics in Prometheus format on port 9400.
- The OpenTelemetry Collector scrapes those metrics and forwards them to Databricks Zerobus.
- In this demo, the DCGM exporter is simulated, but the collector-to-Databricks path is the same pattern you would use in a real deployment.
