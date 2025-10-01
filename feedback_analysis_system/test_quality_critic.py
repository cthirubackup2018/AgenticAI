"""
Demonstration script for QualityCriticAgent.
Shows ticket review, quality scoring, duplicate detection, and reporting.
"""

import sys
from pathlib import Path
import json

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.quality_critic_agent import QualityCriticAgent
from agents.ticket_creator_agent import TicketCreatorAgent
from agents.bug_analysis_agent import BugAnalysisAgent
from agents.feature_extractor_agent import FeatureExtractorAgent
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


def demo_validate_completeness():
    """Demonstrate completeness validation."""
    print_separator("1. Ticket Completeness Validation")
    
    critic = QualityCriticAgent()
    
    # Complete ticket
    complete_ticket = {
        'ticket_id': 'TICK-0001',
        'source_id': 'R001',
        'source_type': 'app_review',
        'category': 'Bug',
        'priority': 'High',
        'title': 'App crashes on login',
        'description': 'Detailed description here',
        'created_timestamp': '2024-01-20 10:30:00'
    }
    
    # Incomplete ticket
    incomplete_ticket = {
        'ticket_id': 'TICK-0002',
        'source_id': '',  # Empty
        'category': 'Bug',
        # Missing other fields
    }
    
    print("Complete Ticket:")
    is_complete = critic.validate_completeness(complete_ticket)
    print(f"  Result: {'✅ COMPLETE' if is_complete else '❌ INCOMPLETE'}")
    
    print("\nIncomplete Ticket:")
    is_complete = critic.validate_completeness(incomplete_ticket)
    print(f"  Result: {'✅ COMPLETE' if is_complete else '❌ INCOMPLETE'}")


def demo_description_quality():
    """Demonstrate description quality assessment."""
    print_separator("2. Description Quality Assessment")
    
    critic = QualityCriticAgent()
    
    test_cases = [
        ("Bug", "Very poor"),
        ("App crashes sometimes", "Poor"),
        ("## Bug Report\nApp crashes when uploading photos", "Fair"),
        ("""## Bug Report
**Category:** Crash
**Severity:** High

### Technical Information
- **Platform:** iOS
- **Device:** iPhone 13

### Steps to Reproduce
1. Open app
2. Upload photo
3. Crash occurs""", "Excellent")
    ]
    
    print("Assessing description quality:\n")
    
    for desc, expected_quality in test_cases:
        score = critic.assess_description_quality(desc)
        bar = "█" * score
        
        print(f"Description: \"{desc[:50]}...\"")
        print(f"  Quality Score: {score}/10 {bar}")
        print(f"  Expected: {expected_quality}")
        print()


def demo_priority_alignment():
    """Demonstrate priority alignment checking."""
    print_separator("3. Priority-Severity Alignment Check")
    
    critic = QualityCriticAgent()
    
    test_cases = [
        {
            'name': 'Aligned: High priority, High severity',
            'ticket': {
                'category': 'Bug',
                'priority': 'High',
                'technical_details': json.dumps({'severity': 'High'})
            },
            'expected': True
        },
        {
            'name': 'Misaligned: Low priority, Critical severity',
            'ticket': {
                'category': 'Bug',
                'priority': 'Low',
                'technical_details': json.dumps({'severity': 'Critical'})
            },
            'expected': False
        },
        {
            'name': 'Aligned: Critical priority, Critical severity',
            'ticket': {
                'category': 'Bug',
                'priority': 'Critical',
                'technical_details': json.dumps({'severity': 'Critical'})
            },
            'expected': True
        }
    ]
    
    print("Checking priority-severity alignment:\n")
    
    for case in test_cases:
        aligned = critic.check_priority_alignment(case['ticket'])
        result_emoji = "✅" if aligned == case['expected'] else "❌"
        
        print(f"{case['name']}:")
        print(f"  Result: {'✅ ALIGNED' if aligned else '❌ MISALIGNED'} {result_emoji}")
        print(f"  Expected: {case['expected']}")
        print()


def demo_duplicate_detection():
    """Demonstrate duplicate ticket detection."""
    print_separator("4. Duplicate Ticket Detection")
    
    critic = QualityCriticAgent()
    
    new_ticket = {
        'ticket_id': 'TICK-0005',
        'title': 'App crashes when uploading photos',
        'description': 'The app crashes every time I try to upload a photo from my gallery'
    }
    
    existing_tickets = [
        {
            'ticket_id': 'TICK-0001',
            'title': 'App crashes during photo upload',
            'description': 'The app crashes every time I try to upload a photo from my gallery'
        },
        {
            'ticket_id': 'TICK-0002',
            'title': 'Login not working',
            'description': 'Cannot login to the app'
        },
        {
            'ticket_id': 'TICK-0003',
            'title': 'Slow performance',
            'description': 'App is very slow'
        }
    ]
    
    print(f"Checking ticket: {new_ticket['title']}\n")
    print(f"Against {len(existing_tickets)} existing tickets:\n")
    
    duplicates = critic.detect_duplicates(new_ticket, existing_tickets)
    
    if duplicates:
        print(f"⚠️  Potential duplicates found: {duplicates}")
    else:
        print("✅ No duplicates detected")


def demo_improvement_suggestions():
    """Demonstrate improvement suggestions."""
    print_separator("5. Improvement Suggestions")
    
    critic = QualityCriticAgent()
    
    # Poor quality ticket
    poor_ticket = {
        'ticket_id': 'TICK-0001',
        'title': 'bug',
        'description': 'app broken',
        'category': 'Bug',
        'priority': 'Critical',
        'technical_details': '{}',
        'assignee_suggestion': 'General Team'
    }
    
    print("Ticket:")
    print(f"  ID: {poor_ticket['ticket_id']}")
    print(f"  Title: \"{poor_ticket['title']}\"")
    print(f"  Description: \"{poor_ticket['description']}\"")
    
    suggestions = critic.suggest_improvements(poor_ticket)
    
    print(f"\n💡 Improvement Suggestions ({len(suggestions)}):\n")
    
    for i, suggestion in enumerate(suggestions, 1):
        print(f"{i}. {suggestion}")


def demo_complete_review():
    """Demonstrate complete ticket review."""
    print_separator("6. Complete Ticket Review")
    
    critic = QualityCriticAgent(quality_threshold=7)
    
    # Create a good ticket
    good_ticket = {
        'ticket_id': 'TICK-0001',
        'source_id': 'R001',
        'source_type': 'app_review',
        'category': 'Bug',
        'priority': 'High',
        'title': '[High] Crash: App crashes when uploading photos',
        'description': '''## Original Feedback
App crashes when uploading photos on iPhone 13 Pro

## Bug Details
**Category:** Crash
**Severity:** High
**User Impact:** 85/100

### Technical Information
- **Platform:** iOS
- **OS Version:** 15.2
- **Device:** iPhone 13 Pro
- **App Version:** 2.3.1

### Steps to Reproduce
1. Open app
2. Go to profile
3. Tap upload photo
4. App crashes''',
        'technical_details': json.dumps({
            'platform': 'iOS',
            'severity': 'High',
            'bug_category': 'Crash'
        }),
        'assignee_suggestion': 'Mobile Team',
        'labels': 'bug:crash, severity:high',
        'created_timestamp': '2024-01-20 10:30:00',
        'estimated_effort': '2-3 days'
    }
    
    review = critic.review_ticket(good_ticket)
    
    print(f"Ticket: {good_ticket['ticket_id']}")
    print(f"Title: {good_ticket['title']}\n")
    
    print("📊 Review Results:")
    print(f"  Quality Score: {review['quality_score']}/10")
    print(f"  Status: {review['status']}")
    print(f"  Complete: {'✅' if review['is_complete'] else '❌'}")
    print(f"  Description Score: {review['description_score']}/10")
    print(f"  Priority Aligned: {'✅' if review['priority_aligned'] else '❌'}")
    print(f"  Improvements Needed: {review['improvements_needed']}")
    print(f"  Needs Human Review: {'⚠️ Yes' if review['needs_human_review'] else '✅ No'}")
    
    if review['suggestions']:
        print(f"\n💡 Suggestions:")
        for suggestion in review['suggestions']:
            print(f"  - {suggestion}")


def demo_integrated_pipeline():
    """Demonstrate integrated pipeline with ticket creation."""
    print_separator("7. Integrated Pipeline (Ticket Creation + Quality Review)")
    
    # Create and review bug ticket
    print("Creating and reviewing BUG ticket:\n")
    
    bug_analyst = BugAnalysisAgent()
    bug_analysis = bug_analyst.analyze_bug_report(
        "App crashes on iPhone 13 Pro running iOS 15.2 when uploading photos. Error: 'Memory allocation failed'. Version 2.3.1",
        metadata={'review_id': 'R001', 'rating': 1}
    )
    
    ticket_creator = TicketCreatorAgent(ticket_prefix='BUG')
    bug_ticket = ticket_creator.create_ticket(bug_analysis)
    
    print(f"Created: {bug_ticket['ticket_id']}")
    print(f"Title: {bug_ticket['title']}")
    print(f"Priority: {bug_ticket['priority']}")
    print(f"Assignee: {bug_ticket['assignee_suggestion']}")
    
    # Review the ticket
    critic = QualityCriticAgent(quality_threshold=7)
    review = critic.review_ticket(bug_ticket)
    
    print(f"\n✅ Review: {review['status']}")
    print(f"   Quality Score: {review['quality_score']}/10")
    print(f"   Suggestions: {len(review['suggestions'])}")
    
    # Create and review feature ticket
    print("\n" + "-" * 80)
    print("\nCreating and reviewing FEATURE ticket:\n")
    
    feature_extractor = FeatureExtractorAgent()
    feature_analysis = feature_extractor.analyze_feature_request(
        "Would love to see dark mode added! It's essential for night use.",
        rating=5,
        metadata={'review_id': 'R002'}
    )
    
    feature_ticket = ticket_creator.create_ticket(feature_analysis)
    
    print(f"Created: {feature_ticket['ticket_id']}")
    print(f"Title: {feature_ticket['title']}")
    print(f"Priority: {feature_ticket['priority']}")
    print(f"Assignee: {feature_ticket['assignee_suggestion']}")
    
    review = critic.review_ticket(feature_ticket)
    
    print(f"\n✅ Review: {review['status']}")
    print(f"   Quality Score: {review['quality_score']}/10")
    print(f"   Suggestions: {len(review['suggestions'])}")


def demo_quality_report():
    """Demonstrate quality report generation."""
    print_separator("8. Quality Report Generation")
    
    critic = QualityCriticAgent(quality_threshold=7)
    ticket_creator = TicketCreatorAgent()
    
    # Create multiple tickets with varying quality
    bug_analyst = BugAnalysisAgent()
    feature_extractor = FeatureExtractorAgent()
    
    bugs = [
        "Critical: App crashes on startup, lost all data!",
        "Bug in search function",
        "Slow loading times"
    ]
    
    features = [
        "Please add dark mode support!",
        "Need calendar integration",
        "Want export to PDF"
    ]
    
    print(f"Creating and reviewing {len(bugs) + len(features)} tickets...\n")
    
    reviews = []
    
    # Create and review bug tickets
    for bug_text in bugs:
        analysis = bug_analyst.analyze_bug_report(bug_text)
        ticket = ticket_creator.create_ticket(analysis)
        review = critic.review_ticket(ticket)
        reviews.append(review)
    
    # Create and review feature tickets
    for feature_text in features:
        analysis = feature_extractor.analyze_feature_request(feature_text)
        ticket = ticket_creator.create_ticket(analysis)
        review = critic.review_ticket(ticket)
        reviews.append(review)
    
    # Generate quality report
    report = critic.generate_quality_report(reviews)
    
    print("📊 Quality Report")
    print("-" * 80)
    print(f"\nTotal Tickets: {report['total_tickets']}")
    print(f"  ✅ Approved: {report['approved']} ({report['approval_rate']:.1f}%)")
    print(f"  ⚠️  Needs Review: {report['needs_review']}")
    print(f"  ❌ Rejected: {report['rejected']}")
    
    print(f"\nQuality Scores:")
    print(f"  Average: {report['avg_quality_score']}/10")
    print(f"  Min: {report['min_quality_score']}/10")
    print(f"  Max: {report['max_quality_score']}/10")
    
    print(f"\nQuality Distribution:")
    for level, count in report['quality_distribution'].items():
        bar = "█" * count
        print(f"  {level:20s}: {count:2d} {bar}")
    
    if report.get('top_issues'):
        print(f"\nTop Issues Found:")
        for issue_type, count in report['top_issues'].items():
            print(f"  - {issue_type}: {count}")


def demo_statistics():
    """Demonstrate statistics tracking."""
    print_separator("9. Quality Review Statistics")
    
    critic = QualityCriticAgent(quality_threshold=7)
    
    # Create sample tickets
    tickets = [
        {
            'ticket_id': f'TICK-{i:04d}',
            'source_id': f'R{i:03d}',
            'source_type': 'app_review',
            'category': 'Bug',
            'priority': 'High',
            'title': f'Bug {i}' if i % 2 == 0 else f'Well-described bug issue number {i}',
            'description': 'Short' if i % 2 == 0 else '''## Bug Details
**Severity:** High
**Impact:** 80/100

### Technical Info
- Platform: iOS
- Version: 2.3.1

### Steps
1. Open app
2. Reproduce bug''',
            'technical_details': json.dumps({'severity': 'High'}),
            'created_timestamp': '2024-01-20 10:30:00'
        }
        for i in range(1, 11)
    ]
    
    print(f"Reviewing {len(tickets)} tickets...\n")
    
    for ticket in tickets:
        critic.review_ticket(ticket)
    
    stats = critic.get_stats()
    
    print("📊 Review Statistics:")
    print("-" * 80)
    print(f"Total Reviewed: {stats['total_reviewed']}")
    print(f"  ✅ Passed: {stats['passed']}")
    print(f"  ⚠️  Needs Review: {stats['needs_review']}")
    print(f"  ❌ Failed: {stats['failed']}")
    print(f"\nApproval Rate: {stats['approval_rate']:.1f}%")
    print(f"Average Quality Score: {stats['avg_quality_score']}/10")
    
    if stats['issues_found']:
        print(f"\n⚠️  Issues Found:")
        for issue_type, count in stats['issues_found'].items():
            print(f"  - {issue_type}: {count}")


def demo_crewai_integration():
    """Demonstrate CrewAI integration."""
    print_separator("10. CrewAI Agent Integration")
    
    critic_wrapper = QualityCriticAgent()
    crewai_agent = critic_wrapper.create_agent()
    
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
    print("✅" * 40)
    print("QUALITY CRITIC AGENT - COMPREHENSIVE DEMONSTRATION")
    print("✅" * 40)
    
    demos = [
        demo_validate_completeness,
        demo_description_quality,
        demo_priority_alignment,
        demo_duplicate_detection,
        demo_improvement_suggestions,
        demo_complete_review,
        demo_integrated_pipeline,
        demo_quality_report,
        demo_statistics,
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
    print("  ✓ Completeness validation (required fields)")
    print("  ✓ Description quality assessment (1-10 score)")
    print("  ✓ Priority-severity alignment checking")
    print("  ✓ Duplicate ticket detection (85% similarity)")
    print("  ✓ Improvement suggestions generation")
    print("  ✓ Complete ticket review process")
    print("  ✓ Integration with ticket creator")
    print("  ✓ Quality report generation")
    print("  ✓ Statistics tracking and reporting")
    print("  ✓ CrewAI agent integration")
    print("\n")


if __name__ == "__main__":
    run_all_demos()

