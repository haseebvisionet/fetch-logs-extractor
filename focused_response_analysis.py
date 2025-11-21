#!/usr/bin/env python3
"""
Focused Response Structure Analysis
Specifically analyzes API response structures with detailed property extraction
"""

import json
import pandas as pd
from collections import defaultdict, Counter
import logging
from enhanced_response_parser_with_missing_flags import EnhancedFetchAPIResponseParser

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def analyze_response_structures():
    """Analyze response structures from the fetchAPI logs"""
    
    # Load the CSV data
    print("📊 Loading fetchAPI logs...")
    df = pd.read_csv('fetchapi_logs.csv')
    print(f"📈 Loaded {len(df)} rows")
    
    # Initialize parser
    parser = EnhancedFetchAPIResponseParser()
    
    # Analysis containers
    api_types = Counter()
    response_structures = defaultdict(lambda: {
        'count': 0,
        'sample_properties': set(),
        'property_frequency': defaultdict(int),
        'parsing_methods': defaultdict(int)
    })
    
    # Process logs - focus on first 1000 for detailed analysis
    sample_size = min(1000, len(df))
    print(f"🔍 Analyzing first {sample_size} logs for response structures...")
    
    for i, row in df.head(sample_size).iterrows():
        try:
            message = row['Message']
            
            # Parse for response
            result = parser.parse_message_for_response(message)
            
            if result.get('message_type') == 'success' and result.get('response_structure'):
                response_data = result['response_structure']
                
                # Track API type
                api_type = result.get('api_type', 'UnknownAPI')
                api_types[api_type] += 1
                
                # Analyze response structure
                if response_data.get('response_properties'):
                    properties = response_data['response_properties']
                    response_structures[api_type]['count'] += 1
                    
                    # Track properties
                    for prop in properties:
                        response_structures[api_type]['sample_properties'].add(prop)
                        response_structures[api_type]['property_frequency'][prop] += 1
                    
                    # Track parsing method
                    parsing_method = response_data.get('parsing_method', 'unknown')
                    response_structures[api_type]['parsing_methods'][parsing_method] += 1
                
                # Progress indicator
                if (i + 1) % 100 == 0:
                    print(f"  📈 Processed {i + 1}/{sample_size} ({((i+1)/sample_size)*100:.1f}%)")
                    print(f"     🔍 Found {len(api_types)} API types so far")
        
        except Exception as e:
            if i < 10:  # Only print first few errors
                print(f"  ⚠️  Error processing row {i}: {str(e)[:100]}")
    
    # Convert sets to lists for JSON serialization
    for api_type in response_structures:
        response_structures[api_type]['sample_properties'] = list(response_structures[api_type]['sample_properties'])
    
    # Create analysis report
    analysis_report = {
        'summary': {
            'analysis_timestamp': pd.Timestamp.now().isoformat(),
            'total_logs_analyzed': sample_size,
            'unique_api_types': len(api_types),
            'apis_with_response_structure': len(response_structures),
            'top_api_types': dict(api_types.most_common(10))
        },
        'api_type_frequencies': dict(api_types),
        'response_structures': dict(response_structures)
    }
    
    # Save analysis
    output_file = 'FOCUSED_response_structure_analysis.json'
    with open(output_file, 'w') as f:
        json.dump(analysis_report, f, indent=2)
    
    print(f"✅ Response structure analysis completed!")
    print(f"📁 Results saved to: {output_file}")
    print(f"📊 Summary:")
    print(f"   🎯 Analyzed: {sample_size} logs")
    print(f"   🔍 Found: {len(api_types)} unique API types")
    print(f"   📋 APIs with response structures: {len(response_structures)}")
    
    # Show top API types
    print(f"\n🏆 Top 10 API Types:")
    for api_type, count in api_types.most_common(10):
        print(f"   📌 {api_type}: {count} responses")
    
    # Show sample response structures
    print(f"\n📝 Sample Response Structures:")
    for api_type, data in list(response_structures.items())[:5]:
        print(f"   🎯 {api_type}:")
        print(f"      📊 Count: {data['count']}")
        print(f"      🔧 Parsing Methods: {dict(data['parsing_methods'])}")
        print(f"      📋 Sample Properties: {list(data['sample_properties'])[:10]}")
        print()

if __name__ == "__main__":
    analyze_response_structures()