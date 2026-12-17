# LabTrack Full Test Runner (Windows PowerShell)
Write-Host "Running Backend Pytest Suite..."
Push-Location "$PSScriptRoot\..\backend"
$env:USE_SQLITE = "1"
$env:DJANGO_SETTINGS_MODULE = "config.settings.testing"
$env:DJANGO_SECRET_KEY = "test-secret-key-for-local-check-only-1234567890"
python -m pytest tests/ --cov=apps -q
$backendExit = $LASTEXITCODE
Pop-Location

Write-Host "Running Frontend Vitest Suite..."
Push-Location "$PSScriptRoot\..\frontend"
npm.cmd test
$frontendExit = $LASTEXITCODE
Pop-Location

if ($backendExit -ne 0 -or $frontendExit -ne 0) {
    exit 1
}
Write-Host "All test suites passed!"
