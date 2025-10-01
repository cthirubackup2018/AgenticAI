"""
Unit tests for CSVReaderAgent.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import tempfile
import os

from agents.csv_reader_agent import CSVReaderAgent


class TestCSVReaderAgent:
    """Test suite for CSVReaderAgent class."""
    
    @pytest.fixture
    def agent(self):
        """Create a CSV Reader Agent instance."""
        return CSVReaderAgent()
    
    @pytest.fixture
    def valid_app_reviews_data(self):
        """Create valid app reviews test data."""
        return pd.DataFrame({
            'review_id': ['R001', 'R002', 'R003'],
            'platform': ['iOS', 'Android', 'iOS'],
            'rating': [5, 4, 3],
            'review_text': ['Great app!', 'Good features', 'Decent'],
            'user_name': ['John', 'Jane', 'Bob'],
            'date': ['2024-01-15', '2024-01-16', '2024-01-17'],
            'app_version': ['2.3.1', '2.3.1', '2.3.1']
        })
    
    @pytest.fixture
    def valid_support_emails_data(self):
        """Create valid support emails test data."""
        return pd.DataFrame({
            'email_id': ['E001', 'E002', 'E003'],
            'subject': ['Bug report', 'Feature request', 'Question'],
            'body': ['App crashes', 'Add dark mode', 'How to use?'],
            'sender_email': ['user1@test.com', 'user2@test.com', 'user3@test.com'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-16 11:00:00', '2024-01-17 12:00:00'],
            'priority': ['High', 'Medium', 'Low']
        })
    
    @pytest.fixture
    def temp_csv_file(self, tmp_path):
        """Create a temporary CSV file."""
        def _create_csv(df, filename='test.csv'):
            filepath = tmp_path / filename
            df.to_csv(filepath, index=False)
            return str(filepath)
        return _create_csv
    
    # Test Agent Creation
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert agent.llm is not None
        assert agent.stats['files_processed'] == 0
        assert agent.stats['total_records'] == 0
    
    def test_create_crewai_agent(self, agent):
        """Test CrewAI agent creation."""
        crewai_agent = agent.create_agent()
        
        assert crewai_agent.role == 'CSV Data Reader & Validator'
        assert crewai_agent.verbose == True
        assert crewai_agent.allow_delegation == False
    
    # Test Column Schema
    def test_app_reviews_columns(self, agent):
        """Test app reviews column schema."""
        expected = [
            'review_id', 'platform', 'rating', 'review_text',
            'user_name', 'date', 'app_version'
        ]
        assert agent.APP_REVIEW_COLUMNS == expected
    
    def test_support_emails_columns(self, agent):
        """Test support emails column schema."""
        expected = [
            'email_id', 'subject', 'body', 'sender_email',
            'timestamp', 'priority'
        ]
        assert agent.SUPPORT_EMAIL_COLUMNS == expected
    
    # Test Data Structure Validation
    def test_validate_valid_structure(self, agent, valid_app_reviews_data):
        """Test validation of valid data structure."""
        result = agent.validate_data_structure(
            valid_app_reviews_data,
            agent.APP_REVIEW_COLUMNS
        )
        assert result == True
    
    def test_validate_missing_columns(self, agent):
        """Test validation with missing columns."""
        df = pd.DataFrame({'review_id': ['R001'], 'rating': [5]})
        result = agent.validate_data_structure(df, agent.APP_REVIEW_COLUMNS)
        assert result == False
    
    def test_validate_empty_dataframe(self, agent):
        """Test validation of empty DataFrame."""
        df = pd.DataFrame()
        result = agent.validate_data_structure(df, agent.APP_REVIEW_COLUMNS)
        assert result == False
    
    def test_validate_none_dataframe(self, agent):
        """Test validation of None DataFrame."""
        result = agent.validate_data_structure(None, agent.APP_REVIEW_COLUMNS)
        assert result == False
    
    # Test Data Cleaning
    def test_clean_removes_duplicates(self, agent):
        """Test that cleaning removes duplicate rows."""
        df = pd.DataFrame({
            'review_id': ['R001', 'R001', 'R002'],
            'rating': [5, 5, 4]
        })
        cleaned = agent.clean_and_standardize(df)
        assert len(cleaned) == 2
    
    def test_clean_removes_all_na_rows(self, agent):
        """Test that cleaning removes rows with all NaN values."""
        df = pd.DataFrame({
            'review_id': ['R001', np.nan, 'R002'],
            'rating': [5, np.nan, 4]
        })
        cleaned = agent.clean_and_standardize(df)
        assert len(cleaned) == 2
    
    def test_clean_strips_whitespace(self, agent):
        """Test that cleaning strips whitespace from strings."""
        df = pd.DataFrame({
            'review_id': ['  R001  ', 'R002'],
            'text': ['  test  ', 'normal']
        })
        cleaned = agent.clean_and_standardize(df)
        assert cleaned.iloc[0]['review_id'] == 'R001'
        assert cleaned.iloc[0]['text'] == 'test'
    
    def test_clean_handles_nan_strings(self, agent):
        """Test that cleaning converts 'nan' strings to NaN."""
        df = pd.DataFrame({
            'review_id': ['R001', 'nan', 'None'],
            'text': ['test', '', 'normal']
        })
        cleaned = agent.clean_and_standardize(df)
        assert pd.isna(cleaned.iloc[1]['review_id'])
        assert pd.isna(cleaned.iloc[2]['review_id'])
    
    # Test App Reviews Reading
    def test_read_app_reviews_success(self, agent, valid_app_reviews_data, temp_csv_file):
        """Test successful reading of app reviews."""
        filepath = temp_csv_file(valid_app_reviews_data, 'app_reviews.csv')
        df = agent.read_app_reviews(filepath)
        
        assert len(df) == 3
        assert 'review_id' in df.columns
        assert df['date'].dtype == 'datetime64[ns]'
    
    def test_read_app_reviews_file_not_found(self, agent):
        """Test reading non-existent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            agent.read_app_reviews('nonexistent.csv')
    
    def test_read_app_reviews_invalid_structure(self, agent, temp_csv_file):
        """Test reading file with invalid structure raises ValueError."""
        invalid_df = pd.DataFrame({'wrong': ['data']})
        filepath = temp_csv_file(invalid_df)
        
        with pytest.raises(ValueError):
            agent.read_app_reviews(filepath)
    
    def test_read_app_reviews_filters_invalid_ratings(self, agent, temp_csv_file):
        """Test that invalid ratings are filtered out."""
        df = pd.DataFrame({
            'review_id': ['R001', 'R002', 'R003'],
            'platform': ['iOS', 'Android', 'iOS'],
            'rating': [5, 10, 3],  # 10 is invalid
            'review_text': ['Great', 'Bad rating', 'OK'],
            'user_name': ['John', 'Jane', 'Bob'],
            'date': ['2024-01-15', '2024-01-16', '2024-01-17'],
            'app_version': ['2.3.1', '2.3.1', '2.3.1']
        })
        filepath = temp_csv_file(df)
        result = agent.read_app_reviews(filepath)
        
        assert len(result) == 2  # One record filtered out
        assert all(result['rating'].between(1, 5))
    
    # Test Support Emails Reading
    def test_read_support_emails_success(self, agent, valid_support_emails_data, temp_csv_file):
        """Test successful reading of support emails."""
        filepath = temp_csv_file(valid_support_emails_data, 'support_emails.csv')
        df = agent.read_support_emails(filepath)
        
        assert len(df) == 3
        assert 'email_id' in df.columns
        assert df['timestamp'].dtype == 'datetime64[ns]'
    
    def test_read_support_emails_validates_email_format(self, agent, temp_csv_file):
        """Test that invalid email addresses are filtered out."""
        df = pd.DataFrame({
            'email_id': ['E001', 'E002', 'E003'],
            'subject': ['Test 1', 'Test 2', 'Test 3'],
            'body': ['Body 1', 'Body 2', 'Body 3'],
            'sender_email': ['valid@test.com', 'invalid-email', 'also.valid@test.com'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-16 11:00:00', '2024-01-17 12:00:00'],
            'priority': ['High', 'Medium', 'Low']
        })
        filepath = temp_csv_file(df)
        result = agent.read_support_emails(filepath)
        
        assert len(result) == 2  # One invalid email filtered out
    
    def test_read_support_emails_standardizes_priority(self, agent, temp_csv_file):
        """Test that priority levels are standardized."""
        df = pd.DataFrame({
            'email_id': ['E001', 'E002', 'E003'],
            'subject': ['Test 1', 'Test 2', 'Test 3'],
            'body': ['Body 1', 'Body 2', 'Body 3'],
            'sender_email': ['user1@test.com', 'user2@test.com', 'user3@test.com'],
            'timestamp': ['2024-01-15 10:00:00', '2024-01-16 11:00:00', '2024-01-17 12:00:00'],
            'priority': ['low', 'MEDIUM', 'urgent']
        })
        filepath = temp_csv_file(df)
        result = agent.read_support_emails(filepath)
        
        assert result.iloc[0]['priority'] == 'Low'
        assert result.iloc[1]['priority'] == 'Medium'
        assert result.iloc[2]['priority'] == 'Critical'  # urgent -> Critical
    
    # Test Batch Processing
    def test_batch_process_single_file(self, agent, valid_app_reviews_data, temp_csv_file):
        """Test batch processing with single file."""
        filepath = temp_csv_file(valid_app_reviews_data, 'app_reviews.csv')
        df = agent.batch_process([filepath], file_type='app_reviews')
        
        assert len(df) == 3
        assert 'source_file' in df.columns
    
    def test_batch_process_multiple_files(self, agent, valid_app_reviews_data, temp_csv_file, tmp_path):
        """Test batch processing with multiple files."""
        file1 = temp_csv_file(valid_app_reviews_data, 'reviews1.csv')
        file2 = temp_csv_file(valid_app_reviews_data, 'reviews2.csv')
        
        df = agent.batch_process([file1, file2], file_type='app_reviews')
        
        assert len(df) == 6  # 3 records × 2 files
        assert len(df['source_file'].unique()) == 2
    
    def test_batch_process_handles_errors_gracefully(self, agent, valid_app_reviews_data, temp_csv_file):
        """Test that batch processing continues on errors."""
        valid_file = temp_csv_file(valid_app_reviews_data, 'valid.csv')
        invalid_file = 'nonexistent.csv'
        
        df = agent.batch_process([valid_file, invalid_file], file_type='app_reviews')
        
        assert len(df) == 3  # Only valid file processed
        assert len(agent.stats['errors']) > 0
    
    # Test Statistics
    def test_stats_tracking(self, agent, valid_app_reviews_data, temp_csv_file):
        """Test that statistics are tracked correctly."""
        filepath = temp_csv_file(valid_app_reviews_data)
        agent.read_app_reviews(filepath)
        
        stats = agent.get_stats()
        
        assert stats['files_processed'] == 1
        assert stats['total_records'] == 3
        assert stats['valid_records'] == 3
        assert stats['invalid_records'] == 0
        assert stats['success_rate'] == 100.0
    
    def test_reset_stats(self, agent, valid_app_reviews_data, temp_csv_file):
        """Test resetting statistics."""
        filepath = temp_csv_file(valid_app_reviews_data)
        agent.read_app_reviews(filepath)
        
        agent.reset_stats()
        stats = agent.get_stats()
        
        assert stats['files_processed'] == 0
        assert stats['total_records'] == 0
        assert stats['errors'] == []
    
    # Test DateTime Conversion
    def test_datetime_conversion_app_reviews(self, agent, valid_app_reviews_data, temp_csv_file):
        """Test datetime conversion for app reviews."""
        filepath = temp_csv_file(valid_app_reviews_data)
        df = agent.read_app_reviews(filepath)
        
        assert df['date'].dtype == 'datetime64[ns]'
        assert not df['date'].isna().any()
    
    def test_datetime_conversion_support_emails(self, agent, valid_support_emails_data, temp_csv_file):
        """Test datetime conversion for support emails."""
        filepath = temp_csv_file(valid_support_emails_data)
        df = agent.read_support_emails(filepath)
        
        assert df['timestamp'].dtype == 'datetime64[ns]'
        assert not df['timestamp'].isna().any()
    
    def test_invalid_dates_removed(self, agent, temp_csv_file):
        """Test that rows with invalid dates are removed."""
        df = pd.DataFrame({
            'review_id': ['R001', 'R002', 'R003'],
            'platform': ['iOS', 'Android', 'iOS'],
            'rating': [5, 4, 3],
            'review_text': ['Great', 'Good', 'OK'],
            'user_name': ['John', 'Jane', 'Bob'],
            'date': ['2024-01-15', 'invalid-date', '2024-01-17'],
            'app_version': ['2.3.1', '2.3.1', '2.3.1']
        })
        filepath = temp_csv_file(df)
        result = agent.read_app_reviews(filepath)
        
        assert len(result) == 2  # One invalid date removed


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

