# Instructions for development agents

Read README.md and all files in docs/ before starting. GitHub is the shared source of project status. Write project documentation in English.

- Minimize changes to [upstream](https://github.com/0Bu/tesla-key-esp32). Preserve working features and prefer configuration.
- Only approved requirements for the current version justify changes. Record each deviation, alternatives and maintenance cost in docs/DECISIONS.md. Obtain owner approval before implementation.
- Keep the pinned source version and check the patch after changes. Flashing and deployment require separate approval.
- Distinguish documented, source-reviewed, build-tested and hardware-tested behavior. Report blockers. Never guess APIs or pin assignments.
- Keep vehicle keys, VINs, credentials and private logs out of Git. Preserve upstream licenses and notices.
- Update docs/FEASIBILITY.md and docs/STATUS.md after analysis. Submit proposals for review before implementing them. Make small, reviewable commits and preserve other contributors' work.
