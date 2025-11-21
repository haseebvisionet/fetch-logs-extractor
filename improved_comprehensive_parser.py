#!/usr/bin/env python3
"""
IMPROVED Comprehensive FetchAPI Log Parser
NOW CAPTURES THE PREFIX/START before HTTP URL
"""
import re
import json
import csv
from typing import Dict, Any, Optional

class ImprovedComprehensiveFetchAPIParser:
    def __init__(self):
        self.patterns_tested = []
        
    def parse_message(self, message: str) -> Dict[str, Any]:
        """
        Parse fetchAPI message using intelligent extraction
        """
        try:
            return self._semantic_parse(message)
        except Exception as e:
            return {
                "error": f"Parsing failed: {str(e)}",
                "message_preview": message[:200] + "...",
                "extraction_attempted": True
            }
    
    def _semantic_parse(self, message: str) -> Dict[str, Any]:
        """
        Advanced semantic parsing for complex fetchAPI logs
        NOW EXTRACTS THE PREFIX BEFORE HTTP URL!
        """
        # First, find where HTTP URL starts
        http_pattern = r'(https?://[^\s]+)'
        http_match = re.search(http_pattern, message)
        
        if not http_match:
            return {"error": "Could not find HTTP URL in message"}
        
        # Extract the PREFIX (everything before the HTTP URL)
        http_start = http_match.start()
        prefix = message[:http_start].strip()
        
        # Extract the API URL
        api_url = http_match.group(1)
        
        # Extract everything after the URL
        url_end = http_match.end()
        remaining = message[url_end:].lstrip()
        
        print(f"🎯 EXTRACTED PREFIX: '{prefix}'")
        print(f"🌐 EXTRACTED URL: '{api_url}'")
        print(f"📦 REMAINING DATA: '{remaining[:100]}...'")
        
        # Now we need to extract the components in order:
        # 1. REQUEST_JSON 2. RESPONSE_DATA 3. DURATION 4. COOKIES_JSON
        
        components = []
        current_pos = 0
        
        while current_pos < len(remaining):
            # Skip whitespace
            while current_pos < len(remaining) and remaining[current_pos].isspace():
                current_pos += 1
            
            if current_pos >= len(remaining):
                break
                
            if remaining[current_pos] == '{':
                # Extract JSON block
                json_block, end_pos = self._extract_json_block(remaining, current_pos)
                if json_block:
                    components.append(('json', json_block))
                    current_pos = end_pos + 1
                else:
                    current_pos += 1
                    
            elif remaining[current_pos:current_pos+9] == 'undefined':
                # Handle undefined response
                components.append(('undefined', 'undefined'))
                current_pos += 9
                
            else:
                # Look for duration (number.number)
                duration_match = re.match(r'(\d+\.\d+)', remaining[current_pos:])
                if duration_match:
                    components.append(('duration', duration_match.group(1)))
                    current_pos += len(duration_match.group(1))
                else:
                    current_pos += 1
        
        # Assign components based on their position and characteristics
        return self._assign_components(prefix, api_url, components, remaining)
    
    def _extract_json_block(self, text: str, start_pos: int) -> tuple:
        """
        Extract a complete JSON block accounting for nested braces and quotes
        """
        if text[start_pos] != '{':
            return None, start_pos
        
        brace_count = 0
        current_pos = start_pos
        in_string = False
        escape_next = False
        
        while current_pos < len(text):
            char = text[current_pos]
            
            if escape_next:
                escape_next = False
            elif char == '\\':
                escape_next = True
            elif char == '"' and not escape_next:
                in_string = not in_string
            elif not in_string:
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        # Found the complete JSON block
                        return text[start_pos:current_pos + 1], current_pos
            
            current_pos += 1
        
        # If we get here, the JSON block was not properly closed
        return text[start_pos:], len(text) - 1
    
    def _assign_components(self, prefix: str, api_url: str, components: list, original_text: str) -> Dict[str, Any]:
        """
        Assign extracted components to their proper fields
        NOW INCLUDING THE PREFIX!
        """
        result = {
            "message_prefix": prefix,  # 🎯 NEW: Capture the prefix!
            "api_url": api_url,
            "request_data": None,
            "response_data": None,
            "duration": None,
            "cookies": None,
            "extraction_method": "improved_semantic_parsing",
            "components_found": len(components) + 1  # +1 for the prefix
        }
        
        json_blocks = []
        durations = []
        
        for comp_type, comp_value in components:
            if comp_type == 'json':
                json_blocks.append(comp_value)
            elif comp_type == 'duration':
                durations.append(comp_value)
            elif comp_type == 'undefined':
                result["response_data"] = "undefined"
        
        # Assign JSON blocks
        if len(json_blocks) >= 1:
            result["request_data"] = json_blocks[0]
        
        if len(json_blocks) >= 2:
            # If we have 2+ JSON blocks, assign the larger/more complex one as response
            if result["response_data"] != "undefined":
                if len(json_blocks) == 2:
                    result["response_data"] = json_blocks[1]
                    result["cookies"] = "{}"  # Default empty cookies
                elif len(json_blocks) >= 3:
                    # Usually: request, response, cookies
                    result["response_data"] = json_blocks[1]
                    result["cookies"] = json_blocks[2]
        
        if len(json_blocks) == 1 and result["response_data"] != "undefined":
            # Only one JSON block, check the remaining text for patterns
            if '"cardPaymentAcceptSettings"' in original_text or '"extensionProperties"' in original_text:
                # This looks like response data mixed with request
                result["response_data"] = result["request_data"]  # Assign to both for now
        
        # Assign duration
        if durations:
            result["duration"] = durations[0]
        
        # If no cookies found, set empty
        if result["cookies"] is None:
            result["cookies"] = "{}"
            
        return result

def test_improved_parser():
    """Test the IMPROVED parser with real data"""
    parser = ImprovedComprehensiveFetchAPIParser()
    
    print("🚀 TESTING IMPROVED PARSER - NOW WITH PREFIX EXTRACTION!")
    print("="*80)
    
    # Test with first few rows from CSV
    with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= 3:  # Test first 3 rows
                break
                
            message = row.get('Message', '')
            print(f"\n{'='*80}")
            print(f"TEST ROW {i+1}")
            print(f"{'='*80}")
            print(f"Original Message: {message[:200]}...")
            
            result = parser.parse_message(message)
            
            print(f"\n🎯 IMPROVED EXTRACTION RESULTS:")
            print(f"  ✅ PREFIX: '{result.get('message_prefix', 'NULL')}'")
            print(f"  🌐 API_URL: {result.get('api_url', 'NULL')}")
            
            for key, value in result.items():
                if value and key in ['request_data', 'response_data', 'duration', 'cookies']:
                    value_str = str(value)
                    if len(value_str) > 200:
                        print(f"  📦 {key.upper()}: {value_str[:200]}...")
                    else:
                        print(f"  📦 {key.upper()}: {value_str}")
                elif not value and key in ['request_data', 'response_data', 'duration', 'cookies']:
                    print(f"  ❌ {key.upper()}: NULL")
                    
            print(f"  📊 TOTAL COMPONENTS: {result.get('components_found', 0)}")

if __name__ == "__main__":
    test_improved_parser()