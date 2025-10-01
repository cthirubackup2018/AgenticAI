# 🚀 Quick Start Guide

Get up and running with the Feedback Analysis System in 5 minutes!

## 📋 Prerequisites

- Python 3.8 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## ⚡ Quick Setup

### 1. Install Dependencies

```bash
# Navigate to project directory
cd feedback_analysis_system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure API Key

**Option A: Environment Variable**
```bash
# Create .env file from example
cp env.example .env

# Edit .env and add your API key
# OPENAI_API_KEY=sk-...
```

**Option B: Direct Export (Temporary)**
```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="sk-..."

# macOS/Linux
export OPENAI_API_KEY="sk-..."
```

### 3. Run the Dashboard

```bash
# Start Streamlit dashboard
streamlit run ui/dashboard.py

# Or use the convenience script
python run_dashboard.py
```

The dashboard will open at `http://localhost:8501`

## 🎯 Try It Out with Sample Data

### Using the Dashboard

1. **Launch the dashboard** (see step 3 above)
2. **Upload sample data**:
   - Navigate to "Upload & Process" tab
   - Upload `data/mock/sample_app_reviews.csv` or `data/mock/sample_support_emails.csv`
3. **Click "Start Analysis"**
4. **View results** in the "Tickets" and "Analytics" tabs

### Using Command Line

```bash
# Process sample app reviews
python main.py data/mock/sample_app_reviews.csv

# Process support emails
python main.py data/mock/sample_support_emails.csv

# Check output
ls data/output/
```

## 📊 Understanding the Output

Generated tickets will be saved to `data/output/tickets.csv` with:
- **ticket_id**: Unique identifier
- **title**: Short description
- **description**: Full feedback text
- **category**: Bug, Feature, Complaint, or Praise
- **priority**: Critical, High, Medium, or Low
- **status**: Open, In Progress, Resolved, etc.
- **source**: Origin of feedback
- **created_date**: Timestamp

## 🎨 Customization

### Edit Configuration

```bash
# Edit config.yaml to customize:
nano config.yaml
```

Key settings:
- `llm.model`: Change AI model (gpt-4, gpt-3.5-turbo)
- `llm.temperature`: Adjust creativity (0.0-1.0)
- `processing.batch_size`: Items per batch
- `categories`: Feedback categories
- `priority_levels`: Priority options

### Create Your Own Data

Your CSV should have these columns (minimum):

**For App Reviews:**
```csv
review_id,rating,review_text,date,app_version
```

**For Support Emails:**
```csv
ticket_id,subject,body,date,customer_email
```

## 🧪 Testing

Run the test suite:
```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=feedback_analysis_system tests/

# Run specific test file
pytest tests/test_csv_handler.py -v
```

## 🔧 Common Issues

### Issue: "No module named 'crewai'"
**Solution**: Make sure virtual environment is activated and dependencies are installed
```bash
pip install -r requirements.txt
```

### Issue: "OpenAI API key not found"
**Solution**: Set your API key in .env file or as environment variable

### Issue: "Port 8501 already in use"
**Solution**: Streamlit is already running, or specify different port:
```bash
streamlit run ui/dashboard.py --server.port 8502
```

## 📚 Next Steps

1. **Read the full [README.md](README.md)** for detailed documentation
2. **Explore the [config.yaml](config.yaml)** for all configuration options
3. **Check out the agents** in `agents/` directory
4. **Customize the UI** in `ui/` directory
5. **Add new features** and submit a PR!

## 🆘 Need Help?

- 📖 Read the [full documentation](README.md)
- 🐛 Report issues on GitHub
- 💬 Join our community discussions

---

**Happy Analyzing! 🎉**

