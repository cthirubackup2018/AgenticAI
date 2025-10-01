"""
Unit tests for CSV Handler.
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import os

from utils.csv_handler import CSVHandler


class TestCSVHandler:
    """Test suite for CSVHandler class."""
    
    @pytest.fixture
    def csv_handler(self):
        """Create a CSV handler with temporary directories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            handler = CSVHandler(
                input_dir=os.path.join(tmpdir, "input"),
                output_dir=os.path.join(tmpdir, "output")
            )
            yield handler
    
    @pytest.fixture
    def sample_dataframe(self):
        """Create a sample DataFrame for testing."""
        return pd.DataFrame({
            'id': [1, 2, 3],
            'text': ['Bug report', 'Feature request', 'Praise'],
            'rating': [1, 4, 5]
        })
    
    def test_initialization(self, csv_handler):
        """Test CSV handler initialization."""
        assert csv_handler.input_dir.exists()
        assert csv_handler.output_dir.exists()
    
    def test_write_and_read_csv(self, csv_handler, sample_dataframe):
        """Test writing and reading CSV files."""
        # Write CSV
        output_path = csv_handler.write_csv(sample_dataframe, "test.csv")
        assert os.path.exists(output_path)
        
        # Read CSV
        df = csv_handler.read_csv(output_path)
        assert len(df) == 3
        assert list(df.columns) == ['id', 'text', 'rating']
    
    def test_validate_csv_success(self, csv_handler, sample_dataframe):
        """Test successful CSV validation."""
        required_columns = ['id', 'text', 'rating']
        assert csv_handler.validate_csv(sample_dataframe, required_columns)
    
    def test_validate_csv_failure(self, csv_handler, sample_dataframe):
        """Test CSV validation failure with missing columns."""
        required_columns = ['id', 'text', 'missing_column']
        
        with pytest.raises(ValueError) as exc_info:
            csv_handler.validate_csv(sample_dataframe, required_columns)
        
        assert 'missing_column' in str(exc_info.value)
    
    def test_clean_data(self, csv_handler):
        """Test data cleaning functionality."""
        # Create DataFrame with duplicates and missing values
        df = pd.DataFrame({
            'id': [1, 1, 2, 3, 4],
            'text': ['Test', 'Test', 'Another', None, 'Last'],
            'value': [10, 10, 20, 30, None]
        })
        
        cleaned_df = csv_handler.clean_data(df)
        
        # Check duplicates removed
        assert len(cleaned_df) == 4
        
        # Check NaN in text columns filled with empty string
        assert cleaned_df['text'].isna().sum() == 0
    
    def test_prepare_tickets_csv(self, csv_handler):
        """Test ticket CSV preparation."""
        tickets = [
            {
                'ticket_id': 'T001',
                'title': 'Bug in login',
                'category': 'Bug',
                'priority': 'High'
            },
            {
                'ticket_id': 'T002',
                'title': 'Feature request',
                'category': 'Feature',
                'priority': 'Medium'
            }
        ]
        
        output_path = csv_handler.prepare_tickets_csv(tickets, "tickets.csv")
        
        # Verify file exists
        assert os.path.exists(output_path)
        
        # Read and verify content
        df = pd.read_csv(output_path)
        assert len(df) == 2
        assert 'ticket_id' in df.columns
        assert 'title' in df.columns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

