# Monitoring Stack

[![CI](https://github.com/jainilpatelwork-lgtm/monitoring-stack/actions/workflows/ci.yml/badge.svg)](https://github.com/jainilpatelwork-lgtm/monitoring-stack/actions/workflows/ci.yml)

Network health checks collected by Prometheus and shown in a Grafana dashboard, all running in containers.

    exporter (Python)  <-  scraped by Prometheus  <-  queried by Grafana

![Grafana dashboard] (docs/dashboard.png)

## What it does
- A custom Python exporter runs ping and TCP checks in parallel and publishes them as Prometheus metrics
- Prometheus scrapes the exporter every 15 seconds and evaluates a `TargetDown` alert rule
- Grafana loads its data source and the "Network Health" dashboard from files, so there is no manual setup

## Run it
Requires Docker (or Podman with the Docker CLI emulation).

    echo "GRAFANA_PASSWORD=choose-your-own" > .env
    docker compose up -d --build

- Grafana: http://localhost:3000 (user `admin`), dashboard "Network Health"
- Prometheus: http://localhost:9090 (Status > Targets, and Alerts)

Stop with `docker compose down`. The `.env` file is not committed.

## Configure
Edit `exporter/config.json`, then run `docker compose up -d --build`.

## Tests

    python3 -m unittest discover -s tests -t .

## Notes
The alert rule shows up in Prometheus. No notifications are sent yet.
