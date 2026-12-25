# Uptime Monitor

A small service-monitoring platform I built to learn Linux, Docker, Kubernetes, PostgreSQL, CI/CD and Azure. A Python probe checks a few public services every 30 seconds, stores the results in PostgreSQL, and Grafana shows uptime and latency.

![Grafana dashboard](docs/SCREENSHOT-NAME.png)

## What it does
- Checks Google and GitHub over HTTP, and Cloudflare DNS (1.1.1.1:53) over TCP
- Records success, latency and errors in PostgreSQL 16 (`targets`, `check_results`)
- Shows a "Service Health" dashboard in Grafana: latency per target, uptime % and current status

## Components
| Part | Technology | Purpose |
|---|---|---|
| probe | Python, Docker | Runs the checks and writes results |
| db | PostgreSQL 16 | Stores targets and check results |
| grafana | Grafana | Dashboard, connected to the database |

## Architecture
```
Developer -> GitHub (push to main)
                |
        GitHub Actions
        1. build job: builds the probe image, pushes it to Docker Hub
        2. deploy job: runs on a self-hosted runner on the Azure VM
                |
        Azure VM (Docker Compose)
        probe -> PostgreSQL <- Grafana
```

## CI/CD
- A push to `main` that changes `probe/` starts the workflow in `.github/workflows/build.yml`.
- The build job builds the image and pushes it to Docker Hub (`suhailmik/uptime-probe`), tagged `latest` and with the commit SHA.
- The deploy job runs on a self-hosted runner installed on the Azure VM. It pulls the repo and the new image and restarts the stack with `docker compose up -d`.
- The runner only connects outward to GitHub, so SSH on the VM stays closed to everyone except my own IP.
- The workflow runs only on pushes to `main`, never on pull requests, because the runner is self-hosted and the repo is public.

## Azure setup
- Resource group, virtual network (10.0.0.0/16), subnet (10.0.1.0/24) and a network security group
- Ubuntu 24.04 VM (Standard B2ls_v2) with Docker and Docker Compose
- SSH allowed only from my IP; PostgreSQL and Grafana are bound to localhost, and I reach Grafana through an SSH tunnel
- Passwords are kept in a `.env` file on the VM, which is git-ignored

## Run locally with Docker Compose
1. Create a `.env` file with `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` and `GRAFANA_PASSWORD`.
2. Start the stack:
```
docker compose up -d
```
3. Open Grafana at http://localhost:3000.

## Run on Kubernetes (kind)
The manifests in `k8s/` run the same stack on a local kind cluster in the `monitoring` namespace: Deployments for db, probe and grafana, PersistentVolumeClaims for the data, and a Secret for the database credentials. I used this to practise Kubernetes; the Azure deployment uses Docker Compose.

## Roadmap
- [x] GitHub Actions pipeline to build and push the probe image
- [x] Deploy to an Azure VM (own VNet, subnet and network security group) with Docker Compose
- [x] Automatic deployment from the pipeline (self-hosted runner on the VM)
- [ ] Export the Grafana dashboard as code
- [ ] Jenkins pipeline
- [ ] Terraform for the Azure setup
