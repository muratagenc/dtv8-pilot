from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from .store import Store

STORE = Store("data.json")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        key = q.get("key", [""])[0]
        value = STORE.get(key)
        self.send_response(200 if value is not None else 404)
        self.end_headers()
        self.wfile.write(str(value).encode())

    def do_POST(self):
        q = parse_qs(urlparse(self.path).query)
        STORE.set(q["key"][0], q["value"][0])
        self.send_response(204)
        self.end_headers()


def main(port=8080):
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
