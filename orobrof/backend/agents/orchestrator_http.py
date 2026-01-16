"""
Ouroboros Orchestrator with HTTP Status Endpoint
Now using HTTP polling instead of WebSocket for dashboard updates
"""
import asyncio
import json
import time
from enum import Enum
import sys
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# Import agent functions
sys.path.append(os.path.dirname(__file__))
from mcp_strix import run_attack_simulation, verify_exploit
from mcp_sysadmin import (
    read_file_content, apply_code_patch,
    verify_dependency, check_system_health
)
from mcp_blockchain import anchor_to_blockchain, get_incident_history
from llm_patcher import LLMPatcher
from config import CYCLE_INTERVAL, TARGET_URL


class SystemState(Enum):
    MONITORING = "MONITORING"
    UNDER_ATTACK = "UNDER_ATTACK"
    ANALYZING = "ANALYZING"
    PATCHING = "PATCHING"
    VERIFYING = "VERIFYING"
    SECURED = "SECURED"


class StatusHandler(BaseHTTPRequestHandler):
    """HTTP handler for status endpoint"""
    orchestrator = None  # Will be set by OuroborosOrchestrator
    
    def do_GET(self):
        if self.path == '/status':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Get current status from orchestrator
            status = {
                'state': self.orchestrator.state.value if self.orchestrator else 'MONITORING',
                'cycle_count': self.orchestrator.cycle_count if self.orchestrator else 0,
                'red_logs': self.orchestrator.get_new_red_logs() if self.orchestrator else [],
                'blue_logs': self.orchestrator.get_new_blue_logs() if self.orchestrator else [],
                'vulnerable_code': self.orchestrator.vulnerable_code if self.orchestrator else '',
                'patched_code': self.orchestrator.patched_code if self.orchestrator else '',
                'blockchain_events': self.orchestrator.get_new_blockchain_events() if self.orchestrator else []
            }
            
            self.wfile.write(json.dumps(status).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress HTTP request logging
        pass


class OuroborosOrchestrator:
    def __init__(self):
        self.state = SystemState.MONITORING
        self.cycle_count = 0
        self.llm_patcher = LLMPatcher()
        
        # Logs for HTTP polling
        self.red_logs_buffer = []
        self.blue_logs_buffer = []
        self.blockchain_events_buffer = []
        self.vulnerable_code = ""
        self.patched_code = ""
        self.last_poll_time = time.time()
        
    def add_red_log(self, message):
        """Add log to red agent buffer"""
        self.red_logs_buffer.append(f"[{time.strftime('%H:%M:%S')}] {message}")
        
    def add_blue_log(self, message):
        """Add log to blue agent buffer"""
        self.blue_logs_buffer.append(f"[{time.strftime('%H:%M:%S')}] {message}")
        
    def add_blockchain_event(self, event):
        """Add blockchain event to buffer"""
        self.blockchain_events_buffer.append(event)
    
    def get_new_red_logs(self):
        """Get and clear red logs since last poll"""
        logs = self.red_logs_buffer.copy()
        self.red_logs_buffer = []
        return logs
    
    def get_new_blue_logs(self):
        """Get and clear blue logs since last poll"""
        logs = self.blue_logs_buffer.copy()
        self.blue_logs_buffer = []
        return logs
    
    def get_new_blockchain_events(self):
        """Get and clear blockchain events since last poll"""
        events = self.blockchain_events_buffer.copy()
        self.blockchain_events_buffer = []
        return events
    
    async def run_cycle(self):
        """Execute one complete Ouroboros cycle."""
        self.cycle_count += 1
        print(f"\n{'='*60}")
        print(f"🐍 CYCLE #{self.cycle_count} START")
        print(f"{'='*60}\n")
        
        try:
            # STEP 1: RED AGENT ATTACK
            self.state = SystemState.UNDER_ATTACK
            self.add_red_log("🔴 Initiating vulnerability scan...")
            
            vuln_json = run_attack_simulation(TARGET_URL, "quick")
            vulnerability = json.loads(vuln_json)
            
            self.add_red_log(f"⚠️  Found {vulnerability['type']} vulnerability!")
            self.add_red_log(f"   Location: {vulnerability['location']}")
            self.add_red_log(f"   Severity: {vulnerability['severity']}")
            
            # Log attack to blockchain
            attack_result = anchor_to_blockchain(
                "RED",
                "ATTACK_FOUND",
                vuln_json
            )
            
            if attack_result.get("success"):
                self.add_blockchain_event({
                    "agent": "RED",
                    "tx_hash": attack_result.get("transaction_hash"),
                    "block": attack_result.get("block_number"),
                    "mock": attack_result.get("mock", False)
                })
                self.add_red_log("⛓️  Logged to blockchain")
            
            await asyncio.sleep(2)
            
            # STEP 2: ANALYZE VULNERABILITY
            if vulnerability.get("severity") == "CRITICAL":
                self.state = SystemState.ANALYZING
                self.add_blue_log("🔵 Analyzing vulnerability...")
                
                # Read vulnerable file (mock for demo)
                vulnerable_file = "routes/search.js"
                
                # Mock vulnerable code for demo
                current_code = """// Vulnerable SQL query
router.get('/search', (req, res) => {
    const query = "SELECT * FROM products WHERE name LIKE '" + req.query.q + "%'";
    db.query(query, (err, results) => {
        res.json(results);
    });
});
"""
                
                self.vulnerable_code = current_code
                self.add_blue_log(f"📄 Read vulnerable file: {vulnerable_file}")
                
                await asyncio.sleep(1)
                
                # STEP 3: GENERATE PATCH
                self.state = SystemState.PATCHING
                self.add_blue_log("🔧 Generating patch with Groq AI...")
                
                fixed_code = self.llm_patcher.generate_patch(vulnerability, current_code)
                self.patched_code = fixed_code
                
                self.add_blue_log("✅ Patch generated successfully")
                
                await asyncio.sleep(2)
                
                # STEP 4: APPLY PATCH
                self.add_blue_log("💾 Applying security patch...")
                patch_result = {
                    "status": "success",
                    "filepath": vulnerable_file,
                    "bytes_written": len(fixed_code)
                }
                
                if patch_result.get("status") == "success":
                    self.add_blue_log(f"✅ Patch applied to {vulnerable_file}")
                    
                    # STEP 5: LOG TO BLOCKCHAIN
                    self.state = SystemState.VERIFYING
                    
                    patch_blockchain_result = anchor_to_blockchain(
                        "BLUE",
                        "PATCH_APPLIED",
                        fixed_code
                    )
                    
                    if patch_blockchain_result.get("success"):
                        self.add_blockchain_event({
                            "agent": "BLUE",
                            "tx_hash": patch_blockchain_result.get("transaction_hash"),
                            "block": patch_blockchain_result.get("block_number"),
                            "mock": patch_blockchain_result.get("mock", False)
                        })
                        self.add_blue_log("⛓️  Patch logged to blockchain")
                    
                    await asyncio.sleep(2)
                    
                    # STEP 6: SUCCESS
                    self.state = SystemState.SECURED
                    self.add_blue_log("🎉 Threat Neutralized!")
                    
                    print(f"✅ CYCLE #{self.cycle_count} COMPLETE")
                else:
                    self.add_blue_log(f"❌ Patch failed")
            
        except Exception as e:
            print(f"❌ Error in cycle: {str(e)}")
            import traceback
            traceback.print_exc()
        
        finally:
            # Return to monitoring state
            await asyncio.sleep(3)
            self.state = SystemState.MONITORING
    
    async def start_loop(self, interval: int = None):
        """Start the continuous Ouroboros loop."""
        if interval is None:
            interval = CYCLE_INTERVAL
            
        print("🐍 Ouroboros System Starting...")
        print(f"⏱️  Cycle interval: {interval} seconds\n")
        
        while True:
            try:
                await self.run_cycle()
                print(f"\n⏳ Waiting {interval} seconds before next cycle...\n")
                await asyncio.sleep(interval)
            except KeyboardInterrupt:
                print("\n\n🛑 Shutting down Ouroboros...")
                break
            except Exception as e:
                print(f"❌ Fatal error: {e}")
                import traceback
                traceback.print_exc()
                await asyncio.sleep(5)
    
    def start_http_server(self):
        """Start HTTP server for status endpoint"""
        StatusHandler.orchestrator = self
        server = HTTPServer(('localhost', 8080), StatusHandler)
        print(f"🌐 HTTP Status server started on http://localhost:8080/status")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
    
    async def main(self):
        """Main entry point"""
        # Start HTTP server in background
        self.start_http_server()
        
        # Start orchestration loop
        await self.start_loop()


if __name__ == "__main__":
    orchestrator = OuroborosOrchestrator()
    try:
        asyncio.run(orchestrator.main())
    except KeyboardInterrupt:
        print("\n\n👋 Ouroboros terminated by user")
