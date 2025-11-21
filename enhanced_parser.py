#!/usr/bin/env python3
"""
Enhanced log parser for full-scale processing with batch handling and recovery
"""
import csv
import json
import sys
import subprocess
import time
import os
sys.path.append('src')
from dynamic_log_parser import DynamicLogParser

def extract_logs_enhanced(csv_path: str, out_path: str, model: str = None, batch_size: int = 10):
    """Enhanced log extraction with batching, error handling, and progress tracking"""
    
    # Determine model
    if not model:
        try:
            result = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=5)
            lines = result.stdout.splitlines()
            models = [line.split()[0] for line in lines[1:] if line.strip()]
            if "qwen2.5:7b-instruct" in models:
                model = "qwen2.5:7b-instruct"
            elif "llama3.1:8b" in models:
                model = "llama3.1:8b"
            elif models:
                model = models[0]
            else:
                print("ERROR: No Ollama models available")
                return
        except Exception as e:
            print(f"ERROR: Could not detect Ollama models: {e}")
            return
    
    print(f"Using model: {model}")
    parser = DynamicLogParser(llm_model=model)
    
    # Check if output file exists (for resuming)
    logs = []
    start_row = 0
    if os.path.exists(out_path):
        try:
            with open(out_path, 'r', encoding='utf-8') as infile:
                logs = json.load(infile)
                start_row = len(logs)
                print(f"RESUMING: Found {start_row} existing logs, starting from row {start_row + 1}")
        except Exception as e:
            print(f"WARNING: Could not read existing output file: {e}")
    
    # Count total rows for progress tracking
    with open(csv_path, 'r', encoding='utf-8') as infile:
        total_rows = sum(1 for _ in csv.DictReader(infile))
    
    print(f"Processing {total_rows - start_row} logs from {csv_path}")
    print(f"Output: {out_path}")
    print(f"Batch size: {batch_size}")
    print("-" * 80)
    
    batch_count = 0
    error_count = 0
    success_count = 0
    batch_logs = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            # Skip to start position
            for _ in range(start_row):
                next(reader)
            
            for i, row in enumerate(reader, start=start_row):
                try:
                    # Progress indicator
                    if i % 10 == 0:
                        progress = ((i + 1) / total_rows) * 100
                        print(f"\\r[{progress:5.1f}%] Processing row {i+1}/{total_rows} - Success: {success_count}, Errors: {error_count}", end="", flush=True)
                    
                    # Extract standard fields
                    log_entry = {
                        "row_number": i + 1,
                        "Date": row.get("Date", ""),
                        "Host": row.get("Host", ""),
                        "Service": row.get("Service", ""),
                        "Duration": row.get("Duration", ""),
                        "path": row.get("path", ""),
                        "@environment": row.get("@environment", ""),
                        "Source": row.get("Source", ""),
                        "Status": row.get("Status", ""),
                        "@source": row.get("@source", ""),
                        "@deploymentId": row.get("@deploymentId", ""),
                        "@executionRegion": row.get("@executionRegion", ""),
                        "@id": row.get("@id", ""),
                        "@invocationId": row.get("@invocationId", ""),
                        "@network.client.geoip.as.name": row.get("@network.client.geoip.as.name", ""),
                        "@network.client.geoip.as.route": row.get("@network.client.geoip.as.route", ""),
                        "@network.client.geoip.as.type": row.get("@network.client.geoip.as.type", ""),
                        "City Name": row.get("City Name", ""),
                        "Continent Name": row.get("Continent Name", ""),
                        "Continent Code": row.get("Continent Code", ""),
                        "Country Code": row.get("Country Code", ""),
                        "Country Name": row.get("Country Name", ""),
                        "@network.client.geoip.ipAddress": row.get("@network.client.geoip.ipAddress", ""),
                        "@network.client.geoip.location.latitude": row.get("@network.client.geoip.location.latitude", ""),
                        "@network.client.geoip.location.longitude": row.get("@network.client.geoip.location.longitude", ""),
                        "Subdivision ISO Code": row.get("Subdivision ISO Code", ""),
                        "Subdivision Name": row.get("Subdivision Name", ""),
                        "@network.client.geoip.timezone": row.get("@network.client.geoip.timezone", ""),
                        "@projectId": row.get("@projectId", ""),
                        "@projectName": row.get("@projectName", ""),
                        "@proxy.clientIp": row.get("@proxy.clientIp", ""),
                        "@proxy.host": row.get("@proxy.host", ""),
                        "@proxy.lambdaRegion": row.get("@proxy.lambdaRegion", ""),
                        "@proxy.method": row.get("@proxy.method", ""),
                        "@proxy.path": row.get("@proxy.path", ""),
                        "@proxy.pathType": row.get("@proxy.pathType", ""),
                        "@proxy.pathTypeVariant": row.get("@proxy.pathTypeVariant", ""),
                        "@proxy.referer": row.get("@proxy.referer", ""),
                        "@proxy.region": row.get("@proxy.region", ""),
                        "@proxy.scheme": row.get("@proxy.scheme", ""),
                        "@proxy.timestamp": row.get("@proxy.timestamp", ""),
                        "proxy.vercelCache": row.get("proxy.vercelCache", ""),
                        "@requestId": row.get("@requestId", ""),
                        "Timestamp": row.get("Timestamp", ""),
                        "@type": row.get("@type", ""),
                        "@url_host": row.get("@url_host", ""),
                        "@http.cartId": row.get("@http.cartId", ""),
                        "@http.query": row.get("@http.query", ""),
                        "@http.server": row.get("@http.server", ""),
                        "URL Path": row.get("URL Path", ""),
                    }
                    
                    # Process Message field with LLM
                    message = row.get("Message", "").strip()
                    if message:
                        parsed_message = parser.parse_message(message)
                        log_entry["parsed_message"] = parsed_message
                        
                        if 'error' in parsed_message:
                            error_count += 1
                        else:
                            success_count += 1
                    else:
                        log_entry["parsed_message"] = {"error": "No message content", "message": ""}
                        error_count += 1
                    
                    batch_logs.append(log_entry)
                    
                    # Save in batches for recovery
                    if len(batch_logs) >= batch_size:
                        logs.extend(batch_logs)
                        save_progress(out_path, logs)
                        batch_logs = []
                        batch_count += 1
                        
                        # Small delay between batches to avoid overwhelming Ollama
                        time.sleep(0.5)
                    
                except Exception as e:
                    error_count += 1
                    print(f"\\n[ERROR] Row {i+1}: {e}")
                    # Add error entry
                    error_entry = {"row_number": i + 1, "error": str(e), "raw_row": dict(row)}
                    batch_logs.append(error_entry)
        
        # Save final batch
        if batch_logs:
            logs.extend(batch_logs)
            save_progress(out_path, logs)
        
        print(f"\\n{'='*80}")
        print(f"COMPLETED! Processed {total_rows} logs")
        print(f"✅ Successful extractions: {success_count}")
        print(f"❌ Errors: {error_count}")
        print(f"📊 Success rate: {(success_count/(success_count+error_count)*100):.1f}%")
        print(f"💾 Output saved to: {out_path}")
        print(f"{'='*80}")
        
    except KeyboardInterrupt:
        print("\\n\\n⚠️ INTERRUPTED BY USER")
        if batch_logs:
            logs.extend(batch_logs)
            save_progress(out_path, logs)
        print(f"Progress saved to: {out_path}")
        print("You can resume by running the script again.")
        
    except Exception as e:
        print(f"\\n\\nFATAL ERROR: {e}")
        if batch_logs:
            logs.extend(batch_logs)
            save_progress(out_path, logs)


def save_progress(out_path: str, logs: list):
    """Save progress to output file"""
    try:
        with open(out_path, 'w', encoding='utf-8') as outfile:
            json.dump(logs, outfile, indent=2)
    except Exception as e:
        print(f"\\nERROR saving progress: {e}")


if __name__ == "__main__":
    if '--help' in sys.argv or '-h' in sys.argv:
        print("Enhanced Log Parser with Batch Processing")
        print("Usage: python enhanced_parser.py <csv_path> <output_path> [model] [batch_size]\\n")
        print("  <csv_path>: Path to input CSV file (default: fetchapi_logs_sample.csv)")
        print("  <output_path>: Path to output JSON file (default: fetchapi_logs_extracted_enhanced.json)")
        print("  [model]: Optional Ollama model name (default: auto-detect)")
        print("  [batch_size]: Batch size for saving progress (default: 10)")
        print("\\nFeatures:")
        print("  ✅ Resume interrupted processing")
        print("  ✅ Batch processing with progress saves")
        print("  ✅ Error resilience and recovery")
        print("  ✅ Real-time progress tracking")
        print("  ✅ LLM retry logic and rate limiting")
        sys.exit(0)
    
    csv_path = sys.argv[1] if len(sys.argv) > 1 else 'fetchapi_logs_sample.csv'
    out_path = sys.argv[2] if len(sys.argv) > 2 else 'fetchapi_logs_extracted_enhanced.json'
    model = sys.argv[3] if len(sys.argv) > 3 else None
    batch_size = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    
    extract_logs_enhanced(csv_path, out_path, model, batch_size)