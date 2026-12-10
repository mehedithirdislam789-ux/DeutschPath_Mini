
import socket
import threading
import time

import uvicorn
import webview

from app.main import app


HOST = "127.0.0.1"
PORT = 8000
URL = f"http://{HOST}:{PORT}"


def wait_for_server(timeout=15):
    """Wait until the local FastAPI server is ready."""
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        try:
            with socket.create_connection((HOST, PORT), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.2)

    return False


def main():
    config = uvicorn.Config(
        app,
        host=HOST,
        port=PORT,
        log_level="warning",
        access_log=False,
    )

    server = uvicorn.Server(config)

    server_thread = threading.Thread(
        target=server.run,
        daemon=True,
    )
    server_thread.start()

    if not wait_for_server():
        server.should_exit = True
        server_thread.join(timeout=5)
        raise RuntimeError(
            "DeutschPath Mini server could not start."
        )

    try:
        webview.create_window(
            title="DeutschPath Mini",
            url=URL,
            width=1200,
            height=800,
            min_size=(900, 600),
        )

        webview.start(debug=False)

    finally:
        server.should_exit = True
        server_thread.join(timeout=5)


if __name__ == "__main__":
    main()
