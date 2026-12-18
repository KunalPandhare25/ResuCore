"""Start the local ResuCore services and open the authentication gateway."""

import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, build_opener


BASE_DIR = Path(__file__).resolve().parent
STARTUP_TIMEOUT = 90
HTTP = build_opener(ProxyHandler({}))


def local_port(url):
    """Accept only local development URLs with an explicit port."""
    parsed = urlsplit(url)
    if (
        parsed.scheme != "http"
        or parsed.hostname not in {"127.0.0.1", "localhost"}
        or parsed.port is None
        or not 1 <= parsed.port <= 65535
        or parsed.path not in {"", "/"}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(
            "Use local HTTP URLs with explicit ports in .env."
        )
    return parsed.hostname, parsed.port


def ensure_port_available(host, port):
    try:
        connection = socket.create_connection((host, port), timeout=0.5)
    except OSError:
        return
    connection.close()
    raise RuntimeError(
        f"Port {port} is already in use. Stop the existing service and retry."
    )


def check_processes(processes):
    for name, process in processes:
        if process.poll() is not None:
            raise RuntimeError(
                f"{name} stopped with exit code {process.returncode}. "
                "Review the terminal output."
            )


def wait_for_services(processes, urls):
    deadline = time.monotonic() + STARTUP_TIMEOUT
    pending = dict(urls)
    while pending and time.monotonic() < deadline:
        check_processes(processes)
        for name, url in list(pending.items()):
            try:
                with HTTP.open(url, timeout=2) as response:
                    if response.status == 200:
                        pending.pop(name)
                        print(f"{name} is ready.", flush=True)
            except (OSError, URLError):
                pass
        if pending:
            time.sleep(0.4)
    if pending:
        raise RuntimeError(
            "Startup timed out waiting for: " + ", ".join(pending)
        )
    check_processes(processes)


def stop_processes(processes):
    """Stop only child processes created by this launcher."""
    for _, process in reversed(processes):
        if process.poll() is None:
            process.terminate()
    for _, process in reversed(processes):
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def main():
    processes = []
    try:
        from utils.browser_auth_config import (
            BrowserAuthConfig,
            validate_browser_auth_config,
        )

        validate_browser_auth_config()
        auth_url = BrowserAuthConfig.AUTH_URL.rstrip("/")
        app_url = BrowserAuthConfig.APP_URL.rstrip("/")
        auth_host, auth_port = local_port(auth_url)
        app_host, app_port = local_port(app_url)

        if auth_host != app_host or auth_port == app_port:
            raise ValueError(
                "Use the same hostname and different ports for both URLs."
            )

        ensure_port_available(auth_host, auth_port)
        ensure_port_available(app_host, app_port)

        print("Starting ResuCore...", flush=True)
        services = [
            (
                "Authentication gateway",
                [
                    sys.executable, "-m", "uvicorn", "auth_gateway:app",
                    "--host", "127.0.0.1", "--port", str(auth_port),
                ],
            ),
            (
                "Streamlit workspace",
                [
                    sys.executable, "-m", "streamlit", "run", "app.py",
                    "--server.address=127.0.0.1",
                    f"--server.port={app_port}",
                    "--server.headless=true",
                ],
            ),
        ]

        for name, command in services:
            processes.append((name, subprocess.Popen(command, cwd=BASE_DIR)))

        wait_for_services(
            processes,
            {
                "Authentication gateway": auth_url + "/auth/login",
                "Streamlit workspace": app_url + "/_stcore/health",
            },
        )

        # The gateway's root route chooses login or the existing session.
        print(f"Open ResuCore: {auth_url}/", flush=True)
        print("Press Ctrl+C to stop both services.", flush=True)
        webbrowser.open(auth_url + "/")

        while True:
            check_processes(processes)
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\nStopping ResuCore...", flush=True)
        return 0
    except Exception as error:
        print(f"Startup failed: {error}", file=sys.stderr, flush=True)
        return 1
    finally:
        stop_processes(processes)


if __name__ == "__main__":
    sys.exit(main())
