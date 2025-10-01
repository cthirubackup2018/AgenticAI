"""
CSV Reader Agent - Reads and validates CSV files containing user feedback.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging

from crewai import Agent, Task
from langchain_openai import ChatOpenAI

# Set up logger
logger = logging.getLogger(__name__)


class CSVReaderAgent:
    """
    CrewAI Agent responsible for reading, validating, and parsing CSV feedback files.
    
    Supports two types of feedback sources:
    1. App Store Reviews
    2. Support Emails
    """
    
    # Expected column schemas
    APP_REVIEW_COLUMNS = [
        'review_id', 'platform', 'rating', 'review_text', 
        'user_name', 'date', 'app_version'
    ]
    
    SUPPORT_EMAIL_COLUMNS = [
        'email_id', 'subject', 'body', 'sender_email', 
        'timestamp', 'priority'
    ]
    
    def __init__(self, llm=None):
        """
        Initialize the CSV Reader Agent.
        
        Args:
            llm: Language model instance (defaults to GPT-4)
        """
        self.llm = llm or ChatOpenAI(model="gpt-4", temperature=0.1)
        self.stats = {
            'files_processed': 0,
            'total_records': 0,
            'valid_records': 0,
            'invalid_records': 0,
            'errors': []
        }
    
    def create_agent(self) -> Agent:
        """Create and configure the CSV Reader Agent."""
        return Agent(
            role='CSV Data Reader & Validator',
            goal='Read, validate, and parse CSV files containing user feedback from app stores and support emails with high accuracy',
            backstory="""You are an expert data analyst specialized in reading and validating 
            CSV files. You ensure data quality by checking for proper formatting, missing values, 
            and data consistency. You have years of experience handling messy real-world data 
            and know how to clean and standardize it effectively. You prepare clean, validated 
            data for further analysis while maintaining detailed logs of the parsing process.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def read_app_reviews(self, file_path: str) -> pd.DataFrame:
        """
        Read and parse app store reviews from CSV file.
        
        Args:
            file_path: Path to the app reviews CSV file
            
        Returns:
            Cleaned and validated DataFrame with app reviews
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file structure is invalid
        """
        logger.info(f"Reading app store reviews from: {file_path}")
        
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            initial_count = len(df)
            
            logger.info(f"Loaded {initial_count} records from app reviews CSV")
            
            # Validate structure
            if not self.validate_data_structure(df, self.APP_REVIEW_COLUMNS):
                raise ValueError(f"Invalid CSV structure. Expected columns: {self.APP_REVIEW_COLUMNS}")
            
            # Clean and standardize
            df = self.clean_and_standardize(df)
            
            # Specific validations for app reviews
            df = self._validate_app_reviews(df)
            
            # Convert date to datetime
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            
            # Remove rows with invalid dates
            invalid_dates = df['date'].isna().sum()
            if invalid_dates > 0:
                logger.warning(f"Removed {invalid_dates} records with invalid dates")
                df = df.dropna(subset=['date'])
            
            final_count = len(df)
            self._update_stats(initial_count, final_count)
            
            logger.info(f"Successfully processed {final_count} valid app reviews")
            
            return df
            
        except FileNotFoundError:
            error_msg = f"File not found: {file_path}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            raise
        except Exception as e:
            error_msg = f"Error reading app reviews: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            raise
    
    def read_support_emails(self, file_path: str) -> pd.DataFrame:
        """
        Read and parse support emails from CSV file.
        
        Args:
            file_path: Path to the support emails CSV file
            
        Returns:
            Cleaned and validated DataFrame with support emails
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file structure is invalid
        """
        logger.info(f"Reading support emails from: {file_path}")
        
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            initial_count = len(df)
            
            logger.info(f"Loaded {initial_count} records from support emails CSV")
            
            # Validate structure
            if not self.validate_data_structure(df, self.SUPPORT_EMAIL_COLUMNS):
                raise ValueError(f"Invalid CSV structure. Expected columns: {self.SUPPORT_EMAIL_COLUMNS}")
            
            # Clean and standardize
            df = self.clean_and_standardize(df)
            
            # Specific validations for support emails
            df = self._validate_support_emails(df)
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            
            # Remove rows with invalid timestamps
            invalid_timestamps = df['timestamp'].isna().sum()
            if invalid_timestamps > 0:
                logger.warning(f"Removed {invalid_timestamps} records with invalid timestamps")
                df = df.dropna(subset=['timestamp'])
            
            final_count = len(df)
            self._update_stats(initial_count, final_count)
            
            logger.info(f"Successfully processed {final_count} valid support emails")
            
            return df
            
        except FileNotFoundError:
            error_msg = f"File not found: {file_path}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            raise
        except Exception as e:
            error_msg = f"Error reading support emails: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            raise
    
    def validate_data_structure(self, df: pd.DataFrame, expected_columns: List[str]) -> bool:
        """
        Validate that DataFrame contains all expected columns.
        
        Args:
            df: DataFrame to validate
            expected_columns: List of required column names
            
        Returns:
            True if valid, False otherwise
        """
        if df is None or df.empty:
            logger.error("DataFrame is None or empty")
            return False
        
        missing_columns = set(expected_columns) - set(df.columns)
        extra_columns = set(df.columns) - set(expected_columns)
        
        if missing_columns:
            logger.error(f"Missing required columns: {missing_columns}")
            return False
        
        if extra_columns:
            logger.warning(f"Extra columns found (will be ignored): {extra_columns}")
        
        logger.info("Data structure validation passed")
        return True
    
    def clean_and_standardize(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize the DataFrame.
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Cleaned DataFrame
        """
        logger.info("Starting data cleaning and standardization")
        
        # Create a copy to avoid modifying original
        df = df.copy()
        
        # Remove duplicate rows
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            logger.info(f"Removing {duplicates} duplicate rows")
            df = df.drop_duplicates()
        
        # Remove rows where ALL values are missing
        all_na_rows = df.isna().all(axis=1).sum()
        if all_na_rows > 0:
            logger.info(f"Removing {all_na_rows} rows with all missing values")
            df = df.dropna(how='all')
        
        # Strip whitespace from string columns
        string_columns = df.select_dtypes(include=['object']).columns
        for col in string_columns:
            df[col] = df[col].astype(str).str.strip()
            # Replace 'nan' string with actual NaN
            df[col] = df[col].replace(['nan', 'NaN', 'None', ''], np.nan)
        
        # Reset index
        df = df.reset_index(drop=True)
        
        logger.info("Data cleaning completed")
        return df
    
    def _validate_app_reviews(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate app-specific fields."""
        df = df.copy()
        initial_count = len(df)
        
        # Validate rating (should be 1-5)
        df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
        df = df[df['rating'].between(1, 5)]
        
        removed = initial_count - len(df)
        if removed > 0:
            logger.warning(f"Removed {removed} records with invalid ratings")
        
        # Ensure review_text is not empty
        df = df[df['review_text'].notna() & (df['review_text'] != '')]
        
        # Ensure required fields are present
        required_fields = ['review_id', 'review_text', 'rating']
        df = df.dropna(subset=required_fields)
        
        return df
    
    def _validate_support_emails(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate support email-specific fields."""
        df = df.copy()
        initial_count = len(df)
        
        # Validate email format (basic check)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        valid_emails = df['sender_email'].astype(str).str.match(email_pattern)
        df = df[valid_emails]
        
        removed = initial_count - len(df)
        if removed > 0:
            logger.warning(f"Removed {removed} records with invalid email addresses")
        
        # Standardize priority levels
        if 'priority' in df.columns:
            priority_map = {
                'low': 'Low',
                'medium': 'Medium',
                'high': 'High',
                'critical': 'Critical',
                'urgent': 'Critical'
            }
            df['priority'] = df['priority'].astype(str).str.lower().map(
                lambda x: priority_map.get(x, 'Medium')
            )
        
        # Ensure required fields are present
        required_fields = ['email_id', 'subject', 'body']
        df = df.dropna(subset=required_fields)
        
        return df
    
    def batch_process(self, file_paths: List[str], file_type: str = 'auto') -> pd.DataFrame:
        """
        Process multiple CSV files and combine them.
        
        Args:
            file_paths: List of file paths to process
            file_type: Type of files ('app_reviews', 'support_emails', or 'auto')
            
        Returns:
            Combined DataFrame with all records
        """
        logger.info(f"Starting batch processing of {len(file_paths)} files")
        
        all_dataframes = []
        
        for file_path in file_paths:
            try:
                # Auto-detect file type if needed
                if file_type == 'auto':
                    detected_type = self._detect_file_type(file_path)
                else:
                    detected_type = file_type
                
                # Read based on type
                if detected_type == 'app_reviews':
                    df = self.read_app_reviews(file_path)
                elif detected_type == 'support_emails':
                    df = self.read_support_emails(file_path)
                else:
                    logger.warning(f"Unknown file type for {file_path}, skipping")
                    continue
                
                # Add source file column
                df['source_file'] = Path(file_path).name
                all_dataframes.append(df)
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {str(e)}")
                self.stats['errors'].append(f"{file_path}: {str(e)}")
                continue
        
        if not all_dataframes:
            logger.error("No valid data found in any files")
            return pd.DataFrame()
        
        # Combine all dataframes
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        logger.info(f"Batch processing complete: {len(combined_df)} total records")
        
        return combined_df
    
    def _detect_file_type(self, file_path: str) -> str:
        """Auto-detect file type based on columns."""
        try:
            df = pd.read_csv(file_path, nrows=1)
            
            if set(self.APP_REVIEW_COLUMNS).issubset(set(df.columns)):
                return 'app_reviews'
            elif set(self.SUPPORT_EMAIL_COLUMNS).issubset(set(df.columns)):
                return 'support_emails'
            else:
                return 'unknown'
        except Exception as e:
            logger.error(f"Error detecting file type: {str(e)}")
            return 'unknown'
    
    def _update_stats(self, initial_count: int, final_count: int):
        """Update processing statistics."""
        self.stats['files_processed'] += 1
        self.stats['total_records'] += initial_count
        self.stats['valid_records'] += final_count
        self.stats['invalid_records'] += (initial_count - final_count)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get parsing statistics.
        
        Returns:
            Dictionary with processing statistics
        """
        return {
            'files_processed': self.stats['files_processed'],
            'total_records': self.stats['total_records'],
            'valid_records': self.stats['valid_records'],
            'invalid_records': self.stats['invalid_records'],
            'success_rate': (
                self.stats['valid_records'] / self.stats['total_records'] * 100
                if self.stats['total_records'] > 0 else 0
            ),
            'errors': self.stats['errors']
        }
    
    def reset_stats(self):
        """Reset processing statistics."""
        self.stats = {
            'files_processed': 0,
            'total_records': 0,
            'valid_records': 0,
            'invalid_records': 0,
            'errors': []
        }
        logger.info("Statistics reset")

