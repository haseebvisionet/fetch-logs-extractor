import csv

INPUT_FILE = 'datadog-log-parser/fetchapi_logs.csv'
OUTPUT_FILE = 'datadog-log-parser/fetchapi_logs_sample.csv'
SAMPLE_SIZE = 200

with open(INPUT_FILE, 'r', encoding='utf-8') as infile, open(OUTPUT_FILE, 'w', encoding='utf-8', newline='') as outfile:
    reader = csv.reader(infile)
    writer = csv.writer(outfile)
    for i, row in enumerate(reader):
        writer.writerow(row)
        if i >= SAMPLE_SIZE - 1:
            break

print(f"Sample of {SAMPLE_SIZE} lines written to {OUTPUT_FILE}")
