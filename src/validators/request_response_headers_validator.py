#!/usr/bin/env python3
"""
Request Response Headers Validator
Validates the quality and completeness of extracted request, response, and headers data from fetchAPI logs
"""

import csv
import json
import re
from datetime import datetime
from collections import Counter
import os

class RequestResponseHeadersValidator:
    def __init__(self):
        self.validation_results = {
            'total_logs_processed': 0,
            'extraction_success_rates': {},
            'data_quality_metrics': {},
            'content_analysis': {},
            'validation_errors': [],
            'recommendations': []
        }
        
        # Expected content patterns for validation
        self.response_patterns = {
            'json_object': r'^\s*{.*}\s*$',
            'success_indicators': ['Success', 'OK', '"IsSuccess":true', '"success":true'],
            'error_indicators': ['Error', 'Exception', '"IsSuccess":false', '"error":', '"Error":'],
            'common_properties': ['data', 'result', 'value', 'success', 'error', 'message']
        }
        
        self.request_patterns = {
            'json_object': r'^\s*{.*}\s*$',
            'common_properties': ['cartId', 'lines', 'productId', 'customerId', 'channelId'],
            'cart_properties': ['cartLines', 'deliverySpecifications', 'paymentCard'],
            'query_params': ['api-version', '$top', 'query']
        }
        
        self.timing_patterns = {
            'milliseconds': r'^\d+(\.\d+)?$',
            'reasonable_range': (1, 30000)  # 1ms to 30 seconds
        }

    def extract_request_response_from_message(self, message):
        """Enhanced extraction with better JSON separation"""
        if not message or 'fetchAPI' not in message:
            return None, None, None, None
            
        # Find fetchAPI position and extract remainder
        fetchapi_pos = message.find('fetchAPI')
        after_fetchapi = message[fetchapi_pos + 8:].strip()
        
        # Extract URL
        url_match = re.match(r'(\S+)\s*(.*)', after_fetchapi)
        if not url_match:
            return None, None, None, None
            
        remaining = url_match.group(2).strip()
        
        # Split into components using improved logic
        response_data, request_data, timing, headers = self.parse_components(remaining)
        
        return response_data, request_data, timing, headers
        
    def parse_components(self, text):
        """Parse text into response, request, timing, and headers components"""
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
        response_data = None
        request_data = None
        timing = None
        headers = None
        
        json_objects = [comp[1] for comp in components if comp[0] == 'json']
        numbers = [comp[1] for comp in components if comp[0] == 'number']
        
        # First large JSON is usually response
        if json_objects:
            response_data = json_objects[0]
            
        # Second JSON could be request or headers
        if len(json_objects) > 1:
            second_obj = json_objects[1]
            if len(second_obj) < 20:  # Small object likely headers
                headers = second_obj
            else:
                request_data = second_obj
                
        # Third JSON is usually headers if we have request
        if len(json_objects) > 2:
            headers = json_objects[2]
            
        # Numbers are timing
        if numbers:
            timing = numbers[0]
            
        return response_data, request_data, timing, headers

    def validate_json_content(self, json_str, data_type):
        """Validate JSON content quality and structure"""
        validation = {
            'is_valid_json': False,
            'is_empty': False,
            'property_count': 0,
            'size_bytes': len(json_str) if json_str else 0,
            'content_type': data_type,
            'properties': [],
            'issues': [],
            'quality_score': 0
        }
        
        if not json_str or json_str.strip() in ['{}', '[]', 'null', '']:
            validation['is_empty'] = True
            validation['issues'].append('Empty or null content')
            return validation
            
        try:
            # Try to parse as valid JSON
            data = json.loads(json_str)
            validation['is_valid_json'] = True
            
            if isinstance(data, dict):
                validation['properties'] = list(data.keys())
                validation['property_count'] = len(data.keys())
                
                # Check for expected properties based on type
                if data_type == 'response':
                    expected = self.response_patterns['common_properties']
                    found_props = set(validation['properties']).intersection(expected)
                    validation['quality_score'] += len(found_props) * 10
                    
                elif data_type == 'request':
                    expected = self.request_patterns['common_properties']
                    found_props = set(validation['properties']).intersection(expected)
                    validation['quality_score'] += len(found_props) * 10
                    
            elif isinstance(data, list):
                validation['property_count'] = len(data)
                validation['quality_score'] += 5
                
            # Size-based scoring
            if 100 < validation['size_bytes'] < 10000:
                validation['quality_score'] += 20
            elif validation['size_bytes'] >= 10000:
                validation['quality_score'] += 10
                
        except json.JSONDecodeError as e:
            validation['issues'].append(f'Invalid JSON: {str(e)[:100]}')
            
            # Try to extract properties from malformed JSON
            prop_pattern = r'[\\"\']*([a-zA-Z_@][a-zA-Z0-9_@.]*)[\\"\']?\s*:'
            properties = re.findall(prop_pattern, json_str)
            validation['properties'] = list(set(properties))[:20]
            validation['property_count'] = len(validation['properties'])
            validation['quality_score'] += len(validation['properties']) * 2
            
        return validation

    def validate_timing_data(self, timing):
        """Validate timing/duration data"""
        validation = {
            'has_timing': False,
            'is_reasonable': False,
            'value': timing,
            'issues': []
        }
        
        if timing is not None:
            validation['has_timing'] = True
            
            # Check if timing is in reasonable range
            min_time, max_time = self.timing_patterns['reasonable_range']
            if min_time <= timing <= max_time:
                validation['is_reasonable'] = True
            else:
                validation['issues'].append(f'Timing {timing}ms outside reasonable range ({min_time}-{max_time}ms)')
                
        return validation

    def process_csv_for_validation(self, csv_file_path, limit=None):
        """Process CSV file and validate all extracted data"""
        print(f"📊 Starting comprehensive validation of {csv_file_path}...")
        
        validation_stats = {
            'response_validations': [],
            'request_validations': [],
            'timing_validations': [],
            'headers_validations': [],
            'overall_stats': Counter()
        }
        
        row_count = 0
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row_num, row in enumerate(reader, 1):
                if limit and row_count >= limit:
                    break
                    
                message = row.get('Message', '')
                
                if 'fetchAPI' not in message:
                    continue
                    
                # Extract components
                response_data, request_data, timing, headers = self.extract_request_response_from_message(message)
                
                # Validate response
                if response_data:
                    resp_validation = self.validate_json_content(response_data, 'response')
                    resp_validation['row_number'] = row_num
                    validation_stats['response_validations'].append(resp_validation)
                    validation_stats['overall_stats']['responses_found'] += 1
                    if resp_validation['is_valid_json']:
                        validation_stats['overall_stats']['valid_response_json'] += 1
                else:
                    validation_stats['overall_stats']['responses_missing'] += 1
                    
                # Validate request
                if request_data:
                    req_validation = self.validate_json_content(request_data, 'request')
                    req_validation['row_number'] = row_num
                    validation_stats['request_validations'].append(req_validation)
                    validation_stats['overall_stats']['requests_found'] += 1
                    if req_validation['is_valid_json']:
                        validation_stats['overall_stats']['valid_request_json'] += 1
                else:
                    validation_stats['overall_stats']['requests_missing'] += 1
                    
                # Validate timing
                timing_validation = self.validate_timing_data(timing)
                timing_validation['row_number'] = row_num
                validation_stats['timing_validations'].append(timing_validation)
                
                if timing_validation['has_timing']:
                    validation_stats['overall_stats']['timing_found'] += 1
                    if timing_validation['is_reasonable']:
                        validation_stats['overall_stats']['reasonable_timing'] += 1
                else:
                    validation_stats['overall_stats']['timing_missing'] += 1
                    
                # Validate headers
                if headers:
                    headers_validation = self.validate_json_content(headers, 'headers')
                    headers_validation['row_number'] = row_num
                    validation_stats['headers_validations'].append(headers_validation)
                    validation_stats['overall_stats']['headers_found'] += 1
                else:
                    validation_stats['overall_stats']['headers_missing'] += 1
                    
                row_count += 1
                
                if row_count % 50 == 0:
                    print(f"📈 Validated {row_count} fetchAPI calls...")
                    
        validation_stats['total_processed'] = row_count
        return validation_stats

    def generate_validation_report(self, validation_stats):
        """Generate comprehensive validation report"""
        report = []
        total = validation_stats['total_processed']
        stats = validation_stats['overall_stats']
        
        report.append("# 🔍 FETCHAPI DATA VALIDATION REPORT")
        report.append(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"📊 Total fetchAPI calls analyzed: {total}")
        report.append("")
        
        # Overall Success Rates
        report.append("## 📊 EXTRACTION SUCCESS RATES")
        
        response_rate = (stats['responses_found'] / total * 100) if total > 0 else 0
        request_rate = (stats['requests_found'] / total * 100) if total > 0 else 0
        timing_rate = (stats['timing_found'] / total * 100) if total > 0 else 0
        headers_rate = (stats['headers_found'] / total * 100) if total > 0 else 0
        
        report.append(f"- **Response Data:** {stats['responses_found']}/{total} ({response_rate:.1f}%)")
        report.append(f"- **Request Data:** {stats['requests_found']}/{total} ({request_rate:.1f}%)")
        report.append(f"- **Timing Data:** {stats['timing_found']}/{total} ({timing_rate:.1f}%)")
        report.append(f"- **Headers Data:** {stats['headers_found']}/{total} ({headers_rate:.1f}%)")
        report.append("")
        
        # Data Quality Analysis
        report.append("## 📋 DATA QUALITY ANALYSIS")
        
        # Response Quality
        if validation_stats['response_validations']:
            valid_responses = stats['valid_response_json']
            response_quality = (valid_responses / stats['responses_found'] * 100) if stats['responses_found'] > 0 else 0
            
            avg_response_size = sum(v['size_bytes'] for v in validation_stats['response_validations']) / len(validation_stats['response_validations'])
            avg_response_props = sum(v['property_count'] for v in validation_stats['response_validations']) / len(validation_stats['response_validations'])
            
            report.append("### 📦 Response Data Quality")
            report.append(f"- **Valid JSON:** {valid_responses}/{stats['responses_found']} ({response_quality:.1f}%)")
            report.append(f"- **Average Size:** {avg_response_size:.0f} bytes")
            report.append(f"- **Average Properties:** {avg_response_props:.1f}")
            
            # Common response properties
            all_props = []
            for v in validation_stats['response_validations']:
                all_props.extend(v['properties'])
            prop_counts = Counter(all_props)
            top_props = prop_counts.most_common(5)
            if top_props:
                report.append(f"- **Common Properties:** {', '.join([f'{prop}({count})' for prop, count in top_props])}")
            report.append("")
        
        # Request Quality
        if validation_stats['request_validations']:
            valid_requests = stats['valid_request_json']
            request_quality = (valid_requests / stats['requests_found'] * 100) if stats['requests_found'] > 0 else 0
            
            avg_request_size = sum(v['size_bytes'] for v in validation_stats['request_validations']) / len(validation_stats['request_validations'])
            avg_request_props = sum(v['property_count'] for v in validation_stats['request_validations']) / len(validation_stats['request_validations'])
            
            report.append("### 📝 Request Data Quality")
            report.append(f"- **Valid JSON:** {valid_requests}/{stats['requests_found']} ({request_quality:.1f}%)")
            report.append(f"- **Average Size:** {avg_request_size:.0f} bytes")
            report.append(f"- **Average Properties:** {avg_request_props:.1f}")
            
            # Common request properties
            all_props = []
            for v in validation_stats['request_validations']:
                all_props.extend(v['properties'])
            prop_counts = Counter(all_props)
            top_props = prop_counts.most_common(5)
            if top_props:
                report.append(f"- **Common Properties:** {', '.join([f'{prop}({count})' for prop, count in top_props])}")
            report.append("")
        
        # Timing Quality
        if validation_stats['timing_validations']:
            reasonable_timing = stats['reasonable_timing']
            timing_quality = (reasonable_timing / stats['timing_found'] * 100) if stats['timing_found'] > 0 else 0
            
            timings = [v['value'] for v in validation_stats['timing_validations'] if v['has_timing']]
            if timings:
                avg_timing = sum(timings) / len(timings)
                min_timing = min(timings)
                max_timing = max(timings)
                
                report.append("### ⏱️ Timing Data Quality")
                report.append(f"- **Reasonable Values:** {reasonable_timing}/{stats['timing_found']} ({timing_quality:.1f}%)")
                report.append(f"- **Average Timing:** {avg_timing:.1f}ms")
                report.append(f"- **Range:** {min_timing:.1f}ms - {max_timing:.1f}ms")
                report.append("")
        
        # Issues and Recommendations
        report.append("## ⚠️ ISSUES & RECOMMENDATIONS")
        
        issues = []
        recommendations = []
        
        if response_rate < 95:
            issues.append(f"Response extraction rate is {response_rate:.1f}% (below 95%)")
            recommendations.append("Improve response extraction logic for edge cases")
            
        if request_rate < 80:
            issues.append(f"Request extraction rate is {request_rate:.1f}% (below 80%)")
            recommendations.append("Review request extraction patterns")
            
        if timing_rate < 70:
            issues.append(f"Timing extraction rate is {timing_rate:.1f}% (below 70%)")
            recommendations.append("Enhance timing extraction from log messages")
            
        if issues:
            report.append("### 🚨 Issues Found:")
            for issue in issues:
                report.append(f"- {issue}")
            report.append("")
            
        if recommendations:
            report.append("### 💡 Recommendations:")
            for rec in recommendations:
                report.append(f"- {rec}")
            report.append("")
        
        if not issues:
            report.append("✅ **No major issues found! Data extraction is performing well.**")
            report.append("")
        
        # Sample Data
        report.append("## 📋 SAMPLE EXTRACTED DATA")
        
        if validation_stats['response_validations']:
            sample_response = validation_stats['response_validations'][0]
            report.append("### Sample Response:")
            report.append(f"- **Size:** {sample_response['size_bytes']} bytes")
            report.append(f"- **Properties:** {sample_response['property_count']}")
            report.append(f"- **Valid JSON:** {sample_response['is_valid_json']}")
            if sample_response['properties']:
                report.append(f"- **Property Names:** {', '.join(sample_response['properties'][:10])}")
            report.append("")
            
        if validation_stats['request_validations']:
            sample_request = validation_stats['request_validations'][0]
            report.append("### Sample Request:")
            report.append(f"- **Size:** {sample_request['size_bytes']} bytes")
            report.append(f"- **Properties:** {sample_request['property_count']}")
            report.append(f"- **Valid JSON:** {sample_request['is_valid_json']}")
            if sample_request['properties']:
                report.append(f"- **Property Names:** {', '.join(sample_request['properties'][:10])}")
            report.append("")
        
        return "\n".join(report)

def main():
    validator = RequestResponseHeadersValidator()
    
    print("🔍 Starting comprehensive Request/Response/Headers validation...")
    
    # Check for CSV file
    csv_file = 'fetchapi_logs_sample.csv'
    if not os.path.exists(csv_file):
        print(f"❌ CSV file {csv_file} not found!")
        return
        
    # Run validation
    validation_stats = validator.process_csv_for_validation(csv_file)
    
    # Generate report
    report = validator.generate_validation_report(validation_stats)
    
    # Save results
    report_file = 'FETCHAPI_DATA_VALIDATION_REPORT.md'
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
        
    data_file = 'validation_stats.json'
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(validation_stats, f, indent=2, ensure_ascii=False, default=str)
    
    # Print summary
    total = validation_stats['total_processed']
    stats = validation_stats['overall_stats']
    
    print("✅ Validation completed!")
    print(f"📊 Total fetchAPI calls: {total}")
    print(f"📦 Responses: {stats['responses_found']}/{total} ({stats['responses_found']/total*100:.1f}%)")
    print(f"📝 Requests: {stats['requests_found']}/{total} ({stats['requests_found']/total*100:.1f}%)")
    print(f"⏱️  Timing: {stats['timing_found']}/{total} ({stats['timing_found']/total*100:.1f}%)")
    print(f"📋 Headers: {stats['headers_found']}/{total} ({stats['headers_found']/total*100:.1f}%)")
    print(f"💾 Report saved to: {report_file}")
    print(f"💾 Data saved to: {data_file}")

if __name__ == "__main__":
    main()