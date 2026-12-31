# Decision card

For a need that plain settings do not cover: the consultant sees every way out at once and answers in one letter. A
simple how-to does not need a card.

```
POINT <n> — <need in a few words>
Need: <what the client must achieve, and why the standard settings are not enough>

A. Standard or workaround — <what is done, with which menu>
   Client gets <result, in their words> · Effort ~<h> · Code 0 lines · Plan any · Upkeep none
B. Studio — <what is added>
   Client gets <…> · Effort ~<h> · Code 0 lines · Plan Custom · Upkeep check after each upgrade
C. Development — <what is built>
   Client gets <…> · Effort ~<h> · Code ~<n> lines · Plan Custom · Upkeep <who maintains it, at what cost>

Recommendation: <letter>, <reason in one line>.   → A, B or C?
```

## Rules

* **Same order every time**: standard or workaround, Studio, development. An option that does not exist is left out,
  with the reason in one line ("no Studio: Standard plan").
* **The plan decides what is possible:**

  | Client | Studio (B) | Development (C) |
  |---|---|---|
  | Standard plan | no | no |
  | Custom plan, Odoo Online | yes, a normal option after plain settings | not as Python code: Studio at most, or a move to Odoo.sh |
  | Custom plan, Odoo.sh or On-Premise | possible; ask the development team first, they may want it as code | yes |
  | Plan unknown | ask first | ask first |

  Changing plan is itself an option: say it, with its price left to the sales team.
* **Effort is an order of magnitude**, never a quote, and shows its buffer when it goes into a budget. No basis →
  `[to estimate]`. Formulas written in Studio count as lines of code.
* **One recommendation.** The cheapest option that really solves the need, not the most complete one.
* **All open points in one message**, the most important first.
* **The answer is a decision** when the person has the authority: `project-history` logs the letter, the reason and
  the options refused. A client who refused a development is not asked again for the same need.
* **What comes next**: A or B → the consultant sets it up (`plan-mode` for the plan); C → `gap-to-spec`.
* This card is internal. The client gets the options in their own words, without lines of code.
