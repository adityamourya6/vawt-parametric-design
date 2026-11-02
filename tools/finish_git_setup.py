"""Run locally to finish Git setup when the agent's .git directory is read-only.

From the project root: python tools/finish_git_setup.py
No force pushes, history rewriting, credential creation or global config changes.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REMOTE = 'https://github.com/adityamourya6/vawt-parametric-design.git'
TAG = 'blade-math-baseline-v1'


def git(*args, check=True, capture=False):
    return subprocess.run(['git', *args], cwd=ROOT, check=check,
                          text=True, capture_output=capture)


def main():
    if not (ROOT/'.git').exists():
        git('init','-b','main')
    branch=git('symbolic-ref','--short','HEAD',capture=True).stdout.strip()
    if branch!='main':
        raise RuntimeError(f'Expected main branch, found {branch}; inspect before proceeding')
    remote=git('remote','get-url','origin',check=False,capture=True)
    if remote.returncode==0 and remote.stdout.strip()!=REMOTE:
        raise RuntimeError('origin points elsewhere; refusing to replace it')
    # Correct the malformed existing machine-level placeholder email locally only.
    git('config','--local','user.email','adityamouryatatineni@gmail.com')
    if not git('config','user.name',check=False,capture=True).stdout.strip():
        git('config','--local','user.name','Aditya Mourya')
    git('config','--local','core.longpaths','true')
    if remote.returncode!=0:
        git('remote','add','origin',REMOTE)

    subprocess.run([sys.executable,'reproduce_blade.py'],cwd=ROOT,check=True)
    git('add','--all')
    changes=git('diff','--cached','--quiet',check=False)
    if changes.returncode==1:
        git('commit','-m','Checkpoint verified mathematical blade baseline and project history')
    elif changes.returncode!=0:
        raise RuntimeError('Unable to inspect staged files')
    git('rev-parse','--verify','HEAD')
    if git('rev-parse','--verify',f'refs/tags/{TAG}',check=False,capture=True).returncode!=0:
        git('tag','-a',TAG,'-m','Verified mathematical reproduction of the original helical blade')
    git('push','-u','origin','main')
    git('push','origin',f'refs/tags/{TAG}')
    local=git('rev-parse','HEAD',capture=True).stdout.strip()
    remote_tip=git('ls-remote','origin','refs/heads/main',capture=True).stdout.split()[0]
    if local!=remote_tip:
        raise RuntimeError('Remote main does not match local HEAD; inspect before proceeding')
    git('status','--short','--branch')
    print(f'Verified remote backup: {REMOTE}\nCommit: {local}\nMilestone: {TAG}')


if __name__=='__main__':
    main()
