"""
    A local HTTP server that answers with what it received.

    The tests of the core clients need a real HTTP exchange. This server takes 
    the place of a public service such as httpbin.org, which refuses requests 
    when several test runs reach it together.
"""
import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit


class _EchoHandler(BaseHTTPRequestHandler):
    """
        Answer every request with its method, query string and JSON body.
    """

    def _echo(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        received = self.rfile.read(length)
        body = json.dumps({
            "method": self.command,
            "args": dict(parse_qsl(urlsplit(self.path).query)),
            "json": json.loads(received) if received else None,
        }).encode()

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = _echo
    do_POST = _echo

    def log_message(self, format: str, *args: object) -> None:
        """Keep the output of the tests clean."""


@contextmanager
def run_echo_server() -> Iterator[str]:
    """
        Run the server on a free port of the local machine.

        Returns:
            the address of the server, available until the context ends.
    """
    server = ThreadingHTTPServer(("127.0.0.1", 0), _EchoHandler)
    thread = threading.Thread(target = server.serve_forever, daemon = True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
