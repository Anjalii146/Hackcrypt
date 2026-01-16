# 🐍 Project Ouroboros

> **Self-healing security system with autonomous Red/Blue agents, blockchain verification, and real-time dashboard**

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![Solidity](https://img.shields.io/badge/solidity-0.8.20-orange)
![Next.js](https://img.shields.io/badge/next.js-14-black)

## 🎯 Overview

Project Ouroboros is an autonomous cybersecurity immune system that continuously attacks itself, learns, and heals - creating permanent immunity. Like the Ouroboros serpent eating its own tail, this system creates a perpetual security loop.

### Key Features

- **🔴 Red Agent (Strix)**: Offensive security scanner that identifies vulnerabilities
- **🔵 Blue Agent (SysAdmin)**: Defensive agent that automatically patches vulnerabilities
- **⛓️ Blockchain Logger**: Immutable audit trail for insurance and compliance
- **📊 War Room Dashboard**: Real-time visualization of attack/defense cycles
- **🛡️ Dependency Whitelist**: Protection against AI slopsquatting attacks
- **🔒 Semantic State Locking**: Safe patching without system downtime

## 🏗️ Architecture

```mermaid
graph TB
    A[Red Agent - Strix] -->|Finds Vulnerability| B[Orchestrator]
    B -->|Triggers Analysis| C[Blue Agent - SysAdmin]
    C -->|Reads Code| D[Target Application]
    C -->|Generates Patch| E[LLM Patcher]
    E -->|Returns Fixed Code| C
    C -->|Applies Patch| D
    B -->|Logs Event| F[Blockchain]
    B -->|Broadcasts| G[Dashboard]
    F -->|Displays TX| G
```

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.11+, FastAPI, MCP Protocol |
| **Agents** | Strix (Red), MCP Framework (Blue), LangGraph (Orchestrator) |
| **Blockchain** | Solidity 0.8.20, Web3.py, Hardhat, Ganache |
| **Frontend** | Next.js 14, React, Tailwind CSS, WebSockets |
| **Infrastructure** | Docker Compose, OWASP Juice Shop |

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- OpenAI API Key (or Anthropic/Ollama)

### Setup

```bash
# Clone repository
git clone <your-repo-url> project-ouroboros
cd project-ouroboros

# Setup environment
cp .env.example .env
# Edit .env with your API keys

# Start infrastructure
docker-compose up -d

# Install Python dependencies
cd agents
pip install -r requirements.txt
cd ..

# Deploy smart contract
cd contracts
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network localhost
cd ..

# Install dashboard dependencies
cd dashboard
npm install
cd ..
```

### Run the System

```bash
# Terminal 1: Start orchestrator
cd agents
python orchestrator.py

# Terminal 2: Start dashboard
cd dashboard
npm run dev

# Terminal 3: Monitor logs
docker-compose logs -f
```

Open your browser to `http://localhost:3001` to view the War Room Dashboard.

## 📂 Project Structure

```
project-ouroboros/
├── agents/
│   ├── mcp_strix.py          # Red Agent - Vulnerability Scanner
│   ├── mcp_sysadmin.py       # Blue Agent - File System Tools
│   ├── mcp_blockchain.py     # Blockchain Logger
│   ├── orchestrator.py       # State Machine Coordinator
│   ├── llm_patcher.py        # AI Patch Generator
│   ├── config.py             # Configuration
│   └── requirements.txt      # Python Dependencies
├── contracts/
│   ├── contracts/
│   │   └── OuroborosLog.sol  # Smart Contract
│   ├── scripts/
│   │   └── deploy.js         # Deployment Script
│   ├── hardhat.config.js     # Hardhat Configuration
│   └── package.json          # Node Dependencies
├── dashboard/
│   ├── src/
│   │   ├── app/              # Next.js App Router
│   │   ├── components/       # React Components
│   │   └── lib/              # Utilities & Hooks
│   ├── package.json
│   └── tailwind.config.js
├── target-app-code/          # Mounted Juice Shop Volume
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🎬 Demo Script (5 minutes)

1. **Show Dashboard** - Green status, empty terminals
2. **Start Orchestrator** - Red Agent finds SQL injection
3. **Blockchain Log** - Attack logged to chain (immutable proof)
4. **Blue Agent Patches** - Code diff shows fix being applied
5. **Verification** - Patch logged to blockchain, system secured

## 🔐 Unique Value Propositions

### 1. Blockchain Audit Trail
Unlike database logs that can be deleted, every attack and patch is immutably recorded on-chain. Perfect for:
- Cyber insurance claims
- SOC 2 / ISO 27001 compliance
- Forensic investigation

### 2. AI Supply Chain Protection
Our **Dependency Whitelist** prevents "slopsquatting" - AI-generated malicious packages. Addresses 2024/2025's biggest threats:
- XZ Utils backdoor
- Polyfill.io supply chain attack

### 3. Semantic State Locking
The Blue Agent checks system health before applying patches, ensuring zero downtime.

## 📊 Market Opportunity

- Cybersecurity insurance market: **$10B (2024) → $30B (2027)**
- Companies need cryptographic proof of security for coverage
- Ouroboros provides blockchain-verified audit trails

## 🧪 Testing

```bash
# Test infrastructure
docker-compose up -d && curl http://localhost:3000

# Test smart contract
cd contracts && npx hardhat test

# Test Red Agent
python -c "from agents.mcp_strix import run_attack_simulation; print(run_attack_simulation('http://localhost:3000', 'quick'))"

# Test Blue Agent
python -c "from agents.mcp_sysadmin import verify_dependency; print(verify_dependency('malicious-package'))"

# End-to-end test
# 1. Start all Docker services
# 2. Deploy contract
# 3. Start orchestrator
# 4. Open dashboard
# 5. Verify full cycle completes
```

## 🤝 Contributing

This project was built for a hackathon. Contributions welcome!

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **Strix Security** - Offensive security framework
- **Model Context Protocol (MCP)** - Agent communication
- **OWASP Juice Shop** - Vulnerable test application
- **Hardhat** - Ethereum development environment

## 📞 Contact

For questions or demo requests, reach out to the team!

---

**Built with ❤️ in 48 hours for [Hackathon Name]**
