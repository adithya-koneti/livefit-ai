import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
API_HEALTH_URL = "http://127.0.0.1:8000/health"


def wait_for_api(process: subprocess.Popen, timeout: float = 30) -> None:
    deadline = time.monotonic() + timeout
    last_error = "no health response received"

    while time.monotonic() < deadline:
        exit_code = process.poll()
        if exit_code is not None:
            raise RuntimeError(f"FastAPI exited before becoming ready (exit code {exit_code}).")

        try:
            with urlopen(API_HEALTH_URL, timeout=1) as response:
                if response.status == 200:
                    return
                last_error = f"health endpoint returned HTTP {response.status}"
        except (URLError, TimeoutError) as exc:
            last_error = str(exc)
        time.sleep(0.25)

    raise RuntimeError(f"FastAPI did not become ready within {timeout:g} seconds: {last_error}")


def stop_processes(processes: list[tuple[str, subprocess.Popen]]) -> None:
    for _, process in reversed(processes):
        if process.poll() is None:
            process.terminate()

    for _, process in reversed(processes):
        if process.poll() is None:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def main() -> int:
    environment = os.environ.copy()
    environment["PYTHONUNBUFFERED"] = "1"
    processes: list[tuple[str, subprocess.Popen]] = []

    try:
        print("Starting FastAPI...", flush=True)
        api_process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
            ],
            cwd=PROJECT_ROOT,
            env=environment,
        )
        processes.append(("FastAPI", api_process))
        wait_for_api(api_process)

        print("Starting Streamlit...", flush=True)
        ui_process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "ui/app.py",
                "--server.address",
                "127.0.0.1",
                "--server.port",
                "8501",
            ],
            cwd=PROJECT_ROOT,
            env=environment,
        )
        processes.append(("Streamlit", ui_process))
        print("LiveFit AI is running at http://127.0.0.1:8501. Press Ctrl+C to stop both services.", flush=True)

        while True:
            for name, process in processes:
                exit_code = process.poll()
                if exit_code is not None:
                    raise RuntimeError(f"{name} exited with code {exit_code}.")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping LiveFit AI services...", flush=True)
    except RuntimeError as exc:
        print(f"Startup/runtime error: {exc}", file=sys.stderr, flush=True)
        return 1
    finally:
        stop_processes(processes)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
