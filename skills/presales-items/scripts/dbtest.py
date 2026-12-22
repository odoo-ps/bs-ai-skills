#!/usr/bin/env python3
"""Optional database tests of presales items (references/db-tests.md).

  dbtest.py locate [<version>]
  dbtest.py run <database> <script.py>... [--version <version>] [--db-user USER]

<version> defaults to 20.0; always pass the version confirmed at session start.

locate  checks the odev worktree, the virtualenv and the PostgreSQL role
        Odoo will use; prints what is missing and the --db-user to pass.
run     runs each test script in `odoo-bin shell` on an existing database
        (created with `odev create`) and prints, per script, its PASS / FAIL /
        NOTE lines and its result. Everything the script wrote is rolled back.

`odev shell --script` prints nothing back, so the scripts are piped to odoo-bin
with the paths odev uses. Exit code: 0 all scripts ran (results may be FAIL),
1 a script did not run to its end, 2 usage or environment error.
"""
import argparse
import configparser
import getpass
import re
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home()
WORKTREES = HOME / "odoo" / "worktrees"
VENVS = HOME / "odoo" / "virtualenvs"
ODOORC = HOME / ".odoorc"
ROLLBACK = "\n\nenv.cr.rollback()\n"  # odoo shell commits on exit: never keep test data
KEEP = re.compile(r"^(PASS|FAIL|NOTE|   \S)")  # result lines; tracebacks indent by 4
TIMEOUT = 600
DEFAULT_VERSION = "20.0"


def paths(version):
    tree = WORKTREES / version
    return {
        "python": VENVS / version / "bin" / "python",
        "odoo-bin": tree / "odoo" / "odoo-bin",
        "addons": [tree / "enterprise", tree / "design-themes", tree / "odoo" / "addons"],
    }


def odoorc_user():
    if not ODOORC.exists():
        return None
    cfg = configparser.ConfigParser(interpolation=None)
    try:
        cfg.read(ODOORC)
    except configparser.Error:
        return None
    return cfg.get("options", "db_user", fallback=None)


def locate(args):
    p, problems = paths(args.version), []
    for key in ("python", "odoo-bin"):
        if not p[key].exists():
            problems.append(f"missing {key}: {p[key]}")
    found = [a for a in p["addons"] if a.exists()]
    if not (WORKTREES / args.version / "enterprise").exists():
        problems.append(f"no enterprise worktree in {WORKTREES / args.version}: Enterprise apps cannot be tested")
    print("odev worktree:", WORKTREES / args.version, "OK" if not problems else "")
    print("addons:", ", ".join(str(a) for a in found) or "none")
    user, me = odoorc_user(), getpass.getuser()
    if user and user != me:
        print(f"~/.odoorc sets db_user = {user}; odev creates databases owned by {me}:")
        print(f"  pass --db_user={me} to `odev create` and --db-user {me} to `dbtest.py run`")
    for line in problems:
        print("PROBLEM:", line)
    return 2 if problems else 0


def run(args):
    p = paths(args.version)
    if not p["python"].exists() or not p["odoo-bin"].exists():
        print(f"ENVIRONMENT ERROR: run `dbtest.py locate {args.version}` first", file=sys.stderr)
        return 2
    cmd = [str(p["python"]), str(p["odoo-bin"]), "shell", "--database", args.database,
           "--addons-path", ",".join(str(a) for a in p["addons"] if a.exists()),
           "--log-level", "warn", "--no-http"]
    if args.db_user:
        cmd += ["--db_user", args.db_user]
    status = 0
    for script in args.scripts:
        path = Path(script)
        if not path.is_file():
            print(f"=== {script}: NOT FOUND")
            status = 1
            continue
        start = time.monotonic()
        try:
            out = subprocess.run(cmd, input=path.read_text(encoding="utf-8") + ROLLBACK,
                                 capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print(f"=== {script}: TIMEOUT after {TIMEOUT}s")
            status = 1
            continue
        lines = (out.stdout + out.stderr).splitlines()
        result = next((l.split(":", 1)[1].strip() for l in lines if l.startswith("RESULT:")), None)
        print(f"=== {script}: {result or 'DID NOT RUN TO ITS END'} ({time.monotonic() - start:.0f}s)")
        for line in lines:
            if KEEP.match(line):
                print(line)
        if result is None:
            status = 1
            print("--- last lines of the output:")
            print("\n".join(lines[-15:]))
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("locate")
    p.add_argument("version", nargs="?", default=DEFAULT_VERSION)
    p = sub.add_parser("run")
    p.add_argument("database")
    p.add_argument("scripts", nargs="+")
    p.add_argument("--version", default=DEFAULT_VERSION, help=f"Odoo version (default {DEFAULT_VERSION})")
    p.add_argument("--db-user", help="PostgreSQL role that owns the database (see `locate`)")
    args = parser.parse_args()
    return locate(args) if args.command == "locate" else run(args)


if __name__ == "__main__":
    sys.exit(main())
