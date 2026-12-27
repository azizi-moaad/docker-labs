# Docker Labs

Multi-container setups with Docker Compose, health checks and CI.

## Projects

- [Load-balanced stack](./load-balanced-stack): Nginx in front of two Python app containers, with Redis and PostgreSQL on an internal network.

## What it practises

- The database and cache sit on an internal network with no published ports.
- Services wait for their dependencies to pass health checks.
- GitHub Actions validates the Compose file, builds the image and runs a smoke test.
