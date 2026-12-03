"""Small web app for testing a Dockerfile site: Python standard library only, no dependencies."""
import html
import json
import os
import platform
import socket
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = int(os.environ.get("PORT", "8000"))
# Add a persistent folder "data" in the panel to keep the counter across deploys.
# It is relative to the WORKDIR (/app), so it lands at /app/data.
DATA_DIR = Path("data")
STARTED = datetime.now(timezone.utc)
memory_visits = 0


def count_visit():
    """Count in data/visits.txt when the persistent folder exists, else in memory."""
    global memory_visits
    counter = DATA_DIR / "visits.txt"
    try:
        visits = int(counter.read_text()) + 1 if counter.exists() else 1
        counter.write_text(str(visits))
        return visits, "the persistent folder data/"
    except OSError:
        memory_visits += 1
        return memory_visits, "memory, resets on deploy (no persistent folder)"


def read_only_root():
    try:
        Path("probe").write_text("x")
        Path("probe").unlink()
        return False
    except OSError:
        return True


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            return self.send(200, "application/json", json.dumps({"ok": True}))
        if self.path != "/":
            return self.send(404, "text/plain; charset=utf-8", "Not found")

        visits, where = count_visit()
        rows = {
            "Python": platform.python_version(),
            "Host": socket.gethostname(),
            "User": f"uid {os.getuid()}",
            "Port": PORT,
            "Started": STARTED.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "Visits": f"{visits} (stored in {where})",
            "Read-only filesystem": "yes" if read_only_root() else "no",
            "GREETING": os.environ.get("GREETING", "(not set: add it under Environment variables)"),
            "DATABASE_URL": "set" if os.environ.get("DATABASE_URL") else "not set (add a database under Data)",
        }
        table = "".join(
            f"<tr><th>{html.escape(k)}</th><td>{html.escape(str(v))}</td></tr>" for k, v in rows.items()
        )
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dockerfile site</title>
<style>
  body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 40rem; margin: 3rem auto; padding: 0 1rem; color: #222; }}
  h1 {{ font-size: 1.6rem; margin-bottom: .25rem; }}
  p {{ color: #555; margin-top: 0; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 1.5rem; }}
  th, td {{ text-align: left; padding: .4rem .6rem; border-bottom: 1px solid #e5e5e5; vertical-align: top; }}
  th {{ width: 12rem; font-weight: 600; }}
</style>
</head>
<body>
<h1>Hello from a Dockerfile site</h1>
<p>Built on GitHub Actions, pulled from ghcr.io and run by mini-paas.</p>
<table>{table}</table>
</body>
</html>"""
        self.send(200, "text/html; charset=utf-8", page)

    def send(self, status, content_type, body):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        # One line per request on stdout, shown under App output.
        print(f"{self.address_string()} {fmt % args}", flush=True)


if __name__ == "__main__":
    print(f"Listening on 0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
