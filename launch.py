"""Optional local launcher for Study Kit (Python 3.8+)."""

import argparse
import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Timer


HTML = Path(__file__).with_name("index.html")
DEFAULT_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "StudyKit" / "study.json"
HOST = "127.0.0.1"
PORT = 8770
MAX_BYTES = 20_000_000


def read_state(path):
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return None, {"revision": 0, "data": None}

    try:
        state = json.loads(raw)
        if (type(state["revision"]) is not int or state["revision"] < 0
                or not isinstance(state["data"], dict)):
            raise ValueError("Invalid data file")
        return raw, state
    except (KeyError, TypeError, ValueError):
        return raw, {"revision": 0, "data": None, "unreadable": True}


def write_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    try:
        with temporary.open("wb") as target:
            target.write(data)
            target.flush()
            os.fsync(target.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, mime="text/plain; charset=utf-8"):
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def expected_host(self):
        return f"{HOST}:{self.server.server_port}"

    def do_GET(self):
        if self.headers.get("Host") != self.expected_host() or self.path != "/":
            self.reply(404, "Unknown address")
            return
        try:
            _, state = read_state(self.server.data_path)
            boot = json.dumps(dict(state, path=str(self.server.data_path))).replace("<", r"\u003c")
            page = HTML.read_text(encoding="utf-8").replace("/*DISK_BOOT*/", "window.studyDisk=" + boot + ";", 1)
            self.reply(200, page, "text/html; charset=utf-8")
        except OSError:
            self.reply(500, "Could not open Study Kit or its data file")

    def do_POST(self):
        if (self.path != "/save" or self.headers.get("Origin") != "http://" + self.expected_host()
                or self.headers.get("Host") != self.expected_host()
                or self.headers.get("Content-Type") != "application/json"):
            self.reply(403, "Invalid request")
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BYTES:
                self.reply(413, "Invalid size")
                return
            path = self.server.data_path
            raw, current = read_state(path)
            if self.headers.get("If-Match") != str(current["revision"]):
                self.reply(409, "Reload to get the latest saved version")
                return
            restoring = self.headers.get("X-Study-Kit-Restore") == "1"
            if current.get("unreadable") and not restoring:
                self.reply(409, "Restore a valid backup before saving")
                return
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict) or payload.get("schema") != 3:
                self.reply(400, "Invalid study data")
                return
            next_revision = current["revision"] + 1
            encoded = json.dumps({"revision": next_revision, "data": payload}, ensure_ascii=False).encode("utf-8")
            if restoring and raw is not None:
                write_file(path.with_suffix(".previous.json"), raw)
            write_file(path, encoded)
            self.reply(200, str(next_revision))
        except (TypeError, ValueError):
            self.reply(400, "Invalid data")
        except OSError:
            self.reply(500, "Could not save the study file")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="alternate path for the study data")
    parser.add_argument("--port", type=int, default=PORT, help="local server port")
    parser.add_argument("--no-browser", action="store_true", help="print the address without opening the browser")
    args = parser.parse_args()
    with HTTPServer((HOST, args.port), Handler) as server:
        server.data_path = args.data
        address = f"http://{HOST}:{server.server_port}/"
        print(f"Study Kit: {address}\nData: {args.data}\nPress Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            Timer(0.1, webbrowser.open, args=(address,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
