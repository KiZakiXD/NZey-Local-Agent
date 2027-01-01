# NZey Local Agent setup for Windows (PowerShell)
# Installs Git, Python and llama.cpp with winget when they are missing.

$ErrorActionPreference = "Stop"

function Ensure-Command($Name, $WingetId) {
    if (Get-Command $Name -ErrorAction SilentlyContinue) {
        Write-Host "$Name already installed."
    } else {
        Write-Host "Installing $Name ..."
        winget install --id $WingetId -e --accept-source-agreements --accept-package-agreements
    }
}

Ensure-Command "git" "Git.Git"
Ensure-Command "python" "Python.Python.3.12"
Ensure-Command "llama-server" "llama.cpp"

Write-Host ""
Write-Host "Done. Open a new PowerShell window, then run:"
Write-Host "  python -m nzey_agent doctor"
Write-Host "  python -m nzey_agent serve"
Write-Host "In a second window:"
Write-Host "  python -m nzey_agent chat"
