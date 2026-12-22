#!/usr/bin/env python3
"""Strong promise prototype: records, controls, requests, tokens, dashboard, handover.

Standard library only. Every command takes the brain folder first. Run `sp.py <command> -h` for options.

  setup          create or complete the brain from the template and write 00_context/project.json
  where          where the prototype stands, who does what next (--line, --next, --user)
  record new|set step records (06_log/records/S<n>.json)
  subtask        text of a brief, ready to paste in an Odoo sub-task (for odev analyze / scaffold)
  plan-card      one page for the tech reviewer (06_log/reviews/PLAN.md) + a validation request
  plan-validated record the tech reviewer's answer on the plan
  check          scripted controls on a step; --apply validates it
  card           review card of a step (06_log/reviews/S<n>.md)
  review         record the reviewer's verdict on a step
  request new|close|list   requests addressed to a person (08_requests/<TRI>.md)
  config add|done|list     Odoo settings needed by the prototype (03_plan/CONFIG.csv)
  moment         result of a rehearsed scenario moment
  tokens add|import|report token log and cost
  event add      redirect / stop / rework / bypass / finding
  changed        brain files changed since a timestamp, with links
  close          end of session in one command: tokens, progress entry, dashboard, changed files
  dashboard      DASHBOARD.html (--odoo: DASHBOARD-odoo.html, a fragment for an Odoo task description)
  handover       07_handover/HANDOVER.md skeleton
  metrics        one line in 06_log/metrics.csv

Exit codes: 0 ok, 1 control failed, 2 input error.
"""
import argparse
import csv
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
ROOT_OK = {"requirements.txt", ".gitignore", "README.md", ".pre-commit-config.yaml"}
DONE = ("validated", "pushed")

TOKEN_COLS = ["date", "ba", "step", "mode", "model", "input", "output", "cache_read", "cache_write", "note"]
EVENT_COLS = ["date", "ba", "step", "type", "detail"]
ACT_COLS = ["date", "who", "step", "action", "doc"]
REQ_COLS = ["id", "created", "from", "to", "type", "step", "subject", "doc", "status", "closed", "by", "answer"]
CFG_COLS = ["id", "step", "need", "what", "where", "mode", "status", "db", "by", "date"]
REH_COLS = ["date", "moment", "result", "by", "note"]

CHECKS = {
    "C1": "Record complete (needs, what the user sees, standard used)",
    "C2": "Install proof on a fresh database",
    "C3": "Tests passed, at least one per test case of the brief",
    "C4": "BA replayed the flow in the interface",
    "C5": "Line budget respected (signal, never blocks)",
    "C6": "Changed files are inside module folders only",
    "C7": "No JavaScript / static assets without a written decision",
    "C8": "No hardcoded database ID",
    "C9": "New model comes with access rights",
    "C10": "Demo and config modules hold data only",
    "C11": "Changed modules belong to the step owner",
    "C12": "Tokens logged for the step",
    "C13": "Plan validated by the tech reviewer",
}
NO_BYPASS = {"C6"}
DEMO_BLOCKING = {"C2", "C6"}
WARN_ONLY = {"C5", "C11", "C12"}
SUBSTEPS = ["Brief", "Challenge", "Build", "BA check", "Controls", "Review", "Pushed"]


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def die(msg, code=2):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def c(text, color):
    codes = {"green": "32", "amber": "33", "red": "31", "blue": "34", "dim": "2", "bold": "1"}
    return f"\033[{codes[color]}m{text}\033[0m" if COLOR else text


def furl(path):
    return "file://" + quote(os.path.abspath(path))


def skill_version():
    try:
        m = re.search(r"Skill version:\s*\*\*([^*]+)\*\*", open(os.path.join(SKILL_DIR, "SKILL.md"), encoding="utf-8").read())
        return m.group(1) if m else "?"
    except OSError:
        return "?"


def num(v):
    try:
        return int(float(v or 0))
    except (ValueError, TypeError):
        return 0


# ---------------------------------------------------------------- files

def jpath(brain, *parts):
    return os.path.join(brain, *parts)


def read_csv(path, cols):
    """Rows of a CSV; a file written with an older header is migrated to `cols`."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        rows = [r for r in reader if any((v or "").strip() for v in r.values())]
        header = reader.fieldnames or []
    if cols and header != cols:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: r.get(k, "") for k in cols})
    return [{k: (r.get(k) or "") for k in (cols or header)} for r in rows]


def write_csv(path, cols, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})


def append_csv(path, cols, row):
    rows = read_csv(path, cols)
    rows.append(row)
    write_csv(path, cols, rows)


def cfg(brain):
    path = jpath(brain, "00_context", "project.json")
    data = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    data.setdefault("plan", {})
    return data


def save_cfg(brain, data):
    os.makedirs(jpath(brain, "00_context"), exist_ok=True)
    with open(jpath(brain, "00_context", "project.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def profile_of(brain):
    p = cfg(brain).get("profile")
    if p in ("project", "demo"):
        return p
    idx = jpath(brain, "INDEX.md")
    if os.path.exists(idx):
        m = re.search(r"(?im)^\s*Profile:\s*(project|demo)\b", open(idx, encoding="utf-8").read())
        if m:
            return m.group(1).lower()
    return "project"


def activity(brain, who, step, action, doc=""):
    append_csv(jpath(brain, "06_log", "activity.csv"), ACT_COLS,
               {"date": now(), "who": who or "?", "step": step or "", "action": action, "doc": doc})


def p_record(brain, step):
    return jpath(brain, "06_log", "records", f"{step}.json")


def load(brain, step):
    path = p_record(brain, step)
    if not os.path.exists(path):
        die(f"no record for {step}: run 'record new' first ({path})")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(brain, rec):
    os.makedirs(jpath(brain, "06_log", "records"), exist_ok=True)
    rec["updated"] = now()
    with open(p_record(brain, rec["step"]), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def all_records(brain):
    folder = jpath(brain, "06_log", "records")
    recs = []
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            if name.endswith(".json"):
                with open(os.path.join(folder, name), encoding="utf-8") as fh:
                    recs.append(json.load(fh))
    return sorted(recs, key=lambda r: int(re.sub(r"\D", "", r["step"]) or 0))


def find_file(folder, prefix):
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder)):
            if (f.startswith(prefix + "-") or f.startswith(prefix + ".")) and f != "S0-template.md":
                return os.path.join(folder, f)
    return ""


def brief_of(brain, step):
    return find_file(jpath(brain, "03_plan", "steps"), step)


def rel(brain, path):
    return os.path.relpath(path, brain).replace(os.sep, "/") if path else ""


# ---------------------------------------------------------------- tokens and cost

def rates(brain):
    data = {"usd_to_eur": 0, "default": "", "models": {}}
    for path in (os.path.join(SKILL_DIR, "assets", "rates.json"), jpath(brain, "00_context", "RATES.json")):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data.update(json.load(fh))
    return data


def rate_for(rt, model):
    model = (model or "").lower().replace(".", "-")
    for key, r in rt["models"].items():
        if key in model:
            return r
    return rt["models"].get(rt.get("default", ""), {})


def cost_usd(rt, row):
    r = rate_for(rt, row.get("model"))
    if not r:
        return 0.0
    return (num(row["input"]) * r["input"] + num(row["output"]) * r["output"]
            + num(row["cache_read"]) * r["cache_read"] + num(row["cache_write"]) * r["cache_write"]) / 1_000_000


def money(rt, usd):
    fx = rt.get("usd_to_eur") or 0
    return f"€{usd * fx:,.2f}" if fx else f"${usd:,.2f}"


def tokens_rows(brain):
    return read_csv(jpath(brain, "06_log", "tokens.csv"), TOKEN_COLS)


def token_summary(brain):
    rt = rates(brain)
    rows = tokens_rows(brain)
    recs = all_records(brain)
    keys = ("input", "output", "cache_read", "cache_write")
    by_step, by_mode, by_ba, tot = {}, {}, {}, dict.fromkeys(keys, 0)
    cost = 0.0
    for r in rows:
        usd = cost_usd(rt, r)
        cost += usd
        t = by_step.setdefault(r["step"], dict.fromkeys(keys, 0) | {"sessions": 0, "usd": 0.0})
        for k in keys:
            t[k] += num(r[k])
            tot[k] += num(r[k])
        t["sessions"] += 1
        t["usd"] += usd
        n = sum(num(r[k]) for k in keys)
        m = by_mode.setdefault(r["mode"], {"tokens": 0, "usd": 0.0})
        m["tokens"] += n
        m["usd"] += usd
        b = by_ba.setdefault(r["ba"] or "?", {"tokens": 0, "usd": 0.0})
        b["tokens"] += n
        b["usd"] += usd
    for t in by_step.values():
        t["total"] = sum(t[k] for k in keys)
    total = sum(tot.values())
    done = [r for r in recs if r["status"] in DONE]
    left = [r for r in recs if r["status"] not in DONE]
    done_usd = sum(by_step.get(r["step"], {}).get("usd", 0) for r in done)
    left_usd = sum(by_step.get(r["step"], {}).get("usd", 0) for r in left)
    avg = done_usd / len(done) if done else 0
    forecast = cost + max(0, avg * len(left) - left_usd) if done else None
    code = sum(r.get("code_lines", 0) for r in done)
    return {"rates": rt, "total": total, "split": tot, "usd": cost, "by_step": by_step, "by_mode": by_mode, "by_ba": by_ba,
            "avg_usd": avg, "forecast_usd": forecast, "usd_per_line": done_usd / code if code else 0,
            "steps_done": len(done), "steps_left": len(left), "unpriced": not rt["models"]}


def fmt_tok(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f} M"
    if n >= 1_000:
        return f"{n / 1_000:.0f} k"
    return str(n)


def cmd_tokens_add(a):
    append_csv(jpath(a.brain, "06_log", "tokens.csv"), TOKEN_COLS, {
        "date": now(), "ba": a.ba, "step": a.step, "mode": a.mode, "model": a.model, "input": a.input, "output": a.output,
        "cache_read": a.cache_read, "cache_write": a.cache_write, "note": a.note})
    total = a.input + a.output + a.cache_read + a.cache_write
    activity(a.brain, a.ba, a.step, f"tokens logged ({fmt_tok(total)}, {a.mode})")
    print(f"tokens logged for {a.step}: {fmt_tok(total)} (output {fmt_tok(a.output)}, cache read {fmt_tok(a.cache_read)})")


def cmd_tokens_import(a):
    if not os.path.exists(a.jsonl):
        die(f"file not found: {a.jsonl}")
    state_path = jpath(a.brain, "06_log", "token-imports.json")
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
    key = os.path.abspath(a.jsonl)
    start = 0 if a.all else state.get(key, 0)
    tot = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    seen, model, n = set(), "", 0
    for n, line in enumerate(open(a.jsonl, encoding="utf-8", errors="replace"), 1):
        if n <= start:
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        msg = obj.get("message") if isinstance(obj, dict) else None
        usage = msg.get("usage") if isinstance(msg, dict) else None
        if not isinstance(usage, dict):
            continue
        mid = msg.get("id")
        if mid and mid in seen:
            continue
        seen.add(mid)
        model = msg.get("model") or model
        tot["input"] += num(usage.get("input_tokens"))
        tot["output"] += num(usage.get("output_tokens"))
        tot["cache_read"] += num(usage.get("cache_read_input_tokens"))
        tot["cache_write"] += num(usage.get("cache_creation_input_tokens"))
    if not any(tot.values()):
        die("nothing new to import from this file since the last import (use --all to recount it, or 'tokens add' for figures typed by hand)")
    state[key] = n
    with open(state_path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)
    a.input, a.output, a.cache_read, a.cache_write = tot["input"], tot["output"], tot["cache_read"], tot["cache_write"]
    a.model = a.model or model
    a.note = (a.note + " " if a.note else "") + f"imported lines {start + 1}-{n} of {os.path.basename(a.jsonl)}"
    cmd_tokens_add(a)


def cmd_tokens_report(a):
    s = token_summary(a.brain)
    rt = s["rates"]
    sp = s["split"]
    print(f"total: {fmt_tok(s['total'])} tokens · {money(rt, s['usd'])}")
    print(f"  output {fmt_tok(sp['output'])} · input {fmt_tok(sp['input'])} · cache write {fmt_tok(sp['cache_write'])} · cache read {fmt_tok(sp['cache_read'])}")
    if s["total"]:
        print(f"  cache read is {100 * sp['cache_read'] // s['total']} % of the tokens: it is the context re-read at each call, billed at a fraction of the input price")
    for step, t in sorted(s["by_step"].items()):
        print(f"  {step}: {fmt_tok(t['total'])} · {money(rt, t['usd'])} · {t['sessions']} session(s) · output {fmt_tok(t['output'])}")
    for mode, m in sorted(s["by_mode"].items(), key=lambda kv: -kv[1]["usd"]):
        print(f"  mode {mode}: {fmt_tok(m['tokens'])} · {money(rt, m['usd'])}")
    if s["steps_done"]:
        print(f"average per validated step: {money(rt, s['avg_usd'])} · per code line kept: {money(rt, s['usd_per_line'])}")
        print(f"forecast at completion: {money(rt, s['forecast_usd'])} (average of validated steps applied to the {s['steps_left']} step(s) left; arithmetic, not a commitment)")
    if s["unpriced"]:
        print("no rates found: fill assets/rates.json in the skill or 00_context/RATES.json in the brain")
    elif not rt.get("usd_to_eur"):
        print("amounts in USD: set usd_to_eur in the rates file to show euros")


def cmd_event_add(a):
    append_csv(jpath(a.brain, "06_log", "events.csv"), EVENT_COLS,
               {"date": now(), "ba": a.ba, "step": a.step, "type": a.type, "detail": a.detail})
    activity(a.brain, a.ba, a.step, f"{a.type}: {a.detail}")
    print("event logged")


# ---------------------------------------------------------------- setup

def cmd_setup(a):
    src = os.path.join(SKILL_DIR, "assets", "brain-template")
    created = 0
    for root, _dirs, files in os.walk(src):
        target = os.path.join(a.brain, os.path.relpath(root, src))
        os.makedirs(target, exist_ok=True)
        for f in files:
            if f == ".gitkeep":
                continue
            dest = os.path.join(target, f)
            if not os.path.exists(dest):
                shutil.copyfile(os.path.join(root, f), dest)
                created += 1
    data = cfg(a.brain)
    for key in ("client", "profile", "prefix", "odoo", "lead", "reviewer", "repo"):
        val = getattr(a, key)
        if val:
            data[key] = val
    if a.bas:
        data["bas"] = [x.strip() for x in a.bas.split(",") if x.strip()]
    data.setdefault("profile", "project")
    data["skill_version"] = skill_version()
    save_cfg(a.brain, data)
    idx = jpath(a.brain, "INDEX.md")
    if os.path.exists(idx):
        s = open(idx, encoding="utf-8").read()
        if data.get("client"):
            s = re.sub(r"(?m)^# .*$", f"# {data['client']} — Strong promise · index", s, count=1)
        s = re.sub(r"(?m)^updated:.*$", f"updated: {now()} by {data.get('lead', '?')}", s, count=1)
        s = re.sub(r"(?m)^Profile:.*$", f"Profile: {data['profile']}", s, count=1)
        with open(idx, "w", encoding="utf-8") as fh:
            fh.write(s)
    activity(a.brain, data.get("lead", ""), "", "brain set up", "INDEX.md")
    missing = [k for k in ("client", "prefix", "odoo", "lead", "reviewer", "bas") if not data.get(k)]
    print(f"brain ready: {created} file(s) added from the template, 00_context/project.json written (skill {data['skill_version']})")
    if missing:
        print("still missing in project.json: " + ", ".join(missing))


# ---------------------------------------------------------------- records

def cmd_record_new(a):
    if os.path.exists(p_record(a.brain, a.step)) and not a.force:
        die(f"record {a.step} already exists (use --force to reset it)")
    challenge = a.challenge
    if challenge == "auto":
        challenge = "required" if a.kind in ("model", "logic") else "skip"
    rec = {
        "step": a.step, "title": a.title, "owner": a.owner, "module": a.module, "kind": a.kind, "challenge": challenge,
        "needs": [x for x in a.needs.split(",") if x], "tests": [x for x in a.tests.split(",") if x],
        "moments": [x for x in a.moments.split(",") if x],
        "status": "todo", "budget_lines": a.budget, "budget_note": "",
        "user_sees": "", "standard_used": [], "development": [],
        "proof": {"install": {"command": "", "ok": False}, "tests": {"command": "", "passed": 0, "failed": 0}},
        "ba_check": {"done": False, "by": "", "date": ""},
        "deviations": [], "shortcuts": [], "decisions": [], "bypass": [],
        "lines": {}, "files": [], "risk": "", "risk_flags": [],
        "review": {"required_by": "", "done": False, "by": "", "date": "", "findings": []},
        "challenger": {"run": False, "findings": 0, "accepted": 0}, "simplifier": {"run": False, "lines_removed": 0},
        "project_ready": False, "commit": "", "branch": "", "created": now(),
    }
    save(a.brain, rec)
    activity(a.brain, a.owner, a.step, "step planned", rel(a.brain, p_record(a.brain, a.step)))
    print(f"record {a.step} created · kind {a.kind} · challenge {challenge}")


def cmd_record_set(a):
    rec = load(a.brain, a.step)
    old_status = rec.get("status")
    for pair in a.pairs:
        if "=" not in pair:
            die(f"expected key=value, got {pair!r}")
        key, raw = pair.split("=", 1)
        try:
            val = json.loads(raw)
        except ValueError:
            val = raw
        if key == "status" and val == "validated":
            die("a step is validated by 'check --apply' only")
        node = rec
        parts = key.split(".")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        if parts[-1].endswith("+"):
            node.setdefault(parts[-1][:-1], []).append(val)
        else:
            node[parts[-1]] = val
    if rec["ba_check"].get("done") and not rec["ba_check"].get("date"):
        rec["ba_check"]["date"] = now()
    save(a.brain, rec)
    what = "pushed" if rec.get("status") == "pushed" and old_status != "pushed" else "record updated: " + ", ".join(p.split("=")[0] for p in a.pairs)
    activity(a.brain, a.by or rec.get("owner"), a.step, what, rel(a.brain, p_record(a.brain, a.step)))
    print(f"record {a.step} updated")


def cmd_subtask(a):
    recs = [load(a.brain, a.step)] if a.step else all_records(a.brain)
    for r in recs:
        path = brief_of(a.brain, r["step"])
        if not path:
            print(f"--- {r['step']}: no brief found in 03_plan/steps/", file=sys.stderr)
            continue
        print(f"===== Sub-task title: [{cfg(a.brain).get('client', 'Prototype')}] {r['step']} — {r['title']}")
        print("===== Description (paste as is):")
        print(open(path, encoding="utf-8").read().strip())
        print()


# ---------------------------------------------------------------- requests

def requests(brain):
    return read_csv(jpath(brain, "06_log", "requests.csv"), REQ_COLS)


def write_request_sheets(brain):
    rows = requests(brain)
    folder = jpath(brain, "08_requests")
    os.makedirs(folder, exist_ok=True)
    for person in sorted({r["to"] for r in rows}):
        mine = [r for r in rows if r["to"] == person]
        op = [r for r in mine if r["status"] == "open"]
        out = [f"# Requests for {person}", "", f"Generated {now()} from 06_log/requests.csv. Answer with `sp.py request close <id> --by {person} --answer \"…\"`, "
               "or tell the agent; never edit this file.", "", f"## Open ({len(op)})", ""]
        if op:
            out += ["| ID | Since | From | Type | Step | Subject | Document |", "| --- | --- | --- | --- | --- | --- | --- |"]
            out += [f"| {r['id']} | {r['created']} | {r['from']} | {r['type']} | {r['step']} | {r['subject']} | "
                    + (f"[{os.path.basename(r['doc'])}](../{r['doc']})" if r["doc"] else "—") + " |" for r in op]
        else:
            out.append("Nothing waiting.")
        closed = [r for r in mine if r["status"] != "open"][-10:]
        if closed:
            out += ["", "## Last closed", "", "| ID | Closed | Subject | Answer |", "| --- | --- | --- | --- |"]
            out += [f"| {r['id']} | {r['closed']} | {r['subject']} | {r['answer']} |" for r in reversed(closed)]
        with open(os.path.join(folder, f"{person}.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(out) + "\n")


def new_request(brain, frm, to, typ, step, subject, doc=""):
    rows = requests(brain)
    for r in rows:
        if r["status"] == "open" and (r["to"], r["type"], r["step"], r["subject"]) == (to, typ, step, subject):
            return r["id"], False
    rid = f"R-{len(rows) + 1:03d}"
    rows.append({"id": rid, "created": now(), "from": frm, "to": to, "type": typ, "step": step, "subject": subject,
                 "doc": doc, "status": "open", "closed": "", "by": "", "answer": ""})
    write_csv(jpath(brain, "06_log", "requests.csv"), REQ_COLS, rows)
    write_request_sheets(brain)
    activity(brain, frm, step, f"request {rid} to {to}: {subject}", f"08_requests/{to}.md")
    return rid, True


def close_requests(brain, by, answer, rid=None, typ=None, step=None):
    rows = requests(brain)
    closed = []
    for r in rows:
        if r["status"] == "open" and ((rid and r["id"] == rid) or (not rid and r["type"] == typ and r["step"] == (step or ""))):
            r.update({"status": "done", "closed": now(), "by": by, "answer": answer})
            closed.append(r)
    if closed:
        write_csv(jpath(brain, "06_log", "requests.csv"), REQ_COLS, rows)
        write_request_sheets(brain)
        for r in closed:
            activity(brain, by, r["step"], f"request {r['id']} closed: {answer}", f"08_requests/{r['to']}.md")
    return closed


def cmd_request_new(a):
    rid, created = new_request(a.brain, a.frm, a.to, a.type, a.step, a.subject, a.doc)
    print(f"request {rid} {'created' if created else 'already open'} for {a.to} → 08_requests/{a.to}.md")


def cmd_request_close(a):
    if not close_requests(a.brain, a.by, a.answer, rid=a.id):
        die(f"no open request {a.id}")
    print(f"request {a.id} closed")


def cmd_request_list(a):
    rows = [r for r in requests(a.brain) if (not a.to or r["to"] == a.to) and (a.all or r["status"] == "open")]
    for r in rows:
        mark = c("open", "amber") if r["status"] == "open" else c("done", "green")
        print(f"{r['id']} {mark} · to {r['to']} from {r['from']} · {r['type']} {r['step']} · {r['subject']}" + (f" · {r['doc']}" if r["doc"] else ""))
    if not rows:
        print("no request")


# ---------------------------------------------------------------- plan

def cmd_plan_card(a):
    recs = all_records(a.brain)
    if not recs:
        die("no step record yet: run mode plan first")
    conf = cfg(a.brain)
    out = [f"# Plan to validate — {conf.get('client', 'prototype')}", "",
           f"Generated {now()} · profile {profile_of(a.brain)} · for the tech reviewer ({conf.get('reviewer', '?')}). One page: the briefs are linked, not copied.", "",
           "## Steps", "", "| Step | Owner | Module | Kind | Depends on | Line budget | Challenge | Brief |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in recs:
        b = brief_of(a.brain, r["step"])
        out.append(f"| {r['step']} {r['title']} | {r.get('owner')} | `{r.get('module')}` | {r.get('kind', '?')} | {r.get('depends', '—') or '—'} | "
                   f"{r.get('budget_lines')} | {r.get('challenge', '?')} | " + (f"[brief](../../{rel(a.brain, b)})" if b else "missing") + " |")
    risky = [r for r in recs if r.get("kind") in ("model", "logic")]
    out += ["", "## Where the risk is expected", ""]
    out += [f"- {r['step']} {r['title']}: kind `{r['kind']}` — " + ("; ".join(r.get("development", [])) or "see the brief") for r in risky] or ["- no step declares a new model or business logic"]
    conf_rows = read_csv(jpath(a.brain, "03_plan", "CONFIG.csv"), CFG_COLS)
    if conf_rows:
        out += ["", "## Settings the prototype relies on", "", "| ID | Step | What | Where | Applied by |", "| --- | --- | --- | --- | --- |"]
        out += [f"| {r['id']} | {r['step']} | {r['what']} | {r['where']} | {r['mode']} |" for r in conf_rows]
    out += ["", "## Questions for the reviewer", "",
            "1. Is the foundation step (S0) the right place for the shared models and fields? yes / no",
            "2. Does any step rebuild something standard Odoo already does? no / yes: which",
            "3. Is the split into modules right for a project that keeps this code? yes / no",
            "4. Are the steps of kind `model` or `logic` the only ones that need your review? yes / no: add",
            "5. Is the way settings are packaged (module or manual) acceptable? yes / no", "",
            "## Answer", "", "Verdict: validated / validated with changes / to rework", "",
            f"Record it with `sp.py plan-validated <brain> --by {conf.get('reviewer', '<TRI>')} --verdict validated --note \"…\"`, or tell the BA, who records it.", ""]
    folder = jpath(a.brain, "06_log", "reviews")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "PLAN.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    if conf.get("reviewer"):
        rid, _ = new_request(a.brain, a.by or conf.get("lead", ""), conf["reviewer"], "validation", "", "Validate the plan", "06_log/reviews/PLAN.md")
        print(f"request {rid} open for {conf['reviewer']}")
    print(f"plan card written: {furl(os.path.join(folder, 'PLAN.md'))}")


def cmd_plan_validated(a):
    conf = cfg(a.brain)
    conf["plan"].update({"validated_by": a.by, "validated_on": now(), "verdict": a.verdict, "note": a.note})
    if a.analysis:
        conf["plan"]["analysis"] = a.analysis
    save_cfg(a.brain, conf)
    close_requests(a.brain, a.by, f"{a.verdict}" + (f": {a.note}" if a.note else ""), typ="validation", step="")
    activity(a.brain, a.by, "", f"plan {a.verdict}", "06_log/reviews/PLAN.md")
    print(f"plan {a.verdict} by {a.by}" + ("" if a.verdict == "validated" else " — the build stays blocked until the verdict is 'validated'"))
    print("Write the decision in 00_context/DECISIONS.md (owner: the BA lead).")


def plan_ok(brain):
    return profile_of(brain) == "demo" or cfg(brain)["plan"].get("verdict") == "validated"


# ---------------------------------------------------------------- check

def git(repo, *args):
    res = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if res.returncode != 0:
        die(f"git {' '.join(args)}: {res.stderr.strip()}")
    return res.stdout


def classify(path):
    low = "/" + path.lower()
    name = low.rsplit("/", 1)[-1]
    if "/tests/" in low or name.startswith("test_"):
        return "tests"
    if "/static/" in low or low.endswith((".js", ".scss", ".css")):
        return "js"
    if low.endswith(".py"):
        return "python"
    if low.endswith(".xml"):
        return "data" if "/data/" in low or "/demo/" in low else "xml"
    if low.endswith(".csv"):
        return "data"
    return "other"


def owners(brain):
    out = {}
    path = jpath(brain, "00_context", "OWNERS.md")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            cells = [x.strip().strip("`") for x in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] and not set(cells[0]) <= set("-: ") and not cells[0].lower().startswith("module"):
                out[cells[0]] = cells[1]
    return out


def write_card(brain, step):
    rec = load(brain, step)
    ts = token_summary(brain)
    tok = ts["by_step"].get(step, {})
    who = {"tech": "Tech review required", "ba": "BA review is enough"}.get(rec["review"].get("required_by"), "Run 'check' first")
    L = rec.get("lines", {})
    b = brief_of(brain, step)
    out = [f"# Review card — {rec['step']} {rec['title']}", "",
           f"**{who}** · risk: **{rec.get('risk') or 'not computed'}** · profile: {rec.get('profile', '?')} · "
           f"{'project-ready' if rec.get('project_ready') else 'not project-ready'} · generated {now()}", "",
           "| | |", "| --- | --- |",
           f"| Owner / module | {rec.get('owner')} / `{rec.get('module')}` |",
           f"| Needs covered | {', '.join(rec.get('needs', [])) or '—'} |",
           f"| What the user sees | {rec.get('user_sees') or '—'} |",
           f"| Standard used | {'; '.join(rec.get('standard_used', [])) or '—'} |",
           f"| Development | {'; '.join(rec.get('development', [])) or 'none'} |",
           f"| Lines | {rec.get('code_lines', 0)} code for a budget of {rec.get('budget_lines')} "
           f"(Python {L.get('python', 0)}, XML {L.get('xml', 0)}, JS {L.get('js', 0)}) · tests {L.get('tests', 0)} · data {L.get('data', 0)}"
           + (f" · over budget: {rec['budget_note']}" if rec.get("budget_note") else "") + " |",
           f"| Tokens | {fmt_tok(tok.get('total', 0))} · {money(ts['rates'], tok.get('usd', 0))} · {tok.get('sessions', 0)} session(s) |",
           f"| Commit | `{rec.get('commit') or '—'}` on `{rec.get('branch') or '—'}` |",
           "| Documents | " + (f"[brief](../../{rel(brain, b)}) · " if b else "") + f"[record](../records/{step}.json) |", "",
           "## Controls", ""]
    for cid, state in rec.get("controls", {}).items():
        mark = {"pass": "ok", "fail": "FAILED", "bypassed": "BYPASSED", "warn": "warning"}[state]
        out.append(f"- {mark} — {cid} {CHECKS[cid]}")
    for b_ in rec.get("bypass", []):
        out.append(f"  - bypass {b_['check']}: {b_['reason']} ({b_['by']}, {b_['date']})")
    out += ["", "## What to look at", ""]
    out += [f"- {f}" for f in rec.get("risk_flags", [])] or ["- nothing flagged"]
    risky = [f for f in rec.get("files", []) if (classify(f) in ("python", "js") or f.endswith("ir.model.access.csv"))
             and os.path.basename(f) not in ("__init__.py", "__manifest__.py")]
    if risky:
        out += ["", "Files to open: " + ", ".join(f"`{f}`" for f in risky[:8])]
    for title, key in (("Deviations from the brief", "deviations"), ("Decisions", "decisions")):
        if rec.get(key):
            out += ["", f"## {title}", ""] + [f"- {d}" for d in rec[key]]
    if rec.get("shortcuts"):
        out += ["", "## Shortcuts to redo in the project", ""]
        out += [f"- {s.get('what')} → {s.get('redo_in_project', '')}" for s in rec["shortcuts"]]
    rv = rec["review"]
    out += ["", "## Review", ""]
    if rv.get("done"):
        out += [f"Reviewed by {rv.get('by')} on {rv.get('date')}."] + [f"- {f}" for f in rv.get("findings", [])]
    else:
        out += [f"Not reviewed yet. Record the verdict with `sp.py review <brain> {step} --by <TRI> --verdict ok` (add `--finding \"…\"` per finding)."]
    folder = jpath(brain, "06_log", "reviews")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{step}.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    return path


def cmd_card(a):
    print(f"review card written: {furl(write_card(a.brain, a.step))}")


def cmd_review(a):
    rec = load(a.brain, a.step)
    rv = rec["review"]
    rv["findings"] = rv.get("findings", []) + (a.finding or [])
    rv.update({"by": a.by, "date": now(), "done": a.verdict == "ok"})
    save(a.brain, rec)
    for f in a.finding or []:
        append_csv(jpath(a.brain, "06_log", "events.csv"), EVENT_COLS, {"date": now(), "ba": a.by, "step": a.step, "type": "finding", "detail": f})
    close_requests(a.brain, a.by, a.verdict + (f", {len(a.finding)} finding(s)" if a.finding else ""), typ="review", step=a.step)
    if a.verdict != "ok":
        new_request(a.brain, a.by, rec.get("owner", ""), "question", a.step, f"Fix the review findings on {a.step}", f"06_log/reviews/{a.step}.md")
    write_card(a.brain, a.step)
    activity(a.brain, a.by, a.step, f"review: {a.verdict}", f"06_log/reviews/{a.step}.md")
    print(f"review of {a.step} recorded: {a.verdict}")


def cmd_check(a):
    rec = load(a.brain, a.step)
    profile = a.profile or profile_of(a.brain)
    conf = cfg(a.brain)
    repo = a.repo or conf.get("repo") or die("--repo is needed (or set repo in project.json)")
    base = a.base or rec.get("base") or "HEAD~1"
    head = a.head or "HEAD"
    numstat = git(repo, "diff", "--numstat", base, head)
    added_text = git(repo, "diff", "-U0", base, head)
    lines = dict.fromkeys(("python", "xml", "js", "tests", "data", "other"), 0)
    files, outside, modules = [], [], set()
    for row in numstat.splitlines():
        cols = row.split("\t")
        if len(cols) != 3:
            continue
        add, _dele, path = cols
        files.append(path)
        lines[classify(path)] += num(add) if add != "-" else 0
        top = path.split("/")[0]
        if "/" not in path:
            if path not in ROOT_OK:
                outside.append(path)
        elif os.path.exists(os.path.join(repo, top, "__manifest__.py")):
            modules.add(top)
        else:
            outside.append(path)
    added = [l[1:] for l in added_text.splitlines() if l.startswith("+") and not l.startswith("+++")]
    code_lines = lines["python"] + lines["xml"] + lines["js"]
    tok = token_summary(a.brain)["by_step"].get(a.step)
    own = owners(a.brain)
    results = {}

    def put(cid, ok, detail=""):
        results[cid] = (bool(ok), detail)

    missing = [k for k in ("needs", "user_sees", "standard_used") if not rec.get(k)]
    put("C1", not missing, "missing: " + ", ".join(missing) if missing else "")
    inst = rec["proof"]["install"]
    put("C2", inst.get("ok") and inst.get("command"), "" if inst.get("ok") else "no install proof in the record")
    t = rec["proof"]["tests"]
    need_tests = max(1, len(rec.get("tests", [])))
    put("C3", num(t.get("failed")) == 0 and num(t.get("passed")) >= need_tests,
        f"passed {num(t.get('passed'))}, failed {num(t.get('failed'))}, expected at least {need_tests}")
    put("C4", rec["ba_check"].get("done"), "the BA has not replayed the flow")
    budget = rec.get("budget_lines", 200)
    put("C5", code_lines <= budget, f"{code_lines} lines for a budget of {budget}" + ("" if rec.get("budget_note") else " — write why in the record (budget_note)"))
    put("C6", not outside, "outside modules: " + ", ".join(outside[:5]))
    js_files = [f for f in files if classify(f) == "js"]
    put("C7", not js_files or rec.get("decisions"), "static/JS without decision: " + ", ".join(js_files[:3]))
    hard_ids = [l.strip()[:70] for l in added if re.search(r"browse\(\s*\d+\s*\)|\bid\s*==\s*\d+|ref=\"\d+\"|\bids?\s*=\s*\[\s*\d", l)]
    put("C8", not hard_ids, "; ".join(hard_ids[:3]))
    new_model = any(re.search(r"^\s*_name\s*=", l) for l in added)
    acl = any(f.endswith("ir.model.access.csv") for f in files)
    put("C9", not new_model or acl, "new model without ir.model.access.csv")
    data_py = [f for f in files if f.split("/")[0].endswith(("_demo", "_config")) and f.endswith(".py")
               and os.path.basename(f) not in ("__init__.py", "__manifest__.py")]
    put("C10", not data_py, "python in a data-only module: " + ", ".join(data_py[:3]))
    foreign = sorted(m for m in modules if own.get(m) and own[m] != rec.get("owner"))
    put("C11", not foreign, "modules owned by someone else: " + ", ".join(foreign))
    put("C12", tok, "no line in 06_log/tokens.csv for this step")
    put("C13", plan_ok(a.brain), "run plan-card, then plan-validated once the reviewer answered")

    bypass = {b["check"]: b for b in rec.get("bypass", [])}
    for cid in a.skip or []:
        if cid not in CHECKS:
            die(f"unknown check {cid}")
        if cid in NO_BYPASS:
            die(f"{cid} cannot be bypassed: {CHECKS[cid]}")
        if not a.reason or not a.by:
            die("--skip needs --reason and --by")
        bypass[cid] = {"check": cid, "reason": a.reason, "by": a.by, "date": now()}
    bypass = {k: b for k, b in bypass.items() if not results[k][0]}
    rec["bypass"] = list(bypass.values())

    flags = []
    if new_model:
        flags.append("new model")
    if acl or any("/security/" in "/" + f for f in files):
        flags.append("security / access rights")
    overrides = sorted({m.group(1) for l in added
                        for m in [re.search(r"def\s+(create|write|unlink|copy|action_\w+|button_\w+|_prepare_\w+)\s*\(", l)] if m})
    if overrides and any("super()" in l for l in added):
        flags.append("standard method extended: " + ", ".join(overrides[:4]))
    if any(re.search(r"store\s*=\s*True", l) for l in added):
        flags.append("stored computed field")
    if js_files:
        flags.append("JavaScript / static assets")
    if any(re.search(r"\.sudo\(\)|cr\.execute\(", l) for l in added):
        flags.append("sudo() or raw SQL")
    amber = []
    if not results["C5"][0]:
        amber.append("line budget exceeded" + (f": {rec['budget_note']}" if rec.get("budget_note") else " (no reason recorded)"))
    if rec.get("deviations"):
        amber.append("deviation from the brief")
    if bypass:
        amber.append("control bypassed: " + ", ".join(sorted(bypass)))
    risk = "red" if flags else ("amber" if amber else "green")

    blocking, warnings = [], []
    for cid, (ok, detail) in results.items():
        if ok:
            continue
        line = f"{cid} {CHECKS[cid]}" + (f" — {detail}" if detail else "")
        if cid in bypass:
            warnings.append(line + f" [bypassed: {bypass[cid]['reason']}]")
        elif cid in WARN_ONLY or (profile == "demo" and cid not in DEMO_BLOCKING):
            warnings.append(line)
        else:
            blocking.append(line)
    soft_fail = [k for k, (ok, _d) in results.items() if not ok and k not in WARN_ONLY]
    rec.update({
        "lines": {k: v for k, v in lines.items() if v}, "code_lines": code_lines, "files": files, "base": base,
        "risk": risk, "risk_flags": flags + amber, "profile": profile, "project_ready": not soft_fail and not bypass,
        "controls": {k: ("pass" if ok else ("bypassed" if k in bypass else ("warn" if k in WARN_ONLY else "fail")))
                     for k, (ok, _d) in results.items()},
    })
    rec["review"]["required_by"] = "tech" if risk == "red" else "ba"
    print(f"{a.step} · profile {profile} · risk {c(risk, risk)} · review by {rec['review']['required_by']}")
    print(f"lines: {code_lines} code (budget {budget}), {lines['tests']} tests, {lines['data']} data")
    for line in warnings:
        print("  " + c("⚠ warn ", "amber") + line)
    for line in blocking:
        print("  " + c("✗ BLOCK", "red") + " " + line)
    if flags:
        print("  risk  " + "; ".join(flags))
    who = a.by or rec.get("owner", "")
    if blocking:
        save(a.brain, rec)
        activity(a.brain, who, a.step, "controls blocked: " + ", ".join(l.split()[0] for l in blocking), rel(a.brain, p_record(a.brain, a.step)))
        print(c("result: BLOCKED", "red") + " — the step cannot be marked validated")
        sys.exit(1)
    if a.apply:
        rec["status"] = "validated"
        rec["validated_on"] = now()
        rec["commit"] = git(repo, "rev-parse", "--short", head).strip()
        rec["branch"] = git(repo, "rev-parse", "--abbrev-ref", head).strip()
    save(a.brain, rec)
    ready = "project-ready" if rec["project_ready"] else "NOT project-ready (controls failed or bypassed)"
    print(c("result: OK", "green") + f" — {ready}" + (" — status set to validated" if a.apply else " — run again with --apply to validate"))
    if a.apply:
        card = write_card(a.brain, a.step)
        activity(a.brain, who, a.step, f"validated (risk {risk})", rel(a.brain, card))
        print(f"review card: {furl(card)}")
        if risk == "red" and conf.get("reviewer"):
            rid, created = new_request(a.brain, who, conf["reviewer"], "review", a.step, f"Review {a.step} {rec['title']} (risk red)", rel(a.brain, card))
            if created:
                print(f"request {rid} open for {conf['reviewer']}: review of {a.step}")


# ---------------------------------------------------------------- config, moments

def cmd_config_add(a):
    path = jpath(a.brain, "03_plan", "CONFIG.csv")
    rows = read_csv(path, CFG_COLS)
    cid = f"CF-{len(rows) + 1:02d}"
    rows.append({"id": cid, "step": a.step, "need": a.need, "what": a.what, "where": a.where, "mode": a.mode,
                 "status": "todo", "db": "", "by": a.by, "date": now()})
    write_csv(path, CFG_COLS, rows)
    activity(a.brain, a.by, a.step, f"setting {cid} listed: {a.what}", "03_plan/CONFIG.csv")
    print(f"setting {cid} listed ({a.mode})")


def cmd_config_done(a):
    path = jpath(a.brain, "03_plan", "CONFIG.csv")
    rows = read_csv(path, CFG_COLS)
    hit = [r for r in rows if r["id"] == a.id]
    if not hit:
        die(f"unknown setting {a.id}")
    dbs = [d for d in hit[0]["db"].split(" ") if d]
    if a.db and a.db not in dbs:
        dbs.append(a.db)
    hit[0].update({"status": "done", "db": " ".join(dbs), "by": a.by, "date": now()})
    write_csv(path, CFG_COLS, rows)
    activity(a.brain, a.by, hit[0]["step"], f"setting {a.id} applied" + (f" on {a.db}" if a.db else ""), "03_plan/CONFIG.csv")
    print(f"setting {a.id} done")


def cmd_config_list(a):
    rows = read_csv(jpath(a.brain, "03_plan", "CONFIG.csv"), CFG_COLS)
    for r in rows:
        mark = c("done", "green") if r["status"] == "done" else c("todo", "amber")
        print(f"{r['id']} {mark} · {r['mode']} · {r['step']} · {r['what']} · {r['where']}" + (f" · on {r['db']}" if r["db"] else ""))
    if not rows:
        print("no setting listed")


def cmd_moment(a):
    append_csv(jpath(a.brain, "04_demo", "rehearsal.csv"), REH_COLS,
               {"date": now(), "moment": a.moment, "result": a.result, "by": a.by, "note": a.note})
    activity(a.brain, a.by, "", f"moment {a.moment} rehearsed: {a.result}", "04_demo/SCENARIO.md")
    print(f"{a.moment}: {a.result}")


def moments(brain):
    path = jpath(brain, "04_demo", "SCENARIO.md")
    out = []
    if not os.path.exists(path):
        return out
    recs = {r["step"]: r for r in all_records(brain)}
    last = {}
    for r in read_csv(jpath(brain, "04_demo", "rehearsal.csv"), REH_COLS):
        last[r["moment"]] = r
    for line in open(path, encoding="utf-8"):
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"M\d+", cells[0]) and len(cells) > 2 and cells[2]:
            cells += [""] * (7 - len(cells))
            steps = re.findall(r"S\d+", cells[5])
            steps = steps or [s for s, r in recs.items() if cells[0] in r.get("moments", [])]
            known = [recs[s] for s in steps if s in recs]
            if cells[0] in last:
                state = "rehearsed" if last[cells[0]]["result"] == "played" else "broken"
            elif known and all(r["status"] in DONE for r in known):
                state = "playable"
            elif known and any(r["status"] != "todo" or r["proof"]["install"].get("ok") for r in known):
                state = "building"
            else:
                state = "planned"
            out.append({"id": cells[0], "who": cells[1], "screen": cells[2], "message": cells[3], "steps": steps, "state": state,
                        "note": last.get(cells[0], {}).get("note", "")})
    return out


# ---------------------------------------------------------------- journey

def needs_table(brain):
    path = jpath(brain, "02_needs", "NEEDS.md")
    rows = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            cells = [x.strip() for x in line.strip().strip("|").split("|")]
            if cells and re.fullmatch(r"N-\d+", cells[0]) and len(cells) > 1 and cells[1]:
                cells += [""] * (9 - len(cells))
                rows.append({"id": cells[0], "need": cells[1], "source": cells[2], "in": cells[3].lower().startswith("y"),
                             "how": cells[4], "standard": cells[5], "moment": cells[6], "step": cells[7]})
    return rows


def substeps(brain, rec):
    """State of each sub-step of a step: ok, todo, na (not required) or blk (controls failing)."""
    chal = find_file(jpath(brain, "03_plan", "challenges"), rec["step"])
    t = rec["proof"]["tests"]
    validated = rec["status"] in DONE
    if rec["review"].get("required_by") == "tech":
        review = "ok" if rec["review"].get("done") else "todo"
    else:
        review = "na" if validated else "todo"
    return {
        "Brief": "ok" if brief_of(brain, rec["step"]) else "todo",
        "Challenge": "ok" if rec.get("challenger", {}).get("run") or chal
        else ("na" if rec.get("challenge", "required") == "skip" or profile_of(brain) == "demo" or validated else "todo"),
        "Build": "ok" if rec["proof"]["install"].get("ok") and num(t.get("passed")) > 0 and num(t.get("failed")) == 0 else "todo",
        "BA check": "ok" if rec["ba_check"].get("done") else "todo",
        "Controls": "ok" if validated else ("blk" if any(v == "fail" for v in rec.get("controls", {}).values()) else "todo"),
        "Review": review,
        "Pushed": "ok" if rec["status"] == "pushed" else "todo",
    }


def actions(brain):
    """Who must do what next. Derived from the records, the plan state and the open requests."""
    conf = cfg(brain)
    recs = all_records(brain)
    reviewer, lead = conf.get("reviewer", ""), conf.get("lead", "")
    acts = []

    def add(who, what, step="", doc="", mode="", kind="next", since=""):
        acts.append({"who": who or "?", "what": what, "step": step, "doc": doc, "mode": mode, "kind": kind, "since": since})

    open_req = [r for r in requests(brain) if r["status"] == "open"]
    for r in open_req:
        add(r["to"], r["subject"], r["step"], r["doc"], "", "request", f"asked by {r['from']} on {r['created']} · {r['id']}")
    if not recs:
        if not conf.get("client"):
            add(lead, "Set up the prototype (sp.py setup)", "", "INDEX.md", "setup")
        elif not (needs_table(brain) and moments(brain)):
            add(lead, "Frame the need: needs and demo scenario", "", "02_needs/NEEDS.md", "frame")
        else:
            add(lead, "Plan the steps: one brief and one record per step", "", "03_plan/PLAN.md", "plan")
        return acts
    if recs and not plan_ok(brain):
        if not any(r["type"] == "validation" for r in open_req):
            add(lead or recs[0].get("owner"), "Send the plan to the tech reviewer (sp.py plan-card)", "", "03_plan/PLAN.md", "plan")
        return acts
    seen_owner = set()
    for r in recs:
        s = substeps(brain, r)
        owner = r.get("owner", "")
        label = f"{r['step']} {r['title']}"
        brief = rel(brain, brief_of(brain, r["step"]))
        pending = next((k for k in SUBSTEPS if s[k] in ("todo", "blk")), None)
        if pending is None:
            continue
        if pending == "Review":
            if not any(q["type"] == "review" and q["step"] == r["step"] for q in open_req):
                add(reviewer, f"Review {label} (risk red)", r["step"], f"06_log/reviews/{r['step']}.md", "")
            continue
        if pending == "Pushed":
            add(owner, f"Ship {label}", r["step"], brief, "ship", "alt" if owner in seen_owner else "next")
            continue
        if owner in seen_owner:
            continue
        seen_owner.add(owner)
        if pending == "Brief":
            add(owner, f"Write the brief of {label}", r["step"], "03_plan/PLAN.md", "plan")
        elif pending == "Challenge":
            add(owner, f"Challenge the brief of {label}", r["step"], brief, "challenge")
        elif pending == "Build":
            add(owner, f"Build {label}", r["step"], brief, "build")
        elif pending == "BA check":
            add(owner, f"Replay the flow of {label} in the interface, then run the controls", r["step"], brief, "build")
        elif pending == "Controls":
            failing = [k for k, v in r.get("controls", {}).items() if v == "fail"]
            add(owner, (f"Fix {r['step']}: " + ", ".join(f"{k} {CHECKS[k]}" for k in failing)) if failing else f"Run the controls on {label}",
                r["step"], f"06_log/records/{r['step']}.json", "build")
    if recs and all(r["status"] == "pushed" for r in recs):
        hand = jpath(brain, "07_handover")
        if not os.path.exists(os.path.join(hand, "BOOKLET.md")):
            add(lead, "Write the customer booklet", "", "04_demo/SCENARIO.md", "booklet")
        if not any(m["state"] in ("rehearsed", "broken") for m in moments(brain)):
            add(lead, "Rehearse the scenario on a fresh database", "", "04_demo/SCENARIO.md", "rehearse")
        txt = open(os.path.join(hand, "HANDOVER.md"), encoding="utf-8").read() if os.path.exists(os.path.join(hand, "HANDOVER.md")) else ""
        if not txt or "TO WRITE" in txt:
            add(lead, "Write the handover for the project", "", "07_handover/HANDOVER.md", "handover", "alt")
    todo_cfg = [r for r in read_csv(jpath(brain, "03_plan", "CONFIG.csv"), CFG_COLS) if r["status"] != "done" and r["mode"] == "manual"]
    if todo_cfg:
        add(lead, f"Apply {len(todo_cfg)} manual setting(s) still to do", "", "03_plan/CONFIG.csv", "", "alt")
    return acts


def journey(brain):
    recs = all_records(brain)
    conf = cfg(brain)
    profile = profile_of(brain)
    idx = jpath(brain, "INDEX.md")
    idx_text = open(idx, encoding="utf-8").read() if os.path.exists(idx) else ""
    title = conf.get("client") or (idx_text.splitlines()[0].strip("# ").replace(" — Strong promise · index", "") if idx_text else "") or "Prototype"
    needs = needs_table(brain)
    mom = moments(brain)
    validated = [r for r in recs if r["status"] in DONE]
    pushed = [r for r in recs if r["status"] == "pushed"]
    setup_ok = bool(conf.get("client")) or (bool(idx_text) and "<Client>" not in idx_text.splitlines()[0])
    frame_ok = bool(needs) and bool(mom)
    hand = jpath(brain, "07_handover")
    hand_txt = open(os.path.join(hand, "HANDOVER.md"), encoding="utf-8").read() if os.path.exists(os.path.join(hand, "HANDOVER.md")) else ""
    booklet_ok = os.path.exists(os.path.join(hand, "BOOKLET.md"))
    rehearsed = [m for m in mom if m["state"] in ("rehearsed", "broken")]
    n_in = len([n for n in needs if n["in"]])
    plan_detail = f"{len(recs)} step(s)" if recs else "no step yet"
    if recs and profile == "project":
        v = conf["plan"]
        plan_detail += (f", validated by {v.get('validated_by')}" if v.get("verdict") == "validated"
                        else (f", {v['verdict']} by {v.get('validated_by')}" if v.get("verdict") else f", waiting for {conf.get('reviewer') or 'the tech reviewer'}"))
    phases = [
        ("Setup", setup_ok, "brain ready" if setup_ok else "to do"),
        ("Frame", frame_ok, f"{n_in} need(s) in, {len(needs) - n_in} out, {len(mom)} scenario moment(s)" if needs or mom else "to do"),
        ("Plan", bool(recs) and plan_ok(brain), plan_detail),
        ("Build", bool(recs) and len(validated) == len(recs), f"{len(validated)}/{len(recs)} step(s) validated" if recs else ""),
        ("Ship", bool(recs) and len(pushed) == len(recs), f"{len(pushed)}/{len(recs)} step(s) pushed" if recs else ""),
        ("Rehearse", booklet_ok and bool(mom) and len(rehearsed) == len(mom),
         ("booklet written" if booklet_ok else "booklet to write") + f", {len(rehearsed)}/{len(mom)} moment(s) rehearsed"),
        ("Handover", bool(hand_txt) and "TO WRITE" not in hand_txt, "written" if hand_txt and "TO WRITE" not in hand_txt else ("skeleton generated" if hand_txt else "")),
    ]
    current = next((name for name, ok, _ in phases if not ok), None)
    short = []
    for name, ok, _ in phases:
        key = name.lower()
        if ok:
            short.append(f"{key} ✓")
        elif name == current:
            extra = f" {len(validated)}/{len(recs)}" if name == "Build" else (f" {len(pushed)}/{len(recs)}" if name == "Ship" else "")
            short.append(f"{key}{extra} ▶")
        else:
            short.append(key)
    return {"title": title, "profile": profile, "phases": phases, "current": current, "records": recs,
            "actions": actions(brain), "moments": mom, "line": " · ".join(short), "conf": conf}


def starter(brain, act):
    if not act.get("mode"):
        return ""
    step = f", step {act['step']}" if act["step"] else ""
    return f"/strong-promise-prototype — brain: {os.path.abspath(brain)}. Mode: {act['mode']}{step}."


def cmd_where(a):
    j = journey(a.brain)
    acts = [x for x in j["actions"] if not a.user or x["who"] == a.user]
    if a.line:
        print(j["line"])
        return
    if a.next:
        first = next((x for x in acts if x["kind"] != "alt" and starter(a.brain, x)), None) or next((x for x in acts if starter(a.brain, x)), None)
        if not first:
            print("No conversation to open" + (f" for {a.user}" if a.user else "") + ": " + (f"{acts[0]['who']} — {acts[0]['what']}" if acts else "nothing is waiting") + ".")
            return
        print(f"Next for {first['who']}: {first['what']}")
        print("Open a new conversation and paste:")
        print("  " + starter(a.brain, first))
        return
    print(c(f"{j['title']} — profile {j['profile']} — skill {skill_version()}", "bold"))
    for name, ok, detail in j["phases"]:
        mark = c("✓", "green") if ok else (c("▶", "blue") if name == j["current"] else c("·", "dim"))
        print(f"  {mark} {name:<10} {detail}")
    if j["records"]:
        print("  " + c(f"{'':<34}" + " ".join(f"{k[:5]:<5}" for k in SUBSTEPS), "dim"))
        sym = {"ok": c("✓", "green"), "todo": c("·", "dim"), "na": c("—", "dim"), "blk": c("✗", "red")}
        for r in j["records"]:
            s = substeps(a.brain, r)
            first = next((k for k in SUBSTEPS if s[k] in ("todo", "blk")), None)
            cells = [c("▶", "blue") if k == first and s[k] == "todo" else sym[s[k]] for k in SUBSTEPS]
            label = f"{r['step']} {r['title']}"[:26]
            print(f"  {label:<27}{r.get('owner', ''):<5}  " + "     ".join(cells))
    print(c("Who does what next", "bold"))
    for x in acts or [{"who": "—", "what": "Nothing left: the prototype is closed", "kind": "next", "doc": "", "since": ""}]:
        mark = {"next": c("→", "blue"), "request": c("!", "amber"), "alt": c("○", "dim")}[x["kind"]]
        line = f"  {mark} {c(x['who'], 'bold')}: {x['what']}"
        if x["since"]:
            line += c(f"  [{x['since']}]", "dim")
        print(line)
        if x["doc"]:
            print(c(f"      {furl(jpath(a.brain, x['doc']))}", "dim"))
    print(c(f"Skill {skill_version()}: {furl(os.path.join(SKILL_DIR, 'SKILL.md'))}", "dim"))
    print("Line: " + j["line"])


# ---------------------------------------------------------------- changed / close

def changed_files(brain, since):
    try:
        t0 = dt.datetime.strptime(since, "%Y-%m-%d %H:%M").timestamp()
    except ValueError:
        die("--since expects 'YYYY-MM-DD HH:MM'")
    out = []
    for root, dirs, files in os.walk(brain):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            p = os.path.join(root, f)
            if not f.startswith(".") and os.path.getmtime(p) >= t0:
                out.append(p)
    return sorted(out)


def cmd_changed(a):
    files = changed_files(a.brain, a.since)
    for p in files:
        print(f"- {rel(a.brain, p)} — {furl(p)}")
    if not files:
        print("no brain file changed since " + a.since)


def cmd_close(a):
    if a.jsonl:
        a.note, a.all = "", False
        cmd_tokens_import(a)
    elif a.input or a.output:
        a.note = ""
        cmd_tokens_add(a)
    else:
        print(c("tokens not logged for this session: give --jsonl or the figures, or report the session as unlogged", "amber"))
    path = jpath(a.brain, "06_log", f"PROGRESS-{a.ba}.md")
    fresh = not os.path.exists(path) or os.path.getsize(path) == 0
    entry = [f"\n## {now()} — {a.mode} {a.step}".rstrip(), f"- Done: {a.done or '—'}", f"- Decisions: {a.decisions or '—'}",
             f"- Blockers: {a.blockers or '—'}", f"- Next: {a.next or '—'}"]
    with open(path, "a", encoding="utf-8") as fh:
        if fresh:
            fh.write(f"# Progress — {a.ba}\n")
        fh.write("\n".join(entry) + "\n")
    activity(a.brain, a.ba, a.step, f"session closed ({a.mode})" + (f": {a.done}" if a.done else ""), rel(a.brain, path))
    a.odoo = False
    cmd_dashboard(a)
    if a.since:
        print("Brain files changed since " + a.since + ":")
        cmd_changed(a)
    j = journey(a.brain)
    print("Position: " + j["line"])
    for x in [x for x in j["actions"] if x["kind"] != "alt"][:4]:
        print(f"Next action — {x['who']}: {x['what']}" + (f" · {furl(jpath(a.brain, x['doc']))}" if x["doc"] else ""))


# ---------------------------------------------------------------- dashboard

def e(s):
    return html.escape(str(s))


CSS = """
body{font:15px/1.5 system-ui,sans-serif;margin:24px auto;max-width:1040px;padding:0 16px;color:#1f1f1f;background:#fafafa}
h1{font-size:20px;font-weight:600;margin:0} h2{font-size:15px;font-weight:600;margin:28px 0 8px} a{color:#185FA5;text-decoration:none} a:hover{text-decoration:underline}
.m{color:#666;font-size:13px;margin:4px 0 12px} .s{color:#666;font-size:12px} .n{white-space:nowrap} code{font-size:12px;background:#f1f1f1;padding:1px 4px;border-radius:4px}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.c{background:#fff;border:1px solid #e5e5e5;border-radius:10px;padding:12px} .c div{color:#666;font-size:13px} .c b{font-size:21px;font-weight:600} .c span{display:block;font-size:12px;color:#666}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e5e5e5;border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #eee;vertical-align:middle;font-size:14px} th{font-size:12px;color:#666;font-weight:600}
th.d,td.d{text-align:center;padding:8px 2px;width:58px}
.dot{display:inline-block;width:15px;height:15px;border-radius:50%;background:#e2e2e2;vertical-align:middle}
.dot.ok{background:#639922}.dot.cur{background:#fff;border:3px solid #378ADD;box-sizing:border-box}.dot.blk{background:#E24B4A}.dot.na{width:12px;height:2px;border-radius:0;background:#bdbdbd}
.p{padding:1px 8px;border-radius:8px;font-size:12px;white-space:nowrap} .red{background:#FCEBEB;color:#791F1F}.amber{background:#FAEEDA;color:#633806}.green{background:#EAF3DE;color:#27500A}.gray{background:#EFEFEF;color:#444}.blue{background:#E6F1FB;color:#0C447C}
.track{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:6px} .ph{border-top:4px solid #d1d1d1;padding:6px 2px} .ph b{display:block;font-size:13px;font-weight:600} .ph span{font-size:12px;color:#666}
.ph.ok{border-color:#639922}.ph.cur{border-color:#378ADD}.ph.cur b{color:#185FA5}.ph.todo b{color:#878787}
.f{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 12px} .f button{font:inherit;font-size:13px;padding:3px 12px;border-radius:8px;border:1px solid #d1d1d1;background:#fff;cursor:pointer} .f button.on{background:#E6F1FB;border-color:#378ADD;color:#0C447C}
.act{background:#fff;border:1px solid #e5e5e5;border-radius:10px;padding:9px 12px;margin-bottom:6px} .act.next{border-left:4px solid #378ADD}.act.request{border-left:4px solid #EF9F27}
.mo{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px} .mo div{border-radius:10px;padding:9px 12px;font-size:14px} .mo span{display:block;font-size:12px}
.w{background:#FAEEDA;color:#633806;border-radius:10px;padding:10px 12px;margin:16px 0;font-size:14px}
.lg{font-size:12px;color:#666;margin-top:6px} .lg .dot{width:10px;height:10px;margin:0 3px 0 10px}.lg .dot.na{width:10px;height:2px}
"""

JS = """
function pick(u){document.querySelectorAll('[data-u]').forEach(function(x){x.style.display=(u==='*'||x.dataset.u===u)?'':'none'});
document.querySelectorAll('.f button').forEach(function(b){b.classList.toggle('on',b.dataset.k===u)});}
"""


def cmd_dashboard(a):
    brain = a.brain
    j = journey(brain)
    ts = token_summary(brain)
    recs, rt = j["records"], ts["rates"]
    if getattr(a, "odoo", False):
        return dashboard_odoo(brain, j, ts, recs, rt)
    people = sorted(({r.get("owner", "") for r in recs} | {x["who"] for x in j["actions"]} | set(j["conf"].get("bas", []))
                     | {j["conf"].get("reviewer", "")}) - {"", "?"})
    done = [r for r in recs if r["status"] in DONE]
    mom = j["moments"]
    not_ready = [r["step"] for r in done if not r.get("project_ready")]
    risk_cls = {"green": "green", "amber": "amber", "red": "red", "": "gray"}

    def doc(path, label):
        return f"<a href='{e(quote(path))}'>{e(label)}</a>" if path else ""

    ph = "".join(f"<div class='ph {'ok' if ok else ('cur' if name == j['current'] else 'todo')}'><b>{e(name)}</b><span>{e(detail)}</span></div>"
                 for name, ok, detail in j["phases"])
    acts = ""
    for x in j["actions"]:
        bits = [doc(x["doc"], os.path.basename(x["doc"])) if x["doc"] else "",
                f"<span class='s'>{e(x['since'])}</span>" if x["since"] else "",
                f"<span class='s'>new conversation: <code>{e(starter(brain, x))}</code></span>" if starter(brain, x) else ""]
        tag = {"request": "amber", "next": "blue", "alt": "gray"}[x["kind"]]
        acts += (f"<div class='act {x['kind']}' data-u='{e(x['who'])}'><span class='p {tag}'>{e(x['who'])}</span> {e(x['what'])}"
                 f"<div class='s'>{' · '.join(b for b in bits if b)}</div></div>")
    rows = ""
    for r in recs:
        s = substeps(brain, r)
        first = next((k for k in SUBSTEPS if s[k] in ("todo", "blk")), None)
        cells = ""
        for k in SUBSTEPS:
            cls = "cur" if k == first and s[k] == "todo" else {"ok": "ok", "todo": "", "na": "na", "blk": "blk"}[s[k]]
            cells += f"<td class='d' title='{e(k)}: {e(s[k])}'><span class='dot {cls}'></span></td>"
        tok = ts["by_step"].get(r["step"], {})
        over = r.get("code_lines", 0) > r.get("budget_lines", 0)
        card = f"06_log/reviews/{r['step']}.md"
        links = " · ".join(x for x in [doc(rel(brain, brief_of(brain, r["step"])), "brief"), doc(f"06_log/records/{r['step']}.json", "record"),
                                       doc(card, "review card") if os.path.exists(jpath(brain, card)) else ""] if x)
        risk = r.get("risk", "")
        ready = "" if r["status"] not in DONE or r.get("project_ready") else " <span class='p amber'>not project-ready</span>"
        rows += (f"<tr data-u='{e(r.get('owner', ''))}'><td><b>{e(r['step'])}</b> {e(r['title'])}<div class='s'>{links}</div></td>"
                 f"<td><span class='p blue'>{e(r.get('owner', ''))}</span></td>{cells}"
                 f"<td class='n' style='{'color:#A32D2D;font-weight:600' if over else ''}'>{r.get('code_lines', 0)} / {r.get('budget_lines', 0)}</td>"
                 f"<td class='n'>{money(rt, tok.get('usd', 0)) if tok else '—'}<div class='s'>{fmt_tok(tok.get('total', 0)) if tok else ''}</div></td>"
                 f"<td><span class='p {risk_cls[risk]}'>{e(risk or 'n/a')}</span>{ready}<div class='s'>{e('; '.join(r.get('risk_flags', [])))}</div></td></tr>")
    mcol = {"rehearsed": "green", "playable": "green", "building": "blue", "planned": "gray", "broken": "red"}
    mo = "".join(f"<div class='{mcol[m['state']]}'><b>{e(m['id'])}</b> {e(m['screen'])}<span>{e(m['state'])} · {e(', '.join(m['steps']) or 'no step')}"
                 f"{' · ' + e(m['note']) if m['note'] else ''}</span></div>" for m in mom)
    act_rows = read_csv(jpath(brain, "06_log", "activity.csv"), ACT_COLS)[-80:]
    log = "".join(f"<tr data-u='{e(r['who'])}'><td class='n s'>{e(r['date'])}</td><td><span class='p blue'>{e(r['who'])}</span></td><td class='n'>{e(r['step'])}</td>"
                  f"<td>{e(r['action'])}</td><td>{doc(r['doc'], os.path.basename(r['doc'])) if r['doc'] else ''}</td></tr>" for r in reversed(act_rows))
    cfg_rows = read_csv(jpath(brain, "03_plan", "CONFIG.csv"), CFG_COLS)
    cf = "".join(f"<tr><td class='n'>{e(r['id'])}</td><td>{e(r['what'])}<div class='s'>{e(r['where'])}</div></td><td>{e(r['step'])}</td><td>{e(r['mode'])}</td>"
                 f"<td><span class='p {'green' if r['status'] == 'done' else 'amber'}'>{e(r['status'])}</span></td><td>{e(r['db'])}</td></tr>" for r in cfg_rows)
    sp = ts["split"]
    forecast = money(rt, ts["forecast_usd"]) if ts["forecast_usd"] is not None else "—"
    cards = [("Steps validated", f"{len(done)} / {len(recs)}", ""),
             ("Scenario moments playable", f"{len([m for m in mom if m['state'] in ('playable', 'rehearsed')])} / {len(mom)}", ""),
             ("Code lines / budget", f"{sum(r.get('code_lines', 0) for r in recs)} / {sum(r.get('budget_lines', 0) for r in recs)}", ""),
             ("Cost so far", money(rt, ts["usd"]), f"{fmt_tok(ts['total'])} tokens"),
             ("Forecast at completion", forecast, "arithmetic, not a commitment"),
             ("Controls bypassed", str(sum(len(r.get("bypass", [])) for r in recs)), "")]
    by_ba = " · ".join(f"{k} {money(rt, v['usd'])}" for k, v in sorted(ts["by_ba"].items()))
    by_mode = " · ".join(f"{k} {money(rt, v['usd'])}" for k, v in sorted(ts["by_mode"].items(), key=lambda kv: -kv[1]["usd"]))
    fx_note = "" if rt.get("usd_to_eur") else " Amounts in USD: no exchange rate set."
    buttons = "".join(f"<button data-k='{e(p)}' onclick=\"pick('{e(p)}')\">{e(p)}</button>" for p in people)
    warn = (f"<div class='w'>Validated but not project-ready: {e(', '.join(not_ready))}. These steps need the full controls before the project reuses them.</div>"
            if not_ready else "")
    settings = f"<h2>Settings</h2><table><tr><th>ID</th><th>Setting</th><th>Step</th><th>Applied by</th><th>Status</th><th>Databases</th></tr>{cf}</table>" if cf else ""
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(j['title'])} — strong promise prototype</title><style>{CSS}</style></head><body>
<h1>{e(j['title'])} — strong promise prototype</h1>
<div class="m">Profile {e(j['profile'])} · generated {now()} by skill {e(skill_version())} · {doc('INDEX.md', 'index')} · {doc('03_plan/PLAN.md', 'plan')} · {doc('04_demo/SCENARIO.md', 'scenario')} · {doc('00_context/DECISIONS.md', 'decisions')} · do not edit by hand</div>
<div class="f"><button class="on" data-k="*" onclick="pick('*')">Everyone</button>{buttons}</div>
<h2>Who does what next</h2>{acts or '<div class="act">Nothing left: the prototype is closed.</div>'}
<h2>Where we are</h2><div class="track">{ph}</div>
<h2>Steps</h2><table><tr><th>Step</th><th>Owner</th>{''.join(f"<th class='d'>{e(k)}</th>" for k in SUBSTEPS)}<th>Lines / budget</th><th>Cost</th><th>Risk</th></tr>{rows}</table>
<div class="lg"><span class="dot ok"></span>done<span class="dot cur"></span>current<span class="dot"></span>to come<span class="dot blk"></span>blocked<span class="dot na"></span>not required</div>
{warn}
<h2>Demo scenario</h2><div class="mo">{mo or '<div class="gray">No scenario moment written yet.</div>'}</div>
<h2>Figures</h2><div class="g">{''.join(f'<div class="c"><div>{e(k)}</div><b>{e(v)}</b><span>{e(n)}</span></div>' for k, v, n in cards)}</div>
<div class="m" style="margin-top:10px">Tokens: output {fmt_tok(sp['output'])} · input {fmt_tok(sp['input'])} · cache write {fmt_tok(sp['cache_write'])} · cache read {fmt_tok(sp['cache_read'])} (context re-read at each call, billed at a fraction of the input price). By person: {e(by_ba or '—')}. By mode: {e(by_mode or '—')}.{fx_note}</div>
{settings}
<h2>Activity</h2><table><tr><th>When</th><th>Who</th><th>Step</th><th>What</th><th>Document</th></tr>{log or '<tr><td colspan="5">No activity logged yet.</td></tr>'}</table>
<script>{JS}</script></body></html>"""
    path = jpath(brain, "DASHBOARD.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"dashboard written: {furl(path)}")


def dashboard_odoo(brain, j, ts, recs, rt):
    """A fragment with inline styles only (no <style>, no script, no local links) for an Odoo task description."""
    td = "padding:6px 8px;border:1px solid #ddd;font-size:13px"
    sym = {"ok": "✓", "todo": "·", "na": "—", "blk": "✗"}
    col = {"green": "#27500A", "amber": "#854F0B", "red": "#A32D2D", "": "#444"}
    track = " → ".join(f"<b style='color:#27500A'>{e(n)} ✓</b>" if ok else (f"<b style='color:#185FA5'>{e(n)} ▶</b>" if n == j["current"] else f"<span style='color:#888'>{e(n)}</span>")
                       for n, ok, _ in j["phases"])
    out = [f"<p><b>{e(j['title'])} — strong promise prototype</b> · profile {e(j['profile'])} · updated {now()} · skill {e(skill_version())}</p>",
           f"<p>{track}</p>", "<p><b>Who does what next</b></p><ul>"]
    out += [f"<li><b>{e(x['who'])}</b>: {e(x['what'])}" + (f" <span style='color:#888'>({e(x['since'])})</span>" if x["since"] else "") + "</li>" for x in j["actions"]] or ["<li>Nothing left.</li>"]
    out += ["</ul>", "<table style='border-collapse:collapse'><tr>" + "".join(f"<th style='{td};background:#f5f5f5'>{e(h)}</th>" for h in ["Step", "Owner"] + SUBSTEPS + ["Lines", "Cost", "Risk"]) + "</tr>"]
    for r in recs:
        s = substeps(brain, r)
        tok = ts["by_step"].get(r["step"], {})
        out.append(f"<tr><td style='{td}'><b>{e(r['step'])}</b> {e(r['title'])}</td><td style='{td}'>{e(r.get('owner', ''))}</td>"
                   + "".join(f"<td style='{td};text-align:center'>{sym[s[k]]}</td>" for k in SUBSTEPS)
                   + f"<td style='{td}'>{r.get('code_lines', 0)} / {r.get('budget_lines', 0)}</td><td style='{td}'>{money(rt, tok.get('usd', 0)) if tok else '—'}</td>"
                   + f"<td style='{td};color:{col[r.get('risk', '')]}'>{e(r.get('risk') or 'n/a')}</td></tr>")
    out.append("</table>")
    if j["moments"]:
        out.append("<p><b>Demo scenario</b>: " + " · ".join(f"{e(m['id'])} {e(m['screen'])} ({e(m['state'])})" for m in j["moments"]) + "</p>")
    out.append(f"<p><b>Cost so far</b>: {money(rt, ts['usd'])} ({fmt_tok(ts['total'])} tokens)"
               + (f" · forecast at completion {money(rt, ts['forecast_usd'])} (arithmetic, not a commitment)" if ts["forecast_usd"] is not None else "") + "</p>")
    path = jpath(brain, "DASHBOARD-odoo.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"Odoo fragment written: {furl(path)} — paste it in the task description through the editor's code view, or attach DASHBOARD.html to the task")


# ---------------------------------------------------------------- handover / metrics

def cmd_handover(a):
    recs = all_records(a.brain)
    needs = needs_table(a.brain)
    proved = {n for r in recs if r["status"] in DONE for n in r.get("needs", [])}
    ts = token_summary(a.brain)
    rt = ts["rates"]
    out = ["# Handover — from prototype to project", "",
           f"Generated {now()} from the step records. Sections marked TO WRITE are completed by the agent in mode `handover`, then reviewed by the BA.", "",
           "## 1. What the prototype proved", "", "| Need | In prototype | How | Step | State |", "| --- | --- | --- | --- | --- |"]
    for n in needs:
        state = "proved" if n["id"] in proved else ("not built" if n["in"] else "out of prototype — for the project")
        out.append(f"| {n['id']} {n['need']} | {'yes' if n['in'] else 'no'} | {n['how']} | {n['step']} | {state} |")
    out += ["", "## 2. Scenario shown to the customer", "", "| Moment | Screen | Steps | State |", "| --- | --- | --- | --- |"]
    out += [f"| {m['id']} | {m['screen']} | {', '.join(m['steps'])} | {m['state']} |" for m in moments(a.brain)] or ["| — | none written | — | — |"]
    out += ["", "## 3. Code: what the project can build on", "", "| Step | Owner | Module | Lines | Risk | Reviewed | Project-ready | Commit |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in recs:
        rv = r["review"]
        reviewed = (f"{rv.get('by')} {rv.get('date')}" if rv.get("done") else "no") if rv.get("required_by") == "tech" else "not required"
        out.append(f"| {r['step']} {r['title']} | {r.get('owner')} | `{r.get('module')}` | {r.get('code_lines', 0)} | {r.get('risk') or '—'} | {reviewed} | "
                   f"{'yes' if r.get('project_ready') else 'no'} | `{r.get('commit') or '—'}` |")
    out += ["", "The demo module is dropped at project start. Steps that are not project-ready go through the full controls and a tech review before reuse.",
            "", "## 4. Settings", "", "| ID | Setting | Where | Applied by | Status | Databases |", "| --- | --- | --- | --- | --- | --- |"]
    out += [f"| {r['id']} | {r['what']} | {r['where']} | {r['mode']} | {r['status']} | {r['db']} |"
            for r in read_csv(jpath(a.brain, "03_plan", "CONFIG.csv"), CFG_COLS)] or ["| — | none listed | — | — | — | — |"]
    out += ["", "## 5. Shortcuts to redo", "", "| Step | Shortcut | What the project must do |", "| --- | --- | --- |"]
    out += [f"| {r['step']} | {s.get('what')} | {s.get('redo_in_project', '')} |" for r in recs for s in r.get("shortcuts", [])] or ["| — | none recorded | — |"]
    out += ["", "## 6. Controls bypassed", "", "| Step | Control | Reason | By |", "| --- | --- | --- | --- |"]
    out += [f"| {r['step']} | {b['check']} {CHECKS[b['check']]} | {b['reason']} | {b['by']} {b['date']} |" for r in recs for b in r.get("bypass", [])] or ["| — | none | — | — |"]
    open_req = [r for r in requests(a.brain) if r["status"] == "open"]
    out += ["", "## 7. Requests still open", ""]
    out += [f"- {r['id']} to {r['to']}: {r['subject']} (since {r['created']})" for r in open_req] or ["- none"]
    out += ["", "## 8. Tests reusable for UAT", "", "See `05_tests/TESTS.md`: automated cases are in each module's `tests/`; the scenario of `04_demo/SCENARIO.md` is the first UAT script.",
            "", "## 9. Cost of the prototype", "",
            f"{money(rt, ts['usd'])} for {fmt_tok(ts['total'])} tokens · average per validated step {money(rt, ts['avg_usd'])} · per code line kept {money(rt, ts['usd_per_line'])}.",
            "", "## 10. Decisions and open questions", "", "TO WRITE — from `00_context/DECISIONS.md` and the open questions of `INDEX.md`.",
            "", "## 11. Recommendations for the project", "", "TO WRITE — phasing, risks, what to challenge first.", ""]
    folder = jpath(a.brain, "07_handover")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "HANDOVER.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print(f"handover skeleton written: {furl(path)}")


def cmd_metrics(a):
    recs = all_records(a.brain)
    ts = token_summary(a.brain)
    ev = read_csv(jpath(a.brain, "06_log", "events.csv"), EVENT_COLS)
    done = [r for r in recs if r["status"] in DONE]
    count = {}
    for r in ev:
        count[r["type"]] = count.get(r["type"], 0) + 1
    row = {"date": now(), "skill": skill_version(), "profile": profile_of(a.brain), "steps": len(recs), "validated": len(done),
           "code_lines": sum(r.get("code_lines", 0) for r in done), "tokens": ts["total"], "output_tokens": ts["split"]["output"],
           "cost_usd": round(ts["usd"], 2), "cost_usd_per_step": round(ts["avg_usd"], 2),
           "over_budget_steps": len([r for r in recs if r.get("code_lines", 0) > r.get("budget_lines", 0)]),
           "bypasses": sum(len(r.get("bypass", [])) for r in recs), "red_steps": len([r for r in recs if r.get("risk") == "red"]),
           "challenges_run": len([r for r in recs if r.get("challenger", {}).get("run")]),
           "redirects": count.get("redirect", 0), "stops": count.get("stop", 0), "reworks": count.get("rework", 0),
           "review_findings": count.get("finding", 0), "lines_removed_by_simplifier": sum(r.get("simplifier", {}).get("lines_removed", 0) for r in recs),
           "requests": len(requests(a.brain))}
    for k, v in row.items():
        print(f"{k}: {v}")
    path = jpath(a.brain, "06_log", "metrics.csv")
    append_csv(path, list(row), row)
    print(f"appended to {path} — copy this line (no customer name) to the skill's feedback when the prototype closes")


# ---------------------------------------------------------------- cli

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def P(parent, name, fn, *args):
        p = parent.add_parser(name)
        p.add_argument("brain")
        for flags, kw in args:
            p.add_argument(*flags, **kw)
        p.set_defaults(fn=fn)
        return p

    def o(*flags, **kw):
        return (flags, kw)

    P(sub, "setup", cmd_setup, o("--client", default=""), o("--profile", choices=["project", "demo"]), o("--prefix", default=""),
      o("--odoo", default=""), o("--bas", default=""), o("--lead", default=""), o("--reviewer", default=""), o("--repo", default=""))
    P(sub, "where", cmd_where, o("--line", action="store_true"), o("--next", action="store_true"), o("--user", default=""))

    rec = sub.add_parser("record").add_subparsers(dest="sub", required=True)
    P(rec, "new", cmd_record_new, o("step"), o("--title", required=True), o("--owner", required=True), o("--module", required=True),
      o("--kind", choices=["model", "logic", "views", "data", "config"], default="logic"), o("--challenge", choices=["auto", "required", "skip"], default="auto"),
      o("--needs", default=""), o("--tests", default=""), o("--moments", default=""), o("--budget", type=int, default=200), o("--force", action="store_true"))
    P(rec, "set", cmd_record_set, o("step"), o("pairs", nargs="+"), o("--by", default=""))
    P(sub, "subtask", cmd_subtask, o("step", nargs="?", default=""))
    P(sub, "plan-card", cmd_plan_card, o("--by", default=""))
    P(sub, "plan-validated", cmd_plan_validated, o("--by", required=True), o("--verdict", choices=["validated", "changes", "rework"], default="validated"),
      o("--note", default=""), o("--analysis", choices=["done", "skipped"]))
    P(sub, "check", cmd_check, o("step"), o("--repo"), o("--base"), o("--head"), o("--profile", choices=["project", "demo"]),
      o("--apply", action="store_true"), o("--skip", action="append"), o("--reason", default=""), o("--by", default=""))
    P(sub, "card", cmd_card, o("step"))
    P(sub, "review", cmd_review, o("step"), o("--by", required=True), o("--verdict", choices=["ok", "changes"], default="ok"), o("--finding", action="append"))

    rq = sub.add_parser("request").add_subparsers(dest="sub", required=True)
    P(rq, "new", cmd_request_new, o("--to", required=True), o("--from", dest="frm", required=True),
      o("--type", choices=["review", "question", "validation", "decision"], default="question"), o("--step", default=""), o("--subject", required=True), o("--doc", default=""))
    P(rq, "close", cmd_request_close, o("id"), o("--by", required=True), o("--answer", required=True))
    P(rq, "list", cmd_request_list, o("--to", default=""), o("--all", action="store_true"))

    cf = sub.add_parser("config").add_subparsers(dest="sub", required=True)
    P(cf, "add", cmd_config_add, o("--what", required=True), o("--where", required=True), o("--mode", choices=["module", "manual"], required=True),
      o("--step", default=""), o("--need", default=""), o("--by", default=""))
    P(cf, "done", cmd_config_done, o("id"), o("--db", default=""), o("--by", default=""))
    P(cf, "list", cmd_config_list)
    P(sub, "moment", cmd_moment, o("moment"), o("--result", choices=["played", "broken"], required=True), o("--by", required=True), o("--note", default=""))

    tk = sub.add_parser("tokens").add_subparsers(dest="sub", required=True)
    common = [o("step"), o("--mode", required=True), o("--ba", default=""), o("--note", default=""), o("--model", default="")]
    P(tk, "add", cmd_tokens_add, *common, o("--input", type=int, required=True), o("--output", type=int, required=True),
      o("--cache-read", type=int, default=0), o("--cache-write", type=int, default=0))
    P(tk, "import", cmd_tokens_import, *common, o("--jsonl", required=True), o("--all", action="store_true"))
    P(tk, "report", cmd_tokens_report)
    ev = sub.add_parser("event").add_subparsers(dest="sub", required=True)
    P(ev, "add", cmd_event_add, o("--type", required=True, choices=["redirect", "stop", "rework", "bypass", "finding"]),
      o("--step", default=""), o("--detail", required=True), o("--ba", default=""))
    P(sub, "changed", cmd_changed, o("--since", required=True))
    P(sub, "close", cmd_close, o("--ba", required=True), o("--mode", required=True), o("--step", default="S-"), o("--since", default=""),
      o("--jsonl", default=""), o("--input", type=int, default=0), o("--output", type=int, default=0), o("--cache-read", type=int, default=0),
      o("--cache-write", type=int, default=0), o("--model", default=""), o("--done", default=""), o("--decisions", default=""),
      o("--blockers", default=""), o("--next", default=""))
    P(sub, "dashboard", cmd_dashboard, o("--odoo", action="store_true"))
    P(sub, "handover", cmd_handover)
    P(sub, "metrics", cmd_metrics)

    args = ap.parse_args()
    if args.cmd != "setup" and not os.path.isdir(args.brain):
        die(f"brain folder not found: {args.brain}")
    args.fn(args)


if __name__ == "__main__":
    main()
