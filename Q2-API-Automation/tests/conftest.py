"""
Pytest configuration and server lifecycle fixtures for Q2 API Automation.
Spawns the local Q2 FastAPI server on 127.0.0.1:8001.
"""

import sys
import threading
import time
from pathlib import Path
import pytest
import requests
import uvicorn

TESTS_DIR = Path(__file__).resolve().parent
Q2_DIR = TESTS_DIR.parent
sys.path.insert(0, str(Q2_DIR))

from q2_app.main import app

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8001
BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


class Q2UvicornServer(threading.Thread):
    def __init__(self, host=SERVER_HOST, port=SERVER_PORT):
        super().__init__(daemon=True)
        config = uvicorn.Config(app=app, host=host, port=port, log_level="warning")
        self.server = uvicorn.Server(config=config)

    def run(self):
        self.server.run()

    def stop(self):
        self.server.should_exit = True


_q2_server_instance = None
_q2_server_lock = threading.Lock()


@pytest.fixture(scope="session", autouse=True)
def ensure_q2_server_running():
    """Starts the Q2 local booking server on port 8001 once for the test session."""
    global _q2_server_instance
    with _q2_server_lock:
        already_up = False
        try:
            res = requests.get(f"{BASE_URL}/health", timeout=0.5)
            if res.status_code == 200:
                already_up = True
        except Exception:
            already_up = False

        if not already_up:
            _q2_server_instance = Q2UvicornServer()
            _q2_server_instance.start()

            # Wait for readiness
            max_wait = 10
            t0 = time.time()
            ready = False
            while time.time() - t0 < max_wait:
                try:
                    res = requests.get(f"{BASE_URL}/health", timeout=0.5)
                    if res.status_code == 200:
                        ready = True
                        break
                except Exception:
                    time.sleep(0.1)

            if not ready:
                pytest.fail("Failed to start Q2 local booking server on port 8001")

    yield BASE_URL


@pytest.fixture(autouse=True)
def reset_q2_state_before_each_test():
    """Resets server in-memory store before each test to guarantee complete isolation."""
    try:
        requests.post(f"{BASE_URL}/api/reset", timeout=1.0)
    except Exception:
        pass
    yield

