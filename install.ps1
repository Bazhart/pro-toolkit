# Pro toolkit installer for Windows (PowerShell 5.1+).
# Safe to run twice: it never overwrites a file you already have (use -Force to update skills and playbooks).
# Run:  powershell -ExecutionPolicy Bypass -File .\install.ps1
param([switch]$Force)
$ErrorActionPreference = 'Stop'

$Here   = Split-Path -Parent $MyInvocation.MyCommand.Path
$Claude = Join-Path $HOME '.claude'
$Tk     = Join-Path $Claude 'toolkit'

function Copy-Folder($src, $dst) {
  if ((Test-Path $dst) -and -not $Force) { Write-Host "  skip (exists): $dst"; return }
  if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
  New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
  Copy-Item $src $dst -Recurse
  Write-Host "  ok: $dst"
}

Write-Host "1/6 Folders"
foreach ($d in @("$Claude\skills", "$Claude\agents", $Tk)) { New-Item -ItemType Directory -Force $d | Out-Null }

Write-Host "2/6 Company profile"
$profileFile = Join-Path $Tk 'company-profile.md'
if (Test-Path $profileFile) { Write-Host "  skip (exists): $profileFile" }
else { Copy-Item "$Here\company-profile.template.md" $profileFile; Write-Host "  ok: $profileFile (fill it with /new-company-setup)" }
Copy-Item "$Here\company-profile.template.md" (Join-Path $Tk 'company-profile.template.md') -Force

Write-Host "3/6 Playbooks, templates, code"
foreach ($d in 'playbooks','code','templates') { if (Test-Path "$Here\$d") { Copy-Folder "$Here\$d" (Join-Path $Tk $d) } }
foreach ($f in 'README.md','LESSONS-LEARNED.md') { if (Test-Path "$Here\$f") { Copy-Item "$Here\$f" (Join-Path $Tk $f) -Force } }

Write-Host "4/6 Skills (mine + generic ones)"
foreach ($root in "$Here\skills", "$Here\vendor-skills") {
  if (-not (Test-Path $root)) { continue }
  Get-ChildItem $root -Directory | ForEach-Object { Copy-Folder $_.FullName (Join-Path "$Claude\skills" $_.Name) }
}

Write-Host "5/6 Agents and hooks"
if (Test-Path "$Here\claude\agents") {
  Get-ChildItem "$Here\claude\agents\*.md" | ForEach-Object {
    $t = Join-Path "$Claude\agents" $_.Name
    if ((Test-Path $t) -and -not $Force) { Write-Host "  skip: $($_.Name)" } else { Copy-Item $_.FullName $t -Force; Write-Host "  ok: agents\$($_.Name)" }
  }
}
if (Test-Path "$Here\claude\hooks") { Copy-Folder "$Here\claude\hooks" (Join-Path $Tk 'hooks') }
if (Test-Path "$Here\claude\scheduled-tasks") { Copy-Folder "$Here\claude\scheduled-tasks" (Join-Path $Tk 'scheduled-tasks') }

Write-Host "6/6 Tell Claude about the toolkit (~\.claude\CLAUDE.md)"
$md = Join-Path $Claude 'CLAUDE.md'
if (-not (Test-Path $md)) { New-Item -ItemType File $md | Out-Null }
if (Select-String -Path $md -Pattern '^# pro-toolkit' -Quiet) { Write-Host "  skip (already there)" }
else {
  $block = @'

# pro-toolkit
- My work toolkit lives in ~/.claude/toolkit. Before any customer success, growth, data, content or outreach task, read ~/.claude/toolkit/company-profile.md. If it is still mostly `?`, suggest /new-company-setup first.
- Playbooks: ~/.claude/toolkit/playbooks (00-cross-workflows.md is the map). Lessons: ~/.claude/toolkit/LESSONS-LEARNED.md.
- Never send an email, post or publish anything without my explicit yes. Plain language, short sentences.
'@
  Add-Content -Path $md -Value $block -Encoding utf8
  Write-Host "  ok"
}

Write-Host ""
Write-Host "Done. Next:"
Write-Host "  - Open Claude Code in your work folder and type: /new-company-setup"
Write-Host "  - Optional session export hook: python `"$Tk\hooks\add_hook.py`""
Write-Host "  - Optional data scripts: cd `"$Tk\code`"; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt; .venv\Scripts\python run_weekly.py --demo"
