# Uptime Monitor

A small service health monitoring platform I built to learn Linux, Docker, Kubernetes and PostgreSQL.

## What it does
- A Python probe checks three targets every 30 seconds: Google and GitHub over HTTP, and Cloudflare DNS (1.1.1.1:53) over TCP.
- Each result (success, latency, status code) is stored in PostgreSQL.
- Grafana shows uptime and latency on a dashboard.

## Components
| Part | Tech |
|---|---|
| probe/ | Python script packaged as a Docker image |
| db/ | PostgreSQL 16 with schema in init.sql (tables: targets, check_results) |
| grafana/ | Grafana with a provisioned PostgreSQL data source |
| k8s/ | Kubernetes manifests: Deployments, Services, PVCs |
| docker-compose.yml | Runs the whole stack locally with Docker Compose |

## Run with Docker Compose
1. Create a `.env` file with the database and Grafana passwords (see docker-compose.yml for the variable names). It is git-ignored.
2. Run `docker compose up -d`.
3. Open Grafana at http://localhost:3000.

## Run on Kubernetes (kind)
The manifests in `k8s/` run everything in a `monitoring` namespace on a local kind cluster, using a Secret for credentials, ConfigMaps for the schema and data source, and PersistentVolumeClaims for data.

## Roadmap
- [x] GitHub Actions pipeline to build and push the probe image
- [x] Deploy to an Azure VM (own VNet, subnet and network security group) with Docker Compose
- [ ] Jenkins pipeline
- [ ] Terraform for the AWS setup
