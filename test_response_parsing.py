#!/usr/bin/env python3
"""
Test Response Parsing for Complex Dynamics Responses
==================================================
Focus on improving JS object literal parsing for Dynamics 365 Commerce API responses
"""

import json
import re
import csv

def test_dynamics_response_parsing():
    """Test parsing of a sample Dynamics response"""
    
    # Read a sample from the CSV
    print("🧪 TESTING DYNAMICS RESPONSE PARSING")
    print("=" * 50)
    
    try:
        with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            for i, row in enumerate(csv_reader):
                message = row.get('Message', '')
                if 'dynamics.com' in message and 'fetchAPI' in message:
                    # Extract the response part
                    pattern = r'fetchAPI\s+(https?://[^\s]+)\s+(.+)'
                    match = re.match(pattern, message.strip())
                    if match:
                        url = match.group(1)
                        response_part = match.group(2).strip()
                        
                        print(f"🔍 Sample Dynamics Response:")
                        print(f"URL: {url}")
                        print(f"Response Size: {len(response_part)} bytes")
                        print(f"Response Preview: {response_part[:200]}...")
                        
                        # Test different parsing strategies
                        test_parsing_strategies(response_part)
                        
                        break  # Test just one sample
            
    except Exception as e:
        print(f"Error: {e}")

def test_parsing_strategies(response_text):
    """Test different parsing strategies on a response"""
    print("\n🔧 TESTING PARSING STRATEGIES:")
    print("-" * 40)
    
    # Strategy 1: Direct JSON
    try:
        parsed = json.loads(response_text)
        print("✅ Strategy 1 (Direct JSON): SUCCESS")
        print(f"   Parsed as: {type(parsed)}")
        if isinstance(parsed, dict):
            print(f"   Keys found: {len(parsed)} - {list(parsed.keys())[:5]}...")
        return
    except json.JSONDecodeError as e:
        print(f"❌ Strategy 1 (Direct JSON): FAILED - {str(e)[:100]}...")
    
    # Strategy 2: Find first JSON object
    json_match = re.search(r'\{.*?\}', response_text, re.DOTALL)
    if json_match:
        try:
            json_content = json_match.group()
            # Try to balance braces properly
            balanced_json = extract_balanced_json(json_content, response_text)
            parsed = json.loads(balanced_json)
            print("✅ Strategy 2 (Extract JSON Object): SUCCESS")
            print(f"   Parsed as: {type(parsed)}")
            if isinstance(parsed, dict):
                print(f"   Keys found: {len(parsed)} - {list(parsed.keys())[:5]}...")
            return
        except (json.JSONDecodeError, Exception) as e:
            print(f"❌ Strategy 2 (Extract JSON Object): FAILED - {str(e)[:100]}...")
    
    # Strategy 3: JavaScript object literal conversion
    try:
        # Find the main object
        if response_text.strip().startswith('{'):
            # Extract the main object content
            obj_content = extract_main_object(response_text)
            
            # Try to convert JS object to JSON
            json_content = convert_js_to_json(obj_content)
            parsed = json.loads(json_content)
            
            print("✅ Strategy 3 (JS Object Conversion): SUCCESS")
            print(f"   Parsed as: {type(parsed)}")
            if isinstance(parsed, dict):
                print(f"   Keys found: {len(parsed)} - {list(parsed.keys())[:5]}...")
            return
        else:
            print("❌ Strategy 3 (JS Object Conversion): No object pattern found")
            
    except (json.JSONDecodeError, Exception) as e:
        print(f"❌ Strategy 3 (JS Object Conversion): FAILED - {str(e)[:100]}...")
    
    # Strategy 4: Manual key-value extraction
    try:
        extracted_data = extract_key_values_manually(response_text)
        if extracted_data:
            print("✅ Strategy 4 (Manual Extraction): SUCCESS")
            print(f"   Extracted {len(extracted_data)} key-value pairs")
            print(f"   Sample keys: {list(extracted_data.keys())[:5]}...")
            return
    except Exception as e:
        print(f"❌ Strategy 4 (Manual Extraction): FAILED - {str(e)[:100]}...")
    
    print("❌ All parsing strategies failed - response remains as raw string")

def extract_balanced_json(start_json, full_text):
    """Extract properly balanced JSON from text"""
    # Find the starting position of the JSON
    start_pos = full_text.find(start_json)
    if start_pos == -1:
        return start_json
    
    # Count braces to find the complete object
    brace_count = 0
    end_pos = start_pos
    
    for i, char in enumerate(full_text[start_pos:], start_pos):
        if char == '{':
            brace_count += 1
        elif char == '}':
            brace_count -= 1
            if brace_count == 0:
                end_pos = i + 1
                break
    
    return full_text[start_pos:end_pos]

def extract_main_object(response_text):
    """Extract the main JavaScript object from response"""
    # Remove any trailing content after the main object
    text = response_text.strip()
    
    # Find the main object boundaries
    brace_count = 0
    end_pos = 0
    
    for i, char in enumerate(text):
        if char == '{':
            brace_count += 1
        elif char == '}':
            brace_count -= 1
            if brace_count == 0:
                end_pos = i + 1
                break
    
    return text[:end_pos] if end_pos > 0 else text

def convert_js_to_json(js_text):
    """Convert JavaScript object literal to JSON"""
    # Basic conversions
    result = js_text
    
    # Convert single quotes to double quotes (but be careful with strings)
    result = re.sub(r"'([^']*)'", r'"\1"', result)
    
    # Convert unquoted keys to quoted keys
    result = re.sub(r'(\w+):', r'"\1":', result)
    
    # Convert JavaScript constants
    result = re.sub(r'\bundefined\b', 'null', result)
    result = re.sub(r'\btrue\b', 'true', result)
    result = re.sub(r'\bfalse\b', 'false', result)
    
    # Handle string concatenation (basic case)
    result = re.sub(r"'\s*\+\s*'", "", result)
    
    return result

def extract_key_values_manually(response_text):
    """Manually extract key-value pairs from JavaScript object"""
    data = {}
    
    # Find key-value patterns
    # Pattern: key: value,
    patterns = [
        r"'([^']+)':\s*'([^']*)'",  # 'key': 'value'
        r'"([^"]+)":\s*"([^"]*)"',  # "key": "value"
        r"(\w+):\s*'([^']*)'",      # key: 'value'
        r"(\w+):\s*\"([^\"]*)\""    # key: "value"
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, response_text)
        for key, value in matches:
            data[key] = value
    
    return data

def main():
    """Main test function"""
    test_dynamics_response_parsing()

if __name__ == "__main__":
    main()