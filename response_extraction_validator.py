#!/usr/bin/env python3
"""
Response Extraction Validator
============================
Comprehensive validation of response extraction across all log entries
"""

import json
import csv
import re
from collections import Counter
from datetime import datetime

class ResponseExtractionValidator:
    def __init__(self):
        self.stats = {
            'total_logs': 0,
            'fetchapi_logs': 0,
            'successful_extractions': 0,
            'failed_extractions': 0,
            'malformed_responses': 0,
            'empty_responses': 0,
            'parsing_errors': 0
        }
        self.failure_examples = []
        self.parsing_method_stats = Counter()
        
    def extract_response_content(self, log_message):
        """Extract response content from fetchAPI log message"""
        try:
            # Look for fetchAPI pattern
            fetch_pattern = r'fetchAPI\s+(https?://[^\s]+)\s+(.+)'
            match = re.match(fetch_pattern, log_message.strip())
            
            if not match:
                return None, "No fetchAPI pattern found"
                
            url = match.group(1)
            response_part = match.group(2).strip()
            
            if not response_part:
                return None, "Empty response part"
                
            # Try to parse as JSON first
            try:
                parsed = json.loads(response_part)
                return {
                    'url': url,
                    'response': parsed,
                    'parsing_method': 'json',
                    'size': len(response_part)
                }, None
            except json.JSONDecodeError:
                pass
                
            # Try to parse as JavaScript object literal
            try:
                # Clean up common JS object patterns
                cleaned = response_part
                
                # Handle common patterns that aren't valid JSON
                cleaned = re.sub(r"(\w+):", r'"\1":', cleaned)  # Add quotes to keys
                cleaned = re.sub(r"'([^']*)'", r'"\1"', cleaned)  # Convert single quotes
                cleaned = re.sub(r'undefined', 'null', cleaned)  # Convert undefined
                cleaned = re.sub(r'true', 'true', cleaned)  # Keep boolean true
                cleaned = re.sub(r'false', 'false', cleaned)  # Keep boolean false
                
                parsed = json.loads(cleaned)
                return {
                    'url': url,
                    'response': parsed,
                    'parsing_method': 'js_object_literal',
                    'size': len(response_part)
                }, None
            except json.JSONDecodeError:
                pass
                
            # If all parsing fails, treat as raw string
            return {
                'url': url,
                'response': response_part,
                'parsing_method': 'raw_string',
                'size': len(response_part)
            }, None
            
        except Exception as e:
            return None, f"Parsing error: {str(e)}"
    
    def validate_log_entry(self, log_message):
        """Validate a single log entry"""
        self.stats['total_logs'] += 1
        
        # Check if it's a fetchAPI log
        if not log_message.strip().startswith('fetchAPI'):
            return {'type': 'not_fetchapi', 'success': False}
            
        self.stats['fetchapi_logs'] += 1
        
        # Try to extract response
        result, error = self.extract_response_content(log_message)
        
        if result is None:
            self.stats['failed_extractions'] += 1
            if len(self.failure_examples) < 10:  # Keep first 10 failures as examples
                self.failure_examples.append({
                    'log': log_message[:200] + '...' if len(log_message) > 200 else log_message,
                    'error': error
                })
            return {'type': 'extraction_failed', 'success': False, 'error': error}
        
        # Successful extraction
        self.stats['successful_extractions'] += 1
        self.parsing_method_stats[result['parsing_method']] += 1
        
        # Check response quality
        quality_issues = []
        
        if result['size'] == 0:
            self.stats['empty_responses'] += 1
            quality_issues.append('empty_response')
            
        if result['size'] < 10:
            quality_issues.append('very_small_response')
            
        if isinstance(result['response'], str) and result['response'].strip() in ['{}', '[]', 'null', '']:
            quality_issues.append('trivial_response')
            
        return {
            'type': 'extraction_success',
            'success': True,
            'parsing_method': result['parsing_method'],
            'response_size': result['size'],
            'quality_issues': quality_issues,
            'url': result['url']
        }
    
    def analyze_csv_file(self, filename):
        """Analyze all logs in CSV file"""
        print(f"🔍 ANALYZING RESPONSE EXTRACTION IN: {filename}")
        print("=" * 60)
        
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for i, row in enumerate(csv_reader):
                    if i >= 1000:  # Limit for performance
                        print("⏭️  Limited analysis to first 1000 rows")
                        break
                        
                    message = row.get('Message', '')
                    self.validate_log_entry(message)
                    
                    # Progress indicator
                    if (i + 1) % 100 == 0:
                        print(f"📈 Processed {i + 1} logs...")
                        
        except FileNotFoundError:
            print(f"❌ File not found: {filename}")
            return
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
            
        self.print_analysis_results()
    
    def print_analysis_results(self):
        """Print comprehensive analysis results"""
        print("\n" + "=" * 60)
        print("📊 RESPONSE EXTRACTION ANALYSIS RESULTS")
        print("=" * 60)
        
        # Basic stats
        print(f"📋 Total Logs Analyzed: {self.stats['total_logs']:,}")
        print(f"🎯 FetchAPI Logs Found: {self.stats['fetchapi_logs']:,}")
        
        if self.stats['fetchapi_logs'] > 0:
            success_rate = (self.stats['successful_extractions'] / self.stats['fetchapi_logs']) * 100
            print(f"✅ Successful Extractions: {self.stats['successful_extractions']:,} ({success_rate:.1f}%)")
            print(f"❌ Failed Extractions: {self.stats['failed_extractions']:,}")
            
            print(f"\n🔧 PARSING METHOD BREAKDOWN:")
            for method, count in self.parsing_method_stats.most_common():
                percentage = (count / self.stats['successful_extractions']) * 100
                print(f"   📌 {method}: {count:,} ({percentage:.1f}%)")
                
            # Quality issues
            if self.stats['empty_responses'] > 0:
                print(f"\n⚠️  Quality Issues:")
                print(f"   📌 Empty Responses: {self.stats['empty_responses']:,}")
                print(f"   📌 Malformed Responses: {self.stats['malformed_responses']:,}")
            
            # Failure examples
            if self.failure_examples:
                print(f"\n🚨 FAILURE EXAMPLES:")
                for i, example in enumerate(self.failure_examples[:5], 1):
                    print(f"   {i}. Error: {example['error']}")
                    print(f"      Log: {example['log']}")
                    print()
                    
        else:
            print("❌ No fetchAPI logs found in the dataset!")

def main():
    """Main execution function"""
    validator = ResponseExtractionValidator()
    
    # Test files
    test_files = [
        'fetchapi_logs_sample.csv',
        'fetchapi_logs.csv'
    ]
    
    for filename in test_files:
        try:
            validator.analyze_csv_file(filename)
            break  # Use first available file
        except Exception as e:
            print(f"Could not process {filename}: {e}")
            continue
    
    print(f"\n🕒 Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()