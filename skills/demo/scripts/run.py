#!/usr/bin/env python3
"""Build, fill, serve, save and document the local test database of a client, with odev.

Usage:
    run.py build   <db> <version> <modules> [--folder <client folder>] [--force]
                                                       create the database with every app of the project and note
                                                       it in <client folder>/.demo/project.json; refuses an
                                                       existing database unless --force (it is lost)
    run.py wait    <db>                                wait for a build started in the background (never poll it
                                                       with pgrep or sleep: `script` and `install` wait by themselves)
    run.py fields  <db> <version> <model> [<model>...] the fields of a model in this version (name, type, required,
                                                       selection values): read them before any raw `create`
    run.py script  <db> <version> <script.py>          run a phase script in `odoo-bin shell`, seed.py helpers in
                                                       scope; committed at the end, or nothing on the first error;
                                                       waits first for a build still running
    run.py install <db> <modules>                      install more apps on the same database (server restarted)
    run.py serve   <db> [--port N] [--open]            start the server in the background and wait; first free port
                                                       from 8069 unless --port; --open opens the browser
    run.py stop    <db>                                stop the server of the database
    run.py dump    <db> <zip>                          save database + filestore as a zip (`restore` loads it)
    run.py restore <client folder> [--force]           bring the project's database back in this session: the
                                                       latest phase dump, else rebuilt by replaying the phases
    run.py pdf     <html> [--open]                     adds the copy button to the HTML sheet, then prints it as a PDF
                                                       next to it; --open opens the page (only once, when final)

The database lives in the session's PostgreSQL: the dumps and the phase scripts kept in `<client folder>/.demo/`
(`project.json`, `phase<N>.py`) are what bring it back in a later session. Only local databases prefixed `qs_`
are touched. Standard library only.
"""

import argparse
import glob
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ODEV = Path(os.environ.get("ODEV_HOME", "~/odev")).expanduser()
FILESTORE = Path(os.environ.get("ODOO_FILESTORE", "~/.local/share/Odoo/filestore")).expanduser()
COPY_JS = HERE.parent.parent / "sko" / "assets" / "copy.js"      # one copy button for all the skills
LANGUAGE = os.environ.get("DEMO_LANGUAGE", "fr_BE")


def fail(message):
    sys.exit(f"ERROR: {message}")


def guard(db):
    if not db.startswith("qs_"):
        fail(f"'{db}': only local test databases prefixed qs_ are touched")


def exists(db):
    result = subprocess.run(["psql", "-Atc", "SELECT 1 FROM pg_database WHERE datname = %s" % _quote(db)],
                            capture_output=True, text=True)
    return result.stdout.strip() == "1"


def _quote(value):
    return "'" + value.replace("'", "''") + "'"


def running(db):
    return subprocess.run(["pgrep", "-f", f"odoo-bin.*(--database|-d)[ =]{db}( |$)"],
                          capture_output=True).returncode == 0


OPEN_STAMPS = Path(tempfile.gettempdir()) / "qs-skills-opened.json"
OPEN_AGAIN_AFTER = 600   # seconds: the same document is never opened twice in a row (one window per document)


def first_open(target):
    """True the first time a document is opened, False if it was opened less than 10 minutes ago."""
    key = str(target)
    try:
        stamps = json.loads(OPEN_STAMPS.read_text())
    except (OSError, ValueError):
        stamps = {}
    now = time.time()
    stamps = {k: t for k, t in stamps.items() if now - t < OPEN_AGAIN_AFTER}
    if key in stamps:
        print(f"already open: {key} (not opened again)")
        return False
    stamps[key] = now
    try:
        OPEN_STAMPS.write_text(json.dumps(stamps))
    except OSError:
        pass
    return True


def open_url(url):
    opener = shutil.which("xdg-open") or shutil.which("open")
    if opener and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY") or sys.platform == "darwin") \
            and first_open(url):
        subprocess.Popen([opener, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def odev(*args):
    command = ["odev", args[0], "--non-interactive", "-v", "WARNING", *args[1:]]
    result = subprocess.run(command, capture_output=True, text=True)
    output = result.stdout + result.stderr
    if result.returncode:
        if "already running" in output:
            fail("the database is running: `run.py stop <db>` first")
        if "external dependency is not met" in output:
            missing = [line for line in output.splitlines()
                       if "external dependency" in line or "can be installed" in line]
            fail("a Python library is missing in odev's environment; ask the consultant to install it in "
                 "~/odev/virtualenvs/<version> (never yourself), then build again:\n  " + "\n  ".join(missing[:2]))
        fail(f"odev {args[0]} failed:\n{output[-2000:]}")
    return output


def status_file(db):
    return Path(tempfile.gettempdir()) / f"qs-build-{db}.status"


def wait_build(db, timeout=1200):
    """Return once a build of the database started in the background is over; stop if it failed."""
    status = status_file(db)
    started, told = time.time(), False
    while status.exists() and status.read_text().startswith("running"):
        pid = status.read_text().split()[1:2]
        if pid and not Path(f"/proc/{pid[0]}").exists() and sys.platform.startswith("linux"):
            fail(f"the build of {db} stopped before the end (process {pid[0]} is gone): run `build --force` again")
        if not told:
            print(f"waiting for the build of {db}…", flush=True)
            told = True
        if time.time() - started > timeout:
            fail(f"the build of {db} still runs after {timeout} s")
        time.sleep(1)
    text = status.read_text().strip() if status.exists() else ""
    if text.startswith("failed"):
        fail(f"the build of {db} failed: {text[7:]}")
    if told:
        print(f"build over ({time.time() - started:.0f} s waited)")


def build(db, version, modules, force=False, folder=None):
    guard(db)
    status = status_file(db)
    status.write_text(f"running {os.getpid()}")
    try:
        _build(db, version, modules, force, folder)
    except BaseException as error:      # fail() exits: record why, so `wait` and `script` stop at once
        status.write_text(f"failed {error}")
        raise
    status.write_text("done")


def _build(db, version, modules, force, folder):
    if exists(db) and not force:
        fail(f"{db} exists: later phases reuse it (`run.py install` for a new app); --force rebuilds it from "
             "scratch and loses everything in it")
    if running(db):
        stop(db)
    started = time.time()
    odev("create", "-f", "-V", version, db)
    odev("run", db, "-i", modules, f"--load-language={LANGUAGE}", "--stop-after-init")
    print(f"built: {db} ({version}) with {modules} in {time.time() - started:.0f} s")
    if folder:
        note = Path(folder) / ".demo" / "project.json"
        note.parent.mkdir(exist_ok=True)
        note.write_text(json.dumps({"db": db, "version": version, "modules": modules}, indent=2), encoding="utf-8")
        print(f"noted: {note}")


def install(db, modules):
    guard(db)
    wait_build(db)
    was_running = running(db)
    if was_running:
        stop(db)
    odev("run", db, "-i", modules, "--stop-after-init")
    print(f"installed on {db}: {modules}")
    if was_running:
        serve(db)


def shell_command(db, version):
    tree = ODEV / "worktrees" / version
    python = ODEV / "virtualenvs" / version / "bin" / "python"
    if not python.exists() or not (tree / "odoo" / "odoo-bin").exists():
        fail(f"no odev worktree or virtualenv for {version} under {ODEV}")
    paths = [tree / "odoo" / "addons", tree / "odoo" / "odoo" / "addons", tree / "enterprise"]
    return [str(python), str(tree / "odoo" / "odoo-bin"), "shell", "-d", db, "--no-http", "--log-level=warn",
            "--addons-path=" + ",".join(str(p) for p in paths if p.exists())]


def compose(body, seed):
    """The program fed to `odoo-bin shell`: helpers, then the phase script, committed only if it ends cleanly."""
    indented = "\n".join("    " + line if line else "" for line in body.splitlines())
    return (f"{seed}\n\nimport traceback\ntry:\n{indented}\n    env.cr.commit()\n    print('COMMITTED')\n"
            "except Exception:\n    traceback.print_exc()\n    env.cr.rollback()\n    print('ROLLED BACK')\n")


def script(db, version, path):
    guard(db)
    wait_build(db)
    program = compose(Path(path).read_text(encoding="utf-8"), (HERE / "seed.py").read_text(encoding="utf-8"))
    started = time.time()
    result = subprocess.run(shell_command(db, version), input=program, capture_output=True, text=True)
    lines = [line for line in (result.stdout + result.stderr).splitlines()
             if line.strip() and " WARNING " not in line and " INFO " not in line]
    print("\n".join(lines[-60:]))
    print(f"({time.time() - started:.0f} s)")
    if "COMMITTED" not in result.stdout:
        sys.exit(1)


FIELDS_PROGRAM = """
import json
for model in MODELS:
    if model not in env:
        print(f"== {model}: not installed in this database")
        continue
    info = env[model].fields_get(attributes=['type', 'required', 'readonly', 'selection', 'relation', 'string'])
    print(f"== {model}")
    for name in sorted(info):
        f = info[name]
        if name.startswith('_') or name in ('id', 'create_uid', 'write_uid', 'create_date', 'write_date', 'display_name'):
            continue
        extra = f" -> {f['relation']}" if f.get('relation') else ""
        if f.get('selection'):
            extra = " [" + ", ".join(str(k) for k, _ in f['selection']) + "]"
        flags = ("*" if f.get('required') else "") + ("ro" if f.get('readonly') else "")
        print(f"  {name} {f['type']}{flags and ' ' + flags}{extra}")
"""


def fields(db, version, models):
    guard(db)
    wait_build(db)
    program = f"MODELS = {models!r}\n" + FIELDS_PROGRAM
    result = subprocess.run(shell_command(db, version), input=program, capture_output=True, text=True)
    print("\n".join(l for l in result.stdout.splitlines() if l.startswith(("==", "  "))))


def free_port(start=8069, end=8099):
    """The first port nobody listens on: another session's server on 8069 must never be mistaken for ours."""
    for port in range(start, end + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    fail(f"no free port between {start} and {end}")


def serve(db, port=None, open_browser=False):
    guard(db)
    if running(db):
        stop(db)
    if port is None:
        port = free_port()
        if port != 8069:
            print(f"port 8069 is taken (another session?): serving on {port}")
    elif free_port(port, port) != port:
        fail(f"port {port} is taken; leave --port out to take the first free one")
    log = Path(tempfile.gettempdir()) / f"odev-{db}.log"
    with log.open("w") as handle:
        subprocess.Popen(["odev", "run", "--non-interactive", "-v", "WARNING", db, f"--http-port={port}"],
                         stdout=handle, stderr=subprocess.STDOUT, start_new_session=True)
    url = f"http://localhost:{port}/web/login?db={db}"
    for _ in range(90):
        try:
            if urllib.request.urlopen(url, timeout=2).status == 200:
                print(f"serving: {url} (log {log})")
                if open_browser:
                    open_url(url)
                return
        except OSError:
            time.sleep(2)
    fail(f"the server did not answer on port {port}; see {log}")


def stop(db):
    subprocess.run(["pkill", "-f", f"odoo-bin.*(--database|-d)[ =]{db}( |$)"], check=False)
    for _ in range(15):
        if not running(db):
            print(f"stopped: {db}")
            return
        time.sleep(1)
    fail(f"could not stop the server of {db}")


def dump(db, target):
    guard(db)
    with tempfile.TemporaryDirectory() as tmp:
        sql = Path(tmp) / "dump.sql"
        with sql.open("w") as handle:
            if subprocess.run(["pg_dump", "--no-owner", db], stdout=handle).returncode:
                fail(f"pg_dump of {db} failed")
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(sql, "dump.sql")
            archive.writestr("manifest.json", json.dumps({"odoo_dump": "1", "db_name": db}))
            store = FILESTORE / db
            for file in store.rglob("*") if store.exists() else []:
                if file.is_file():
                    archive.write(file, Path("filestore") / file.relative_to(store))
    size = Path(target).stat().st_size / 1e6
    print(f"saved: {target} ({size:.1f} MB)")


def load_dump(db, source):
    """Recreate `db` from a dump of `dump()`: SQL into a new database, then the filestore.

    Done here rather than with `odev restore`, which unpacks into /var/tmp, not writable in odev's AI sandbox.
    """
    subprocess.run(["dropdb", "--if-exists", db], check=False)
    if subprocess.run(["createdb", db]).returncode:
        fail(f"could not create {db}")
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(source) as archive:
        archive.extractall(tmp)
        # A comment on an extension can only be set by its owner (the cluster's superuser): it is skipped.
        sql = "".join(line for line in open(Path(tmp) / "dump.sql", encoding="utf-8")
                      if not line.startswith("COMMENT ON EXTENSION"))
        loaded = subprocess.run(["psql", "-q", "-v", "ON_ERROR_STOP=1", "-d", db], input=sql,
                                capture_output=True, text=True)
        if loaded.returncode:
            fail(f"restoring {source} failed:\n{loaded.stderr[-1500:]}")
        store = FILESTORE / db
        shutil.rmtree(store, ignore_errors=True)
        if (Path(tmp) / "filestore").exists():
            shutil.copytree(Path(tmp) / "filestore", store)


def project(folder):
    """`<client folder>/.demo/project.json`: {"db", "version", "modules"}, written at the first build."""
    path = Path(folder) / ".demo" / "project.json"
    if not path.exists():
        fail(f"{path} not found: phase 1 writes it at the first build")
    return json.loads(path.read_text(encoding="utf-8"))


def phase_number(path):
    digits = "".join(ch for ch in Path(path).stem.rsplit("phase", 1)[-1] if ch.isdigit())
    return int(digits or 0)


def restore(folder, force=False):
    """Latest phase dump of the client folder, else a rebuild that replays .demo/phase*.py in order."""
    info = project(folder)
    db = info["db"]
    guard(db)
    if exists(db) and not force:
        print(f"{db} is already here: nothing to restore (--force replaces it with the latest dump)")
        return
    if running(db):
        stop(db)
    dumps = sorted(Path(folder).glob(f"{db}_phase*.zip"), key=phase_number)
    if dumps:
        load_dump(db, dumps[-1])
        print(f"restored: {db} from {dumps[-1].name}")
        return
    scripts = sorted((Path(folder) / ".demo").glob("phase*.py"), key=phase_number)
    if not scripts:
        fail(f"no dump and no phase script in {folder}: build phase 1 again")
    build(db, info["version"], info["modules"], force=True)
    for path in scripts:
        print(f"replaying {path.name}")
        script(db, info["version"], path)
    print(f"rebuilt: {db} from {len(scripts)} phase script(s)")


def chrome():
    for name in (os.environ.get("SKO_CHROME"), "google-chrome", "chromium", "chromium-browser", "chrome"):
        if name and shutil.which(name):
            return shutil.which(name)
    found = sorted(glob.glob(str(ODEV / "browsers/chrome/*/chrome/*/chrome-linux64/chrome")))
    return found[-1] if found else None


def with_copy_button(page):
    """The sheet with the up-to-date copy script at its end (replaced, never added twice)."""
    start, end = "<!-- copy button -->", "<!-- /copy button -->"
    if start in page and end in page:
        page = page[:page.index(start)] + page[page.index(end) + len(end):]
    block = f"{start}<script>{COPY_JS.read_text(encoding='utf-8')}</script>{end}"
    head, tag, tail = page.rpartition("</body>")
    return head + block + tag + tail if tag else page + block


def pdf(html, open_file=False):
    source = Path(html).resolve()
    source.write_text(with_copy_button(source.read_text(encoding="utf-8")), encoding="utf-8")
    target = source.with_suffix(".pdf")
    binary = chrome()
    if not binary:
        fail("no Chrome found (set SKO_CHROME)")
    target.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([binary, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                        f"--user-data-dir={profile}", f"--print-to-pdf={target}", source.as_uri()],
                       capture_output=True, timeout=120, check=False)
    if not target.exists():
        fail("PDF not produced")
    print(f"written: {target}")
    print(f"open: {source.as_uri()}")
    if open_file:
        open_url(str(source))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("db"), b.add_argument("version"), b.add_argument("modules")
    b.add_argument("--force", action="store_true", help="rebuild an existing database from scratch")
    b.add_argument("--folder", help="client folder: the project is noted in <folder>/.demo/project.json")
    s = sub.add_parser("script")
    s.add_argument("db"), s.add_argument("version"), s.add_argument("path")
    w = sub.add_parser("wait")
    w.add_argument("db")
    f = sub.add_parser("fields")
    f.add_argument("db"), f.add_argument("version"), f.add_argument("models", nargs="+")
    i = sub.add_parser("install")
    i.add_argument("db"), i.add_argument("modules")
    v = sub.add_parser("serve")
    v.add_argument("db"), v.add_argument("--port", type=int), v.add_argument("--open", action="store_true")
    t = sub.add_parser("stop")
    t.add_argument("db")
    d = sub.add_parser("dump")
    d.add_argument("db"), d.add_argument("target")
    r = sub.add_parser("restore")
    r.add_argument("folder"), r.add_argument("--force", action="store_true", help="replace the database if present")
    p = sub.add_parser("pdf")
    p.add_argument("html"), p.add_argument("--open", action="store_true")
    args = parser.parse_args()
    if args.command == "build":
        build(args.db, args.version, args.modules, args.force, args.folder)
    elif args.command == "script":
        script(args.db, args.version, args.path)
    elif args.command == "wait":
        wait_build(args.db)
        print(f"{args.db}: ready")
    elif args.command == "fields":
        fields(args.db, args.version, args.models)
    elif args.command == "install":
        install(args.db, args.modules)
    elif args.command == "serve":
        serve(args.db, args.port, args.open)
    elif args.command == "stop":
        stop(args.db)
    elif args.command == "dump":
        dump(args.db, args.target)
    elif args.command == "restore":
        restore(args.folder, args.force)
    else:
        pdf(args.html, args.open)


if __name__ == "__main__":
    main()
