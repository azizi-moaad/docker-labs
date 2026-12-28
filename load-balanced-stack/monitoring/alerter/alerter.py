import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def format_alert(alert):
    name = alert["labels"].get("alertname", "unknown")
    summary = alert["annotations"].get("summary", "")
    return f"[{alert['status'].upper()}] {name}: {summary} (since {alert['startsAt']})"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            body = self.rfile.read(int(self.headers["Content-Length"]))
            for alert in json.loads(body)["alerts"]:
                print(format_alert(alert), flush=True)
            self.send_response(200)
        except Exception as error:
            print(f"alert failed: {error}", flush=True)
            self.send_response(500)
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 5000), Handler).serve_forever()
