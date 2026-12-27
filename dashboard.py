"""Local dashboard for the industrial sensor simulation."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from sensor_agents import run_experiment

PAGE = Path(__file__).with_name('dashboard.html')


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, data, content_type):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == '/':
            self.respond(200, PAGE.read_bytes(), 'text/html; charset=utf-8')
        elif url.path == '/api/run':
            try:
                params = parse_qs(url.query)
                samples = int(params.get('samples', ['2000'])[0])
                seed = int(params.get('seed', ['42'])[0])
                if not 1 <= samples <= 10000 or not 0 <= seed <= 2147483647:
                    raise ValueError('Samples must be 1–10000 and seed must be 0–2147483647.')
                report, logs = run_experiment(samples, seed)
                body = json.dumps({'report': report, 'logs': logs}).encode('utf-8')
                self.respond(200, body, 'application/json')
            except (ValueError, TypeError) as exc:
                self.respond(400, json.dumps({'error': str(exc)}).encode(), 'application/json')
        else:
            self.respond(404, b'Not found', 'text/plain; charset=utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        print(f'Dashboard: http://127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
