#!/usr/bin/env python3
"""
Generate Comprehensive API List with Request Properties
Extract all APIs with their request and response properties from fetchAPI logs
"""

import json
from collections import defaultdict, Counter

def analyze_all_apis():
    """Analyze all APIs and their request properties"""
    
    # First run the extractor on full data
    import subprocess
    import os
    
    print("🔍 Running full extraction on sample data...")
    
    # Create a version that processes all sample data
    extractor_code = '''
from improved_request_response_extractor import ImprovedRequestResponseExtractor

extractor = ImprovedRequestResponseExtractor()
results = extractor.process_csv_file('fetchapi_logs_sample.csv', limit=1000)  # Process 1000 records

with open('FULL_REQUEST_RESPONSE_analysis.json', 'w') as f:
    import json
    json.dump(results, f, indent=2)
    
print(f"Processed {results['summary']['total_processed']} logs")
print(f"Found {results['summary']['request_found']} requests")
print(f"Found {results['summary']['response_found']} responses")
'''
    
    with open('run_full_analysis.py', 'w') as f:
        f.write(extractor_code)
        
    # Run the analysis
    result = subprocess.run(['python3', 'run_full_analysis.py'], 
                          capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    # Load and analyze results
    if os.path.exists('FULL_REQUEST_RESPONSE_analysis.json'):
        with open('FULL_REQUEST_RESPONSE_analysis.json', 'r') as f:
            data = json.load(f)
            
        # Organize APIs by type with their properties
        apis_by_type = defaultdict(lambda: {
            'count': 0,
            'request_properties': Counter(),
            'response_properties': Counter(),
            'sample_urls': set(),
            'avg_timing': []
        })
        
        for result in data['extraction_results']:
            api_type = result['api_type']
            apis_by_type[api_type]['count'] += 1
            apis_by_type[api_type]['sample_urls'].add(result['url'])
            
            if result['has_timing'] and result['timing_ms']:
                apis_by_type[api_type]['avg_timing'].append(result['timing_ms'])
            
            # Collect request properties
            if result['has_request'] and result['request_structure']:
                req_props = result['request_structure'].get('properties', [])
                for prop in req_props:
                    apis_by_type[api_type]['request_properties'][prop] += 1
                    
            # Collect response properties  
            if result['has_response'] and result['response_structure']:
                resp_props = result['response_structure'].get('properties', [])
                for prop in resp_props:
                    apis_by_type[api_type]['response_properties'][prop] += 1
        
        # Generate comprehensive report
        print("\\n" + "="*80)
        print("📊 COMPREHENSIVE API ANALYSIS WITH REQUEST PROPERTIES")
        print("="*80)
        
        for api_type in sorted(apis_by_type.keys(), 
                              key=lambda x: apis_by_type[x]['count'], reverse=True):
            api_data = apis_by_type[api_type]
            
            print(f"\\n🎯 {api_type}")
            print("-" * 60)
            print(f"📈 Total calls: {api_data['count']}")
            
            # Timing info
            if api_data['avg_timing']:
                avg_time = sum(api_data['avg_timing']) / len(api_data['avg_timing'])
                print(f"⏱️  Average timing: {avg_time:.1f}ms")
            
            # Sample URLs
            sample_urls = list(api_data['sample_urls'])[:2]
            print(f"🌐 Sample URLs ({len(api_data['sample_urls'])} unique):")
            for url in sample_urls:
                print(f"   • {url}")
            if len(api_data['sample_urls']) > 2:
                print(f"   ... and {len(api_data['sample_urls']) - 2} more")
                
            # Request properties
            req_props = api_data['request_properties']
            if req_props:
                print(f"📝 REQUEST Properties ({len(req_props)} unique):")
                for prop, count in req_props.most_common(10):
                    percentage = (count / api_data['count']) * 100
                    print(f"   • {prop}: {count} ({percentage:.0f}%)")
                if len(req_props) > 10:
                    print(f"   ... and {len(req_props) - 10} more properties")
            else:
                print("📝 REQUEST Properties: None found")
                
            # Response properties
            resp_props = api_data['response_properties']
            if resp_props:
                print(f"📦 RESPONSE Properties ({len(resp_props)} unique):")
                for prop, count in resp_props.most_common(10):
                    percentage = (count / api_data['count']) * 100
                    print(f"   • {prop}: {count} ({percentage:.0f}%)")
                if len(resp_props) > 10:
                    print(f"   ... and {len(resp_props) - 10} more properties")
            else:
                print("📦 RESPONSE Properties: None found")
        
        # Summary statistics
        total_apis = sum(api_data['count'] for api_data in apis_by_type.values())
        print(f"\\n📊 SUMMARY:")
        print(f"   🎯 Total API calls analyzed: {total_apis}")
        print(f"   🔍 Unique API types: {len(apis_by_type)}")
        print(f"   📝 APIs with request data: {sum(1 for api_data in apis_by_type.values() if api_data['request_properties'])}")
        print(f"   📦 APIs with response data: {sum(1 for api_data in apis_by_type.values() if api_data['response_properties'])}")
        
        # Clean up temp files
        if os.path.exists('run_full_analysis.py'):
            os.remove('run_full_analysis.py')
            
    else:
        print("❌ Failed to generate analysis file")

if __name__ == "__main__":
    analyze_all_apis()