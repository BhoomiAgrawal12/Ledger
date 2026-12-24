from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class MockApi:
    """Serves the data/ folder over HTTP so scores can be fetched like a real API."""

    def __init__(self, directory="data", host="127.0.0.1", port=8000):
        handler = partial(SimpleHTTPRequestHandler, directory=directory)
        self.server = ThreadingHTTPServer((host, port), handler)
        self.url = f"http://{host}:{self.server.server_port}"

    def serve(self):
        print(f"mock api running at {self.url} (ctrl+c to stop)")
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            self.server.server_close()
