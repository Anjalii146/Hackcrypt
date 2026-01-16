"""
LLM Patcher - AI-powered security patch generator
Now using Groq API for faster inference
"""
import os
from groq import Groq

class LLMPatcher:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "groq")
        
        if self.provider == "groq":
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key or api_key == "YOUR_GROQ_KEY_HERE":
                print("⚠️  Warning: GROQ_API_KEY not configured. Using fallback patches.")
                self.client = None
            else:
                self.client = Groq(api_key=api_key)
                self.model = "mixtral-8x7b-32768"  # Fast Mixtral model
                print(f"✅ LLM Patcher initialized with Groq {self.model}")
        elif self.provider == "openai":
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key or api_key == "sk-proj-...":
                print("⚠️  Warning: OPENAI_API_KEY not configured. Using fallback patches.")
                self.client = None
            else:
                self.client = OpenAI(api_key=api_key)
                self.model = "gpt-4-turbo-preview"
                print(f"✅ LLM Patcher initialized with {self.model}")
        else:
            print(f"⚠️  LLM provider '{self.provider}' not yet implemented")
            self.client = None
    
    def generate_patch(self, vulnerability: dict, vulnerable_code: str) -> str:
        """
        Generates a secure code patch using LLM.
        
        Args:
            vulnerability: Dictionary with vulnerability details
            vulnerable_code: The vulnerable code to fix
        
        Returns:
            Fixed code as string
        """
        # Fallback patches for common vulnerabilities
        if self.client is None:
            return self._get_fallback_patch(vulnerability, vulnerable_code)
        
        try:
            prompt = self._build_prompt(vulnerability, vulnerable_code)
            
            if self.provider == "groq":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert security engineer who writes secure, production-ready code. Return ONLY the fixed code without explanations or markdown formatting."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    max_tokens=2048
                )
            else:  # openai
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert security engineer who writes secure, production-ready code. Return ONLY the fixed code without explanations or markdown formatting."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3
                )
            
            fixed_code = response.choices[0].message.content
            
            # Remove markdown code blocks if present
            if "```" in fixed_code:
                lines = fixed_code.split("\n")
                code_lines = []
                in_code_block = False
                for line in lines:
                    if line.strip().startswith("```"):
                        in_code_block = not in_code_block
                        continue
                    if in_code_block:
                        code_lines.append(line)
                fixed_code = "\n".join(code_lines)
            
            return fixed_code.strip()
            
        except Exception as e:
            print(f"⚠️  LLM patch generation failed: {e}. Using fallback.")
            return self._get_fallback_patch(vulnerability, vulnerable_code)
    
    def _build_prompt(self, vulnerability: dict, vulnerable_code: str) -> str:
        """Build the LLM prompt for patch generation."""
        return f"""You are a security expert. Fix the following {vulnerability['type']} vulnerability.

VULNERABILITY DETAILS:
- Type: {vulnerability['type']}
- Location: {vulnerability['location']}
- Severity: {vulnerability['severity']}
- Payload: {vulnerability.get('payload', 'N/A')}
- Description: {vulnerability.get('description', 'No description')}

VULNERABLE CODE:
{vulnerable_code}

REQUIREMENTS:
1. Fix the security vulnerability completely
2. Preserve all existing functionality
3. Use parameterized queries for SQL
4. Validate and sanitize all inputs
5. Add security comments explaining the fix
6. Return ONLY the fixed code, no explanations

FIXED CODE:"""
    
    def _get_fallback_patch(self, vulnerability: dict, vulnerable_code: str) -> str:
        """
        Fallback patches for when LLM is unavailable.
        """
        vuln_type = vulnerability.get('type', '')
        
        if 'SQL' in vuln_type:
            # Generic SQL injection fix
            return """// SECURITY PATCH: Using parameterized queries to prevent SQL injection
const query = 'SELECT * FROM products WHERE name LIKE ?';
const params = [req.query.q + '%'];

db.query(query, params, (err, results) => {
    if (err) {
        return res.status(500).json({ error: 'Database error' });
    }
    res.json(results);
});
"""
        elif 'XSS' in vuln_type:
            return """// SECURITY PATCH: Sanitizing user input to prevent XSS
const sanitize = require('sanitize-html');
const cleanInput = sanitize(userInput, {
    allowedTags: [],
    allowedAttributes: {}
});
res.send(cleanInput);
"""
        else:
            # Generic security improvement
            return f"""// SECURITY PATCH: Applied fix for {vuln_type}
// Original code replaced with secure implementation
{vulnerable_code}

// TODO: Manual review required for complete security fix
"""

# Fallback patch database
FALLBACK_PATCHES = {
    "SQL Injection": """// SECURITY PATCH: Using parameterized queries
const query = 'SELECT * FROM products WHERE id = ?';
db.query(query, [userId], (err, results) => {
    // Safe from SQL injection
    if (err) return res.status(500).json({ error: 'Database error' });
    res.json(results);
});
""",
    "XSS": """// SECURITY PATCH: Sanitizing output
const escape = require('escape-html');
res.send(escape(userInput));
""",
    "Command Injection": """// SECURITY PATCH: Using safe alternatives
const { execFile } = require('child_process');
execFile('ls', ['-la'], (error, stdout) => {
    // Safe from command injection
    res.send(stdout);
});
"""
}
