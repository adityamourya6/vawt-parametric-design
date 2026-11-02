# Project workflow

The user requires version control for every successfully completed project step.

- Before changing the project, inspect `git status` and preserve existing user work.
- Implement one coherent step, run checks appropriate to that step, and inspect the result.
- Commit the successful code, parameter definitions, reference inputs and relevant validation/output artifacts with a clear message.
- Push the commit to the configured `origin` after each successful step. Push milestone tags too.
- If pushing fails, preserve the local commit and clearly report the failure. Never claim a remote backup exists unless verified.
- If no remote exists, make the local checkpoint and obtain the destination needed to connect it.
- Record completed milestones in `CHANGELOG.md`. Tag major verified baselines.
- Use a separate branch for experiments that could change the accepted geometric baseline.
- Do not force-push, rewrite shared history, or discard user changes without explicit authorization.
- Do not commit credentials, environment files, caches, temporary CAD locks or temporary render directories.
- Preserve native CAD reference files. Distinguish verified baseline reproduction from changes to the intended geometry.
- A successful geometric check does not imply CFD, physical or native CAD-kernel validation. Report the actual validation scope.
