"""
CSV Handler utility for reading and writing CSV files.
"""

import pandas as pd
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class CSVHandler:
    """Utility class for handling CSV operations."""
    
    def __init__(self, input_dir: str = "data/input", output_dir: str = "data/output"):
        """Initialize CSV handler with input and output directories."""
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        
        # Create directories if they don't exist
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def read_csv(self, filepath: str, **kwargs) -> pd.DataFrame:
        """
        Read a CSV file and return a pandas DataFrame.
        
        Args:
            filepath: Path to the CSV file
            **kwargs: Additional arguments to pass to pd.read_csv
        
        Returns:
            pandas DataFrame
        """
        try:
            df = pd.read_csv(filepath, **kwargs)
            logger.info(f"Successfully read {len(df)} rows from {filepath}")
            return df
        except Exception as e:
            logger.error(f"Error reading CSV file {filepath}: {str(e)}")
            raise
    
    def write_csv(self, data: pd.DataFrame, filename: str, **kwargs) -> str:
        """
        Write a DataFrame to a CSV file.
        
        Args:
            data: pandas DataFrame to write
            filename: Name of the output file
            **kwargs: Additional arguments to pass to df.to_csv
        
        Returns:
            Path to the written file
        """
        try:
            output_path = self.output_dir / filename
            data.to_csv(output_path, index=False, **kwargs)
            logger.info(f"Successfully wrote {len(data)} rows to {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error(f"Error writing CSV file {filename}: {str(e)}")
            raise
    
    def validate_csv(self, df: pd.DataFrame, required_columns: List[str]) -> bool:
        """
        Validate that a DataFrame contains required columns.
        
        Args:
            df: DataFrame to validate
            required_columns: List of required column names
        
        Returns:
            True if valid, raises ValueError otherwise
        """
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        return True
    
    def merge_csv_files(self, filepaths: List[str]) -> pd.DataFrame:
        """
        Merge multiple CSV files into a single DataFrame.
        
        Args:
            filepaths: List of CSV file paths to merge
        
        Returns:
            Merged pandas DataFrame
        """
        dfs = []
        for filepath in filepaths:
            df = self.read_csv(filepath)
            dfs.append(df)
        
        merged_df = pd.concat(dfs, ignore_index=True)
        logger.info(f"Merged {len(filepaths)} files into {len(merged_df)} rows")
        return merged_df
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the DataFrame by removing duplicates and handling missing values.
        
        Args:
            df: DataFrame to clean
        
        Returns:
            Cleaned DataFrame
        """
        # Remove duplicates
        original_len = len(df)
        df = df.drop_duplicates()
        logger.info(f"Removed {original_len - len(df)} duplicate rows")
        
        # Remove rows with all NaN values
        df = df.dropna(how='all')
        
        # Fill missing values in text columns with empty string
        text_columns = df.select_dtypes(include=['object']).columns
        df[text_columns] = df[text_columns].fillna('')
        
        return df
    
    def prepare_tickets_csv(self, tickets: List[Dict[str, Any]], filename: str = "tickets.csv") -> str:
        """
        Prepare and save tickets data as CSV.
        
        Args:
            tickets: List of ticket dictionaries
            filename: Output filename
        
        Returns:
            Path to the saved file
        """
        df = pd.DataFrame(tickets)
        
        # Ensure standard ticket columns
        standard_columns = [
            'ticket_id', 'title', 'description', 'category', 
            'priority', 'status', 'source', 'created_date'
        ]
        
        # Add missing columns
        for col in standard_columns:
            if col not in df.columns:
                df[col] = ''
        
        # Reorder columns
        available_cols = [col for col in standard_columns if col in df.columns]
        other_cols = [col for col in df.columns if col not in standard_columns]
        df = df[available_cols + other_cols]
        
        return self.write_csv(df, filename)
    
    def get_csv_info(self, filepath: str) -> Dict[str, Any]:
        """
        Get information about a CSV file.
        
        Args:
            filepath: Path to CSV file
        
        Returns:
            Dictionary with file information
        """
        df = self.read_csv(filepath)
        
        return {
            'filename': os.path.basename(filepath),
            'rows': len(df),
            'columns': len(df.columns),
            'column_names': df.columns.tolist(),
            'size_mb': os.path.getsize(filepath) / (1024 * 1024),
            'missing_values': df.isnull().sum().to_dict(),
            'dtypes': df.dtypes.to_dict()
        }

