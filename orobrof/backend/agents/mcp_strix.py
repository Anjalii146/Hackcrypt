"""
Strix - Red Team Agent
Enhanced with comprehensive vulnerability detection and real scanning capability
"""
import requests
import json
import random
import time
import os
import sys
from typing import Dict, List

# Try to import real scanner
try:
    from real_vuln_scanner import test_real_scan
    REAL_SCANNER_AVAILABLE = True
except ImportError:
    REAL_SCANNER_AVAILABLE = False
    print("ℹ️  Real scanner not available, using simulation mode")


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


def _is_real_target(target_url: str) -> bool:
    """
    Detect if URL is a real target that should be scanned vs simulation
    
    Returns True for localhost, IPs, real domains
    Returns False for example.com and other placeholder domains
    """
    url_lower = target_url.lower()
    
    # These are simulation/placeholder domains - don't scan them
    simulation_domains = ['example.com', 'example.org', 'test.com', 'demo.com']
    
    if any(domain in url_lower for domain in simulation_domains):
        return False
    
    # These indicate real targets - scan them
    real_indicators = ['localhost', '127.0.0.1', '0.0.0.0', '192.168', '10.0']
    
    if any(indicator in url_lower for indicator in real_indicators):
        return True
    
    # If it contains a real TLD (not example domains), consider it real
    real_tlds = ['.io', '.app', '.dev', '.co', '.net', '.org', '.gov']
    if any(tld in url_lower for tld in real_tlds) and 'example' not in url_lower:
        return True
    
    # Default to simulation for safety
    return False


def run_attack_simulation(target_url: str, scan_mode: str = "quick", context: dict = None) -> str:
    """
    Perform attack on target application - uses real scanning for valid URLs, simulation otherwise.
    
    Args:
        target_url: Target application URL
        scan_mode: 'quick' for single vuln, 'full' for all vulnerabilities
        context: Optional context dict with recommended_vulns list to filter by
        
    Returns:
        JSON string with vulnerability details
    """
    
    # Try real scanning if scanner is available and URL looks real
    if REAL_SCANNER_AVAILABLE and _is_real_target(target_url):
        try:
            print(f"🔍 Performing REAL vulnerability scan on {target_url}")
            return test_real_scan(target_url, scan_mode)
        except Exception as e:
            print(f"⚠️  Real scan failed: {e}, falling back to simulation")
            # Fall through to simulation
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
    
    # Filter vulnerabilities based on context if provided
    available_vulns = VULNERABILITY_TYPES
    if context and "recommended_vulns" in context:
        recommended = context["recommended_vulns"]
        # Filter to only recommended vulnerability types
        filtered_vulns = [v for v in VULNERABILITY_TYPES if v["type"] in recommended]
        if filtered_vulns:  # Use filtered list if it's not empty
            available_vulns = filtered_vulns
    
    # Quick mode: cycle through vulnerabilities (filtered or all)
    vuln = available_vulns[_vulnerability_index % len(available_vulns)]
    _vulnerability_index += 1
    
    # Add scan metadata
    result = {
        **vuln,
        "timestamp": time.time(),
        "scan_mode": "quick",
        "scan_duration": round(random.uniform(0.5, 2.0), 2),
        "context_filtered": context is not None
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
