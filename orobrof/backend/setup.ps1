# Copy environment template
Copy-Item .env.example .env

Write-Host "`n🐍 PROJECT OUROBOROS - QUICK START SCRIPT" -ForegroundColor Cyan
Write-Host "=" * 50

# Step 1: Start Docker infrastructure
Write-Host "`n📦 Step 1: Starting Docker infrastructure..." -ForegroundColor Yellow
docker-compose up -d

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Docker services started" -ForegroundColor Green
}
else {
    Write-Host "❌ Docker failed to start. Please check Docker Desktop is running." -ForegroundColor Red
    exit 1
}

# Step 2: Install contracts dependencies
Write-Host "`n📦 Step 2: Installing blockchain dependencies..." -ForegroundColor Yellow
Set-Location contracts
npm install

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Blockchain dependencies installed" -ForegroundColor Green
}
else {
    Write-Host "❌ NPM install failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}

# Step 3: Compile and deploy smart contract
Write-Host "`n⛓️  Step 3: Compiling smart contract..." -ForegroundColor Yellow
npx hardhat compile

Write-Host "`n⛓️  Step 4: Deploying smart contract to local blockchain..." -ForegroundColor Yellow
Start-Sleep -Seconds 3  # Give Ganache time to start
npx hardhat run scripts/deploy.js --network localhost

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Smart contract deployed" -ForegroundColor Green
}
else {
    Write-Host "⚠️  Contract deployment failed. This may work in MOCK_BLOCKCHAIN mode." -ForegroundColor Yellow
}

Set-Location ..

# Step 4: Install Python dependencies
Write-Host "`n🐍 Step 5: Installing Python dependencies..." -ForegroundColor Yellow
Set-Location agents
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Python dependencies installed" -ForegroundColor Green
}
else {
    Write-Host "❌ Pip install failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Set-Location ..

# Step 5: Install dashboard dependencies
Write-Host "`n📊 Step 6: Installing dashboard dependencies..." -ForegroundColor Yellow
Set-Location dashboard
npm install

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Dashboard dependencies installed" -ForegroundColor Green
}
else {
    Write-Host "❌ NPM install failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Set-Location ..

# Final instructions
Write-Host "`n✨ SETUP COMPLETE!" -ForegroundColor Green
Write-Host "=" * 50

Write-Host "`n📝 NEXT STEPS:" -ForegroundColor Cyan
Write-Host "1. Edit .env file and add your GROQ_API_KEY" -ForegroundColor White
Write-Host "2. Open 3 terminals and run:" -ForegroundColor White
Write-Host "   Terminal 1: cd agents && python orchestrator.py" -ForegroundColor Yellow
Write-Host "   Terminal 2: cd dashboard && npm run dev" -ForegroundColor Yellow
Write-Host "   Terminal 3: docker-compose logs -f" -ForegroundColor Yellow
Write-Host "3. Open browser to http://localhost:3001" -ForegroundColor White
Write-Host "`n   Target App: http://localhost:3000" -ForegroundColor Green
Write-Host "   Dashboard: http://localhost:3001" -ForegroundColor Green
Write-Host "   Blockchain: http://localhost:8545`n" -ForegroundColor Green
