#!/usr/bin/env python3
"""
ENHANCED FetchAPI Parser with Normalized Prefix Extraction
Handles all fetchAPI variations and normalizes prefixes properly
"""
import re
import json
import csv
from typing import Dict, Any
from datetime import datetime

class EnhancedFetchAPIParser:
    def __init__(self):
        """Initialize parser with known prefix patterns"""
        self.prefix_patterns = [
            # Order matters - most specific first!
            (r'^fetchAPI\s+failed(?:\s+for\s+url:?)?', 'fetchAPI failed'),  # For "fetchAPI failed for url:"
            (r'^fetchAPI\s+\d+', 'fetchAPI 400'),  # For "fetchAPI 400"
            (r'^fetchAPI(?=\s+https?://)', 'fetchAPI'),  # For "fetchAPI https://..." (lookahead for URL)
            (r'^fetchAPI', 'fetchAPI'),  # Fallback for any other fetchAPI
        ]
        
    def parse_message(self, message: str) -> Dict[str, Any]:
        """Parse fetchAPI message with enhanced prefix normalization"""
        try:
            return self._enhanced_semantic_parse(message)
        except Exception as e:
            return {
                "error": f"Parsing failed: {str(e)}",
                "message_preview": message[:200] + "...",
                "extraction_attempted": True
            }
    
    def _enhanced_semantic_parse(self, message: str) -> Dict[str, Any]:
        """Advanced semantic parsing with normalized prefix extraction"""
        
        # Extract and normalize the prefix
        normalized_prefix, remaining_message = self._extract_and_normalize_prefix(message)
        
        if not normalized_prefix:
            return {"error": "Not a fetchAPI message or unrecognized pattern"}
        
        print(f"🎯 NORMALIZED PREFIX: '{normalized_prefix}'")
        
        # For error cases, handle differently
        if normalized_prefix in ['fetchAPI 400', 'fetchAPI failed']:
            return self._handle_error_message(normalized_prefix, remaining_message, message)
        
        # For successful fetchAPI messages, extract URL and components
        return self._handle_success_message(normalized_prefix, remaining_message)
    
    def _extract_and_normalize_prefix(self, message: str) -> tuple:
        """Extract and normalize the fetchAPI prefix"""
        
        # Try each pattern in order (most specific first)
        for regex_pattern, normalized_prefix in self.prefix_patterns:
            match = re.match(regex_pattern, message, re.IGNORECASE)
            if match:
                matched_text = match.group(0)
                remaining = message[len(matched_text):].strip()
                
                print(f"🔍 Matched pattern: '{matched_text}' -> normalized: '{normalized_prefix}'")
                return normalized_prefix, remaining
        
        # If no pattern matches, not a fetchAPI message
        return None, message
    
    def _handle_error_message(self, normalized_prefix: str, remaining_message: str, original_message: str) -> Dict[str, Any]:
        """Handle error fetchAPI messages"""
        result = {
            "message_prefix": normalized_prefix,
            "api_url": None,
            "request_data": None,
            "response_data": None,
            "duration": None,
            "cookies": None,
            "error_details": remaining_message if remaining_message else "No additional details",
            "original_message": original_message,
            "extraction_method": "error_handling",
            "components_found": 1  # Just the prefix
        }
        
        # Try to extract URL from error message if present
        url_match = re.search(r'(https?://[^\s]+)', remaining_message)
        if url_match:
            result["api_url"] = url_match.group(1)
            result["components_found"] += 1
        
        return result
    
    def _handle_success_message(self, normalized_prefix: str, remaining_message: str) -> Dict[str, Any]:
        """Handle successful fetchAPI messages"""
        
        # Extract HTTP URL
        http_pattern = r'(https?://[^\s]+)'
        http_match = re.search(http_pattern, remaining_message)
        
        if not http_match:
            return {"error": "Could not find HTTP URL in message"}
        
        api_url = http_match.group(1)
        url_end = http_match.end()
        after_url = remaining_message[url_end:].lstrip()
        
        print(f"🌐 EXTRACTED URL: '{api_url}'")
        print(f"📦 REMAINING DATA: '{after_url[:100]}...'")
        
        # Extract components using existing logic
        components = []
        current_pos = 0
        
        while current_pos < len(after_url):
            while current_pos < len(after_url) and after_url[current_pos].isspace():
                current_pos += 1
            
            if current_pos >= len(after_url):
                break
                
            if after_url[current_pos] == '{':
                json_block, end_pos = self._extract_json_block(after_url, current_pos)
                if json_block:
                    components.append(('json', json_block))
                    current_pos = end_pos + 1
                else:
                    current_pos += 1
                    
            elif after_url[current_pos:current_pos+9] == 'undefined':
                components.append(('undefined', 'undefined'))
                current_pos += 9
                
            else:
                duration_match = re.match(r'(\d+\.\d+)', after_url[current_pos:])
                if duration_match:
                    components.append(('duration', duration_match.group(1)))
                    current_pos += len(duration_match.group(1))
                else:
                    current_pos += 1
        
        return self._assign_components(normalized_prefix, api_url, components, after_url)
    
    def _extract_json_block(self, text: str, start_pos: int) -> tuple:
        """Extract complete JSON block with nested brace handling"""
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
                        return text[start_pos:current_pos + 1], current_pos
            
            current_pos += 1
        
        return text[start_pos:], len(text) - 1
    
    def _assign_components(self, prefix: str, api_url: str, components: list, original_text: str) -> Dict[str, Any]:
        """Assign extracted components to their proper fields"""
        result = {
            "message_prefix": prefix,
            "api_url": api_url,
            "request_data": None,
            "response_data": None,
            "duration": None,
            "cookies": None,
            "extraction_method": "enhanced_semantic_parsing_normalized",
            "components_found": len(components) + 2  # +2 for prefix and URL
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
            if result["response_data"] != "undefined":
                if len(json_blocks) == 2:
                    result["response_data"] = json_blocks[1]
                    result["cookies"] = "{}"
                elif len(json_blocks) >= 3:
                    result["response_data"] = json_blocks[1]
                    result["cookies"] = json_blocks[2]
        
        if len(json_blocks) == 1 and result["response_data"] != "undefined":
            if '"cardPaymentAcceptSettings"' in original_text or '"extensionProperties"' in original_text:
                result["response_data"] = result["request_data"]
        
        # Assign duration
        if durations:
            result["duration"] = durations[0]
        
        if result["cookies"] is None:
            result["cookies"] = "{}"
            
        return result

def test_enhanced_parser():
    """Test the enhanced parser with different prefix variations"""
    parser = EnhancedFetchAPIParser()
    
    print("🚀 TESTING ENHANCED PARSER WITH PREFIX NORMALIZATION")
    print("=" * 80)
    
    # Test cases for different prefix patterns
    test_messages = [
        "fetchAPI https://example.com/api { data: 'test' } 123.45 {}",
        "fetchAPI 400 https://example.com/api",
        "fetchAPI failed for url: https://example.com/api",
        "fetchAPI failed https://example.com/api/error",
        "fetchAPI 500 internal server error"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n{'='*60}")
        print(f"TEST CASE {i}")
        print(f"{'='*60}")
        print(f"Input: {message}")
        
        result = parser.parse_message(message)
        
        print(f"✅ PREFIX: '{result.get('message_prefix', 'NULL')}'")
        print(f"🌐 URL: {result.get('api_url', 'NULL')}")
        print(f"📊 Components: {result.get('components_found', 0)}")
        if 'error_details' in result:
            print(f"❌ Error Details: {result['error_details']}")

if __name__ == "__main__":
    test_enhanced_parser()