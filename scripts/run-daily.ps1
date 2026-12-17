# Optional daily runner for Windows Task Scheduler.
# Opens Chrome (your signed-in profile) if needed, then runs /job-hunt in Claude Code non-interactively.
# Logs go to ~/.claude/job-hunt-data/logs/.
$ErrorActionPreference = 'Continue'
$data = Join-Path $env:USERPROFILE '.claude\job-hunt-data'
$logs = Join-Path $data 'logs'
New-Item -ItemType Directory -Force $logs | Out-Null
$log = Join-Path $logs ("{0:yyyy-MM-dd_HHmm}.log" -f (Get-Date))

"[$(Get-Date)] starting" | Out-File $log -Encoding utf8

# The Claude in Chrome extension needs Chrome running.
if (-not (Get-Process chrome -ErrorAction SilentlyContinue)) {
    $chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
                "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
                "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($chrome) { Start-Process $chrome; Start-Sleep -Seconds 20 }
}

Set-Location $env:USERPROFILE

$allowed = @(
    'mcp__claude-in-chrome__*',
    'ToolSearch',
    'Skill',
    'Read', 'Write', 'Edit', 'Glob', 'Grep',
    'Bash(python *make_pdf.py*)',
    'PowerShell(python *make_pdf.py*)'
) -join ','

$prompt = '/job-hunt (scheduled unattended run: nobody is watching, so do not ask questions - follow the skill''s unattended rules, then end with the report.)'

& claude -p $prompt --chrome --allowedTools $allowed --max-turns 400 *>> $log
"[$(Get-Date)] finished, exit $LASTEXITCODE" | Out-File $log -Append -Encoding utf8
