# 📚 CSVReaderAgent - Complete Implementation Guide

## Overview

The `CSVReaderAgent` is a comprehensive CrewAI-based agent for reading, validating, and processing user feedback from CSV files. It handles two types of input:

1. **App Store Reviews**
2. **Support Emails**

## ✨ Features

### Core Capabilities
- ✅ **Schema Validation** - Validates CSV structure against expected columns
- ✅ **Data Cleaning** - Removes duplicates, handles missing values, standardizes data
- ✅ **Type Conversion** - Automatic datetime conversion with error handling
- ✅ **Batch Processing** - Process multiple files with auto-detection
- ✅ **Statistics Tracking** - Track processing stats and errors
- ✅ **Error Handling** - Graceful error handling with detailed logging
- ✅ **CrewAI Integration** - Full CrewAI Agent implementation

### Data Validation
- Rating validation (1-5 for app reviews)
- Email format validation
- Priority standardization (Low/Medium/High/Critical)
- Required field checking
- Duplicate detection and removal

## 📋 Class Structure

```python
class CSVReaderAgent:
    """CrewAI Agent for CSV reading and validation"""
    
    # Expected Schemas
    APP_REVIEW_COLUMNS = [
        'review_id', 'platform', 'rating', 'review_text', 
        'user_name', 'date', 'app_version'
    ]
    
    SUPPORT_EMAIL_COLUMNS = [
        'email_id', 'subject', 'body', 'sender_email', 
        'timestamp', 'priority'
    ]
    
    # Main Methods
    def read_app_reviews(file_path: str) -> DataFrame
    def read_support_emails(file_path: str) -> DataFrame
    def validate_data_structure(df, expected_columns) -> bool
    def clean_and_standardize(df) -> DataFrame
    def batch_process(file_paths, file_type='auto') -> DataFrame
    def get_stats() -> Dict
    def reset_stats()
    def create_agent() -> Agent  # CrewAI Agent
```

## 🚀 Usage Examples

### 1. Basic Usage - Read App Reviews

```python
from agents.csv_reader_agent import CSVReaderAgent

# Initialize agent
agent = CSVReaderAgent()

# Read and validate app reviews
df = agent.read_app_reviews("data/mock/sample_app_reviews.csv")

print(f"Loaded {len(df)} reviews")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print(f"Rating distribution:\n{df['rating'].value_counts()}")
```

**Expected Output:**
```
INFO - Reading app store reviews from: data/mock/sample_app_reviews.csv
INFO - Loaded 15 records from app reviews CSV
INFO - Data structure validation passed
INFO - Starting data cleaning and standardization
INFO - Data cleaning completed
INFO - Successfully processed 15 valid app reviews

Loaded 15 reviews
Date range: 2024-01-15 to 2024-01-23
Rating distribution:
1    4
5    4
4    3
3    2
2    2
```

### 2. Read Support Emails

```python
# Read support emails
df = agent.read_support_emails("data/mock/sample_support_emails.csv")

print(f"Loaded {len(df)} emails")
print(f"Priority distribution:\n{df['priority'].value_counts()}")
```

**Expected Output:**
```
INFO - Reading support emails from: data/mock/sample_support_emails.csv
INFO - Loaded 15 records from support emails CSV
INFO - Successfully processed 15 valid support emails

Loaded 15 emails
Priority distribution:
Low        6
High       4
Medium     4
Critical   1
```

### 3. Data Validation

```python
import pandas as pd

# Create test DataFrame
test_df = pd.DataFrame({
    'review_id': ['R001', 'R002'],
    'platform': ['iOS', 'Android'],
    'rating': [5, 4],
    'review_text': ['Great!', 'Good'],
    'user_name': ['John', 'Jane'],
    'date': ['2024-01-15', '2024-01-16'],
    'app_version': ['2.3.1', '2.3.1']
})

# Validate structure
is_valid = agent.validate_data_structure(test_df, agent.APP_REVIEW_COLUMNS)
print(f"Valid: {is_valid}")  # Output: Valid: True
```

### 4. Data Cleaning

```python
# Create messy DataFrame
messy_df = pd.DataFrame({
    'review_id': ['R001', 'R001', '  R002  ', 'R003'],  # Duplicates, whitespace
    'platform': ['iOS', 'iOS', 'Android', None],
    'rating': [5, 5, 4, 3],
    'review_text': ['Great', 'Great', '  Good  ', 'OK'],
    'user_name': ['John', 'John', 'Jane', ''],
    'date': ['2024-01-15', '2024-01-15', '2024-01-16', '2024-01-17'],
    'app_version': ['2.3.1', '2.3.1', '2.3.1', '2.3.1']
})

# Clean data
cleaned_df = agent.clean_and_standardize(messy_df)

print(f"Original: {len(messy_df)} rows")  # 4
print(f"Cleaned: {len(cleaned_df)} rows")  # 3 (duplicate removed)
print(f"Review IDs: {cleaned_df['review_id'].tolist()}")  # ['R001', 'R002', 'R003']
```

### 5. Batch Processing

```python
# Process multiple files
files = [
    "data/mock/sample_app_reviews.csv",
    "data/input/more_reviews.csv"
]

# Batch process with auto-detection
combined_df = agent.batch_process(files, file_type='app_reviews')

print(f"Total records: {len(combined_df)}")
print(f"Source files: {combined_df['source_file'].unique()}")
```

**Expected Output:**
```
INFO - Starting batch processing of 2 files
INFO - Successfully processed 30 valid app reviews

Total records: 30
Source files: ['sample_app_reviews.csv', 'more_reviews.csv']
```

### 6. Statistics Tracking

```python
# Process files
agent.read_app_reviews("data/mock/sample_app_reviews.csv")
agent.read_support_emails("data/mock/sample_support_emails.csv")

# Get statistics
stats = agent.get_stats()

print(f"Files processed: {stats['files_processed']}")
print(f"Total records: {stats['total_records']}")
print(f"Valid records: {stats['valid_records']}")
print(f"Invalid records: {stats['invalid_records']}")
print(f"Success rate: {stats['success_rate']:.2f}%")
```

**Expected Output:**
```
Files processed: 2
Total records: 30
Valid records: 30
Invalid records: 0
Success rate: 100.00%
```

### 7. Error Handling

```python
# Handle missing file
try:
    agent.read_app_reviews("nonexistent.csv")
except FileNotFoundError as e:
    print(f"Error: {e}")

# Handle wrong schema
try:
    agent.read_app_reviews("data/mock/sample_support_emails.csv")
except ValueError as e:
    print(f"Error: {e}")
```

**Expected Output:**
```
ERROR - File not found: nonexistent.csv
Error: File not found: nonexistent.csv

ERROR - Missing required columns: {'review_id', 'platform', 'rating', ...}
Error: Invalid CSV structure. Expected columns: [...]
```

### 8. CrewAI Integration

```python
# Create CrewAI agent
csv_agent_wrapper = CSVReaderAgent()
crewai_agent = csv_agent_wrapper.create_agent()

# Use in CrewAI tasks
from crewai import Task, Crew

task = Task(
    description="Read and validate feedback CSV files",
    agent=crewai_agent,
    expected_output="Clean, validated feedback data"
)

# Add to crew
crew = Crew(
    agents=[crewai_agent, ...],
    tasks=[task, ...],
    verbose=True
)

result = crew.kickoff()
```

## 📊 Input Data Format

### App Store Reviews CSV

```csv
review_id,platform,rating,review_text,user_name,date,app_version
R001,iOS,5,"Great app!",John D,2024-01-15,2.3.1
R002,Android,4,"Good features",Jane S,2024-01-16,2.3.1
```

**Columns:**
- `review_id` (required): Unique review identifier
- `platform` (required): iOS or Android
- `rating` (required): 1-5 star rating
- `review_text` (required): Review content
- `user_name`: Reviewer name
- `date` (required): Review date (any parseable format)
- `app_version`: App version

### Support Emails CSV

```csv
email_id,subject,body,sender_email,timestamp,priority
E001,"Bug report","App crashes...",user@test.com,2024-01-15 10:00:00,High
E002,"Feature request","Add dark mode...",user2@test.com,2024-01-16 11:00:00,Medium
```

**Columns:**
- `email_id` (required): Unique email identifier
- `subject` (required): Email subject
- `body` (required): Email body/content
- `sender_email` (required): Valid email address
- `timestamp` (required): Email timestamp
- `priority`: Low, Medium, High, or Critical

## 🔍 Data Validation Rules

### App Reviews
- ✅ Rating must be between 1-5
- ✅ `review_text` cannot be empty
- ✅ `review_id`, `review_text`, `rating` are required
- ✅ Date is converted to datetime
- ✅ Invalid dates result in row removal

### Support Emails
- ✅ Email must match regex: `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
- ✅ Priority is standardized (low→Low, urgent→Critical)
- ✅ `email_id`, `subject`, `body` are required
- ✅ Timestamp is converted to datetime
- ✅ Invalid timestamps result in row removal

## 🧹 Data Cleaning Process

1. **Remove Duplicates** - Identical rows are removed
2. **Remove Empty Rows** - Rows with all NaN values
3. **Strip Whitespace** - Leading/trailing spaces removed
4. **Standardize NaN** - 'nan', 'NaN', 'None', '' → NaN
5. **Reset Index** - Clean sequential index

## 📈 Statistics & Monitoring

The agent tracks:
- `files_processed`: Number of files read
- `total_records`: Total rows loaded
- `valid_records`: Rows that passed validation
- `invalid_records`: Rows filtered out
- `success_rate`: Percentage of valid records
- `errors`: List of error messages

## 🔧 Advanced Features

### Auto-Detection

The agent can automatically detect file type:

```python
# Auto-detect based on columns
df = agent.batch_process(
    ["file1.csv", "file2.csv"],
    file_type='auto'  # Detects app_reviews or support_emails
)
```

### Custom LLM

```python
from langchain_openai import ChatOpenAI

# Use custom LLM
custom_llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.2)
agent = CSVReaderAgent(llm=custom_llm)
```

## 🧪 Testing

Run unit tests:

```bash
# All tests
pytest tests/test_csv_reader_agent.py -v

# Specific test
pytest tests/test_csv_reader_agent.py::TestCSVReaderAgent::test_read_app_reviews_success -v

# With coverage
pytest tests/test_csv_reader_agent.py --cov=agents.csv_reader_agent
```

## 🐛 Common Issues & Solutions

### Issue: "Missing required columns"
**Solution:** Ensure CSV has all required columns with exact names

### Issue: "No valid data found"
**Solution:** Check that data passes validation rules (ratings 1-5, valid emails, etc.)

### Issue: "Invalid dates removed"
**Solution:** Use standard date formats: YYYY-MM-DD or YYYY-MM-DD HH:MM:SS

### Issue: ModuleNotFoundError: crewai
**Solution:** Install dependencies: `pip install -r requirements.txt`

## 📝 Best Practices

1. **Always validate** before processing large batches
2. **Check statistics** after processing to verify success rate
3. **Handle errors** gracefully in production code
4. **Log everything** for debugging and audit trails
5. **Reset stats** when starting new processing session
6. **Use batch processing** for multiple files of same type

## 🔗 Integration with Pipeline

```python
from crewai import Crew, Task
from agents.csv_reader_agent import CSVReaderAgent
from agents.feedback_classifier_agent import FeedbackClassifierAgent

# Initialize agents
csv_reader = CSVReaderAgent()
classifier = FeedbackClassifierAgent()

# Create agents
reader_agent = csv_reader.create_agent()
classifier_agent = classifier.create_agent()

# Create tasks
read_task = Task(
    description="Read and validate CSV feedback files",
    agent=reader_agent,
    expected_output="Validated feedback DataFrame"
)

classify_task = Task(
    description="Classify feedback into categories",
    agent=classifier_agent,
    expected_output="Categorized feedback"
)

# Run crew
crew = Crew(
    agents=[reader_agent, classifier_agent],
    tasks=[read_task, classify_task],
    verbose=True
)

result = crew.kickoff()
```

## 📚 Related Files

- **Implementation**: `agents/csv_reader_agent.py`
- **Unit Tests**: `tests/test_csv_reader_agent.py`
- **Demo Script**: `test_csv_reader_agent.py`
- **Sample Data**: 
  - `data/mock/sample_app_reviews.csv`
  - `data/mock/sample_support_emails.csv`

---

**Last Updated**: 2024-01-20  
**Version**: 1.0.0  
**Author**: Feedback Analysis System Team

