#!/usr/bin/env python3
import json
import re
import os
import subprocess
import time
from typing import Dict, List, Any, Optional

class SimpleDynamicLogParser:
    def __init__(self, llm_model: str = "qwen2.5:7b-instruct"):
        self.llm_model = llm_model
        self.rules_file = "src/regex_library.json"
        self.rules = self._load_rules()
        
    def _load_rules(self) -> List[Dict[str, Any]]:
        """Load existing regex rules from library"""
        if os.path.exists(self.rules_file):
            try:
                with open(self.rules_file, 'r') as f:
                    rules = json.load(f)
                    print(f"✓ Loaded {len(rules)} rules from library")
                    return rules
            except Exception as e:
                print(f"✗ Error loading rules: {e}")
                return []
        else:
            print("✓ No existing rules library, starting fresh")
            return []
    
    def _save_rules(self):
        """Save rules to library"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.rules_file), exist_ok=True)
            with open(self.rules_file, 'w') as f:
                json.dump(self.rules, f, indent=2)
            print(f"✓ Saved {len(self.rules)} rules to library")
        except Exception as e:
            print(f"✗ Error saving rules: {e}")
    
    def _try_existing_rules(self, message: str) -> Optional[Dict[str, Any]]:
        """Try to parse message with existing rules"""
        print(f"🔍 Checking {len(self.rules)} existing rules...")
        
        for i, rule in enumerate(self.rules):
            try:
                pattern = rule.get("pattern", "")
                print(f"  Rule {i+1}: Testing pattern...")
                
                match = re.search(pattern, message, re.DOTALL)
                if match:
                    print(f"  ✓ Rule {i+1} MATCHED!")
                    extracted = match.groupdict()
                    return {
                        "extracted": extracted,
                        "rule_used": f"existing_rule_{i+1}",
                        "pattern": pattern,
                        "description": rule.get("description", "")
                    }
                else:
                    print(f"  ✗ Rule {i+1} no match")
            except Exception as e:
                print(f"  ✗ Rule {i+1} error: {e}")
                continue
        
        print("🔍 No existing rules matched")
        return None
    
    def _generate_regex_with_llm(self, message: str) -> Optional[str]:
        """Generate regex pattern using LLM with improved prompting"""
        print("🤖 Generating new regex with LLM...")
        
        # Analyze the message to provide better context
        message_preview = message[:500]
        
        # More specific and clearer prompt
        prompt = f"""You are a regex expert. Create a Python regex pattern for fetchAPI log parsing.

SAMPLE LOG:
{message_preview}

REQUIREMENTS:
1. Must start with "fetchAPI " 
2. Extract these 5 fields with named groups:
   - api_url: The URL (starts with http/https)
   - request_data: JSON object (starts with {{, ends with }})
   - response_data: Can be JSON {{}}, text, or "undefined"
   - duration: Number with decimal (like 503.30)
   - cookies: JSON object (starts with {{, ends with }})

3. Handle nested JSON with curly braces inside strings
4. Use non-greedy matching .*? for complex data
5. Make fields optional with ? if they might be missing

EXAMPLE PATTERNS:
- Simple: fetchAPI (?P<api_url>https?://\\S+) (?P<request_data>\\{{.+?\\}}) (?P<response_data>\\w+|undefined) (?P<duration>\\d+\\.\\d+) (?P<cookies>\\{{.+?\\}})
- Complex: fetchAPI (?P<api_url>https?://\\S+) (?P<request_data>\\{{.*?\\}}) (?P<response_data>.*?) (?P<duration>\\d+\\.\\d+) (?P<cookies>\\{{.*?\\}})

Return ONLY the regex pattern, no explanation:"""

        try:
            result = subprocess.run([
                "ollama", "run", self.llm_model
            ], input=prompt, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and result.stdout.strip():
                raw_response = result.stdout.strip()
                
                # Clean up the response to extract just the regex
                lines = raw_response.split('\n')
                for line in lines:
                    line = line.strip()
                    # Look for lines that contain fetchAPI and named groups
                    if 'fetchAPI' in line and '(?P<' in line:
                        # Remove any extra quotes or formatting
                        pattern = line.strip('"\'`')
                        print(f"🤖 Generated pattern: {pattern[:100]}...")
                        return pattern
                
                # If no specific fetchAPI pattern, try to find any pattern with named groups
                for line in lines:
                    line = line.strip().strip('"\'`')
                    if '(?P<' in line and len(line) > 20:
                        print(f"🤖 Generated pattern: {line[:100]}...")
                        return line
                        
                # Last resort - return first non-empty line
                if lines:
                    pattern = lines[0].strip().strip('"\'`')
                    print(f"🤖 Generated pattern: {pattern[:100]}...")
                    return pattern
            else:
                print(f"✗ LLM failed: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"✗ LLM error: {e}")
            return None
    
    def _test_and_save_rule(self, pattern: str, message: str, description: str = "") -> Optional[Dict[str, Any]]:
        """Test the generated pattern and save if successful"""
        print("🧪 Testing generated pattern...")
        
        try:
            # Test with re.DOTALL to handle multiline JSON
            match = re.search(pattern, message, re.DOTALL)
            if match:
                extracted = match.groupdict()
                print("✅ Generated pattern works!")
                print(f"   Extracted {len(extracted)} fields: {list(extracted.keys())}")
                
                # Validate that we got the expected fields
                expected_fields = ['api_url', 'request_data', 'response_data', 'duration', 'cookies']
                found_fields = [f for f in expected_fields if f in extracted and extracted[f]]
                print(f"   Found {len(found_fields)}/{len(expected_fields)} expected fields")
                
                # Save to library if we got at least 3 fields
                if len(found_fields) >= 3:
                    new_rule = {
                        "pattern": pattern,
                        "description": description or f"Auto-generated for: {message[:50]}...",
                        "created_at": time.time(),
                        "test_message": message[:200] + "...",
                        "fields_extracted": found_fields
                    }
                    
                    self.rules.append(new_rule)
                    self._save_rules()
                    print(f"💾 Rule saved to library (fields: {found_fields})")
                    
                    return {
                        "extracted": extracted,
                        "rule_used": "new_llm_generated",
                        "pattern": pattern,
                        "description": new_rule["description"],
                        "fields_found": found_fields
                    }
                else:
                    print(f"⚠️  Pattern works but only found {len(found_fields)} fields, not saving")
                    return None
            else:
                print("❌ Generated pattern doesn't match the message")
                return None
                
        except Exception as e:
            print(f"❌ Pattern test error: {e}")
            return None
    
    def _create_fallback_pattern(self, message: str) -> Optional[str]:
        """Create a simple fallback pattern when LLM fails"""
        print("🔧 Creating fallback pattern...")
        
        # Basic pattern that tries to capture the general structure
        fallback_patterns = [
            # Pattern 1: Basic fetchAPI with flexible JSON handling
            r'fetchAPI (?P<api_url>https?://\S+) (?P<request_data>\{.*?\}) (?P<response_data>.*?) (?P<duration>\d+\.\d+) (?P<cookies>\{.*?\})',
            
            # Pattern 2: More flexible response_data
            r'fetchAPI (?P<api_url>https?://\S+) (?P<request_data>\{.*?\}) (?P<response_data>.*?) (?P<duration>\d+\.\d+) (?P<cookies>.*)',
            
            # Pattern 3: Very basic structure
            r'fetchAPI (?P<api_url>\S+) (?P<request_data>.*?) (?P<response_data>.*?) (?P<duration>\d+\.\d+) (?P<cookies>.*)',
        ]
        
        for i, pattern in enumerate(fallback_patterns):
            try:
                match = re.search(pattern, message, re.DOTALL)
                if match and len(match.groupdict()) >= 3:
                    print(f"🔧 Fallback pattern {i+1} works!")
                    return pattern
            except Exception as e:
                print(f"🔧 Fallback pattern {i+1} failed: {e}")
                continue
        
        print("🔧 No fallback patterns worked")
        return None

    def parse_message(self, message: str) -> Dict[str, Any]:
        """Main parsing method - implements the workflow you described"""
        print(f"\n📝 Parsing message: {message[:100]}...")
        
        # Step 1: Try existing rules first
        result = self._try_existing_rules(message)
        if result:
            return result
        
        # Step 2: No existing rule worked, generate new one with LLM
        pattern = self._generate_regex_with_llm(message)
        if pattern:
            # Test and save the LLM-generated pattern
            result = self._test_and_save_rule(pattern, message)
            if result:
                return result
        
        # Step 3: LLM failed, try fallback patterns
        print("🔄 LLM pattern failed, trying fallback patterns...")
        fallback_pattern = self._create_fallback_pattern(message)
        if fallback_pattern:
            result = self._test_and_save_rule(fallback_pattern, message, "Fallback pattern")
            if result:
                return result
        
        # Step 4: Everything failed
        return {
            "error": "All pattern generation methods failed", 
            "message_preview": message[:200] + "...",
            "attempted_methods": ["existing_rules", "llm_generation", "fallback_patterns"]
        }

def main():
    """Test the parser with sample logs"""
    parser = SimpleDynamicLogParser()
    
    # Sample log messages for testing
    sample_logs = [
        """fetchAPI https://sandbox.affirm.com/api/promos/v2/SAH10A4RHW3XX9O8?amount=201016&page_type=cart&field=ala&use_promo=true&show_cta=false { promo: { ala: "Starting at <strong>$182/mo or 0% APR</strong>", html_ala: "<a class='affirm-modal-trigger'>Starting at <strong><span class='affirm-ala-price'>$182</span>/mo or 0% APR</strong></a>", config: { promo_prequal_enabled: true, promo_style: "adaptive", merchant_ari: "ULAQVDFV1WB4YFRC", loan_type: "installment", enabled_integrations: [], user_ari: "", toast_enabled: false } }} undefined 503.30 { headers: { ecid: "e3ca60459163cba18853113eb129401951c8ab", "x-request-id": "iad1::mw5fg-1763591692240-673027b1971d" }, cookies: { zip_code: "77025", _msdyn365___cart_: "p:5d498fd9-6be3-45b2-90a8-e0b5c32ca3e0", ECID: "e3ca60459163cba18853113eb129401951c8ab", _msdyn365___checkout_cart_: "p:ba15de1b-4301-4cc1-8630-11e11f49400a" }, timespan: 1.2404749998822808}""",
        
        """fetchAPI https://api.example.com/users/123 {"user_id": 123, "action": "get_profile"} {"name": "John Doe", "email": "john@example.com"} 245.67 {"session": "abc123", "csrf": "token456"}"""
    ]
    
    for i, message in enumerate(sample_logs):
        print(f"\n{'='*50}")
        print(f"TEST {i+1}")
        print('='*50)
        
        result = parser.parse_message(message)
        
        if "extracted" in result:
            print("✅ SUCCESS!")
            for key, value in result["extracted"].items():
                print(f"  {key}: {value[:50]}...")
        else:
            print("❌ FAILED!")
            print(f"  Error: {result.get('error', 'Unknown')}")

if __name__ == "__main__":
    main()