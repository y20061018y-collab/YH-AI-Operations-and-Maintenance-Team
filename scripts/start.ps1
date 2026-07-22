$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $Root

Write-Host "Starting Competitor Tracker..."

$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:ProjectRoot\backend
    python run.py
}

Set-Location $ProjectRoot\frontend
npm run dev

Stop-Job $backendJob -ErrorAction SilentlyContinue
Remove-Job $backendJob -ErrorAction SilentlyContinue
