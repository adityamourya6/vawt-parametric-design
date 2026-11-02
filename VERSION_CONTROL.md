# Version control

Every successful project step is committed and pushed to `origin`. Failed experiments should remain on an experimental branch; the validated baseline remains available through history and milestone tags.

GitHub repository: https://github.com/adityamourya6/vawt-parametric-design (private).

Initial setup completed: the user pushed commit `d9b5ae41164bd6491513c07b00fff82cb289fce7` and tag `blade-math-baseline-v1`, with remote verification. The agent session still needs permission to write `.git` and access GitHub for subsequent checkpoints. The setup/checkpoint helper can also run from a local terminal outside that restricted session:

```powershell
python tools/finish_git_setup.py
```

This rechecks the mathematical blade, commits the prepared project files, creates the milestone tag, pushes main and the tag, and verifies the remote commit matches local HEAD. Git may request normal sign-in. Future agent commit/push operations also require write access to the project's `.git` directory.

To checkpoint the completed section-reconstruction step, including its validation:

```powershell
python tools/finish_git_setup.py --message "Add verified section-based blade reconstruction" --tag section-reconstruction-v1
```

The helper reruns both available blade reconstruction checks before committing. Existing tags are preserved; they are never moved.

The initial milestone tag is `blade-math-baseline-v1`.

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
