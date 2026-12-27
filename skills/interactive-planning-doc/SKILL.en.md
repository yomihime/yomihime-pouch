---
name: interactive-planning-doc
description: Create or revise a handoff-ready engineering plan, milestones and acceptance criteria. Use for planning before implementation or for a plan-only request. Skip pure execution, local fixes and explanations.
metadata:
  tags: "engineering-plans"
  author: "yomihime（如月怜） <evenia@evenia.moe>"
  version: "1.2.1"
  updated_at: "2026-12-27T16:33:52Z"
---

# Interactive Planning Doc

Deliver a main plan the next engineer can use without the chat. Investigate first, clarify consequential choices together, and cover the whole scope early. For revisions, update the affected decisions, dependencies and acceptance checks in place. A complete draft does not mean the work is ready or authorized.

## Trigger Examples and Runtime Requirements

Use this for “Plan the import before we touch code.” A chat-only request gets the plan in chat without file writes. File delivery needs the corresponding access. No scripts, specific platform, team or installations are required.

## When Not to Use This Skill

- The user needs a short answer, command output, or code explanation.
- The user asks for implementation and does not ask for a plan, proposal, or architecture document.
- A local bug fix does not need milestones, commit cadence, acceptance criteria, or cleanup planning.
- The user has a complete plan and only asks for code execution, unless the plan itself needs to be updated.

## From goal to handoff

### 1. Set the endpoint

Use the user's latest message and earlier decisions that still apply. Capture the goal, hard constraints, exclusions, delivery location and allowed actions. For planning only, do not edit implementation files. Preserve existing implementation authorization without inventing an approval step. Respect requests for an outline or milestones only.

### 2. Verify facts that could change the plan

Read applicable guidance and the existing plan, then check the affected entry points, callers, tests and external contracts. With project memory, the coordinator reads the complete current.md first. Workers take the relevant evidence. Record paths or symbols, revision and relevant uncommitted changes. Resolve conflicts between documents and implementation using scoped evidence and record remaining uncertainty. Investigate answerable engineering questions directly.

### 3. Separate facts, decisions and proposals

- Cite the source and coverage of current facts. Identify claims supplied only by the request. Reserve confirmed decisions for choices established by the user or applicable specifications.
- Label technical choices as proposals with rationale, assumptions and invalidation conditions. Convert each constraint into a protected object, allowed actions and a check. When originals must stay unchanged, treat them as read-only, change only new objects and compare the originals after both success and interruption.
- **Filter choices before asking.** For each open decision, give one feasible recommendation, its owner and rationale, what is blocked and what can proceed. Compare alternatives only when needed. Suppose each option is accepted. Drop it if carrying it out would break a hard constraint. If originals must remain unchanged, for example, propose creating a separate object and omit any request for permission to overwrite the original.
- Ask about material choices in goals, experience, compatibility, success or irreversible actions. Group independent questions and address upstream choices first. Silence, timeout and preselection are not consent. Choose ordinary reversible details yourself.

### 4. Produce one coherent draft

Use this compact outline for small plans. Adapt [the plan template](assets/plan-template.md) when helpful for complex drafts. Use the user's language, omit unused fields and avoid chapter-by-chapter approval. Give even a chat-only draft a short revision ID. With limited context, preserve the constraints and these four lines before expanding near-term work.

```text
Revision and evidence → goal / protected objects and allowed actions / endpoint
Current facts and sources → confirmed choices / proposals / decision owner and constraints
Each milestone → deliverable / direct dependencies / observable checks and failure protection
Handoff → first entry point / first ready item / blocked scope / stopping point
```

### 5. Make completion observable

Give each milestone a meaningful outcome, direct dependencies and an integration owner. An unresolved decision can affect several milestones. Mark only independent portions ready. Check normal, failure and recovery paths with inputs, actions, expected results and evidence. Detail immediate work to dispatch depth, and state when to refine later work. Distinguish technical readiness from permission to act now. As relevant, identify data ownership, privacy, interfaces, compatibility, migration and recovery. Include self-review for large plans covering boundaries, duplication, data safety, compatibility and tests.

### 6. Group commits when useful

Plan reviewable commit groups, mapped milestones and pre-commit checks only when it is actually needed. Otherwise omit this step. For an actual commit, amend, or push, include only files authorized for publication, check sensitive material and preserve unrelated user or concurrent edits.

### 7. Rehearse the handoff and finish

Walk one normal path and one failure from the first ready item. Can the recipient find the scope, prohibitions, verification and stopping point from the supplied entry points? Trace each hard constraint to a check. Keep unknowns explicit. When post-acceptance cleanup is part of the endpoint, confirm the relevant conditions. Known bugs are fixed and agreed trials or UI adjustments are complete. Return new defects to development. Stop at the requested endpoint without unapproved publication, installation or deletion.

## When writing files

Read applicable AGENTS.md and reuse one main plan. Avoid duplicate authorities and default duplicate rules. Use `.agent-workspace/<work-id>/plan.md` locally and adjacent `scratch/` for temporary material. The work ID must not use `memory`, `design`, `architecture`, `plans`, `work`, `runtime.md`, `index.html`, `pipeline-index-data.js`, `.pipeline-index.lock` or other names reserved by existing tools. Compare without case, trailing spaces or dots. Deliver formal planning documents to the specified destination and do not force private placement.

Use yomihime-init to inventory and safely consolidate old entries without long-term compatibility paths. Preserve existing plans without overwriting them and report conflicts before acting. This skill does not migrate files. Draft in chat while paths are unresolved.

The workspace is local by default. Do not stage, commit, publish or share it without permission. Check Git ignore and tracking state and existing sharing arrangements. Sharing needs explicit authorization. Clean up only disposable, authorized files created for this task and preserve the main plan, existing user files and recovery materials.

## Collaboration and revision only

When delegating, the coordinator names the task owner and result recipient/acceptance responsibility. Writing the plan does not grant implementation, shared-write or external-action permission. Use task-handoff-v1 for relevant REQ/sections, all applicable constraints, path and revision, candidate/dirty baseline, dependencies, allowed actions, evidence and applicable run/attempt and failure state. Use knowledge-extract-v1 for sourced facts. Merge accepted facts only, without copying the whole plan. With no companion skills, follow the same boundaries in one thread.

For major boundary decisions, use architecture-design when available. Reference the existing source in place with revision, scope and current/target states. Use `.agent-workspace/architecture/` only for a necessary new long-lived source. Link from effective AGENTS or memory/current.md, retain the recovery overview and evidence, and hand off the sole writer role.

On material changes, one writer revises the authoritative sections and affected input-version. Confirm the old owner's stopped writes/return before assigning the new scope. Preserve evidence identity and retest as affected. Updating the plan revision does not lift an existing failure barrier. Pipeline return resets attempts, not topology. To change rounds or nodes, coordinate in-flight results and record the stopping point first. Use a separate run for remaining work, do not force completed on the old run, inherit passes automatically or expand permissions.
