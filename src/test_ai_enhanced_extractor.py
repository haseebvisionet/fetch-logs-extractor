import json
from ai_enhanced_extractor import AIEnhancedExtractor
import csv

if __name__ == "__main__":
    print("Starting extractor test...")
    extractor = AIEnhancedExtractor()
    results = []
    with open("datadog-log-parser/fetchapi_logs_sample.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            print(f"Processing row {i+1} - before extraction")
            try:
                print("Calling extract_from_row...")
                result = extractor.extract_from_row(row, enrich_with_llm=False)
                print("Returned from extract_from_row.")
                results.append(result)
            except Exception as e:
                print(f"Error processing row {i+1}: {e}")
    print("Extraction complete. Output:")
    print(json.dumps(results, indent=2, ensure_ascii=False))
