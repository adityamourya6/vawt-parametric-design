# Version control

Every successful project step is committed and pushed to `origin`. Failed experiments should remain on an experimental branch; the validated baseline remains available through history and milestone tags.

GitHub repository: https://github.com/adityamourya6/vawt-parametric-design (private).

Setup status: the remote repository is created, but the initial local commit and push are pending because the agent session cannot write `.git/index.lock` or `.git/config`. To complete setup from a local terminal outside that restricted session, run:

```powershell
python tools/finish_git_setup.py
```

This rechecks the mathematical blade, commits the prepared project files, creates the milestone tag, pushes main and the tag, and verifies the remote commit matches local HEAD. Git may request normal sign-in. Future agent commit/push operations also require write access to the project's `.git` directory.

The initial milestone tag will be `blade-math-baseline-v1` once setup completes.

Inspect history:

```powershell
git status
git log --oneline --decorate -15
```

Create a branch from the validated baseline without discarding current work:

```powershell
git switch -c experiment/new-geometry blade-math-baseline-v1
```

View a previous version in an isolated checkout:

```powershell
git worktree add ..\vawt-baseline-review blade-math-baseline-v1
```

Undo a committed change while preserving shared history, once the target commit has been reviewed:

```powershell
git revert <commit-sha>
git push
```

For each new completed step, inspect the diff, stage the relevant files, commit, and push. Do not use a destructive reset or force-push as the routine rollback method. Native CAD, equation inputs and successful verification artifacts are tracked; temporary directories and credentials are ignored.
