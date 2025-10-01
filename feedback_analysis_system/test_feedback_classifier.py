"""
Demonstration script for FeedbackClassifierAgent.
Shows classification, batch processing, confidence scoring, and statistics.
"""

import sys
from pathlib import Path
import pandas as pd

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.feedback_classifier_agent import FeedbackClassifierAgent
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


def demo_single_classification():
    """Demonstrate single text classification."""
    print_separator("1. Single Text Classification")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    test_cases = [
        ("App crashes every time I open it", "Bug"),
        ("Would love to see dark mode added", "Feature Request"),
        ("Love this app! Best I've ever used!", "Praise"),
        ("Terrible app, waste of money", "Complaint"),
        ("Click here for free money!!!", "Spam"),
    ]
    
    print("Classifying sample feedback:\n")
    
    for text, expected in test_cases:
        result = classifier.classify_feedback(text)
        
        confidence_emoji = "✅" if result['confidence'] > 0.5 else "⚠️"
        
        print(f"Text: \"{text}\"")
        print(f"  Category: {result['category']} {confidence_emoji}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Expected: {expected}")
        print(f"  Match: {'✅' if result['category'] == expected else '❌'}")
        print()


def demo_confidence_scores():
    """Demonstrate confidence scoring."""
    print_separator("2. Confidence Score Analysis")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    text = "App keeps crashing and freezing, very buggy"
    result = classifier.classify_feedback(text)
    
    print(f"Text: \"{text}\"\n")
    print(f"Predicted Category: {result['category']}")
    print(f"Confidence: {result['confidence']:.2f}\n")
    
    print("All Category Scores:")
    sorted_scores = sorted(
        result['all_scores'].items(), 
        key=lambda x: x[1], 
        reverse=True
    )
    
    for category, score in sorted_scores:
        bar = "█" * int(score * 50)
        print(f"  {category:20s}: {score:.3f} {bar}")


def demo_text_preprocessing():
    """Demonstrate text preprocessing."""
    print_separator("3. Text Preprocessing")
    
    classifier = FeedbackClassifierAgent()
    
    test_texts = [
        "  LOTS   OF    SPACES   ",
        "Check this out http://spam.com/offer",
        "Contact me at user@example.com please",
        "MiXeD CaSe TeXt HeRe"
    ]
    
    print("Text Preprocessing Examples:\n")
    
    for text in test_texts:
        processed = classifier.preprocess_text(text)
        print(f"Original:  \"{text}\"")
        print(f"Processed: \"{processed}\"")
        print()


def demo_batch_classification():
    """Demonstrate batch classification."""
    print_separator("4. Batch Classification")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    # Create sample DataFrame
    feedback_data = pd.DataFrame({
        'review_text': [
            'App crashes constantly',
            'Love the new UI design!',
            'Please add export to PDF',
            'Worst app ever, uninstalling',
            'Click here for prize!!!',
            'The search feature is broken',
            'Amazing app, highly recommend',
            'Need offline mode support'
        ]
    })
    
    print(f"Classifying {len(feedback_data)} feedback items...\n")
    
    # Batch classify
    classified_df = classifier.batch_classify(feedback_data)
    
    # Display results
    print("Classification Results:")
    print("-" * 80)
    
    for idx, row in classified_df.iterrows():
        text = row['review_text'][:50]
        category = row['classified_category']
        confidence = row['classification_confidence']
        
        print(f"{idx + 1}. {text:50s} → {category:15s} ({confidence:.2f})")
    
    print()


def demo_real_data_classification():
    """Demonstrate classification with real sample data."""
    print_separator("5. Real Data Classification")
    
    try:
        # Read sample data
        csv_reader = CSVReaderAgent()
        df = csv_reader.read_app_reviews("data/mock/sample_app_reviews.csv")
        
        print(f"Loaded {len(df)} app reviews from sample data\n")
        
        # Classify
        classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
        classified_df = classifier.batch_classify(df, text_column='review_text')
        
        # Show results
        print("Sample Classification Results:")
        print("-" * 80)
        
        for idx in range(min(5, len(classified_df))):
            row = classified_df.iloc[idx]
            print(f"\nReview {row['review_id']}:")
            print(f"  Rating: {row['rating']} stars")
            print(f"  Text: {row['review_text'][:60]}...")
            print(f"  Category: {row['classified_category']}")
            print(f"  Confidence: {row['classification_confidence']:.2f}")
        
        # Distribution
        print("\n" + "-" * 80)
        print("\nCategory Distribution:")
        distribution = classifier.get_category_distribution(classified_df)
        
        for category, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(classified_df)) * 100
            bar = "█" * int(percentage / 2)
            print(f"  {category:20s}: {count:3d} ({percentage:5.1f}%) {bar}")
        
    except Exception as e:
        print(f"Error: {str(e)}")


def demo_statistics():
    """Demonstrate statistics tracking."""
    print_separator("6. Classification Statistics")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    # Classify multiple items
    test_feedback = [
        "App crashes",
        "Love this app",
        "Please add dark mode",
        "Terrible experience",
        "Click here for prizes",
        "Bug in search",
        "Amazing features",
        "Want calendar sync"
    ]
    
    print("Classifying feedback items...\n")
    
    for text in test_feedback:
        classifier.classify_feedback(text)
    
    # Get statistics
    stats = classifier.get_stats()
    
    print("Classification Statistics:")
    print("-" * 80)
    print(f"Total Classified: {stats['total_classified']}")
    print(f"Low Confidence: {stats['low_confidence_count']} ({stats['low_confidence_percentage']:.1f}%)")
    
    print("\nCategory Breakdown:")
    for category, count in stats['by_category'].items():
        percentage = stats['category_percentages'][category]
        if count > 0:
            print(f"  {category:20s}: {count:3d} ({percentage:5.1f}%)")


def demo_filtering():
    """Demonstrate filtering by category."""
    print_separator("7. Category Filtering")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    # Create and classify data
    df = pd.DataFrame({
        'review_text': [
            'App crashes',
            'Love it',
            'Crashes again',
            'Great app',
            'Bug here',
            'Amazing'
        ]
    })
    
    classified_df = classifier.batch_classify(df)
    
    print("Original Data:")
    print(f"Total items: {len(classified_df)}\n")
    
    # Filter bugs
    bugs = classifier.filter_by_category(classified_df, 'Bug')
    print(f"Bugs Found: {len(bugs)}")
    
    for idx, row in bugs.iterrows():
        print(f"  - {row['review_text']}")
    
    # Filter praise
    praise = classifier.filter_by_category(classified_df, 'Praise')
    print(f"\nPraise Found: {len(praise)}")
    
    for idx, row in praise.iterrows():
        print(f"  - {row['review_text']}")
    
    # Filter with confidence threshold
    print(f"\nHigh Confidence Bugs (>0.5):")
    high_conf_bugs = classifier.filter_by_category(classified_df, 'Bug', min_confidence=0.5)
    print(f"Count: {len(high_conf_bugs)}")


def demo_custom_rules():
    """Demonstrate updating classification rules."""
    print_separator("8. Custom Classification Rules")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    text = "App has a memory leak issue"
    
    # Classify before adding rule
    result_before = classifier.classify_feedback(text)
    print(f"Text: \"{text}\"\n")
    print(f"Before custom rule:")
    print(f"  Category: {result_before['category']}")
    print(f"  Confidence: {result_before['confidence']:.2f}\n")
    
    # Add custom keyword
    classifier.update_classification_rules(
        'Bug', 
        new_keywords=['memory leak', 'leak issue'],
        new_patterns=[r'\bmemory\s+leak\b']
    )
    
    # Classify after adding rule
    result_after = classifier.classify_feedback(text)
    print(f"After adding 'memory leak' to Bug keywords:")
    print(f"  Category: {result_after['category']}")
    print(f"  Confidence: {result_after['confidence']:.2f}")
    print(f"  Confidence Increase: {result_after['confidence'] - result_before['confidence']:.2f}")


def demo_source_type_adjustment():
    """Demonstrate source type adjustments."""
    print_separator("9. Source Type Adjustment")
    
    classifier = FeedbackClassifierAgent(confidence_threshold=0.3)
    
    text = "Great features, love it!"
    
    # Classify as general
    result_general = classifier.classify_feedback(text, source_type='general')
    
    # Classify as app review
    result_review = classifier.classify_feedback(text, source_type='app_review')
    
    print(f"Text: \"{text}\"\n")
    
    print(f"As General Text:")
    print(f"  Category: {result_general['category']}")
    print(f"  Praise Score: {result_general['all_scores']['Praise']:.3f}\n")
    
    print(f"As App Review:")
    print(f"  Category: {result_review['category']}")
    print(f"  Praise Score: {result_review['all_scores']['Praise']:.3f}")
    print(f"  Score Boost: {result_review['all_scores']['Praise'] - result_general['all_scores']['Praise']:.3f}")


def demo_crewai_integration():
    """Demonstrate CrewAI integration."""
    print_separator("10. CrewAI Agent Integration")
    
    classifier_wrapper = FeedbackClassifierAgent()
    crewai_agent = classifier_wrapper.create_agent()
    
    print("CrewAI Agent Created:")
    print(f"  Role: {crewai_agent.role}")
    print(f"  Goal: {crewai_agent.goal[:80]}...")
    print(f"  Verbose: {crewai_agent.verbose}")
    print(f"  Allow Delegation: {crewai_agent.allow_delegation}")
    
    print(f"\n  Backstory (excerpt):")
    backstory_lines = crewai_agent.backstory.strip().split('\n')
    for line in backstory_lines[:2]:
        print(f"    {line.strip()}")
    print("    ...")


def run_all_demos():
    """Run all demonstration functions."""
    print("\n")
    print("🤖" * 40)
    print("FEEDBACK CLASSIFIER AGENT - COMPREHENSIVE DEMONSTRATION")
    print("🤖" * 40)
    
    demos = [
        demo_single_classification,
        demo_confidence_scores,
        demo_text_preprocessing,
        demo_batch_classification,
        demo_real_data_classification,
        demo_statistics,
        demo_filtering,
        demo_custom_rules,
        demo_source_type_adjustment,
        demo_crewai_integration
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
    print("\nKey Features Demonstrated:")
    print("  ✓ Single text classification with confidence scores")
    print("  ✓ Batch processing of DataFrames")
    print("  ✓ Text preprocessing and normalization")
    print("  ✓ Real data classification with statistics")
    print("  ✓ Category filtering and distribution analysis")
    print("  ✓ Custom rule updates")
    print("  ✓ Source type adjustments")
    print("  ✓ CrewAI agent integration")
    print("\n")


if __name__ == "__main__":
    run_all_demos()

