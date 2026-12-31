#!/usr/bin/env python3
"""Look for a standard Odoo module or Settings option in a local clone of the Odoo source, on a branch.

Read-only: only `git cat-file`, `git show`, `git grep`, `git for-each-ref`. Never fetch, checkout or pull.

Usage:
    odoo_source.py resolve [--platform online|saas|sh|onpremise] [--version 19.0|saas-19.4|...]
    odoo_source.py where   --branch 20.0 MODULE [MODULE ...]
    odoo_source.py find    --branch 20.0 PATTERN       # regex on technical name or manifest name
    odoo_source.py setting --branch 20.0 PATTERN       # regex on Settings options (group_*/module_* fields, labels)

The repositories root is read from $ODOO_REPOS, else from odev's config ([paths] repositories in
~/.config/odev/odev.cfg), else ~/odoo/repositories. Community is <root>/odoo/odoo, Enterprise
<root>/odoo/enterprise. No local clone: read github.com/odoo/odoo on the same branch instead.
"""

import argparse
import ast
import configparser
import os
import re
import subprocess
import sys
from pathlib import Path

BRANCH_RE = re.compile(r"^(?:saas-(\d+)\.(\d+)|(\d+)\.0)$")


def repositories_root():
    if os.environ.get("ODOO_REPOS"):
        return Path(os.environ["ODOO_REPOS"]).expanduser()
    cfg = Path("~/.config/odev/odev.cfg").expanduser()
    if cfg.exists():
        parser = configparser.ConfigParser(interpolation=None)
        try:
            parser.read(cfg)
            value = parser.get("paths", "repositories", fallback=None)
            if value:
                return Path(value).expanduser()
        except configparser.Error:
            pass
    return Path("~/odoo/repositories").expanduser()


def repos():
    root = repositories_root()
    return {"community": root / "odoo" / "odoo", "enterprise": root / "odoo" / "enterprise"}


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return result.returncode, result.stdout


def branch_key(name):
    match = BRANCH_RE.match(name)
    if not match:
        return None
    if match.group(3):
        return (int(match.group(3)), 0)
    return (int(match.group(1)), int(match.group(2)))


def remote_branches(repo):
    code, out = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin")
    if code:
        return []
    return [line.removeprefix("origin/") for line in out.split() if branch_key(line.removeprefix("origin/"))]


def is_final(repo, branch):
    code, out = git(repo, "show", f"origin/{branch}:odoo/release.py")
    return code == 0 and re.search(r"^version_info\s*=.*FINAL", out, re.M) is not None


def commit_date(repo, branch):
    code, out = git(repo, "log", "-1", "--format=%cs", f"origin/{branch}")
    return out.strip() if code == 0 else "?"


def cmd_resolve(args):
    paths = repos()
    community, enterprise = paths["community"], paths["enterprise"]
    if not (community / ".git").exists():
        print(f"ERROR: Odoo Community source not found at {community}. Set ODOO_REPOS, or read github.com/odoo/odoo on the version branch.")
        return 2
    has_enterprise = (enterprise / ".git").exists()
    branches = remote_branches(community)
    platform = (args.platform or "").lower()

    if args.version:
        branch = args.version
        reason = "version given by the inputs"
        if branch not in branches:
            print(f"WARNING: origin/{branch} not found locally; available: {', '.join(sorted(branches, key=branch_key)[-6:])}")
    else:
        final = [b for b in branches if is_final(community, b)]
        if platform in ("online", "saas"):
            pool, label = final, "latest released SaaS version available locally (Odoo Online runs the latest release)"
        else:
            pool = [b for b in final if not b.startswith("saas-")]
            label = "latest stable major version available locally"
        if not pool:
            print("ERROR: no released branch found in the local Community repository.")
            return 2
        branch = max(pool, key=branch_key)
        reason = f"HYPOTHESIS - {label}; client version unknown"

    released = sorted((b for b in branches if branch_key(b) and is_final(community, b)), key=branch_key)
    older = [b for b in released if branch_key(b) < (branch_key(branch) or (0, 0))]
    previous = older[-1] if older else "none"
    stables = [b for b in older if not b.startswith("saas-")]
    previous_stable = stables[-1] if stables else "none"

    print(f"community_repo: {community}")
    print(f"enterprise_repo: {enterprise if has_enterprise else 'MISSING - Enterprise apps cannot be verified'}")
    print(f"target_branch: {branch}")
    print(f"branch_last_commit: community {commit_date(community, branch)}"
          + (f", enterprise {commit_date(enterprise, branch)}" if has_enterprise else ""))
    print(f"reason: {reason}")
    print(f"previous_branch: {previous} (the demo, or a database created at signature, may run it: "
          "check demo promises and pre-sales points there too)")
    print(f"previous_stable: {previous_stable} (last major release before the target: check promises there too)")
    print("read_only_examples:")
    print(f"  git -C {community} grep -n 'PATTERN' origin/{branch} -- 'addons/MODULE/models/*.py'")
    if has_enterprise:
        print(f"  git -C {enterprise} grep -n 'PATTERN' origin/{branch} -- 'MODULE/models/*.py'")
    print(f"  git -C {community} show origin/{branch}:addons/MODULE/__manifest__.py")
    return 0


def read_manifest(repo, branch, path):
    code, out = git(repo, "show", f"origin/{branch}:{path}")
    if code:
        return None
    try:
        return ast.literal_eval(out[out.index("{"):])
    except (ValueError, SyntaxError):
        return {}


def locate(module, branch):
    paths = repos()
    candidates = [
        ("community", paths["community"], f"addons/{module}/__manifest__.py"),
        ("community", paths["community"], f"odoo/addons/{module}/__manifest__.py"),
        ("enterprise", paths["enterprise"], f"{module}/__manifest__.py"),
    ]
    for edition, repo, path in candidates:
        if not (repo / ".git").exists():
            continue
        manifest = read_manifest(repo, branch, path)
        if manifest is not None:
            return edition, path, manifest
    return None, None, None


def cmd_where(args):
    for module in args.modules:
        edition, path, manifest = locate(module, args.branch)
        if not edition:
            print(f"{module}: ABSENT on origin/{args.branch} (renamed, merged into another module or into a "
                  "Settings option? try `find` and `setting`)")
            continue
        print(
            f"{module}: {edition.upper()} | {path} | name={manifest.get('name')!r} | "
            f"application={manifest.get('application', False)} | license={manifest.get('license', 'LGPL-3')} | "
            f"depends={manifest.get('depends', [])}"
        )
    return 0


def cmd_find(args):
    pattern = re.compile(args.pattern, re.I)
    paths = repos()
    hits = 0
    for edition, repo in (("community", paths["community"]), ("enterprise", paths["enterprise"])):
        if not (repo / ".git").exists():
            continue
        # One grep for every manifest's first `'name': '...'` line: fast, no checkout.
        code, out = git(repo, "grep", "-n", "-E", r"^\s*['\"]name['\"]\s*:", f"origin/{args.branch}", "--",
                        "*__manifest__.py")
        seen = set()
        for line in out.splitlines():
            parts = line.split(":", 3)  # origin/<branch> : path : lineno : content
            if len(parts) < 4:
                continue
            path, content = parts[1], parts[3]
            if path in seen or path.count("/") > 2:
                continue
            seen.add(path)
            module = path.split("/")[-2]
            value = re.search(r":\s*['\"](.*?)['\"]", content)
            name = value.group(1) if value else ""
            if pattern.search(module) or pattern.search(name):
                print(f"{module}: {edition.upper()} | {path} | name={name!r}")
                hits += 1
    if not hits:
        print(f"no module matches /{args.pattern}/ on origin/{args.branch}")
    return 0


def cmd_setting(args):
    """Settings options are where many features live once their module was merged (module_*, group_*)."""
    pattern = re.compile(args.pattern, re.I)
    paths = repos()
    hits = 0
    for edition, repo in (("community", paths["community"]), ("enterprise", paths["enterprise"])):
        if not (repo / ".git").exists():
            continue
        code, out = git(repo, "grep", "-n", "-E", r"^\s+\w+ = fields\.\w+\(", f"origin/{args.branch}", "--",
                        "*res_config_settings.py")
        for line in out.splitlines():
            parts = line.split(":", 3)
            if len(parts) < 4:
                continue
            path, lineno, content = parts[1], parts[2], parts[3].strip()
            if pattern.search(content):
                print(f"{edition.upper()} | {path}:{lineno} | {content[:110]}")
                hits += 1
    if not hits:
        print(f"no Settings option matches /{args.pattern}/ on origin/{args.branch}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    resolve = sub.add_parser("resolve")
    resolve.add_argument("--platform")
    resolve.add_argument("--version")
    where = sub.add_parser("where")
    where.add_argument("--branch", required=True)
    where.add_argument("modules", nargs="+")
    find = sub.add_parser("find")
    find.add_argument("--branch", required=True)
    find.add_argument("pattern")
    setting = sub.add_parser("setting")
    setting.add_argument("--branch", required=True)
    setting.add_argument("pattern")
    args = parser.parse_args()
    if args.command != "resolve":
        community = repos()["community"]
        if not (community / ".git").exists():
            print(f"NOT CHECKED: no Odoo source at {community}. Set ODOO_REPOS, or read github.com/odoo/odoo "
                  f"on branch {args.branch}.")
            return 2
        if git(community, "rev-parse", "--verify", "--quiet", f"origin/{args.branch}")[0]:
            print(f"NOT CHECKED: origin/{args.branch} is not in the local clone. Read it on github.com/odoo/odoo.")
            return 2
        if not (repos()["enterprise"] / ".git").exists():
            print("NOTE: no Enterprise source here: a feature not found below may exist in Enterprise.")
    commands = {"resolve": cmd_resolve, "where": cmd_where, "find": cmd_find, "setting": cmd_setting}
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
