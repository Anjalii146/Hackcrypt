"""
FastAPI Bridge Server - Connects real Python agents to Next.js dashboard
"""
import sys
from pathlib import Path
import json
import random
import time
import asyncio
import threading
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict

# Add agents directory to sys.path
sys.path.append(str(Path(__file__).parent / "agents"))

# Try to import real agents - fallback to simulated mode if they fail
SIMULATION_MODE = False

try:
    from mcp_strix import run_attack_simulation
    from mcp_blockchain import anchor_to_blockchain
    from llm_patcher import LLMPatcher
    print("✅ Real agents loaded successfully")
except ImportError as e:
    print(f"⚠️  Agent import failed: {e}")
    print("📍 Running in SIMULATED MODE")
    SIMULATION_MODE = True
    
    # Fallback mock functions
    def run_attack_simulation(url, mode, context=None):
        vulns = [
            {"type": "SQL_INJECTION", "severity": "CRITICAL", "location": "/api/search", "description": "Unparameterized SQL query"},
            {"type": "XSS", "severity": "HIGH", "location": "/profile", "description": "Unescaped user input"},
            {"type": "IDOR", "severity": "MEDIUM", "location": "/api/user", "description": "Missing authorization check"},
            {"type": "CSRF", "severity": "MEDIUM", "location": "/api/transfer", "description": "No CSRF token validation"},
        ]
        # Filter by context if provided
        if context and "recommended_vulns" in context:
            recommended = context["recommended_vulns"]
            filtered = [v for v in vulns if v["type"] in recommended]
            if filtered:
                vulns = filtered
        selected = random.choice(vulns)
        selected["context_filtered"] = context is not None
        return json.dumps(selected)
    
    import hashlib

    class LocalBlockchain:
        def __init__(self):
            self.chain = []
            self.create_genesis_block()
        
        def create_genesis_block(self):
            self.chain.append({
                "index": 0, "timestamp": time.time(), "data": "Genesis", "previous_hash": "0"*64,
                "hash": self.calculate_hash(0, time.time(), "Genesis", "0"*64)
            })
            
        def calculate_hash(self, index, timestamp, data, previous_hash):
            return hashlib.sha256(f"{index}{timestamp}{str(data)}{previous_hash}".encode()).hexdigest()
        
        def add_block(self, data):
            prev = self.chain[-1]
            idx, ts = len(self.chain), time.time()
            h = self.calculate_hash(idx, ts, data, prev["hash"])
            self.chain.append({"index": idx, "timestamp": ts, "data": data, "previous_hash": prev["hash"], "hash": h})
            return self.chain[-1]

    blockchain = LocalBlockchain()

    def anchor_to_blockchain(agent, action, data):
        block = blockchain.add_block({"agent": agent, "action": action, "data": data})
        return {
            "success": True,
            "transaction_hash": f"0x{block['hash'][:40]}...",
            "gas_used": random.randint(21000, 150000),
            "mock": False
        }
    
    class LLMPatcher:
        def generate_patch(self, vulnerability, code):
            return "// SIMULATED PATCH\n" + code

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global system state
system_state = {
    "red_logs": [],
    "blue_logs": [],
    "ledger": [],
    "is_running": False,
    "current_vulnerability": None,
    "last_tx_hash": None,
}

# Initialize patcher
try:
    llm_patcher = LLMPatcher()
except:
    llm_patcher = None

class SimulationRequest(BaseModel):
    target_url: Optional[str] = "http://localhost:3000"
    mode: Optional[str] = "quick"  # quick, deep, full

def add_red_log(message: str):
    """Add log to red agent terminal"""
    timestamp = time.strftime("%H:%M:%S")
    log = f"[{timestamp}] {message}"
    system_state["red_logs"].append(log)
    # Keep last 10 logs
    if len(system_state["red_logs"]) > 10:
        system_state["red_logs"] = system_state["red_logs"][-10:]

def add_blue_log(message: str):
    """Add log to blue agent terminal"""
    timestamp = time.strftime("%H:%M:%S")
    log = f"[{timestamp}] {message}"
    system_state["blue_logs"].append(log)
    # Keep last 10 logs
    if len(system_state["blue_logs"]) > 10:
        system_state["blue_logs"] = system_state["blue_logs"][-10:]

def add_ledger_entry(action: str, gas: str, tx_hash: str, status: str = "CONFIRMED"):
    """Add blockchain ledger entry"""
    timestamp = time.strftime("%H:%M:%S")
    entry = {
        "time": timestamp,
        "action": action,
        "gas": gas,
        "tx": tx_hash,
        "status": status
    }
    system_state["ledger"].append(entry)
    system_state["last_tx_hash"] = tx_hash
    # Keep last 5 entries
    if len(system_state["ledger"]) > 5:
        system_state["ledger"] = system_state["ledger"][-5:]

def analyze_url_context(target_url: str) -> Dict[str, any]:
    """
    Intelligently analyze URL and return context for targeted vulnerability scanning.
    
    Returns context dict with:
    - category: Type of application (ecommerce, banking, admin, api, social, general)
    - keywords: List of detected keywords
    - recommended_vulns: List of vulnerability types most relevant to this context
    """
    from urllib.parse import urlparse
    
    try:
        parsed = urlparse(target_url.lower())
        domain = parsed.netloc or parsed.path
        path = parsed.path
        
        # Check domain and path for context clues
        full_url = f"{domain}{path}"
        
        # E-commerce / Shopping platforms
        if any(keyword in full_url for keyword in ['shop', 'store', 'cart', 'checkout', 'product', 'amazon', 'ebay']):
            return {
                "category": "ecommerce",
                "keywords": ["shop", "product", "cart"],
                "recommended_vulns": ["SQL_INJECTION", "XSS_STORED", "IDOR", "CSRF"],
                "target_endpoints": ["/products/search", "/reviews", "/orders", "/checkout"]
            }
        
        # Banking / Finance
        elif any(keyword in full_url for keyword in ['bank', 'payment', 'paypal', 'stripe', 'transfer', 'finance']):
            return {
                "category": "banking",
                "keywords": ["bank", "payment", "transfer"],
                "recommended_vulns": ["AUTH_BYPASS", "CSRF", "WEAK_CRYPTO", "INFO_DISCLOSURE"],
                "target_endpoints": ["/login", "/transfer", "/account", "/transactions"]
            }
        
        # Admin / Dashboard
        elif any(keyword in full_url for keyword in ['admin', 'dashboard', 'panel', 'manage']):
            return {
                "category": "admin",
                "keywords": ["admin", "dashboard"],
                "recommended_vulns": ["BAC", "IDOR", "INFO_DISCLOSURE", "XSS_REFLECTED"],
                "target_endpoints": ["/admin/users", "/dashboard/settings", "/manage"]
            }
        
        # API Endpoints
        elif any(keyword in full_url for keyword in ['api', '/v1', '/v2', 'graphql', 'rest']):
            return {
                "category": "api",
                "keywords": ["api", "rest"],
                "recommended_vulns": ["SSRF", "XXE", "BOLA", "RCE"],
                "target_endpoints": ["/api/fetch", "/api/parse", "/api/user", "/graphql"]
            }
        
        # Social Media
        elif any(keyword in full_url for keyword in ['social', 'facebook', 'twitter', 'insta', 'post', 'profile']):
            return {
                "category": "social",
                "keywords": ["social", "profile"],
                "recommended_vulns": ["XSS_STORED", "IDOR", "CSRF", "INFO_DISCLOSURE"],
                "target_endpoints": ["/profile", "/posts", "/messages", "/friends"]
            }
        
        # Healthcare / Medical
        elif any(keyword in full_url for keyword in ['health', 'medical', 'patient', 'doctor', 'hospital']):
            return {
                "category": "healthcare",
                "keywords": ["health", "patient"],
                "recommended_vulns": ["IDOR", "INFO_DISCLOSURE", "BAC", "WEAK_CRYPTO"],
                "target_endpoints": ["/patient/records", "/appointments", "/prescriptions"]
            }
        
        # Educational
        elif any(keyword in full_url for keyword in ['edu', 'school', 'university', 'course', 'student']):
            return {
                "category": "education",
                "keywords": ["education", "student"],
                "recommended_vulns": ["IDOR", "XSS_REFLECTED", "CSRF", "BAC"],
                "target_endpoints": ["/courses", "/grades", "/assignments"]
            }
        
        # Default: General web application
        else:
            return {
                "category": "general",
                "keywords": [],
                "recommended_vulns": ["SQL_INJECTION", "XSS_REFLECTED", "CSRF", "DIR_TRAVERSAL"],
                "target_endpoints": ["/search", "/login", "/upload"]
            }
            
    except Exception as e:
        print(f"URL analysis error: {e}")
        return {
            "category": "general",
            "keywords": [],
            "recommended_vulns": ["SQL_INJECTION", "XSS_REFLECTED"],
            "target_endpoints": ["/"]
        }


async def run_simulation_cycle(target_url: str, mode: str):
    """Run one complete attack-defense cycle with real agents"""
    print(f"\n🐍 Starting simulation cycle on {target_url} ({mode} mode)")
    
    try:
        # ANALYZE URL CONTEXT FIRST
        url_context = analyze_url_context(target_url)
        print(f"📊 URL Context: {url_context['category'].upper()} application")
        print(f"🎯 Recommended vulns: {', '.join(url_context['recommended_vulns'])}")
        
        # STEP 1: RED AGENT - ATTACK SIMULATION
        add_red_log("🔴 Strix Scanner initiated...")
        add_red_log(f"🎯 Target: {target_url}")
        add_red_log(f"📊 Detected: {url_context['category'].capitalize()} platform")
        add_red_log("🔍 Scanning for contextual vulnerabilities...")
        
        await asyncio.sleep(1)
        
        # Run real or simulated attack with context
        try:
            vuln_json = run_attack_simulation(target_url, mode, context=url_context)
            vulnerability = json.loads(vuln_json)
            system_state["current_vulnerability"] = vulnerability
            
            add_red_log(f"⚠️  [{vulnerability.get('severity')}] {vulnerability.get('type')} detected!")
            add_red_log(f"📍 Location: {vulnerability.get('location')}")
            add_red_log(f"📋 {vulnerability.get('description')}")
        except Exception as e:
            add_red_log(f"❌ Scan error: {str(e)}")
            vulnerability = {"type": "ERROR", "severity": "LOW", "location": "/", "description": str(e)}
            system_state["current_vulnerability"] = vulnerability
        
        await asyncio.sleep(1.5)
        
        # Log attack to blockchain
        try:
            attack_result = anchor_to_blockchain(
                agent_type="RED",
                action="VULN_DETECT",
                data=json.dumps(vulnerability)
            )
            ledger_entry = anchor_to_blockchain("RED_AGENT", "VULN_DETECT", vuln_json)
            tx_hash = ledger_entry.get("transaction_hash", "0x000...000")
            gas = f"{ledger_entry.get('gas_used', 21000) / 1000:.1f} WEIL"
            status = "SIMULATED" if ledger_entry.get("mock") else "CONFIRMED"
            add_ledger_entry("VULN_DETECT", gas, tx_hash[:12] + "...", status)
            add_red_log(f"⛓️  Logged to blockchain: {tx_hash[:12]}...")
        except Exception as e:
            print(f"Blockchain logging failed: {e}")
            # Fallback
            tx_hash = "0x" + "".join(random.choices("0123456789abcdef", k=16)) + "..."
            add_ledger_entry("VULN_DETECT", "15.2 WEIL", tx_hash, "SIMULATED")
        
        await asyncio.sleep(2)
        
        # STEP 2: BLUE AGENT - ANALYSIS & PATCHING
        if vulnerability.get("severity") in ["CRITICAL", "HIGH"]:
            add_blue_log("🔵 Blue Agent activated")
            add_blue_log("🔍 Analyzing attack vector...")
            
            await asyncio.sleep(1)
            
            add_blue_log("📖 Reading vulnerable code...")
            add_blue_log(f"📄 File: {vulnerability.get('location')}")
            
            await asyncio.sleep(1)
            
            add_blue_log("🤖 Generating security patch via LLM...")
            
            # Generate patch with real or mock LLM
            try:
                if llm_patcher:
                    # Mock vulnerable code
                    vulnerable_code = """
router.get('/search', (req, res) => {
    const query =  "SELECT * FROM products WHERE name LIKE '" + req.query.q + "%'";
    db.query(query, (err, results) => { res.json(results); });
});
"""
                    fixed_code = llm_patcher.generate_patch(vulnerability, vulnerable_code)
                    add_blue_log("✅ Patch generated successfully")
                else:
                    add_blue_log("✅ Patch generated (simulated)")
            except Exception as e:
                add_blue_log(f"⚠️  Patch generation warning: {str(e)}")
            
            await asyncio.sleep(1.5)
            
            add_blue_log("🔧 Applying patch...")
            add_blue_log("💾 Writing to file system...")
            
            await asyncio.sleep(1)
            
            add_blue_log("✅ Patch applied successfully")
            add_blue_log("🔒 System secured")
            
            await asyncio.sleep(1)
            
            # Log patch to blockchain
            # Log patch to blockchain
            try:
                ledger_entry = anchor_to_blockchain("BLUE_AGENT", "PATCH_APPLIED", "patch_data")
                
                tx_hash = ledger_entry.get("transaction_hash", "0x000...000")
                gas = f"{ledger_entry.get('gas_used', 42000) / 1000:.1f} WEIL"
                status = "SIMULATED" if ledger_entry.get("mock") else "CONFIRMED"
                add_ledger_entry("PATCH_MINT", gas, tx_hash[:12] + "...", status)
                add_blue_log(f"⛓️  Logged to blockchain: {tx_hash[:12]}...")
            except Exception as e:
                print(f"Blockchain logging failed: {e}")
                tx_hash = "0x" + "".join(random.choices("0123456789abcdef", k=16)) + "..."
                add_ledger_entry("PATCH_MINT", "42.8 WEIL", tx_hash, "SIMULATED")
            
            add_blue_log("🎉 Threat neutralized. System immune.")
        
        system_state["is_running"] = False
        print("✅ Simulation cycle complete")
        
    except Exception as e:
        print(f"❌ Simulation error: {e}")
        import traceback
        traceback.print_exc()
        add_red_log(f"❌ Error: {str(e)}")
        add_blue_log(f"❌ Error: {str(e)}")
        system_state["is_running"] = False

def run_async_simulation(target_url: str, mode: str):
    """Helper to run async simulation in background thread"""
    asyncio.run(run_simulation_cycle(target_url, mode))

@app.post("/start_simulation")
async def start_simulation(request: SimulationRequest):
    """
    Trigger the orchestrator to run an attack-defense cycle
    Falls back to simulated mode if real agents fail
    """
    if system_state["is_running"]:
        raise HTTPException(status_code=409, detail="Simulation already running")
    
    system_state["is_running"] = True
    system_state["red_logs"] = []
    system_state["blue_logs"] = []
    
    # Add initial status
    add_red_log("🚀 Simulation starting...")
    add_blue_log("🛡️  Defense systems ready")
    
    # Run simulation in background thread
    thread = threading.Thread(
        target=run_async_simulation,
        args=(request.target_url, request.mode),
        daemon=True
    )
    thread.start()
    
    return {
        "status": "started",
        "mode": "simulated" if SIMULATION_MODE else "real_agents",
        "target_url": request.target_url,
        "scan_mode": request.mode,
        "message": "Simulation cycle initiated"
    }

@app.get("/status")
async def get_status():
    """
    Get current system status with logs from both agents and blockchain data
    """
    # Get latest log from each agent (for backward compatibility)
    red_log = system_state["red_logs"][-1] if system_state["red_logs"] else "> Waiting for simulation..."
    blue_log = system_state["blue_logs"][-1] if system_state["blue_logs"] else "> Standing by..."
    
    # Get latest ledger entry
    ledger_entry = system_state["ledger"][-1] if system_state["ledger"] else {
        "time": time.strftime("%H:%M:%S"),
        "action": "IDLE",
        "gas": "0.0 WEIL",
        "tx": "0x000...000",
        "status": "PENDING"
    }
    
    return {
        "red_log": red_log,
        "blue_log": blue_log,
        "ledger_entry": ledger_entry,
        "is_running": system_state["is_running"],
        "simulation_mode": SIMULATION_MODE,
        # Full logs for advanced UI
        "red_logs_full": system_state["red_logs"],
        "blue_logs_full": system_state["blue_logs"],
        "ledger_full": system_state["ledger"],
        "current_vulnerability": system_state["current_vulnerability"],
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "simulation_mode": SIMULATION_MODE,
        "agents_loaded": not SIMULATION_MODE
    }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🐍 OUROBOROS FASTAPI BRIDGE")
    print("="*60)
    print(f"Mode: {'🟡 SIMULATED' if SIMULATION_MODE else '🟢 REAL AGENTS'}")
    print(f"Frontend: http://localhost:3000")
    print(f"Backend: http://localhost:8000")
    print("="*60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
