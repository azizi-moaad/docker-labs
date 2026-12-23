# Docker Infrastructure Labs

Hands-on Docker labs covering multi-container setups with Compose, health checks and CI.

## Available Blueprints

* **[High-Availability Stack](./high-availability-stack):** Implements a load-balanced web infrastructure featuring automated Nginx traffic distribution, isolated backend application tiers, and a Redis cache and PostgreSQL database with persistent volumes.
* *(More infrastructure blueprints coming soon...)*

## Core Architecture Concepts Demonstrated

* **Network Decoupling:** Complete segregation of data-layer networks from public-facing edge proxies.
* **Declarative Orchestration:** Reproducible environments engineered using multi-container Compose states.
* **Automated CI/CD Validation:** Automated syntax validation and configuration verification on pushes and pull requests to main.
