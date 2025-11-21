# Datadog Log Parser

This project implements a parser for Datadog logs to extract relevant information efficiently. The parser is designed to help users analyze and filter logs based on specific criteria.

## Features

- Extracts relevant information from Datadog logs.
- Provides utility functions for formatting timestamps and filtering logs.
- Includes unit tests to ensure functionality and reliability.

## Installation

To install the required dependencies, run:

```
pip install -r requirements.txt
```

## Usage

To use the `LogParser`, you can import it from the `src.parser` module and create an instance of the class. Here is a simple example:

```python
from src.parser import LogParser

log_parser = LogParser()
log_parser.parse_log("your_log_string_here")
extracted_data = log_parser.get_extracted_data()
print(extracted_data)
```

## Running Tests

To run the unit tests for the parser, use the following command:

```
pytest tests/test_parser.py
```

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.# fetch-logs-extractor
