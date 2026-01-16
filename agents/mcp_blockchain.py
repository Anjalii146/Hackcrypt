"""
MCP Blockchain Logger - Web3 connector for immutable audit trails
"""
from mcp.server.fastmcp import FastMCP
from web3 import Web3
import json
import hashlib
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("BlockchainLogger")

# Initialize Web3
RPC_URL = os.getenv("BLOCKCHAIN_RPC_URL", "http://localhost:8545")
w3 = Web3(Web3.HTTPProvider(RPC_URL))

CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")

# Load contract ABI
import sys
from pathlib import Path

# Get the path to the contracts directory
CONTRACTS_DIR = Path(__file__).parent.parent / "contracts"
ABI_PATH = CONTRACTS_DIR / "artifacts" / "contracts" / "OuroborosLog.sol" / "OuroborosLog.json"

try:
    if CONTRACT_ADDRESS:
        with open(ABI_PATH) as f:
            contract_json = json.load(f)
            CONTRACT_ABI = contract_json["abi"]
        
        contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)
        account = w3.eth.account.from_key(PRIVATE_KEY)
        print(f"✅ Blockchain Logger initialized with contract: {CONTRACT_ADDRESS}")
    else:
        print("⚠️  Warning: CONTRACT_ADDRESS not set. Run deployment script first.")
        contract = None
except Exception as e:
    print(f"⚠️  Warning: Could not load contract ABI: {e}")
    contract = None


@mcp.tool()
def anchor_to_blockchain(agent_type: str, action: str, data: str) -> dict:
    """
    Logs a security event to the blockchain.
    
    Args:
        agent_type: "RED" or "BLUE"
        action: Type of action (e.g., "ATTACK_FOUND", "PATCH_APPLIED")
        data: The data to hash and log (vulnerability report or patch)
    
    Returns:
        Dictionary with transaction hash, block number, and gas used
    """
    # Use mock mode if blockchain not available or configured
    USE_MOCK = os.getenv("MOCK_BLOCKCHAIN", "false").lower() == "true" or contract is None
    
    # Hash the data
    data_hash = hashlib.sha256(data.encode()).hexdigest()
    
    print(f"🔗 BLOCKCHAIN: Logging {agent_type} action: {action}")
    print(f"   Data hash: {data_hash[:16]}...")
    
    if USE_MOCK:
        import random
        import time
        fake_tx_hash = "0x" + hashlib.sha256(str(time.time()).encode()).hexdigest()
        result = {
            "success": True,
            "transaction_hash": fake_tx_hash,
            "block_number": random.randint(1000, 9999),
            "gas_used": random.randint(50000, 100000),
            "data_hash": data_hash,
            "mock": True
        }
        print(f"   ⚠️  MOCK MODE: Transaction {fake_tx_hash[:10]}...")
        return result
    
    try:
        # Build transaction
        nonce = w3.eth.get_transaction_count(account.address)
        
        transaction = contract.functions.logEvent(
            agent_type,
            action,
            data_hash
        ).build_transaction({
            'from': account.address,
            'nonce': nonce,
            'gas': 200000,
            'gasPrice': w3.eth.gas_price
        })
        
        # Sign and send
        signed_txn = w3.eth.account.sign_transaction(transaction, PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        # Wait for receipt
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        result = {
            "success": True,
            "transaction_hash": tx_hash.hex(),
            "block_number": receipt['blockNumber'],
            "gas_used": receipt['gasUsed'],
            "data_hash": data_hash
        }
        
        print(f"   ✅ Transaction confirmed in block {receipt['blockNumber']}")
        print(f"   TX Hash: {tx_hash.hex()}")
        
        return result
        
    except Exception as e:
        print(f"   ❌ Error logging to chain: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def get_incident_history(count: int = 10) -> list:
    """Retrieves recent incidents from the blockchain."""
    if contract is None:
        return [{"error": "Contract not initialized"}]
    
    try:
        incidents = contract.functions.getRecentIncidents(count).call()
        return [
            {
                "agentType": inc[0],
                "action": inc[1],
                "dataHash": inc[2],
                "timestamp": inc[3],
                "reporter": inc[4]
            }
            for inc in incidents
        ]
    except Exception as e:
        return [{"error": str(e)}]


if __name__ == "__main__":
    mcp.run()
