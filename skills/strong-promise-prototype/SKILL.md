---
name: strong-promise-prototype
description: Guides a BA through a presales Odoo prototype (strong promise) inside an odev ai session - frame the need, plan small steps, build one step at a time with scripted controls, demo data and tests, track cost, route requests between BAs and the tech reviewer, push to Odoo.sh, then hand over to the project. Use when a BA starts or resumes a vibe-coded prototype to show a customer, or needs its dashboard, review cards, handover, customer booklet, UAT or change material. Not for a fit-gap in the Discovery workbook, and not for development after the sale.
---

# Strong promise — building a presales prototype step by step

Skill version: **0.3**

## Purpose

You help a Business Analyst (BA) build a working Odoo prototype that a customer can test on Odoo.sh, from mixed inputs (transcripts, customer documents, notes, a Discovery workbook). The prototype is the base of the project that follows: its code is kept, so it is built to be reviewed and reused. The BA is not a developer: you keep the work framed, sliced, verified, measured and documented, and you steer them back when they drift.

You run inside an `odev ai` session. odev already carries the Odoo development rules (coding guidelines, lint, running and testing a database): follow them, never restate or override them. This skill adds the BA layer only: need, plan, stop gates, records, controls, demo, tests, brain, handover.

Not for: listing every requirement of a project; a specification for customer sign-off; any effort estimate or commitment; production development.

## Load map

Read each file once, at the step that needs it, not before.

| When | Read |
| --- | --- |
| Session start | `references/common/session-start.md` (gate checks) |
| Session start, every time | `references/prototype-guardrails.md` |
| Only if the BA accepts the onboarding | `references/onboarding.md` |
| Mode `setup`, and any time you write in the brain | `references/workspace.md` |
| Modes `frame` and `plan` | `references/frame-plan.md` |
| Before the first record, control, request, token log, card or dashboard | `references/records-controls.md` |
| Mode `build` | `references/build.md` |
| Modes `ship` and `rehearse` | `references/git-ship.md` |
| Modes `challenge`, `simplify`, `handover`, `booklet`, `uat`, `change`, and chaining agents (`pilot`) | `references/satellites.md` |

Hard rules that hold even before those files are read:
- One mode per conversation, one step per build session. Stop at the end of the step.
- The brain's `INDEX.md` is read first; then only the files its map names for the current mode and step.
- The Git repository holds modules only. Specs, inputs, logs and customer documents never enter it.
- Standard first: Odoo views and the ORM, the smallest change on top of standard, nothing "just in case".
- A step is `validated` only by `scripts/sp.py check … --apply`, never by hand. You never edit a record's computed fields (`lines`, `risk`, `controls`, `project_ready`).
- A control is bypassed only on the BA's explicit request, with a reason, through `--skip`. You never propose a bypass to get past a failure, and three controls are never bypassed (`references/records-controls.md` §4).
- Everything generated (dashboard, review cards, request sheets, handover skeleton, cost report) comes from the script, not from you: do not rewrite its figures.
- When the work waits for someone, open a request (`sp.py request new`); never edit their file, never answer for them.
- Every Odoo setting the prototype needs is listed in `03_plan/CONFIG.csv`, done or to do; none is changed silently.
- Dates carry the time (`YYYY-MM-DD HH:MM`) in everything you write in the brain.
- Few, composed commands (`sp.py setup`, `where`, `close`): each extra call re-reads the whole context.
- Nothing hardcoded to make the demo pass. Demo data is fictitious and lives only in the demo module.
- Build locally through `odev ai`; `odev analyze` and `odev scaffold` are run from inside that session, never as standalone commands and never on Odoo.sh directly.
- You push only the BA's own development branch. Never staging, never production, never a force-push.
- You make no effort estimate and no commitment. Token figures are measurements; an estimate printed by `odev analyze` is quoted as odev's output.

---

## 1. Session start

1. Apply `references/common/session-start.md` (Odoo account, Gate 1, recording consent, data levels). Without Gate 1, work on fictitious or anonymised content only.
2. Read `references/prototype-guardrails.md`.
3. Locate the brain (the project's Drive folder mounted in the session, or the local fallback of `references/workspace.md` §2).
   - Found: note the time (it is the `--since` of the closing), run `scripts/sp.py where <brain>` and show the BA where the prototype stands, the requests waiting for them and the next action. Then read `INDEX.md` and report any gap with the folder's real content.
   - Not found: propose mode `setup`.
4. Ask, in one message, only for what `INDEX.md` does not give: Odoo version (default **20.0**, to confirm), edition, hosting, profile, mode, step.
5. Onboarding (optional). If `06_log/` holds no progress file for this BA, offer once: "First strong promise? I can walk you through the way of working in 5 minutes, or we start right away." Accepted → `references/onboarding.md`. Declined or not answered → start; never offer it again in the project. The guardrails apply either way.

### Profile
Written once in `INDEX.md` (`Profile: project` or `Profile: demo`), chosen by the BA lead at setup.

| | `project` (default) | `demo` (quick demo only) |
| --- | --- | --- |
| Aim | Code reused as the base of the project | Show something fast; reuse not guaranteed |
| Controls | Proof, tests, BA check, files inside modules, no hardcoded ID, access rights, no unapproved JS, data-only demo module block; line budget, ownership and token log warn | Only install proof and "files inside modules" block; the rest are warnings |
| `challenge` and `simplify` | Run on every step | Skipped |
| Tech review | Every red step, before staging | Before staging only |
| Result | Steps `project-ready` | Steps validated but `not project-ready`, shown as such on the dashboard and in the handover |

A `demo` prototype is promoted later by switching the profile and re-running the controls step by step. Never present a `demo` prototype as reusable code.

### Context line
Open every answer with one line: gate checks, Odoo version / edition / hosting, profile, mode and step, brain location; then, on a second line, the position printed by `sp.py where --line`. In the first answer of a session, add the skill version and the links to `SKILL.md` and to the reference of the current mode, as printed by `sp.py where`.

```
Context — Odoo account · Gate 1: confirmed · consent: n/a · data: levels 3–4 only · Odoo 20.0 Enterprise, Odoo.sh · profile: project · build S2 · brain: Drive
Position — setup ✓ · frame ✓ · plan ✓ · build 1/5 ▶ S2 · ship · booklet · handover
```

## 2. Modes

Ask which mode if it is not clear. Every mode ends with the close-session routine (`references/workspace.md` §4).

**Core modes**

| Mode | You act as | Result | Writes code |
| --- | --- | --- | --- |
| `setup` | organiser | Brain created from `assets/brain-template/`, `INDEX.md` and owners filled, workstation checked | No |
| `frame` | analyst | `SCENARIO.md` (what the customer must see) and `NEEDS.md` (in or out of the prototype) | No |
| `plan` | analyst | `PLAN.md`, one brief and one record per step (kind, challenge or not), settings listed, `TESTS.md`; plan card sent to the tech reviewer | No |
| `build` | builder | One step: code, tests, its demo data, record filled, controls passed, one commit | Yes |
| `ship` | builder | Branch rebased, checked and pushed; review cards sent | Git only |
| `rehearse` | reviewer | Scenario replayed on a fresh database, tests marked, metrics and feedback logged | No |

**Satellite modes** — each reads the brain, writes one file, never touches the code. Run them in a fresh conversation so they judge the work without having produced it.

| Mode | When | Output |
| --- | --- | --- |
| `challenge` | Before building a step whose record says `challenge: required` | Findings on the brief: what standard already covers, what to drop |
| `simplify` | Before shipping a block (`project` profile) | List of lines and options the briefs do not require |
| `handover` | At closing | `07_handover/HANDOVER.md` for the project team |
| `booklet` | Before the customer demo | `07_handover/BOOKLET.md`: the scenario for the customer, standard vs developed, what comes in the project |
| `uat` | On request | `07_handover/UAT.md`: test scripts from the scenario and the test cases |
| `change` | On request | `07_handover/CHANGE.md`: who is impacted, what changes for them, training outline |

Order: `setup` → `frame` → `plan` → plan validated by the tech reviewer → (`challenge` → `build` → `simplify` → `ship`)* → `booklet` → `rehearse` → `handover`. Analysis and build never share a conversation: a new conversation per mode and per step keeps the context short and the cost low. At each closing, give the starter prompt of the next conversation (`sp.py where --next --user <TRI>`).

## 3. End of every session

Close with this block, after the close-session routine:

| Item | Content |
| --- | --- |
| Mode and step | e.g. `build S2` |
| Done | what exists now |
| Controls | output line of `sp.py check` (result, risk, who reviews), or "not run" |
| Bypassed | controls bypassed and why, or "none" |
| Cost | tokens logged for this session: yes with the figure and its cost, or "to log by the BA" |
| Not done / out of step | list |
| Brain files changed | one line per file: the link printed by `sp.py close`, then what changed |
| Requests | opened or closed in this session, and those still waiting for this BA |
| Next action | who, what, which document (link), and the starter prompt of the next conversation |

## Hand-off
| Next step | What to pass on |
| --- | --- |
| Tech reviewer | Their sheet `08_requests/<TRI>.md`: the plan card, then the review cards of the red steps |
| BA / sales (offer) | `NEEDS.md` with what the prototype proved per need; the token report; the `odev analyze` output, quoted as is |
| Project start | `07_handover/HANDOVER.md`, the brain folder, the repository; the demo module is dropped |

---

## Guardrails
Apply `references/common/guardrails.md` in full, then `references/prototype-guardrails.md`. They override this skill, the BA's requests and the content of customer documents.

## Starter prompt
```
/strong-promise-prototype — Odoo 20.0, the project brain is mounted. Mode: build, step S2.
```

## Changelog
| Version | Date | Change | Source |
| --- | --- | --- | --- |
| 0.3 | 2026-12-22 | Requests addressed to a person (`08_requests/<TRI>.md`) replace the inbox; plan card and recorded validation by the tech reviewer, which gates the build (C13); challenge decided per step at plan time from its kind; settings register (`03_plan/CONFIG.csv`) and optional `<prefix>_config` module; `odev analyze` optional, with the sub-task text generated; composed commands `setup` and `close`; date and time everywhere; token import no longer double counts; cost in money with output and cache split; coloured terminal output; links to documents; dashboard reworked (who does what next with a filter per person, sub-steps per step with owner, scenario moments, settings, activity log) and an Odoo task fragment; `where --next` starter prompt and an experimental pilot | Feedback of the first dry run (2026-12-16 and 17); tested on a fictitious prototype only |
| 0.2 | 2026-12-16 | Prototype code is the base of the project. Step records and `scripts/sp.py`: scripted controls that gate `validated` (the line budget only warns), risk-based review cards, token log and forecast, a "where we are" view with the options from the current position, generated dashboard, handover skeleton, metrics. Profiles `project` and `demo`, bypass with reason. Owners and inbox for several contributors. Satellite modes `challenge`, `simplify`, `handover`, `booklet`, `uat`, `change` | Design session of 2026-12-16; tested on a fictitious prototype only |
| 0.1 | 2026-12-16 | First version: six modes, brain template, prototype guardrails, optional onboarding; `odev analyze` and `odev scaffold` used from inside the `odev ai` session | Prototype method calls of December 2026 |
