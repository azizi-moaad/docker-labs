# Load-Balanced Web Stack

Nginx distributes requests between two Python app containers. Both use one Redis cache and one PostgreSQL database.

## How it works

- Nginx sends requests to the two app containers in turn (round robin).
- `persistent-db` and `session-cache` are only on `backend-net`, which is internal.
- Named volumes keep the data after `docker compose down`.

## Limitations

This is load balancing, not high availability: everything runs on one host, with a single Nginx, PostgreSQL and Redis.

## Run it

From this folder:

```bash
cp ../.env.example .env   # then set POSTGRES_PASSWORD
docker compose up -d --wait
curl http://localhost     # repeat to see served_by change
```
