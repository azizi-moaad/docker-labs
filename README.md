# Load-Balanced Web Stack

Nginx distributes requests between two Python app containers. Both use one Redis cache and one PostgreSQL database. A monitoring stack collects metrics and logs and raises alerts.

## How it works

- Nginx sends requests to the two app containers in turn (round robin).
- `persistent-db` and `session-cache` are on `backend-net`, which is internal.
- Named volumes keep the data after `docker compose down`.

## Monitoring

```text
apps + exporters -> Prometheus -> Alertmanager -> alerter.py (prints alerts)
container logs   -> Alloy -> Loki
Prometheus + Loki -> Grafana
```

## Run it

From the repository root:

```bash
cd load-balanced-stack
cp ../.env.example .env   # then set POSTGRES_PASSWORD
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d --build
curl http://localhost     # repeat to see served_by change
```

| Service | Address |
| --- | --- |
| Grafana dashboard | http://localhost:3000/d/stack |
| Prometheus targets | http://localhost:9090/targets |
| Alerts | `docker compose -f docker-compose.yml -f docker-compose.monitoring.yml logs -f alerter` |

## Outage test

I stopped the database and recorded what happened in the [incident report](load-balanced-stack/incidents/001-database-outage.md).

![All Prometheus targets up](load-balanced-stack/screenshots/targets-up.png)
![Dashboard during normal traffic](load-balanced-stack/screenshots/dashboard-normal.png)
![Dashboard during the database outage](load-balanced-stack/screenshots/dashboard-outage.png)
![Alerts firing and resolving](load-balanced-stack/screenshots/alerter-logs.png)
![First app errors during the outage](load-balanced-stack/screenshots/app-errors.png)
![The same errors in Loki](load-balanced-stack/screenshots/loki-errors.png)

The alert and Loki screenshots also show a second, shorter database stop at about 20:17.

## Problems I hit and what I learned

- **Container name conflict:** old containers still held the fixed names, so the stack did not start. I removed them and started again.
- **YAML indentation:** pasted config lost its leading spaces and Prometheus exited. The container logs gave the line numbers, and `promtool check config` validates the file.
- **Missing dashboard:** `stack.json` was not at the path Grafana reads. Creating it there and restarting Grafana fixed it.
- **"No such service":** `COMPOSE_FILE` is set per terminal, so a new terminal only saw the base Compose file.
- **Running is not the same as working:** Alloy and Loki were up, but Grafana showed no logs. Loki's own logs showed writes being rejected, and my disk was 99% full. Disabling Loki's disk-full protection brought the logs back.

## Limitations

- This is load balancing, not high availability: everything runs on one host, with a single Nginx, PostgreSQL and Redis.
- Alloy can read the Docker socket, which is powerful access. This is acceptable only for a lab.
- Loki's disk-full protection is disabled.
- Loki logs are lost if its container is removed.
- Alerts are only printed to logs; nobody is notified.
- Grafana's password defaults to `admin` unless `GRAFANA_PASSWORD` is set.
