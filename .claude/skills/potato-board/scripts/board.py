#!/usr/bin/env python3
"""potato-board: a local status board for specs/ (stdlib only).

Usage:
  board.py [--root DIR] [--port N] [--no-open]

Serves board.html and a small JSON API on 127.0.0.1, port N (default 8765) or the
next free one (--port 0 lets the system pick), prints the URL and opens it in the
default browser unless --no-open. Stop it with Ctrl+C.

Routes:
  GET  /                       the page (board.html next to this script's folder)
  GET  /api/state              product, level and gates, progress, cards, hash
  GET  /api/file?path=specs/.. raw Markdown of a file under specs/
  POST /api/level {"level": N} store the level in specs/settings.md (the only write)

Requests whose Host is not 127.0.0.1:<port> or localhost:<port>, and POSTs whose
Origin is set and does not match, get 403.
"""
import hashlib
import http.server
import json
import os
import re
import sys
import threading
import urllib.parse
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "potato-spec", "scripts"))
import spectool  # noqa: E402  (shared parsing, see potato-spec)

PAGE = os.path.normpath(os.path.join(HERE, "..", "board.html"))
DEFAULT_PORT = 8765
PORT_TRIES = 50
NUMBER_RE = re.compile(r"^(\d{3})-")
TITLE_RE = re.compile(r"^#\s+(?:Plan:\s*|Fix:\s*)?(.+?)\s*$", re.M)
FILE_ORDER = ["brief.md", "research.md", "spec.md", "plan.md", "fix.md"]


def read_text(path: str) -> str | None:
    """File text, '' when missing, None when it cannot be read."""
    if not os.path.isfile(path):
        return ""
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def md_files(root: str, folder: str) -> list[str]:
    """Markdown files of a folder as root-relative paths, known names first."""
    path = os.path.join(root, folder)
    if not os.path.isdir(path):
        return []
    names = sorted(n for n in os.listdir(path) if n.endswith(".md") and os.path.isfile(os.path.join(path, n)))
    names.sort(key=lambda n: FILE_ORDER.index(n) if n in FILE_ORDER else len(FILE_ORDER))
    return [f"{folder}/{n}" for n in names]


def agent_decisions(texts: list[str]) -> int:
    return sum(len(spectool.AGENT_RE.findall(text)) for text in texts)


def feature_column(st: dict) -> str:
    """Board column of a feature folder from spectool.state()."""
    if st["spec"] == "Done":
        return "Done"
    if st["spec"] == "-":
        return "Backlog"
    if st["spec"] != "Approved":
        return "Spec"
    if st["plan"] != "Approved":
        return "Plan"
    if st["open"] or not st["outcome"]:
        return "Building"
    return "Review"


def feature_status(st: dict) -> str:
    if st["spec"] == "-":
        return "no spec yet"
    parts = [f"spec {st['spec']}"]
    if st["plan"] != "-":
        parts.append(f"plan {st['plan']}")
    if st["spec"] != "Done" and st["plan"] == "Approved":
        if st["open"]:
            parts.append(f"{st['open']} steps open")
        elif st["verdict"] == "Pass" and st["evaluation"] != "Fail":
            parts.append("ready to ship")
    return ", ".join(parts)


def folder_card(root: str, folder: str) -> dict:
    """Card for an existing spec or fix folder (root-relative, 'specs/NNN-slug')."""
    path = os.path.join(root, folder)
    files = md_files(root, folder)
    texts = [read_text(os.path.join(root, f)) for f in files]
    card = {"n": NUMBER_RE.match(os.path.basename(folder)).group(1), "title": "", "folder": folder,
            "column": "Backlog", "status": "unknown", "verdict": "-", "evaluation": "-", "open_findings": 0,
            "agent_decisions": agent_decisions([t for t in texts if t]), "files": files, "flags": [],
            "roadmap": None}
    if any(t is None for t in texts):
        card["flags"].append("unreadable file")
    try:
        st = spectool.state(path)
    except (OSError, UnicodeDecodeError):
        card["flags"].append("unreadable file")
        return card
    main_text = read_text(os.path.join(path, "fix.md" if st["kind"] == "fix" else "spec.md")) or ""
    title = TITLE_RE.search(main_text)
    card["title"] = title.group(1) if title else os.path.basename(folder)[4:].replace("-", " ")
    card["verdict"], card["evaluation"] = st["verdict"], st["evaluation"]
    if st["verdict"] == "Changes":
        plan = read_text(os.path.join(path, "fix.md" if st["kind"] == "fix" else "plan.md")) or ""
        card["open_findings"] = len(spectool.review_findings(plan))
    if st["kind"] == "fix":
        card["column"] = "Bugs"
        card["status"] = "unknown" if st["fix"] == "?" else f"fix {st['fix']}"
        return card
    card["column"] = feature_column(st)
    card["status"] = "unknown" if "?" in (st["spec"], st["plan"]) else feature_status(st)
    return card


def roadmap_card(row: dict) -> dict:
    """Card for a roadmap feature whose folder does not exist yet."""
    m = NUMBER_RE.match(os.path.basename(row["folder"]))
    return {"n": m.group(1) if m else str(row["n"]), "title": row["title"], "folder": row["folder"],
            "column": "Backlog", "status": "no folder yet", "verdict": "-", "evaluation": "-",
            "open_findings": 0, "agent_decisions": 0, "files": [], "flags": [], "roadmap": None}


def roadmap_rows(root: str) -> tuple[dict | None, list[dict]]:
    """(roadmap data or None, its feature rows); a broken roadmap counts as none."""
    try:
        data, _problems = spectool.parse_roadmap(root)
    except (OSError, UnicodeDecodeError):
        return None, []
    return data, (data["features"] if data else [])


def cards(root: str) -> list[dict]:
    """One card per spec or fix folder and per roadmap feature, merged by folder."""
    found = {f"specs/{d}": folder_card(root, f"specs/{d}") for d in spectool.folders(root)}
    _data, rows = roadmap_rows(root)
    for row in rows:
        key = os.path.normpath(row["folder"]).replace(os.sep, "/")
        card = found.get(key) or found.setdefault(key, roadmap_card(row))
        card["title"] = row["title"]
        card["roadmap"] = {"n": row["n"], "title": row["title"], "folder": row["folder"],
                           "needs": row["needs"], "state": row["state"]}
    numbers = [c["n"] for c in found.values()]
    for card in found.values():
        if numbers.count(card["n"]) > 1:
            card["flags"].append("duplicate number")
    return sorted(found.values(), key=lambda c: (c["n"], c["folder"]))


def product(root: str) -> dict:
    """Product name and summary from the roadmap, else the project folder name."""
    data, _rows = roadmap_rows(root)
    if data and data["product"]:
        return {"name": data["product"], "summary": data["summary"]}
    return {"name": os.path.basename(os.path.abspath(root)), "summary": ""}


def progress(all_cards: list[dict]) -> dict:
    """Features Done out of all features (fixes not counted)."""
    features = [c for c in all_cards if c["column"] != "Bugs"]
    return {"done": sum(1 for c in features if c["column"] == "Done"), "total": len(features)}


def specs_hash(root: str) -> str:
    """sha256 of the path, mtime and size of every file under specs/."""
    digest = hashlib.sha256()
    base = os.path.join(root, "specs")
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames.sort()
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            try:
                info = os.stat(path)
            except OSError:
                continue
            digest.update(f"{os.path.relpath(path, base)}|{info.st_mtime_ns}|{info.st_size}\n".encode())
    return digest.hexdigest()


def levels() -> dict:
    return {str(n): {"name": name, "gates": [{"gate": g[0], "value": g[n]} for g in spectool.GATES]}
            for n, name in spectool.LEVELS.items()}


def board_state(root: str) -> dict:
    all_cards = cards(root)
    return {"product": product(root), "level": spectool.read_level(root), "levels": levels(),
            "progress": progress(all_cards), "cards": all_cards, "hash": specs_hash(root),
            "has_specs": os.path.isdir(os.path.join(root, "specs"))}


def safe_path(root: str, rel: str) -> str | None:
    """Real path of a file under specs/ for a root-relative path; None when outside or missing."""
    if not rel or os.path.isabs(rel) or "\0" in rel:
        return None
    base = os.path.realpath(os.path.join(root, "specs"))
    real = os.path.realpath(os.path.join(root, rel))
    if os.path.commonpath([base, real]) != base or real == base or not os.path.isfile(real):
        return None
    return real


class Handler(http.server.BaseHTTPRequestHandler):
    root = "."
    server_version = "potato-board"

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002  (quiet server)
        pass

    def allowed_hosts(self) -> set[str]:
        port = self.server.server_address[1]
        return {f"127.0.0.1:{port}", f"localhost:{port}"}

    def send(self, code: int, body: bytes, kind: str = "application/json") -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, code: int, data: dict) -> None:
        self.send(code, json.dumps(data).encode())

    def host_ok(self) -> bool:
        if self.headers.get("Host", "") in self.allowed_hosts():
            return True
        self.send_json(403, {"error": "forbidden host"})
        return False

    def do_GET(self) -> None:  # noqa: N802  (http.server API)
        if not self.host_ok():
            return
        url = urllib.parse.urlsplit(self.path)
        if url.path in ("/", "/index.html"):
            with open(PAGE, "rb") as f:
                self.send(200, f.read(), "text/html; charset=utf-8")
        elif url.path == "/api/state":
            self.send_json(200, board_state(self.root))
        elif url.path == "/api/file":
            rel = urllib.parse.parse_qs(url.query).get("path", [""])[0]
            real = safe_path(self.root, rel)
            if real is None:
                self.send_json(404, {"error": "not a file under specs/"})
                return
            with open(real, "rb") as f:
                self.send(200, f.read(), "text/markdown; charset=utf-8")
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802  (http.server API)
        if not self.host_ok():
            return
        origin = self.headers.get("Origin")
        if origin is not None and urllib.parse.urlsplit(origin).netloc not in self.allowed_hosts():
            self.send_json(403, {"error": "forbidden origin"})
            return
        if urllib.parse.urlsplit(self.path).path != "/api/level":
            self.send_json(404, {"error": "not found"})
            return
        try:
            length = min(int(self.headers.get("Content-Length") or 0), 1000)
            level = json.loads(self.rfile.read(length) or b"{}").get("level")
        except (ValueError, AttributeError):
            level = None
        if not isinstance(level, int) or isinstance(level, bool) or level not in spectool.LEVELS:
            self.send_json(400, {"error": "level must be 1, 2, 3 or 4"})
            return
        spectool.write_level(self.root, level)
        self.send_json(200, {"level": spectool.read_level(self.root)})


def make_server(root: str, port: int) -> http.server.ThreadingHTTPServer:
    """Server on 127.0.0.1 at port or the next free one (port 0: any free port)."""
    handler = type("BoardHandler", (Handler,), {"root": root})
    tries = 1 if port == 0 else PORT_TRIES
    for candidate in range(port, port + tries):
        try:
            return http.server.ThreadingHTTPServer(("127.0.0.1", candidate), handler)
        except OSError as err:
            last = err
    raise OSError(f"no free port in {port}-{port + tries - 1}: {last}")


def main() -> int:
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0
    root, port, no_open = ".", DEFAULT_PORT, "--no-open" in args
    try:
        if "--root" in args:
            root = args[args.index("--root") + 1]
        if "--port" in args:
            port = int(args[args.index("--port") + 1])
    except (IndexError, ValueError):
        print(__doc__)
        return 2
    try:
        server = make_server(root, port)
    except OSError as err:
        print(f"Cannot start the board: {err}")
        return 1
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"potato board: {url}  (Ctrl+C to stop)", flush=True)
    if not no_open:
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
