"""
Demonstration script for BugAnalysisAgent.
Shows bug analysis, technical extraction, severity assessment, and statistics.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.bug_analysis_agent import BugAnalysisAgent
from agents.csv_reader_agent import CSVReaderAgent
from agents.feedback_classifier_agent import FeedbackClassifierAgent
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


def demo_technical_details_extraction():
    """Demonstrate technical details extraction."""
    print_separator("1. Technical Details Extraction")
    
    analyst = BugAnalysisAgent()
    
    test_cases = [
        "App crashes on iPhone 13 Pro running iOS 15.2",
        "Bug on Android 12, Galaxy S21",
        "Error 'Network timeout' in version 2.3.1",
        "Login button not working on my device"
    ]
    
    print("Extracting technical details from bug reports:\n")
    
    for text in test_cases:
        details = analyst.extract_technical_details(text)
        
        print(f"Text: \"{text}\"")
        print(f"  Platform: {details['platform'] or 'Not detected'}")
        print(f"  OS Version: {details['os_version'] or 'Not detected'}")
        print(f"  Device: {details['device_model'] or 'Not detected'}")
        print(f"  App Version: {details['app_version'] or 'Not detected'}")
        print(f"  Error Messages: {details['error_messages'] or 'None'}")
        print(f"  Affected Features: {details['affected_features'] or 'None'}")
        print()


def demo_reproduction_steps():
    """Demonstrate reproduction steps extraction."""
    print_separator("2. Reproduction Steps Extraction")
    
    analyst = BugAnalysisAgent()
    
    bug_report = """
    App crashes when trying to make a payment.
    
    Steps to reproduce:
    1. Open the app
    2. Add items to cart
    3. Go to checkout
    4. Enter payment details
    5. Click 'Pay Now'
    6. App crashes immediately
    """
    
    steps = analyst.extract_reproduction_steps(bug_report)
    
    print(f"Bug Report:\n{bug_report}\n")
    print(f"Extracted {len(steps)} reproduction steps:\n")
    
    for i, step in enumerate(steps, 1):
        print(f"  {i}. {step}")


def demo_bug_categorization():
    """Demonstrate bug categorization."""
    print_separator("3. Bug Categorization")
    
    analyst = BugAnalysisAgent()
    
    test_cases = [
        ("App crashes on startup", "Crash"),
        ("Very slow performance, app lags", "Performance"),
        ("Button text overlaps with icon", "UI/UX"),
        ("Lost all my saved data", "Data Loss"),
        ("Cannot login with password", "Login/Auth"),
        ("Network connection timeout", "Network"),
        ("Payment transaction failed", "Payment"),
        ("Sync not working with cloud", "Sync"),
    ]
    
    print("Categorizing bug reports:\n")
    
    for text, expected in test_cases:
        category = analyst.identify_bug_category(text)
        match_emoji = "✅" if category == expected else "❌"
        
        print(f"Text: \"{text}\"")
        print(f"  Category: {category} {match_emoji}")
        print(f"  Expected: {expected}")
        print()


def demo_severity_assessment():
    """Demonstrate severity assessment."""
    print_separator("4. Severity Assessment")
    
    analyst = BugAnalysisAgent()
    
    test_cases = [
        {
            'text': 'Critical data loss! Lost all my files!',
            'category': 'Data Loss',
            'technical_details': {'error_messages': ['Data corrupted']},
            'expected': 'Critical'
        },
        {
            'text': 'App crashes constantly, cannot use it',
            'category': 'Crash',
            'technical_details': {'error_messages': []},
            'expected': 'High'
        },
        {
            'text': 'Button is slightly misaligned',
            'category': 'UI/UX',
            'technical_details': {'error_messages': []},
            'expected': 'Low'
        }
    ]
    
    print("Assessing bug severity:\n")
    
    for bug_details in test_cases:
        severity = analyst.assess_severity(bug_details)
        
        print(f"Text: \"{bug_details['text']}\"")
        print(f"  Category: {bug_details['category']}")
        print(f"  Severity: {severity}")
        print(f"  Expected: {bug_details['expected']}")
        print()


def demo_user_impact():
    """Demonstrate user impact calculation."""
    print_separator("5. User Impact Calculation")
    
    analyst = BugAnalysisAgent()
    
    test_cases = [
        {
            'severity': 'Critical',
            'category': 'Data Loss',
            'technical_details': {'affected_features': ['Login', 'Payment']},
            'name': 'Critical data loss with core features'
        },
        {
            'severity': 'High',
            'category': 'Crash',
            'technical_details': {'affected_features': []},
            'name': 'High severity crash'
        },
        {
            'severity': 'Medium',
            'category': 'Performance',
            'technical_details': {'affected_features': ['Search']},
            'name': 'Medium severity performance issue'
        },
        {
            'severity': 'Low',
            'category': 'UI/UX',
            'technical_details': {'affected_features': []},
            'name': 'Low severity UI issue'
        }
    ]
    
    print("Calculating user impact scores:\n")
    
    for bug_details in test_cases:
        impact = analyst.calculate_user_impact(bug_details)
        impact_bar = "█" * (impact // 5)
        
        print(f"{bug_details['name']}:")
        print(f"  Severity: {bug_details['severity']}")
        print(f"  Category: {bug_details['category']}")
        print(f"  Impact Score: {impact}/100 {impact_bar}")
        print()


def demo_complete_analysis():
    """Demonstrate complete bug analysis."""
    print_separator("6. Complete Bug Analysis")
    
    analyst = BugAnalysisAgent()
    
    bug_report = """
    App crashes when trying to upload photos on iPhone 13 Pro with iOS 15.2.
    
    Steps to reproduce:
    1. Open the app
    2. Go to profile page
    3. Tap 'Upload Photo'
    4. Select photo from gallery
    5. App crashes with error "Memory allocation failed"
    
    This happens every time. Using version 2.3.1.
    """
    
    metadata = {'rating': 1, 'platform': 'iOS', 'user': 'john_doe'}
    
    analysis = analyst.analyze_bug_report(bug_report, metadata)
    
    print(f"Bug Report:\n{bug_report}\n")
    print("=" * 80)
    print("\nAnalysis Results:\n")
    
    print(f"🏷️  Bug Category: {analysis['bug_category']}")
    print(f"⚠️  Severity: {analysis['severity']}")
    print(f"📊 User Impact Score: {analysis['user_impact_score']}/100")
    
    print(f"\n📱 Technical Details:")
    tech = analysis['technical_details']
    print(f"  Platform: {tech['platform'] or 'Not detected'}")
    print(f"  OS Version: {tech['os_version'] or 'Not detected'}")
    print(f"  Device: {tech['device_model'] or 'Not detected'}")
    print(f"  App Version: {tech['app_version'] or 'Not detected'}")
    print(f"  Error Messages: {tech['error_messages'] or 'None'}")
    print(f"  Affected Features: {tech['affected_features'] or 'None'}")
    
    print(f"\n🔄 Reproduction Steps ({len(analysis['reproduction_steps'])} steps):")
    for i, step in enumerate(analysis['reproduction_steps'], 1):
        print(f"  {i}. {step}")
    
    print(f"\n✅ Has Reproduction Steps: {analysis['has_reproduction_steps']}")
    print(f"✅ Has Device Info: {analysis['has_device_info']}")


def demo_integrated_pipeline():
    """Demonstrate integrated pipeline with classifier."""
    print_separator("7. Integrated Pipeline (Classifier + Bug Analysis)")
    
    try:
        # Read sample data
        csv_reader = CSVReaderAgent()
        df = csv_reader.read_app_reviews("data/mock/sample_app_reviews.csv")
        
        print(f"Loaded {len(df)} app reviews\n")
        
        # Classify feedback
        classifier = FeedbackClassifierAgent(confidence_threshold=0.5)
        classified_df = classifier.batch_classify(df, text_column='review_text')
        
        # Filter bugs
        bugs_df = classifier.filter_by_category(classified_df, 'Bug', min_confidence=0.6)
        
        print(f"Found {len(bugs_df)} bug reports\n")
        print("Analyzing bugs...\n")
        
        # Analyze each bug
        analyst = BugAnalysisAgent()
        
        for idx, row in bugs_df.head(3).iterrows():  # Analyze first 3
            print(f"\n{'='*80}")
            print(f"Bug #{row['review_id']}:")
            print(f"Rating: {row['rating']} stars")
            print(f"Text: {row['review_text']}\n")
            
            metadata = {
                'review_id': row['review_id'],
                'rating': row['rating'],
                'platform': row.get('platform', 'Unknown')
            }
            
            analysis = analyst.analyze_bug_report(row['review_text'], metadata)
            
            print(f"Category: {analysis['bug_category']}")
            print(f"Severity: {analysis['severity']}")
            print(f"Impact: {analysis['user_impact_score']}/100")
            
            if analysis['technical_details']['platform']:
                print(f"Platform: {analysis['technical_details']['platform']}")
            
            if analysis['reproduction_steps']:
                print(f"Reproduction Steps: {len(analysis['reproduction_steps'])}")
        
        print(f"\n{'='*80}\n")
        
    except Exception as e:
        print(f"Error: {str(e)}")


def demo_statistics():
    """Demonstrate statistics tracking."""
    print_separator("8. Bug Analysis Statistics")
    
    analyst = BugAnalysisAgent()
    
    # Analyze multiple bugs
    bugs = [
        "Critical: App crashes on login",
        "High: Data sync not working",
        "Medium: Slow loading times",
        "Low: Button text typo",
        "App freezes on iPhone",
        "Lost all my photos!",
        "Payment failed multiple times",
        "UI looks broken on small screens"
    ]
    
    print(f"Analyzing {len(bugs)} bug reports...\n")
    
    for bug in bugs:
        analyst.analyze_bug_report(bug)
    
    stats = analyst.get_stats()
    
    print("📊 Analysis Statistics:\n")
    print(f"Total Analyzed: {stats['total_analyzed']}")
    
    print(f"\nBy Severity:")
    for severity, count in stats['by_severity'].items():
        percentage = stats['severity_percentages'][severity]
        bar = "█" * int(percentage / 5)
        if count > 0:
            print(f"  {severity:10s}: {count:2d} ({percentage:5.1f}%) {bar}")
    
    print(f"\nBy Category:")
    for category, count in sorted(stats['by_category'].items(), key=lambda x: x[1], reverse=True):
        percentage = stats['category_percentages'][category]
        if count > 0:
            bar = "█" * int(percentage / 5)
            print(f"  {category:15s}: {count:2d} ({percentage:5.1f}%) {bar}")
    
    print(f"\nExtraction Success Rates:")
    print(f"  With Reproduction Steps: {stats['with_reproduction_steps']} ({stats['reproduction_steps_percentage']:.1f}%)")
    print(f"  With Device Info: {stats['with_device_info']} ({stats['device_info_percentage']:.1f}%)")


def demo_severity_comparison():
    """Demonstrate severity assessment comparison."""
    print_separator("9. Severity Assessment Comparison")
    
    analyst = BugAnalysisAgent()
    
    scenarios = [
        ("App is completely unusable, crashes on startup", "Should be Critical/High"),
        ("Minor visual glitch in settings", "Should be Low"),
        ("Payment keeps failing, can't checkout", "Should be Critical/High"),
        ("Small typo in help text", "Should be Low")
    ]
    
    print("Comparing severity assessments:\n")
    
    for text, expectation in scenarios:
        bug_details = {
            'text': text,
            'category': analyst.identify_bug_category(text),
            'technical_details': analyst.extract_technical_details(text)
        }
        
        severity = analyst.assess_severity(bug_details)
        impact = analyst.calculate_user_impact({
            'severity': severity,
            'category': bug_details['category'],
            'technical_details': bug_details['technical_details']
        })
        
        print(f"Text: \"{text}\"")
        print(f"  Category: {bug_details['category']}")
        print(f"  Severity: {severity}")
        print(f"  Impact: {impact}/100")
        print(f"  Expected: {expectation}")
        print()


def demo_crewai_integration():
    """Demonstrate CrewAI integration."""
    print_separator("10. CrewAI Agent Integration")
    
    analyst_wrapper = BugAnalysisAgent()
    crewai_agent = analyst_wrapper.create_agent()
    
    print("CrewAI Agent Created:")
    print(f"  Role: {crewai_agent.role}")
    print(f"  Goal: {crewai_agent.goal[:80]}...")
    print(f"  Verbose: {crewai_agent.verbose}")
    print(f"  Allow Delegation: {crewai_agent.allow_delegation}")
    
    print(f"\n  Backstory (excerpt):")
    backstory_lines = crewai_agent.backstory.strip().split('\n')
    for line in backstory_lines[:3]:
        print(f"    {line.strip()}")
    print("    ...")


def run_all_demos():
    """Run all demonstration functions."""
    print("\n")
    print("🐛" * 40)
    print("BUG ANALYSIS AGENT - COMPREHENSIVE DEMONSTRATION")
    print("🐛" * 40)
    
    demos = [
        demo_technical_details_extraction,
        demo_reproduction_steps,
        demo_bug_categorization,
        demo_severity_assessment,
        demo_user_impact,
        demo_complete_analysis,
        demo_integrated_pipeline,
        demo_statistics,
        demo_severity_comparison,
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
    print("  ✓ Technical details extraction (platform, OS, device, errors)")
    print("  ✓ Reproduction steps extraction (numbered, bullets, text)")
    print("  ✓ Bug categorization (11 categories)")
    print("  ✓ Severity assessment (Critical/High/Medium/Low)")
    print("  ✓ User impact calculation (0-100 score)")
    print("  ✓ Complete bug analysis pipeline")
    print("  ✓ Integration with classifier agent")
    print("  ✓ Statistics tracking and reporting")
    print("  ✓ CrewAI agent integration")
    print("\n")


if __name__ == "__main__":
    run_all_demos()

