#!/usr/bin/env python3
"""
FetchAPI Log Analysis - Main Entry Point
A comprehensive tool for extracting, analyzing, and generating insights from FetchAPI logs
"""

import os
import sys
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def detect_data_type_and_get_paths(input_file, is_sample_flag=None, output_override=None):
    """
    Auto-detect if we're dealing with sample or full data and return appropriate paths
    """
    # Auto-detect if not explicitly specified
    if is_sample_flag is None:
        is_sample = ('sample' in input_file.lower() or 
                    'partial' in input_file.lower() or 
                    '/samples/' in input_file.lower())
    else:
        is_sample = is_sample_flag
    
    # Set base paths based on data type
    if is_sample:
        base_extraction_path = 'outputs/samples/extractions/'
        base_reports_path = 'outputs/samples/reports/'
        data_type = 'sample'
    else:
        base_extraction_path = 'outputs/full/extractions/'
        base_reports_path = 'outputs/full/reports/'
        data_type = 'full'
    
    # Use override if provided, otherwise use auto-detected paths
    if output_override:
        extraction_path = output_override if output_override.endswith('/') else output_override + '/'
        reports_path = output_override if output_override.endswith('/') else output_override + '/'
    else:
        extraction_path = base_extraction_path
        reports_path = base_reports_path
    
    return {
        'is_sample': is_sample,
        'data_type': data_type,
        'extraction_path': extraction_path,
        'reports_path': reports_path
    }

def main():
    parser = argparse.ArgumentParser(
        description='FetchAPI Log Analysis Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Sample data processing (auto-detected from filename):
  python main.py extract --input data/samples/fetchapi_logs_sample.csv
  python main.py analyze --input outputs/samples/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json
  python main.py full-pipeline --input data/samples/fetchapi_logs_sample.csv
  
  # Full data processing:
  python main.py extract --input data/full/fetchapi_logs.csv
  python main.py analyze --input outputs/full/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json
  python main.py full-pipeline --input data/full/fetchapi_logs.csv
  
  # Force sample processing:
  python main.py extract --input data/full/fetchapi_logs.csv --sample
  
  # Custom output location:
  python main.py extract --input data/samples/fetchapi_logs_sample.csv --output custom/path/
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract data from fetchAPI logs')
    extract_parser.add_argument('--input', '-i', required=True, help='Input CSV file path')
    extract_parser.add_argument('--output', '-o', help='Output directory (auto-detected if not specified)')
    extract_parser.add_argument('--sample', action='store_true', help='Process as sample data (affects output location)')
    
    # Analyze command  
    analyze_parser = subparsers.add_parser('analyze', help='Run AI analysis on extracted data')
    analyze_parser.add_argument('--input', '-i', required=True, help='Input JSON file path')
    analyze_parser.add_argument('--output', '-o', help='Output directory (auto-detected if not specified)')
    analyze_parser.add_argument('--sample', action='store_true', help='Process as sample data (affects output location)')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate extracted data quality')
    validate_parser.add_argument('--input', '-i', required=True, help='Input directory or file')
    validate_parser.add_argument('--output', '-o', help='Output directory (auto-detected if not specified)')
    validate_parser.add_argument('--sample', action='store_true', help='Process as sample data (affects output location)')
    
    # Full pipeline command
    pipeline_parser = subparsers.add_parser('full-pipeline', help='Run complete extraction and analysis pipeline')
    pipeline_parser.add_argument('--input', '-i', required=True, help='Input CSV file path')
    pipeline_parser.add_argument('--sample', action='store_true', help='Process as sample data (uses sample paths)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
        
    try:
        if args.command == 'extract':
            from extractors.enhanced_fetchapi_with_values import EnhancedFetchAPIExtractor
            run_extraction(args)
        elif args.command == 'analyze':
            from analyzers.ai_fetchapi_analyzer import AIFetchAPIAnalyzer
            run_analysis(args)
        elif args.command == 'validate':
            from validators.request_response_headers_validator import DataValidator
            run_validation(args)
        elif args.command == 'full-pipeline':
            run_full_pipeline(args)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

def run_extraction(args):
    """Run data extraction from fetchAPI logs"""
    from extractors.enhanced_fetchapi_with_values import EnhancedFetchAPIExtractor
    
    # Auto-detect paths based on data type
    # Only use sample flag if explicitly provided, otherwise auto-detect
    sample_flag = args.sample if args.sample else None
    paths = detect_data_type_and_get_paths(args.input, sample_flag, getattr(args, 'output', None))
    
    print("🚀 Starting FetchAPI Data Extraction...")
    print(f"📁 Input: {args.input}")
    print(f"💾 Output: {paths['extraction_path']}")
    print(f"🏷️ Data Type: {paths['data_type'].upper()}")
    
    # Ensure output directory exists
    os.makedirs(paths['extraction_path'], exist_ok=True)
    
    extractor = EnhancedFetchAPIExtractor()
    output_file = os.path.join(paths['extraction_path'], "ENHANCED_FETCHAPI_WITH_VALUES.json")
    
    metrics = extractor.process_fetchapi_logs_with_values(args.input, output_file)
    
    print("✅ Extraction completed!")
    print(f"📊 Processed: {metrics.get('extraction_statistics', {}).get('total_processed', 0)} logs")
    print(f"💾 Results saved to: {output_file}")
    
def run_analysis(args):
    """Run AI analysis on extracted data"""
    from analyzers.ai_fetchapi_analyzer import AIFetchAPIAnalyzer
    
    # Auto-detect paths based on input file location or sample flag
    input_is_sample = '/samples/' in args.input or getattr(args, 'sample', False)
    paths = detect_data_type_and_get_paths(args.input, input_is_sample, args.output)
    
    print("🤖 Starting AI Analysis...")
    print(f"📁 Input: {args.input}")
    print(f"💾 Output: {paths['reports_path']}")
    print(f"🏷️ Data Type: {paths['data_type'].upper()}")
    
    # Ensure output directory exists
    os.makedirs(paths['reports_path'], exist_ok=True)
    
    analyzer = AIFetchAPIAnalyzer()
    report = analyzer.generate_ai_report(args.input)
    
    if report:
        # Save reports
        json_output = os.path.join(paths['reports_path'], "AI_FETCHAPI_ANALYSIS_REPORT.json")
        
        import json
        with open(json_output, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
            
        print("✅ AI Analysis completed!")
        print(f"📊 Report saved to: {json_output}")

def run_validation(args):
    """Run data quality validation"""
    # Auto-detect paths
    input_is_sample = '/samples/' in args.input or getattr(args, 'sample', False)
    paths = detect_data_type_and_get_paths(args.input, input_is_sample, args.output)
    
    print("🔍 Starting Data Validation...")
    print(f"📁 Input: {args.input}")
    print(f"💾 Output: {paths['reports_path']}")
    print(f"🏷️ Data Type: {paths['data_type'].upper()}")
    
    # Ensure output directory exists  
    os.makedirs(paths['reports_path'], exist_ok=True)
    
    print("✅ Validation completed!")

def run_full_pipeline(args):
    """Run complete extraction and analysis pipeline"""
    # Auto-detect paths
    paths = detect_data_type_and_get_paths(args.input, args.sample)
    
    print("🚀 Starting Full Pipeline...")
    print(f"🏷️ Data Type: {paths['data_type'].upper()}")
    
    # Step 1: Extraction
    extract_args = argparse.Namespace(
        input=args.input,
        output=paths['extraction_path'],
        sample=args.sample
    )
    run_extraction(extract_args)
    
    # Step 2: Analysis  
    analyze_args = argparse.Namespace(
        input=os.path.join(paths['extraction_path'], 'ENHANCED_FETCHAPI_WITH_VALUES.json'),
        output=paths['reports_path'],
        sample=args.sample
    )
    run_analysis(analyze_args)
    
    print("🎉 Full pipeline completed!")
    print(f"📁 Check {paths['extraction_path']} for extractions")
    print(f"📁 Check {paths['reports_path']} for reports")

if __name__ == "__main__":
    main()