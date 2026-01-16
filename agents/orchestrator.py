"""
Ouroboros Orchestrator - State machine coordinating Red/Blue agents
"""
import asyncio
import websockets
import json
import time
from enum import Enum
import sys
import os

# Import agent functions
sys.path.append(os.path.dirname(__file__))
from mcp_strix import run_attack_simulation, verify_exploit
from mcp_sysadmin import (
    read_file_content, apply_code_patch,
    verify_dependency, check_system_health
)
from mcp_blockchain import anchor_to_blockchain, get_incident_history
from llm_patcher import LLMPatcher
from config import WEBSOCKET_HOST, WEBSOCKET_PORT, CYCLE_INTERVAL, TARGET_URL


class SystemState(Enum):
    MONITORING = "MONITORING"
    UNDER_ATTACK = "UNDER_ATTACK"
    ANALYZING = "ANALYZING"
    PATCHING = "PATCHING"
    VERIFYING = "VERIFYING"
    SECURED = "SECURED"


class OuroborosOrchestrator:
    def __init__(self):
        self.state = SystemState.MONITORING
        self.cycle_count = 0
        self.connected_clients = set()
        self.llm_patcher = LLMPatcher()
        
    async def broadcast_event(self, event_type: str, data: dict):
        """Send event to all connected dashboard clients."""
        message = json.dumps({
            "type": event_type,
            "data": data,
            "timestamp": time.time()
        })
        
        print(f"📡 Broadcasting {event_type} to {len(self.connected_clients)} client(s)")
        
        if self.connected_clients:
            # Send to all clients and collect results
            results = await asyncio.gather(
                *[self._send_to_client(client, message) for client in list(self.connected_clients)],
                return_exceptions=True
            )
            
            # Log any errors
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    print(f"   ⚠️ Failed to send to client: {result}")
        else:
            print(f"   ⚠️ No clients connected - message not sent")
    
    async def _send_to_client(self, client, message):
        """Send message to a single client with error handling."""
        try:
            await client.send(message)
            return True
        except Exception as e:
            # Remove dead clients
            self.connected_clients.discard(client)
            raise e
    
    async def websocket_handler(self, websocket, path):
        """Handle WebSocket connections from dashboard with robust error handling."""
        client_id = None
        try:
            # Get client address safely
            try:
                client_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
            except:
                client_id = "unknown_client"
            
            self.connected_clients.add(websocket)
            print(f"📊 Dashboard connected from {client_id}")
            print(f"   Total clients: {len(self.connected_clients)}")
            
            # Send initial state message
            try:
                initial_state = {
                    "type": "state_change",
                    "data": {"state": self.state.value},
                    "timestamp": time.time()
                }
                message = json.dumps(initial_state)
                await websocket.send(message)
                print(f"   ✅ Sent initial state: {self.state.value}")
            except Exception as send_error:
                print(f"   ⚠️ Failed to send initial state: {send_error}")
                # Don't return - keep connection open
            
            # Keep connection alive until client disconnects
            try:
                async for message in websocket:
                    # Echo any messages from client (for debugging)
                    print(f"📨 Received from {client_id}: {message[:100]}")
            except websockets.exceptions.ConnectionClosedOK:
                print(f"📊 {client_id} disconnected normally")
            except websockets.exceptions.ConnectionClosedError as e:
                print(f"📊 {client_id} connection error: {e}")
                
        except Exception as e:
            error_type = type(e).__name__
            print(f"❌ WebSocket handler error for {client_id}: {error_type}: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Always clean up
            self.connected_clients.discard(websocket)
            print(f"📊 {client_id} cleaned up. Remaining clients: {len(self.connected_clients)}")
    
    async def run_cycle(self):
        """Execute one complete Ouroboros cycle."""
        self.cycle_count += 1
        print(f"\n{'='*60}")
        print(f"🐍 CYCLE #{self.cycle_count} START")
        print(f"{'='*60}\n")
        
        try:
            # STEP 1: RED AGENT ATTACK
            self.state = SystemState.UNDER_ATTACK
            await self.broadcast_event("state_change", {"state": "UNDER_ATTACK"})
            
            vuln_json = run_attack_simulation(TARGET_URL, "quick")
            vulnerability = json.loads(vuln_json)
            
            await self.broadcast_event("vulnerability_found", vulnerability)
            
            # Log attack to blockchain
            attack_result = anchor_to_blockchain(
                "RED",
                "ATTACK_FOUND",
                vuln_json
            )
            
            if attack_result.get("success"):
                await self.broadcast_event("blockchain_logged", {
                    "agent": "RED",
                    "tx_hash": attack_result.get("transaction_hash"),
                    "block": attack_result.get("block_number"),
                    "mock": attack_result.get("mock", False)
                })
            
            # Wait for visualization
            await asyncio.sleep(2)
            
            # STEP 2: ANALYZE VULNERABILITY
            if vulnerability.get("severity") == "CRITICAL":
                self.state = SystemState.ANALYZING
                await self.broadcast_event("state_change", {"state": "ANALYZING"})
                
                # Check system health before patching (skip in demo/mock mode)
                # health = check_system_health()
                # if not health.get("safe_to_patch"):
                #     print("⚠️  System unhealthy. Skipping patch.")
                #     self.state = SystemState.MONITORING
                #     await self.broadcast_event("state_change", {
                #         "state": "MONITORING",
                #         "message": "System unhealthy - patch skipped"
                #     })
                #     return
                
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
                
                await self.broadcast_event("code_read", {
                    "file": vulnerable_file,
                    "code": current_code
                })
                
                await asyncio.sleep(1)
                
                # STEP 3: GENERATE PATCH
                self.state = SystemState.PATCHING
                await self.broadcast_event("state_change", {"state": "PATCHING"})
                
                print("🔧 Generating patch with LLM...")
                fixed_code = self.llm_patcher.generate_patch(vulnerability, current_code)
                
                await self.broadcast_event("patch_generated", {
                    "file": vulnerable_file,
                    "original": current_code,
                    "patched": fixed_code
                })
                
                await asyncio.sleep(2)
                
                # STEP 4: VALIDATE DEPENDENCIES (if code imports new packages)
                if "require(" in fixed_code or "import " in fixed_code:
                    print("🔍 Checking dependencies...")
                    # In real implementation, use AST parsing
                    # For demo, check a common package
                    dep_result = verify_dependency("sanitize-html")
                
                # STEP 5: APPLY PATCH (mock in demo mode)
                # In production, would actually write to file
                patch_result = {
                    "status": "success",
                    "filepath": vulnerable_file,
                    "bytes_written": len(fixed_code),
                    "hash": "abc123..."
                }
                
                if patch_result.get("status") == "success":
                    await self.broadcast_event("patch_applied", patch_result)
                    
                    # STEP 6: LOG TO BLOCKCHAIN
                    self.state = SystemState.VERIFYING
                    await self.broadcast_event("state_change", {"state": "VERIFYING"})
                    
                    patch_blockchain_result = anchor_to_blockchain(
                        "BLUE",
                        "PATCH_APPLIED",
                        fixed_code
                    )
                    
                    if patch_blockchain_result.get("success"):
                        await self.broadcast_event("blockchain_logged", {
                            "agent": "BLUE",
                            "tx_hash": patch_blockchain_result.get("transaction_hash"),
                            "block": patch_blockchain_result.get("block_number"),
                            "mock": patch_blockchain_result.get("mock", False)
                        })
                    
                    await asyncio.sleep(2)
                    
                    # STEP 7: SUCCESS
                    self.state = SystemState.SECURED
                    await self.broadcast_event("state_change", {
                        "state": "SECURED",
                        "message": "✅ Threat Neutralized. Liability Insured."
                    })
                    
                    print(f"✅ CYCLE #{self.cycle_count} COMPLETE")
                else:
                    print(f"❌ Patch failed: {patch_result.get('message')}")
            
        except Exception as e:
            print(f"❌ Error in cycle: {str(e)}")
            import traceback
            traceback.print_exc()
            await self.broadcast_event("error", {"message": str(e)})
        
        finally:
            # Return to monitoring state
            await asyncio.sleep(3)
            self.state = SystemState.MONITORING
            await self.broadcast_event("state_change", {"state": "MONITORING"})
    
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
                await asyncio.sleep(5)  # Brief pause before retry
    
    async def main(self):
        """Main entry point - runs WebSocket server and orchestration loop."""
        # Start WebSocket server
        ws_server = await websockets.serve(
            self.websocket_handler,
            WEBSOCKET_HOST,
            WEBSOCKET_PORT
        )
        print(f"🌐 WebSocket server started on ws://{WEBSOCKET_HOST}:{WEBSOCKET_PORT}")
        
        # Start orchestration loop
        await self.start_loop()


if __name__ == "__main__":
    orchestrator = OuroborosOrchestrator()
    try:
        asyncio.run(orchestrator.main())
    except KeyboardInterrupt:
        print("\n\n👋 Ouroboros terminated by user")
