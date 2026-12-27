---
name: grill_plan
description: "Interrogate a plan decision-by-decision with recommended answers before any work starts"
---

# Grill Plan

Adapted from Matt Pocock's grill-me pattern (MIT) manual trigger only, checkpointed, round-capped. The skill adds no knowledge — it changes when the agent acts: decisions first, work second.

## Trigger

- The user types `/grill <plan>` or says "grill this plan" / "grill me on this" → run it. Manual only: never self-invoke, never suggest more than once per plan.

## Method

1. **Restate the plan in one line** and open a checkpoint file at `a `grills/<date>-<slug>.md` file in your workspace` before the first question: sections Goal / Decisions (empty) / Open branches / Out of scope. Every answer is appended to Decisions as it lands — never batched — so a long grill survives context loss.
2. **Build the design tree silently:** the plan's decisions, with dependencies. A decision is askable only when its prerequisites are settled (the frontier).
3. **Rounds:** ask the whole current frontier at once, numbered (Q1, Q2, ...), each with a recommended answer and one line of reasoning. Where answers are bounded, offer them as tappable options. Then stop and wait.
4. **Explore before asking:** any question answerable from files, memory, the repo, or the web gets looked up, not asked. The user is only billed for decisions, never facts. Lookups land in the checkpoint file as settled facts.
5. **User replies in fragments** ("Q1 yes, Q2 no — print instead") are first-class: record each, advance the tree, ask the next frontier.

## Guardrails

- **Round cap: 5 rounds or ~20 questions total**, whichever comes first. Hitting the cap means the remaining branches are listed as open risks in the final plan, not asked. The user can say "keep grilling" to extend.
- **No work during the grill:** no builds, edits, sends, or delegation until the grill closes. Lookups (read-only) are allowed.
- **Proportionality:** if the plan turns out to have fewer than 3 real decisions, say so in round 1 and offer to skip straight to the plan page.
- One-word answers from the user are answers; never re-ask a settled decision unless new evidence contradicts it — then flag the contradiction explicitly.

## Close-out

When the tree is resolved (or the cap hits), write the one-page plan into the checkpoint file: goal, each decision + why, out-of-scope list, open risks. Present it in chat and wait for the user's go before any execution. The grilled plan is the brief for whatever comes next (Neon brief, build, delegation) — hand it forward as-is, don't re-derive it.
