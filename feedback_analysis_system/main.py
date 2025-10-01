"""
Main entry point for the Feedback Analysis System.
Orchestrates all 6 agents using CrewAI framework.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd
from datetime import datetime
import json

from crewai import Crew, Task, Process
from langchain_openai import ChatOpenAI

from agents import (
    CSVReaderAgent,
    FeedbackClassifierAgent,
    BugAnalysisAgent,
    FeatureExtractorAgent,
    TicketCreatorAgent,
    QualityCriticAgent
)
from utils import Config, setup_logger

# Initialize logger
logger = setup_logger()


class FeedbackAnalysisSystem:
    """
    Main orchestrator for the feedback analysis system.
    
    Coordinates all 6 agents to process feedback and generate validated tickets.
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize the feedback analysis system.
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config = Config(config_path)
        
        # Initialize LLM
        llm_config = self.config.get_llm_config()
        self.llm = ChatOpenAI(
            model=llm_config.get('model', 'gpt-4'),
            temperature=llm_config.get('temperature', 0.3),
            api_key=llm_config.get('api_key', os.getenv('OPENAI_API_KEY'))
        )
        
        # Initialize agent wrappers (functional agents)
        self._initialize_agents()
        
        # Processing statistics
        self.processing_stats = {
            'start_time': None,
            'end_time': None,
            'duration_seconds': 0,
            'input_count': 0,
            'output_count': 0,
            'errors': []
        }
        
        logger.info("Feedback Analysis System initialized successfully")
    
    def _initialize_agents(self):
        """Initialize all agent wrappers with proper configurations."""
        # Get agent-specific configs
        classifier_config = self.config.get_agent_config('classifier')
        
        # Initialize agent wrappers (these have the actual processing logic)
        self.csv_reader_agent = CSVReaderAgent(self.llm)
        self.classifier_agent = FeedbackClassifierAgent(
            self.llm,
            confidence_threshold=classifier_config.get('confidence_threshold', 0.6)
        )
        self.bug_analyst_agent = BugAnalysisAgent(self.llm)
        self.feature_extractor_agent = FeatureExtractorAgent(self.llm)
        self.ticket_creator_agent = TicketCreatorAgent(
            self.llm,
            ticket_prefix=self.config.get('processing.ticket_prefix', 'TICK')
        )
        self.quality_critic_agent = QualityCriticAgent(
            self.llm,
            quality_threshold=self.config.get('processing.quality_threshold', 7)
        )
        
        # Create CrewAI agents for orchestration (if needed)
        self.csv_reader = self.csv_reader_agent.create_agent()
        self.classifier = self.classifier_agent.create_agent()
        self.bug_analyst = self.bug_analyst_agent.create_agent()
        self.feature_extractor = self.feature_extractor_agent.create_agent()
        self.ticket_creator = self.ticket_creator_agent.create_agent()
        self.quality_critic = self.quality_critic_agent.create_agent()
        
        logger.info("All 6 agents initialized successfully")
    
    def process_feedback(
        self, 
        input_file: str,
        file_type: str = 'auto',
        mode: str = 'batch'
    ) -> Dict[str, Any]:
        """
        Process feedback from a CSV file and generate validated tickets.
        
        Args:
            input_file: Path to input CSV file
            file_type: Type of input ('app_reviews', 'support_emails', 'auto')
            mode: Processing mode ('batch' or 'streaming')
        
        Returns:
            Dictionary with output file paths and processing statistics
        """
        self.processing_stats['start_time'] = datetime.now()
        logger.info(f"Starting feedback processing from {input_file}")
        
        try:
            # Step 1: Read and validate CSV
            logger.info("STEP 1: Reading and validating CSV data...")
            df = self._step1_read_csv(input_file, file_type)
            self.processing_stats['input_count'] = len(df)
            
            # Step 2: Classify feedback
            logger.info("STEP 2: Classifying feedback...")
            classified_df = self._step2_classify_feedback(df)
            
            # Step 3: Analyze bugs and features (parallel)
            logger.info("STEP 3: Analyzing bugs and features...")
            bug_analyses, feature_analyses = self._step3_analyze_feedback(classified_df)
            
            # Step 4: Create tickets
            logger.info("STEP 4: Creating tickets...")
            tickets = self._step4_create_tickets(bug_analyses, feature_analyses)
            
            # Step 5: Quality review
            logger.info("STEP 5: Reviewing ticket quality...")
            reviewed_tickets, quality_report = self._step5_quality_review(tickets)
            
            # Step 6: Save results
            logger.info("STEP 6: Saving results...")
            output_files = self._step6_save_results(reviewed_tickets, quality_report)
            
            # Calculate duration
            self.processing_stats['end_time'] = datetime.now()
            duration = self.processing_stats['end_time'] - self.processing_stats['start_time']
            self.processing_stats['duration_seconds'] = duration.total_seconds()
            self.processing_stats['output_count'] = len(reviewed_tickets['approved'])
            
            logger.info(f"✅ Processing complete in {duration.total_seconds():.2f}s")
            
            return {
                'success': True,
                'output_files': output_files,
                'statistics': self._generate_processing_report(classified_df, bug_analyses, feature_analyses, reviewed_tickets, quality_report),
                'duration_seconds': self.processing_stats['duration_seconds']
            }
            
        except Exception as e:
            logger.error(f"Error during processing: {str(e)}", exc_info=True)
            self.processing_stats['errors'].append(str(e))
            
            return {
                'success': False,
                'error': str(e),
                'statistics': self.processing_stats
            }
    
    def _step1_read_csv(self, input_file: str, file_type: str) -> pd.DataFrame:
        """Step 1: Read and validate CSV data."""
        # Detect file type
        if file_type == 'auto':
            # Try to detect based on file name or content
            if 'review' in input_file.lower():
                file_type = 'app_reviews'
            elif 'email' in input_file.lower() or 'support' in input_file.lower():
                file_type = 'support_emails'
            else:
                # Try app reviews first
                file_type = 'app_reviews'
        
        # Read data
        if file_type == 'app_reviews':
            df = self.csv_reader_agent.read_app_reviews(input_file)
            text_column = 'review_text'
        elif file_type == 'support_emails':
            df = self.csv_reader_agent.read_support_emails(input_file)
            text_column = 'body'
            # Add combined text column for classification
            df['review_text'] = df['subject'] + ' ' + df['body']
        else:
            raise ValueError(f"Unknown file type: {file_type}")
        
        logger.info(f"✅ Read {len(df)} valid records from {input_file}")
        return df
    
    def _step2_classify_feedback(self, df: pd.DataFrame) -> pd.DataFrame:
        """Step 2: Classify feedback into categories."""
        classified_df = self.classifier_agent.batch_classify(df, text_column='review_text')
        
        distribution = self.classifier_agent.get_category_distribution(classified_df)
        logger.info(f"✅ Classified {len(classified_df)} items: {distribution}")
        
        return classified_df
    
    def _step3_analyze_feedback(self, classified_df: pd.DataFrame) -> Tuple[List[Dict], List[Dict]]:
        """Step 3: Analyze bugs and features separately."""
        bug_analyses = []
        feature_analyses = []
        
        # Process bugs
        bugs_df = self.classifier_agent.filter_by_category(
            classified_df, 
            'Bug', 
            min_confidence=self.config.get('processing.min_confidence', 0.6)
        )
        
        for _, row in bugs_df.iterrows():
            metadata = self._extract_metadata(row)
            analysis = self.bug_analyst_agent.analyze_bug_report(
                row['review_text'],
                metadata=metadata
            )
            bug_analyses.append(analysis)
        
        # Process feature requests
        features_df = self.classifier_agent.filter_by_category(
            classified_df,
            'Feature Request',
            min_confidence=self.config.get('processing.min_confidence', 0.6)
        )
        
        for _, row in features_df.iterrows():
            metadata = self._extract_metadata(row)
            rating = row.get('rating', None)
            analysis = self.feature_extractor_agent.analyze_feature_request(
                row['review_text'],
                rating=rating,
                metadata=metadata
            )
            feature_analyses.append(analysis)
        
        logger.info(f"✅ Analyzed {len(bug_analyses)} bugs and {len(feature_analyses)} features")
        
        return bug_analyses, feature_analyses
    
    def _step4_create_tickets(
        self, 
        bug_analyses: List[Dict], 
        feature_analyses: List[Dict]
    ) -> List[Dict]:
        """Step 4: Create structured tickets."""
        tickets = []
        
        # Create bug tickets
        for analysis in bug_analyses:
            ticket = self.ticket_creator_agent.create_ticket(analysis)
            tickets.append(ticket)
        
        # Create feature tickets
        for analysis in feature_analyses:
            ticket = self.ticket_creator_agent.create_ticket(analysis)
            tickets.append(ticket)
        
        logger.info(f"✅ Created {len(tickets)} tickets")
        
        return tickets
    
    def _step5_quality_review(
        self, 
        tickets: List[Dict]
    ) -> Tuple[Dict[str, List], Dict]:
        """Step 5: Review ticket quality."""
        reviews = []
        
        for ticket in tickets:
            review = self.quality_critic_agent.review_ticket(ticket)
            reviews.append(review)
        
        # Separate tickets by status
        approved = []
        needs_review = []
        rejected = []
        
        for ticket, review in zip(tickets, reviews):
            if review['status'] == 'Approved':
                approved.append(ticket)
            elif review['status'] == 'Needs Review':
                needs_review.append(ticket)
            else:
                rejected.append(ticket)
        
        # Generate quality report
        quality_report = self.quality_critic_agent.generate_quality_report(reviews)
        
        logger.info(
            f"✅ Quality review complete: "
            f"{len(approved)} approved, {len(needs_review)} need review, {len(rejected)} rejected"
        )
        
        return {
            'approved': approved,
            'needs_review': needs_review,
            'rejected': rejected,
            'all_reviews': reviews
        }, quality_report
    
    def _step6_save_results(
        self, 
        reviewed_tickets: Dict[str, List],
        quality_report: Dict
    ) -> Dict[str, str]:
        """Step 6: Save results to files."""
        output_dir = Path(self.config.get('data.output_dir', 'data/output'))
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_files = {}
        
        # Save approved tickets
        if reviewed_tickets['approved']:
            approved_file = output_dir / 'approved_tickets.csv'
            self.ticket_creator_agent.save_tickets_to_csv(
                reviewed_tickets['approved'],
                str(approved_file)
            )
            output_files['approved'] = str(approved_file)
            logger.info(f"✅ Saved {len(reviewed_tickets['approved'])} approved tickets")
        
        # Save tickets needing review
        if reviewed_tickets['needs_review']:
            review_file = output_dir / 'tickets_needing_review.csv'
            self.ticket_creator_agent.save_tickets_to_csv(
                reviewed_tickets['needs_review'],
                str(review_file)
            )
            output_files['needs_review'] = str(review_file)
            logger.info(f"⚠️  Saved {len(reviewed_tickets['needs_review'])} tickets needing review")
        
        # Save rejected tickets (for debugging)
        if reviewed_tickets['rejected']:
            rejected_file = output_dir / 'rejected_tickets.csv'
            self.ticket_creator_agent.save_tickets_to_csv(
                reviewed_tickets['rejected'],
                str(rejected_file)
            )
            output_files['rejected'] = str(rejected_file)
            logger.info(f"❌ Saved {len(reviewed_tickets['rejected'])} rejected tickets")
        
        # Save quality report
        report_file = output_dir / 'quality_report.json'
        with open(report_file, 'w') as f:
            json.dump(quality_report, f, indent=2)
        output_files['quality_report'] = str(report_file)
        
        return output_files
    
    def _extract_metadata(self, row: pd.Series) -> Dict[str, Any]:
        """Extract metadata from DataFrame row."""
        metadata = {}
        
        # Common fields
        if 'review_id' in row:
            metadata['review_id'] = row['review_id']
        if 'email_id' in row:
            metadata['email_id'] = row['email_id']
        if 'rating' in row:
            metadata['rating'] = row['rating']
        if 'platform' in row:
            metadata['platform'] = row['platform']
        if 'user_name' in row:
            metadata['user_name'] = row['user_name']
        if 'sender_email' in row:
            metadata['sender_email'] = row['sender_email']
        
        return metadata
    
    def _generate_processing_report(
        self,
        classified_df: pd.DataFrame,
        bug_analyses: List[Dict],
        feature_analyses: List[Dict],
        reviewed_tickets: Dict,
        quality_report: Dict
    ) -> Dict[str, Any]:
        """Generate comprehensive processing report."""
        return {
            'input': {
                'total_feedback': self.processing_stats['input_count'],
                'file_processed': self.csv_reader_agent.stats['files_processed']
            },
            'classification': {
                'total_classified': len(classified_df),
                'distribution': self.classifier_agent.get_category_distribution(classified_df),
                'avg_confidence': float(classified_df['classification_confidence'].mean())
            },
            'analysis': {
                'bugs_analyzed': len(bug_analyses),
                'features_analyzed': len(feature_analyses),
                'bug_severity_distribution': self.bug_analyst_agent.stats['by_severity'],
                'feature_complexity_distribution': self.feature_extractor_agent.stats['by_complexity']
            },
            'tickets': {
                'total_created': len(reviewed_tickets['approved']) + len(reviewed_tickets['needs_review']) + len(reviewed_tickets['rejected']),
                'approved': len(reviewed_tickets['approved']),
                'needs_review': len(reviewed_tickets['needs_review']),
                'rejected': len(reviewed_tickets['rejected']),
                'approval_rate': quality_report.get('approval_rate', 0)
            },
            'quality': quality_report,
            'performance': {
                'duration_seconds': self.processing_stats['duration_seconds'],
                'items_per_second': self.processing_stats['input_count'] / max(self.processing_stats['duration_seconds'], 0.1)
            }
        }
    
    def batch_process(self, input_files: List[str], file_type: str = 'auto') -> Dict[str, Any]:
        """
        Process multiple feedback files in batch.
        
        Args:
            input_files: List of input CSV file paths
            file_type: Type of files ('app_reviews', 'support_emails', 'auto')
        
        Returns:
            Dictionary with combined results and statistics
        """
        logger.info(f"Starting batch processing of {len(input_files)} files")
        
        all_results = []
        combined_output_files = {
            'approved': [],
            'needs_review': [],
            'rejected': []
        }
        
        for idx, input_file in enumerate(input_files, 1):
            logger.info(f"Processing file {idx}/{len(input_files)}: {input_file}")
            
            try:
                result = self.process_feedback(input_file, file_type=file_type)
                all_results.append(result)
                
                # Collect output files
                if result['success']:
                    for key in ['approved', 'needs_review', 'rejected']:
                        if key in result['output_files']:
                            combined_output_files[key].append(result['output_files'][key])
                
            except Exception as e:
                logger.error(f"Error processing {input_file}: {str(e)}")
                all_results.append({
                    'success': False,
                    'error': str(e),
                    'file': input_file
                })
        
        # Generate combined report
        successful = sum(1 for r in all_results if r.get('success'))
        
        logger.info(f"Batch processing complete: {successful}/{len(input_files)} files processed successfully")
        
        return {
            'total_files': len(input_files),
            'successful': successful,
            'failed': len(input_files) - successful,
            'results': all_results,
            'output_files': combined_output_files
        }
    
    def print_processing_report(self, statistics: Dict[str, Any]):
        """
        Print human-readable processing report.
        
        Args:
            statistics: Statistics dictionary from process_feedback
        """
        print("\n" + "=" * 80)
        print("  PROCESSING REPORT")
        print("=" * 80 + "\n")
        
        # Input
        print(f"📥 Input:")
        print(f"   Total feedback: {statistics['input']['total_feedback']}")
        
        # Classification
        print(f"\n🏷️  Classification:")
        print(f"   Total classified: {statistics['classification']['total_classified']}")
        print(f"   Avg confidence: {statistics['classification']['avg_confidence']:.2f}")
        print(f"\n   Distribution:")
        for category, count in sorted(statistics['classification']['distribution'].items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"   - {category:20s}: {count}")
        
        # Analysis
        print(f"\n🔍 Analysis:")
        print(f"   Bugs analyzed: {statistics['analysis']['bugs_analyzed']}")
        print(f"   Features analyzed: {statistics['analysis']['features_analyzed']}")
        
        if statistics['analysis']['bug_severity_distribution']:
            print(f"\n   Bug Severity:")
            for severity, count in statistics['analysis']['bug_severity_distribution'].items():
                if count > 0:
                    print(f"   - {severity:10s}: {count}")
        
        # Tickets
        print(f"\n🎫 Tickets:")
        print(f"   Total created: {statistics['tickets']['total_created']}")
        print(f"   ✅ Approved: {statistics['tickets']['approved']}")
        print(f"   ⚠️  Needs review: {statistics['tickets']['needs_review']}")
        print(f"   ❌ Rejected: {statistics['tickets']['rejected']}")
        print(f"   Approval rate: {statistics['tickets']['approval_rate']:.1f}%")
        
        # Quality
        print(f"\n✨ Quality:")
        print(f"   Avg quality score: {statistics['quality']['avg_quality_score']}/10")
        
        # Performance
        print(f"\n⚡ Performance:")
        print(f"   Duration: {statistics['performance']['duration_seconds']:.2f}s")
        print(f"   Throughput: {statistics['performance']['items_per_second']:.1f} items/sec")
        
        print("\n" + "=" * 80 + "\n")


def main():
    """Main entry point for command-line execution."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Intelligent User Feedback Analysis System',
        epilog='Example: python main.py data/mock/sample_app_reviews.csv'
    )
    parser.add_argument(
        'input_file',
        help='Path to input CSV file with feedback (app reviews or support emails)'
    )
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    parser.add_argument(
        '--file-type',
        choices=['app_reviews', 'support_emails', 'auto'],
        default='auto',
        help='Type of input file (default: auto-detect)'
    )
    parser.add_argument(
        '--output-dir',
        help='Output directory for tickets (overrides config)'
    )
    parser.add_argument(
        '--mode',
        choices=['batch', 'streaming'],
        default='batch',
        help='Processing mode (default: batch)'
    )
    parser.add_argument(
        '--report',
        action='store_true',
        help='Print detailed processing report'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress detailed output'
    )
    
    args = parser.parse_args()
    
    # Print header
    if not args.quiet:
        print("\n" + "🤖" * 40)
        print(" " * 15 + "FEEDBACK ANALYSIS SYSTEM")
        print("🤖" * 40 + "\n")
    
    # Initialize system
    try:
        system = FeedbackAnalysisSystem(args.config)
        
        # Override output dir if specified
        if args.output_dir:
            system.config.set('data.output_dir', args.output_dir)
        
    except Exception as e:
        print(f"\n❌ Failed to initialize system: {str(e)}")
        sys.exit(1)
    
    # Process feedback
    try:
        if not args.quiet:
            print(f"📄 Input file: {args.input_file}")
            print(f"⚙️  File type: {args.file_type}")
            print(f"🔧 Mode: {args.mode}")
            print(f"📊 Config: {args.config}\n")
            print("Starting processing...\n")
        
        result = system.process_feedback(
            args.input_file,
            file_type=args.file_type,
            mode=args.mode
        )
        
        if result['success']:
            # Print summary
            if not args.quiet:
                print("\n✅ Processing completed successfully!")
                print(f"\n📁 Output files:")
                for key, path in result['output_files'].items():
                    print(f"   {key:15s}: {path}")
            
            # Print detailed report if requested
            if args.report:
                system.print_processing_report(result['statistics'])
            else:
                # Print brief summary
                stats = result['statistics']
                print(f"\n📊 Quick Summary:")
                print(f"   Input: {stats['input']['total_feedback']} feedback items")
                print(f"   Output: {stats['tickets']['approved']} approved tickets")
                print(f"   Duration: {stats['performance']['duration_seconds']:.2f}s")
                print(f"   Quality: {stats['quality']['avg_quality_score']}/10")
            
            print("\n✨ Done!\n")
            sys.exit(0)
        else:
            print(f"\n❌ Processing failed: {result.get('error', 'Unknown error')}")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Processing interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Fatal error during processing: {str(e)}", exc_info=True)
        print(f"\n❌ Fatal error: {str(e)}")
        print(f"\nCheck logs for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

