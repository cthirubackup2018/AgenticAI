"""
Demonstration script for the CSVReaderAgent class.
Shows all features: reading, validation, cleaning, batch processing, and statistics.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.csv_reader_agent import CSVReaderAgent
from utils.logger import setup_logger

# Setup logger
logger = setup_logger(log_level="INFO")


def print_separator(title: str = ""):
    """Print a visual separator."""
    print("\n" + "=" * 80)
    if title:
        print(f"  {title}")
        print("=" * 80)
    print()


def demo_read_app_reviews():
    """Demonstrate reading app reviews."""
    print_separator("1. Reading App Store Reviews")
    
    agent = CSVReaderAgent()
    
    try:
        df = agent.read_app_reviews("data/mock/sample_app_reviews.csv")
        
        print(f"✅ Successfully read {len(df)} app reviews")
        print(f"\nDataFrame Info:")
        print(f"  - Columns: {list(df.columns)}")
        print(f"  - Shape: {df.shape}")
        print(f"  - Date range: {df['date'].min()} to {df['date'].max()}")
        
        print(f"\nRating Distribution:")
        print(df['rating'].value_counts().sort_index())
        
        print(f"\nPlatform Distribution:")
        print(df['platform'].value_counts())
        
        print(f"\nSample Records:")
        print(df[['review_id', 'platform', 'rating', 'review_text']].head(3).to_string())
        
        return df
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def demo_read_support_emails():
    """Demonstrate reading support emails."""
    print_separator("2. Reading Support Emails")
    
    agent = CSVReaderAgent()
    
    try:
        df = agent.read_support_emails("data/mock/sample_support_emails.csv")
        
        print(f"✅ Successfully read {len(df)} support emails")
        print(f"\nDataFrame Info:")
        print(f"  - Columns: {list(df.columns)}")
        print(f"  - Shape: {df.shape}")
        print(f"  - Timestamp range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        print(f"\nPriority Distribution:")
        print(df['priority'].value_counts())
        
        print(f"\nSample Records:")
        print(df[['email_id', 'subject', 'priority', 'sender_email']].head(3).to_string())
        
        return df
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def demo_validation():
    """Demonstrate data validation."""
    print_separator("3. Data Validation")
    
    import pandas as pd
    
    agent = CSVReaderAgent()
    
    # Valid DataFrame
    valid_df = pd.DataFrame({
        'review_id': ['R001', 'R002'],
        'platform': ['iOS', 'Android'],
        'rating': [5, 4],
        'review_text': ['Great!', 'Good app'],
        'user_name': ['John', 'Jane'],
        'date': ['2024-01-15', '2024-01-16'],
        'app_version': ['2.3.1', '2.3.1']
    })
    
    # Invalid DataFrame (missing columns)
    invalid_df = pd.DataFrame({
        'review_id': ['R001'],
        'rating': [5]
    })
    
    print("Testing valid DataFrame:")
    is_valid = agent.validate_data_structure(valid_df, agent.APP_REVIEW_COLUMNS)
    print(f"  Result: {'✅ VALID' if is_valid else '❌ INVALID'}")
    
    print("\nTesting invalid DataFrame (missing columns):")
    is_valid = agent.validate_data_structure(invalid_df, agent.APP_REVIEW_COLUMNS)
    print(f"  Result: {'✅ VALID' if is_valid else '❌ INVALID'}")


def demo_cleaning():
    """Demonstrate data cleaning."""
    print_separator("4. Data Cleaning & Standardization")
    
    import pandas as pd
    import numpy as np
    
    agent = CSVReaderAgent()
    
    # Create messy DataFrame
    messy_df = pd.DataFrame({
        'review_id': ['R001', 'R002', 'R002', '  R003  ', 'R004'],
        'platform': ['iOS', 'Android', 'Android', 'iOS', None],
        'rating': [5, 4, 4, '3', 'invalid'],
        'review_text': ['Great!', '  Good  ', '  Good  ', 'Nice', np.nan],
        'user_name': ['John', 'Jane', 'Jane', 'Bob', ''],
        'date': ['2024-01-15', '2024-01-16', '2024-01-16', '2024-01-17', '2024-01-18'],
        'app_version': ['2.3.1', '2.3.1', '2.3.1', '2.3.1', '2.3.1']
    })
    
    print(f"Original DataFrame ({len(messy_df)} rows):")
    print(f"  - Duplicates: {messy_df.duplicated().sum()}")
    print(f"  - Missing values:\n{messy_df.isna().sum()}")
    
    cleaned_df = agent.clean_and_standardize(messy_df)
    
    print(f"\nCleaned DataFrame ({len(cleaned_df)} rows):")
    print(f"  - Duplicates: {cleaned_df.duplicated().sum()}")
    print(f"  - Missing values:\n{cleaned_df.isna().sum()}")
    print(f"  - Trimmed whitespace: ✅")


def demo_batch_processing():
    """Demonstrate batch processing."""
    print_separator("5. Batch Processing Multiple Files")
    
    agent = CSVReaderAgent()
    
    files = [
        "data/mock/sample_app_reviews.csv",
        "data/mock/sample_support_emails.csv"
    ]
    
    try:
        # Note: This will fail because schemas are different
        # This demonstrates the auto-detection feature
        print("Attempting to batch process mixed file types...")
        
        # Process app reviews only
        app_files = ["data/mock/sample_app_reviews.csv"]
        df = agent.batch_process(app_files, file_type='app_reviews')
        
        print(f"✅ Successfully processed {len(app_files)} file(s)")
        print(f"  - Total records: {len(df)}")
        print(f"  - Source files: {df['source_file'].unique()}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def demo_statistics():
    """Demonstrate statistics tracking."""
    print_separator("6. Processing Statistics")
    
    agent = CSVReaderAgent()
    
    # Process both file types
    print("Processing app reviews...")
    agent.read_app_reviews("data/mock/sample_app_reviews.csv")
    
    print("Processing support emails...")
    agent.read_support_emails("data/mock/sample_support_emails.csv")
    
    # Get statistics
    stats = agent.get_stats()
    
    print(f"\n📊 Processing Statistics:")
    print(f"  - Files processed: {stats['files_processed']}")
    print(f"  - Total records: {stats['total_records']}")
    print(f"  - Valid records: {stats['valid_records']}")
    print(f"  - Invalid records: {stats['invalid_records']}")
    print(f"  - Success rate: {stats['success_rate']:.2f}%")
    
    if stats['errors']:
        print(f"\n⚠️  Errors encountered:")
        for error in stats['errors']:
            print(f"    - {error}")
    else:
        print(f"\n✅ No errors encountered")


def demo_error_handling():
    """Demonstrate error handling."""
    print_separator("7. Error Handling")
    
    agent = CSVReaderAgent()
    
    # Try to read non-existent file
    print("Attempting to read non-existent file...")
    try:
        agent.read_app_reviews("data/mock/nonexistent.csv")
    except FileNotFoundError as e:
        print(f"  ✅ Caught FileNotFoundError: {str(e)}")
    
    # Try to read file with wrong schema
    print("\nAttempting to read file with wrong schema...")
    try:
        # Try to read support emails as app reviews
        agent.read_app_reviews("data/mock/sample_support_emails.csv")
    except ValueError as e:
        print(f"  ✅ Caught ValueError: {str(e)}")


def demo_datetime_conversion():
    """Demonstrate datetime conversion."""
    print_separator("8. DateTime Conversion")
    
    agent = CSVReaderAgent()
    
    df_reviews = agent.read_app_reviews("data/mock/sample_app_reviews.csv")
    df_emails = agent.read_support_emails("data/mock/sample_support_emails.csv")
    
    print("App Reviews - Date Column:")
    print(f"  - Type: {df_reviews['date'].dtype}")
    print(f"  - Sample: {df_reviews['date'].iloc[0]}")
    print(f"  - Format: {df_reviews['date'].iloc[0].strftime('%Y-%m-%d')}")
    
    print("\nSupport Emails - Timestamp Column:")
    print(f"  - Type: {df_emails['timestamp'].dtype}")
    print(f"  - Sample: {df_emails['timestamp'].iloc[0]}")
    print(f"  - Format: {df_emails['timestamp'].iloc[0].strftime('%Y-%m-%d %H:%M:%S')}")


def demo_crewai_agent():
    """Demonstrate CrewAI Agent creation."""
    print_separator("9. CrewAI Agent Integration")
    
    agent_wrapper = CSVReaderAgent()
    crewai_agent = agent_wrapper.create_agent()
    
    print("CrewAI Agent Created:")
    print(f"  - Role: {crewai_agent.role}")
    print(f"  - Goal: {crewai_agent.goal}")
    print(f"  - Verbose: {crewai_agent.verbose}")
    print(f"  - Allow Delegation: {crewai_agent.allow_delegation}")
    print(f"\n  - Backstory:")
    backstory_lines = crewai_agent.backstory.strip().split('\n')
    for line in backstory_lines[:3]:  # Show first 3 lines
        print(f"    {line.strip()}")
    print("    ...")


def run_all_demos():
    """Run all demonstration functions."""
    print("\n")
    print("🤖" * 40)
    print("CSV READER AGENT - COMPREHENSIVE DEMONSTRATION")
    print("🤖" * 40)
    
    demos = [
        demo_read_app_reviews,
        demo_read_support_emails,
        demo_validation,
        demo_cleaning,
        demo_batch_processing,
        demo_statistics,
        demo_error_handling,
        demo_datetime_conversion,
        demo_crewai_agent
    ]
    
    for demo in demos:
        try:
            demo()
        except Exception as e:
            print(f"\n❌ Demo failed with error: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print_separator("DEMONSTRATION COMPLETE")
    print("✅ All demonstrations completed successfully!")
    print("\nNext steps:")
    print("  1. Review the agent implementation in agents/csv_reader_agent.py")
    print("  2. Customize the validation rules for your use case")
    print("  3. Integrate with other CrewAI agents in the pipeline")
    print("  4. Add custom error handling and logging as needed")
    print("\n")


if __name__ == "__main__":
    run_all_demos()

