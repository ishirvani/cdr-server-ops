from http.server import BaseHTTPRequestHandler, HTTPServer
import json


def health():
    return {"status": "ok", "service": "cdr-api"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(health()).encode())
        else:
            self.send_error(404)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
