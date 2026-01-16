# 🚀 Switching to Production Mode - Step by Step

## Current Situation
Your Ouroboros system is running in **DEMO MODE** with:
- ✅ Simulated vulnerabilities
- ✅ Mock blockchain
- ✅ Groq AI generating real patches
- ❌ No actual target application
- ❌ No real blockchain

## Steps to Enable Production Mode

### Step 1: Start Docker Desktop ⚠️ REQUIRED

1. **Open Docker Desktop** on Windows
2. **Wait** for it to fully start (Docker icon in system tray will stop animating)
3. **Verify** it's running by checking the icon

### Step 2: Start Services

Once Docker is running, open a PowerShell terminal in `d:\ouroboros` and run:

```powershell
# Start Juice Shop and Ganache blockchain
docker-compose up -d

# Wait 10 seconds for services to start
Start-Sleep -Seconds 10

# Verify services are running
docker ps
```

**Expected output:**
```
CONTAINER ID   IMAGE                                    STATUS
abc123...      bkimminich/juice-shop                    Up 5 seconds
def456...      trufflesuite/ganache:latest              Up 5 seconds
```

### Step 3: Deploy Smart Contract

```powershell
cd contracts
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network localhost
```

**Expected output:**
```
OuroborosLog deployed to: 0x5FbDB2315678afecb367f032d93F642f64180aa3
✅ Contract address saved to .env
✅ ABI exported to dashboard
```

### Step 4: Update Configuration

The `.env` file should now have:
```bash
# This will be automatically updated by the deployment script
CONTRACT_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3

# Change to false for production mode
MOCK_BLOCKCHAIN=false
```

### Step 5: Restart Orchestrator

Stop the current orchestrator (Ctrl+C in its terminal) and restart:

```powershell
cd d:\ouroboros\agents
python orchestrator.py
```

### Step 6: Verify Production Mode

You should see in the orchestrator logs:
```
🔧 Ouroboros Configuration Loaded:
   Target: http://localhost:3000
   Blockchain: http://localhost:8545
   Mock Blockchain: false  ← Should be FALSE now
   LLM Provider: groq

✅ LLM Patcher initialized with Groq mixtral-8x7b-32768
⛓️  Blockchain connected: 0x5FbD...0aa3  ← Real contract address
```

### Step 7: Test the Target Application

Open browser to http://localhost:3000 - you should see **OWASP Juice Shop**

---

## What Changes in Production Mode?

### Demo Mode (Current) vs Production Mode

| Feature | Demo Mode | Production Mode |
|---------|-----------|-----------------|
| **Target App** | Not running | Real Juice Shop on port 3000 |
| **Vulnerabilities** | Pre-calculated | Real scan results |
| **Blockchain** | Fake hashes | Real Ganache transactions |
| **Patches** | Groq AI (real) | Groq AI (real) |
| **File Writing** | Simulated | Actual file writes to `target-app-code/` |

---

## Troubleshooting

### "Docker Desktop is not running"
1. Search for "Docker Desktop" in Windows Start menu
2. Launch it
3. Wait for green "Docker Desktop is running" status
4. Try again

### "unable to get image"
Docker needs to download images first (one-time):
```powershell
docker pull bkimminich/juice-shop
docker pull trufflesuite/ganache:latest
```

### "Port 3000 already in use"
```powershell
# Find what's using port 3000
Get-NetTCPConnection -LocalPort 3000 | Select-Object OwningProcess
# Kill that process or use a different port
```

### "Contract deployment fails"
Make sure Ganache started successfully:
```powershell
docker logs ouroboros-blockchain-1
# Should show: "ganache" listening on 0.0.0.0:8545
```

---

## Quick Test Commands

After setup, verify everything:

```powershell
# 1. Check Docker containers
docker ps

# 2. Test Juice Shop
curl http://localhost:3000

# 3. Test Ganache
curl -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' http://localhost:8545

# 4. Check orchestrator is using production mode
# Look for "Mock Blockchain: false" in the orchestrator terminal
```

---

## Next Actions

Once Docker is running, I can help you:
1. ✅ Deploy the smart contract
2. ✅ Configure production mode  
3. ✅ Run real vulnerability scans
4. ✅ Fix the WebSocket issue (now with real data to test)
5. ✅ See live attacks and patches on actual code

**Start Docker Desktop now, then let me know when it's running!** 🚀
