"""
Complete End-to-End Pipeline Demonstration.
Shows the full feedback analysis system from CSV input to validated tickets.
"""

import sys
from pathlib import Path
import pandas as pd

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.csv_reader_agent import CSVReaderAgent
from agents.feedback_classifier_agent import FeedbackClassifierAgent
from agents.bug_analysis_agent import BugAnalysisAgent
from agents.feature_extractor_agent import FeatureExtractorAgent
from agents.ticket_creator_agent import TicketCreatorAgent
from agents.quality_critic_agent import QualityCriticAgent
from utils.logger import setup_logger

# Setup logger
logger = setup_logger(log_level="INFO")


def print_separator(title: str = "", char: str = "="):
    """Print a visual separator."""
    print("\n" + char * 80)
    if title:
        print(f"  {title}")
        print(char * 80)
    print()


def print_pipeline_step(step_num: int, step_name: str):
    """Print pipeline step header."""
    print(f"\n{'='*80}")
    print(f"  STEP {step_num}: {step_name}")
    print(f"{'='*80}\n")


def run_complete_pipeline():
    """Run the complete feedback analysis pipeline."""
    
    print("\n")
    print("🤖" * 40)
    print(" " * 20 + "COMPLETE PIPELINE DEMONSTRATION")
    print("🤖" * 40)
    
    print("\nPipeline Overview:")
    print("  1. CSV Reader     → Read and validate feedback")
    print("  2. Classifier     → Categorize feedback")
    print("  3. Bug Analyst    → Analyze bugs (technical details, severity)")
    print("  4. Feature Extract → Analyze features (demand, complexity)")
    print("  5. Ticket Creator → Generate structured tickets")
    print("  6. Quality Critic → Validate and approve tickets")
    
    # Initialize all agents
    print_pipeline_step(0, "INITIALIZATION")
    
    csv_reader = CSVReaderAgent()
    classifier = FeedbackClassifierAgent(confidence_threshold=0.5)
    bug_analyst = BugAnalysisAgent()
    feature_extractor = FeatureExtractorAgent()
    ticket_creator = TicketCreatorAgent(ticket_prefix='DEMO')
    quality_critic = QualityCriticAgent(quality_threshold=7)
    
    print("✅ All agents initialized")
    
    # Step 1: Read CSV
    print_pipeline_step(1, "CSV READING")
    
    try:
        df = csv_reader.read_app_reviews("data/mock/sample_app_reviews.csv")
        print(f"✅ Loaded {len(df)} app reviews")
        print(f"   Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"   Platforms: {df['platform'].value_counts().to_dict()}")
        
        csv_stats = csv_reader.get_stats()
        print(f"   Success rate: {csv_stats['success_rate']:.1f}%")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return
    
    # Step 2: Classify Feedback
    print_pipeline_step(2, "FEEDBACK CLASSIFICATION")
    
    classified_df = classifier.batch_classify(df, text_column='review_text')
    
    distribution = classifier.get_category_distribution(classified_df)
    print(f"✅ Classified {len(classified_df)} feedback items")
    print(f"\n   Category Distribution:")
    for category, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / len(classified_df)) * 100
        bar = "█" * int(percentage / 5)
        print(f"   {category:20s}: {count:2d} ({percentage:5.1f}%) {bar}")
    
    classifier_stats = classifier.get_stats()
    print(f"\n   Average confidence: {sum(classified_df['classification_confidence']) / len(classified_df):.2f}")
    
    # Step 3a: Analyze Bugs
    print_pipeline_step(3, "BUG ANALYSIS")
    
    bugs_df = classifier.filter_by_category(classified_df, 'Bug', min_confidence=0.6)
    print(f"✅ Found {len(bugs_df)} bug reports to analyze")
    
    bug_analyses = []
    for _, row in bugs_df.iterrows():
        metadata = {
            'review_id': row['review_id'],
            'rating': row['rating'],
            'platform': row['platform']
        }
        analysis = bug_analyst.analyze_bug_report(row['review_text'], metadata)
        bug_analyses.append(analysis)
    
    bug_stats = bug_analyst.get_stats()
    print(f"\n   Severity Distribution:")
    for severity, count in bug_stats['by_severity'].items():
        if count > 0:
            print(f"   {severity:10s}: {count}")
    
    print(f"\n   With device info: {bug_stats['device_info_percentage']:.1f}%")
    print(f"   With repro steps: {bug_stats['reproduction_steps_percentage']:.1f}%")
    
    # Step 3b: Analyze Features
    print_pipeline_step(3, "FEATURE EXTRACTION")
    
    features_df = classifier.filter_by_category(classified_df, 'Feature Request', min_confidence=0.6)
    print(f"✅ Found {len(features_df)} feature requests to analyze")
    
    feature_analyses = []
    for _, row in features_df.iterrows():
        metadata = {
            'review_id': row['review_id'],
            'rating': row['rating']
        }
        analysis = feature_extractor.analyze_feature_request(
            row['review_text'],
            rating=row['rating'],
            metadata=metadata
        )
        feature_analyses.append(analysis)
    
    if feature_analyses:
        feature_stats = feature_extractor.get_stats()
        print(f"\n   Feature Type Distribution:")
        for ftype, count in feature_stats['by_type'].items():
            if count > 0:
                print(f"   {ftype:20s}: {count}")
        
        print(f"\n   Average demand score: {feature_stats['avg_demand_score']:.1f}/10")
    
    # Step 4: Create Tickets
    print_pipeline_step(4, "TICKET CREATION")
    
    all_tickets = []
    
    # Create bug tickets
    for analysis in bug_analyses:
        ticket = ticket_creator.create_ticket(analysis)
        all_tickets.append(ticket)
    
    # Create feature tickets
    for analysis in feature_analyses:
        ticket = ticket_creator.create_ticket(analysis)
        all_tickets.append(ticket)
    
    print(f"✅ Created {len(all_tickets)} tickets")
    
    ticket_stats = ticket_creator.get_stats()
    print(f"\n   By Category:")
    for category, count in ticket_stats['by_category'].items():
        if count > 0:
            print(f"   {category:20s}: {count}")
    
    print(f"\n   By Priority:")
    for priority, count in ticket_stats['by_priority'].items():
        if count > 0:
            print(f"   {priority:10s}: {count}")
    
    # Step 5: Quality Review
    print_pipeline_step(5, "QUALITY REVIEW")
    
    reviews = []
    for ticket in all_tickets:
        review = quality_critic.review_ticket(ticket)
        reviews.append(review)
    
    print(f"✅ Reviewed {len(reviews)} tickets")
    
    # Generate quality report
    quality_report = quality_critic.generate_quality_report(reviews)
    
    print(f"\n   📊 Quality Report:")
    print(f"   Approved: {quality_report['approved']} ({quality_report['approval_rate']:.1f}%)")
    print(f"   Needs Review: {quality_report['needs_review']}")
    print(f"   Rejected: {quality_report['rejected']}")
    print(f"   Avg Quality Score: {quality_report['avg_quality_score']}/10")
    
    print(f"\n   Quality Distribution:")
    for level, count in quality_report['quality_distribution'].items():
        if count > 0:
            bar = "█" * count
            print(f"   {level:20s}: {count:2d} {bar}")
    
    if quality_report.get('top_issues'):
        print(f"\n   Top Issues:")
        for issue_type, count in list(quality_report['top_issues'].items())[:3]:
            print(f"   - {issue_type}: {count}")
    
    # Step 6: Save Results
    print_pipeline_step(6, "SAVE RESULTS")
    
    # Separate approved and needs review
    approved_tickets = [
        ticket for ticket, review in zip(all_tickets, reviews)
        if review['status'] == 'Approved'
    ]
    
    needs_review_tickets = [
        ticket for ticket, review in zip(all_tickets, reviews)
        if review['status'] == 'Needs Review'
    ]
    
    # Save approved tickets
    if approved_tickets:
        success = ticket_creator.save_tickets_to_csv(
            approved_tickets, 
            'data/output/approved_tickets.csv'
        )
        print(f"✅ Saved {len(approved_tickets)} approved tickets to data/output/approved_tickets.csv")
    
    # Save tickets needing review
    if needs_review_tickets:
        success = ticket_creator.save_tickets_to_csv(
            needs_review_tickets,
            'data/output/tickets_needing_review.csv'
        )
        print(f"⚠️  Saved {len(needs_review_tickets)} tickets needing review to data/output/tickets_needing_review.csv")
    
    # Final Summary
    print_separator("PIPELINE SUMMARY", "=")
    
    print("📊 Processing Summary:\n")
    
    print(f"Input:")
    print(f"  - CSV files read: {csv_stats['files_processed']}")
    print(f"  - Total feedback: {csv_stats['total_records']}")
    
    print(f"\nClassification:")
    print(f"  - Bugs identified: {len(bugs_df)}")
    print(f"  - Features identified: {len(features_df)}")
    
    print(f"\nAnalysis:")
    print(f"  - Bugs analyzed: {bug_stats['total_analyzed']}")
    print(f"  - Features analyzed: {feature_stats['total_analyzed'] if feature_analyses else 0}")
    
    print(f"\nTickets:")
    print(f"  - Total created: {ticket_stats['total_created']}")
    print(f"  - Approved: {quality_report['approved']} ({quality_report['approval_rate']:.1f}%)")
    print(f"  - Needs review: {quality_report['needs_review']}")
    print(f"  - Rejected: {quality_report['rejected']}")
    
    print(f"\nQuality:")
    print(f"  - Avg quality score: {quality_report['avg_quality_score']}/10")
    print(f"  - High quality (7+): {quality_report['quality_distribution']['Good (7-8)'] + quality_report['quality_distribution']['Excellent (9-10)']}")
    
    print("\n✅ Pipeline execution complete!")
    print("\nOutput Files:")
    print("  - data/output/approved_tickets.csv")
    print("  - data/output/tickets_needing_review.csv")
    
    print("\n")


def show_sample_tickets():
    """Show sample approved tickets."""
    print_separator("SAMPLE APPROVED TICKETS", "-")
    
    try:
        df = pd.read_csv('data/output/approved_tickets.csv')
        
        print(f"Showing {min(3, len(df))} sample approved tickets:\n")
        
        for idx in range(min(3, len(df))):
            ticket = df.iloc[idx]
            print(f"{'='*80}")
            print(f"Ticket ID: {ticket['ticket_id']}")
            print(f"Category: {ticket['category']}")
            print(f"Priority: {ticket['priority']}")
            print(f"Title: {ticket['title']}")
            print(f"Assignee: {ticket['assignee_suggestion']}")
            print(f"Effort: {ticket['estimated_effort']}")
            print(f"Labels: {ticket['labels']}")
            print()
    
    except FileNotFoundError:
        print("No approved tickets file found. Run the pipeline first.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    print("\n" + "🚀" * 40)
    print(" " * 15 + "FEEDBACK ANALYSIS SYSTEM - COMPLETE PIPELINE")
    print("🚀" * 40 + "\n")
    
    # Run complete pipeline
    run_complete_pipeline()
    
    # Show sample tickets
    show_sample_tickets()
    
    print("\n" + "🎉" * 40)
    print(" " * 20 + "PIPELINE DEMONSTRATION COMPLETE!")
    print("🎉" * 40 + "\n")

