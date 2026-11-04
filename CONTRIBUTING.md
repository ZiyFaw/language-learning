# Contributing

This repository is private. Read AGENTS.md, both versioned specifications, ownership and assignments before changing behavior. Use a short-lived branch/worktree and a pull request. Do not commit credentials, recordings, learner submissions, production datasets, or generated build output.

Use uv.lock and the documented commands; generated schemas and Swift transport types come from packages/contracts. Only the migration owner extends the Alembic revision chain. Record behavioral changes in ADRs with compatibility effects and add meaningful boundary/recovery tests. Run the affected checks, then integrated tests after merge.

The owner controls merges when GitHub branch protections cannot be configured. Independent agent review is engineering review, not a second GitHub identity or qualified Mandarin review. Every acceptance claim needs the appropriate evidence. Keep unfinished or externally blocked work open on the execution board.
