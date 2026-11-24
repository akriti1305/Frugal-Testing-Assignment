"""
Pytest fixtures and local HTTP server lifecycle for Q3 Shadow DOM testing.
Binds to 127.0.0.1:8002 to serve the Q3 testbed.
"""

import functools
import http.server
import threading
import time
from pathlib import Path
import pytest
import requests

TESTS_DIR = Path(__file__).resolve().parent
Q3_DIR = TESTS_DIR.parent
TESTBED_DIR = Q3_DIR / "testbed"

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8002
BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(TESTBED_DIR), **kwargs)

    def log_message(self, format, *args):
        # Silence standard HTTP access logging in test runs
        pass


class Q3ServerThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        handler = functools.partial(QuietHandler)
        self.server = http.server.HTTPServer((SERVER_HOST, SERVER_PORT), handler)

    def run(self):
        self.server.serve_forever()

    def stop(self):
        self.server.shutdown()


_q3_server = None
_q3_lock = threading.Lock()


@pytest.fixture(scope="session", autouse=True)
def ensure_q3_testbed_running():
    global _q3_server
    with _q3_lock:
        already_up = False
        try:
            r = requests.get(f"{BASE_URL}/index.html", timeout=0.5)
            if r.status_code == 200:
                already_up = True
        except Exception:
            already_up = False

        if not already_up:
            _q3_server = Q3ServerThread()
            _q3_server.start()

            t0 = time.time()
            ready = False
            while time.time() - t0 < 5:
                try:
                    r = requests.get(f"{BASE_URL}/index.html", timeout=0.5)
                    if r.status_code == 200:
                        ready = True
                        break
                except Exception:
                    time.sleep(0.05)

            if not ready:
                pytest.fail("Failed to start Q3 testbed server on port 8002")

    yield BASE_URL

