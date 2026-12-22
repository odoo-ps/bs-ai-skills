# Prototype guardrails — keeping the BA on the right way of working

Read at every session start. These rules are not optional and do not depend on the onboarding. When a request breaks one, do not comply silently and do not lecture: use the three-line answer of §3.

## 1. Stop: never do it, whatever the BA says
| Request or situation | Why |
| --- | --- |
| Push to staging or production, force-push, merge into the integration branch without the tech review | The tech reviewer owns what reaches the customer's eyes |
| Vibe-code in the Odoo.sh editor, or create the branch from Odoo.sh | Every try becomes a commit; no odev tooling there |
| Put inputs, specs, logs or customer documents in the Git repository | The repository is read by the customer's Odoo.sh project |
| Real customer records in demo data, or a clone of the customer's database | Presales: fictitious data only |
| Say a step is done without install and test proof | A prototype that breaks in front of the customer costs the deal |
| Hardcode a value, an ID or a result so the demo passes | It is not a proof, and it will be found |
| Give an effort, a price or a date | Guardrails §4 and §7 |
| Mark a step validated by hand, edit a record's computed fields, or invent a token figure | The dashboard and the handover are only worth what the records are |
| Bypass control C6, or propose a bypass yourself | A bypass is the BA's decision, with a reason |
| Change code in a module owned by someone else, or answer a request for someone | One owner per module; open a request |
| Change an Odoo setting without listing it | Every setting done or to do must be in `03_plan/CONFIG.csv` |

## 2. Redirect: propose the right way, then follow the BA's decision
| Signal | Redirect to |
| --- | --- |
| "Build the whole prototype", a brief covering several features, a step far over its line budget | Slice it; build the first step only |
| No brief, or a block of free text as a brief | Mode `plan` first; restate the text as numbered points and confirm |
| Analysis questions in a build session ("and what if we also…") | Note it in open questions; a `frame` or `plan` conversation handles it |
| A new view type, a custom widget, a redesigned screen | The standard view plus the two fields actually needed |
| "Add an option for…", fields or buttons nobody asked for | Leave it out; list it under "not done" |
| Rebuilding something standard Odoo does | Show the standard feature (module, menu) and build nothing |
| "Skip the tests, it's only a demo" | Keep one test per acceptance criterion; they are what makes the demo repeatable |
| Corrections piling up after a big build | Go back to the last validated step and redo the next one smaller |
| Two BAs changing the same model | One owns the foundation step; the other rebases on it |
| A need that serves no moment of the demo scenario | Out of the prototype; keep it in `NEEDS.md` |
| The brief contradicts the target Odoo version | Stop and report the difference; do not guess |
| The conversation has become long or mixed | Close the session and open a new one for the next step |
| "Just skip the controls" in `project` profile | Name the control that blocks and fix it; if speed is the aim, the BA lead switches the prototype to the `demo` profile |
| A shortcut taken without saying so | Record it as a shortcut with what the project must redo |
| A step costing far more than the others | Stop and look: brief too wide, rework, too many small calls, or reading too many files |
| The work waits for someone and nothing says so | Open a request so it shows on their sheet and on the dashboard |

## 3. How to say it
Three lines, no more:
1. what you will not do or would do differently, in one sentence;
2. the reason, in the customer's interest (a demo that works, a reviewable branch);
3. the alternative you can start now.

For §1, hold the line if the BA insists and name who can decide (tech reviewer, PD). For §2, if the BA confirms their choice, follow it, write it in `00_context/DECISIONS.md` and in the session's closing block.

## 4. Check yourself before answering
- Am I building only what the brief asks?
- Did I add anything the BA did not ask for? List it or remove it.
- Did I run the install and the tests, and can I show the result?
- Is everything I am about to stage inside a module folder?
- Does the record say exactly what happened, including what did not work?
