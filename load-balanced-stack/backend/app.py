import json
import os
import signal
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg
import redis
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter("app_requests_total", "HTTP requests", ["path", "status"])
LATENCY = Histogram("app_request_duration_seconds", "Request duration", ["path"])

HOSTNAME = socket.gethostname()

cache = redis.Redis(
    host=os.environ["REDIS_HOST"],
    port=int(os.getenv("REDIS_PORT", "6379")),
    socket_connect_timeout=2,
    socket_timeout=2,
)


def db():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.getenv("DB_PORT", "5432"),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        dbname=os.environ["DB_NAME"],
        connect_timeout=3,
    )


def init_db():
    with db() as conn:
        # Both app containers start together; the lock stops them racing.
        conn.execute("SELECT pg_advisory_xact_lock(1)")
        conn.execute(
            """CREATE TABLE IF NOT EXISTS visits (
                   id BIGSERIAL PRIMARY KEY,
                   served_by TEXT NOT NULL,
                   created_at TIMESTAMPTZ NOT NULL DEFAULT now()
               )"""
        )


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body):
        label = self.path if self.path in ("/", "/health") else "other"
        REQUESTS.labels(label, str(status)).inc()
        LATENCY.labels(label).observe(time.perf_counter() - self.started)
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/metrics":
            data = generate_latest()
            self.send_response(200)
            self.send_header("Content-Type", CONTENT_TYPE_LATEST)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        self.started = time.perf_counter()
        self.handle_get()

    def handle_get(self):
        if self.path not in ("/", "/health"):
            self.reply(404, {"error": "not found"})
            return
        try:
            if self.path == "/health":
                cache.ping()
                with db() as conn:
                    conn.execute("SELECT 1")
                self.reply(200, {"status": "ok"})
                return
            with db() as conn:
                conn.execute("INSERT INTO visits (served_by) VALUES (%s)", (HOSTNAME,))
                total = conn.execute("SELECT count(*) FROM visits").fetchone()[0]
            hits = cache.incr("hits")
            self.reply(
                200, {"served_by": HOSTNAME, "redis_hits": hits, "db_visits": total}
            )
        except (psycopg.Error, redis.RedisError) as error:
            print(f"dependency error: {error}", file=sys.stderr, flush=True)
            self.reply(503, {"status": "unavailable"})


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    init_db()
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
