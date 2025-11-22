# FetchAPI Log Analysis Tool

A comprehensive Python tool for extracting, analyzing, and generating insights from FetchAPI logs using AI-powered analysis.

## 📁 Project Structure

```
datadog-log-parser/
├── main.py                          # Main entry point
├── setup.py                         # Package setup
├── requirements.txt                 # Dependencies
│
├── data/                           # Input data files
│   ├── samples/                   # Sample/partial datasets
│   │   └── fetchapi_logs_sample.csv   # Sample data (200 records)
│   └── full/                      # Complete datasets
│       └── fetchapi_logs.csv          # Full dataset (36K+ records)
│
├── src/                           # Source code
│   ├── __init__.py
│   ├── extractors/                # Data extraction modules
│   │   ├── enhanced_fetchapi_with_values.py    # Main enhanced extractor
│   │   ├── comprehensive_fetchapi_extractor.py # Comprehensive extractor
│   │   ├── d365_api_corrector.py              # D365 API name corrector
│   │   └── comprehensive_api_analysis.py      # API analysis tools
│   ├── analyzers/                 # AI analysis modules
│   │   └── ai_fetchapi_analyzer.py            # AI-powered analysis
│   ├── validators/                # Data validation modules
│   │   ├── unique_api_validator.py            # API uniqueness validator
│   │   └── request_response_headers_validator.py # Data quality validator
│   └── utils.py                   # Utility functions
│
├── outputs/                       # Generated outputs
│   ├── samples/                  # Sample data analysis results
│   │   ├── extractions/         # Sample data extractions
│   │   │   ├── ENHANCED_FETCHAPI_WITH_VALUES.json
│   │   │   └── d365_corrected_apis_data.json
│   │   └── reports/             # Sample analysis reports
│   │       └── AI_FETCHAPI_ANALYSIS_REPORT.json
│   ├── full/                    # Full dataset analysis results
│   │   ├── extractions/        # Full data extractions  
│   │   └── reports/            # Full analysis reports
│   └── data/                   # Processed data outputs
│
├── docs/                         # Documentation
│   ├── AI_STRATEGIC_ANALYSIS.md  # AI strategic analysis
│   └── AI_FETCHAPI_ANALYSIS_REPORT.md # Technical analysis report
│
└── tests/                        # Test files
    └── test_parser.py
```

## 🚀 Quick Start

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd datadog-log-parser
```

2. **Set up virtual environment**
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Basic Usage

#### 1. Extract Data from Logs
```bash
# Sample data processing (auto-detected):
python main.py extract --input data/samples/fetchapi_logs_sample.csv
# Output: outputs/samples/extractions/

# Full dataset processing (auto-detected):
python main.py extract --input data/full/fetchapi_logs.csv
# Output: outputs/full/extractions/

# Force sample processing on full data:
python main.py extract --input data/full/fetchapi_logs.csv --sample
# Output: outputs/samples/extractions/
```

#### 2. Run AI Analysis
```bash
# Sample data analysis (auto-detected):
python main.py analyze --input outputs/samples/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json
# Output: outputs/samples/reports/

# Full data analysis (auto-detected):
python main.py analyze --input outputs/full/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json
# Output: outputs/full/reports/
```

#### 3. Full Pipeline (Extract + Analyze)
```bash
# Sample data pipeline:
python main.py full-pipeline --input data/samples/fetchapi_logs_sample.csv

# Full data pipeline:
python main.py full-pipeline --input data/full/fetchapi_logs.csv

# Custom output location:
python main.py full-pipeline --input data/samples/fetchapi_logs_sample.csv --output custom/path/
```

#### 4. Data Validation
```bash
python main.py validate --input outputs/samples/extractions/
python main.py validate --input outputs/full/extractions/
```

## 📊 Key Features

### 🔧 Data Extraction
- **Enhanced Value Extraction**: Captures actual property values (e.g., `$2,010.16`) instead of just property names
- **D365 API Recognition**: Proper Microsoft Dynamics 365 Commerce operation naming
- **Multi-format Support**: Handles JSON, malformed JavaScript objects, and complex nested structures
- **Performance Metrics**: Response time analysis and timing data extraction

### 🤖 AI-Powered Analysis
- **Performance Intelligence**: Statistical analysis with performance tier classification
- **Financial Intelligence**: Revenue analysis, cart value patterns, financing options
- **Operational Intelligence**: Channel analysis, warehouse patterns, API usage distribution
- **Business Recommendations**: Prioritized action items with business impact assessment

### 📈 Business Intelligence
- **Revenue Analysis**: Transaction volume, high-value customer identification
- **Performance Health**: SLA compliance monitoring, critical issue detection
- **Customer Journey**: Cart behavior, payment patterns, conversion funnel analysis
- **ITIL Compliance**: Enterprise-ready metrics and reporting

## 📋 Output Files

### Extractions (`outputs/extractions/`)
- **ENHANCED_FETCHAPI_WITH_VALUES.json**: Main extraction with actual property values
- **COMPREHENSIVE_FETCHAPI_METRICS.json**: Complete metrics and performance data
- **d365_corrected_apis_data.json**: D365 API operation corrections

### Reports (`outputs/reports/`)
- **AI_FETCHAPI_ANALYSIS_REPORT.json**: Complete AI analysis in JSON format
- **AI_STRATEGIC_ANALYSIS.md**: Executive summary and strategic insights

### Documentation (`docs/`)
- **AI_STRATEGIC_ANALYSIS.md**: Business intelligence report
- **API_COMPLETE_INVENTORY.md**: Complete API inventory
- **FETCHAPI_DATA_VALIDATION_REPORT.md**: Data quality assessment

## 🎯 Use Cases

### 1. Performance Monitoring
```bash
# Analyze API performance patterns
python main.py full-pipeline --input data/fetchapi_logs.csv
# Check outputs/reports/AI_STRATEGIC_ANALYSIS.md for insights
```

### 2. Business Intelligence
- **Revenue Analysis**: Track transaction volumes and high-value customers
- **Customer Journey**: Understand cart behavior and payment patterns
- **Operational Efficiency**: Identify bottlenecks and optimization opportunities

### 3. Technical Analysis
- **API Health Monitoring**: Performance degradation detection
- **Error Pattern Analysis**: Systematic issue identification
- **Infrastructure Planning**: Capacity and scaling insights

### 🔍 Advanced Usage

#### Smart Auto-Detection
The tool automatically detects whether you're working with sample or full data based on:
- **File path**: `/samples/` directory or filename containing `sample`
- **Manual override**: `--sample` flag forces sample processing
- **Output routing**: Automatically saves to appropriate `outputs/samples/` or `outputs/full/`

#### Custom Extraction
```python
from src.extractors.enhanced_fetchapi_with_values import EnhancedFetchAPIExtractor

extractor = EnhancedFetchAPIExtractor()

# Sample data
metrics = extractor.process_fetchapi_logs_with_values(
    input_file="data/samples/fetchapi_logs_sample.csv",
    output_file="outputs/samples/extractions/custom_analysis.json"
)

# Full data
metrics = extractor.process_fetchapi_logs_with_values(
    input_file="data/full/fetchapi_logs.csv",
    output_file="outputs/full/extractions/custom_analysis.json"
)
```

#### Custom AI Analysis
```python
from src.analyzers.ai_fetchapi_analyzer import AIFetchAPIAnalyzer

analyzer = AIFetchAPIAnalyzer()

# Sample data analysis
report = analyzer.generate_ai_report("outputs/samples/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json")

# Full data analysis  
report = analyzer.generate_ai_report("outputs/full/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json")
```

## 📊 Sample Results

Based on the sample dataset analysis:

- **Total API Calls**: 199
- **Unique Operations**: 21
- **Performance Health Score**: 71.4/100
- **Revenue Volume**: $38,541.19
- **Average Cart Value**: $1,167.91
- **Critical Issues**: 2 (Checkout & Recommendation APIs)

## 🚨 Key Insights from Sample Data

### Critical Performance Issues
1. **Checkout API**: 2.1s average response (revenue risk)
2. **Recommendation Engine**: 4.6s average (lost cross-selling)

### Business Intelligence
- **High-Value Customers**: $1,167.91 average cart value
- **Payment Processing**: 57 calls (28.6% of traffic) - mission critical
- **Financing Integration**: Affirm with $22-$182 monthly options

## 🛠️ Development

### Adding New Extractors
1. Create new extractor in `src/extractors/`
2. Inherit from base extractor class
3. Add to main.py command options

### Adding New Analyzers
1. Create new analyzer in `src/analyzers/`
2. Implement analysis interface
3. Add to main.py pipeline

### Testing
```bash
# Run tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_parser.py
```

## 📝 Contributing

1. Follow the established directory structure
2. Add new features in appropriate `src/` subdirectories
3. Update documentation in `docs/`
4. Test with sample data before full dataset

## 📄 License

[Add your license information here]

## 🤝 Support

For issues and questions:
1. Check existing documentation in `docs/`
2. Review sample outputs in `outputs/`
3. Run `python main.py --help` for command options

---

*This tool processes FetchAPI logs to provide comprehensive business intelligence, performance monitoring, and operational insights for Microsoft Dynamics 365 Commerce environments.*