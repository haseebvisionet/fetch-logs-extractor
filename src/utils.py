def format_timestamp(timestamp):
    # Function to format the timestamp from Datadog logs
    from datetime import datetime
    
    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except ValueError:
        return None

def filter_logs(logs, criteria):
    # Function to filter logs based on specific criteria
    filtered_logs = []
    for log in logs:
        if all(log.get(key) == value for key, value in criteria.items()):
            filtered_logs.append(log)
    return filtered_logs