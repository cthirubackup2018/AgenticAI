# 📊 Mock Data Generator - Complete Guide

## Overview

The **Mock Data Generator** (`generate_mock_data.py`) creates realistic test data for the feedback analysis system with proper distributions, technical details, and validation data.

---

## 🚀 Quick Start

### Generate All Mock Data

```bash
cd feedback_analysis_system
python generate_mock_data.py
```

**Output:**
- `data/mock/app_store_reviews.csv` (100 reviews)
- `data/mock/support_emails.csv` (50 emails)
- `data/mock/expected_classifications.csv` (150 validation records)

---

## 📊 Generated Data

### 1. App Store Reviews (100 items)

**Distribution:**
- 30% Bugs (30 reviews)
- 30% Feature Requests (30 reviews)
- 20% Praise (20 reviews)
- 15% Complaints (15 reviews)
- 5% Spam (5 reviews)

**Schema:**
```
review_id       : R001, R002, R003, ...
platform        : iOS, Android
rating          : 1-5 stars
review_text     : Detailed feedback text
user_name       : John D., Sarah M., ...
date            : 2024-01-01 to 2024-03-01
app_version     : 2.1.0, 2.2.0, 2.3.1, ...
```

**Example Reviews:**

**Critical Bug:**
```
R001,iOS,1,"App crashes immediately on startup on iPhone 13 Pro running iOS 15.2. 
Can't use the app at all! Version 2.3.1. URGENT!",John D.,2024-01-15,2.3.1
```

**Feature Request:**
```
R045,Android,4,"PLEASE add dark mode! It's essential for night use. Would love to see 
this feature ASAP!",Sarah M.,2024-02-01,2.3.1
```

**Praise:**
```
R065,iOS,5,"Love this app! Best productivity app I've ever used. The interface is 
beautiful and everything works perfectly!",Mike R.,2024-02-15,2.3.1
```

### 2. Support Emails (50 items)

**Distribution:**
- 40% Bugs (20 emails)
- 30% Feature Requests (15 emails)
- 20% Praise (10 emails)
- 10% Complaints (5 emails)

**Schema:**
```
email_id        : E001, E002, E003, ...
subject         : Email subject line
body            : Detailed email content
sender_email    : john.smith@example.com
timestamp       : 2024-01-01 08:30:00
priority        : Critical, High, Medium, Low
```

**Example Emails:**

**Critical Bug:**
```
E001,"URGENT: App crashes on startup","The app crashes immediately when I try 
to open it. Started happening after the latest update. I'm on iPhone 13 Pro 
with iOS 15.2. Can't access any of my data! This is urgent - please help ASAP!",
john.smith@example.com,2024-01-15 09:30:00,Critical
```

**Feature Request:**
```
E025,"Feature Request: Dark Mode","Please add dark mode support! It's 2024 and 
this is a must-have feature. Night mode would make the app so much better for 
evening use.",sarah.jones@example.com,2024-02-01 14:20:00,High
```

### 3. Expected Classifications (150 records)

**Validation data for testing classification accuracy**

**Schema:**
```
source_id           : R001, E001, ...
source_type         : app_review, support_email
text                : Full feedback text
expected_category   : Bug, Feature Request, Praise, Complaint, Spam
rating              : 1-5 (for reviews)
priority            : Critical/High/Medium/Low (for emails)
```

**Usage:**
```python
# Validate classification accuracy
expected_df = pd.read_csv('data/mock/expected_classifications.csv')

# Compare with actual classifications
accuracy = (predicted == expected_df['expected_category']).mean()
print(f"Classification Accuracy: {accuracy:.2%}")
```

---

## 🎯 Data Features

### Realistic Content

**Bug Reports Include:**
- Crash details with error messages
- Device and OS information
- App version numbers
- Reproduction steps (for some)
- Severity indicators
- Various bug types (crash, performance, UI, login, payment, etc.)

**Feature Requests Include:**
- Specific feature descriptions
- User needs and pain points
- Demand intensity indicators (must, need, would like)
- Feature types (UI/UX, integration, security, etc.)
- Complexity hints (simple, system, integration)

**Varied Writing Styles:**
- Professional tone
- Frustrated users (ALL CAPS, exclamation marks!!!)
- Casual language
- Technical descriptions
- Short and long reviews

### Technical Details

**Platforms:**
- iOS: iPhone 12/13/14, iPad Pro/Air
- Android: Galaxy S21/S22/S23, Pixel 6/7, OnePlus 9/10

**OS Versions:**
- iOS: 15.2, 15.5, 16.0, 16.2, 16.4, 17.0
- Android: 11, 12, 13, 14

**App Versions:**
- 2.1.0, 2.2.0, 2.2.5, 2.3.0, 2.3.1, 2.4.0

**Timestamps:**
- Reviews: 2024-01-01 to 2024-03-01 (60-day span)
- Emails: With realistic times (08:00 - 20:00)

---

## 🧪 Testing with Generated Data

### Test Complete Pipeline

```bash
# Process app reviews
python main.py data/mock/app_store_reviews.csv --report

# Process support emails
python main.py data/mock/support_emails.csv --report
```

### Validate Classification Accuracy

```python
from agents.feedback_classifier_agent import FeedbackClassifierAgent
import pandas as pd

# Load data
reviews_df = pd.read_csv('data/mock/app_store_reviews.csv')
expected_df = pd.read_csv('data/mock/expected_classifications.csv')

# Classify
classifier = FeedbackClassifierAgent(confidence_threshold=0.6)
classified_df = classifier.batch_classify(reviews_df)

# Compare with expected
expected_reviews = expected_df[expected_df['source_type'] == 'app_review']

correct = 0
total = len(expected_reviews)

for idx, row in expected_reviews.iterrows():
    source_id = row['source_id']
    expected_cat = row['expected_category']
    
    actual = classified_df[classified_df['review_id'] == source_id]
    if not actual.empty:
        actual_cat = actual.iloc[0]['classified_category']
        if actual_cat == expected_cat:
            correct += 1

accuracy = correct / total * 100
print(f"Classification Accuracy: {accuracy:.1f}%")
```

### Test Individual Agents

```python
from agents.bug_analysis_agent import BugAnalysisAgent
import pandas as pd

# Load reviews
df = pd.read_csv('data/mock/app_store_reviews.csv')

# Filter bugs
bugs = df[df['review_text'].str.contains('crash|bug|error|broken', case=False)]

# Analyze
analyst = BugAnalysisAgent()

for _, row in bugs.head(10).iterrows():
    analysis = analyst.analyze_bug_report(row['review_text'])
    
    print(f"\nReview: {row['review_id']}")
    print(f"Category: {analysis['bug_category']}")
    print(f"Severity: {analysis['severity']}")
    print(f"Platform: {analysis['technical_details'].get('platform')}")
```

---

## 📈 Expected Results

### Classification Distribution

When processing `app_store_reviews.csv` (100 items):

```
Expected Distribution:
- Bug: 30 (30%)
- Feature Request: 30 (30%)
- Praise: 20 (20%)
- Complaint: 15 (15%)
- Spam: 5 (5%)

Actual may vary slightly due to classification confidence thresholds.
```

### Bug Severity Distribution

```
Expected from 30 bugs:
- Critical: ~7 (23%)
- High: ~10 (33%)
- Medium: ~8 (27%)
- Low: ~5 (17%)
```

### Feature Complexity Distribution

```
Expected from 30 features:
- Simple: ~10 (33%)
- Medium: ~12 (40%)
- Complex: ~8 (27%)
```

### Quality Approval Rate

```
Expected with quality_threshold=7:
- Approved: ~75-85%
- Needs Review: ~10-20%
- Rejected: ~5-10%
```

---

## 🔧 Customization

### Generate More Data

```python
from generate_mock_data import MockDataGenerator

generator = MockDataGenerator(seed=42)

# Generate 500 reviews
reviews_df = generator.generate_app_reviews(500)
reviews_df.to_csv('data/mock/large_reviews.csv', index=False)

# Generate 200 emails
emails_df = generator.generate_support_emails(200)
emails_df.to_csv('data/mock/large_emails.csv', index=False)
```

### Add Custom Templates

```python
# Edit generate_mock_data.py

# Add to BUG_TEMPLATES
custom_bugs = {
    'rating': 1,
    'category': 'Bug',
    'severity': 'High',
    'templates': [
        'Your custom bug description template here...'
    ]
}

# Add to FEATURE_TEMPLATES
custom_features = {
    'rating': 4,
    'category': 'Feature Request',
    'demand': 'High',
    'templates': [
        'Your custom feature request template here...'
    ]
}
```

### Change Distributions

```python
# In generate_app_reviews method
distributions = [
    ('Bug', 40),              # 40% bugs
    ('Feature Request', 30),  # 30% features
    ('Praise', 20),           # 20% praise
    ('Complaint', 10),        # 10% complaints
    ('Spam', 0)               # 0% spam
]
```

---

## 📁 Output Files

### app_store_reviews.csv

```csv
review_id,platform,rating,review_text,user_name,date,app_version
R001,iOS,1,"App crashes immediately on startup on iPhone 13 Pro...",John D.,2024-01-15,2.3.1
R002,Android,5,"Love this app! Best productivity app...",Sarah M.,2024-01-16,2.3.1
R003,iOS,4,"Would love to see dark mode added...",Mike R.,2024-01-17,2.3.1
```

### support_emails.csv

```csv
email_id,subject,body,sender_email,timestamp,priority
E001,"URGENT: App crashes on startup","The app crashes immediately...",john.smith@example.com,2024-01-15 09:30:00,Critical
E002,"Feature Request: Dark Mode","Please add dark mode support...",sarah.jones@example.com,2024-02-01 14:20:00,High
```

### expected_classifications.csv

```csv
source_id,source_type,text,expected_category,rating,priority
R001,app_review,"App crashes immediately on startup...",Bug,1,
R002,app_review,"Love this app! Best productivity app...",Praise,5,
E001,support_email,"URGENT: App crashes...",Bug,,Critical
```

---

## ✅ **Quick Commands**

```bash
# Generate mock data
python feedback_analysis_system/generate_mock_data.py

# Or from within the directory
cd feedback_analysis_system
python generate_mock_data.py

# Test with generated data
python main.py data/mock/app_store_reviews.csv --report

# Validate accuracy
python -c "
from agents.feedback_classifier_agent import FeedbackClassifierAgent
import pandas as pd

df = pd.read_csv('data/mock/app_store_reviews.csv')
classifier = FeedbackClassifierAgent()
classified = classifier.batch_classify(df)
print('Generated and classified', len(classified), 'reviews')
"
```

---

## 🎓 **Best Practices**

1. **Use consistent seed** for reproducible data
2. **Maintain proper distributions** for realistic testing
3. **Include edge cases** (very short, very long, mixed sentiments)
4. **Cross-validate** with expected_classifications.csv
5. **Test with various batch sizes** (10, 50, 100, 500)

---

**Status**: ✅ Complete  
**Generator**: `generate_mock_data.py`  
**Output**: 150 realistic test items  
**Ready to Use**: YES

