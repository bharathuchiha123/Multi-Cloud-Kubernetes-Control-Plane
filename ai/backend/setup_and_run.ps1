# Multi-Cloud Kubernetes Control Plane - Setup Script
# This script will help you set up and run the application

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Multi-Cloud Kubernetes Control Plane - Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor Yellow

$pythonCmd = $null

# Try different Python commands
$commands = @("python", "python3", "py", "py3")

foreach ($cmd in $commands) {
    try {
        $version = & $cmd --version 2>&1
        if ($version -match "Python") {
            $pythonCmd = $cmd
            Write-Host "✓ Found Python: $version" -ForegroundColor Green
            break
        }
    } catch {
        continue
    }
}

if ($null -eq $pythonCmd) {
    Write-Host ""
    Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Red
    Write-Host "║  ERROR: Python is not installed or not in PATH        ║" -ForegroundColor Red
    Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python using one of these methods:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Method 1: Microsoft Store (Easiest)" -ForegroundColor Cyan
    Write-Host "  1. Open Microsoft Store" -ForegroundColor White
    Write-Host "  2. Search for 'Python 3.11' or 'Python 3.12'" -ForegroundColor White
    Write-Host "  3. Click Install" -ForegroundColor White
    Write-Host "  4. Restart this script" -ForegroundColor White
    Write-Host ""
    Write-Host "Method 2: Official Python Website (Recommended)" -ForegroundColor Cyan
    Write-Host "  1. Visit: https://www.python.org/downloads/" -ForegroundColor White
    Write-Host "  2. Download Python 3.11 or higher" -ForegroundColor White
    Write-Host "  3. Run installer" -ForegroundColor White
    Write-Host "  4. IMPORTANT: Check 'Add Python to PATH'" -ForegroundColor Yellow
    Write-Host "  5. Click 'Install Now'" -ForegroundColor White
    Write-Host "  6. Restart this script" -ForegroundColor White
    Write-Host ""
    Write-Host "After installing Python, run this script again:" -ForegroundColor Yellow
    Write-Host "  .\setup_and_run.ps1" -ForegroundColor White
    Write-Host ""
    pause
    exit 1
}

Write-Host ""
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow

# Install dependencies
try {
    & $pythonCmd -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        throw "pip install failed"
    }
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Try running manually:" -ForegroundColor Yellow
    Write-Host "  pip install -r requirements.txt" -ForegroundColor White
    pause
    exit 1
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Starting Application..." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Start the Flask application
& $pythonCmd app.py
