import subprocess
import sys
import time
from pathlib import Path
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

ROOT_DIR = Path(__file__).resolve().parent
TARGET_FILE = "d3_master.xlsx"
PYTHON_EXE = ROOT_DIR / ".venv" / "Scripts" / "python.exe"
SYNC_SCRIPT = ROOT_DIR / "sync.py"
COOLDOWN_SECONDS = 3.0
WRITE_DELAY_SECONDS = 1.0


class ExcelSyncHandler(FileSystemEventHandler):
    def __init__(self) -> None:
        super().__init__()
        self.last_sync_time = 0.0

    def _maybe_sync(self, path_str: str) -> None:
        name = Path(path_str).name
        if name.startswith("~$"):
            return
        if name.lower() != TARGET_FILE.lower():
            return

        now = time.monotonic()
        if now - self.last_sync_time < COOLDOWN_SECONDS:
            return

        self.last_sync_time = now
        print(f"[{time.strftime('%H:%M:%S')}] Change detected in {TARGET_FILE}. Waiting {WRITE_DELAY_SECONDS:.0f}s for Excel...")
        time.sleep(WRITE_DELAY_SECONDS)

        try:
            python_cmd = str(PYTHON_EXE) if PYTHON_EXE.exists() else sys.executable
            subprocess.run([python_cmd, str(SYNC_SCRIPT)], cwd=ROOT_DIR, check=True)
        except subprocess.CalledProcessError as exc:
            print(f"[{time.strftime('%H:%M:%S')}] Sync failed (exit code {exc.returncode}).")
        except Exception as exc:
            print(f"[{time.strftime('%H:%M:%S')}] Error running sync.py: {exc}")
        finally:
            self.last_sync_time = time.monotonic()

    def on_modified(self, event) -> None:
        if not event.is_directory:
            self._maybe_sync(event.src_path)

    def on_created(self, event) -> None:
        if not event.is_directory:
            self._maybe_sync(event.src_path)

    def on_moved(self, event) -> None:
        if not event.is_directory:
            self._maybe_sync(event.dest_path)


def main() -> None:
    handler = ExcelSyncHandler()
    observer = Observer()
    observer.schedule(handler, str(ROOT_DIR), recursive=False)
    observer.start()
    print(f"Watching {TARGET_FILE} for saves (press Ctrl+C to stop)...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping watcher...")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
