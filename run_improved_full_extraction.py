#!/usr/bin/env python3
"""
PRODUCTION Full-Scale Improved Extraction Script
NOW WITH PREFIX CAPTURE!
"""
import csv
import json
import re
from typing import Dict, Any, List
from datetime import datetime

class ProductionImprovedFetchAPIParser:
    def __init__(self):
        self.patterns_tested = []
        
    def parse_message(self, message: str) -> Dict[str, Any]:
        """Parse fetchAPI message using improved extraction"""
        try:
            return self._semantic_parse(message)
        except Exception as e:
            return {
                "error": f"Parsing failed: {str(e)}",
                "message_preview": message[:200] + "...",
                "extraction_attempted": True
            }
    
    def _semantic_parse(self, message: str) -> Dict[str, Any]:
        """Advanced semantic parsing with PREFIX extraction"""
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
        
        # Extract components
        components = []
        current_pos = 0
        
        while current_pos < len(remaining):
            while current_pos < len(remaining) and remaining[current_pos].isspace():
                current_pos += 1
            
            if current_pos >= len(remaining):
                break
                
            if remaining[current_pos] == '{':
                json_block, end_pos = self._extract_json_block(remaining, current_pos)
                if json_block:
                    components.append(('json', json_block))
                    current_pos = end_pos + 1
                else:
                    current_pos += 1
                    
            elif remaining[current_pos:current_pos+9] == 'undefined':
                components.append(('undefined', 'undefined'))
                current_pos += 9
                
            else:
                duration_match = re.match(r'(\d+\.\d+)', remaining[current_pos:])
                if duration_match:
                    components.append(('duration', duration_match.group(1)))
                    current_pos += len(duration_match.group(1))
                else:
                    current_pos += 1
        
        return self._assign_components(prefix, api_url, components, remaining)
    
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
        """Assign extracted components including PREFIX"""
        result = {
            "message_prefix": prefix,  # 🎯 NEW: Capture the prefix!
            "api_url": api_url,
            "request_data": None,
            "response_data": None,
            "duration": None,
            "cookies": None,
            "extraction_method": "improved_semantic_parsing_with_prefix",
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

def run_full_improved_extraction():
    """Run improved extraction on ALL 199 logs"""
    parser = ProductionImprovedFetchAPIParser()
    
    print("🚀 STARTING FULL-SCALE IMPROVED EXTRACTION WITH PREFIX CAPTURE")
    print("=" * 80)
    
    results = {
        "summary": {
            "total_rows_processed": 0,
            "successful_extractions": 0,
            "failed_extractions": 0,
            "parser_type": "improved_semantic_parser_with_prefix",
            "extraction_timestamp": datetime.now().isoformat()
        },
        "improved_results": []
    }
    
    # Process all rows
    with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for i, row in enumerate(reader, 1):
            print(f"📋 Processing row {i}...", end=" ")
            
            # Get original CSV data
            csv_data = dict(row)
            message = csv_data.get('Message', '')
            
            # Extract using improved parser
            extraction_result = parser.parse_message(message)
            
            # Create result entry
            result_entry = {
                "row_number": i,
                "original_csv_data": csv_data,
                "original_message": message,
                "improved_extraction": extraction_result,
                "success": "error" not in extraction_result
            }
            
            results["improved_results"].append(result_entry)
            results["summary"]["total_rows_processed"] += 1
            
            if result_entry["success"]:
                results["summary"]["successful_extractions"] += 1
                components = extraction_result.get("components_found", 0)
                print(f"✅ Success! ({components} components)")
            else:
                results["summary"]["failed_extractions"] += 1
                print("❌ Failed!")
    
    # Calculate success rate
    total = results["summary"]["total_rows_processed"]
    successful = results["summary"]["successful_extractions"]
    success_rate = (successful / total) * 100 if total > 0 else 0
    
    print("\\n" + "=" * 80)
    print("📊 IMPROVED EXTRACTION COMPLETE!")
    print("=" * 80)
    print(f"✅ Total rows: {total}")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {results['summary']['failed_extractions']}")
    print(f"📈 Success rate: {success_rate:.1f}%")
    
    # Save results
    output_file = 'IMPROVED_extraction_results_with_prefix.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Results saved to: {output_file}")
    
    # Show sample of improvements
    print("\\n🎯 SAMPLE OF PREFIX EXTRACTIONS:")
    print("-" * 50)
    for i, result in enumerate(results["improved_results"][:5]):
        extraction = result["improved_extraction"]
        if "message_prefix" in extraction:
            print(f"Row {result['row_number']}: PREFIX = '{extraction['message_prefix']}'")
    
    return results

if __name__ == "__main__":
    run_full_improved_extraction()