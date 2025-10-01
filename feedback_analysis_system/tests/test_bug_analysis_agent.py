"""
Unit tests for BugAnalysisAgent.
"""

import pytest
from agents.bug_analysis_agent import BugAnalysisAgent


class TestBugAnalysisAgent:
    """Test suite for BugAnalysisAgent class."""
    
    @pytest.fixture
    def agent(self):
        """Create a bug analysis agent instance."""
        return BugAnalysisAgent()
    
    # Test Initialization
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert len(agent.SEVERITY_LEVELS) == 4
        assert len(agent.BUG_CATEGORIES) == 11
    
    def test_severity_levels_defined(self, agent):
        """Test severity levels."""
        expected = ['Critical', 'High', 'Medium', 'Low']
        assert agent.SEVERITY_LEVELS == expected
    
    def test_bug_categories_defined(self, agent):
        """Test bug categories."""
        assert 'Crash' in agent.BUG_CATEGORIES
        assert 'Performance' in agent.BUG_CATEGORIES
        assert 'Data Loss' in agent.BUG_CATEGORIES
    
    # Test Technical Details Extraction
    def test_extract_ios_platform(self, agent):
        """Test iOS platform extraction."""
        text = "App crashes on iOS 15.2"
        details = agent.extract_technical_details(text)
        
        assert details['platform'] == 'iOS'
        assert details['os_version'] == '15.2'
    
    def test_extract_android_platform(self, agent):
        """Test Android platform extraction."""
        text = "Bug on Android 12"
        details = agent.extract_technical_details(text)
        
        assert details['platform'] == 'Android'
        assert details['os_version'] == '12'
    
    def test_extract_device_model(self, agent):
        """Test device model extraction."""
        text = "Crashing on iPhone 13 Pro"
        details = agent.extract_technical_details(text)
        
        assert 'Iphone 13 Pro' in details['device_model']
    
    def test_extract_app_version(self, agent):
        """Test app version extraction."""
        text = "Issue in version 2.3.1"
        details = agent.extract_technical_details(text)
        
        assert details['app_version'] == '2.3.1'
    
    def test_extract_error_messages(self, agent):
        """Test error message extraction."""
        text = 'Getting error "Network timeout" when loading'
        details = agent.extract_technical_details(text)
        
        assert len(details['error_messages']) > 0
        assert 'Network timeout' in details['error_messages']
    
    def test_extract_affected_features(self, agent):
        """Test affected features extraction."""
        text = "Login button not working, can't access profile"
        details = agent.extract_technical_details(text)
        
        assert 'Login' in details['affected_features']
        assert 'Profile' in details['affected_features']
    
    # Test Reproduction Steps Extraction
    def test_extract_numbered_steps(self, agent):
        """Test numbered steps extraction."""
        text = """
        Steps to reproduce:
        1. Open the app
        2. Tap on login
        3. Enter credentials
        4. App crashes
        """
        steps = agent.extract_reproduction_steps(text)
        
        assert len(steps) >= 3
        assert any('open' in s.lower() for s in steps)
    
    def test_extract_bullet_steps(self, agent):
        """Test bullet point steps extraction."""
        text = """
        - Open app
        - Go to settings
        - Crash occurs
        """
        steps = agent.extract_reproduction_steps(text)
        
        assert len(steps) >= 2
    
    def test_no_reproduction_steps(self, agent):
        """Test when no reproduction steps present."""
        text = "App just crashes randomly"
        steps = agent.extract_reproduction_steps(text)
        
        assert isinstance(steps, list)
    
    # Test Bug Category Identification
    def test_identify_crash_category(self, agent):
        """Test crash bug identification."""
        text = "App crashes every time I open it"
        category = agent.identify_bug_category(text)
        
        assert category == 'Crash'
    
    def test_identify_performance_category(self, agent):
        """Test performance bug identification."""
        text = "App is very slow and laggy"
        category = agent.identify_bug_category(text)
        
        assert category == 'Performance'
    
    def test_identify_ui_category(self, agent):
        """Test UI bug identification."""
        text = "Button overlaps with text, UI issue"
        category = agent.identify_bug_category(text)
        
        assert category == 'UI/UX'
    
    def test_identify_data_loss_category(self, agent):
        """Test data loss bug identification."""
        text = "Lost all my saved data after update"
        category = agent.identify_bug_category(text)
        
        assert category == 'Data Loss'
    
    def test_identify_login_category(self, agent):
        """Test login bug identification."""
        text = "Cannot login with my credentials"
        category = agent.identify_bug_category(text)
        
        assert category == 'Login/Auth'
    
    def test_identify_network_category(self, agent):
        """Test network bug identification."""
        text = "Network connection error, can't sync"
        category = agent.identify_bug_category(text)
        
        assert category == 'Network'
    
    def test_identify_payment_category(self, agent):
        """Test payment bug identification."""
        text = "Payment transaction failed at checkout"
        category = agent.identify_bug_category(text)
        
        assert category == 'Payment'
    
    # Test Severity Assessment
    def test_assess_critical_severity(self, agent):
        """Test critical severity assessment."""
        bug_details = {
            'text': 'Critical data loss, lost all my files',
            'category': 'Data Loss',
            'technical_details': {'error_messages': ['Data corrupted']}
        }
        severity = agent.assess_severity(bug_details)
        
        assert severity == 'Critical'
    
    def test_assess_high_severity(self, agent):
        """Test high severity assessment."""
        bug_details = {
            'text': 'App crashes constantly, major issue',
            'category': 'Crash',
            'technical_details': {'error_messages': []}
        }
        severity = agent.assess_severity(bug_details)
        
        assert severity in ['Critical', 'High']
    
    def test_assess_medium_severity(self, agent):
        """Test medium severity assessment."""
        bug_details = {
            'text': 'Small issue with button alignment',
            'category': 'UI/UX',
            'technical_details': {'error_messages': []}
        }
        severity = agent.assess_severity(bug_details)
        
        assert severity in ['Medium', 'Low']
    
    def test_assess_low_severity(self, agent):
        """Test low severity assessment."""
        bug_details = {
            'text': 'Minor cosmetic issue, small typo',
            'category': 'Other',
            'technical_details': {'error_messages': []}
        }
        severity = agent.assess_severity(bug_details)
        
        assert severity in ['Low', 'Medium']
    
    # Test User Impact Calculation
    def test_calculate_critical_impact(self, agent):
        """Test critical impact calculation."""
        bug_details = {
            'severity': 'Critical',
            'category': 'Data Loss',
            'technical_details': {'affected_features': ['Login']}
        }
        impact = agent.calculate_user_impact(bug_details)
        
        assert impact >= 80
        assert impact <= 100
    
    def test_calculate_high_impact(self, agent):
        """Test high impact calculation."""
        bug_details = {
            'severity': 'High',
            'category': 'Crash',
            'technical_details': {'affected_features': []}
        }
        impact = agent.calculate_user_impact(bug_details)
        
        assert impact >= 60
        assert impact <= 100
    
    def test_calculate_low_impact(self, agent):
        """Test low impact calculation."""
        bug_details = {
            'severity': 'Low',
            'category': 'Other',
            'technical_details': {'affected_features': []}
        }
        impact = agent.calculate_user_impact(bug_details)
        
        assert impact >= 0
        assert impact <= 40
    
    def test_impact_capped_at_100(self, agent):
        """Test impact score is capped at 100."""
        bug_details = {
            'severity': 'Critical',
            'category': 'Payment',
            'technical_details': {'affected_features': ['Login', 'Payment', 'Checkout']}
        }
        impact = agent.calculate_user_impact(bug_details)
        
        assert impact <= 100
    
    # Test Complete Bug Analysis
    def test_analyze_bug_report_complete(self, agent):
        """Test complete bug report analysis."""
        text = """
        App crashes on iPhone 13 running iOS 15.
        Steps to reproduce:
        1. Open app
        2. Go to login
        3. App crashes
        Version 2.3.1
        """
        
        analysis = agent.analyze_bug_report(text)
        
        assert 'bug_category' in analysis
        assert 'severity' in analysis
        assert 'user_impact_score' in analysis
        assert 'technical_details' in analysis
        assert 'reproduction_steps' in analysis
    
    def test_analyze_bug_report_with_metadata(self, agent):
        """Test bug analysis with metadata."""
        text = "App crashes constantly"
        metadata = {'rating': 1, 'platform': 'iOS'}
        
        analysis = agent.analyze_bug_report(text, metadata)
        
        assert analysis['metadata'] == metadata
    
    def test_has_reproduction_steps_flag(self, agent):
        """Test reproduction steps flag."""
        text = """
        1. Open app
        2. Crash happens
        """
        analysis = agent.analyze_bug_report(text)
        
        assert analysis['has_reproduction_steps'] == True
    
    def test_has_device_info_flag(self, agent):
        """Test device info flag."""
        text = "Crashes on Android 12"
        analysis = agent.analyze_bug_report(text)
        
        assert analysis['has_device_info'] == True
    
    def test_no_device_info_flag(self, agent):
        """Test missing device info flag."""
        text = "App crashes"
        analysis = agent.analyze_bug_report(text)
        
        assert analysis['has_device_info'] == False
    
    # Test Statistics
    def test_stats_tracking(self, agent):
        """Test statistics tracking."""
        agent.analyze_bug_report("App crashes")
        agent.analyze_bug_report("Slow performance")
        
        stats = agent.get_stats()
        
        assert stats['total_analyzed'] == 2
    
    def test_stats_by_severity(self, agent):
        """Test severity statistics."""
        agent.analyze_bug_report("Critical data loss!")
        agent.analyze_bug_report("Minor UI glitch")
        
        stats = agent.get_stats()
        
        assert 'by_severity' in stats
        assert sum(stats['by_severity'].values()) == 2
    
    def test_stats_by_category(self, agent):
        """Test category statistics."""
        agent.analyze_bug_report("App crashes")
        agent.analyze_bug_report("Login not working")
        
        stats = agent.get_stats()
        
        assert 'by_category' in stats
        assert stats['by_category']['Crash'] >= 1
    
    def test_stats_percentages(self, agent):
        """Test statistics percentages."""
        agent.analyze_bug_report("Crash here")
        agent.analyze_bug_report("Crash there")
        
        stats = agent.get_stats()
        
        assert 'severity_percentages' in stats
        assert 'category_percentages' in stats
    
    def test_reset_stats(self, agent):
        """Test statistics reset."""
        agent.analyze_bug_report("Test bug")
        agent.reset_stats()
        
        stats = agent.get_stats()
        assert stats['total_analyzed'] == 0
    
    # Test CrewAI Agent
    def test_create_crewai_agent(self, agent):
        """Test CrewAI agent creation."""
        crewai_agent = agent.create_agent()
        
        assert crewai_agent.role == 'Senior Bug Analyst & QA Engineer'
        assert crewai_agent.verbose == True
        assert crewai_agent.allow_delegation == False
    
    # Test Edge Cases
    def test_empty_text(self, agent):
        """Test empty text analysis."""
        analysis = agent.analyze_bug_report("")
        
        assert 'bug_category' in analysis
        assert 'severity' in analysis
    
    def test_null_metadata(self, agent):
        """Test None metadata."""
        analysis = agent.analyze_bug_report("Bug", None)
        
        assert analysis['metadata'] == {}
    
    def test_extract_multiple_errors(self, agent):
        """Test multiple error message extraction."""
        text = 'Error "Timeout" and "Connection failed" occurred'
        details = agent.extract_technical_details(text)
        
        assert len(details['error_messages']) >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

