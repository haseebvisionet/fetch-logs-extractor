import pytest
from src.parser import LogParser

def test_parse_log():
    log_parser = LogParser()
    log_entry = "2023-10-01 12:00:00 INFO Sample log entry"
    expected_output = {
        "timestamp": "2023-10-01 12:00:00",
        "level": "INFO",
        "message": "Sample log entry"
    }
    assert log_parser.parse_log(log_entry) == expected_output

def test_get_extracted_data():
    log_parser = LogParser()
    log_parser.parse_log("2023-10-01 12:00:00 INFO Sample log entry")
    extracted_data = log_parser.get_extracted_data()
    expected_data = [{
        "timestamp": "2023-10-01 12:00:00",
        "level": "INFO",
        "message": "Sample log entry"
    }]
    assert extracted_data == expected_data

def test_parse_log_invalid_format():
    log_parser = LogParser()
    log_entry = "Invalid log entry format"
    with pytest.raises(ValueError):
        log_parser.parse_log(log_entry)