"""
Pytest configuration and shared fixtures.
"""

import pytest
import pandas as pd
import tempfile
import os
from pathlib import Path


# Shared test data fixtures
@pytest.fixture
def valid_app_review_data():
    """Create valid app review test data."""
    return pd.DataFrame({
        'review_id': ['R001', 'R002', 'R003', 'R004', 'R005'],
        'platform': ['iOS', 'Android', 'iOS', 'Android', 'iOS'],
        'rating': [1, 5, 4, 2, 5],
        'review_text': [
            'App crashes every time I open it',
            'Love this app! Best ever!',
            'Would love to see dark mode added',
            'Very slow performance',
            'Excellent features and design'
        ],
        'user_name': ['John D.', 'Sarah M.', 'Mike R.', 'Emily K.', 'David L.'],
        'date': ['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-18', '2024-01-19'],
        'app_version': ['2.3.1', '2.3.1', '2.3.1', '2.3.1', '2.3.1']
    })


@pytest.fixture
def valid_support_email_data():
    """Create valid support email test data."""
    return pd.DataFrame({
        'email_id': ['E001', 'E002', 'E003'],
        'subject': ['Bug: App crashes', 'Feature request', 'Thank you'],
        'body': [
            'The app crashes when I try to login',
            'Please add calendar integration',
            'Great support team!'
        ],
        'sender_email': ['user1@test.com', 'user2@test.com', 'user3@test.com'],
        'timestamp': ['2024-01-15 10:00:00', '2024-01-16 11:00:00', '2024-01-17 12:00:00'],
        'priority': ['High', 'Medium', 'Low']
    })


@pytest.fixture
def temp_csv_file(tmp_path):
    """Create a temporary CSV file from DataFrame."""
    def _create(df, filename='test.csv'):
        filepath = tmp_path / filename
        df.to_csv(filepath, index=False)
        return str(filepath)
    return _create


@pytest.fixture
def mock_bug_analysis():
    """Create mock bug analysis result."""
    return {
        'bug_category': 'Crash',
        'severity': 'High',
        'user_impact_score': 85,
        'technical_details': {
            'platform': 'iOS',
            'os_version': '15.2',
            'device_model': 'iPhone 13 Pro',
            'app_version': '2.3.1',
            'error_messages': ['Memory allocation failed'],
            'affected_features': ['Profile']
        },
        'reproduction_steps': [
            'Open app',
            'Go to profile',
            'Tap upload',
            'Crash occurs'
        ],
        'has_reproduction_steps': True,
        'has_device_info': True,
        'original_text': 'App crashes when uploading photos',
        'metadata': {'review_id': 'R001', 'rating': 1}
    }


@pytest.fixture
def mock_feature_analysis():
    """Create mock feature analysis result."""
    return {
        'title': 'Dark Mode',
        'description': 'Add dark mode for better night usage',
        'feature_type': 'UI/UX Enhancement',
        'complexity': 'Simple',
        'demand_score': 8,
        'priority_score': 10,
        'original_text': 'Please add dark mode! Essential for night use.',
        'metadata': {'review_id': 'R002', 'rating': 5}
    }


@pytest.fixture
def mock_ticket():
    """Create mock ticket."""
    return {
        'ticket_id': 'TICK-0001',
        'source_id': 'R001',
        'source_type': 'app_review',
        'category': 'Bug',
        'priority': 'High',
        'title': '[High] Crash: App crashes when uploading',
        'description': '''## Original Feedback
App crashes when uploading photos

## Bug Details
**Category:** Crash
**Severity:** High
**User Impact:** 85/100

### Technical Information
- **Platform:** iOS
- **OS Version:** 15.2

### Steps to Reproduce
1. Open app
2. Upload photo
3. Crash occurs''',
        'technical_details': '{"platform":"iOS","severity":"High"}',
        'assignee_suggestion': 'Mobile Team',
        'labels': 'bug:crash, severity:high',
        'created_timestamp': '2024-01-20 10:30:00',
        'estimated_effort': '2-3 days'
    }


# Test markers
def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "performance: marks tests as performance benchmarks"
    )
    config.addinivalue_line(
        "markers", "accuracy: marks tests as accuracy measurements"
    )


# Skip tests if dependencies missing
def pytest_collection_modifyitems(config, items):
    """Modify test collection."""
    skip_if_no_sample = pytest.mark.skip(reason="Sample data files not found")
    
    for item in items:
        if "sample" in item.nodeid:
            # Check if sample files exist
            if not Path('data/mock/sample_app_reviews.csv').exists():
                item.add_marker(skip_if_no_sample)

