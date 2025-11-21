#!/usr/bin/env python3
"""
Limited log parsing test to debug the Ollama integration issues
"""
import sys
sys.path.append('src')
import csv
import json
from dynamic_log_parser import DynamicLogParser
import time

def test_limited_logs():
    """Test with just the first few log entries"""
    parser = DynamicLogParser(llm_model="qwen2.5:7b-instruct")
    results = []
    
    with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        
        for i, row in enumerate(reader):
            if i >= 3:  # Only process first 3 logs
                break
                
            print(f"\n{'='*80}")
            print(f"Processing Log {i+1}/3")
            print(f"{'='*80}")
            
            # Extract standard fields
            log_entry = {
                "Date": row.get("Date", ""),
                "Host": row.get("Host", ""),
                "Service": row.get("Service", ""),
                "Duration": row.get("Duration", ""),
                "Status": row.get("Status", ""),
                "URL Path": row.get("URL Path", ""),
                # Add other fixed fields here
            }
            
            # Process the Message field with LLM
            message = row.get("Message", "").strip()
            if message:
                print(f"Message: {message[:100]}...")
                parsed_message = parser.parse_message(message)
                log_entry["parsed_message"] = parsed_message
                print(f"Result: {parsed_message}")
            
            results.append(log_entry)
            time.sleep(1)  # Give time between requests
    
    # Save results
    with open('test_extraction_results.json', 'w', encoding='utf-8') as outfile:
        json.dump(results, outfile, indent=2)
    
    print(f"\n{'='*80}")
    print(f"Completed! Processed {len(results)} logs")
    print(f"Results saved to test_extraction_results.json")
    print(f"{'='*80}")
    
    return results

if __name__ == "__main__":
    test_limited_logs()