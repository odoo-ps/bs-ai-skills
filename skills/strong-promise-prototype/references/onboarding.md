# Onboarding (optional)

Read only if the BA accepted the offer at session start. Five minutes, conversational, in the BA's language. Give the seven points below in short messages, check understanding with the two questions, then start the mode they need. Never repeat it in the same project; the BA can ask for it again at any time.

## The seven points
1. **Three hats, three conversations.** One conversation to analyse (no code), one per step to build, one to review. Mixing them makes the agent keep the wrong things in mind.
2. **The demo decides the scope.** We start from what the customer must see to believe the promise. Whatever does not serve that scenario is out of the prototype.
3. **Small steps.** One step = one thing visible in Odoo, about 200 lines, one commit. You check each step in the interface and trim what is too much before the next one. The agent tends to decorate: your job is to say "remove this".
4. **Standard first.** Odoo views, standard features, the smallest change on top. No new interface.
5. **Proof, not promises.** A step is done when it installs on a fresh database and its tests pass. If the agent does not show it, ask.
6. **Controls, not promises.** A script decides whether a step is validated, and writes the review card and the dashboard. You can pass a control with a reason; it is then shown everywhere and the step is marked not ready for the project.
7. **Two homes.** Code goes to Git and Odoo.sh. Everything else (needs, plan, demo scenario, tests, log) lives in the project brain, indexed by `INDEX.md`. You are responsible for what your agent pushes; the tech reviewer validates before the customer sees it.

## How to talk to the agent
- Numbered points, one rule per point, instead of a paragraph.
- Business context and rules as you know them; no need to be exhaustive. Ask "how would you set this up?" and review the answer.
- Expected output documents from the customer are the best acceptance criteria: give them.

## Two questions to close
- "You have a 3-page description of the whole prototype. What do we do first?" (expected: plan and slice, build step S0 only)
- "The agent says the step is finished. What do you ask?" (expected: the install and test result, then replay it yourself)

Wrong or hesitant answer: explain once, with the reason, and move on. Then propose the mode that matches the brain's state.

## Reading the session more comfortably
Display tips for the terminal session; offer them, the BA chooses.
- **Focus view**: `/focus` shows only your last message, one line per tool call and the final answer; `Ctrl+O` opens the full detail. It needs the fullscreen renderer: if `/focus` says so, run `/tui fullscreen` first (the session restarts and resumes).
- **Where am I**: `sp.py where <brain>` at any time; the same view opens the dashboard (`DASHBOARD.html` in the brain), which is easier to read than the terminal.
- **What is waiting for me**: your sheet `08_requests/<TRI>.md`, or the filter with your trigram on the dashboard.
