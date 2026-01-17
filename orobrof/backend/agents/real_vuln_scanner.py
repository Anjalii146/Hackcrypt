"""
Real Vulnerability Tester - Lightweight scanner for actual vulnerability detection
Tests for common web application vulnerabilities without relying on external tools
"""
import requests
import json
import time
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional

# Disable SSL warnings for testing
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class RealVulnScanner:
    """Lightweight vulnerability scanner that actually tests target URLs"""
    
    def __init__(self, target_url: str, timeout: int = 5):
        self.target_url = target_url if target_url.startswith('http') else f'http://{target_url}'
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'OuroborosScanner/1.0'
        })
    
    def scan(self, mode: str = "quick") -> List[Dict]:
        """
        Perform vulnerability scan on target
        
        Args:
            mode: 'quick' for basic tests, 'deep' for more thorough
            
        Returns:
            List of discovered vulnerabilities
        """
        vulnerabilities = []
        
        # Quick tests (run in quick mode)
        vulnerabilities.extend(self._test_sql_injection())
        vulnerabilities.extend(self._test_xss())
        vulnerabilities.extend(self._test_open_redirect())
        
        # Advanced tests (newly added)
        vulnerabilities.extend(self._check_ssti())
        vulnerabilities.extend(self._check_rce())
        
        if mode in ["deep", "full"]:
            # Additional tests for deep scans
            vulnerabilities.extend(self._test_path_traversal())
            vulnerabilities.extend(self._test_sensitive_files())
        
        return vulnerabilities if vulnerabilities else [self._generate_no_vuln_found()]

    def _check_ssti(self) -> List[Dict]:
        """Check for Server-Side Template Injection"""
        vulnerabilities = []
        payloads = ["{{7*7}}", "${7*7}", "<%= 7*7 %>", "{{7*'7'}}"]
        
        # Test endpoints (generic)
        endpoints = ["/?q=", "/search?q=", "/profile?name="]
        
        for endpoint in endpoints:
            for payload in payloads:
                try:
                    url = urljoin(self.target_url, endpoint + payload)
                    res = self.session.get(url, timeout=self.timeout, verify=False)
                    if "49" in res.text and "7*7" not in res.text:
                        return [{
                            "type": "SSTI",
                            "severity": "CRITICAL",
                            "location": endpoint,
                            "description": f"Server-Side Template Injection detected. Calculated '49' from payload '{payload}'.",
                            "real_scan": True
                        }]
                except: pass
        return []

    def _check_rce(self) -> List[Dict]:
        """Check for Remote Code Execution"""
        vulnerabilities = []
        payloads = ["; id", "| id", "`id`", "$(id)"]
        
        endpoints = ["/?cmd=", "/api/ping?ip=", "/shell?c="]
        
        for endpoint in endpoints:
            for payload in payloads:
                try:
                    url = urljoin(self.target_url, endpoint + payload)
                    res = self.session.get(url, timeout=self.timeout, verify=False)
                    if "uid=" in res.text and "gid=" in res.text:
                        return [{
                            "type": "RCE",
                            "severity": "CRITICAL",
                            "location": endpoint,
                            "description": f"Remote Code Execution confirmed. System command '{payload}' executed successfully.",
                            "real_scan": True
                        }]
                except: pass
        return []
    
    def _test_sql_injection(self) -> List[Dict]:
        """Test for SQL injection vulnerabilities"""
        payloads = [
            "' OR '1'='1",
            "' OR 1=1--",
            "admin' --",
            "1' UNION SELECT NULL--",
        ]
        
        test_endpoints = [
            "/rest/products/search?q=",
            "/api/Products/search?q=",
            "/search?q=",
            "/login?username=",
        ]
        
        for endpoint in test_endpoints:
            for payload in payloads:
                try:
                    url = urljoin(self.target_url, endpoint + payload)
                    response = self.session.get(url, timeout=self.timeout, verify=False)
                    
                    # Check for SQL error messages
                    error_indicators = [
                        'sql', 'mysql', 'sqlite', 'postgresql', 'oracle',
                        'syntax error', 'unexpected', 'warning', 'error in your sql'
                    ]
                    
                    response_lower = response.text.lower()
                    if any(indicator in response_lower for indicator in error_indicators):
                        return [{
                            'type': 'SQL_INJECTION',
                            'severity': 'CRITICAL',
                            'location': endpoint,
                            'description': f'SQL injection vulnerability detected',
                            'payload': payload,
                            'real_scan': True,
                            'status_code': response.status_code
                        }]
                    
                    # Check for successful bypass (unusual response)
                    if response.status_code == 200 and len(response.text) > 100:
                        return [{
                            'type': 'SQL_INJECTION',
                            'severity': 'HIGH',
                            'location': endpoint,
                            'description': 'Possible SQL injection - unfiltered input',
                            'payload': payload,
                            'real_scan': True,
                            'status_code': response.status_code
                        }]
                        
                except requests.exceptions.RequestException:
                    continue
        
        return []
    
    def _test_xss(self) -> List[Dict]:
        """Test for Cross-Site Scripting vulnerabilities"""
        payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "';alert(String.fromCharCode(88,83,83))//",
        ]
        
        test_endpoints = [
            "/search?q=",
            "/api/search?q=",
            "/?search=",
        ]
        
        for endpoint in test_endpoints:
            for payload in payloads:
                try:
                    url = urljoin(self.target_url, endpoint + payload)
                    response = self.session.get(url, timeout=self.timeout, verify=False)
                    
                    # Check if payload is reflected in response
                    if payload in response.text or payload.replace("'", '"') in response.text:
                        return [{
                            'type': 'XSS_REFLECTED',
                            'severity': 'HIGH',
                            'location': endpoint,
                            'description': 'Reflected XSS vulnerability detected',
                            'payload': payload,
                            'real_scan': True,
                            'status_code': response.status_code
                        }]
                        
                except requests.exceptions.RequestException:
                    continue
        
        return []
    
    def _test_open_redirect(self) -> List[Dict]:
        """Test for open redirect vulnerabilities"""
        payloads = [
            "http://evil.com",
            "//evil.com",
            "https://evil.com",
        ]
        
        test_endpoints = [
            "/redirect?url=",
            "/login?redirect=",
            "/goto?url=",
        ]
        
        for endpoint in test_endpoints:
            for payload in payloads:
                try:
                    url = urljoin(self.target_url, endpoint + payload)
                    response = self.session.get(url, timeout=self.timeout, allow_redirects=False, verify=False)
                    
                    # Check if redirecting to our payload
                    if response.status_code in [301, 302, 303, 307, 308]:
                        location = response.headers.get('Location', '')
                        if 'evil.com' in location:
                            return [{
                                'type': 'OPEN_REDIRECT',
                                'severity': 'MEDIUM',
                                'location': endpoint,
                                'description': 'Open redirect vulnerability detected',
                                'payload': payload,
                                'real_scan': True,
                                'redirect_to': location
                            }]
                            
                except requests.exceptions.RequestException:
                    continue
        
        return []
    
    def _test_path_traversal(self) -> List[Dict]:
        """Test for path traversal vulnerabilities"""
        payloads = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32\\config\\sam",
            "....//....//....//etc/passwd",
        ]
        
        test_endpoints = [
            "/download?file=",
            "/upload?filename=",
            "/files?path=",
        ]
        
        for endpoint in test_endpoints:
            for payload in payloads:
                try:
                    url = urljoin(self.target_url, endpoint + payload)
                    response = self.session.get(url, timeout=self.timeout, verify=False)
                    
                    # Check for typical file contents
                    if 'root:' in response.text or 'administrator' in response.text.lower():
                        return [{
                            'type': 'DIR_TRAVERSAL',
                            'severity': 'HIGH',
                            'location': endpoint,
                            'description': 'Directory traversal vulnerability detected',
                            'payload': payload,
                            'real_scan': True
                        }]
                        
                except requests.exceptions.RequestException:
                    continue
        
        return []
    
    def _test_sensitive_files(self) -> List[Dict]:
        """Test for exposed sensitive files"""
        sensitive_paths = [
            "/.git/config",
            "/.env",
            "/config.php",
            "/web.config",
            "/WEB-INF/web.xml",
            "/.DS_Store",
            "/backup.sql",
        ]
        
        for path in sensitive_paths:
            try:
                url = urljoin(self.target_url, path)
                response = self.session.get(url, timeout=self.timeout, verify=False)
                
                if response.status_code == 200 and len(response.text) > 10:
                    return [{
                        'type': 'INFO_DISCLOSURE',
                        'severity': 'MEDIUM',
                        'location': path,
                        'description': f'Sensitive file exposed: {path}',
                        'real_scan': True,
                        'file_size': len(response.text)
                    }]
                    
            except requests.exceptions.RequestException:
                continue
        
        return []
    
    def _generate_no_vuln_found(self) -> Dict:
        """Generate response when no vulnerabilities found"""
        return {
            'type': 'NO_VULNERABILITIES',
            'severity': 'INFO',
            'location': '/',
            'description': 'No critical vulnerabilities detected in quick scan',
            'real_scan': True,
            'scan_complete': True
        }


def test_real_scan(target_url: str, mode: str = "quick") -> str:
    """
    Main function to perform real vulnerability scan
    Compatible with existing mcp_strix interface
    """
    try:
        scanner = RealVulnScanner(target_url)
        vulnerabilities = scanner.scan(mode)
        
        # Return first vulnerability found (matches existing behavior)
        if vulnerabilities:
            vuln = vulnerabilities[0]
            vuln['timestamp'] = time.time()
            vuln['scan_mode'] = mode
            vuln['target'] = target_url
            return json.dumps(vuln, indent=2)
        
    except Exception as e:
        # Fallback to error response
        return json.dumps({
            'type': 'SCAN_ERROR',
            'severity': 'LOW',
            'location': '/',
            'description': f'Scan failed: {str(e)}',
            'real_scan': False,
            'error': True
        })


if __name__ == "__main__":
    # Test the scanner
    print("🔍 Real Vulnerability Scanner Test\n")
    
    # Test on localhost (Juice Shop if running)
    result = test_real_scan("http://localhost:3000", "quick")
    print(result)
