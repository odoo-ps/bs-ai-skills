# Requests to the odev team — from the first strong-promise dry run (2026-12-16 / 17)

Four points the skill cannot solve on its side. Observed in `odev ai` sessions on one workstation; not checked against other setups.

| # | What happens today | What would help | Why |
| --- | --- | --- | --- |
| 1 | `odev analyze` needs a `task_id`; in headless mode it stops on the odoo.com login (`Cannot answer "Login for Remote database 'odoo.com':" in non-interactive mode`) | Accept a file or a folder instead of a task, e.g. `odev analyze --brief 03_plan/steps/S0-*.md`, with no odoo.com connection | In presales everything is in the project folder; copying each brief into an Odoo sub-task is manual work, and the agent cannot run the analysis alone |
| 2 | A setup session read about 35 k tokens of fixed context before the skill started; cache read was 93 % of 923 k tokens | Let the BA disable the MCP servers a session does not need, or load them on demand | Every call re-reads that context; it is most of the cost of short sessions |
| 3 | Terminal output is plain, without colour | Check the theme and colour settings of the Claude Code session `odev ai` starts, and whether `CLAUDE_CODE_NO_FLICKER=1` and the user's `settings.json` (`viewMode`) are passed through | Focus view and fullscreen rendering make sessions readable for BAs; they worked only after `/tui fullscreen` |
| 4 | The BA opens each new conversation and types the starter prompt | `odev ai --mode <mode> --step S<n> --brain <path>` opening a fresh session with the right prompt; and confirmation of whether sub-agents are allowed in `odev ai` | The skill separates analysis, build and review into different conversations; the hand-over between them is manual today |

The skill already prints the starter prompt of the next conversation (`sp.py where --next`) and the sub-task text for `odev analyze` (`sp.py subtask`), so points 1 and 4 have a workaround.
