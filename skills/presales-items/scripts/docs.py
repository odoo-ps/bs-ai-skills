#!/usr/bin/env python3
"""Search the official Odoo documentation of a version, locally.

  docs.py locate [--version 20.0]
  docs.py search <term>... [--version 20.0] [--limit 5]
  docs.py show <url or content/….rst> <term>... [--version 20.0] [--context 2]

Reads the odoo/documentation clone that odev keeps in
~/odoo/repositories/odoo/documentation, on the branch origin/<version>, with
`git grep` / `git show`: nothing is checked out, pulled or changed.

locate  says whether the clone and the version branch exist, and how fresh they are.
search  pages whose text contains the terms (all of them first), best first, with
        their public URL, title and first matching lines.
show    the lines of one page around the terms, to check that the page says what
        the answer claims (a page found by a search proves only that it exists).

Exit code: 0 OK, 1 nothing found, 2 usage or environment error.
"""
import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path.home() / "odoo" / "repositories" / "odoo" / "documentation"
URL = "https://www.odoo.com/documentation/{version}/{page}.html"
DEFAULT_VERSION = "20.0"
CLONE_HINT = (f"git clone --filter=blob:none https://github.com/odoo/documentation {REPO}  "
              "(or let odev create it); then `git -C <repo> fetch origin <version>`")


class EnvError(Exception):
    pass


def git(*args):
    out = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    return out.returncode, out.stdout


def branch(version):
    if not (REPO / ".git").exists():
        raise EnvError(f"no documentation clone in {REPO}: {CLONE_HINT}")
    ref = f"origin/{version}"
    if git("rev-parse", "--verify", "--quiet", ref)[0] != 0:
        raise EnvError(f"branch {ref} missing in {REPO}: git -C {REPO} fetch origin {version}")
    return ref


def to_url(path, version):
    page = path.split(":", 1)[-1]
    page = page[len("content/"):] if page.startswith("content/") else page
    return URL.format(version=version, page=page[:-4] if page.endswith(".rst") else page)


def to_path(target, version):
    if target.startswith("http"):
        page = target.split(f"/documentation/{version}/", 1)[-1].split("#")[0]
        return "content/" + page.removesuffix(".html") + ".rst"
    return target if target.startswith("content/") else "content/" + target


def title(ref, path):
    code, text = git("show", f"{ref}:{path}")
    lines = text.splitlines() if code == 0 else []
    for prev, line in zip(lines, lines[1:]):
        if prev.strip() and line.strip() and set(line.strip()) <= set("=-~*#^") and len(line.strip()) >= 3:
            return prev.strip()
    return ""


def locate(args):
    ref = branch(args.version)
    _, date = git("log", "-1", "--format=%cd", "--date=short", ref)
    _, files = git("ls-tree", "-r", "--name-only", ref, "--", "content")
    pages = sum(1 for f in files.splitlines() if f.endswith(".rst"))
    print(f"documentation {args.version}: {REPO} · {ref} · {pages} pages · last commit {date.strip()}")
    return 0


def search(args):
    ref = branch(args.version)
    counts = {}
    for term in args.terms:
        _, out = git("grep", "-i", "-F", "-c", "-e", term, ref, "--", "content/*.rst")
        for line in out.splitlines():
            path, _, n = line.rpartition(":")
            counts.setdefault(path.split(":", 1)[-1], {})[term] = int(n)
    if not counts:
        print("nothing found")
        return 1
    ranked = sorted(counts.items(), key=lambda kv: (-len(kv[1]), -sum(kv[1].values()), kv[0]))
    best = len(ranked[0][1])
    if best < len(args.terms):
        print(f"no page has all the terms; best pages have {best} of {len(args.terms)}")
    for path, hits in ranked[:args.limit]:
        print(f"- {to_url(path, args.version)}")
        missing = [t for t in args.terms if t not in hits]
        print(f"  {title(ref, path)} · " + ", ".join(f"{t} ×{n}" for t, n in hits.items())
              + (f" · missing: {', '.join(missing)}" if missing else ""))
        _, out = git("grep", "-i", "-F", "-n", "-m", "2", "-e", args.terms[0], ref, "--", path)
        for line in out.splitlines()[:2]:
            num, _, txt = line.split(":", 2)[-1].partition(":")
            print(f"    {num}: {txt.strip()[:160]}")
    return 0


def show(args):
    ref = branch(args.version)
    path = to_path(args.target, args.version)
    code, text = git("show", f"{ref}:{path}")
    if code != 0:
        print(f"page not found: {path}")
        return 1
    lines = text.splitlines()
    hits = [i for i, l in enumerate(lines) if any(t.lower() in l.lower() for t in args.terms)]
    print(f"{to_url(path, args.version)} · {title(ref, path)} · {len(hits)} matching lines")
    shown = set()
    for i in hits[:args.max]:
        block = range(max(0, i - args.context), min(len(lines), i + args.context + 1))
        if shown & set(block):
            block = [j for j in block if j not in shown]
        else:
            print("  ...")
        for j in block:
            print(f"  {j + 1}: {lines[j]}")
            shown.add(j)
    return 0 if hits else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("locate")
    p.add_argument("--version", default=DEFAULT_VERSION)
    p = sub.add_parser("search")
    p.add_argument("terms", nargs="+")
    p.add_argument("--version", default=DEFAULT_VERSION)
    p.add_argument("--limit", type=int, default=5)
    p = sub.add_parser("show")
    p.add_argument("target")
    p.add_argument("terms", nargs="+")
    p.add_argument("--version", default=DEFAULT_VERSION)
    p.add_argument("--context", type=int, default=2)
    p.add_argument("--max", type=int, default=8, help="matching lines shown at most")
    args = parser.parse_args()
    try:
        return {"locate": locate, "search": search, "show": show}[args.command](args)
    except EnvError as exc:
        print(f"ENVIRONMENT ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
