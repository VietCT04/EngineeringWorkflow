# Engineering Workflow v1.0

Approved decisions: questionnaire 1–45, including written clarifications. Effective 2026-12-12. This document is the canonical policy; protocols elaborate without changing it. Project-specific requirements explicitly approved by the owner take precedence.

## 1. Authority and autonomy

- Owner approves the researched roadmap, goals, acceptance criteria and scope once. Agents autonomously execute all milestones inside that approved roadmap, without per-task or per-milestone approval.
- Agents may change the implementation plan inside a milestone; record the reason and impact in DECISIONS.md. Agents may propose new milestones and execute them only if already within approved scope; obtain owner approval for new scope, changed goals or changed acceptance criteria.
- On a blocker, immediately print a structured terminal event and persist it for the manager to see. Investigate reasonable alternatives before asking the owner for a decision; continue other independent tasks. Escalate immediately if safety, permissions, data loss, costs or an owner-only decision require it.
- At the original goal, report verified results and suggest improvements. Do not automatically expand the approved scope.

## 2. Roles and design

- Owner: approves roadmap and consequential decisions; reviews outcomes.
- Planner/manager (ChatGPT/Dot or equivalent): researches, proposes roadmap and milestones, delegates tasks, monitors actual evidence and reports decisions/results. Can design the architecture/algorithm or ask the implementer to design and evaluate it.
- Implementation agent (Codex or equivalent): designs where delegated, implements, runs checks/experiments, logs and commits completed tasks. Task specification detail varies by difficulty: objective and acceptance criteria are mandatory; implementation details are optional.
- Dedicated code review is not mandatory; evaluate results. Use deeper review only when required by project-specific acceptance criteria or risk. Parallel agents only for independent tasks, with separate ownership/worktrees as needed.
- Prefer modular, extensible code with clear interfaces. Deliver a working end-to-end slice before optimizing it.

## 3. Planning and execution

Research thoroughly before drafting a roadmap. Think independently and compare with relevant papers, repositories, editorials and implementations, respecting licenses, confidentiality and contest rules. Establish baseline, measurable objectives, limits, constraints and milestone acceptance. Record approval, then repeatedly select the available task with greatest expected value (benefit, probability, cost, dependencies and risk). Implement, compile if applicable, run, confirm acceptance, benchmark where relevant, record results, commit and update status. Document changes to plans; do not silently revise acceptance criteria.

## 4. Git and technical debt

For personal projects, direct commits on main are allowed. For isolated experiments, conflicting work or collaboration, use separate branches/worktrees; agents may merge automatically once the quality gate passes, subject to project permissions. Commit each completed task and meaningful milestone completion (avoid empty commits; use a milestone tag or documented SHA if already committed). Preserve unrelated changes, previous verified best versions and rollback paths. Safe refactors that help the goal may be done immediately; otherwise record debt in the backlog. Never conceal regressions or publish secrets. External deployment/submission, destructive actions or unapproved spending require owner authorization.

## 5. Research and experiments

Run independent hypotheses in parallel only within the resource budget. Prioritize expected improvement and information gain. Combine reasoning-based parameter selection and automated tuning. Keep all experiment outcomes, including failures, with configurations and comparable measurements; maintain a verified baseline and best candidate. When evidence suggests a direction is not worthwhile, report why and switch autonomously. If a secondary metric regresses while the primary improves, preserve both versions and continue research; do not silently change acceptance criteria. Record regression and follow-up in backlog, report it promptly; do not mark a failing quality gate complete. See protocols/experiments.md.

## 6. Minimal quality gate

No compulsory standalone unit-test suite or independent review for ordinary personal-project tasks. Required: build/compile without errors where applicable, execute successfully on a relevant input or end-to-end scenario, verify the output meets the task's actual requirements, and meet applicable benchmark targets. For interpreted projects substitute appropriate execution/syntax checks. A successful compile alone is not correctness evidence. Record commands and results; if evidence is missing, mark unverified. Add targeted checks when needed to verify difficult requirements (e.g. independent score and validity checks for optimization). Project-specific acceptance may require stronger checks. Do not commit or promote broken work as completed.

## 7. Tracking, reporting and handoff

Record task IDs, start/end times, status, outcome, important decisions, commits, experiment metrics and blockers. Print machine-readable terminal events and persist JSONL so a connected manager can observe them. Report every 30 minutes during active execution and immediately for significant results, abandoned approaches and blockers. Reports have a concise executive summary with metrics/next steps plus technical detail and rationale. Use GitHub Issues/Projects and Markdown together without duplicate authoritative task records; for large projects a dashboard is desirable, with STATUS.md and experiment logs as persistent context. Read a standardized handoff when transferring sessions/agents; include current state, verified best, unfinished tasks, commands, evidence and next steps. See protocols/reporting.md.

## 8. Resources and workflow changes

Balance quality and token cost. Limit concurrency, CPU, memory, disk and GPU usage so other work on the machine is not disrupted; project-specific caps must be agreed or conservatively chosen and recorded. Free, safe, in-scope dependencies may be installed; prefer isolated environments, pin versions where practical, no elevated privileges or system-wide disruptive changes without permission. Avoid uncontrolled long-running jobs. Small workflow improvements may be made autonomously with changelog entries; major changes require owner approval. Suggest lessons after each project.
