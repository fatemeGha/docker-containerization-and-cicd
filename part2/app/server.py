"""HTTP API for the lab queue.

Bodies are plain text, not JSON:
  GET  /health                  200  ok
  POST /join   {"name": "..."}  200  ticket number, or 400 if the name is rejected
  POST /next                    200  name, or 404 empty

Listen on PORT (default 8000). The queue file is DATA_DIR/queue.txt
(DATA_DIR defaults to /data). main() must bind 0.0.0.0 so the published
port is reachable. serve() must use the host it is given.
"""

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from app.queue import join, take


def serve(host: str, port: int, data_dir: str) -> None:
    queue_file = Path(data_dir) / "queue.txt"
    queue_file.parent.mkdir(parents=True, exist_ok=True)

    class QueueHandler(BaseHTTPRequestHandler):

        def send_text(self, status: int, message: str) -> None:
            body = message.encode("utf-8")

            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/health":
                self.send_text(200, "ok")
            else:
                self.send_text(404, "Not Found")

        def do_POST(self) -> None:
            if self.path == "/join":
                try:
                    content_length = int(self.headers.get("Content-Length", "0"))
                    body = self.rfile.read(content_length).decode("utf-8")

                    data = json.loads(body)
                    name = data["name"]

                    if not isinstance(name, str):
                        raise ValueError("Name must be a string")

                    ticket = join(queue_file, name)
                    self.send_text(200, str(ticket))

                except (ValueError, KeyError, TypeError, UnicodeDecodeError):
                    self.send_text(400, "Invalid name")

            elif self.path == "/next":
                try:
                    name = take(queue_file)
                    self.send_text(200, name)

                except LookupError:
                    self.send_text(404, "empty")

            else:
                self.send_text(404, "Not Found")

    server = ThreadingHTTPServer((host, port), QueueHandler)
    print(f"Server listening on {host}:{port}")

    try:
        server.serve_forever()
    finally:
        server.server_close()


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    data_dir = os.environ.get("DATA_DIR", "/data")
    serve("0.0.0.0", port, data_dir)


if __name__ == "__main__":
    main()
