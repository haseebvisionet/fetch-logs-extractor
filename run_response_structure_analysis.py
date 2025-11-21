#!/usr/bin/env python3
"""
Full-Scale Response Structure Analysis with Missing Flags
Processes complete fetchAPI logs focusing on API response structure extraction
"""

import json
import csv
from enhanced_response_parser_with_missing_flags import EnhancedFetchAPIResponseParser
from datetime import datetime
from collections import defaultdict, Counter

def run_full_response_analysis():
    """Run full-scale response structure analysis with missing flags"""
    
    print("🚀 STARTING FULL-SCALE RESPONSE STRUCTURE ANALYSIS")
    print("🎯 Target: Extract and analyze API response structures with missing flags")
    print("=" * 80)
    
    # Initialize parser and statistics
    parser = EnhancedFetchAPIResponseParser()
    
    stats = {
        'total_rows': 0,
        'successful_extractions': 0,
        'failed_extractions': 0,
        'response_analysis': {
            'responses_extracted': 0,
            'responses_failed': 0,
            'parsing_methods': Counter(),
            'api_types': Counter(),
            'response_sizes': [],
            'property_analysis': defaultdict(Counter)
        },
        'response_missing_flags': {
            'response_extraction_failed': 0,
            'response_structure_missing': 0,
            'response_parsing_failed': 0,
            'response_completeness_scores': [],
            'quality_alerts': Counter()
        },
        'api_response_patterns': defaultdict(lambda: {
            'total_count': 0,
            'properties_found': Counter(),
            'average_completeness': 0.0,
            'response_sizes': []
        })
    }
    
    results = []
    
    # Process CSV file
    csv_file = 'fetchapi_logs.csv'
    print(f"📊 Opening full CSV file: {csv_file}")
    
    with open(csv_file, 'r', newline='', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        for row_num, row in enumerate(csv_reader, start=1):
            stats['total_rows'] += 1
            
            # Progress indicator
            if row_num % 5000 == 0:
                print(f"📋 Processing row {row_num}...")
            
            message = row.get('Message', '')
            
            if not message:
                # Empty message
                result = {
                    'row_number': row_num,
                    'original_csv_data': row,
                    'original_message': '',
                    'response_extraction': {
                        'error': 'Empty message field'
                    }
                }
                stats['failed_extractions'] += 1
            else:
                # Parse the message for response structure
                extraction_result = parser.parse_message_for_response(message)
                
                result = {
                    'row_number': row_num,
                    'original_csv_data': row,
                    'original_message': message,
                    'response_extraction': extraction_result
                }
                
                # Update statistics based on extraction results
                if extraction_result.get('error'):
                    stats['failed_extractions'] += 1
                else:
                    stats['successful_extractions'] += 1
                    
                    # Analyze response structure
                    response_structure = extraction_result.get('response_structure')
                    if response_structure:
                        stats['response_analysis']['responses_extracted'] += 1
                        
                        # Track parsing methods
                        parsing_method = response_structure.get('parsing_method', 'unknown')
                        stats['response_analysis']['parsing_methods'][parsing_method] += 1
                        
                        # Track response sizes
                        response_size = response_structure.get('response_size_bytes', 0)
                        stats['response_analysis']['response_sizes'].append(response_size)
                        
                        # Track API types and their response patterns
                        api_type = extraction_result.get('api_type', 'unknown')
                        stats['response_analysis']['api_types'][api_type] += 1
                        stats['api_response_patterns'][api_type]['total_count'] += 1
                        stats['api_response_patterns'][api_type]['response_sizes'].append(response_size)
                        
                        # Track properties found for each API type
                        properties = response_structure.get('response_properties', [])
                        for prop in properties:
                            stats['api_response_patterns'][api_type]['properties_found'][prop] += 1
                            stats['response_analysis']['property_analysis'][api_type][prop] += 1
                    else:
                        stats['response_analysis']['responses_failed'] += 1
                    
                    # Analyze response missing flags
                    response_flags = extraction_result.get('response_missing_flags', {})
                    
                    if response_flags.get('response_extraction_failed'):
                        stats['response_missing_flags']['response_extraction_failed'] += 1
                    if response_flags.get('response_structure_missing'):
                        stats['response_missing_flags']['response_structure_missing'] += 1
                    if response_flags.get('response_parsing_failed'):
                        stats['response_missing_flags']['response_parsing_failed'] += 1
                    
                    # Track completeness scores
                    completeness = response_flags.get('response_completeness_score', 0.0)
                    stats['response_missing_flags']['response_completeness_scores'].append(completeness)
                    
                    # Track quality alerts
                    quality_alert = response_flags.get('data_quality_alert', 'Unknown')
                    stats['response_missing_flags']['quality_alerts'][quality_alert] += 1
            
            results.append(result)
    
    # Calculate final statistics
    success_rate = (stats['successful_extractions'] / stats['total_rows']) * 100 if stats['total_rows'] > 0 else 0
    response_extraction_rate = (stats['response_analysis']['responses_extracted'] / stats['total_rows']) * 100 if stats['total_rows'] > 0 else 0
    avg_completeness = sum(stats['response_missing_flags']['response_completeness_scores']) / len(stats['response_missing_flags']['response_completeness_scores']) if stats['response_missing_flags']['response_completeness_scores'] else 0
    avg_response_size = sum(stats['response_analysis']['response_sizes']) / len(stats['response_analysis']['response_sizes']) if stats['response_analysis']['response_sizes'] else 0
    
    # Calculate API-specific statistics
    for api_type, api_stats in stats['api_response_patterns'].items():
        if api_stats['total_count'] > 0:
            api_stats['average_response_size'] = sum(api_stats['response_sizes']) / len(api_stats['response_sizes']) if api_stats['response_sizes'] else 0
    
    # Create comprehensive summary
    analysis_summary = {
        'analysis_timestamp': datetime.now().isoformat(),
        'parser_type': 'enhanced_response_parser_with_missing_flags',
        'total_rows_processed': stats['total_rows'],
        'successful_extractions': stats['successful_extractions'],
        'failed_extractions': stats['failed_extractions'],
        'success_rate_percent': round(success_rate, 2),
        'response_analysis_summary': {
            'responses_extracted': stats['response_analysis']['responses_extracted'],
            'responses_failed': stats['response_analysis']['responses_failed'],
            'response_extraction_rate_percent': round(response_extraction_rate, 2),
            'average_response_size_bytes': round(avg_response_size, 2),
            'parsing_methods_distribution': dict(stats['response_analysis']['parsing_methods']),
            'api_types_distribution': dict(stats['response_analysis']['api_types'])
        },
        'response_missing_flags_summary': {
            'response_extraction_failed_count': stats['response_missing_flags']['response_extraction_failed'],
            'response_structure_missing_count': stats['response_missing_flags']['response_structure_missing'],
            'response_parsing_failed_count': stats['response_missing_flags']['response_parsing_failed'],
            'average_response_completeness': round(avg_completeness, 2),
            'quality_alerts_distribution': dict(stats['response_missing_flags']['quality_alerts'])
        },
        'api_response_patterns_analysis': {
            api_type: {
                'total_count': api_data['total_count'],
                'average_response_size': round(api_data.get('average_response_size', 0), 2),
                'top_properties': dict(api_data['properties_found'].most_common(10))
            } for api_type, api_data in stats['api_response_patterns'].items()
        }
    }
    
    # Save results
    output_data = {
        'summary': analysis_summary,
        'response_structure_analysis_results': results
    }
    
    output_file = 'RESPONSE_structure_analysis_with_missing_flags.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    # Print comprehensive report
    print("\n" + "=" * 80)
    print("📊 RESPONSE STRUCTURE ANALYSIS COMPLETE!")
    print("=" * 80)
    print(f"✅ Total rows: {stats['total_rows']:,}")
    print(f"✅ Successful extractions: {stats['successful_extractions']:,}")
    print(f"❌ Failed extractions: {stats['failed_extractions']:,}")
    print(f"📈 Success rate: {success_rate:.1f}%")
    
    print(f"\n🔍 RESPONSE STRUCTURE ANALYSIS:")
    print(f"   • Responses extracted: {stats['response_analysis']['responses_extracted']:,}")
    print(f"   • Response extraction rate: {response_extraction_rate:.1f}%")
    print(f"   • Average response size: {avg_response_size:.1f} bytes")
    print(f"   • Average completeness: {avg_completeness:.1f}%")
    
    print(f"\n🔧 PARSING METHODS USED:")
    for method, count in stats['response_analysis']['parsing_methods'].most_common():
        percentage = (count / stats['response_analysis']['responses_extracted']) * 100 if stats['response_analysis']['responses_extracted'] > 0 else 0
        print(f"   • {method}: {count:,} responses ({percentage:.1f}%)")
    
    print(f"\n🎯 API TYPES DISCOVERED:")
    for api_type, count in stats['response_analysis']['api_types'].most_common():
        percentage = (count / stats['total_rows']) * 100
        print(f"   • {api_type}: {count:,} calls ({percentage:.1f}%)")
    
    print(f"\n🚨 RESPONSE MISSING FLAGS ANALYSIS:")
    print(f"   • Response extraction failed: {stats['response_missing_flags']['response_extraction_failed']:,}")
    print(f"   • Response structure missing: {stats['response_missing_flags']['response_structure_missing']:,}")
    print(f"   • Response parsing failed: {stats['response_missing_flags']['response_parsing_failed']:,}")
    
    print(f"\n📈 RESPONSE QUALITY DISTRIBUTION:")
    for alert_level, count in stats['response_missing_flags']['quality_alerts'].most_common():
        percentage = (count / stats['total_rows']) * 100
        print(f"   • {alert_level}: {count:,} responses ({percentage:.1f}%)")
    
    print(f"\n🏆 TOP API RESPONSE PATTERNS:")
    for api_type, api_data in sorted(stats['api_response_patterns'].items(), 
                                   key=lambda x: x[1]['total_count'], reverse=True)[:5]:
        print(f"\n   📋 {api_type} ({api_data['total_count']:,} calls):")
        print(f"      • Avg response size: {api_data.get('average_response_size', 0):.1f} bytes")
        print(f"      • Top properties:")
        for prop, count in api_data['properties_found'].most_common(3):
            print(f"        - {prop}: {count:,} times")
    
    print(f"\n💾 Results saved to: {output_file}")
    print(f"🎯 SUCCESS: Response structure analysis with missing flags complete!")

if __name__ == "__main__":
    run_full_response_analysis()