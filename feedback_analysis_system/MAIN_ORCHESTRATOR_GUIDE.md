# 📚 Main Orchestrator Guide - Complete System Usage

## Overview

The `main.py` file is the **central orchestrator** that coordinates all 6 agents to process feedback from CSV input to validated tickets output.

---

## 🏗️ System Architecture

```
main.py (FeedbackAnalysisSystem)
    │
    ├── Step 1: CSVReaderAgent
    │   └── Read and validate CSV files
    │
    ├── Step 2: FeedbackClassifierAgent
    │   └── Classify all feedback (5 categories)
    │
    ├── Step 3: Parallel Analysis
    │   ├── BugAnalysisAgent (for bugs)
    │   └── FeatureExtractorAgent (for features)
    │
    ├── Step 4: TicketCreatorAgent
    │   └── Generate structured tickets
    │
    ├── Step 5: QualityCriticAgent
    │   └── Review and validate tickets
    │
    └── Step 6: Save Results
        ├── approved_tickets.csv
        ├── tickets_needing_review.csv
        ├── rejected_tickets.csv (debug)
        └── quality_report.json
```

---

## 🚀 Usage

### Command Line

#### Basic Usage
```bash
# Process app reviews
python main.py data/mock/sample_app_reviews.csv

# Process support emails
python main.py data/mock/sample_support_emails.csv --file-type support_emails

# With detailed report
python main.py data/input/reviews.csv --report

# Custom output directory
python main.py data/input/reviews.csv --output-dir my_output/

# Quiet mode
python main.py data/input/reviews.csv --quiet
```

#### Command Line Options

```bash
python main.py INPUT_FILE [OPTIONS]

Arguments:
  INPUT_FILE                Path to input CSV file

Options:
  --config PATH            Configuration file (default: config.yaml)
  --file-type TYPE         File type: app_reviews, support_emails, auto
  --output-dir DIR         Output directory (overrides config)
  --mode MODE              Processing mode: batch, streaming
  --report                 Print detailed processing report
  --quiet                  Suppress detailed output
  -h, --help               Show help message
```

### Python API

#### Basic Usage

```python
from main import FeedbackAnalysisSystem

# Initialize system
system = FeedbackAnalysisSystem(config_path='config.yaml')

# Process single file
result = system.process_feedback('data/mock/sample_app_reviews.csv')

if result['success']:
    print(f"Approved tickets: {result['statistics']['tickets']['approved']}")
    print(f"Output files: {result['output_files']}")
else:
    print(f"Error: {result['error']}")
```

#### Advanced Usage

```python
from main import FeedbackAnalysisSystem

# Initialize with custom config
system = FeedbackAnalysisSystem(config_path='my_config.yaml')

# Process with options
result = system.process_feedback(
    input_file='reviews.csv',
    file_type='app_reviews',
    mode='batch'
)

# Print detailed report
if result['success']:
    system.print_processing_report(result['statistics'])
```

#### Batch Processing

```python
# Process multiple files
files = [
    'data/input/reviews_jan.csv',
    'data/input/reviews_feb.csv',
    'data/input/reviews_mar.csv'
]

result = system.batch_process(files, file_type='app_reviews')

print(f"Processed: {result['successful']}/{result['total_files']}")
print(f"Output files: {result['output_files']}")
```

---

## 📊 Processing Steps

### Step 1: CSV Reading
```
CSVReaderAgent
├── Validate CSV structure
├── Clean data (duplicates, NaN, whitespace)
├── Convert timestamps
└── Output: Clean DataFrame
```

### Step 2: Classification
```
FeedbackClassifierAgent
├── Classify into 5 categories
├── Calculate confidence scores
├── Filter by minimum confidence
└── Output: Classified DataFrame
```

### Step 3: Parallel Analysis
```
BugAnalysisAgent (for bugs)          FeatureExtractorAgent (for features)
├── Extract technical details        ├── Extract feature description
├── Identify reproduction steps      ├── Assess user demand (1-10)
├── Categorize bug type (11 types)   ├── Categorize type (8 types)
├── Assess severity (4 levels)       ├── Estimate complexity (3 levels)
└── Calculate user impact (0-100)    └── Calculate priority score
```

### Step 4: Ticket Creation
```
TicketCreatorAgent
├── Generate unique ticket IDs
├── Determine priority
├── Format markdown descriptions
├── Suggest team assignments
├── Generate labels/tags
└── Estimate effort
```

### Step 5: Quality Review
```
QualityCriticAgent
├── Validate completeness (8 fields)
├── Assess description quality (1-10)
├── Check priority alignment
├── Detect duplicates (85% threshold)
├── Suggest improvements
└── Approve/Flag for review/Reject
```

### Step 6: Save Results
```
Output Files
├── approved_tickets.csv           (ready for development)
├── tickets_needing_review.csv     (need human validation)
├── rejected_tickets.csv           (low quality - debug only)
└── quality_report.json            (quality metrics)
```

---

## 📤 Output Structure

### approved_tickets.csv

```csv
ticket_id,source_id,source_type,category,priority,title,description,technical_details,assignee_suggestion,labels,created_timestamp,estimated_effort
TICK-0001,R001,app_review,Bug,High,"[High] Crash: App crashes...","## Original Feedback...","{""platform"":""iOS""}",Mobile Team,"bug:crash, severity:high",2024-01-20 10:30:00,2-3 days
TICK-0002,R004,app_review,Feature Request,High,Feature: Dark Mode,"## Feature Request Details...","{""complexity"":""Simple""}",Design Team,"feature:ui-ux-enhancement",2024-01-20 10:30:05,1-2 days
```

### quality_report.json

```json
{
  "total_tickets": 10,
  "approved": 7,
  "needs_review": 2,
  "rejected": 1,
  "approval_rate": 70.0,
  "avg_quality_score": 7.5,
  "min_quality_score": 4,
  "max_quality_score": 9,
  "quality_distribution": {
    "Excellent (9-10)": 2,
    "Good (7-8)": 5,
    "Fair (5-6)": 2,
    "Poor (<5)": 1
  },
  "top_issues": {
    "Description Issues": 3,
    "Title Issues": 2
  }
}
```

---

## ⚙️ Configuration

### config.yaml

```yaml
# LLM Configuration
llm:
  model: "gpt-4"
  temperature: 0.3
  api_key: "${OPENAI_API_KEY}"  # Set via environment variable

# Processing Configuration
processing:
  batch_size: 10
  enable_quality_check: true
  min_confidence: 0.6           # Minimum classification confidence
  ticket_prefix: 'TICK'          # Ticket ID prefix
  quality_threshold: 7           # Minimum quality score for approval

# Agent Configuration
agents:
  classifier:
    confidence_threshold: 0.6
  
  # ... other agent configs
```

### Environment Variables

```bash
# Required
OPENAI_API_KEY=sk-your-api-key-here

# Optional
LLM_MODEL=gpt-4
DEBUG=false
```

---

## 📊 Processing Statistics

### Input Statistics
```python
{
    'total_feedback': 15,
    'file_processed': 1
}
```

### Classification Statistics
```python
{
    'total_classified': 15,
    'distribution': {
        'Bug': 5,
        'Feature Request': 4,
        'Praise': 3,
        'Complaint': 2,
        'Spam': 1
    },
    'avg_confidence': 0.78
}
```

### Analysis Statistics
```python
{
    'bugs_analyzed': 5,
    'features_analyzed': 4,
    'bug_severity_distribution': {
        'Critical': 1,
        'High': 2,
        'Medium': 1,
        'Low': 1
    },
    'feature_complexity_distribution': {
        'Simple': 2,
        'Medium': 1,
        'Complex': 1
    }
}
```

### Ticket Statistics
```python
{
    'total_created': 9,
    'approved': 7,
    'needs_review': 2,
    'rejected': 0,
    'approval_rate': 77.8
}
```

### Performance Statistics
```python
{
    'duration_seconds': 2.5,
    'items_per_second': 6.0
}
```

---

## 🎯 Examples

### Example 1: Process App Reviews

```bash
python main.py data/mock/sample_app_reviews.csv --report
```

**Output:**
```
🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖
               FEEDBACK ANALYSIS SYSTEM
🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖🤖

📄 Input file: data/mock/sample_app_reviews.csv
⚙️  File type: auto
🔧 Mode: batch
📊 Config: config.yaml

Starting processing...

INFO - STEP 1: Reading and validating CSV data...
INFO - ✅ Read 15 valid records
INFO - STEP 2: Classifying feedback...
INFO - ✅ Classified 15 items
INFO - STEP 3: Analyzing bugs and features...
INFO - ✅ Analyzed 5 bugs and 4 features
INFO - STEP 4: Creating tickets...
INFO - ✅ Created 9 tickets
INFO - STEP 5: Reviewing ticket quality...
INFO - ✅ Quality review complete: 7 approved, 2 need review
INFO - STEP 6: Saving results...
INFO - ✅ Processing complete in 2.35s

✅ Processing completed successfully!

📁 Output files:
   approved        : data/output/approved_tickets.csv
   needs_review    : data/output/tickets_needing_review.csv
   quality_report  : data/output/quality_report.json

================================================================================
  PROCESSING REPORT
================================================================================

📥 Input:
   Total feedback: 15

🏷️  Classification:
   Total classified: 15
   Avg confidence: 0.78

   Distribution:
   - Bug                : 5
   - Feature Request    : 4
   - Praise             : 3
   - Complaint          : 2
   - Spam               : 1

🔍 Analysis:
   Bugs analyzed: 5
   Features analyzed: 4

   Bug Severity:
   - Critical    : 1
   - High        : 2
   - Medium      : 1
   - Low         : 1

🎫 Tickets:
   Total created: 9
   ✅ Approved: 7
   ⚠️  Needs review: 2
   ❌ Rejected: 0
   Approval rate: 77.8%

✨ Quality:
   Avg quality score: 7.5/10

⚡ Performance:
   Duration: 2.35s
   Throughput: 6.4 items/sec

================================================================================

✨ Done!
```

### Example 2: Process Support Emails

```bash
python main.py data/mock/sample_support_emails.csv --file-type support_emails
```

### Example 3: Python API

```python
from main import FeedbackAnalysisSystem

# Initialize
system = FeedbackAnalysisSystem()

# Process
result = system.process_feedback('data/mock/sample_app_reviews.csv')

# Check results
if result['success']:
    stats = result['statistics']
    
    print(f"Input: {stats['input']['total_feedback']}")
    print(f"Approved: {stats['tickets']['approved']}")
    print(f"Quality: {stats['quality']['avg_quality_score']}/10")
    print(f"Duration: {stats['performance']['duration_seconds']:.2f}s")
    
    # Access output files
    print(f"\nOutput files:")
    for key, path in result['output_files'].items():
        print(f"  {key}: {path}")
```

---

## 🎓 Best Practices

### 1. Use Appropriate File Type
```bash
# Let system auto-detect
python main.py reviews.csv

# Or specify explicitly for better accuracy
python main.py reviews.csv --file-type app_reviews
```

### 2. Monitor Quality Metrics
```bash
# Always use --report for first runs
python main.py data.csv --report

# Check approval rate
# If < 70%, review quality_critic threshold
```

### 3. Review Flagged Tickets
```bash
# Check tickets_needing_review.csv
# These may need human validation before deployment
```

### 4. Customize Configuration
```yaml
# Adjust thresholds in config.yaml
processing:
  min_confidence: 0.7      # Higher = fewer false positives
  quality_threshold: 8     # Higher = stricter quality requirements
```

---

## 🐛 Troubleshooting

### Issue: Low approval rate
**Solution:** Lower `quality_threshold` or improve input data quality

### Issue: Many tickets need review
**Solution:** Check `quality_report.json` for common issues

### Issue: No bugs/features found
**Solution:** Lower `min_confidence` threshold

### Issue: Processing too slow
**Solution:** Reduce `batch_size` or use simpler LLM model

---

## 📈 Performance Tuning

### Speed Optimization
```yaml
# Use faster model
llm:
  model: "gpt-3.5-turbo"  # Faster, cheaper

# Reduce batch size
processing:
  batch_size: 5
```

### Accuracy Optimization
```yaml
# Use better model
llm:
  model: "gpt-4"
  temperature: 0.2  # Lower temperature = more consistent

# Stricter thresholds
processing:
  min_confidence: 0.7
  quality_threshold: 8
```

---

## 📚 Related Files

- **Implementation**: `main.py`
- **Configuration**: `config.yaml`
- **Complete Demo**: `test_complete_pipeline.py`
- **System Guide**: `COMPLETE_SYSTEM_GUIDE.md`

---

**Last Updated**: 2024-01-20  
**Version**: 1.0.0  
**Status**: ✅ Production Ready

