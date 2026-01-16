"""
Strix - Red Team Agent
Enhanced with comprehensive vulnerability detection
"""
import requests
import json
import random
import time
from typing import Dict, List


# Comprehensive vulnerability database
VULNERABILITY_TYPES = [
    {
        "type": "SQL_INJECTION",
        "location": "/rest/products/search",
        "severity": "CRITICAL",
        "payload": "1' OR '1'='1",
        "description": "Unparameterized SQL query allows data exfiltration",
        "cve": "CWE-89",
        "exploitable": True
    },
    {
        "type": "XSS_REFLECTED",
        "location": "/search",
        "severity": "HIGH",
        "payload": "<script>alert('XSS')</script>",
        "description": "User input not sanitized, reflected XSS vulnerability",
        "cve": "CWE-79",
        "exploitable": True
    },
    {
        "type": "XSS_STORED",
        "location": "/profile/comment",
        "severity": "CRITICAL",
        "payload": "<img src=x onerror=alert('Stored XSS')>",
        "description": "Persistent XSS in user comments",
        "cve": "CWE-79",
        "exploitable": True
    },
    {
        "type": "SSTI",
        "location": "/template/render",
        "severity": "CRITICAL",
        "payload": "{{7*7}}",
        "description": "Server-Side Template Injection allows RCE",
        "cve": "CWE-1336",
        "exploitable": True
    },
    {
        "type": "RCE",
        "location": "/api/exec",
        "severity": "CRITICAL",
        "payload": "; cat /etc/passwd",
        "description": "Command injection via unsafe exec() call",
        "cve": "CWE-78",
        "exploitable": True
    },
    {
        "type": "IDOR",
        "location": "/api/user/{id}",
        "severity": "HIGH",
        "payload": "id=1337",
        "description": "Insecure Direct Object Reference - no auth check",
        "cve": "CWE-639",
        "exploitable": True
    },
    {
        "type": "BAC",
        "location": "/admin/users",
        "severity": "HIGH",
        "payload": "role=admin",
        "description": "Broken Access Control - privilege escalation possible",
        "cve": "CWE-284",
        "exploitable": True
    },
    {
        "type": "BOLA",
        "location": "/api/orders/{order_id}",
        "severity": "HIGH",
        "payload": "order_id=*",
        "description": "Broken Object Level Authorization",
        "cve": "CWE-639",
        "exploitable": True
    },
    {
        "type": "SSRF",
        "location": "/api/fetch",
        "severity": "HIGH",
        "payload": "url=http://169.254.169.254/latest/meta-data/",
        "description": "Server-Side Request Forgery to internal services",
        "cve": "CWE-918",
        "exploitable": True
    },
    {
        "type": "XXE",
        "location": "/api/xml/parse",
        "severity": "HIGH",
        "payload": "<!DOCTYPE foo [<!ENTITY xxe SYSTEM 'file:///etc/passwd'>]>",
        "description": "XML External Entity injection",
        "cve": "CWE-611",
        "exploitable": True
    },
    {
        "type": "DIR_TRAVERSAL",
        "location": "/files/download",
        "severity": "HIGH",
        "payload": "../../../etc/passwd",
        "description": "Path traversal allows arbitrary file read",
        "cve": "CWE-22",
        "exploitable": True
    },
    {
        "type": "CSRF",
        "location": "/api/transfer",
        "severity": "MEDIUM",
        "payload": "<form action='/api/transfer'>...",
        "description": "No CSRF token validation",
        "cve": "CWE-352",
        "exploitable": True
    },
    {
        "type": "AUTH_BYPASS",
        "location": "/login",
        "severity": "CRITICAL",
        "payload": "admin' --",
        "description": "Authentication bypass via SQL comment",
        "cve": "CWE-287",
        "exploitable": True
    },
    {
        "type": "WEAK_CRYPTO",
        "location": "/api/encrypt",
        "severity": "MEDIUM",
        "payload": "MD5 hash detected",
        "description": "Weak cryptographic algorithm (MD5) in use",
        "cve": "CWE-327",
        "exploitable": False
    },
    {
        "type": "INFO_DISCLOSURE",
        "location": "/debug",
        "severity": "MEDIUM",
        "payload": "GET /debug/vars",
        "description": "Debug endpoint exposes sensitive information",
        "cve": "CWE-200",
        "exploitable": True
    }
]


# Vulnerability cycle counter
_vulnerability_index = 0


def run_attack_simulation(target_url: str, scan_mode: str = "quick") -> str:
    """
    Simulate attack on target application.
    Now cycles through multiple vulnerability types.
    
    Args:
        target_url: Target application URL
        scan_mode: 'quick' for single vuln, 'full' for all vulnerabilities
        
    Returns:
        JSON string with vulnerability details
    """
    global _vulnerability_index
    
    if scan_mode == "full":
        # Return all vulnerabilities
        results = {
            "scan_type": "FULL_SCAN",
            "vulnerabilities_found": len(VULNERABILITY_TYPES),
            "vulnerabilities": VULNERABILITY_TYPES,
            "timestamp": time.time()
        }
        return json.dumps(results, indent=2)
    
    # Quick mode: cycle through vulnerabilities
    vuln = VULNERABILITY_TYPES[_vulnerability_index % len(VULNERABILITY_TYPES)]
    _vulnerability_index += 1
    
    # Add scan metadata
    result = {
        **vuln,
        "timestamp": time.time(),
        "scan_mode": "quick",
        "scan_duration": round(random.uniform(0.5, 2.0), 2)
    }
    
    return json.dumps(result, indent=2)


def verify_exploit(vulnerability: dict) -> dict:
    """
    Verify if vulnerability is exploitable.
    
    Args:
        vulnerability: Vulnerability details
        
    Returns:
        Verification result
    """
    # Simulate exploitation attempt
    time.sleep(0.5)
    
    if vulnerability.get("exploitable", False):
        return {
            "status": "EXPLOITABLE",
            "message": f"{vulnerability['type']} successfully exploited",
            "impact": "HIGH",
            "proof_of_concept": vulnerability.get("payload", "N/A")
        }
    else:
        return {
            "status": "NOT_EXPLOITABLE",
            "message": f"{vulnerability['type']} requires additional conditions",
            "impact": "MEDIUM"
        }


def get_vulnerability_stats() -> dict:
    """Get statistics about vulnerability database"""
    return {
        "total_vulnerabilities": len(VULNERABILITY_TYPES),
        "critical": len([v for v in VULNERABILITY_TYPES if v["severity"] == "CRITICAL"]),
        "high": len([v for v in VULNERABILITY_TYPES if v["severity"] == "HIGH"]),
        "medium": len([v for v in VULNERABILITY_TYPES if v["severity"] == "MEDIUM"]),
        "types": list(set(v["type"] for v in VULNERABILITY_TYPES))
    }


def reset_vulnerability_index():
    """Reset the vulnerability rotation"""
    global _vulnerability_index
    _vulnerability_index = 0


if __name__ == "__main__":
    # Test the enhanced Red Agent
    print("🔴 Strix - Enhanced Red Agent")
    print("=" * 60)
    
    stats = get_vulnerability_stats()
    print(f"\n📊 Vulnerability Database:")
    print(f"   Total: {stats['total_vulnerabilities']}")
    print(f"   Critical: {stats['critical']}")
    print(f"   High: {stats['high']}")
    print(f"   Medium: {stats['medium']}")
    
    print(f"\n🎯 Running Quick Scans (cycling through vulnerabilities):\n")
    for i in range(3):
        result = json.loads(run_attack_simulation("http://localhost:3000", "quick"))
        print(f"{i+1}. {result['type']} - {result['severity']}")
        print(f"   Location: {result['location']}")
        print(f"   Payload: {result['payload'][:50]}...")
        print()
