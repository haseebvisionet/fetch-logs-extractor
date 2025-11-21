#!/usr/bin/env python3
import csv
import json
import sys
import subprocess
from dynamic_log_parser import DynamicLogParser
import time
from datetime import datetime

def extract_logs(csv_path: str, out_path: str):
    """Extract logs with data quality information included in the output"""
    # Quality tracking counters
    total_logs = 0
    successful_extractions = 0
    quality_issues_count = 0
    
    # Determine model from CLI or auto-detect
    model = None
    if len(sys.argv) > 3:
        model = sys.argv[3]
    else:
        # Try to use default, else pick first available
        try:
            result = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=5)
            lines = result.stdout.splitlines()
            models = [line.split()[0] for line in lines[1:] if line.strip()]
            if "qwen2.5:7b-instruct" in models:
                model = "qwen2.5:7b-instruct"
            elif "llama3.1:8b" in models:
                model = "llama3.1:8b"
            elif "llama3:latest" in models:
                model = "llama3:latest"
            elif models:
                model = models[0]
            else:
                model = "qwen2.5:7b-instruct" # fallback
        except Exception:
            model = "qwen2.5:7b-instruct"
    
    parser = DynamicLogParser(llm_model=model)
    logs = []
    
    with open(csv_path, 'r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        columns = reader.fieldnames.copy()
        columns.remove('Message')
        
        for i, row in enumerate(reader):
            print(f"[Row {i}] Processing row...")
            total_logs += 1
            
            message = row.get("Message", "")
            extraction_result = parser.parse_message(message)
            
            # Extract the parsed data and quality information
            parsed_data = extraction_result.get('extracted', {}) if isinstance(extraction_result, dict) else {}
            quality_report = extraction_result.get('quality_report', {})
            
            # Track extraction success
            if parsed_data:
                successful_extractions += 1
            
            # Check for quality issues
            has_quality_issues = (
                quality_report.get('missing_fields') or 
                quality_report.get('empty_fields') or 
                quality_report.get('field_issues') or
                quality_report.get('quality_score', 100) < 95
            )
            
            if has_quality_issues:
                quality_issues_count += 1
                print(f"[Row {i}] Data quality issues detected - Score: {quality_report.get('quality_score', 100):.1f}%")
                if quality_report.get('missing_fields'):
                    print(f"  Missing fields: {quality_report['missing_fields']}")
                if quality_report.get('empty_fields'):
                    print(f"  Empty fields: {quality_report['empty_fields']}")
            
            # Build comprehensive log entry with quality information embedded
            log_entry = {
                # Original CSV columns (except Message)
                **{col: row.get(col, None) for col in columns},
                # Original message
                'original_message': message,
                # Extracted/parsed fields
                **parsed_data,
                # Data quality information directly in the record
                'data_quality': {
                    'quality_score': quality_report.get('quality_score', 100),
                    'missing_fields': quality_report.get('missing_fields', []),
                    'empty_fields': quality_report.get('empty_fields', []),
                    'field_issues': quality_report.get('field_issues', []),
                    'has_quality_issues': has_quality_issues
                },
                # Metadata
                'extraction_metadata': {
                    'row_number': i,
                    'rule_used': extraction_result.get('rule_used', 'None'),
                    'llm_generated': extraction_result.get('llm_generated', False),
                    'extraction_timestamp': time.time()
                }
            }
            
            logs.append(log_entry)
            print(f"[Row {i}] Extraction complete. Rule used: {extraction_result.get('rule_used', 'None')}")
            
            if extraction_result.get('llm_generated'):
                print(f"[Row {i}] LLM generated new rule. Reloading parser rules.")
                parser = DynamicLogParser(llm_model=model)
                time.sleep(0.5)
            
            if extraction_result.get('error'):
                print(f"[Row {i}] Error: {extraction_result['error']}")
    
    # Create comprehensive output with summary and detailed data
    final_output = {
        'analysis_summary': {
            'total_logs_processed': total_logs,
            'successful_extractions': successful_extractions,
            'extraction_success_rate': (successful_extractions / total_logs * 100) if total_logs > 0 else 0,
            'logs_with_quality_issues': quality_issues_count,
            'quality_issue_rate': (quality_issues_count / total_logs * 100) if total_logs > 0 else 0,
            'analysis_timestamp': datetime.now().isoformat(),
            'model_used': model
        },
        'extracted_logs': logs
    }
    
    # Save the comprehensive output
    with open(out_path, 'w', encoding='utf-8') as outfile:
        json.dump(final_output, outfile, indent=2, ensure_ascii=False)
    
    print("\nExtraction complete!")
    print(f"Extracted {len(logs)} logs to {out_path}")
    print(f"Extraction success rate: {(successful_extractions / total_logs * 100):.1f}%")
    print(f"Logs with quality issues: {quality_issues_count}/{total_logs} ({(quality_issues_count/total_logs*100):.1f}%)")
    print(f"All data (including quality information) saved in single file: {out_path}")

if __name__ == "__main__":
    # Usage: python src/parser.py <csv_path> <output_path> [model]
    if '--help' in sys.argv or '-h' in sys.argv:
        print("Usage: python src/parser.py <csv_path> <output_path> [model]\n"
              "  <csv_path>: Path to input CSV file (default: fetchapi_logs_sample.csv)\n"
              "  <output_path>: Path to output JSON file (default: fetchapi_logs_extracted.json)\n"
              "  [model]: Optional Ollama model name (default: auto-detect)")
        sys.exit(0)
    csv_path = sys.argv[1] if len(sys.argv) > 1 else 'fetchapi_logs_sample.csv'
    out_path = sys.argv[2] if len(sys.argv) > 2 else 'fetchapi_logs_extracted.json'
    extract_logs(csv_path, out_path)