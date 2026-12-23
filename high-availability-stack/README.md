# High-Availability Web Architecture

This blueprint implements a multi-container, load-balanced application tier designed for scale and defense-in-depth security, completely isolating the data layers from direct public access routing.

## Structural Highlights

* **Edge Routing Load Balancing:** Nginx acts as an entry router running an internal upstream block to distribute incoming traffic smoothly across separate computational targets.
* **Network Isolation:** The database (`persistent-db`) and the runtime cache (`session-cache`) are strictly confined to the `backend-net` scope, blocking public internet access entirely.
* **Volume Persistence:** Named volume data mappings ensure database records survive complete workspace container lifecycles (`docker compose down`).

## Current Limitations

* Everything runs on one host with a single Nginx proxy, so this is not full high availability.
* PostgreSQL and Redis each run as a single instance.

## Getting Started

1. Configure credentials by copying the template variable store from the root directory into this folder:

```bash
cp ../.env.example .env

```

1. Launch the orchestration matrix in detached mode:

```bash
docker compose up -d

```

1. Verify the load balancer's upstream distribution logic by querying the endpoint multiple times:

```bash
curl http://localhost

```

Each response is JSON showing which container served it, a hit counter from Redis and a visit count from PostgreSQL.
