# Incident 001: database outage

- Date (UTC): 2026-12-28
- Severity: critical
- Type: planned failure test
- Database down: 7 minutes 29 seconds (20:04:02 to 20:11:31)

## Summary
I stopped PostgreSQL on purpose. Requests to `/` returned HTTP 503 until the database was started again. Metrics and alerts worked, but the logs did not show up in Grafana until I fixed Loki afterwards.

## Timeline (UTC)
| Time | Event |
| --- | --- |
| 20:04:02 | Database stopped; the app logged its first error |
| 20:04:10 | App could no longer resolve `persistent-db` |
| 20:04:59 | DependencyDown received |
| 20:05:19 | HighErrorRate received |
| 20:08:09 | HighLatency received |
| 20:11:31 | Database ready to accept connections again |
| 20:11:59 | DependencyDown resolved |
| 20:12:19 | HighErrorRate resolved |
| 20:15:09 | HighLatency resolved |

## Impact
Successful requests fell to zero and requests to `/` returned 503. 95th percentile latency rose from under 0.1 s to about 5 s.

## Detection
DependencyDown arrived first, 57 seconds after the database stopped. I first confirmed the cause with `docker logs`, because Loki had no results. After the fix, the same errors appeared in Loki.

## Root cause
The `core-database` container was stopped. Docker then removed its name from DNS, so the app could not resolve `persistent-db`.

## Resolution
I started the `core-database` container.

## What went well
- Alerts fired and resolved without manual action.
- The dashboard showed which dependency was down.

## What to improve
- Failing requests took about 5 s to return an error.
- Nothing warned me that logs had stopped reaching Loki. My disk was 99% full, above Loki's 90% write-throttling threshold. Disabling that protection and recreating Loki and Alloy brought the logs back.

## Actions
- [ ] Make requests fail faster when the database is unreachable
- [ ] Free disk space and turn Loki's disk-full protection back on
- [ ] Add an alert for low disk space and for Loki rejecting writes

## Note
The database was stopped a second time at about 20:17, after this incident had resolved. The alerts and Loki screenshots also show that run, which is not counted above.
