# 📊 Streamlit Dashboard - Complete Guide

## Overview

The Streamlit dashboard (`ui/dashboard_new.py`) provides a **comprehensive real-time monitoring and control interface** for the feedback analysis system.

---

## 🚀 Quick Start

### Launch Dashboard

```bash
cd feedback_analysis_system
streamlit run ui/dashboard_new.py
```

The dashboard will open at `http://localhost:8501`

---

## 📱 Dashboard Layout

### Sidebar
- **⚙️ System Control** - Agent status indicators
- **📊 Quick Stats** - Real-time metrics
- **⚙️ Configuration** - System settings

### Main Tabs
1. **📊 Overview** - System status and recent activity
2. **📤 Process Feedback** - Upload and process CSV files
3. **🎫 Tickets** - View and filter generated tickets
4. **📈 Analytics** - Charts and insights
5. **🔍 Review & Approve** - Manual ticket review

---

## 🎯 Features

### 1. **Overview Tab**

**Key Metrics Cards**:
- Total Feedback processed
- Tickets Created
- Approval Rate
- Average Quality Score

**Agent Performance Indicators**:
- 🟢 Ready - Agent available
- 🟡 Processing - Agent working
- 🔴 Error - Agent failed

**Recent Activity Table**:
- Last 10 processing runs
- Timestamp, file, status, tickets created, duration

**Processing Statistics**:
- Classification distribution (pie chart)
- Quality distribution (bar chart)

---

### 2. **Process Feedback Tab**

**File Upload**:
- App Store Reviews uploader (left column)
- Support Emails uploader (right column)
- Preview first 5 rows
- Row/column count

**Processing Options**:
- File Type selector (Auto-detect, App Reviews, Support Emails)
- Min Confidence slider (0.0 - 1.0)
- Quality Threshold slider (1-10)

**Start Analysis Button**:
- Disabled if no file uploaded
- Shows progress bar during processing
- Displays step-by-step status
- Shows success metrics after completion

**Processing Feedback**:
```
🔄 Processing feedback...
Step 1/6: Reading CSV... ✓
Step 2/6: Classifying... ✓
Step 3/6: Analyzing... ✓
Step 4/6: Creating tickets... ✓
Step 5/6: Quality review... ✓
Step 6/6: Saving results... ✓

✅ Success!
```

---

### 3. **Tickets Tab**

**Filters**:
- Category filter (Bug, Feature Request, etc.)
- Priority filter (Critical, High, Medium, Low)
- Team filter (Mobile Team, Design Team, etc.)
- Search by title

**Ticket Table**:
- ticket_id, category, priority, title, assignee, effort
- Sortable columns
- Responsive width

**Ticket Details**:
- Full description (markdown formatted)
- Technical details (JSON)
- Metadata (source, assignee, labels, effort)

**Download Button**:
- Export filtered tickets to CSV
- Timestamped filename

---

### 4. **Analytics Tab**

**Performance Metrics**:
- Duration (seconds)
- Throughput (items/second)
- Average Confidence
- Quality Score

**Charts**:
- Bug Severity Distribution (bar chart)
- Feature Complexity Distribution (bar chart)
- Category distribution (from Overview)

**Detailed Statistics**:
- Expandable JSON view of all stats
- Input, classification, analysis, tickets, quality, performance

---

### 5. **Review & Approve Tab**

**Tickets Needing Review**:
- Count of tickets flagged for review
- Ticket selector dropdown

**Ticket Details Display**:
- Full ticket information
- Description and metadata
- Technical details (JSON)

**Review Actions**:
- ✅ **Approve** button - Moves to approved
- ✏️ **Edit** button - Edit ticket (coming soon)
- ❌ **Reject** button - Moves to rejected

---

## 🎨 Visual Features

### Status Indicators
- 🟢 Green - Ready/Success
- 🟡 Yellow - Processing/Warning
- 🔴 Red - Error/Critical

### Progress Bars
- Real-time during processing
- Step-by-step completion (1/6, 2/6, etc.)

### Charts
- Pie charts for distributions
- Bar charts for metrics
- Interactive Plotly visualizations

### Color Coding
- Critical - Red
- High - Orange
- Medium - Yellow
- Low - Green

---

## 💡 Usage Examples

### Example 1: Process App Reviews

1. Click "Process Feedback" tab
2. Upload `sample_app_reviews.csv`
3. Set File Type to "App Reviews"
4. Adjust Min Confidence to 0.6
5. Click "🚀 Start Analysis"
6. Wait for processing (~5-10 seconds)
7. View results in "Tickets" tab

### Example 2: View Tickets

1. Click "Tickets" tab
2. Filter by Priority: "High"
3. Filter by Category: "Bug"
4. Select a ticket to view details
5. Download filtered tickets

### Example 3: Review Quality Report

1. Process feedback
2. Click "Analytics" tab
3. View charts and metrics
4. Expand "View Full Statistics"
5. Check approval rate and quality scores

### Example 4: Manual Review

1. Click "Review & Approve" tab
2. Select ticket from dropdown
3. Review details
4. Click "Approve" or "Reject"

---

## ⚙️ Configuration

### Session State Variables

```python
st.session_state.processing_history      # List of past runs
st.session_state.agent_status           # Current agent status
st.session_state.current_tickets        # DataFrame of tickets
st.session_state.processing_stats       # Latest statistics
st.session_state.last_processing_time   # Timestamp
```

### Customization

**Change colors in CSS**:
```python
.big-metric { color: #1f77b4; }      # Metric color
.status-good { color: #00C851; }     # Success color
.status-warning { color: #ffbb33; }  # Warning color
.status-error { color: #ff4444; }    # Error color
```

**Adjust thresholds**:
```python
min_confidence = st.slider(..., value=0.6)  # Default 0.6
quality_threshold = st.slider(..., value=7)  # Default 7
```

---

## 🐛 Troubleshooting

### Issue: Dashboard won't start
**Solution**: Ensure all dependencies installed
```bash
pip install streamlit plotly pandas
```

### Issue: No data showing
**Solution**: Process a file first in "Process Feedback" tab

### Issue: Charts not displaying
**Solution**: Check if processing_stats is not None

### Issue: File upload fails
**Solution**: Check CSV format matches expected schema

---

## 📊 Sample Screenshots

### Overview Tab
```
┌─────────────────────────────────────────────────┐
│  Total Feedback: 15  │  Tickets: 9  │ Rate: 78% │
├─────────────────────────────────────────────────┤
│  🟢 CSV Reader   🟢 Classifier   🟢 Bug Analyst │
│  🟢 Feature Ext  🟢 Ticket Cr    🟢 Quality     │
├─────────────────────────────────────────────────┤
│  Recent Activity:                                │
│  2024-01-20 10:30 | reviews.csv | ✅ Success    │
│  2024-01-20 09:15 | emails.csv  | ✅ Success    │
└─────────────────────────────────────────────────┘
```

### Process Tab
```
┌─────────────────────────────────────────────────┐
│  Upload App Reviews     │  Upload Support Emails │
│  [Drag and Drop]        │  [Drag and Drop]       │
├─────────────────────────────────────────────────┤
│  File Type: [Auto-detect ▼]                     │
│  Min Confidence: [====●====] 0.6                │
│  Quality Threshold: [====●=] 7                  │
├─────────────────────────────────────────────────┤
│           [🚀 Start Analysis]                    │
└─────────────────────────────────────────────────┘
```

### Tickets Tab
```
┌─────────────────────────────────────────────────┐
│  Category: [All ▼]  Priority: [All ▼]  Search: │
├─────────────────────────────────────────────────┤
│  ID      │ Category │ Priority │ Title          │
│  TICK-001│ Bug      │ High     │ App crashes... │
│  TICK-002│ Feature  │ Medium   │ Dark mode...   │
├─────────────────────────────────────────────────┤
│  [📥 Download Filtered Tickets]                 │
└─────────────────────────────────────────────────┘
```

---

## 🚀 Advanced Features

### Real-time Processing
- Updates agent status during processing
- Progress bars for each step
- Live statistics updates

### Interactive Filtering
- Multi-criteria filtering
- Search functionality
- Instant updates

### Export Capabilities
- Download filtered tickets
- Timestamped filenames
- CSV format

### Quality Management
- Manual review interface
- Approve/reject actions
- Quality metrics tracking

---

## 📚 Related Files

- **Dashboard**: `ui/dashboard_new.py`
- **Config Panel**: `ui/config_panel.py`
- **Analytics**: `ui/analytics.py`
- **Main System**: `main.py`

---

## 🎓 Best Practices

1. **Always review quality report** after processing
2. **Check tickets needing review** before deployment
3. **Monitor approval rates** - should be >70%
4. **Use appropriate file types** for better accuracy
5. **Save configurations** for consistent processing

---

**Last Updated**: 2024-01-20  
**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Interface**: Streamlit Web UI

