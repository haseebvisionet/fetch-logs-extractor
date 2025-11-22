#!/usr/bin/env python3
"""
Enhanced FetchAPI Extractor with Actual Values
Extracts actual property values from request/response data for comprehensive AI analysis
"""

import csv
import json
import re
import os
from datetime import datetime
import statistics

class EnhancedFetchAPIExtractor:
    def __init__(self):
        # D365 API operation patterns (same as before)
        self.d365_api_patterns = {
            'UpdateCartLines': r'/UpdateCartLines\?',
            'AddCartLines': r'/AddCartLines\?',
            'RemoveCartLines': r'/RemoveCartLines\?',
            'GetCardPaymentAcceptPoint': r'/GetCardPaymentAcceptPoint\?',
            'RetrieveCardPaymentAcceptResult': r'/RetrieveCardPaymentAcceptResult\?',
            'UpdateLineDeliverySpecifications': r'/UpdateLineDeliverySpecifications\?',
            'Checkout': r'/Checkout\?',
            'Copy': r'/Copy\?',
            'GetActivePrices': r'/GetActivePrices\?',
            'GetByIds': r'/GetByIds\?',
            'GetCategoryPaths': r'/GetCategoryPaths\?',
            'GetAddressFromZipCode': r'/GetAddressFromZipCode\?',
            'GetStateProvinces': r'/GetStateProvinces\?',
            'MFIATPInventoryDynamic': r'/ATP/MFIATPInventoryDynamic\?',
            'GetSalesOrderDetailsByTransactionId': r'/GetSalesOrderDetailsByTransactionId',
            'MFIEmailSubscription': r'/MFIEmailSubscription\?',
            'MFIUpdateConfirmationPageStatus': r'/MFIUpdateConfirmationPageStatus\?',
            'AffirmPromoAPI': r'affirm\.com/api/promos',
            'MicrosoftMapsAPI': r'atlas\.microsoft\.com/search',
            'UnbxdRecommendationAPI': r'recommendations\.unbxd\.io',
        }
        
        self.cart_operation_patterns = {
            'GetCart': r'/Carts\([^)]+\)\?api-version',
        }

    def extract_d365_operation_name(self, url):
        """Extract proper D365 operation name from URL"""
        if not url:
            return 'Unknown'
            
        for operation_name, pattern in self.d365_api_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return operation_name
                
        for operation_name, pattern in self.cart_operation_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return operation_name
                
        if 'dynamics.com' in url.lower():
            path_match = re.search(r'/Commerce/([^/?]+)', url)
            if path_match:
                return f"D365_{path_match.group(1)}"
            return 'D365_Unknown'
            
        return 'Unknown'

    def parse_fetchapi_components(self, message):
        """Parse fetchAPI message into components with better value extraction"""
        if not message or 'fetchAPI' not in message:
            return None, None, None, None, None
            
        fetchapi_pos = message.find('fetchAPI')
        after_fetchapi = message[fetchapi_pos + 8:].strip()
        
        url_match = re.match(r'(\S+)\s*(.*)', after_fetchapi)
        if not url_match:
            return None, None, None, None, None
            
        url = url_match.group(1)
        remaining = url_match.group(2).strip()
        
        # Enhanced component parsing
        components = self.extract_components_with_values(remaining)
        
        return url, components.get('response'), components.get('request'), components.get('timing'), components.get('headers')

    def extract_components_with_values(self, text):
        """Extract components with actual values preserved"""
        components = {
            'response': None,
            'request': None,
            'timing': None,
            'headers': None
        }
        
        # Find JSON objects and preserve their content
        json_objects = []
        numbers = []
        
        i = 0
        while i < len(text):
            if text[i] == '{':
                # Extract complete JSON object with content
                brace_count = 0
                start = i
                while i < len(text):
                    if text[i] == '{':
                        brace_count += 1
                    elif text[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            json_content = text[start:i+1]
                            json_objects.append(json_content)
                            i += 1
                            break
                    i += 1
            elif text[i:i+1].isdigit() or text[i] == '.':
                # Extract timing numbers
                start = i
                while i < len(text) and (text[i].isdigit() or text[i] == '.'):
                    i += 1
                num_str = text[start:i]
                if re.match(r'^\d+(\.\d+)?$', num_str):
                    numbers.append(float(num_str))
            else:
                i += 1
                
        # Assign components intelligently
        if json_objects:
            # First object is usually the response (typically larger)
            components['response'] = json_objects[0]
            
            if len(json_objects) >= 2:
                # Second object could be request or small headers
                second_obj = json_objects[1]
                if len(second_obj) < 50:  # Small object likely headers/metadata
                    components['headers'] = second_obj
                else:
                    components['request'] = second_obj
                    
            if len(json_objects) >= 3:
                # Third object is usually headers if we have request
                components['headers'] = json_objects[2]
                
        if numbers:
            components['timing'] = numbers[0]
            
        return components

    def extract_actual_values(self, json_str, max_depth=3, current_depth=0):
        """Extract actual values from JSON string, handling nested structures"""
        if not json_str or current_depth > max_depth:
            return None
            
        try:
            # Try parsing as valid JSON first
            data = json.loads(json_str)
            return self.process_json_data(data, max_depth, current_depth)
            
        except json.JSONDecodeError:
            # Handle malformed JSON by attempting to fix common issues
            return self.extract_from_malformed_json(json_str)

    def process_json_data(self, data, max_depth=3, current_depth=0):
        """Process parsed JSON data to extract meaningful values"""
        if current_depth > max_depth:
            return f"[nested_data_depth_{current_depth}]"
            
        if isinstance(data, dict):
            result = {}
            for key, value in data.items():
                if isinstance(value, (str, int, float, bool, type(None))):
                    result[key] = value
                elif isinstance(value, dict):
                    if current_depth < max_depth:
                        result[key] = self.process_json_data(value, max_depth, current_depth + 1)
                    else:
                        result[key] = f"[object_with_{len(value)}_keys]"
                elif isinstance(value, list):
                    if current_depth < max_depth:
                        result[key] = self.process_list_data(value, max_depth, current_depth + 1)
                    else:
                        result[key] = f"[array_with_{len(value)}_items]"
                else:
                    result[key] = str(type(value).__name__)
            return result
            
        elif isinstance(data, list):
            return self.process_list_data(data, max_depth, current_depth)
            
        else:
            return data

    def process_list_data(self, data, max_depth=3, current_depth=0):
        """Process list data with sampling for large arrays"""
        if not data:
            return []
            
        # For large arrays, take a sample
        if len(data) > 5:
            sample_items = data[:3] + data[-2:]  # First 3 and last 2
            processed_items = []
            for item in sample_items:
                processed_items.append(self.process_json_data(item, max_depth, current_depth))
            return {
                'sample_items': processed_items,
                'total_length': len(data),
                'is_sampled': True
            }
        else:
            # Process all items for small arrays
            processed_items = []
            for item in data:
                processed_items.append(self.process_json_data(item, max_depth, current_depth))
            return {
                'items': processed_items,
                'total_length': len(data),
                'is_sampled': False
            }

    def extract_from_malformed_json(self, json_str):
        """Extract values from malformed JSON using regex patterns"""
        result = {}
        
        # Pattern for key-value pairs
        patterns = [
            r'[\'"]*([a-zA-Z_@][a-zA-Z0-9_@.]*)[\'"]?\s*:\s*[\'"]*([^,}\]]+)[\'"]*',  # String values
            r'[\'"]*([a-zA-Z_@][a-zA-Z0-9_@.]*)[\'"]?\s*:\s*(\d+\.?\d*)',  # Numeric values
            r'[\'"]*([a-zA-Z_@][a-zA-Z0-9_@.]*)[\'"]?\s*:\s*(true|false)',  # Boolean values
            r'[\'"]*([a-zA-Z_@][a-zA-Z0-9_@.]*)[\'"]?\s*:\s*(null)',  # Null values
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, json_str, re.IGNORECASE)
            for key, value in matches:
                # Clean and convert the value
                cleaned_value = value.strip().rstrip(',').strip('\'"')
                
                # Type conversion
                if cleaned_value.lower() == 'true':
                    result[key] = True
                elif cleaned_value.lower() == 'false':
                    result[key] = False
                elif cleaned_value.lower() == 'null':
                    result[key] = None
                elif re.match(r'^\d+$', cleaned_value):
                    result[key] = int(cleaned_value)
                elif re.match(r'^\d+\.\d+$', cleaned_value):
                    result[key] = float(cleaned_value)
                else:
                    result[key] = cleaned_value
                    
        return result if result else {'raw_content': json_str[:200] + '...' if len(json_str) > 200 else json_str}

    def process_fetchapi_logs_with_values(self, csv_file_path, output_file_path):
        """Enhanced processing with actual value extraction"""
        print("🔍 Starting enhanced fetchAPI extraction with actual values...")
        print(f"📁 Processing: {csv_file_path}")
        
        api_operations = {}
        extraction_stats = {
            'total_processed': 0,
            'responses_with_values': 0,
            'requests_with_values': 0,
            'timing_extracted': 0,
            'headers_with_values': 0
        }
        
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row_num, row in enumerate(reader, 1):
                message = row.get('Message', '')
                timestamp = row.get('timestamp', '')
                
                if 'fetchAPI' not in message:
                    continue
                    
                # Extract components with values
                url, response_data, request_data, timing, headers = self.parse_fetchapi_components(message)
                
                if not url:
                    continue
                    
                extraction_stats['total_processed'] += 1
                operation_name = self.extract_d365_operation_name(url)
                
                # Initialize operation data
                if operation_name not in api_operations:
                    api_operations[operation_name] = {
                        'operation_name': operation_name,
                        'call_count': 0,
                        'sample_urls': [],
                        'timing_data': [],
                        'response_samples': [],
                        'request_samples': [],
                        'headers_samples': [],
                        'first_seen': timestamp,
                        'row_numbers': []
                    }
                    
                op_data = api_operations[operation_name]
                op_data['call_count'] += 1
                op_data['row_numbers'].append(row_num)
                
                # Store sample URLs
                if len(op_data['sample_urls']) < 3:
                    op_data['sample_urls'].append(url)
                    
                # Extract timing
                if timing is not None:
                    op_data['timing_data'].append(timing)
                    extraction_stats['timing_extracted'] += 1
                    
                # Extract response values
                if response_data and len(op_data['response_samples']) < 5:
                    response_values = self.extract_actual_values(response_data)
                    if response_values:
                        op_data['response_samples'].append({
                            'row_number': row_num,
                            'values': response_values,
                            'size_bytes': len(response_data),
                            'timestamp': timestamp
                        })
                        extraction_stats['responses_with_values'] += 1
                        
                # Extract request values
                if request_data and len(op_data['request_samples']) < 5:
                    request_values = self.extract_actual_values(request_data)
                    if request_values:
                        op_data['request_samples'].append({
                            'row_number': row_num,
                            'values': request_values,
                            'size_bytes': len(request_data),
                            'timestamp': timestamp
                        })
                        extraction_stats['requests_with_values'] += 1
                        
                # Extract headers values
                if headers and len(op_data['headers_samples']) < 3:
                    headers_values = self.extract_actual_values(headers)
                    if headers_values:
                        op_data['headers_samples'].append({
                            'row_number': row_num,
                            'values': headers_values,
                            'size_bytes': len(headers),
                            'timestamp': timestamp
                        })
                        extraction_stats['headers_with_values'] += 1
                        
                if extraction_stats['total_processed'] % 50 == 0:
                    print(f"📈 Processed {extraction_stats['total_processed']} calls...")
                    
        # Generate enhanced metrics
        print("📊 Generating enhanced metrics with actual values...")
        
        # Calculate performance metrics
        performance_summary = {}
        for op_name, op_data in api_operations.items():
            if op_data['timing_data']:
                performance_summary[op_name] = {
                    'average_ms': statistics.mean(op_data['timing_data']),
                    'min_ms': min(op_data['timing_data']),
                    'max_ms': max(op_data['timing_data']),
                    'call_count': op_data['call_count']
                }
                
        # Create comprehensive output with actual values
        enhanced_metrics = {
            'metadata': {
                'extraction_timestamp': datetime.now().isoformat(),
                'source_file': csv_file_path,
                'extractor_version': '2.0.0_with_values',
                'total_logs_processed': extraction_stats['total_processed']
            },
            'extraction_statistics': extraction_stats,
            'api_operations_with_values': api_operations,
            'performance_summary': performance_summary,
            'value_extraction_summary': {
                'operations_count': len(api_operations),
                'total_response_samples': sum(len(op['response_samples']) for op in api_operations.values()),
                'total_request_samples': sum(len(op['request_samples']) for op in api_operations.values()),
                'total_headers_samples': sum(len(op['headers_samples']) for op in api_operations.values()),
            },
            'ai_analysis_enhancement': {
                'actual_values_extracted': True,
                'nested_data_preserved': True,
                'sample_depth': 3,
                'value_types_identified': True,
                'ready_for_pattern_analysis': True
            }
        }
        
        # Save enhanced metrics
        with open(output_file_path, 'w', encoding='utf-8') as f:
            json.dump(enhanced_metrics, f, indent=2, ensure_ascii=False, default=str)
            
        print("✅ Enhanced extraction with values completed!")
        print(f"📊 Processed {extraction_stats['total_processed']} fetchAPI calls")
        print(f"📦 Response values: {extraction_stats['responses_with_values']}")
        print(f"📝 Request values: {extraction_stats['requests_with_values']}")
        print(f"⏱️  Timing data: {extraction_stats['timing_extracted']}")
        print(f"📋 Headers values: {extraction_stats['headers_with_values']}")
        print(f"💾 Enhanced metrics saved to: {output_file_path}")
        
        return enhanced_metrics

def main():
    extractor = EnhancedFetchAPIExtractor()
    
    # Configuration - detect if sample or full data
    import sys
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        if len(sys.argv) > 2:
            output_file = sys.argv[2]
        else:
            # Auto-detect output path based on input
            if 'sample' in input_file.lower():
                output_file = '../../outputs/samples/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json'
            else:
                output_file = '../../outputs/full/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json'
    else:
        # Default to sample data
        input_file = '../../data/samples/fetchapi_logs_sample.csv'
        output_file = '../../outputs/samples/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json'
    
    if not os.path.exists(input_file):
        print(f"❌ Input file {input_file} not found!")
        return
        
    # Run enhanced extraction
    metrics = extractor.process_fetchapi_logs_with_values(input_file, output_file)
    
    # Print summary
    print("\n🎯 ENHANCED ANALYSIS SUMMARY:")
    print(f"   📌 Operations with actual values: {len(metrics['api_operations_with_values'])}")
    print(f"   📦 Total response samples: {metrics['value_extraction_summary']['total_response_samples']}")
    print(f"   📝 Total request samples: {metrics['value_extraction_summary']['total_request_samples']}")
    print(f"   📋 Total headers samples: {metrics['value_extraction_summary']['total_headers_samples']}")
    
    if metrics['performance_summary']:
        fastest = min(metrics['performance_summary'].items(), key=lambda x: x[1]['average_ms'])
        slowest = max(metrics['performance_summary'].items(), key=lambda x: x[1]['average_ms'])
        print(f"   ⚡ Fastest: {fastest[0]} ({fastest[1]['average_ms']:.1f}ms)")
        print(f"   🐌 Slowest: {slowest[0]} ({slowest[1]['average_ms']:.1f}ms)")

if __name__ == "__main__":
    main()