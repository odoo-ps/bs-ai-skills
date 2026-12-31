---
name: project-handover
description:
    "Use when a project or its files change hands: go-live, move to support, another consultant takes
    over, or files are about to be shared with the client. Writes the decision record the client can
    read (final decisions and why), an internal handover note, and the list of files that can be shared.
    Triggers: 'hand over the project', 'we go live', 'share the project with the client', 'prépare la
    passation', 'on passe au support', 'le projet est live', 'transfère le projet à un collègue',
    'résumé des décisions pour le client'. Not for logging a decision during the project (project-
    history)."
metadata:
    version: "4.0"
---

# Project handover

## Main objective

The project files hold everything, including what only the team should read. Before they are shared, add
one text file that anyone can read, the client included: the **final** decisions and the logical reason
behind each. Support, another consultant or a new employee of the client then understands why the system
works as it does, without digging through the history.

**Works with** `impl-guidelines` (house rules) · `project-history` (the source) ·
`knowledge-documentation` (the procedures it points to).

---

## Deliverables

1. **Decision record**: `decision-record.txt`, in the client's language. Client-safe by construction:
   structure and writing rules in [references/decision-record.md](references/decision-record.md).
2. **Handover note**: `internal-handover-note.txt`, in the team's language, only for support or another
   consultant.
3. **Sharing check**: the list of project files, each marked shareable or internal.

**Defaults, not obligations.** Layout and length are free, and each deliverable can be asked alone. What never changes: only final
decisions, nobody blamed, nothing internal in what the client reads. What the consultant asks for, or usually does, wins over them.

## Workflow

1. Ask `project-history` for its end-of-session sweep, so nothing decided is missing from the log.
2. Read `project-history.md`, current state and log, then the specs and documentation it points to.
3. Keep **only the last state** of each subject:
   * an entry another one `Supersedes` is dropped;
   * a `CR` or a `Question` without an entry that answers it is dropped from the record and listed in the
     handover note;
   * a decision reversed then restored appears once, as it stands.
4. Write the decision record. An entry marked `reason not recorded` → ask the consultant, never invent.
5. Write the handover note if needed, then the sharing check.

## Handover note (internal)

Open change requests and questions, known issues and workarounds, gaps with their status, configuration
modules imported and in which database, contacts and their roles, budget status, lessons for the next
phase. Facts only: no judgment about people.

## Sharing check

* **Always internal**: `project-history.md` (it keeps the reversed decisions and estimates), minutes, gap
  cards, handover note.
* Every other file: shareable as is, internal, or contains another party's data.
* For the **client**, propose only the shareable files plus the decision record. The consultant decides
  and shares; this skill never shares or moves anything.

## Changelog

- v4 — each deliverable can be asked alone; layout is a default; description with trigger phrases.
- v3 — renamed from `odoo-impl-project-handover`; built from the `project-history.md` log
  (`Supersedes` / `Answers`); writing rules moved to `references/`.
- v2 — built from the project's running record.
- v1 — created: client-safe decision record at the end of a project.
