import re
import json
import os
import subprocess
import time
from typing import List, Dict, Any

RULES_PATH = "src/dynamic_parser_rules.json"

class DynamicLogParser:
    def __init__(self, llm_model: str = "qwen2.5:7b-instruct", llm_timeout: int = 120):
        self.llm_model = llm_model
        self.llm_timeout = llm_timeout
        self.rules = self._load_rules()

    def _load_rules(self) -> List[Dict[str, Any]]:
        print(f"[RULES DEBUG] Loading rules from {RULES_PATH}")
        if os.path.exists(RULES_PATH):
            try:
                with open(RULES_PATH, "r") as f:
                    rules = json.load(f)
                    print(f"[RULES DEBUG] Successfully loaded {len(rules)} existing rules")
                    return rules
            except Exception as e:
                print(f"[RULES DEBUG] Error loading rules: {e}")
                return []
        else:
            print("[RULES DEBUG] Rules file doesn't exist, starting with empty rules")
        return []

    def _save_rules(self):
        print(f"[RULES DEBUG] Saving {len(self.rules)} rules to {RULES_PATH}")
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(RULES_PATH), exist_ok=True)
            with open(RULES_PATH, "w") as f:
                json.dump(self.rules, f, indent=2)
            print(f"[RULES DEBUG] Successfully saved rules to {RULES_PATH}")
            
            # Verify the file was written
            if os.path.exists(RULES_PATH):
                with open(RULES_PATH, "r") as f:
                    saved_rules = json.load(f)
                    print(f"[RULES DEBUG] Verification: {len(saved_rules)} rules in saved file")
            else:
                print("[RULES DEBUG] ERROR: File was not created!")
        except Exception as e:
            print(f"[RULES DEBUG] Error saving rules: {e}")

    def parse_message(self, message: str) -> Dict[str, Any]:
        # Always reload rules from disk to ensure up-to-date usage
        print(f"[PARSE DEBUG] Starting to parse message: {message[:50]}...")
        self.rules = self._load_rules()
        print(f"[PARSE DEBUG] Loaded {len(self.rules)} rules to try")
        
        # Try all existing rules first
        for i, rule in enumerate(self.rules):
            print(f"[PARSE DEBUG] Trying rule {i+1}/{len(self.rules)}: {rule['regex'][:50]}...")
            try:
                match = re.search(rule["regex"], message)
                if match:
                    print(f"[RULE MATCH] Using existing rule {i+1}: {rule.get('description', 'No description')}")
                    extracted_fields = match.groupdict()
                    
                    # Check for missing or empty fields and log them
                    field_quality_report = self._analyze_field_quality(extracted_fields, message)
                    
                    return {
                        "extracted": extracted_fields,  # Changed from "fields"
                        "rule_used": rule["regex"], 
                        "description": rule.get("description", ""),
                        "quality_report": field_quality_report  # Changed from "field_quality"
                    }
            except Exception as e:
                print(f"[RULE ERROR] Error with rule {rule.get('regex', 'unknown')}: {e}")
                continue
        
        # If no rule matches, use LLM to generate a new regex
        print("[NEW PATTERN] No existing rule matched, generating new regex with LLM...")
        new_rule = self._generate_rule_with_llm(message)
        if new_rule and "regex" in new_rule:
            # Add description and save to library
            new_rule["description"] = f"Auto-generated for message pattern: {message[:100]}..."
            new_rule["created_at"] = time.time()
            
            print(f"[RULE DEBUG] Adding new rule to library: {new_rule['regex'][:50]}...")
            print(f"[RULE DEBUG] Current rules count before adding: {len(self.rules)}")
            
            self.rules.append(new_rule)
            print(f"[RULE DEBUG] Rules count after adding: {len(self.rules)}")
            
            self._save_rules()
            print(f"[RULE ADDED] New regex saved to library: {new_rule['regex']}")
            
            # IMMEDIATELY apply the newly generated rule to the current message
            try:
                match = re.search(new_rule["regex"], message)
                if match:
                    print("[IMMEDIATE APPLICATION] New rule successfully applied to current message")
                    extracted_fields = match.groupdict()
                    
                    # Check for missing or empty fields and log them
                    field_quality_report = self._analyze_field_quality(extracted_fields, message)
                    
                    return {
                        "extracted": extracted_fields,  # Changed from "fields"
                        "rule_used": new_rule["regex"], 
                        "llm_generated": True, 
                        "description": new_rule["description"],
                        "quality_report": field_quality_report  # Changed from "field_quality"
                    }
                else:
                    print("[WARNING] Generated rule doesn't match the source message")
            except Exception as e:
                print(f"[LLM REGEX ERROR] Generated regex failed on source message: {e}")
        
        # Ensure rule file exists even if no rule generated
        if not os.path.exists(RULES_PATH):
            self._save_rules()
        return {"error": "No rule matched or generated", "message": message}

    def _analyze_field_quality(self, extracted_fields: Dict[str, str], original_message: str) -> Dict[str, Any]:
        """Analyze the quality of extracted fields and log missing/empty data issues"""
        
        # Expected fields for fetchAPI logs
        expected_fields = ["api_url", "request_data", "response_data", "duration", "cookies"]
        
        quality_report = {
            "missing_fields": [],
            "empty_fields": [],
            "field_issues": [],
            "data_quality_score": 0.0,
            "analysis_timestamp": time.time()
        }
        
        # Check for missing fields
        for field in expected_fields:
            if field not in extracted_fields:
                quality_report["missing_fields"].append(field)
                print(f"[DATA QUALITY WARNING] Missing field: {field}")
        
        # Check for empty or minimal fields
        for field, value in extracted_fields.items():
            value_str = str(value).strip()
            
            # Check for various empty patterns
            if (value_str == "" or 
                value_str == "{}" or 
                value_str == "[]" or 
                value_str == "null" or 
                value_str == "undefined" or
                value_str == "None"):
                
                quality_report["empty_fields"].append({
                    "field": field,
                    "value": value_str,
                    "issue_type": "empty_or_null"
                })
                print(f"[DATA QUALITY WARNING] Empty/null field: {field} = '{value_str}'")
                
            # Check for suspiciously short values (might indicate parsing issues)
            elif len(value_str) < 3 and field in ["request_data", "response_data", "cookies"]:
                quality_report["field_issues"].append({
                    "field": field,
                    "value": value_str,
                    "issue_type": "suspiciously_short",
                    "length": len(value_str)
                })
                print(f"[DATA QUALITY WARNING] Suspiciously short field: {field} = '{value_str}' (length: {len(value_str)})")
        
        # Calculate data quality score (0-100%)
        missing_count = len(quality_report["missing_fields"])
        empty_count = len(quality_report["empty_fields"])
        issue_count = len(quality_report["field_issues"])
        
        # Scoring: 100% if all fields present and non-empty, penalize for issues
        quality_report["data_quality_score"] = max(0, 100 - (
            (missing_count * 20) +  # Missing field = -20 points
            (empty_count * 10) +    # Empty field = -10 points  
            (issue_count * 5)       # Other issue = -5 points
        ))
        
        # Log overall quality assessment
        if quality_report["data_quality_score"] < 70:
            print(f"[DATA QUALITY ALERT] Poor data quality score: {quality_report['data_quality_score']:.1f}%")
        elif quality_report["data_quality_score"] < 90:
            print(f"[DATA QUALITY INFO] Moderate data quality score: {quality_report['data_quality_score']:.1f}%")
        else:
            print(f"[DATA QUALITY OK] Good data quality score: {quality_report['data_quality_score']:.1f}%")
        
        return quality_report

    def _generate_rule_with_llm(self, message: str, max_retries: int = 3) -> Dict[str, Any]:
        # Simplified prompt to reduce parsing errors
        prompt = f"""Generate a regex pattern for this fetchAPI log message:

{message[:200]}

The regex should:
1. Start with "fetchAPI "
2. Capture api_url (https://\S+)
3. Capture request_data (\{{.*?\}})
4. Capture response_data (\{{.*?\}})
5. Capture duration (\d+\.\d+)
6. Capture cookies (\{{.*?\}})

Return only the regex pattern, nothing else:
"""

        for attempt in range(max_retries):
            try:
                print(f"[LLM DEBUG] Generating regex for new pattern (attempt {attempt + 1}/{max_retries})...")
                result = subprocess.run([
                    "ollama", "run", self.llm_model
                ], input=prompt, capture_output=True, text=True, timeout=self.llm_timeout, check=False)
                
                if result.returncode != 0:
                    print(f"[LLM DEBUG] Failed with return code: {result.returncode}")
                    if "pull model manifest" in result.stderr:
                        print("[LLM DEBUG] Model pulling issue, retrying...")
                        time.sleep(5)
                        continue
                    print(f"[LLM DEBUG] Error: {result.stderr}")
                    continue
                    
                raw_output = result.stdout.strip()
                print(f"[LLM DEBUG] Got response ({len(raw_output)} chars): {raw_output[:100]}...")
                
                # Extract any regex pattern that looks valid
                # Look for patterns with fetchAPI and named groups
                regex_patterns = re.findall(r'fetchAPI.*?\(\?P<\w+>.*?\).*', raw_output, re.IGNORECASE)
                
                if not regex_patterns:
                    # Try to find any regex-like pattern
                    regex_patterns = re.findall(r'fetchAPI[^\\n]*', raw_output, re.IGNORECASE)
                
                for candidate in regex_patterns:
                    # Clean up the regex
                    candidate = candidate.strip('"\'`')
                    candidate = re.sub(r'^.*?"([^"]*)".*$', r'\1', candidate)  # Extract from quotes
                    
                    print(f"[LLM DEBUG] Testing candidate: {candidate[:100]}...")
                    try:
                        # Test if it's a valid regex
                        re.compile(candidate)
                        print("[LLM DEBUG] Valid regex found!")
                        return {"regex": candidate}
                    except re.error as e:
                        print(f"[LLM DEBUG] Invalid regex: {e}")
                        continue
                
                # If no good regex found, try manual construction
                if attempt == max_retries - 1:
                    print("[LLM DEBUG] Falling back to manual regex construction")
                    manual_regex = r"fetchAPI (?P<api_url>https?://\S+) (?P<request_data>\{.*?\}) (?P<response_data>\{.*?\}) (?P<duration>\d+\.\d+) (?P<cookies>\{.*?\})"
                    return {"regex": manual_regex}
                
                print(f"[LLM DEBUG] No valid regex found in: {raw_output[:200]}...")
                if attempt < max_retries - 1:
                    print("[LLM DEBUG] Retrying in 2 seconds...")
                    time.sleep(2)
                
            except subprocess.TimeoutExpired:
                print(f"[LLM DEBUG] Timeout after {self.llm_timeout}s on attempt {attempt + 1}")
                if attempt < max_retries - 1:
                    print("[LLM DEBUG] Retrying...")
                    time.sleep(3)
            except Exception as e:
                print(f"[LLM DEBUG] Exception on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
        
        print("[LLM DEBUG] Failed to generate valid regex after all retries")
        return None

# Example usage:
# parser = DynamicLogParser()
# result = parser.parse_message(log_message)
# print(result)
