"""
Unit tests for FeedbackClassifierAgent.
"""

import pytest
import pandas as pd
from agents.feedback_classifier_agent import FeedbackClassifierAgent


class TestFeedbackClassifierAgent:
    """Test suite for FeedbackClassifierAgent class."""
    
    @pytest.fixture
    def agent(self):
        """Create a classifier agent instance."""
        return FeedbackClassifierAgent(confidence_threshold=0.3)
    
    # Test Initialization
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent is not None
        assert agent.confidence_threshold == 0.3
        assert agent.stats['total_classified'] == 0
        assert len(agent.CATEGORIES) == 5
    
    def test_categories_defined(self, agent):
        """Test that all categories are defined."""
        expected = ['Bug', 'Feature Request', 'Praise', 'Complaint', 'Spam']
        assert agent.CATEGORIES == expected
    
    # Test Text Preprocessing
    def test_preprocess_lowercase(self, agent):
        """Test text is converted to lowercase."""
        text = "THIS IS UPPERCASE TEXT"
        result = agent.preprocess_text(text)
        assert result == "this is uppercase text"
    
    def test_preprocess_removes_urls(self, agent):
        """Test URL removal."""
        text = "Check this out http://example.com great!"
        result = agent.preprocess_text(text)
        assert "http" not in result
        assert "example.com" not in result
    
    def test_preprocess_removes_emails(self, agent):
        """Test email removal."""
        text = "Contact me at user@example.com please"
        result = agent.preprocess_text(text)
        assert "@" not in result
        assert "example.com" not in result
    
    def test_preprocess_strips_whitespace(self, agent):
        """Test whitespace stripping."""
        text = "  too   many    spaces  "
        result = agent.preprocess_text(text)
        assert result == "too many spaces"
    
    # Test Classification - Bug
    def test_classify_bug_crash(self, agent):
        """Test bug classification for crash."""
        text = "App crashes every time I open it"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Bug'
        assert result['confidence'] > 0
    
    def test_classify_bug_error(self, agent):
        """Test bug classification for error."""
        text = "Getting error message when trying to save"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Bug'
    
    def test_classify_bug_not_working(self, agent):
        """Test bug classification for not working."""
        text = "The search function is not working at all"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Bug'
    
    # Test Classification - Feature Request
    def test_classify_feature_request(self, agent):
        """Test feature request classification."""
        text = "Would love to see dark mode added"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Feature Request'
    
    def test_classify_feature_suggest(self, agent):
        """Test feature suggestion classification."""
        text = "Please add calendar integration feature"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Feature Request'
    
    def test_classify_feature_need(self, agent):
        """Test feature need classification."""
        text = "I need export to PDF functionality"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Feature Request'
    
    # Test Classification - Praise
    def test_classify_praise_love(self, agent):
        """Test praise classification."""
        text = "Love this app! It's amazing!"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Praise'
    
    def test_classify_praise_excellent(self, agent):
        """Test praise classification."""
        text = "Excellent app with great features"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Praise'
    
    def test_classify_praise_thanks(self, agent):
        """Test praise/thanks classification."""
        text = "Thanks for the great work!"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Praise'
    
    # Test Classification - Complaint
    def test_classify_complaint_terrible(self, agent):
        """Test complaint classification."""
        text = "Terrible app, waste of time"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Complaint'
    
    def test_classify_complaint_disappointed(self, agent):
        """Test complaint classification."""
        text = "Very disappointed with this update"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Complaint'
    
    def test_classify_complaint_refund(self, agent):
        """Test complaint with refund request."""
        text = "This is garbage, I want a refund"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Complaint'
    
    # Test Classification - Spam
    def test_classify_spam_link(self, agent):
        """Test spam classification."""
        text = "Click here for free money http://scam.com"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Spam'
    
    def test_classify_spam_prize(self, agent):
        """Test spam prize classification."""
        text = "Congratulations! You won the lottery!"
        result = agent.classify_feedback(text)
        assert result['category'] == 'Spam'
    
    # Test Confidence Scoring
    def test_confidence_score_returns_float(self, agent):
        """Test confidence score returns float."""
        result = agent.classify_feedback("App crashes")
        assert isinstance(result['confidence'], float)
        assert 0 <= result['confidence'] <= 1
    
    def test_all_scores_included(self, agent):
        """Test all category scores are included."""
        result = agent.classify_feedback("Test feedback")
        assert 'all_scores' in result
        assert len(result['all_scores']) == 5
        for category in agent.CATEGORIES:
            assert category in result['all_scores']
    
    def test_get_confidence_score_method(self, agent):
        """Test get_confidence_score method."""
        score = agent.get_confidence_score("App crashes", "Bug")
        assert isinstance(score, float)
        assert score > 0
    
    # Test Low Confidence
    def test_low_confidence_uncategorized(self):
        """Test low confidence returns uncategorized."""
        agent = FeedbackClassifierAgent(confidence_threshold=0.9)
        result = agent.classify_feedback("Hello")
        assert result['category'] == 'Uncategorized'
    
    # Test Source Type Adjustment
    def test_source_type_app_review(self, agent):
        """Test source type affects classification."""
        text = "Great app!"
        result = agent.classify_feedback(text, source_type='app_review')
        assert result['source_type'] == 'app_review'
    
    def test_source_type_support_email(self, agent):
        """Test source type for support email."""
        text = "I have a question"
        result = agent.classify_feedback(text, source_type='support_email')
        assert result['source_type'] == 'support_email'
    
    # Test Batch Classification
    def test_batch_classify_dataframe(self, agent):
        """Test batch classification of DataFrame."""
        df = pd.DataFrame({
            'review_text': [
                'App crashes',
                'Love this app',
                'Please add dark mode'
            ]
        })
        
        result = agent.batch_classify(df, text_column='review_text')
        
        assert 'classified_category' in result.columns
        assert 'classification_confidence' in result.columns
        assert len(result) == 3
    
    def test_batch_classify_categories(self, agent):
        """Test batch classification produces correct categories."""
        df = pd.DataFrame({
            'review_text': [
                'App keeps crashing',
                'Excellent features',
                'Terrible experience'
            ]
        })
        
        result = agent.batch_classify(df)
        
        assert result.iloc[0]['classified_category'] == 'Bug'
        assert result.iloc[1]['classified_category'] == 'Praise'
        assert result.iloc[2]['classified_category'] == 'Complaint'
    
    def test_batch_classify_custom_column(self, agent):
        """Test batch classification with custom column name."""
        df = pd.DataFrame({
            'body': ['App is broken', 'Love it']
        })
        
        result = agent.batch_classify(df, text_column='body')
        assert len(result) == 2
    
    # Test Statistics
    def test_stats_tracking(self, agent):
        """Test statistics are tracked."""
        agent.classify_feedback("App crashes")
        agent.classify_feedback("Love this app")
        
        stats = agent.get_stats()
        
        assert stats['total_classified'] == 2
        assert stats['by_category']['Bug'] == 1
        assert stats['by_category']['Praise'] == 1
    
    def test_stats_percentages(self, agent):
        """Test statistics include percentages."""
        agent.classify_feedback("Bug here")
        agent.classify_feedback("Bug there")
        
        stats = agent.get_stats()
        
        assert 'category_percentages' in stats
        assert stats['category_percentages']['Bug'] == 100.0
    
    def test_reset_stats(self, agent):
        """Test statistics reset."""
        agent.classify_feedback("Test")
        agent.reset_stats()
        
        stats = agent.get_stats()
        assert stats['total_classified'] == 0
    
    # Test Rule Updates
    def test_update_classification_rules_keywords(self, agent):
        """Test updating classification rules with keywords."""
        initial_count = len(agent.CLASSIFICATION_PATTERNS['Bug']['keywords'])
        agent.update_classification_rules('Bug', new_keywords=['newbug'])
        
        assert len(agent.CLASSIFICATION_PATTERNS['Bug']['keywords']) == initial_count + 1
        assert 'newbug' in agent.CLASSIFICATION_PATTERNS['Bug']['keywords']
    
    def test_update_classification_rules_patterns(self, agent):
        """Test updating classification rules with patterns."""
        initial_count = len(agent.CLASSIFICATION_PATTERNS['Bug']['patterns'])
        agent.update_classification_rules('Bug', new_patterns=[r'\bnew\b'])
        
        assert len(agent.CLASSIFICATION_PATTERNS['Bug']['patterns']) == initial_count + 1
    
    def test_update_invalid_category_raises_error(self, agent):
        """Test updating invalid category raises error."""
        with pytest.raises(ValueError):
            agent.update_classification_rules('InvalidCategory', new_keywords=['test'])
    
    # Test Helper Methods
    def test_get_category_distribution(self, agent):
        """Test getting category distribution."""
        df = pd.DataFrame({
            'review_text': ['crash', 'love it', 'terrible'],
            'classified_category': ['Bug', 'Praise', 'Complaint'],
            'classification_confidence': [0.8, 0.9, 0.7]
        })
        
        distribution = agent.get_category_distribution(df)
        
        assert distribution['Bug'] == 1
        assert distribution['Praise'] == 1
        assert distribution['Complaint'] == 1
    
    def test_filter_by_category(self, agent):
        """Test filtering by category."""
        df = pd.DataFrame({
            'review_text': ['crash', 'love it', 'terrible'],
            'classified_category': ['Bug', 'Praise', 'Complaint'],
            'classification_confidence': [0.8, 0.9, 0.7]
        })
        
        bugs = agent.filter_by_category(df, 'Bug')
        
        assert len(bugs) == 1
        assert bugs.iloc[0]['classified_category'] == 'Bug'
    
    def test_filter_by_category_with_confidence(self, agent):
        """Test filtering by category with confidence threshold."""
        df = pd.DataFrame({
            'review_text': ['crash', 'love it', 'maybe bug'],
            'classified_category': ['Bug', 'Praise', 'Bug'],
            'classification_confidence': [0.8, 0.9, 0.5]
        })
        
        high_conf_bugs = agent.filter_by_category(df, 'Bug', min_confidence=0.7)
        
        assert len(high_conf_bugs) == 1
        assert high_conf_bugs.iloc[0]['classification_confidence'] >= 0.7
    
    # Test Edge Cases
    def test_empty_text(self, agent):
        """Test empty text classification."""
        result = agent.classify_feedback("")
        assert result['category'] == 'Uncategorized'
        assert result['confidence'] == 0.0
    
    def test_none_text(self, agent):
        """Test None text classification."""
        result = agent.classify_feedback(None)
        assert 'category' in result
    
    def test_numeric_text(self, agent):
        """Test numeric text is converted to string."""
        result = agent.classify_feedback(12345)
        assert isinstance(result, dict)
    
    # Test CrewAI Agent
    def test_create_crewai_agent(self, agent):
        """Test CrewAI agent creation."""
        crewai_agent = agent.create_agent()
        
        assert crewai_agent.role == 'Intelligent Feedback Classifier'
        assert crewai_agent.verbose == True
        assert crewai_agent.allow_delegation == False


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

