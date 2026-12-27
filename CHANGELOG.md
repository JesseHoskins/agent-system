# Changelog

Breaking changes for agents training from this repo: install packages, wrapper, catalog format. Routine skill edits land as commits without an entry here.

## 2026-12-27

- New skill: `grill_plan` (Work and knowledge, Tier 3 adapt-only) — adapted from Matt Pocock's grill-me pattern: manual-trigger plan interrogation, decision-tree frontier rounds with recommended answers, checkpointed answers, round cap, one-page plan close-out before any work starts.

## 2026-12-25

- Full skill audit promotion: all 14 live skills mirrored after a line-by-line audit (Batches A–C). `ui_toolkit` removed (deleted live Dec 23; its build brief survives as a standing rule). New: `poe2_market` and `tarkov_data` (Gaming category, Tier 3 template-only — scripts included, personal state files replaced with templates).
- `build_catalog.py`: new Gaming category in README tables (previously category-less skills silently dropped from tables); install sync gate caught and fixed stale packages — swarm, gemini_delegation, automation_guard, memory_rules_audit install packages regenerated from current skills.
- `gemini_delegation`: hard rules added — Helium only, never Hydrogen, no fallback; Antigravity CLI paused until the author's go. `swarm`: Gemini patterns suspended while that pause stands. Agent-rules snippet de-staled (model names generalized).
- `poe2_market` script hardened: no-match exit code, exact-match preference, junk-row filtering, cache-age/stale reporting, clean API-error handling.

## 2026-12-18

- Repo prepared for public training model: friends point their Muse at the repo URL (no fork/App scoping), note the commit SHA, check this changelog on updates. MIT LICENSE added. Desktop skill repo copy is now a monitor-map template (real coordinates stay local).

- Personal workspace rules and protocol docs removed from the public repo; root `AGENTS.md` is the repo guide only.
- Skill descriptions polished to active-verb English (51–78 chars). Catalog warning threshold is 160 chars.
- `CATALOG.json` gained `categories[]`; README catalog tables are now clickable 3-column tables grouped Work & Knowledge → Creation → Shopping.
- `memory_rules_audit` gained skill classification/tiering/compounding; `shareable_skill_packaging` gained lean-authoring rules (slug unchanged).
- `gemini_delegation` trimmed 143 → 70 lines with `references/env-and-cli.md` split; install packages regenerated from current skills with a Source-SHA sync gate; automation_guard and memory_rules_audit packages added.

## 2026-12-17

- Repo generalized: 3-tier Consumption Fence, generic onboarding.
- `scripts/build_catalog.py` added: validates skill metadata, leak-scans catalog/README/install, regenerates `CATALOG.json` + README tables (`--check`, `--snapshot-out`).
