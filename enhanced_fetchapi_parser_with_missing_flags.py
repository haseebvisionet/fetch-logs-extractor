#!/usr/bin/env python3
"""
ENHANCED FetchAPI Parser with Missing Flags Mechanism
Adds comprehensive missing data detection and alerting
"""
import re
import json
import csv
from typing import Dict, Any, List
from datetime import datetime

class EnhancedFetchAPIParserWithMissingFlags:
    def __init__(self):
        """Initialize parser with known prefix patterns"""
        self.prefix_patterns = [
            # Order matters - most specific first!
            (r'^fetchAPI\s+failed(?:\s+for\s+url:?)?', 'fetchAPI failed'),  # For "fetchAPI failed for url:"
            (r'^fetchAPI\s+\d+', 'fetchAPI 400'),  # For "fetchAPI 400"
            (r'^fetchAPI(?=\s+https?://)', 'fetchAPI'),  # For "fetchAPI https://..." (lookahead for URL)
            (r'^fetchAPI', 'fetchAPI'),  # Fallback for any other fetchAPI
        ]
        
        # Define critical fields that should be present
        self.critical_fields = [
            'message_prefix',
            'api_url',
            'request_data',
            'response_data',
            'duration'
        ]
        
    def parse_message(self, message: str) -> Dict[str, Any]:
        """Parse fetchAPI message with enhanced prefix normalization and missing flags"""
        try:
            result = self._enhanced_semantic_parse_with_flags(message)
            return self._add_missing_data_flags(result, message)
        except Exception as e:
            return {
                "error": f"Parsing failed: {str(e)}",
                "message_preview": message[:200] + "...",
                "extraction_attempted": True,
                "missing_data_flags": {
                    "prefix_missing": True,
                    "url_missing": True,
                    "request_data_missing": True,
                    "response_data_missing": True,
                    "duration_missing": True,
                    "cookies_missing": True,
                    "critical_failure": True,
                    "data_quality_alert": "CRITICAL - Complete parsing failure"
                }
            }
    
    def _enhanced_semantic_parse_with_flags(self, message: str) -> Dict[str, Any]:
        """Advanced semantic parsing with normalized prefix extraction"""
        
        # Extract and normalize the prefix
        normalized_prefix, remaining_message = self._extract_and_normalize_prefix(message)
        
        if not normalized_prefix:
            return {
                "error": "Not a fetchAPI message or unrecognized pattern",
                "raw_message": message,
                "prefix_detection_attempted": True
            }
        
        print(f"🎯 NORMALIZED PREFIX: '{normalized_prefix}'")
        
        # For error cases, handle differently
        if normalized_prefix in ['fetchAPI 400', 'fetchAPI failed']:
            return self._handle_error_message_with_flags(normalized_prefix, remaining_message, message)
        
        # For successful fetchAPI messages, extract URL and components
        return self._handle_success_message_with_flags(normalized_prefix, remaining_message)
    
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
    
    def _handle_error_message_with_flags(self, normalized_prefix: str, remaining_message: str, original_message: str) -> Dict[str, Any]:
        """Handle error fetchAPI messages with missing data tracking"""
        result = {
            "message_prefix": normalized_prefix,
            "api_url": None,
            "request_data": None,
            "response_data": None,
            "duration": None,
            "cookies": None,
            "error_details": remaining_message if remaining_message else "No additional details",
            "original_message": original_message,
            "extraction_method": "error_handling_with_flags",
            "components_found": 1,  # Just the prefix
            "message_type": "error"
        }
        
        # Try to extract URL from error message if present
        url_match = re.search(r'(https?://[^\s]+)', remaining_message)
        if url_match:
            result["api_url"] = url_match.group(1)
            result["components_found"] += 1
        
        return result
    
    def _handle_success_message_with_flags(self, normalized_prefix: str, remaining_message: str) -> Dict[str, Any]:
        """Handle successful fetchAPI messages with missing data tracking"""
        
        # Extract HTTP URL
        http_pattern = r'(https?://[^\s]+)'
        http_match = re.search(http_pattern, remaining_message)
        
        if not http_match:
            return {
                "error": "Could not find HTTP URL in message",
                "message_prefix": normalized_prefix,
                "url_extraction_attempted": True,
                "raw_remaining": remaining_message[:200] + "..."
            }
        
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
        
        result = self._assign_components_with_tracking(normalized_prefix, api_url, components, after_url)
        result["message_type"] = "success"
        return result
    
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
    
    def _assign_components_with_tracking(self, prefix: str, api_url: str, components: list, original_text: str) -> Dict[str, Any]:
        """Assign extracted components to their proper fields with component tracking"""
        result = {
            "message_prefix": prefix,
            "api_url": api_url,
            "request_data": None,
            "response_data": None,
            "duration": None,
            "cookies": None,
            "extraction_method": "enhanced_semantic_parsing_with_flags",
            "components_found": len(components) + 2,  # +2 for prefix and URL
            "components_detected": {
                "json_blocks": 0,
                "duration_values": 0,
                "undefined_values": 0
            }
        }
        
        json_blocks = []
        durations = []
        
        for comp_type, comp_value in components:
            if comp_type == 'json':
                json_blocks.append(comp_value)
                result["components_detected"]["json_blocks"] += 1
            elif comp_type == 'duration':
                durations.append(comp_value)
                result["components_detected"]["duration_values"] += 1
            elif comp_type == 'undefined':
                result["response_data"] = "undefined"
                result["components_detected"]["undefined_values"] += 1
        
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
    
    def _add_missing_data_flags(self, result: Dict[str, Any], original_message: str) -> Dict[str, Any]:
        """Add comprehensive missing data flags and quality alerts"""
        
        missing_flags = {
            "prefix_missing": False,
            "url_missing": False,
            "request_data_missing": False,
            "response_data_missing": False,
            "duration_missing": False,
            "cookies_missing": False,
            "critical_failure": False,
            "data_quality_alert": None,
            "missing_components": [],
            "data_completeness_score": 0.0
        }
        
        # Track what's missing
        missing_components = []
        total_expected_components = 6  # prefix, url, request_data, response_data, duration, cookies
        found_components = 0
        
        # Check each critical field
        if not result.get("message_prefix"):
            missing_flags["prefix_missing"] = True
            missing_components.append("message_prefix")
        else:
            found_components += 1
            
        if not result.get("api_url"):
            missing_flags["url_missing"] = True
            missing_components.append("api_url")
        else:
            found_components += 1
            
        if not result.get("request_data"):
            missing_flags["request_data_missing"] = True
            missing_components.append("request_data")
        else:
            found_components += 1
            
        if not result.get("response_data") or result.get("response_data") == "undefined":
            missing_flags["response_data_missing"] = True
            missing_components.append("response_data")
        else:
            found_components += 1
            
        if not result.get("duration"):
            missing_flags["duration_missing"] = True
            missing_components.append("duration")
        else:
            found_components += 1
            
        if not result.get("cookies") or result.get("cookies") == "{}":
            missing_flags["cookies_missing"] = True
            missing_components.append("cookies")
        else:
            found_components += 1
        
        # Calculate data completeness score
        missing_flags["data_completeness_score"] = (found_components / total_expected_components) * 100
        missing_flags["missing_components"] = missing_components
        
        # Determine data quality alerts
        if result.get("error") or missing_flags["prefix_missing"] or missing_flags["url_missing"]:
            missing_flags["critical_failure"] = True
            missing_flags["data_quality_alert"] = "CRITICAL - Essential data missing (prefix/URL)"
        elif len(missing_components) >= 4:
            missing_flags["data_quality_alert"] = "HIGH - Most data fields missing"
        elif len(missing_components) >= 2:
            missing_flags["data_quality_alert"] = "MEDIUM - Multiple data fields missing"
        elif len(missing_components) == 1:
            missing_flags["data_quality_alert"] = "LOW - One data field missing"
        else:
            missing_flags["data_quality_alert"] = "GOOD - All expected data present"
        
        # Add additional context for specific missing patterns
        if missing_flags["prefix_missing"]:
            missing_flags["possible_logging_change"] = "Prefix pattern may have changed - review logging format"
        
        if missing_flags["url_missing"] and not missing_flags["prefix_missing"]:
            missing_flags["possible_url_format_change"] = "URL extraction failed - possible URL format change"
        
        if missing_flags["duration_missing"] and result.get("message_type") == "success":
            missing_flags["possible_timing_logging_change"] = "Duration logging may have changed"
        
        # Add missing flags to result
        result["missing_data_flags"] = missing_flags
        
        return result

def test_enhanced_parser_with_missing_flags():
    """Test the enhanced parser with missing flags functionality"""
    parser = EnhancedFetchAPIParserWithMissingFlags()
    
    print("🚀 TESTING ENHANCED PARSER WITH MISSING FLAGS")
    print("=" * 80)
    
    # Test cases for different scenarios including missing data
    test_messages = [
        # Complete message
        "fetchAPI https://example.com/api { data: 'test' } { response: 'ok' } 123.45 { cookies: 'data' }",
        # Missing duration
        "fetchAPI https://example.com/api { data: 'test' } { response: 'ok' }",
        # Only URL
        "fetchAPI https://example.com/api",
        # Error case
        "fetchAPI 400 https://example.com/api",
        # Normalized prefix case
        "fetchAPI failed for url: https://example.com/api/error",
        # No URL found
        "fetchAPI some text without url",
        # Not a fetchAPI message
        "random log message"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n{'='*60}")
        print(f"TEST CASE {i}")
        print(f"{'='*60}")
        print(f"Input: {message}")
        
        result = parser.parse_message(message)
        
        print(f"✅ PREFIX: '{result.get('message_prefix', 'NULL')}'")
        print(f"🌐 URL: {result.get('api_url', 'NULL')}")
        
        # Show missing flags
        flags = result.get('missing_data_flags', {})
        print(f"\n🚨 MISSING DATA FLAGS:")
        print(f"   • Completeness Score: {flags.get('data_completeness_score', 0):.1f}%")
        print(f"   • Quality Alert: {flags.get('data_quality_alert', 'None')}")
        print(f"   • Missing Components: {flags.get('missing_components', [])}")
        print(f"   • Critical Failure: {flags.get('critical_failure', False)}")
        
        if flags.get('possible_logging_change'):
            print(f"   ⚠️  {flags['possible_logging_change']}")
        if flags.get('possible_url_format_change'):
            print(f"   ⚠️  {flags['possible_url_format_change']}")

if __name__ == "__main__":
    test_enhanced_parser_with_missing_flags()