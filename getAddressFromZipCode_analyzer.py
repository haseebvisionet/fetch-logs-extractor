#!/usr/bin/env python3
"""
GetAddressFromZipCode API Response Analyzer
==========================================
Comprehensive analysis of GetAddressFromZipCode API responses including success, failure, and warning cases
"""

import json
import csv
import re
from collections import defaultdict, Counter
from datetime import datetime

class GetAddressFromZipCodeAnalyzer:
    def __init__(self):
        self.responses = {
            'success': [],      # fetchAPI responses
            'failed': [],       # fetchAPI failed responses  
            'warning': [],      # fetchAPI 400/error responses
            'other': []         # any other patterns
        }
        self.stats = {
            'total_found': 0,
            'success_count': 0,
            'failed_count': 0,
            'warning_count': 0,
            'other_count': 0
        }
        self.response_structures = defaultdict(list)
        self.status_codes = Counter()
        
    def classify_response_type(self, log_message):
        """Classify the response type based on log message patterns"""
        message = log_message.lower()
        
        if 'fetchapi failed' in message:
            return 'failed'
        elif 'fetchapi 400' in message or 'fetchapi 4' in message or 'error' in message:
            return 'warning'
        elif 'fetchapi' in message:
            return 'success'
        else:
            return 'other'
    
    def extract_response_data(self, log_message, response_type):
        """Extract response data based on type"""
        try:
            # Different patterns for different response types
            if response_type == 'success':
                # Pattern: fetchAPI URL response_data
                pattern = r'fetchAPI\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+(.+)'
                match = re.search(pattern, log_message, re.IGNORECASE)
                if match:
                    url = match.group(1)
                    response_data = match.group(2).strip()
                    
                    # Try to parse the response
                    parsed_response = self.parse_response_content(response_data)
                    
                    return {
                        'type': 'success',
                        'url': url,
                        'raw_response': response_data,
                        'parsed_response': parsed_response,
                        'size': len(response_data),
                        'timestamp': self.extract_timestamp(log_message)
                    }
                    
            elif response_type == 'failed':
                # Pattern: fetchAPI failed URL error_info
                pattern = r'fetchAPI failed\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+(.+)'
                match = re.search(pattern, log_message, re.IGNORECASE)
                if match:
                    url = match.group(1)
                    error_info = match.group(2).strip()
                    
                    return {
                        'type': 'failed',
                        'url': url,
                        'error_info': error_info,
                        'timestamp': self.extract_timestamp(log_message)
                    }
                    
            elif response_type == 'warning':
                # Pattern: fetchAPI 400/error URL error_data
                patterns = [
                    r'fetchAPI (4\d{2})\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+(.+)',
                    r'fetchAPI\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+.*?(4\d{2}|error).*?(.+)'
                ]
                
                for pattern in patterns:
                    match = re.search(pattern, log_message, re.IGNORECASE)
                    if match:
                        if len(match.groups()) == 3:
                            status_code = match.group(1) if match.group(1).isdigit() else 'error'
                            url = match.group(2)
                            error_data = match.group(3).strip()
                        else:
                            url = match.group(1)
                            status_code = match.group(2) if match.group(2).isdigit() else 'error'
                            error_data = match.group(3).strip() if len(match.groups()) > 2 else ''
                        
                        return {
                            'type': 'warning',
                            'status_code': status_code,
                            'url': url,
                            'error_data': error_data,
                            'timestamp': self.extract_timestamp(log_message)
                        }
            
            return None
        except Exception as e:
            print(f"Error extracting data: {e}")
            return None
    
    def parse_response_content(self, response_text):
        """Parse response content - try JSON first, then extract key info"""
        try:
            # Try direct JSON parsing
            return json.loads(response_text)
        except:
            pass
        
        try:
            # Try to find JSON objects in the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_content = json_match.group()
                # Try to balance braces
                balanced_json = self.extract_balanced_json(json_content, response_text)
                return json.loads(balanced_json)
        except:
            pass
        
        # If JSON parsing fails, extract key information manually
        return self.extract_key_info_manually(response_text)
    
    def extract_balanced_json(self, start_json, full_text):
        """Extract properly balanced JSON"""
        start_pos = full_text.find(start_json)
        if start_pos == -1:
            return start_json
        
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
    
    def extract_key_info_manually(self, text):
        """Extract key information when JSON parsing fails"""
        info = {}
        
        # Common patterns for address data
        patterns = {
            'context': r"'@odata\.context':\s*'([^']*)'",
            'value': r"'value':\s*(\[.*?\])",
            'count': r"'@odata\.count':\s*(\d+)",
            'ZipCode': r"'ZipCode':\s*'([^']*)'",
            'City': r"'City':\s*'([^']*)'",
            'State': r"'State':\s*'([^']*)'",
            'County': r"'County':\s*'([^']*)'",
        }
        
        for key, pattern in patterns.items():
            match = re.search(pattern, text)
            if match:
                info[key] = match.group(1)
        
        return info if info else text
    
    def extract_timestamp(self, log_message):
        """Extract timestamp from log message"""
        # Look for ISO timestamp pattern
        timestamp_pattern = r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z)'
        match = re.search(timestamp_pattern, log_message)
        return match.group(1) if match else None
    
    def analyze_csv_file(self, filename):
        """Analyze GetAddressFromZipCode responses in CSV file"""
        print("🔍 ANALYZING GetAddressFromZipCode API RESPONSES")
        print("=" * 60)
        
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for i, row in enumerate(csv_reader):
                    message = row.get('Message', '')
                    
                    # Check if this is a GetAddressFromZipCode API call
                    if 'GetAddressFromZipCode' in message:
                        self.stats['total_found'] += 1
                        
                        # Classify response type
                        response_type = self.classify_response_type(message)
                        
                        # Extract response data
                        response_data = self.extract_response_data(message, response_type)
                        
                        if response_data:
                            self.responses[response_type].append(response_data)
                            self.stats[f'{response_type}_count'] += 1
                            
                            # Track status codes for warnings
                            if response_type == 'warning' and 'status_code' in response_data:
                                self.status_codes[response_data['status_code']] += 1
                        
                        # Progress
                        if self.stats['total_found'] % 10 == 0:
                            print(f"📈 Found {self.stats['total_found']} GetAddressFromZipCode calls...")
                    
                    if i >= 10000:  # Limit for performance
                        break
                        
        except FileNotFoundError:
            print(f"❌ File not found: {filename}")
            return
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
        
        self.print_comprehensive_analysis()
    
    def print_comprehensive_analysis(self):
        """Print detailed analysis of all response types"""
        print("\n" + "=" * 60)
        print("📊 GetAddressFromZipCode API ANALYSIS RESULTS")
        print("=" * 60)
        
        # Summary stats
        total = self.stats['total_found']
        print(f"📋 Total GetAddressFromZipCode Calls Found: {total}")
        print(f"✅ Success (fetchAPI): {self.stats['success_count']}")
        print(f"❌ Failed (fetchAPI failed): {self.stats['failed_count']}")
        print(f"⚠️  Warning (fetchAPI 400/error): {self.stats['warning_count']}")
        print(f"❓ Other: {self.stats['other_count']}")
        
        if self.status_codes:
            print(f"\n📊 Status Code Breakdown:")
            for code, count in self.status_codes.most_common():
                print(f"   📌 {code}: {count} occurrences")
        
        # Detailed analysis for each type
        self.analyze_success_responses()
        self.analyze_failed_responses()
        self.analyze_warning_responses()
    
    def analyze_success_responses(self):
        """Analyze successful responses"""
        if not self.responses['success']:
            return
        
        print(f"\n🟢 SUCCESS RESPONSES ANALYSIS (fetchAPI)")
        print("-" * 50)
        
        success_responses = self.responses['success']
        print(f"📊 Total Success Responses: {len(success_responses)}")
        
        # Analyze response structures
        response_types = Counter()
        response_sizes = []
        
        print(f"\n📋 SUCCESS RESPONSE SAMPLES:")
        for i, response in enumerate(success_responses[:3]):  # Show first 3
            print(f"\n   🔍 Sample {i+1}:")
            print(f"      URL: {response['url']}")
            print(f"      Size: {response['size']} bytes")
            print(f"      Timestamp: {response.get('timestamp', 'N/A')}")
            
            if isinstance(response['parsed_response'], dict):
                response_types['structured_dict'] += 1
                print(f"      Structure: Dictionary with {len(response['parsed_response'])} keys")
                print(f"      Keys: {list(response['parsed_response'].keys())[:5]}...")
                
                # Show sample data
                if '@odata.context' in response['parsed_response']:
                    print(f"      Context: {response['parsed_response']['@odata.context']}")
                if 'value' in response['parsed_response']:
                    value = response['parsed_response']['value']
                    if isinstance(value, list):
                        print(f"      Records: {len(value)} address records")
                        if value:
                            sample_record = value[0]
                            if isinstance(sample_record, dict):
                                print(f"      Sample Address: {sample_record}")
            else:
                response_types['raw_string'] += 1
                print(f"      Structure: Raw string")
                print(f"      Preview: {str(response['parsed_response'])[:200]}...")
            
            response_sizes.append(response['size'])
        
        # Statistics
        if response_sizes:
            avg_size = sum(response_sizes) / len(response_sizes)
            print(f"\n📊 Success Response Statistics:")
            print(f"   📌 Average Size: {avg_size:.0f} bytes")
            print(f"   📌 Size Range: {min(response_sizes)} - {max(response_sizes)} bytes")
        
        print(f"\n📈 Response Type Breakdown:")
        for resp_type, count in response_types.items():
            percentage = (count / len(success_responses)) * 100
            print(f"   📌 {resp_type}: {count} ({percentage:.1f}%)")
    
    def analyze_failed_responses(self):
        """Analyze failed responses"""
        if not self.responses['failed']:
            return
        
        print(f"\n🔴 FAILED RESPONSES ANALYSIS (fetchAPI failed)")
        print("-" * 50)
        
        failed_responses = self.responses['failed']
        print(f"📊 Total Failed Responses: {len(failed_responses)}")
        
        print(f"\n📋 FAILED RESPONSE SAMPLES:")
        for i, response in enumerate(failed_responses[:3]):
            print(f"\n   🔍 Failure {i+1}:")
            print(f"      URL: {response['url']}")
            print(f"      Error: {response['error_info']}")
            print(f"      Timestamp: {response.get('timestamp', 'N/A')}")
    
    def analyze_warning_responses(self):
        """Analyze warning/error responses"""
        if not self.responses['warning']:
            return
        
        print(f"\n🟡 WARNING/ERROR RESPONSES ANALYSIS (fetchAPI 400/error)")
        print("-" * 50)
        
        warning_responses = self.responses['warning']
        print(f"📊 Total Warning/Error Responses: {len(warning_responses)}")
        
        print(f"\n📋 WARNING RESPONSE SAMPLES:")
        for i, response in enumerate(warning_responses[:3]):
            print(f"\n   🔍 Warning {i+1}:")
            print(f"      URL: {response['url']}")
            print(f"      Status Code: {response.get('status_code', 'N/A')}")
            print(f"      Error Data: {response['error_data']}")
            print(f"      Timestamp: {response.get('timestamp', 'N/A')}")

def main():
    """Main execution function"""
    analyzer = GetAddressFromZipCodeAnalyzer()
    
    # Test files
    test_files = [
        'fetchapi_logs_sample.csv',
        'fetchapi_logs.csv'
    ]
    
    for filename in test_files:
        try:
            analyzer.analyze_csv_file(filename)
            break
        except Exception as e:
            print(f"Could not process {filename}: {e}")
            continue
    
    print(f"\n🕒 Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()