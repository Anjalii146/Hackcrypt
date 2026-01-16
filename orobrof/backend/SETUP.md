# 🐍 Project Ouroboros - Setup Guide

## Prerequisites

Before starting, ensure you have:

- ✅ **Python 3.11+** - [Download](https://www.python.org/downloads/)
- ✅ **Node.js 18+** - [Download](https://nodejs.org/)
- ✅ **Docker Desktop** - [Download](https://www.docker.com/products/docker-desktop/)
- ✅ **OpenAI API Key** - [Get key](https://platform.openai.com/api-keys)

## Quick Setup (Windows)

```powershell
# Run the automated setup script
.\setup.ps1
```

This will:
1. Copy .env.example to .env
2. Start Docker containers (Juice Shop + Ganache blockchain)
3. Install Node.js dependencies for contracts
4. Compile and deploy smart contract
5. Install Python dependencies for agents
6. Install Next.js dependencies for dashboard

## Manual Setup

If the script fails, follow these steps:

### 1. Environment Configuration

```powershell
# Copy environment template
Copy-Item .env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

**Required: Add your OpenAI API key:**
```
OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE
```

### 2. Start Docker Infrastructure

```powershell
docker-compose up -d
```

Verify services are running:
- **Juice Shop**: http://localhost:3000
- **Ganache Blockchain**: http://localhost:8545

### 3. Deploy Smart Contract

```powershell
cd contracts
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network localhost
cd ..
```

### 4. Install Agent Dependencies

```powershell
cd agents
pip install -r requirements.txt
cd ..
```

### 5. Install Dashboard Dependencies

```powershell
cd dashboard
npm install
cd ..
```

## Running the System

Open **3 separate terminals**:

### Terminal 1: Orchestrator
```powershell
cd agents
python orchestrator.py
```

### Terminal 2: Dashboard
```powershell
cd dashboard
npm run dev
```

### Terminal 3: Docker Logs (Optional)
```powershell
docker-compose logs -f
```

## Access Points

- 🌐 **War Room Dashboard**: http://localhost:3001
- 🎯 **Target App (Juice Shop)**: http://localhost:3000
- ⛓️ **Blockchain RPC**: http://localhost:8545

## Troubleshooting

### Docker Issues

**Problem**: Containers won't start
```powershell
# Check if Docker Desktop is running
docker ps

# Restart containers
docker-compose down
docker-compose up -d
```

### Contract Deployment Fails

**Problem**: "Error: connect ECONNREFUSED"
- Solution: Ganache takes ~10 seconds to start. Wait and retry.

**Alternative**: Enable mock mode in .env:
```
MOCK_BLOCKCHAIN=true
```

### No OpenAI API Key

The system will work with fallback patches if you don't have an OpenAI key:
- Pre-configured patches for common vulnerabilities
- Full demo functionality maintained

### Dashboard Won't Connect

**Problem**: WebSocket connection failed
- Ensure orchestrator is running first
- Check firewall isn't blocking port 8080

## Architecture Overview

```
┌─────────────────┐
│   Dashboard     │ http://localhost:3001
│   (Next.js)     │
└────────┬────────┘
         │ WebSocket (port 8080)
         ▼
┌─────────────────┐     ┌──────────────┐
│  Orchestrator   │────▶│ Blockchain   │
│   (Python)      │     │  (Ganache)   │
└────┬────────┬───┘     └──────────────┘
     │        │
     ▼        ▼
┌─────────┐ ┌─────────┐
│ Red     │ │ Blue    │
│ Agent   │ │ Agent   │
└────┬────┘ └────┬────┘
     │           │
     └───────┬───┘
             ▼
      ┌──────────────┐
      │ Juice Shop   │
      │ (Target App) │
      └──────────────┘
```

## Demo Flow

1. **Orchestrator starts** → Enters MONITORING state
2. **Red Agent scans** → Finds SQL injection vulnerability
3. **Logs to blockchain** → Immutable proof of attack
4. **Blue Agent analyzes** → Reads vulnerable code
5. **LLM generates patch** → Secure code replacement
6. **Blockchain verification** → Logs patch application
7. **System secured** → Returns to MONITORING
8. **Loop repeats** → Every 30 seconds (configurable)

## Next Steps

- ✅ Complete setup
- ⏯️ Run the system (3 terminals)
- 🌐 Open dashboard at http://localhost:3001
- 👀 Watch the autonomous security cycle
- 🎤 Prepare demo presentation

## Support

For issues or questions:
1. Check logs in Terminal 3 (`docker-compose logs -f`)
2. Check agent logs in Terminal 1 (orchestrator output)
3. Review README.md for detailed architecture
4. Check .env configuration

---

**Built for hackathons. Ready to impress. 🚀**
