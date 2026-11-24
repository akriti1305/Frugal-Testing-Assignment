"""
Pytest configuration and shared fixtures for Q1 UI Automation.
"""

import sys
import time
import threading
from pathlib import Path
import pytest
import requests
import uvicorn

TESTS_DIR = Path(__file__).resolve().parent
Q1_DIR = TESTS_DIR.parent
sys.path.insert(0, str(Q1_DIR))

from app.main import app

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000
BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


class SharedUvicornServer(threading.Thread):
    def __init__(self, host=SERVER_HOST, port=SERVER_PORT):
        super().__init__(daemon=True)
        config = uvicorn.Config(app=app, host=host, port=port, log_level="warning")
        self.server = uvicorn.Server(config=config)

    def run(self):
        self.server.run()

    def stop(self):
        self.server.should_exit = True


_server_instance = None
_server_lock = threading.Lock()


@pytest.fixture(scope="session", autouse=True)
def ensure_sandbox_server_running():
    """Starts the FrugalMart sandbox server once for the entire pytest session."""
    global _server_instance
    with _server_lock:
        # Check if already running
        already_up = False
        try:
            res = requests.get(f"{BASE_URL}/api/health", timeout=0.5)
            if res.status_code == 200:
                already_up = True
        except Exception:
            already_up = False

        if not already_up:
            _server_instance = SharedUvicornServer()
            _server_instance.start()

            # Wait for readiness
            max_wait = 10
            t0 = time.time()
            ready = False
            while time.time() - t0 < max_wait:
                try:
                    res = requests.get(f"{BASE_URL}/api/health", timeout=0.5)
                    if res.status_code == 200:
                        ready = True
                        break
                except Exception:
                    time.sleep(0.15)
            if not ready:
                pytest.fail("Failed to start FrugalMart sandbox server for test session")

    yield BASE_URL

