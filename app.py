import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/', '/health', '/appointments'):
            self.send_error(404)
            return

        data = {
            'service': 'MediConnect',
            'version': os.getenv('APP_VERSION', 'v1'),
            'environment': os.getenv('APP_ENV', 'local')
        }

        if self.path == '/health':
            data = {'status': 'ok'}

        if self.path == '/appointments':
            data = {
                'slots': ['09:00', '10:30', '14:00'],
                'clinic': 'Demo clinic',
                'synthetic': True
            }

        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    HTTPServer(('0.0.0.0', 8080), Handler).serve_forever()
