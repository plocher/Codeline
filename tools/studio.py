#!/usr/bin/env python3
"""The Studio trial's local server: the viewer, with a way to change a design file and derive it again.

    uv run python tools/studio.py                     # then open the address that it prints
    uv run python tools/studio.py --port 8091         # another port; 0 takes any free one
    uv run python tools/studio.py --work DIR          # keep the working copies in DIR

It serves the repository root on 127.0.0.1, as any HTTP server does for web/viewer.html, and adds three
requests under /studio/ that the page (web/studio.js) uses:

    GET  /studio/design?file=PATH    the design to show: the working copy of PATH where one exists, else PATH
                                     itself. The header X-Studio-Working-Copy says which (yes, no).
    POST /studio/edit                {"file": PATH, "of": FINGERPRINT, "edits": [{"path": [...], "value": V} or
                                     {"path": [...], "remove": true}, ...]}. It applies the edits to the stated
                                     part, runs tools/derive_model.py on the result, and keeps the result as the
                                     working copy. The answer: {"ok": true, "summary": TEXT}, or {"ok": false,
                                     "errors": TEXT} with what the deriver printed; then nothing was kept.
    POST /studio/discard             {"file": PATH}. It deletes the working copy, so PATH itself shows again.
    POST /studio/keep                {"file": PATH, "of": FINGERPRINT}. It writes the working copy over PATH and
                                     deletes the working copy. This is the one request that changes a design file.

Edits go to a working copy, and to the file that was opened only on the request `keep`. The working copy of PATH is
build/studio/PATH: build/ is generated and is never committed, so a trial changes no checked-in design file,
and `make check`, which pins their findings, is not disturbed until the designer keeps the edits.

An edit names its field by its path in the file, such as ["places", "Corporal", "switch", "827",
"switch.authorization"]. An edit with a value makes the records on its path that the file lacks, so the value
of a new record is an edit like any other; `remove` takes a field or a whole record away. No path leads into
`derived`. What a new thing is, and what else changes when a thing is joined or deleted, is the page's to say. `of` is the
fingerprint (`derived.of`) of the design that the page showed; where the design on disk has another, the
edit is refused, and the page loads the file again.

Not built: undo, the line form of File Form 6.1 (the working copy is
indented JSON, as the deriver writes it), and any knowledge of what an edit means.
"""

import json
import subprocess
import sys
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "build" / "studio"
DERIVER = ROOT / "tools" / "derive_model.py"
HOST = "127.0.0.1"


class Refused(Exception):
    """A request that the server does not carry out, with its HTTP status."""

    def __init__(self, status, text):
        super().__init__(text)
        self.status = status


def design_file(name):
    """The design file that a request names: a .json file inside the repository, outside build/."""
    if not isinstance(name, str) or not name:
        raise Refused(400, "the request names no file")
    path = (ROOT / name).resolve()
    if ROOT not in path.parents:
        raise Refused(403, f"{name} is outside the repository")
    rel = path.relative_to(ROOT)
    if rel.parts[0] in ("build", ".git") or path.suffix != ".json":
        raise Refused(403, f"{name} is not a design file of the repository")
    if not path.is_file():
        raise Refused(404, f"{name} does not exist")
    return rel


def shown(rel):
    """The file that the page shows for a design file: (path, whether it is the working copy)."""
    work = WORK / rel
    return (work, True) if work.is_file() else (ROOT / rel, False)


def apply(design, edit):
    path = edit.get("path") if isinstance(edit, dict) else None
    if not isinstance(path, list) or not path or not all(isinstance(k, (str, int)) and not isinstance(k, bool) for k in path):
        raise Refused(400, f"an edit has no path: {edit!r}")
    if path[0] == "derived":
        raise Refused(400, "the derived part is the deriver's to write")
    at = design
    for key in path[:-1]:
        if isinstance(at, dict) and isinstance(key, str) and key not in at and "value" in edit:
            at[key] = {}                    # a new record, or the first of its kind at a place
        try:
            at = at[key]
        except (KeyError, IndexError, TypeError):
            raise Refused(400, f"the file has nothing at {path!r}") from None
    last = path[-1]
    if not isinstance(at, dict) or not isinstance(last, str):
        raise Refused(400, f"{path!r} is not a field of a record")
    if edit.get("remove") is True:
        at.pop(last, None)
    elif "value" in edit:
        at[last] = edit["value"]
    else:
        raise Refused(400, f"an edit states neither a value nor `remove`: {edit!r}")


def edit(request):
    rel = design_file(request.get("file"))
    source, _ = shown(rel)
    design = json.loads(source.read_text())
    if request.get("of") != design.get("derived", {}).get("of"):
        raise Refused(409, "the design file has changed since the page loaded it; the page loads it again")
    edits = request.get("edits")
    if not isinstance(edits, list) or not edits:
        raise Refused(400, "the request has no edits")
    design.pop("derived", None)
    for e in edits:
        apply(design, e)
    # The deriver refuses a file with an error of form and writes nothing: then the working copy stays as it was.
    with tempfile.TemporaryDirectory() as tmp:
        candidate = Path(tmp) / rel.name
        candidate.write_text(json.dumps(design, indent=1, ensure_ascii=False) + "\n")
        run = subprocess.run([sys.executable, str(DERIVER), str(candidate), "-o", str(candidate)],
                             capture_output=True, text=True, cwd=ROOT)
        said = run.stderr.replace(str(candidate), str(rel))
        if run.returncode != 0:
            return {"ok": False, "errors": said.strip()}
        work = WORK / rel
        work.parent.mkdir(parents=True, exist_ok=True)
        work.write_text(candidate.read_text())
    return {"ok": True, "summary": said.split("\n\n")[0].strip()}


def discard(request):
    rel = design_file(request.get("file"))
    work = WORK / rel
    if work.is_file():
        work.unlink()
    return {"ok": True}


def keep(request):
    rel = design_file(request.get("file"))
    work = WORK / rel
    if not work.is_file():
        raise Refused(409, f"{rel} has no working copy")
    text = work.read_text()
    if request.get("of") != json.loads(text).get("derived", {}).get("of"):
        raise Refused(409, "the working copy has changed since the page loaded it; the page loads it again")
    (ROOT / rel).write_text(text)
    work.unlink()
    return {"ok": True}


class Handler(SimpleHTTPRequestHandler):
    def answer(self, status, body, kind="application/json", headers=()):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        """Only a page of this server asks: a request from another origin, or for another host name, is refused."""
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        if host.rsplit(":", 1)[0] not in (HOST, "localhost") or (origin is not None and origin != f"http://{host}"):
            raise Refused(403, "the request is not from a page of this server")

    def do_GET(self):
        url = urlparse(self.path)
        if not url.path.startswith("/studio/"):
            return super().do_GET()
        try:
            self.local()
            if url.path != "/studio/design":
                raise Refused(404, f"no such request: {url.path}")
            path, working = shown(design_file(parse_qs(url.query).get("file", [""])[0]))
            self.answer(200, path.read_bytes(), headers=[("X-Studio-Working-Copy", "yes" if working else "no")])
        except Refused as e:
            self.answer(e.status, {"ok": False, "errors": str(e)})

    def do_POST(self):
        try:
            self.local()
            act = {"/studio/edit": edit, "/studio/discard": discard, "/studio/keep": keep}.get(urlparse(self.path).path)
            if act is None:
                raise Refused(404, f"no such request: {self.path}")
            try:
                request = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            except ValueError:
                raise Refused(400, "the request is not JSON") from None
            if not isinstance(request, dict):
                raise Refused(400, "the request is not an object")
            self.answer(200, act(request))
        except Refused as e:
            self.answer(e.status, {"ok": False, "errors": str(e)})

    def end_headers(self):
        if not self.path.startswith("/studio/"):
            self.send_header("Cache-Control", "no-store")      # the page and its script are read again after a change
            self.send_header("X-Studio", "yes")                 # tells the page that it can ask for /studio/
        super().end_headers()

    def log_message(self, format, *args):
        if self.path.startswith("/studio/") or len(args) < 2 or str(args[1]) != "200":
            super().log_message(format, *args)


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8090
    if "--work" in sys.argv:
        WORK = Path(sys.argv[sys.argv.index("--work") + 1]).resolve()
    server = ThreadingHTTPServer((HOST, port), partial(Handler, directory=str(ROOT)))
    print(f"Studio trial: http://{HOST}:{server.server_port}/web/viewer.html?file=docs/examples/corporal.design.json")
    print(f"Working copies are under {WORK}. Ctrl-C stops the server.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
