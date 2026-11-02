$ErrorActionPreference = 'Stop'
$presentationScriptDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$presentationLog = Join-Path $presentationScriptDirectory 'presentation_skill_install.log'
Start-Transcript -Path $presentationLog -Force | Out-Null
try {
    Write-Host 'Starting presentation skill installation...' -ForegroundColor Cyan
    $presentationCodexDirectory = Join-Path $env:USERPROFILE '.codex'
    if ($env:CODEX_HOME) { $presentationCodexDirectory = $env:CODEX_HOME }
    $presentationSkillsDirectory = Join-Path $presentationCodexDirectory 'skills'
    $presentationInstaller = Join-Path $presentationSkillsDirectory '.system\skill-installer\scripts\install-skill-from-github.py'
    if (-not (Test-Path -LiteralPath $presentationInstaller -PathType Leaf)) { throw "Installer not found: $presentationInstaller" }
    $presentationPython = (Get-Command python -ErrorAction Stop).Source
    Write-Host "Python: $presentationPython"
    Write-Host "Destination: $presentationSkillsDirectory"
    Write-Host "Log: $presentationLog"

    $presentationBootstrap = @"
import os, runpy, socket, sys, urllib.error
socket.setdefaulttimeout(30)
sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
try:
    runpy.run_path(sys.argv[0], run_name='__main__')
except urllib.error.URLError as error:
    print('DOWNLOAD FAILED: ' + str(error.reason), flush=True)
    print('Check internet access to github.com and codeload.github.com.', flush=True)
    raise SystemExit(1)
except PermissionError as error:
    print('INSTALL FOLDER ACCESS FAILED: ' + str(error), flush=True)
    raise SystemExit(1)
"@

    # Try the small academic skill first; do not let one failure prevent the other.
    $presentationSkillRequests = @(
        @{ Name = 'academic-pptx-skill'; Repository = 'gabberflast/academic-pptx-skill'; Path = '.' },
        @{ Name = 'ppt-master'; Repository = 'hugohe3/ppt-master'; Path = 'skills/ppt-master' }
    )
    $presentationFailures = @()
    foreach ($presentationSkillRequest in $presentationSkillRequests) {
        $presentationSkillTarget = Join-Path $presentationSkillsDirectory $presentationSkillRequest.Name
        Write-Host "Installing $($presentationSkillRequest.Name)..." -ForegroundColor Cyan
        if (Test-Path -LiteralPath $presentationSkillTarget) {
            if (Test-Path -LiteralPath (Join-Path $presentationSkillTarget 'SKILL.md') -PathType Leaf) {
                Write-Host "Already installed: $($presentationSkillRequest.Name)" -ForegroundColor Green
                continue
            }
            Write-Host "Destination exists without SKILL.md: $presentationSkillTarget" -ForegroundColor Red
            $presentationFailures += $presentationSkillRequest.Name
            continue
        }
        Write-Host 'Downloading from GitHub; output will appear when the installer completes. Network requests have a 30-second socket timeout.'
        & $presentationPython -u -c $presentationBootstrap $presentationInstaller --repo $presentationSkillRequest.Repository --path $presentationSkillRequest.Path --name $presentationSkillRequest.Name --dest $presentationSkillsDirectory --method download
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath (Join-Path $presentationSkillTarget 'SKILL.md') -PathType Leaf)) {
            Write-Host "FAILED: $($presentationSkillRequest.Name)" -ForegroundColor Red
            $presentationFailures += $presentationSkillRequest.Name
            continue
        }
        Write-Host "VERIFIED: $presentationSkillTarget" -ForegroundColor Green
    }
    if ($presentationFailures.Count) {
        Write-Host "Not installed: $($presentationFailures -join ', '). See $presentationLog" -ForegroundColor Red
        throw "Skill installation did not complete. Read $presentationLog"
    } else {
        Write-Host 'Both skills are installed. They will be available on your next Codex turn.' -ForegroundColor Green
    }
} finally {
    Stop-Transcript | Out-Null
}

