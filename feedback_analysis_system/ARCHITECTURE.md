# 🏛️ System Architecture

## Overview

The Feedback Analysis System is built on a **multi-agent architecture** using CrewAI for orchestration. Each agent is specialized for a specific task in the feedback analysis pipeline.

## System Components

### 1. **Agent Layer** (`agents/`)

The core intelligence of the system, consisting of 6 specialized AI agents:

```
┌─────────────────────────────────────────────────────────────┐
│                     AGENT PIPELINE                           │
└─────────────────────────────────────────────────────────────┘

    📥 INPUT: CSV Files (Reviews, Emails)
           │
           ↓
    ┌──────────────┐
    │ CSV Reader   │ → Validates & cleans input data
    │   Agent      │
    └──────────────┘
           │
           ↓
    ┌──────────────┐
    │ Classifier   │ → Categorizes feedback
    │   Agent      │   (Bug/Feature/Complaint/Praise)
    └──────────────┘
           │
           ├──────────────┬──────────────┐
           ↓              ↓              ↓
    ┌──────────┐   ┌─────────────┐   ┌────────────┐
    │   Bug    │   │   Feature   │   │   Other    │
    │ Analyst  │   │  Extractor  │   │  Analysis  │
    └──────────┘   └─────────────┘   └────────────┘
           │              │              │
           └──────────────┴──────────────┘
                          │
                          ↓
                   ┌──────────────┐
                   │   Ticket     │ → Creates structured tickets
                   │   Creator    │
                   └──────────────┘
                          │
                          ↓
                   ┌──────────────┐
                   │   Quality    │ → Validates & improves
                   │   Critic     │
                   └──────────────┘
                          │
                          ↓
    📤 OUTPUT: Structured Tickets (CSV)
```

#### Agent Responsibilities

| Agent | Role | Temperature | Key Function |
|-------|------|------------|--------------|
| **CSV Reader** | Data Validator | 0.1 | Read, validate, clean input |
| **Classifier** | Categorizer | 0.3 | Classify feedback types |
| **Bug Analyst** | QA Engineer | 0.2 | Analyze bugs, assign severity |
| **Feature Extractor** | Product Manager | 0.3 | Extract & prioritize features |
| **Ticket Creator** | Coordinator | 0.1 | Create actionable tickets |
| **Quality Critic** | QA Specialist | 0.2 | Validate ticket quality |

### 2. **UI Layer** (`ui/`)

Streamlit-based interactive dashboard with three main components:

```
┌─────────────────────────────────────────────────────────┐
│                   STREAMLIT DASHBOARD                    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌────────────┐  ┌─────────────┐  ┌──────────────┐    │
│  │  Upload &  │  │  Analytics  │  │   Tickets    │    │
│  │  Process   │  │  & Charts   │  │   Viewer     │    │
│  └────────────┘  └─────────────┘  └──────────────┘    │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Configuration Panel (Sidebar)             │  │
│  │  • API Settings  • Processing Options             │  │
│  │  • Categories   • Export Settings                 │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**Components:**
- `dashboard.py` - Main dashboard & orchestration
- `config_panel.py` - Configuration UI
- `analytics.py` - Charts & visualizations

### 3. **Utility Layer** (`utils/`)

Supporting utilities for the system:

```
┌─────────────────────────────────────────────────────┐
│                  UTILITY MODULES                     │
├─────────────────────────────────────────────────────┤
│                                                      │
│  CSVHandler                                          │
│  ├── Read/Write CSV files                           │
│  ├── Data validation                                │
│  ├── Data cleaning                                  │
│  └── Ticket formatting                              │
│                                                      │
│  Config                                              │
│  ├── Load YAML configuration                        │
│  ├── Environment variable override                  │
│  ├── Agent-specific configs                         │
│  └── Runtime config updates                         │
│                                                      │
│  Logger                                              │
│  ├── Structured logging                             │
│  ├── File & console output                          │
│  ├── Execution time tracking                        │
│  └── Error tracking                                 │
└─────────────────────────────────────────────────────┘
```

### 4. **Data Flow**

```
┌──────────────┐
│   CSV Files  │
│  (Input)     │
└──────────────┘
        │
        ↓
┌──────────────┐
│  CSVHandler  │ → Reads & validates
└──────────────┘
        │
        ↓
┌──────────────┐
│ Agent Crew   │ → Processes with AI
│ (CrewAI)     │
└──────────────┘
        │
        ↓
┌──────────────┐
│   Tickets    │ → Structured output
│   (CSV)      │
└──────────────┘
        │
        ↓
┌──────────────┐
│  Dashboard   │ → Visualizes results
│ (Streamlit)  │
└──────────────┘
```

## Technology Stack

### Core Framework
- **CrewAI** (0.28.8) - Multi-agent orchestration
- **LangChain** (0.1.20) - LLM integration
- **OpenAI** (1.30.1) - Language models (GPT-4)

### UI & Visualization
- **Streamlit** (1.34.0) - Dashboard framework
- **Plotly** (5.22.0) - Interactive charts

### Data Processing
- **Pandas** (2.2.2) - Data manipulation
- **NumPy** (1.26.4) - Numerical operations

### Configuration & Utilities
- **PyYAML** (6.0.1) - Configuration management
- **Python-dotenv** (1.0.1) - Environment variables

## Design Patterns

### 1. **Agent Pattern**
Each agent is a self-contained class with:
- Specific role and expertise
- Configured LLM instance
- Clear input/output contract

### 2. **Pipeline Pattern**
Sequential processing through specialized stages:
```
Read → Classify → Analyze → Create → Validate
```

### 3. **Configuration Pattern**
Centralized configuration with:
- YAML-based defaults
- Environment variable overrides
- Runtime updates

### 4. **Utility Pattern**
Reusable utilities for:
- Data handling (CSVHandler)
- Configuration (Config)
- Logging (Logger)

## Scalability Considerations

### Current Architecture
- **Single-threaded** processing
- **File-based** I/O
- **Local** execution

### Future Enhancements

1. **Parallel Processing**
   - Multi-threaded agent execution
   - Batch processing optimization
   - Async I/O operations

2. **Data Sources**
   - Database integration (PostgreSQL, MongoDB)
   - API connectors (Zendesk, Jira, etc.)
   - Real-time streaming

3. **Deployment**
   - Containerization (Docker)
   - Cloud deployment (AWS, GCP, Azure)
   - Microservices architecture

4. **Advanced Features**
   - ML-based priority prediction
   - Sentiment analysis
   - Duplicate detection
   - Auto-routing to teams

## Security Considerations

### Current Implementation
- API keys via environment variables
- Local file processing
- No user authentication

### Production Requirements
- **Authentication**: User login & authorization
- **Encryption**: Data at rest and in transit
- **API Security**: Rate limiting, key rotation
- **Audit Logging**: Track all operations
- **Data Privacy**: PII handling, GDPR compliance

## Performance Metrics

### Expected Performance
- **Processing Speed**: ~10-50 items/minute (depends on LLM)
- **Batch Size**: Configurable (default: 10)
- **Memory Usage**: ~500MB - 2GB
- **API Costs**: ~$0.01-0.05 per feedback item (GPT-4)

### Optimization Opportunities
1. Use GPT-3.5-turbo for faster/cheaper processing
2. Implement caching for repeated queries
3. Batch API calls efficiently
4. Pre-filter obvious categories

## Error Handling

### Retry Mechanism
- Configurable max retries (default: 3)
- Exponential backoff
- Graceful degradation

### Logging
- All errors logged with context
- Separate error logs
- Alert mechanisms (future)

## Testing Strategy

### Unit Tests
- Individual component testing
- Mock external dependencies
- Edge case coverage

### Integration Tests
- End-to-end pipeline
- Agent interaction
- UI workflows

### Performance Tests
- Load testing
- Stress testing
- API rate limit handling

## Monitoring & Observability

### Current Logging
- File-based logs
- Console output
- Execution time tracking

### Future Monitoring
- Application metrics (Prometheus)
- Distributed tracing (Jaeger)
- Error tracking (Sentry)
- Performance monitoring (New Relic)

## Configuration Management

### Hierarchy
1. **Default** (config.yaml)
2. **Environment Variables** (override)
3. **Runtime** (UI/API updates)

### Key Configurations
- LLM model & parameters
- Agent behaviors
- Processing options
- Data paths
- UI settings

---

**Last Updated**: 2024-01-20
**Version**: 1.0.0

