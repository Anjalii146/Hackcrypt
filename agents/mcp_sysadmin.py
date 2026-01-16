"""
MCP Blue Agent - System Administrator with file operations
"""
from mcp.server.fastmcp import FastMCP
import os
import json
import hashlib
import time
import requests
from pathlib import Path

mcp = FastMCP("BlueAgent-SysAdmin")

SANDBOX_DIR = Path("./target-app-code").resolve()
TRUSTED_PACKAGES = [
    "flask", "sqlalchemy", "react", "express", "lodash",
    "axios", "dotenv", "bcrypt", "jsonwebtoken", "body-parser",
    "cors", "helmet", "mysql", "pg", "sequelize"
]


def sanitize_path(filepath: str) -> Path:
    """Prevent directory traversal attacks."""
    requested = (SANDBOX_DIR / filepath.lstrip("./")).resolve()
    if not str(requested).startswith(str(SANDBOX_DIR)):
        raise ValueError(f"Access denied: {filepath} is outside sandbox")
    return requested


@mcp.tool()
def read_file_content(filepath: str) -> str:
    """
    Reads code from the target application.
    
    Args:
        filepath: Path to file relative to sandbox directory
    
    Returns:
        File content as string
    """
    try:
        safe_path = sanitize_path(filepath)
        with open(safe_path, "r", encoding="utf-8") as f:
            content = f.read()
        print(f"🔵 BLUE AGENT: Read {len(content)} bytes from {filepath}")
        return content
    except Exception as e:
        error_msg = f"Error reading file: {str(e)}"
        print(f"   ❌ {error_msg}")
        return error_msg


@mcp.tool()
def apply_code_patch(filepath: str, code: str, create_backup: bool = True) -> str:
    """
    Overwrites a file with patched code.
    
    Args:
        filepath: Path to file relative to sandbox directory
        code: New code content
        create_backup: Whether to backup original file
    
    Returns:
        JSON string with operation result
    """
    try:
        safe_path = sanitize_path(filepath)
        
        # Create backup
        if create_backup and safe_path.exists():
            backup_path = safe_path.with_suffix(safe_path.suffix + ".backup")
            if safe_path.is_file():
                import shutil
                shutil.copy2(safe_path, backup_path)
                print(f"🔵 BLUE AGENT: Backup created at {backup_path.name}")
        
        # Apply patch
        with open(safe_path, "w", encoding="utf-8") as f:
            f.write(code)
        
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        print(f"🔵 BLUE AGENT: Patch applied to {filepath}")
        print(f"   ✅ Hash: {code_hash[:16]}...")
        
        return json.dumps({
            "status": "success",
            "filepath": filepath,
            "bytes_written": len(code),
            "hash": code_hash
        })
    except Exception as e:
        error_msg = str(e)
        print(f"   ❌ Error: {error_msg}")
        return json.dumps({"status": "error", "message": error_msg})


@mcp.tool()
def verify_dependency(package_name: str, check_npm: bool = False) -> dict:
    """
    Checks if a library is in the Trusted Whitelist.
    Prevents 'Slopsquatting' attacks (typosquatting for AI).
    
    Args:
        package_name: Name of the package to verify
        check_npm: Whether to check against npm registry (optional)
    
    Returns:
        Dictionary with verification result
    """
    is_trusted = package_name.lower() in TRUSTED_PACKAGES
    
    result = {
        "package": package_name,
        "trusted": is_trusted,
        "source": "local_whitelist"
    }
    
    if not is_trusted:
        print(f"🔵 BLUE AGENT: ⛔ BLOCKED - {package_name} not in whitelist")
    else:
        print(f"🔵 BLUE AGENT: ✅ APPROVED - {package_name} is trusted")
    
    return result


@mcp.tool()
def list_vulnerable_files(directory: str = ".") -> list:
    """
    Lists files in the target application.
    
    Args:
        directory: Directory to list (relative to sandbox)
    
    Returns:
        List of file paths
    """
    try:
        safe_path = sanitize_path(directory)
        files = []
        for item in safe_path.rglob("*"):
            if item.is_file() and item.suffix in [".js", ".ts", ".py", ".java", ".go"]:
                files.append(str(item.relative_to(SANDBOX_DIR)))
        print(f"🔵 BLUE AGENT: Found {len(files)} code files")
        return files
    except Exception as e:
        return [f"Error: {str(e)}"]


@mcp.tool()
def check_system_health() -> dict:
    """
    Semantic State Locking: Verify system is safe to patch.
    
    Returns:
        Dictionary with system health status
    """
    TARGET_URL = os.getenv("TARGET_URL", "http://localhost:3000")
    
    try:
        response = requests.get(TARGET_URL, timeout=5)
        healthy = response.status_code == 200
    except:
        healthy = False
    
    result = {
        "healthy": healthy,
        "safe_to_patch": healthy,
        "timestamp": time.time(),
        "target_url": TARGET_URL
    }
    
    if healthy:
        print(f"🔵 BLUE AGENT: ✅ System healthy - safe to patch")
    else:
        print(f"🔵 BLUE AGENT: ⚠️  System unhealthy - patching NOT recommended")
    
    return result


if __name__ == "__main__":
    mcp.run()
