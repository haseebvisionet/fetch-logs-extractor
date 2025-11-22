#!/usr/bin/env python3
"""
Comprehensive FetchAPI Logs Extractor
Combines all extraction, validation, and analysis capabilities into a single tool
Generates comprehensive metrics file for AI analysis, RCA, and ITIL standards analysis
"""

import csv
import json
import re
import os
from datetime import datetime
from collections import defaultdict
import statistics

class ComprehensiveFetchAPIExtractor:
    def __init__(self):
        # D365 API operation patterns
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
        
        # Cart operations for special handling
        self.cart_operation_patterns = {
            'GetCart': r'/Carts\([^)]+\)\?api-version',
        }
        
        # Performance thresholds for ITIL analysis
        self.performance_thresholds = {
            'excellent': 200,    # Under 200ms
            'good': 500,         # 200-500ms
            'acceptable': 1000,  # 500ms-1s
            'poor': 2000,        # 1-2s
            'critical': 5000     # Over 5s is critical
        }
        
        # Error patterns for RCA
        self.error_patterns = {
            'timeout': [r'timeout', r'TimeoutException', r'request.*timeout'],
            'network': [r'network.*error', r'connection.*failed', r'DNS.*failed'],
            'authentication': [r'authentication.*failed', r'unauthorized', r'403', r'401'],
            'authorization': [r'authorization.*failed', r'forbidden', r'access.*denied'],
            'server_error': [r'500', r'internal.*server.*error', r'server.*error'],
            'client_error': [r'400', r'bad.*request', r'invalid.*request'],
            'not_found': [r'404', r'not.*found', r'resource.*not.*found'],
            'rate_limit': [r'rate.*limit', r'too.*many.*requests', r'429'],
        }

    def extract_url_from_message(self, message):
        """Extract URL from fetchAPI message"""
        if not message or 'fetchAPI' not in message:
            return None
            
        pattern = r'fetchAPI\s+([^\s]+)'
        match = re.search(pattern, message)
        if match:
            return match.group(1)
        return None
        
    def extract_d365_operation_name(self, url):
        """Extract proper D365 operation name from URL"""
        if not url:
            return 'Unknown'
            
        # Check specific D365 operations
        for operation_name, pattern in self.d365_api_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return operation_name
                
        # Check cart operations (GET to /Carts(id))
        for operation_name, pattern in self.cart_operation_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return operation_name
                
        # Check for D365 domain but unknown operation
        if 'dynamics.com' in url.lower():
            path_match = re.search(r'/Commerce/([^/?]+)', url)
            if path_match:
                return f"D365_{path_match.group(1)}"
            return 'D365_Unknown'
            
        return 'Unknown'

    def parse_fetchapi_components(self, message):
        """Parse fetchAPI message into URL, response, request, timing, headers"""
        if not message or 'fetchAPI' not in message:
            return None, None, None, None, None
            
        # Find fetchAPI position and extract remainder
        fetchapi_pos = message.find('fetchAPI')
        after_fetchapi = message[fetchapi_pos + 8:].strip()
        
        # Extract URL
        url_match = re.match(r'(\S+)\s*(.*)', after_fetchapi)
        if not url_match:
            return None, None, None, None, None
            
        url = url_match.group(1)
        remaining = url_match.group(2).strip()
        
        # Parse components
        response_data, request_data, timing, headers = self.split_components(remaining)
        
        return url, response_data, request_data, timing, headers
        
    def split_components(self, text):
        """Split text into response, request, timing, and headers components"""
        components = []
        i = 0
        
        while i < len(text):
            if text[i] == '{':
                # Extract complete JSON object
                brace_count = 0
                start = i
                while i < len(text):
                    if text[i] == '{':
                        brace_count += 1
                    elif text[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            components.append(('json', text[start:i+1]))
                            i += 1
                            break
                    i += 1
            elif text[i:i+1].isdigit() or text[i] == '.':
                # Extract number (timing)
                start = i
                while i < len(text) and (text[i].isdigit() or text[i] == '.'):
                    i += 1
                num_str = text[start:i]
                if re.match(r'^\d+(\.\d+)?$', num_str):
                    components.append(('number', float(num_str)))
            else:
                i += 1
                
        # Assign components based on typical pattern
        json_objects = [comp[1] for comp in components if comp[0] == 'json']
        numbers = [comp[1] for comp in components if comp[0] == 'number']
        
        response_data = json_objects[0] if json_objects else None
        request_data = json_objects[1] if len(json_objects) > 1 and len(json_objects[1]) > 20 else None
        headers = json_objects[-1] if len(json_objects) > 1 and len(json_objects[-1]) <= 20 else None
        timing = numbers[0] if numbers else None
        
        return response_data, request_data, timing, headers

    def analyze_json_content(self, json_str, data_type):
        """Analyze JSON content for properties, values, and quality"""
        analysis = {
            'type': data_type,
            'is_valid_json': False,
            'is_empty': False,
            'size_bytes': len(json_str) if json_str else 0,
            'properties': [],
            'property_count': 0,
            'parsed_data': None,
            'sample_values': {},
            'property_types': {},
            'nested_structure': {},
            'errors': [],
            'quality_score': 0
        }
        
        if not json_str or json_str.strip() in ['{}', '[]', 'null', '']:
            analysis['is_empty'] = True
            return analysis
            
        try:
            # Try parsing as valid JSON
            data = json.loads(json_str)
            analysis['is_valid_json'] = True
            analysis['parsed_data'] = data  # Store the actual parsed data
            
            if isinstance(data, dict):
                analysis['properties'] = list(data.keys())
                analysis['property_count'] = len(data.keys())
                
                # Extract actual values and analyze structure
                for key, value in data.items():
                    # Store actual values (with size limits for large data)
                    if isinstance(value, (str, int, float, bool, type(None))):
                        analysis['sample_values'][key] = value
                        analysis['property_types'][key] = type(value).__name__
                    elif isinstance(value, dict):
                        analysis['property_types'][key] = 'object'
                        analysis['nested_structure'][key] = {
                            'type': 'object',
                            'keys': list(value.keys())[:10],  # First 10 keys
                            'size': len(value)
                        }
                        # Store a sample of the nested object
                        sample_nested = {}
                        for nested_key, nested_value in list(value.items())[:3]:
                            if isinstance(nested_value, (str, int, float, bool, type(None))):
                                sample_nested[nested_key] = nested_value
                        analysis['sample_values'][key] = sample_nested
                    elif isinstance(value, list):
                        analysis['property_types'][key] = 'array'
                        analysis['nested_structure'][key] = {
                            'type': 'array',
                            'length': len(value),
                            'item_types': [type(item).__name__ for item in value[:5]]  # First 5 item types
                        }
                        # Store a sample of array items
                        sample_array = []
                        for item in value[:3]:  # First 3 items
                            if isinstance(item, (str, int, float, bool, type(None))):
                                sample_array.append(item)
                            elif isinstance(item, dict):
                                sample_array.append(f"object_with_{len(item)}_keys")
                        analysis['sample_values'][key] = sample_array
                        
                analysis['quality_score'] = min(100, len(data.keys()) * 5 + 20)
                
        except json.JSONDecodeError as e:
            analysis['errors'].append(str(e)[:200])
            
            # For malformed JSON, try to extract key-value pairs using advanced regex
            analysis['parsed_data'] = self.parse_malformed_json_with_values(json_str)
            
            # Extract properties and attempt to get values from malformed JSON
            prop_value_pattern = r'[\\"\']*([a-zA-Z_@][a-zA-Z0-9_@.]*)[\\"\']?\s*:\s*([^,}]+)'
            matches = re.findall(prop_value_pattern, json_str)
            
            for prop, value_str in matches:
                analysis['properties'].append(prop)
                # Clean and parse the value
                cleaned_value = value_str.strip().rstrip(',').strip()
                
                # Try to determine the actual value
                parsed_value = self.parse_value_from_string(cleaned_value)
                analysis['sample_values'][prop] = parsed_value
                analysis['property_types'][prop] = type(parsed_value).__name__
                
            analysis['property_count'] = len(analysis['properties'])
            analysis['quality_score'] = min(80, len(analysis['properties']) * 3)
            
        return analysis

    def parse_malformed_json_with_values(self, json_str):
        """Attempt to extract structured data from malformed JSON"""
        try:
            # Remove common JavaScript object literal issues
            cleaned = json_str.strip()
            
            # Try to fix common issues:
            # 1. Unquoted property names
            cleaned = re.sub(r'([{,]\s*)([a-zA-Z_@][a-zA-Z0-9_@.]*)\s*:', r'\1"\2":', cleaned)
            
            # 2. Single quotes to double quotes
            cleaned = cleaned.replace("'", '"')
            
            # 3. Trailing commas
            cleaned = re.sub(r',\s*}', '}', cleaned)
            cleaned = re.sub(r',\s*]', ']', cleaned)
            
            # Try parsing the cleaned version
            return json.loads(cleaned)
            
        except Exception:
            # If all else fails, return the original string
            return json_str

    def parse_value_from_string(self, value_str):
        """Parse a value string to its appropriate Python type"""
        value_str = value_str.strip()
        
        # Handle quoted strings
        if (value_str.startswith('"') and value_str.endswith('"')) or \
           (value_str.startswith("'") and value_str.endswith("'")):
            return value_str[1:-1]  # Remove quotes
            
        # Handle booleans
        if value_str.lower() in ['true', 'false']:
            return value_str.lower() == 'true'
            
        # Handle null
        if value_str.lower() in ['null', 'none', 'undefined']:
            return None
            
        # Handle numbers
        try:
            if '.' in value_str:
                return float(value_str)
            else:
                return int(value_str)
        except ValueError:
            pass
            
        # Handle arrays (basic)
        if value_str.startswith('[') and value_str.endswith(']'):
            return f"array: {value_str[:50]}..." if len(value_str) > 50 else value_str
            
        # Handle objects (basic)
        if value_str.startswith('{') and value_str.endswith('}'):
            return f"object: {value_str[:50]}..." if len(value_str) > 50 else value_str
            
        # Return as string if nothing else works
        return value_str

    def categorize_api_operation(self, operation_name):
        """Categorize API operations by functional area"""
        categories = {
            'Cart Operations': ['UpdateCartLines', 'AddCartLines', 'RemoveCartLines', 'GetCart', 'Copy'],
            'Payment Operations': ['GetCardPaymentAcceptPoint', 'RetrieveCardPaymentAcceptResult', 'Checkout'],
            'Product Operations': ['GetActivePrices', 'GetByIds', 'GetCategoryPaths'],
            'Delivery Operations': ['UpdateLineDeliverySpecifications'],
            'Location Operations': ['GetAddressFromZipCode', 'GetStateProvinces'],
            'Inventory Operations': ['MFIATPInventoryDynamic'],
            'Order Operations': ['GetSalesOrderDetailsByTransactionId'],
            'Marketing Operations': ['MFIEmailSubscription', 'MFIUpdateConfirmationPageStatus'],
            'External APIs': ['AffirmPromoAPI', 'MicrosoftMapsAPI', 'UnbxdRecommendationAPI']
        }
        
        for category, operations in categories.items():
            if operation_name in operations:
                return category
        return 'Unknown'

    def analyze_performance_metrics(self, timing_data):
        """Analyze performance metrics for ITIL standards"""
        if not timing_data:
            return {}
            
        metrics = {
            'count': len(timing_data),
            'average': statistics.mean(timing_data),
            'median': statistics.median(timing_data),
            'min': min(timing_data),
            'max': max(timing_data),
            'std_dev': statistics.stdev(timing_data) if len(timing_data) > 1 else 0,
            'percentiles': {
                'p50': statistics.median(timing_data),
                'p75': statistics.quantiles(timing_data, n=4)[2] if len(timing_data) >= 4 else max(timing_data),
                'p90': statistics.quantiles(timing_data, n=10)[8] if len(timing_data) >= 10 else max(timing_data),
                'p95': statistics.quantiles(timing_data, n=20)[18] if len(timing_data) >= 20 else max(timing_data),
                'p99': statistics.quantiles(timing_data, n=100)[98] if len(timing_data) >= 100 else max(timing_data)
            }
        }
        
        # Performance classification
        thresholds = self.performance_thresholds
        metrics['performance_classification'] = {
            'excellent': sum(1 for t in timing_data if t <= thresholds['excellent']),
            'good': sum(1 for t in timing_data if thresholds['excellent'] < t <= thresholds['good']),
            'acceptable': sum(1 for t in timing_data if thresholds['good'] < t <= thresholds['acceptable']),
            'poor': sum(1 for t in timing_data if thresholds['acceptable'] < t <= thresholds['poor']),
            'critical': sum(1 for t in timing_data if t > thresholds['critical'])
        }
        
        return metrics

    def detect_errors_and_issues(self, response_data, request_data, timing):
        """Detect errors and issues for RCA analysis"""
        issues = []
        
        # Performance issues
        if timing and timing > self.performance_thresholds['critical']:
            issues.append({
                'type': 'performance',
                'severity': 'critical',
                'description': f'Response time {timing}ms exceeds critical threshold',
                'metric': timing
            })
        elif timing and timing > self.performance_thresholds['poor']:
            issues.append({
                'type': 'performance',
                'severity': 'warning',
                'description': f'Response time {timing}ms exceeds acceptable threshold',
                'metric': timing
            })
            
        # Response data issues
        if not response_data:
            issues.append({
                'type': 'data',
                'severity': 'error',
                'description': 'No response data found',
                'metric': None
            })
        elif response_data and len(response_data) < 10:
            issues.append({
                'type': 'data',
                'severity': 'warning',
                'description': 'Response data appears incomplete',
                'metric': len(response_data)
            })
            
        # Check for error patterns in response
        if response_data:
            response_lower = response_data.lower()
            for error_type, patterns in self.error_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, response_lower):
                        issues.append({
                            'type': 'application',
                            'severity': 'error',
                            'description': f'Detected {error_type} error pattern',
                            'metric': error_type
                        })
                        break
                        
        return issues

    def generate_itil_metrics(self, api_data):
        """Generate ITIL-compliant metrics"""
        total_calls = sum(data['call_count'] for data in api_data.values())
        total_errors = sum(len(data.get('issues', [])) for data in api_data.values())
        
        # Calculate all timing data
        all_timings = []
        for data in api_data.values():
            all_timings.extend(data.get('timing_data', []))
            
        availability_data = []
        for data in api_data.values():
            error_rate = len(data.get('issues', [])) / data['call_count'] if data['call_count'] > 0 else 0
            availability_data.append(1 - error_rate)
            
        itil_metrics = {
            'availability': {
                'overall_success_rate': ((total_calls - total_errors) / total_calls * 100) if total_calls > 0 else 0,
                'average_availability': (sum(availability_data) / len(availability_data) * 100) if availability_data else 0,
                'uptime_percentage': 100 - (total_errors / total_calls * 100) if total_calls > 0 else 100
            },
            'performance': self.analyze_performance_metrics(all_timings) if all_timings else {},
            'reliability': {
                'total_calls': total_calls,
                'successful_calls': total_calls - total_errors,
                'failed_calls': total_errors,
                'error_rate_percentage': (total_errors / total_calls * 100) if total_calls > 0 else 0,
                'mtbf': total_calls / max(1, total_errors)  # Mean Time Between Failures
            },
            'capacity': {
                'peak_response_time': max(all_timings) if all_timings else 0,
                'average_response_time': statistics.mean(all_timings) if all_timings else 0,
                'throughput_calls_per_period': total_calls,
                'resource_utilization_score': min(100, (statistics.mean(all_timings) / 1000) * 100) if all_timings else 0
            }
        }
        
        return itil_metrics

    def process_fetchapi_logs(self, csv_file_path, output_file_path):
        """Main processing function - comprehensive extraction and analysis"""
        print("🚀 Starting comprehensive fetchAPI logs analysis...")
        print(f"📁 Processing: {csv_file_path}")
        
        # Initialize data structures
        api_operations = {}
        extraction_stats = {
            'total_processed': 0,
            'urls_extracted': 0,
            'responses_extracted': 0,
            'requests_extracted': 0,
            'timing_extracted': 0,
            'headers_extracted': 0,
            'errors_detected': 0
        }
        
        # Process CSV file
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row_num, row in enumerate(reader, 1):
                message = row.get('Message', '')
                timestamp = row.get('timestamp', '')
                
                if 'fetchAPI' not in message:
                    continue
                    
                # Extract components
                url, response_data, request_data, timing, headers = self.parse_fetchapi_components(message)
                
                if not url:
                    continue
                    
                # Update extraction stats
                extraction_stats['total_processed'] += 1
                extraction_stats['urls_extracted'] += 1
                if response_data:
                    extraction_stats['responses_extracted'] += 1
                if request_data:
                    extraction_stats['requests_extracted'] += 1
                if timing is not None:
                    extraction_stats['timing_extracted'] += 1
                if headers:
                    extraction_stats['headers_extracted'] += 1
                    
                # Identify operation
                operation_name = self.extract_d365_operation_name(url)
                category = self.categorize_api_operation(operation_name)
                
                # Initialize operation data if new
                if operation_name not in api_operations:
                    api_operations[operation_name] = {
                        'operation_name': operation_name,
                        'category': category,
                        'call_count': 0,
                        'urls': set(),
                        'timing_data': [],
                        'response_analysis': [],
                        'request_analysis': [],
                        'issues': [],
                        'first_seen': timestamp,
                        'last_seen': timestamp,
                        'row_numbers': []
                    }
                    
                # Update operation data
                op_data = api_operations[operation_name]
                op_data['call_count'] += 1
                op_data['urls'].add(url)
                op_data['last_seen'] = timestamp
                op_data['row_numbers'].append(row_num)
                
                if timing is not None:
                    op_data['timing_data'].append(timing)
                    
                # Analyze response data
                if response_data:
                    response_analysis = self.analyze_json_content(response_data, 'response')
                    op_data['response_analysis'].append(response_analysis)
                    
                    # Store sample response values for AI analysis
                    if 'sample_response_values' not in op_data:
                        op_data['sample_response_values'] = []
                    
                    # Add parsed data for the first few responses
                    if len(op_data['sample_response_values']) < 3:
                        sample_response = {
                            'row_number': row_num,
                            'parsed_data': response_analysis.get('parsed_data'),
                            'sample_values': response_analysis.get('sample_values', {}),
                            'property_types': response_analysis.get('property_types', {}),
                            'size_bytes': response_analysis.get('size_bytes', 0)
                        }
                        op_data['sample_response_values'].append(sample_response)
                    
                # Analyze request data
                if request_data:
                    request_analysis = self.analyze_json_content(request_data, 'request')
                    op_data['request_analysis'].append(request_analysis)
                    
                    # Store sample request values for AI analysis
                    if 'sample_request_values' not in op_data:
                        op_data['sample_request_values'] = []
                    
                    # Add parsed data for the first few requests
                    if len(op_data['sample_request_values']) < 3:
                        sample_request = {
                            'row_number': row_num,
                            'parsed_data': request_analysis.get('parsed_data'),
                            'sample_values': request_analysis.get('sample_values', {}),
                            'property_types': request_analysis.get('property_types', {}),
                            'size_bytes': request_analysis.get('size_bytes', 0)
                        }
                        op_data['sample_request_values'].append(sample_request)
                        
                # Analyze headers data
                if headers:
                    headers_analysis = self.analyze_json_content(headers, 'headers')
                    if 'headers_analysis' not in op_data:
                        op_data['headers_analysis'] = []
                    op_data['headers_analysis'].append(headers_analysis)
                    
                    # Store sample headers values
                    if 'sample_headers_values' not in op_data:
                        op_data['sample_headers_values'] = []
                        
                    if len(op_data['sample_headers_values']) < 3:
                        sample_headers = {
                            'row_number': row_num,
                            'parsed_data': headers_analysis.get('parsed_data'),
                            'sample_values': headers_analysis.get('sample_values', {}),
                            'property_types': headers_analysis.get('property_types', {}),
                            'size_bytes': headers_analysis.get('size_bytes', 0)
                        }
                        op_data['sample_headers_values'].append(sample_headers)
                    
                # Detect issues
                issues = self.detect_errors_and_issues(response_data, request_data, timing)
                op_data['issues'].extend(issues)
                extraction_stats['errors_detected'] += len(issues)
                
                if extraction_stats['total_processed'] % 50 == 0:
                    print(f"📈 Processed {extraction_stats['total_processed']} fetchAPI calls...")
                    
        # Convert sets to lists for JSON serialization
        for op_data in api_operations.values():
            op_data['urls'] = list(op_data['urls'])[:5]  # Keep first 5 URLs
            
        # Generate comprehensive metrics
        print("📊 Generating comprehensive metrics...")
        
        # ITIL metrics
        itil_metrics = self.generate_itil_metrics(api_operations)
        
        # API category analysis
        category_metrics = defaultdict(lambda: {
            'operations': [],
            'total_calls': 0,
            'average_response_time': 0,
            'error_count': 0
        })
        
        for op_name, op_data in api_operations.items():
            category = op_data['category']
            category_metrics[category]['operations'].append(op_name)
            category_metrics[category]['total_calls'] += op_data['call_count']
            category_metrics[category]['error_count'] += len(op_data['issues'])
            
            if op_data['timing_data']:
                if category_metrics[category]['average_response_time'] == 0:
                    category_metrics[category]['average_response_time'] = statistics.mean(op_data['timing_data'])
                else:
                    # Weighted average
                    current_avg = category_metrics[category]['average_response_time']
                    new_avg = statistics.mean(op_data['timing_data'])
                    category_metrics[category]['average_response_time'] = (current_avg + new_avg) / 2
                    
        # Performance trends analysis
        performance_analysis = {}
        for op_name, op_data in api_operations.items():
            if op_data['timing_data']:
                performance_analysis[op_name] = self.analyze_performance_metrics(op_data['timing_data'])
                
        # Create comprehensive output
        comprehensive_metrics = {
            'metadata': {
                'extraction_timestamp': datetime.now().isoformat(),
                'source_file': csv_file_path,
                'extractor_version': '1.0.0',
                'total_logs_processed': extraction_stats['total_processed']
            },
            'extraction_statistics': extraction_stats,
            'api_operations': api_operations,
            'itil_metrics': itil_metrics,
            'category_analysis': dict(category_metrics),
            'performance_analysis': performance_analysis,
            'summary': {
                'unique_operations': len(api_operations),
                'total_api_calls': sum(op['call_count'] for op in api_operations.values()),
                'most_called_operation': max(api_operations.keys(), key=lambda k: api_operations[k]['call_count']) if api_operations else None,
                'slowest_operation': max(api_operations.keys(), key=lambda k: statistics.mean(api_operations[k]['timing_data']) if api_operations[k]['timing_data'] else 0) if api_operations else None,
                'error_prone_operation': max(api_operations.keys(), key=lambda k: len(api_operations[k]['issues'])) if api_operations else None
            },
            'ai_analysis_ready': {
                'data_quality_score': (
                    extraction_stats['responses_extracted'] / max(1, extraction_stats['total_processed']) * 25 +
                    extraction_stats['requests_extracted'] / max(1, extraction_stats['total_processed']) * 25 +
                    extraction_stats['timing_extracted'] / max(1, extraction_stats['total_processed']) * 25 +
                    (1 - extraction_stats['errors_detected'] / max(1, extraction_stats['total_processed'])) * 25
                ),
                'completeness_indicators': {
                    'response_coverage': extraction_stats['responses_extracted'] / max(1, extraction_stats['total_processed']) * 100,
                    'request_coverage': extraction_stats['requests_extracted'] / max(1, extraction_stats['total_processed']) * 100,
                    'timing_coverage': extraction_stats['timing_extracted'] / max(1, extraction_stats['total_processed']) * 100,
                    'headers_coverage': extraction_stats['headers_extracted'] / max(1, extraction_stats['total_processed']) * 100
                },
                'analysis_focus_areas': [
                    'D365 Commerce API Performance Analysis',
                    'Payment Operations Reliability',
                    'Cart Operations Efficiency',
                    'External API Integration Health',
                    'ITIL Service Level Compliance'
                ]
            }
        }
        
        # Save comprehensive metrics
        with open(output_file_path, 'w', encoding='utf-8') as f:
            json.dump(comprehensive_metrics, f, indent=2, ensure_ascii=False, default=str)
            
        print("✅ Comprehensive analysis completed!")
        print(f"📊 Processed {extraction_stats['total_processed']} fetchAPI calls")
        print(f"🎯 Identified {len(api_operations)} unique operations")
        print(f"📈 Data quality score: {comprehensive_metrics['ai_analysis_ready']['data_quality_score']:.1f}/100")
        print(f"💾 Metrics saved to: {output_file_path}")
        
        return comprehensive_metrics

def main():
    extractor = ComprehensiveFetchAPIExtractor()
    
    # Configuration
    input_file = 'fetchapi_logs_sample.csv'
    output_file = 'COMPREHENSIVE_FETCHAPI_METRICS.json'
    
    if not os.path.exists(input_file):
        print(f"❌ Input file {input_file} not found!")
        return
        
    # Run comprehensive extraction
    metrics = extractor.process_fetchapi_logs(input_file, output_file)
    
    # Print summary
    summary = metrics['summary']
    print("\n🎯 ANALYSIS SUMMARY:")
    print(f"   📌 Unique Operations: {summary['unique_operations']}")
    print(f"   📞 Total API Calls: {summary['total_api_calls']}")
    print(f"   🔥 Most Called: {summary['most_called_operation']}")
    print(f"   🐌 Slowest Operation: {summary['slowest_operation']}")
    print(f"   ⚠️  Error Prone: {summary['error_prone_operation']}")
    
    itil = metrics['itil_metrics']
    print("\n📊 ITIL METRICS:")
    print(f"   ✅ Availability: {itil['availability']['overall_success_rate']:.1f}%")
    print(f"   ⚡ Avg Response: {itil['performance'].get('average', 0):.1f}ms")
    print(f"   🛡️  Reliability: {itil['reliability']['error_rate_percentage']:.1f}% error rate")
    
    print("\n🤖 Ready for AI Analysis:")
    print(f"   📊 Data Quality: {metrics['ai_analysis_ready']['data_quality_score']:.1f}/100")
    print(f"   📋 Focus Areas: {len(metrics['ai_analysis_ready']['analysis_focus_areas'])} identified")

if __name__ == "__main__":
    main()