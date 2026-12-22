# S<n> — <title>
owner: <tri> · module: <prefix>_<domain> · depends on: S<m> · line budget: 200 · Odoo task: <sub-task id, if copied>
kind: model | logic | views | data | config · challenge: required | skip

## Covers
N-xx, N-yy · scenario moment M<k>

## What the user sees when it is done
<one or two sentences, in Odoo interface terms>

## Standard checked first
<standard feature examined, and why it is not enough on its own>

## Business rules
1. <rule>
2. <rule>

## Acceptance criteria (each becomes a Python test)
- T-xx: given <…>, when <…>, then <…>

## Settings needed
<Odoo settings this step relies on; each one is listed in 03_plan/CONFIG.csv>

## Demo data to add
<records the scenario moment needs, from DATASET.md>

## Out of this step
- <what not to build>

## Stop
Stop after install, tests, the BA's check, demo data and the controls. Do not start S<n+1>.
