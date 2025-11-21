#!/usr/bin/env python3
"""
Enhanced Response Extraction Validator
=====================================
Improved validation with better JSON parsing and detailed analysis
"""

import json
import csv
import re
from collections import Counter
from datetime import datetime

class EnhancedResponseValidator:
    def __init__(self):
        self.stats = {
            'total_logs': 0,
            'fetchapi_logs': 0,
            'successful_extractions': 0,
            'failed_extractions': 0,
            'json_parsed': 0,
            'js_object_parsed': 0,
            'raw_string': 0,
            'empty_responses': 0
        }
        self.parsing_method_stats = Counter()
        self.failure_examples = []
        self.response_samples = []
        
    def advanced_json_extraction(self, response_text):
        """Advanced JSON extraction with multiple parsing strategies"""
        
        # Strategy 1: Direct JSON parsing
        try:
            parsed = json.loads(response_text)
            return parsed, 'json'
        except json.JSONDecodeError:
            pass
        
        # Strategy 2: Find JSON object patterns
        json_patterns = [
            r'\{.*\}',  # Object
            r'\[.*\]'   # Array
        ]
        
        for pattern in json_patterns:
            matches = re.findall(pattern, response_text, re.DOTALL)
            if matches:
                for match in matches:
                    try:
                        parsed = json.loads(match)
                        return parsed, 'extracted_json'
                    except json.JSONDecodeError:
                        continue
        
        # Strategy 3: JavaScript object literal conversion
        try:
            # Clean up common JS patterns for JSON conversion
            cleaned = response_text.strip()
            
            # Handle cases where response starts with { or [
            if cleaned.startswith('{') or cleaned.startswith('['):
                # Fix common JS object issues
                cleaned = re.sub(r'(\w+):\s*([^,}\]]+)', self._fix_js_value, cleaned)
                cleaned = re.sub(r"'([^']*)'", r'"\1"', cleaned)  # Single quotes to double
                cleaned = re.sub(r'undefined', 'null', cleaned)
                
                parsed = json.loads(cleaned)
                return parsed, 'js_object_literal'
        except (json.JSONDecodeError, Exception):
            pass
        
        # Strategy 4: Return as raw string
        return response_text, 'raw_string'
    
    def _fix_js_value(self, match):
        """Fix JavaScript values for JSON compatibility"""
        key = match.group(1)
        value = match.group(2).strip()
        
        # Handle different value types
        if value in ['true', 'false', 'null']:
            return f'"{key}": {value}'
        elif value == 'undefined':
            return f'"{key}": null'
        elif value.isdigit() or '.' in value:
            return f'"{key}": {value}'
        elif value.startswith('"') and value.endswith('"'):
            return f'"{key}": {value}'
        elif value.startswith("'") and value.endswith("'"):
            return f'"{key}": "{value[1:-1]}"'
        else:
            return f'"{key}": "{value}"'
    
    def extract_and_analyze_response(self, log_message):
        """Extract and analyze response with detailed breakdown"""
        
        # Extract fetchAPI pattern
        fetch_pattern = r'fetchAPI\s+(https?://[^\s]+)\s+(.+)'
        match = re.match(fetch_pattern, log_message.strip())
        
        if not match:
            return None, "No fetchAPI pattern found"
        
        url = match.group(1)
        response_part = match.group(2).strip()
        
        if not response_part:
            return None, "Empty response part"
        
        # Advanced parsing
        parsed_response, parsing_method = self.advanced_json_extraction(response_part)
        
        # Analyze response structure
        analysis = {
            'url': url,
            'response': parsed_response,
            'parsing_method': parsing_method,
            'raw_size': len(response_part),
            'is_structured': parsing_method in ['json', 'extracted_json', 'js_object_literal']
        }
        
        # Add structure analysis for structured responses
        if analysis['is_structured'] and isinstance(parsed_response, (dict, list)):
            if isinstance(parsed_response, dict):
                analysis['property_count'] = len(parsed_response)
                analysis['top_properties'] = list(parsed_response.keys())[:10]
            elif isinstance(parsed_response, list):
                analysis['array_length'] = len(parsed_response)
                analysis['sample_items'] = parsed_response[:3] if parsed_response else []
        
        return analysis, None
    
    def analyze_csv_file(self, filename):
        """Analyze responses in CSV file with detailed breakdown"""
        print(f"🔍 ENHANCED RESPONSE EXTRACTION ANALYSIS: {filename}")
        print("=" * 70)
        
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for i, row in enumerate(csv_reader):
                    if i >= 1000:  # Limit for performance
                        print("⏭️  Limited analysis to first 1000 rows")
                        break
                    
                    message = row.get('Message', '')
                    self.stats['total_logs'] += 1
                    
                    if not message.strip().startswith('fetchAPI'):
                        continue
                    
                    self.stats['fetchapi_logs'] += 1
                    
                    # Extract and analyze
                    analysis, error = self.extract_and_analyze_response(message)
                    
                    if analysis is None:
                        self.stats['failed_extractions'] += 1
                        if len(self.failure_examples) < 5:
                            self.failure_examples.append({
                                'error': error,
                                'sample': message[:200] + '...'
                            })
                        continue
                    
                    # Update stats
                    self.stats['successful_extractions'] += 1
                    method = analysis['parsing_method']
                    self.parsing_method_stats[method] += 1
                    
                    if method in ['json', 'extracted_json']:
                        self.stats['json_parsed'] += 1
                    elif method == 'js_object_literal':
                        self.stats['js_object_parsed'] += 1
                    else:
                        self.stats['raw_string'] += 1
                    
                    if analysis['raw_size'] == 0:
                        self.stats['empty_responses'] += 1
                    
                    # Collect samples for analysis
                    if len(self.response_samples) < 10:
                        self.response_samples.append({
                            'url': analysis['url'],
                            'parsing_method': method,
                            'size': analysis['raw_size'],
                            'structured': analysis['is_structured'],
                            'sample_response': str(analysis['response'])[:200] + '...' if len(str(analysis['response'])) > 200 else str(analysis['response'])
                        })
                    
                    # Progress indicator
                    if (i + 1) % 100 == 0:
                        print(f"📈 Processed {i + 1} logs... Found {self.stats['fetchapi_logs']} fetchAPI calls")
        
        except FileNotFoundError:
            print(f"❌ File not found: {filename}")
            return
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
        
        self.print_detailed_results()
    
    def print_detailed_results(self):
        """Print comprehensive analysis results"""
        print("\n" + "=" * 70)
        print("📊 ENHANCED RESPONSE EXTRACTION ANALYSIS RESULTS")
        print("=" * 70)
        
        # Basic stats
        total = self.stats['total_logs']
        fetchapi = self.stats['fetchapi_logs']
        success = self.stats['successful_extractions']
        
        print(f"📋 Total Logs Analyzed: {total:,}")
        print(f"🎯 FetchAPI Logs Found: {fetchapi:,}")
        
        if fetchapi > 0:
            success_rate = (success / fetchapi) * 100
            print(f"✅ Successful Extractions: {success:,} ({success_rate:.1f}%)")
            print(f"❌ Failed Extractions: {self.stats['failed_extractions']:,}")
            
            print(f"\n🔧 PARSING METHOD BREAKDOWN:")
            for method, count in self.parsing_method_stats.most_common():
                percentage = (count / success) * 100
                icon = "📦" if method == 'raw_string' else "🔗" if 'json' in method else "⚙️"
                print(f"   {icon} {method}: {count:,} ({percentage:.1f}%)")
            
            # Structured vs Unstructured
            structured = self.stats['json_parsed'] + self.stats['js_object_parsed']
            if structured > 0:
                struct_rate = (structured / success) * 100
                print(f"\n📈 STRUCTURE ANALYSIS:")
                print(f"   🏗️  Structured Responses: {structured:,} ({struct_rate:.1f}%)")
                print(f"   📄 Raw String Responses: {self.stats['raw_string']:,} ({100-struct_rate:.1f}%)")
            
            # Quality indicators
            if self.stats['empty_responses'] > 0:
                print(f"\n⚠️  QUALITY ISSUES:")
                print(f"   📌 Empty Responses: {self.stats['empty_responses']:,}")
            
            # Sample responses
            if self.response_samples:
                print(f"\n🔍 RESPONSE SAMPLES:")
                for i, sample in enumerate(self.response_samples[:5], 1):
                    print(f"   {i}. Method: {sample['parsing_method']}")
                    print(f"      URL: {sample['url'][:60]}...")
                    print(f"      Size: {sample['size']} bytes | Structured: {sample['structured']}")
                    print(f"      Sample: {sample['sample_response']}")
                    print()
            
            # Failure examples
            if self.failure_examples:
                print(f"\n🚨 PARSING FAILURES:")
                for i, failure in enumerate(self.failure_examples, 1):
                    print(f"   {i}. Error: {failure['error']}")
                    print(f"      Sample: {failure['sample']}")
                    print()
        
        print(f"\n🕒 Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    """Main execution"""
    validator = EnhancedResponseValidator()
    
    # Test files in order of preference
    test_files = [
        'fetchapi_logs_sample.csv',
        'fetchapi_logs.csv'
    ]
    
    for filename in test_files:
        try:
            validator.analyze_csv_file(filename)
            break
        except Exception as e:
            print(f"Could not process {filename}: {e}")
            continue

if __name__ == "__main__":
    main()