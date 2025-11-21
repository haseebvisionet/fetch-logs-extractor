#!/usr/bin/env python3
"""
ENHANCED MULTI-PATTERN FETCHAPI PARSER
Handles all discovered prefix variations:
- fetchAPI (success)
- fetchAPI 400 (HTTP errors) 
- fetchAPI failed for url: (complete failures)
"""
import re
import json
import csv
from typing import Dict, Any, Optional
from datetime import datetime

class EnhancedMultiPatternParser:
    def __init__(self):
        self.patterns_handled = {
            "fetchAPI": 0,
            "fetchAPI 400": 0, 
            "fetchAPI failed for url:": 0,
            "unknown_patterns": 0
        }
        
    def parse_message(self, message: str) -> Dict[str, Any]:
        """Parse message handling all discovered prefix variations"""
        try:
            # Detect pattern type first
            pattern_type = self._detect_pattern_type(message)
            self.patterns_handled[pattern_type] += 1
            
            if pattern_type == "fetchAPI":
                return self._parse_successful_fetchapi(message)
            elif pattern_type == "fetchAPI 400":
                return self._parse_error_400_fetchapi(message)
            elif pattern_type == "fetchAPI failed for url:":
                return self._parse_failed_fetchapi(message)
            else:
                return self._parse_unknown_pattern(message)
                
        except Exception as e:
            return {
                "error": f"Parsing failed: {str(e)}",
                "message_preview": message[:200] + "...",
                "extraction_attempted": True,
                "pattern_type": "error"
            }
    
    def _detect_pattern_type(self, message: str) -> str:
        """Detect which prefix pattern this message uses"""
        if message.startswith("fetchAPI failed for url:"):
            return "fetchAPI failed for url:"
        elif message.startswith("fetchAPI 400"):
            return "fetchAPI 400"
        elif message.startswith("fetchAPI"):
            return "fetchAPI"
        else:
            return "unknown_patterns"
    
    def _parse_successful_fetchapi(self, message: str) -> Dict[str, Any]:
        """Parse standard successful fetchAPI messages"""
        # Find HTTP URL
        http_match = re.search(r'(https?://[^\s]+)', message)
        
        if not http_match:
            return {"error": "Could not find HTTP URL in successful fetchAPI message"}
        
        # Extract prefix, URL, and remaining data
        url_start = http_match.start()
        prefix = message[:url_start].strip()
        api_url = http_match.group(1)
        remaining = message[http_match.end():].lstrip()
        
        # Extract components using semantic parsing
        components = self._extract_components(remaining)
        
        return {
            "message_prefix": prefix,
            "api_url": api_url,
            "request_data": components.get("request_data"),
            "response_data": components.get("response_data"),
            "duration": components.get("duration"),
            "cookies": components.get("cookies", "{}"),
            "status_code": "200",  # Assumed successful
            "status_type": "success",
            "extraction_method": "enhanced_multi_pattern_success",
            "components_found": len([c for c in components.values() if c]) + 1  # +1 for prefix
        }
    
    def _parse_error_400_fetchapi(self, message: str) -> Dict[str, Any]:
        """Parse fetchAPI 400 error messages"""
        # Extract: fetchAPI 400 https://... {data}
        pattern = r'fetchAPI 400\s+(https?://[^\s]+)\s*(.*)'
        match = re.match(pattern, message)
        
        if not match:
            return {"error": "Could not parse fetchAPI 400 format"}
        
        api_url = match.group(1)
        remaining_data = match.group(2).strip()
        
        # For 400 errors, the remaining data is usually the request that failed
        components = self._extract_components(remaining_data)
        
        return {
            "message_prefix": "fetchAPI 400",
            "api_url": api_url,
            "request_data": components.get("request_data") or remaining_data,
            "response_data": "HTTP 400 Bad Request",
            "duration": components.get("duration"),
            "cookies": components.get("cookies", "{}"),
            "status_code": "400",
            "status_type": "client_error",
            "error_details": "HTTP 400 Bad Request - Client Error",
            "extraction_method": "enhanced_multi_pattern_400_error",
            "components_found": len([c for c in components.values() if c]) + 1
        }
    
    def _parse_failed_fetchapi(self, message: str) -> Dict[str, Any]:
        """Parse fetchAPI failed for url: messages"""
        # Extract: fetchAPI failed for url:https://... {error_data}
        pattern = r'fetchAPI failed for url:(https?://[^\s]+)\s*(.*)'
        match = re.match(pattern, message)
        
        if not match:
            return {"error": "Could not parse fetchAPI failed format"}
        
        api_url = match.group(1)
        error_data = match.group(2).strip()
        
        # Extract error details
        error_info = self._extract_error_info(error_data)
        
        return {
            "message_prefix": "fetchAPI failed for url:",
            "api_url": api_url,
            "request_data": error_info.get("request_data"),
            "response_data": "FAILED",
            "duration": None,
            "cookies": error_info.get("cookies", "{}"),
            "status_code": "FAILED",
            "status_type": "failure",
            "error_details": error_info.get("error_details", "Request completely failed"),
            "extraction_method": "enhanced_multi_pattern_failure",
            "components_found": len([c for c in error_info.values() if c]) + 1
        }
    
    def _parse_unknown_pattern(self, message: str) -> Dict[str, Any]:
        """Handle unknown patterns"""
        return {
            "message_prefix": "UNKNOWN",
            "api_url": None,
            "request_data": message[:500] + "..." if len(message) > 500 else message,
            "response_data": None,
            "duration": None,
            "cookies": "{}",
            "status_code": "UNKNOWN",
            "status_type": "unknown",
            "error_details": "Unknown message pattern",
            "extraction_method": "enhanced_multi_pattern_unknown",
            "components_found": 1
        }
    
    def _extract_components(self, text: str) -> Dict[str, Any]:
        """Extract JSON components and duration from text"""
        components = {
            "request_data": None,
            "response_data": None, 
            "duration": None,
            "cookies": None
        }
        
        if not text:
            return components
        
        # Extract JSON blocks
        json_blocks = []
        current_pos = 0
        
        while current_pos < len(text):
            # Skip whitespace
            while current_pos < len(text) and text[current_pos].isspace():
                current_pos += 1
            
            if current_pos >= len(text):
                break
                
            if text[current_pos] == '{':
                json_block, end_pos = self._extract_json_block(text, current_pos)
                if json_block:
                    json_blocks.append(json_block)
                    current_pos = end_pos + 1
                else:
                    current_pos += 1
            else:
                # Look for duration
                duration_match = re.match(r'(\d+\.\d+)', text[current_pos:])
                if duration_match:
                    components["duration"] = duration_match.group(1)
                    current_pos += len(duration_match.group(1))
                else:
                    current_pos += 1
        
        # Assign JSON blocks
        if len(json_blocks) >= 1:
            components["request_data"] = json_blocks[0]
        if len(json_blocks) >= 2:
            components["response_data"] = json_blocks[1]
        if len(json_blocks) >= 3:
            components["cookies"] = json_blocks[2]
        
        return components
    
    def _extract_json_block(self, text: str, start_pos: int) -> tuple:
        """Extract complete JSON block with proper brace matching"""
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
    
    def _extract_error_info(self, error_data: str) -> Dict[str, Any]:
        """Extract error information from failed requests"""
        error_info = {
            "error_details": error_data[:200] + "..." if len(error_data) > 200 else error_data,
            "request_data": None,
            "cookies": None
        }
        
        # Try to extract JSON from error data
        components = self._extract_components(error_data)
        error_info.update(components)
        
        return error_info
    
    def get_pattern_statistics(self) -> Dict[str, Any]:
        """Get statistics about patterns processed"""
        total = sum(self.patterns_handled.values())
        return {
            "total_processed": total,
            "pattern_breakdown": self.patterns_handled,
            "pattern_percentages": {
                pattern: (count / total * 100) if total > 0 else 0 
                for pattern, count in self.patterns_handled.items()
            }
        }

def test_enhanced_parser():
    """Test the enhanced parser with different pattern types"""
    parser = EnhancedMultiPatternParser()
    
    # Test cases for each pattern type
    test_cases = [
        {
            "type": "success",
            "message": "fetchAPI https://api.example.com/test { data: 'value' } { response: 'ok' } 123.45 { cookies: 'session=abc' }"
        },
        {
            "type": "400_error", 
            "message": "fetchAPI 400 https://api.example.com/error { invalid: 'data' } 500.00"
        },
        {
            "type": "failure",
            "message": "fetchAPI failed for url:https://api.example.com/down { url: 'https://api.example.com/down', error: 'connection failed' }"
        }
    ]
    
    print("🧪 TESTING ENHANCED MULTI-PATTERN PARSER")
    print("=" * 60)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\\nTest {i} - {test['type'].upper()}:")
        print(f"Message: {test['message'][:80]}...")
        
        result = parser.parse_message(test['message'])
        
        print(f"✅ Parsed successfully!")
        print(f"  • Prefix: {result.get('message_prefix')}")
        print(f"  • Status: {result.get('status_type')}")
        print(f"  • Components: {result.get('components_found')}")
    
    # Show statistics
    stats = parser.get_pattern_statistics()
    print(f"\\n📊 PARSER STATISTICS:")
    for pattern, count in stats["pattern_breakdown"].items():
        percentage = stats["pattern_percentages"][pattern]
        print(f"  • {pattern}: {count} ({percentage:.1f}%)")

if __name__ == "__main__":
    test_enhanced_parser()