"""
Unit tests for QualityCriticAgent.
"""

import pytest
import json
from agents.quality_critic_agent import QualityCriticAgent


class TestQualityCriticAgent:
    """Test suite for QualityCriticAgent class."""
    
    @pytest.fixture
    def agent(self):
        """Create a quality critic agent instance."""
        return QualityCriticAgent(quality_threshold=7)
    
    @pytest.fixture
    def good_bug_ticket(self):
        """Create a good quality bug ticket."""
        return {
            'ticket_id': 'TICK-0001',
            'source_id': 'R001',
            'source_type': 'app_review',
            'category': 'Bug',
            'priority': 'High',
            'title': '[High] Crash: App crashes when uploading photos',
            'description': '''## Original Feedback
App crashes when uploading photos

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
    
    @pytest.fixture
    def poor_ticket(self):
        """Create a poor quality ticket."""
        return {
            'ticket_id': 'TICK-0002',
            'source_id': 'R002',
            'source_type': 'app_review',
            'category': 'Bug',
            'priority': 'High',
            'title': 'Bug',
            'description': 'Issue',
            'technical_details': '{}',
            'created_timestamp': '2024-01-20 10:30:00'
        }
    
    # Test Initialization
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert agent.quality_threshold == 7
        assert len(agent.REQUIRED_FIELDS) == 8
    
    def test_required_fields_defined(self, agent):
        """Test required fields."""
        expected_fields = [
            'ticket_id', 'source_id', 'source_type', 'category', 'priority',
            'title', 'description', 'created_timestamp'
        ]
        assert agent.REQUIRED_FIELDS == expected_fields
    
    # Test Completeness Validation
    def test_validate_complete_ticket(self, agent, good_bug_ticket):
        """Test validation of complete ticket."""
        assert agent.validate_completeness(good_bug_ticket) == True
    
    def test_validate_incomplete_ticket_missing_field(self, agent):
        """Test validation fails with missing field."""
        ticket = {
            'ticket_id': 'TICK-001',
            'source_id': 'R001',
            # Missing other required fields
        }
        assert agent.validate_completeness(ticket) == False
    
    def test_validate_incomplete_ticket_empty_field(self, agent):
        """Test validation fails with empty field."""
        ticket = {
            'ticket_id': 'TICK-001',
            'source_id': '',  # Empty
            'source_type': 'app_review',
            'category': 'Bug',
            'priority': 'High',
            'title': 'Title',
            'description': 'Desc',
            'created_timestamp': '2024-01-20'
        }
        assert agent.validate_completeness(ticket) == False
    
    # Test Description Quality
    def test_assess_good_description(self, agent, good_bug_ticket):
        """Test assessment of good description."""
        score = agent.assess_description_quality(good_bug_ticket['description'])
        assert score >= 7
    
    def test_assess_poor_description(self, agent):
        """Test assessment of poor description."""
        score = agent.assess_description_quality("Bug")
        assert score <= 4
    
    def test_assess_empty_description(self, agent):
        """Test assessment of empty description."""
        score = agent.assess_description_quality("")
        assert score == 0
    
    def test_description_with_markdown(self, agent):
        """Test description with markdown gets higher score."""
        plain = "This is a bug that crashes the app"
        markdown = "## Bug Report\n**Issue:** App crashes\n\n### Details\n1. Step one\n2. Step two"
        
        plain_score = agent.assess_description_quality(plain)
        markdown_score = agent.assess_description_quality(markdown)
        
        assert markdown_score > plain_score
    
    # Test Priority Alignment
    def test_priority_alignment_bug_correct(self, agent):
        """Test correct bug priority-severity alignment."""
        ticket = {
            'category': 'Bug',
            'priority': 'High',
            'technical_details': json.dumps({'severity': 'High'})
        }
        assert agent.check_priority_alignment(ticket) == True
    
    def test_priority_alignment_bug_misaligned(self, agent):
        """Test misaligned bug priority-severity."""
        ticket = {
            'category': 'Bug',
            'priority': 'Low',
            'technical_details': json.dumps({'severity': 'Critical'})
        }
        assert agent.check_priority_alignment(ticket) == False
    
    def test_priority_alignment_feature_correct(self, agent):
        """Test correct feature priority alignment."""
        ticket = {
            'category': 'Feature Request',
            'priority': 'High',
            'technical_details': json.dumps({'priority_score': 8})
        }
        assert agent.check_priority_alignment(ticket) == True
    
    # Test Duplicate Detection
    def test_detect_no_duplicates(self, agent, good_bug_ticket):
        """Test no duplicates found."""
        existing = [
            {'ticket_id': 'TICK-0002', 'title': 'Different bug', 'description': 'Completely different'}
        ]
        
        duplicates = agent.detect_duplicates(good_bug_ticket, existing)
        assert len(duplicates) == 0
    
    def test_detect_duplicate_by_title(self, agent):
        """Test duplicate detection by title similarity."""
        ticket = {
            'ticket_id': 'TICK-0001',
            'title': 'App crashes when uploading photos',
            'description': 'Description 1'
        }
        
        existing = [
            {
                'ticket_id': 'TICK-0002',
                'title': 'App crashes when uploading photos',
                'description': 'Description 2'
            }
        ]
        
        duplicates = agent.detect_duplicates(ticket, existing)
        assert len(duplicates) == 1
        assert 'TICK-0002' in duplicates
    
    def test_detect_duplicate_by_description(self, agent):
        """Test duplicate detection by description similarity."""
        ticket = {
            'ticket_id': 'TICK-0001',
            'title': 'Bug A',
            'description': 'App crashes when uploading photos on iPhone 13 Pro with iOS 15.2'
        }
        
        existing = [
            {
                'ticket_id': 'TICK-0002',
                'title': 'Bug B',
                'description': 'App crashes when uploading photos on iPhone 13 Pro with iOS 15.2'
            }
        ]
        
        duplicates = agent.detect_duplicates(ticket, existing)
        assert len(duplicates) == 1
    
    # Test Improvement Suggestions
    def test_suggest_improvements_short_title(self, agent):
        """Test suggestion for short title."""
        ticket = {'title': 'Bug', 'description': 'Test', 'category': 'Bug'}
        suggestions = agent.suggest_improvements(ticket)
        
        assert any('title too short' in s.lower() for s in suggestions)
    
    def test_suggest_improvements_no_markdown(self, agent):
        """Test suggestion for missing markdown."""
        ticket = {
            'title': 'Good title here',
            'description': 'Plain text without markdown formatting',
            'category': 'Bug'
        }
        suggestions = agent.suggest_improvements(ticket)
        
        assert any('section headers' in s.lower() for s in suggestions)
    
    def test_suggest_improvements_bug_no_steps(self, agent):
        """Test suggestion for bug without reproduction steps."""
        ticket = {
            'title': 'App crashes',
            'description': 'The app crashes sometimes',
            'category': 'Bug'
        }
        suggestions = agent.suggest_improvements(ticket)
        
        assert any('reproduction steps' in s.lower() for s in suggestions)
    
    def test_no_improvements_for_good_ticket(self, agent, good_bug_ticket):
        """Test good ticket has few/no improvement suggestions."""
        suggestions = agent.suggest_improvements(good_bug_ticket)
        assert len(suggestions) <= 2
    
    # Test Review Ticket
    def test_review_good_ticket(self, agent, good_bug_ticket):
        """Test review of good quality ticket."""
        review = agent.review_ticket(good_bug_ticket)
        
        assert review['quality_score'] >= 7
        assert review['status'] == 'Approved'
        assert review['is_complete'] == True
        assert review['needs_human_review'] == False
    
    def test_review_poor_ticket(self, agent, poor_ticket):
        """Test review of poor quality ticket."""
        review = agent.review_ticket(poor_ticket)
        
        assert review['quality_score'] < 7
        assert review['status'] in ['Needs Review', 'Rejected']
        assert len(review['suggestions']) > 0
        assert review['needs_human_review'] == True
    
    def test_review_updates_stats(self, agent, good_bug_ticket):
        """Test review updates statistics."""
        initial_count = agent.stats['total_reviewed']
        agent.review_ticket(good_bug_ticket)
        
        assert agent.stats['total_reviewed'] == initial_count + 1
    
    # Test Quality Report Generation
    def test_generate_quality_report(self, agent, good_bug_ticket, poor_ticket):
        """Test quality report generation."""
        review1 = agent.review_ticket(good_bug_ticket)
        review2 = agent.review_ticket(poor_ticket)
        
        report = agent.generate_quality_report([review1, review2])
        
        assert report['total_tickets'] == 2
        assert 'approved' in report
        assert 'needs_review' in report
        assert 'approval_rate' in report
        assert 'avg_quality_score' in report
    
    def test_generate_empty_report(self, agent):
        """Test report generation with no tickets."""
        report = agent.generate_quality_report([])
        
        assert report['total_tickets'] == 0
        assert 'message' in report
    
    # Test Statistics
    def test_stats_tracking(self, agent, good_bug_ticket, poor_ticket):
        """Test statistics tracking."""
        agent.review_ticket(good_bug_ticket)
        agent.review_ticket(poor_ticket)
        
        stats = agent.get_stats()
        
        assert stats['total_reviewed'] == 2
        assert stats['passed'] >= 0
        assert 'avg_quality_score' in stats
    
    def test_reset_stats(self, agent, good_bug_ticket):
        """Test statistics reset."""
        agent.review_ticket(good_bug_ticket)
        agent.reset_stats()
        
        stats = agent.get_stats()
        assert stats['total_reviewed'] == 0
        assert stats['avg_quality_score'] == 0.0
    
    # Test CrewAI Agent
    def test_create_crewai_agent(self, agent):
        """Test CrewAI agent creation."""
        crewai_agent = agent.create_agent()
        
        assert crewai_agent.role == 'Senior Quality Assurance Specialist & Ticket Reviewer'
        assert crewai_agent.verbose == True
        assert crewai_agent.allow_delegation == True


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

