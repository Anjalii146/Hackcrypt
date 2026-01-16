"""
Configuration for Ouroboros agents
"""
import os
from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
SANDBOX_DIR = PROJECT_ROOT / "target-app-code"
CONTRACTS_DIR = PROJECT_ROOT / "contracts"

# Target application
TARGET_URL = os.getenv("TARGET_URL", "http://localhost:3000")

# Blockchain
BLOCKCHAIN_RPC_URL = os.getenv("BLOCKCHAIN_RPC_URL", "http://localhost:8545")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS", "")
PRIVATE_KEY = os.getenv("PRIVATE_KEY", "")

# WebSocket
WEBSOCKET_HOST = "localhost"
WEBSOCKET_PORT = int(os.getenv("WEBSOCKET_PORT", 8080))

# Agent behavior
SCAN_MODE = os.getenv("STRIX_SCAN_MODE", "quick")  # 'quick' or 'full'
MOCK_BLOCKCHAIN = os.getenv("MOCK_BLOCKCHAIN", "false").lower() == "true"
CYCLE_INTERVAL = int(os.getenv("CYCLE_INTERVAL", 30))  # seconds

# LLM
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

print("🔧 Ouroboros Configuration Loaded:")
print(f"   Target: {TARGET_URL}")
print(f"   Blockchain: {BLOCKCHAIN_RPC_URL}")
print(f"   WebSocket: ws://{WEBSOCKET_HOST}:{WEBSOCKET_PORT}")
print(f"   Scan Mode: {SCAN_MODE}")
print(f"   Mock Blockchain: {MOCK_BLOCKCHAIN}")
print(f"   LLM Provider: {LLM_PROVIDER}")
