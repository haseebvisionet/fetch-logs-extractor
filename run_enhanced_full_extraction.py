#!/usr/bin/env python3
"""
PRODUCTION Full-Scale Enhanced Extraction Script
Handles ALL fetchAPI prefix variations with normalized extraction
"""
import csv
import json
import re
from typing import Dict, Any, List
from datetime import datetime

class ProductionEnhancedFetchAPIParser:
    def __init__(self):
        """Initialize parser with all known prefix patterns"""
        self.prefix_patterns = [
            # Order matters - most specific first!
            (r'^fetchAPI\s+failed(?:\s+for\s+url:?)?', 'fetchAPI failed'),  # "fetchAPI failed for url:"
            (r'^fetchAPI\s+\d+', 'fetchAPI 400'),  # "fetchAPI 400", "fetchAPI 500", etc.
            (r'^fetchAPI(?=\s+https?://)', 'fetchAPI'),  # "fetchAPI https://..." (lookahead for URL)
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
            "extraction_method": "error_handling_enhanced",
            "components_found": 1,  # Just the prefix
            "is_error": True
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
        
        # Extract components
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
            "components_found": len(components) + 2,  # +2 for prefix and URL
            "is_error": False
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

def run_full_enhanced_extraction():
    """Run enhanced extraction on ALL 36k+ logs with prefix normalization"""
    parser = ProductionEnhancedFetchAPIParser()
    
    print("🚀 STARTING FULL-SCALE ENHANCED EXTRACTION WITH PREFIX NORMALIZATION")
    print("🎯 Target: Handle ALL fetchAPI variations including 'fetchAPI failed for url:'")
    print("=" * 80)
    
    results = {
        "summary": {
            "total_rows_processed": 0,
            "successful_extractions": 0,
            "failed_extractions": 0,
            "error_messages": 0,
            "prefix_variations": {},
            "parser_type": "enhanced_semantic_parser_with_normalized_prefixes",
            "extraction_timestamp": datetime.now().isoformat()
        },
        "enhanced_results": []
    }
    
    # Process all rows from the FULL CSV
    print("📊 Opening full CSV file: fetchapi_logs.csv")
    with open('fetchapi_logs.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for i, row in enumerate(reader, 1):
            if i % 5000 == 0:  # Progress indicator for large file
                print(f"📋 Processing row {i}...")
            
            # Get original CSV data
            csv_data = dict(row)
            message = csv_data.get('Message', '')
            
            # Extract using enhanced parser
            extraction_result = parser.parse_message(message)
            
            # Track prefix variations
            prefix = extraction_result.get('message_prefix', 'unknown')
            if prefix not in results["summary"]["prefix_variations"]:
                results["summary"]["prefix_variations"][prefix] = 0
            results["summary"]["prefix_variations"][prefix] += 1
            
            # Create result entry
            result_entry = {
                "row_number": i,
                "original_csv_data": csv_data,
                "original_message": message,
                "enhanced_extraction": extraction_result,
                "success": "error" not in extraction_result
            }
            
            results["enhanced_results"].append(result_entry)
            results["summary"]["total_rows_processed"] += 1
            
            if result_entry["success"]:
                results["summary"]["successful_extractions"] += 1
                if extraction_result.get("is_error", False):
                    results["summary"]["error_messages"] += 1
            else:
                results["summary"]["failed_extractions"] += 1
    
    # Calculate success rate
    total = results["summary"]["total_rows_processed"]
    successful = results["summary"]["successful_extractions"]
    success_rate = (successful / total) * 100 if total > 0 else 0
    
    print("\\n" + "=" * 80)
    print("📊 ENHANCED EXTRACTION WITH PREFIX NORMALIZATION COMPLETE!")
    print("=" * 80)
    print(f"✅ Total rows: {total:,}")
    print(f"✅ Successful: {successful:,}")
    print(f"❌ Failed: {results['summary']['failed_extractions']:,}")
    print(f"⚠️  Error messages: {results['summary']['error_messages']:,}")
    print(f"📈 Success rate: {success_rate:.1f}%")
    
    print(f"\\n🎯 PREFIX VARIATIONS FOUND:")
    for prefix, count in results["summary"]["prefix_variations"].items():
        percentage = (count / total) * 100
        print(f"  • '{prefix}': {count:,} logs ({percentage:.2f}%)")
    
    # Save results
    output_file = 'ENHANCED_full_extraction_normalized_prefixes.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\\n💾 Results saved to: {output_file}")
    
    return results

if __name__ == "__main__":
    run_full_enhanced_extraction()