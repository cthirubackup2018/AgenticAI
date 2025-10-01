"""
Integration Tests for the Complete Feedback Analysis System.
Tests end-to-end workflow and agent collaboration.
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import os

from main import FeedbackAnalysisSystem
from agents import (
    CSVReaderAgent,
    FeedbackClassifierAgent,
    BugAnalysisAgent,
    FeatureExtractorAgent,
    TicketCreatorAgent,
    QualityCriticAgent
)


class TestIntegration:
    """Integration tests for complete system workflow."""
    
    @pytest.fixture
    def system(self):
        """Create feedback analysis system instance."""
        return FeedbackAnalysisSystem(config_path='config.yaml')
    
    @pytest.fixture
    def sample_reviews_file(self):
        """Path to sample app reviews."""
        return 'data/mock/sample_app_reviews.csv'
    
    @pytest.fixture
    def sample_emails_file(self):
        """Path to sample support emails."""
        return 'data/mock/sample_support_emails.csv'
    
    @pytest.fixture
    def temp_output_dir(self, tmp_path):
        """Create temporary output directory."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        return output_dir
    
    # Test Complete Workflow
    def test_complete_workflow_app_reviews(self, system, sample_reviews_file):
        """Test complete workflow from CSV to tickets."""
        if not Path(sample_reviews_file).exists():
            pytest.skip(f"Sample file {sample_reviews_file} not found")
        
        result = system.process_feedback(sample_reviews_file, file_type='app_reviews')
        
        assert result['success'] == True
        assert 'output_files' in result
        assert 'statistics' in result
        
        # Check statistics
        stats = result['statistics']
        assert stats['input']['total_feedback'] > 0
        assert stats['tickets']['total_created'] >= 0
    
    def test_complete_workflow_support_emails(self, system, sample_emails_file):
        """Test complete workflow with support emails."""
        if not Path(sample_emails_file).exists():
            pytest.skip(f"Sample file {sample_emails_file} not found")
        
        result = system.process_feedback(sample_emails_file, file_type='support_emails')
        
        assert result['success'] == True
        assert result['statistics']['input']['total_feedback'] > 0
    
    # Test Agent Pipeline
    def test_agent_pipeline_csv_to_classification(self, sample_reviews_file):
        """Test CSV Reader -> Classifier pipeline."""
        if not Path(sample_reviews_file).exists():
            pytest.skip("Sample file not found")
        
        # Step 1: Read CSV
        csv_reader = CSVReaderAgent()
        df = csv_reader.read_app_reviews(sample_reviews_file)
        
        assert len(df) > 0
        assert 'review_text' in df.columns
        
        # Step 2: Classify
        classifier = FeedbackClassifierAgent(confidence_threshold=0.5)
        classified_df = classifier.batch_classify(df, text_column='review_text')
        
        assert 'classified_category' in classified_df.columns
        assert 'classification_confidence' in classified_df.columns
        assert len(classified_df) == len(df)
    
    def test_agent_pipeline_classification_to_analysis(self, sample_reviews_file):
        """Test Classifier -> Bug Analyst -> Feature Extractor pipeline."""
        if not Path(sample_reviews_file).exists():
            pytest.skip("Sample file not found")
        
        # Read and classify
        csv_reader = CSVReaderAgent()
        df = csv_reader.read_app_reviews(sample_reviews_file)
        
        classifier = FeedbackClassifierAgent(confidence_threshold=0.5)
        classified_df = classifier.batch_classify(df)
        
        # Filter bugs
        bugs_df = classifier.filter_by_category(classified_df, 'Bug', min_confidence=0.6)
        
        # Analyze bugs
        bug_analyst = BugAnalysisAgent()
        
        if len(bugs_df) > 0:
            for _, row in bugs_df.head(3).iterrows():  # Test first 3
                analysis = bug_analyst.analyze_bug_report(row['review_text'])
                
                assert 'bug_category' in analysis
                assert 'severity' in analysis
                assert 'technical_details' in analysis
        
        # Filter features
        features_df = classifier.filter_by_category(classified_df, 'Feature Request')
        
        # Analyze features
        feature_extractor = FeatureExtractorAgent()
        
        if len(features_df) > 0:
            for _, row in features_df.head(3).iterrows():
                analysis = feature_extractor.analyze_feature_request(row['review_text'])
                
                assert 'title' in analysis
                assert 'feature_type' in analysis
                assert 'demand_score' in analysis
    
    def test_agent_pipeline_analysis_to_tickets(self):
        """Test Analysis -> Ticket Creator -> Quality Critic pipeline."""
        # Create sample bug analysis
        bug_analysis = {
            'bug_category': 'Crash',
            'severity': 'High',
            'user_impact_score': 85,
            'technical_details': {
                'platform': 'iOS',
                'os_version': '15.2'
            },
            'reproduction_steps': ['Open app', 'Tap button', 'Crash'],
            'original_text': 'App crashes when I tap the button',
            'metadata': {'review_id': 'R001', 'rating': 1}
        }
        
        # Create ticket
        ticket_creator = TicketCreatorAgent()
        ticket = ticket_creator.create_ticket(bug_analysis)
        
        assert ticket['ticket_id'] is not None
        assert ticket['category'] == 'Bug'
        assert ticket['priority'] == 'High'
        
        # Review ticket
        quality_critic = QualityCriticAgent(quality_threshold=7)
        review = quality_critic.review_ticket(ticket)
        
        assert 'quality_score' in review
        assert 'status' in review
        assert review['status'] in ['Approved', 'Needs Review', 'Rejected']
    
    # Test Data Validation
    def test_invalid_csv_handling(self, system, tmp_path):
        """Test handling of invalid CSV files."""
        # Create invalid CSV
        invalid_file = tmp_path / "invalid.csv"
        with open(invalid_file, 'w') as f:
            f.write("wrong,columns\n1,2\n")
        
        result = system.process_feedback(str(invalid_file))
        
        assert result['success'] == False
        assert 'error' in result
    
    def test_empty_csv_handling(self, system, tmp_path):
        """Test handling of empty CSV files."""
        # Create empty CSV
        empty_file = tmp_path / "empty.csv"
        with open(empty_file, 'w') as f:
            f.write("review_id,platform,rating,review_text,user_name,date,app_version\n")
        
        result = system.process_feedback(str(empty_file))
        
        # Should handle gracefully
        assert 'statistics' in result or 'error' in result
    
    # Test Error Handling
    def test_missing_file_error(self, system):
        """Test error handling for missing files."""
        result = system.process_feedback('nonexistent.csv')
        
        assert result['success'] == False
        assert 'error' in result
    
    # Test Output Files
    def test_output_files_created(self, system, sample_reviews_file, temp_output_dir):
        """Test that output files are created."""
        if not Path(sample_reviews_file).exists():
            pytest.skip("Sample file not found")
        
        # Override output directory
        system.config.set('data.output_dir', str(temp_output_dir))
        
        result = system.process_feedback(sample_reviews_file)
        
        if result['success']:
            assert 'output_files' in result
            
            # Check that files exist
            for file_type, file_path in result['output_files'].items():
                if file_type != 'quality_report':  # CSV files
                    assert Path(file_path).exists()
    
    # Test Statistics
    def test_statistics_structure(self, system, sample_reviews_file):
        """Test that statistics have correct structure."""
        if not Path(sample_reviews_file).exists():
            pytest.skip("Sample file not found")
        
        result = system.process_feedback(sample_reviews_file)
        
        if result['success']:
            stats = result['statistics']
            
            # Check structure
            assert 'input' in stats
            assert 'classification' in stats
            assert 'analysis' in stats
            assert 'tickets' in stats
            assert 'quality' in stats
            assert 'performance' in stats
            
            # Check input stats
            assert 'total_feedback' in stats['input']
            
            # Check classification stats
            assert 'total_classified' in stats['classification']
            assert 'distribution' in stats['classification']
            
            # Check tickets stats
            assert 'total_created' in stats['tickets']
            assert 'approved' in stats['tickets']
            assert 'approval_rate' in stats['tickets']
    
    # Test Agent Collaboration
    def test_agents_work_together(self, sample_reviews_file):
        """Test that all agents can work together."""
        if not Path(sample_reviews_file).exists():
            pytest.skip("Sample file not found")
        
        # Initialize all agents
        csv_reader = CSVReaderAgent()
        classifier = FeedbackClassifierAgent()
        bug_analyst = BugAnalysisAgent()
        feature_extractor = FeatureExtractorAgent()
        ticket_creator = TicketCreatorAgent()
        quality_critic = QualityCriticAgent()
        
        # Step 1: Read
        df = csv_reader.read_app_reviews(sample_reviews_file)
        assert len(df) > 0
        
        # Step 2: Classify
        classified = classifier.batch_classify(df)
        assert len(classified) == len(df)
        
        # Step 3: Analyze (if bugs/features exist)
        bugs = classifier.filter_by_category(classified, 'Bug')
        if len(bugs) > 0:
            bug_analysis = bug_analyst.analyze_bug_report(bugs.iloc[0]['review_text'])
            
            # Step 4: Create ticket
            ticket = ticket_creator.create_ticket(bug_analysis)
            assert ticket['ticket_id'] is not None
            
            # Step 5: Review
            review = quality_critic.review_ticket(ticket)
            assert 'quality_score' in review


class TestAccuracy:
    """Tests for classification and extraction accuracy."""
    
    @pytest.fixture
    def expected_classifications_file(self):
        """Path to expected classifications."""
        return 'data/mock/expected_classifications.csv'
    
    def test_classification_accuracy(self, expected_classifications_file):
        """Measure classification accuracy against expected results."""
        if not Path(expected_classifications_file).exists():
            pytest.skip("Expected classifications file not found")
        
        expected_df = pd.read_csv(expected_classifications_file)
        
        # Filter app reviews
        reviews = expected_df[expected_df['source_type'] == 'app_review'].head(10)
        
        if len(reviews) == 0:
            pytest.skip("No review data in expected classifications")
        
        classifier = FeedbackClassifierAgent(confidence_threshold=0.5)
        
        correct = 0
        for _, row in reviews.iterrows():
            result = classifier.classify_feedback(row['text'])
            if result['category'] == row['expected_category']:
                correct += 1
        
        accuracy = correct / len(reviews) if len(reviews) > 0 else 0
        
        # Should have reasonable accuracy (>50% for basic test)
        assert accuracy >= 0.5, f"Classification accuracy too low: {accuracy:.2%}"


class TestPerformance:
    """Performance benchmarking tests."""
    
    def test_classification_speed(self):
        """Test classification performance."""
        import time
        
        classifier = FeedbackClassifierAgent()
        
        test_texts = [
            "App crashes when I login",
            "Love this app!",
            "Please add dark mode",
            "Terrible experience"
        ] * 25  # 100 items
        
        start_time = time.time()
        
        for text in test_texts:
            classifier.classify_feedback(text)
        
        duration = time.time() - start_time
        items_per_second = len(test_texts) / duration
        
        # Should process at least 50 items per second
        assert items_per_second > 50, f"Too slow: {items_per_second:.1f} items/sec"
    
    def test_bug_analysis_speed(self):
        """Test bug analysis performance."""
        import time
        
        analyst = BugAnalysisAgent()
        
        test_bugs = [
            "App crashes on iPhone 13 with iOS 15.2",
            "Error: Network timeout on Android 12",
            "Login broken on Galaxy S21"
        ] * 10  # 30 items
        
        start_time = time.time()
        
        for bug in test_bugs:
            analyst.analyze_bug_report(bug)
        
        duration = time.time() - start_time
        items_per_second = len(test_bugs) / duration
        
        # Should process at least 20 items per second
        assert items_per_second > 20, f"Too slow: {items_per_second:.1f} items/sec"
    
    def test_end_to_end_performance(self):
        """Test complete pipeline performance."""
        import time
        
        # Create small test dataset
        test_df = pd.DataFrame({
            'review_id': [f'R{i:03d}' for i in range(1, 11)],
            'platform': ['iOS'] * 10,
            'rating': [1, 5, 4, 2, 5, 1, 3, 4, 5, 2],
            'review_text': [
                'App crashes',
                'Love it',
                'Add dark mode',
                'Too slow',
                'Perfect',
                'Broken login',
                'Good app',
                'Need sync',
                'Excellent',
                'Many bugs'
            ],
            'user_name': ['User'] * 10,
            'date': ['2024-01-15'] * 10,
            'app_version': ['2.3.1'] * 10
        })
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            test_df.to_csv(f.name, index=False)
            temp_file = f.name
        
        try:
            # Initialize agents
            csv_reader = CSVReaderAgent()
            classifier = FeedbackClassifierAgent()
            bug_analyst = BugAnalysisAgent()
            feature_extractor = FeatureExtractorAgent()
            ticket_creator = TicketCreatorAgent()
            quality_critic = QualityCriticAgent()
            
            start_time = time.time()
            
            # Step 1: Read
            df = csv_reader.read_app_reviews(temp_file)
            
            # Step 2: Classify
            classified = classifier.batch_classify(df)
            
            # Step 3: Analyze
            bugs = classifier.filter_by_category(classified, 'Bug')
            for _, row in bugs.iterrows():
                bug_analyst.analyze_bug_report(row['review_text'])
            
            features = classifier.filter_by_category(classified, 'Feature Request')
            for _, row in features.iterrows():
                feature_extractor.analyze_feature_request(row['review_text'])
            
            duration = time.time() - start_time
            items_per_second = len(df) / duration
            
            # Should process at least 5 items per second end-to-end
            assert items_per_second > 5, f"Pipeline too slow: {items_per_second:.1f} items/sec"
            
        finally:
            os.unlink(temp_file)


class TestErrorHandling:
    """Tests for error handling and edge cases."""
    
    def test_malformed_csv_handling(self):
        """Test handling of malformed CSV data."""
        csv_reader = CSVReaderAgent()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("wrong,columns,here\n1,2,3\n")
            temp_file = f.name
        
        try:
            with pytest.raises(ValueError):
                csv_reader.read_app_reviews(temp_file)
        finally:
            os.unlink(temp_file)
    
    def test_empty_text_classification(self):
        """Test classification of empty text."""
        classifier = FeedbackClassifierAgent()
        
        result = classifier.classify_feedback("")
        
        assert result['category'] == 'Uncategorized'
        assert result['confidence'] == 0.0
    
    def test_none_input_handling(self):
        """Test handling of None inputs."""
        classifier = FeedbackClassifierAgent()
        
        result = classifier.classify_feedback(None)
        
        assert 'category' in result
        # Should not crash
    
    def test_missing_metadata_handling(self):
        """Test analysis with missing metadata."""
        bug_analyst = BugAnalysisAgent()
        
        # Analyze without metadata
        analysis = bug_analyst.analyze_bug_report("App crashes", metadata=None)
        
        assert 'bug_category' in analysis
        assert analysis['metadata'] == {}
    
    def test_ticket_creation_with_minimal_data(self):
        """Test ticket creation with minimal analysis data."""
        ticket_creator = TicketCreatorAgent()
        
        minimal_analysis = {
            'original_text': 'Simple bug',
            'metadata': {}
        }
        
        ticket = ticket_creator.create_ticket(minimal_analysis)
        
        assert 'ticket_id' in ticket
        assert 'category' in ticket


class TestDataValidation:
    """Tests for data validation and quality checks."""
    
    def test_csv_schema_validation(self):
        """Test CSV schema validation."""
        csv_reader = CSVReaderAgent()
        
        # Valid schema
        valid_df = pd.DataFrame({
            'review_id': ['R001'],
            'platform': ['iOS'],
            'rating': [5],
            'review_text': ['Great'],
            'user_name': ['John'],
            'date': ['2024-01-15'],
            'app_version': ['2.3.1']
        })
        
        assert csv_reader.validate_data_structure(valid_df, csv_reader.APP_REVIEW_COLUMNS)
        
        # Invalid schema
        invalid_df = pd.DataFrame({'wrong': ['data']})
        
        assert not csv_reader.validate_data_structure(invalid_df, csv_reader.APP_REVIEW_COLUMNS)
    
    def test_rating_validation(self):
        """Test rating validation in app reviews."""
        csv_reader = CSVReaderAgent()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("review_id,platform,rating,review_text,user_name,date,app_version\n")
            f.write("R001,iOS,10,Test,User,2024-01-15,2.3.1\n")  # Invalid rating
            f.write("R002,iOS,5,Test,User,2024-01-15,2.3.1\n")   # Valid
            temp_file = f.name
        
        try:
            df = csv_reader.read_app_reviews(temp_file)
            
            # Should filter out invalid rating
            assert len(df) == 1
            assert all(df['rating'].between(1, 5))
        finally:
            os.unlink(temp_file)
    
    def test_email_validation(self):
        """Test email format validation."""
        csv_reader = CSVReaderAgent()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("email_id,subject,body,sender_email,timestamp,priority\n")
            f.write('E001,Test,Body,invalid-email,2024-01-15 10:00:00,High\n')  # Invalid
            f.write('E002,Test,Body,valid@test.com,2024-01-15 10:00:00,High\n')  # Valid
            temp_file = f.name
        
        try:
            df = csv_reader.read_support_emails(temp_file)
            
            # Should filter out invalid email
            assert len(df) == 1
        finally:
            os.unlink(temp_file)
    
    def test_ticket_completeness_validation(self):
        """Test ticket completeness validation."""
        quality_critic = QualityCriticAgent()
        
        # Complete ticket
        complete_ticket = {
            'ticket_id': 'TICK-001',
            'source_id': 'R001',
            'source_type': 'app_review',
            'category': 'Bug',
            'priority': 'High',
            'title': 'Bug title',
            'description': 'Description',
            'created_timestamp': '2024-01-20 10:30:00'
        }
        
        assert quality_critic.validate_completeness(complete_ticket)
        
        # Incomplete ticket
        incomplete_ticket = {
            'ticket_id': 'TICK-002',
            'source_id': ''  # Missing
        }
        
        assert not quality_critic.validate_completeness(incomplete_ticket)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

