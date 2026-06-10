# PKPD Simulator Network Configuration Test
# Tests connectivity between frontend and backend
# PowerShell version for Windows

Write-Host "===================================" -ForegroundColor Cyan
Write-Host "PKPD Simulator Network Test" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$BACKEND_URL = "http://localhost:8000"
$FRONTEND_URL = "http://localhost:3000"

Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "  Backend URL: $BACKEND_URL"
Write-Host "  Frontend URL: $FRONTEND_URL"
Write-Host ""

# Test 1: Backend Health Check
Write-Host "Test 1: Backend Health Check" -ForegroundColor Yellow
Write-Host "Command: Invoke-WebRequest $BACKEND_URL/api/health"
Write-Host ""

try {
    $response = Invoke-WebRequest -Uri "$BACKEND_URL/api/health" -ErrorAction Stop
    Write-Host "✓ Backend is running (HTTP $($response.StatusCode))" -ForegroundColor Green
    Write-Host "Response:"
    $response.Content | ConvertFrom-Json | ConvertTo-Json | Write-Host
} catch {
    Write-Host "✗ Cannot connect to backend at $BACKEND_URL" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Make sure backend is running:" -ForegroundColor Yellow
    Write-Host "  cd backend"
    Write-Host "  python -m pip install -r requirements.txt"
    Write-Host "  uvicorn app.main:app --reload --port 8000"
}
Write-Host ""

# Test 2: Drug Database
Write-Host "Test 2: Drug Database" -ForegroundColor Yellow
Write-Host "Command: Invoke-WebRequest $BACKEND_URL/api/drugs"
Write-Host ""

try {
    $response = Invoke-WebRequest -Uri "$BACKEND_URL/api/drugs" -ErrorAction Stop
    $drugs = $response.Content | ConvertFrom-Json
    $drugCount = $drugs.PSObject.Properties.Count
    Write-Host "✓ Successfully loaded drug database (HTTP $($response.StatusCode))" -ForegroundColor Green
    Write-Host "Found $drugCount drugs" -ForegroundColor Green
    Write-Host ""
    Write-Host "Sample drugs:"
    $drugs.PSObject.Properties | Select-Object -First 3 | ForEach-Object {
        Write-Host "  - $($_.Name)"
    }
} catch {
    Write-Host "✗ Failed to load drug database" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Test 3: Check Frontend Environment
Write-Host "Test 3: Frontend Environment" -ForegroundColor Yellow

$envPath = "frontend\.env.local"
if (Test-Path $envPath) {
    Write-Host "✓ frontend\.env.local exists" -ForegroundColor Green
    Write-Host "Content:"
    Get-Content $envPath | ForEach-Object { Write-Host "  $_" }
} else {
    Write-Host "⚠ frontend\.env.local not found" -ForegroundColor Yellow
    Write-Host "Create it with:"
    Write-Host "  Copy-Item frontend\.env.local.example frontend\.env.local"
    Write-Host ""
    Write-Host "Or manually create with:"
    Write-Host "  NEXT_PUBLIC_API_URL=http://localhost:8000"
    Write-Host "  NEXT_PUBLIC_API_TIMEOUT=30000"
    Write-Host "  NEXT_PUBLIC_MAX_RETRIES=2"
}
Write-Host ""

# Test 4: Check if Frontend is Running
Write-Host "Test 4: Frontend Status" -ForegroundColor Yellow

try {
    $response = Invoke-WebRequest -Uri $FRONTEND_URL -ErrorAction Stop -TimeoutSec 5
    Write-Host "✓ Frontend is running at $FRONTEND_URL" -ForegroundColor Green
} catch {
    Write-Host "⚠ Cannot reach frontend" -ForegroundColor Yellow
    Write-Host "To start frontend:" -ForegroundColor Yellow
    Write-Host "  cd frontend"
    Write-Host "  npm install"
    Write-Host "  npm run dev"
}
Write-Host ""

# Test 5: Check Node.js
Write-Host "Test 5: Development Tools" -ForegroundColor Yellow

try {
    $nodeVersion = & node -v
    Write-Host "✓ Node.js installed: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found" -ForegroundColor Red
}

try {
    $npmVersion = & npm -v
    Write-Host "✓ npm installed: $npmVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ npm not found" -ForegroundColor Red
}

try {
    $pythonVersion = & python --version
    Write-Host "✓ Python installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found" -ForegroundColor Red
}

Write-Host ""

# Summary
Write-Host "===================================" -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Start Backend (Terminal 1):" -ForegroundColor White
Write-Host "   cd backend"
Write-Host "   python -m pip install -r requirements.txt"
Write-Host "   uvicorn app.main:app --reload --port 8000"
Write-Host ""
Write-Host "2. Start Frontend (Terminal 2):" -ForegroundColor White
Write-Host "   cd frontend"
Write-Host "   npm install"
Write-Host "   npm run dev"
Write-Host ""
Write-Host "3. Open Browser:" -ForegroundColor White
Write-Host "   Navigate to http://localhost:3000"
Write-Host ""
Write-Host "4. Debug Network:" -ForegroundColor White
Write-Host "   Press F12 to open DevTools"
Write-Host "   Go to Console tab to see [API] logs"
Write-Host "   Go to Network tab to see requests"
Write-Host ""
Write-Host "For detailed troubleshooting, see:" -ForegroundColor Green
Write-Host "   NETWORK_ERROR_RESOLUTION.md"
Write-Host ""
