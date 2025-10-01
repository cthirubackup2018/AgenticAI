# 🤖 Intelligent User Feedback Analysis and Action System

An advanced AI-powered system for analyzing user feedback from multiple sources (app store reviews, support emails) and automatically generating actionable tickets using **CrewAI** multi-agent orchestration.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Agents](#agents)
- [API Reference](#api-reference)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

- **Multi-Agent AI System**: Utilizes CrewAI for orchestrating specialized AI agents
- **Intelligent Classification**: Automatically categorizes feedback into bugs, features, complaints, and praise
- **Advanced Bug Analysis**: Extracts severity, impact, and technical details from bug reports
- **Feature Extraction**: Identifies and prioritizes feature requests based on user needs
- **Automated Ticket Generation**: Creates structured, actionable tickets with all necessary details
- **Quality Assurance**: Built-in critic agent validates ticket quality and completeness
- **Interactive Dashboard**: Streamlit-based UI for easy interaction and visualization
- **Analytics & Insights**: Real-time analytics and trend analysis
- **CSV Processing**: Seamless handling of CSV input/output

## 🏗️ Architecture

The system uses a **multi-agent architecture** powered by CrewAI:

```
┌─────────────┐
│ CSV Reader  │ → Reads and validates input data
└─────────────┘
       ↓
┌─────────────┐
│ Classifier  │ → Categorizes feedback
└─────────────┘
       ↓
    ┌──────┴──────┐
    ↓             ↓
┌─────────┐  ┌──────────────┐
│  Bug    │  │   Feature    │
│ Analyst │  │  Extractor   │
└─────────┘  └──────────────┘
    └──────┬──────┘
           ↓
    ┌─────────────┐
    │   Ticket    │
    │   Creator   │
    └─────────────┘
           ↓
    ┌─────────────┐
    │   Quality   │
    │   Critic    │
    └─────────────┘
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- pip package manager

### Setup

1. **Clone the repository**:
```bash
git clone <repository-url>
cd feedback_analysis_system
```

2. **Create a virtual environment**:
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

5. **Configure the system**:
Edit `config.yaml` to customize settings (optional)

## ⚙️ Configuration

The system can be configured through `config.yaml`:

```yaml
llm:
  model: "gpt-4"
  temperature: 0.3

processing:
  batch_size: 10
  enable_quality_check: true

categories:
  - "Bug"
  - "Feature Request"
  - "Complaint"
  - "Praise"
```

See [config.yaml](config.yaml) for all available options.

## 📖 Usage

### Command Line Interface

Process a single CSV file:
```bash
python main.py data/input/feedback.csv
```

With custom configuration:
```bash
python main.py data/input/feedback.csv --config custom_config.yaml
```

Specify output directory:
```bash
python main.py data/input/feedback.csv --output-dir data/custom_output
```

### Streamlit Dashboard

Launch the interactive dashboard:
```bash
streamlit run ui/dashboard.py
```

Then open your browser to `http://localhost:8501`

### Python API

```python
from feedback_analysis_system.main import FeedbackAnalysisSystem

# Initialize the system
system = FeedbackAnalysisSystem(config_path="config.yaml")

# Process feedback
output_file = system.process_feedback("data/input/feedback.csv")

# Batch process multiple files
output_files = system.batch_process([
    "data/input/reviews.csv",
    "data/input/emails.csv"
])
```

## 📁 Project Structure

```
feedback_analysis_system/
├── agents/                  # AI Agents
│   ├── __init__.py
│   ├── csv_reader_agent.py         # CSV reading & validation
│   ├── feedback_classifier_agent.py # Feedback classification
│   ├── bug_analysis_agent.py       # Bug analysis
│   ├── feature_extractor_agent.py  # Feature extraction
│   ├── ticket_creator_agent.py     # Ticket generation
│   └── quality_critic_agent.py     # Quality assurance
│
├── data/                    # Data directories
│   ├── input/              # Input CSV files
│   ├── output/             # Generated tickets
│   └── mock/               # Sample/test data
│
├── ui/                      # Streamlit UI
│   ├── __init__.py
│   ├── dashboard.py        # Main dashboard
│   ├── config_panel.py     # Configuration UI
│   └── analytics.py        # Analytics & visualizations
│
├── utils/                   # Utilities
│   ├── __init__.py
│   ├── csv_handler.py      # CSV processing
│   ├── config.py           # Configuration management
│   └── logger.py           # Logging utilities
│
├── tests/                   # Unit tests
│   └── __init__.py
│
├── main.py                  # Main entry point
├── config.yaml             # Configuration file
├── requirements.txt        # Dependencies
└── README.md              # This file
```

## 🤖 Agents

### 1. CSV Reader Agent
- **Role**: Data validation specialist
- **Responsibilities**: Read and validate CSV files, ensure data quality
- **Output**: Clean, validated feedback data

### 2. Feedback Classifier Agent
- **Role**: Feedback categorization expert
- **Responsibilities**: Classify feedback into predefined categories
- **Output**: Categorized feedback with confidence scores

### 3. Bug Analysis Agent
- **Role**: Senior QA engineer
- **Responsibilities**: Analyze bugs, determine severity and impact
- **Output**: Detailed bug reports with priority levels

### 4. Feature Extractor Agent
- **Role**: Product manager
- **Responsibilities**: Extract and analyze feature requests
- **Output**: Prioritized feature requests with value assessment

### 5. Ticket Creator Agent
- **Role**: Project coordinator
- **Responsibilities**: Create well-structured, actionable tickets
- **Output**: Complete tickets ready for implementation

### 6. Quality Critic Agent
- **Role**: QA specialist
- **Responsibilities**: Review and validate ticket quality
- **Output**: Quality-assured tickets with improvement suggestions

## 📊 Input Format

Your CSV files should contain at least the following columns:

**App Store Reviews**:
```csv
review_id,rating,review_text,date,app_version
```

**Support Emails**:
```csv
ticket_id,subject,body,date,customer_email
```

## 📤 Output Format

Generated tickets CSV includes:
```csv
ticket_id,title,description,category,priority,status,source,created_date
```

## 🧪 Testing

Run tests:
```bash
pytest tests/
```

With coverage:
```bash
pytest --cov=feedback_analysis_system tests/
```

## 🔧 Development

### Code Formatting
```bash
black .
isort .
```

### Type Checking
```bash
mypy .
```

### Linting
```bash
flake8 .
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **CrewAI** - Multi-agent orchestration framework
- **LangChain** - LLM integration
- **Streamlit** - Dashboard framework
- **OpenAI** - Language models

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

## 🗺️ Roadmap

- [ ] Support for additional data sources (Zendesk, Jira, etc.)
- [ ] Real-time processing capabilities
- [ ] Advanced analytics and ML-based predictions
- [ ] Multi-language support
- [ ] Integration with project management tools
- [ ] Automated ticket routing
- [ ] Custom agent creation interface

---

**Built with ❤️ using CrewAI and Streamlit**

