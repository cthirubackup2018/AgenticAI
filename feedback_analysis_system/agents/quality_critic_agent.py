"""
Quality Critic Agent - Reviews and validates ticket quality and completeness.
"""

import re
import json
from typing import Dict, List, Optional, Any, Tuple
from difflib import SequenceMatcher
from collections import Counter
import logging

from crewai import Agent
from langchain_openai import ChatOpenAI

# Set up logger
logger = logging.getLogger(__name__)


class QualityCriticAgent:
    """
    CrewAI Agent for quality assurance of generated tickets.
    
    Reviews tickets for completeness, accuracy, clarity, and provides
    improvement suggestions.
    """
    
    # Required ticket fields
    REQUIRED_FIELDS = [
        'ticket_id', 'source_id', 'source_type', 'category', 'priority',
        'title', 'description', 'created_timestamp'
    ]
    
    # Quality thresholds
    QUALITY_THRESHOLDS = {
        'min_title_length': 10,
        'max_title_length': 100,
        'min_description_length': 50,
        'min_description_score': 6,
        'duplicate_similarity_threshold': 0.85
    }
    
    # Priority-severity alignment rules
    PRIORITY_SEVERITY_MAP = {
        'Critical': ['Critical'],
        'High': ['High', 'Critical'],
        'Medium': ['Medium', 'High'],
        'Low': ['Low', 'Medium']
    }
    
    def __init__(self, llm=None, quality_threshold: int = 7):
        """
        Initialize the Quality Critic Agent.
        
        Args:
            llm: Language model instance (defaults to GPT-4)
            quality_threshold: Minimum quality score (1-10) for auto-approval
        """
        self.llm = llm or ChatOpenAI(model="gpt-4", temperature=0.2)
        self.quality_threshold = quality_threshold
        
        # Statistics
        self.stats = {
            'total_reviewed': 0,
            'passed': 0,
            'failed': 0,
            'needs_review': 0,
            'avg_quality_score': 0.0,
            'total_quality_score': 0,
            'issues_found': Counter(),
            'errors': []
        }
        
        logger.info(f"Quality Critic Agent initialized with threshold {quality_threshold}")
    
    def create_agent(self) -> Agent:
        """Create and configure the Quality Critic Agent."""
        return Agent(
            role='Senior Quality Assurance Specialist & Ticket Reviewer',
            goal='Review and validate tickets for completeness, accuracy, clarity, and actionability to ensure high-quality deliverables for development teams',
            backstory="""You are a senior quality assurance specialist with over 15 years of 
            experience in software development and project management. You have a meticulous eye 
            for detail and are expert at reviewing tickets, documentation, and requirements. You 
            understand what makes a ticket actionable and complete. You check for completeness of 
            required fields, clarity of descriptions, proper categorization, appropriate priority 
            levels, and alignment between different fields. You identify missing information, 
            ambiguities, and potential issues before tickets reach development teams. You provide 
            constructive, specific feedback to improve ticket quality. Your reviews ensure that 
            development teams have everything they need to work efficiently.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )
    
    def validate_completeness(self, ticket: Dict[str, Any]) -> bool:
        """
        Validate that ticket has all required fields.
        
        Args:
            ticket: Ticket dictionary
            
        Returns:
            True if complete, False otherwise
        """
        missing_fields = []
        
        for field in self.REQUIRED_FIELDS:
            if field not in ticket or ticket[field] is None or ticket[field] == '':
                missing_fields.append(field)
        
        if missing_fields:
            logger.warning(f"Ticket {ticket.get('ticket_id', 'UNKNOWN')} missing fields: {missing_fields}")
            return False
        
        return True
    
    def assess_description_quality(self, description: str) -> int:
        """
        Assess description quality score (1-10).
        
        Args:
            description: Ticket description text
            
        Returns:
            Quality score from 1 to 10
        """
        if not description:
            return 0
        
        score = 5  # Base score
        
        # Length check
        if len(description) < self.QUALITY_THRESHOLDS['min_description_length']:
            score -= 2
        elif len(description) > 200:
            score += 1
        
        # Structure check (markdown formatting)
        if '##' in description:
            score += 1  # Has section headers
        if '**' in description:
            score += 0.5  # Has bold text
        if re.search(r'\d+\.', description):
            score += 0.5  # Has numbered lists
        
        # Content quality checks
        # Has technical information
        if re.search(r'(platform|version|error|device)', description, re.IGNORECASE):
            score += 1
        
        # Has steps or details
        if 'steps' in description.lower() or 'reproduce' in description.lower():
            score += 1
        
        # Not too vague
        vague_words = ['issue', 'problem', 'thing', 'stuff']
        vague_count = sum(1 for word in vague_words if word in description.lower())
        if vague_count > 3:
            score -= 1
        
        # Has original feedback
        if 'original feedback' in description.lower():
            score += 0.5
        
        # Completeness - has multiple sections
        sections = description.count('##')
        if sections >= 2:
            score += 1
        
        # Clamp to 1-10
        return max(1, min(int(score), 10))
    
    def check_priority_alignment(self, ticket: Dict[str, Any]) -> bool:
        """
        Check if priority aligns with severity/analysis.
        
        Args:
            ticket: Ticket dictionary
            
        Returns:
            True if aligned, False if misaligned
        """
        priority = ticket.get('priority', 'Medium')
        
        # Parse technical details
        tech_details_str = ticket.get('technical_details', '{}')
        try:
            tech_details = json.loads(tech_details_str) if isinstance(tech_details_str, str) else tech_details_str
        except:
            tech_details = {}
        
        # Check bug severity alignment
        if ticket.get('category') == 'Bug':
            severity = tech_details.get('severity')
            if severity:
                # Check if priority matches severity
                expected_priorities = self.PRIORITY_SEVERITY_MAP.get(priority, [])
                if severity not in expected_priorities and priority != severity:
                    logger.warning(f"Priority-Severity misalignment: Priority={priority}, Severity={severity}")
                    return False
        
        # Check feature priority alignment
        if ticket.get('category') == 'Feature Request':
            priority_score = tech_details.get('priority_score', 0)
            
            # Validate alignment
            if priority == 'Critical' and priority_score < 9:
                return False
            if priority == 'High' and priority_score < 7:
                return False
            if priority == 'Low' and priority_score > 7:
                return False
        
        return True
    
    def detect_duplicates(
        self, 
        ticket: Dict[str, Any], 
        existing_tickets: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Detect potential duplicate tickets.
        
        Args:
            ticket: Ticket to check
            existing_tickets: List of existing tickets
            
        Returns:
            List of duplicate ticket IDs
        """
        duplicates = []
        ticket_title = ticket.get('title', '')
        ticket_desc = ticket.get('description', '')
        
        for existing in existing_tickets:
            # Skip self
            if existing.get('ticket_id') == ticket.get('ticket_id'):
                continue
            
            # Compare titles
            title_similarity = self._calculate_similarity(
                ticket_title, 
                existing.get('title', '')
            )
            
            # Compare descriptions
            desc_similarity = self._calculate_similarity(
                ticket_desc[:500],  # First 500 chars
                existing.get('description', '')[:500]
            )
            
            # If very similar, mark as duplicate
            threshold = self.QUALITY_THRESHOLDS['duplicate_similarity_threshold']
            if title_similarity > threshold or desc_similarity > threshold:
                duplicates.append(existing.get('ticket_id', 'UNKNOWN'))
                logger.warning(
                    f"Potential duplicate: {ticket.get('ticket_id')} ≈ {existing.get('ticket_id')} "
                    f"(title: {title_similarity:.2f}, desc: {desc_similarity:.2f})"
                )
        
        return duplicates
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts."""
        if not text1 or not text2:
            return 0.0
        
        # Normalize
        text1_clean = re.sub(r'\W+', ' ', text1.lower()).strip()
        text2_clean = re.sub(r'\W+', ' ', text2.lower()).strip()
        
        return SequenceMatcher(None, text1_clean, text2_clean).ratio()
    
    def suggest_improvements(self, ticket: Dict[str, Any]) -> List[str]:
        """
        Suggest improvements for ticket.
        
        Args:
            ticket: Ticket dictionary
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Title checks
        title = ticket.get('title', '')
        if len(title) < self.QUALITY_THRESHOLDS['min_title_length']:
            suggestions.append(f"Title too short ({len(title)} chars). Make it more descriptive (min {self.QUALITY_THRESHOLDS['min_title_length']} chars).")
        if len(title) > self.QUALITY_THRESHOLDS['max_title_length']:
            suggestions.append(f"Title too long ({len(title)} chars). Keep under {self.QUALITY_THRESHOLDS['max_title_length']} chars.")
        if not title[0].isupper() if title else False:
            suggestions.append("Title should start with uppercase letter.")
        
        # Description checks
        description = ticket.get('description', '')
        desc_score = self.assess_description_quality(description)
        
        if desc_score < self.QUALITY_THRESHOLDS['min_description_score']:
            suggestions.append(f"Description quality low (score: {desc_score}/10). Add more details, technical info, or reproduction steps.")
        
        if len(description) < self.QUALITY_THRESHOLDS['min_description_length']:
            suggestions.append(f"Description too brief ({len(description)} chars). Add more context.")
        
        if '##' not in description:
            suggestions.append("Add section headers (##) for better organization.")
        
        # Category-specific checks
        category = ticket.get('category', '')
        
        if category == 'Bug':
            if 'steps to reproduce' not in description.lower():
                suggestions.append("Bug tickets should include reproduction steps.")
            if 'technical' not in description.lower():
                suggestions.append("Bug tickets should include technical information.")
        
        if category == 'Feature Request':
            if 'description' not in description.lower() and 'details' not in description.lower():
                suggestions.append("Feature tickets should include detailed description.")
        
        # Priority checks
        priority = ticket.get('priority', '')
        if priority == 'Critical':
            if 'critical' not in description.lower() and 'urgent' not in description.lower():
                suggestions.append("Critical priority should be justified in description.")
        
        # Technical details check
        tech_details_str = ticket.get('technical_details', '{}')
        try:
            tech_details = json.loads(tech_details_str) if isinstance(tech_details_str, str) else tech_details_str
            if not tech_details or tech_details == {}:
                suggestions.append("Add technical details for better context.")
        except:
            suggestions.append("Technical details field has invalid JSON format.")
        
        # Assignee check
        if not ticket.get('assignee_suggestion') or ticket.get('assignee_suggestion') == 'General Team':
            suggestions.append("Specify a more specific team assignment.")
        
        return suggestions
    
    def review_ticket(self, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive ticket review.
        
        Args:
            ticket_data: Ticket to review
            
        Returns:
            Review result dictionary with quality score and feedback
        """
        try:
            ticket_id = ticket_data.get('ticket_id', 'UNKNOWN')
            
            # Validate completeness
            is_complete = self.validate_completeness(ticket_data)
            
            # Assess description quality
            description_score = self.assess_description_quality(ticket_data.get('description', ''))
            
            # Check priority alignment
            priority_aligned = self.check_priority_alignment(ticket_data)
            
            # Get improvement suggestions
            improvements = self.suggest_improvements(ticket_data)
            
            # Calculate overall quality score (1-10)
            quality_score = self._calculate_quality_score(
                is_complete,
                description_score,
                priority_aligned,
                len(improvements)
            )
            
            # Determine status
            if quality_score >= self.quality_threshold:
                status = 'Approved'
            elif quality_score >= 5:
                status = 'Needs Review'
            else:
                status = 'Rejected'
            
            # Track issues
            if not is_complete:
                self.stats['issues_found']['incomplete'] += 1
            if not priority_aligned:
                self.stats['issues_found']['priority_misalignment'] += 1
            if description_score < 6:
                self.stats['issues_found']['poor_description'] += 1
            
            # Compile review
            review = {
                'ticket_id': ticket_id,
                'quality_score': quality_score,
                'status': status,
                'is_complete': is_complete,
                'description_score': description_score,
                'priority_aligned': priority_aligned,
                'improvements_needed': len(improvements),
                'suggestions': improvements,
                'needs_human_review': status != 'Approved',
                'reviewed_timestamp': None  # Can add if needed
            }
            
            # Update statistics
            self.stats['total_reviewed'] += 1
            self.stats['total_quality_score'] += quality_score
            self.stats['avg_quality_score'] = (
                self.stats['total_quality_score'] / self.stats['total_reviewed']
            )
            
            if status == 'Approved':
                self.stats['passed'] += 1
            elif status == 'Needs Review':
                self.stats['needs_review'] += 1
            else:
                self.stats['failed'] += 1
            
            logger.info(f"Reviewed ticket {ticket_id}: {status} (score: {quality_score}/10)")
            
            return review
            
        except Exception as e:
            error_msg = f"Error reviewing ticket: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            
            return {
                'ticket_id': ticket_data.get('ticket_id', 'UNKNOWN'),
                'quality_score': 0,
                'status': 'Error',
                'is_complete': False,
                'description_score': 0,
                'priority_aligned': False,
                'improvements_needed': 0,
                'suggestions': [f"Review failed: {str(e)}"],
                'needs_human_review': True,
                'error': str(e)
            }
    
    def _calculate_quality_score(
        self,
        is_complete: bool,
        description_score: int,
        priority_aligned: bool,
        improvement_count: int
    ) -> int:
        """Calculate overall quality score."""
        score = 0
        
        # Completeness (0-3 points)
        if is_complete:
            score += 3
        
        # Description quality (0-4 points)
        # Map description score (1-10) to 0-4
        score += min(description_score * 0.4, 4)
        
        # Priority alignment (0-2 points)
        if priority_aligned:
            score += 2
        
        # Improvement count penalty (0-1 points deduction)
        if improvement_count == 0:
            score += 1
        elif improvement_count <= 2:
            score += 0.5
        # More improvements needed = no bonus
        
        # Clamp to 1-10
        return max(1, min(int(score), 10))
    
    def generate_quality_report(
        self, 
        reviewed_tickets: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate quality report for reviewed tickets.
        
        Args:
            reviewed_tickets: List of review results
            
        Returns:
            Quality report dictionary
        """
        if not reviewed_tickets:
            return {
                'total_tickets': 0,
                'message': 'No tickets reviewed'
            }
        
        # Calculate statistics
        total = len(reviewed_tickets)
        approved = sum(1 for r in reviewed_tickets if r.get('status') == 'Approved')
        needs_review = sum(1 for r in reviewed_tickets if r.get('status') == 'Needs Review')
        rejected = sum(1 for r in reviewed_tickets if r.get('status') == 'Rejected')
        
        quality_scores = [r.get('quality_score', 0) for r in reviewed_tickets]
        avg_quality = sum(quality_scores) / total if total > 0 else 0
        
        # Collect all issues
        all_issues = []
        for review in reviewed_tickets:
            if review.get('suggestions'):
                all_issues.extend(review['suggestions'])
        
        # Count issue types
        issue_types = Counter()
        for issue in all_issues:
            if 'title' in issue.lower():
                issue_types['Title Issues'] += 1
            elif 'description' in issue.lower():
                issue_types['Description Issues'] += 1
            elif 'priority' in issue.lower():
                issue_types['Priority Issues'] += 1
            elif 'technical' in issue.lower():
                issue_types['Technical Details Issues'] += 1
            elif 'duplicate' in issue.lower():
                issue_types['Potential Duplicates'] += 1
            else:
                issue_types['Other Issues'] += 1
        
        # Find top issues
        top_issues = issue_types.most_common(5)
        
        report = {
            'total_tickets': total,
            'approved': approved,
            'needs_review': needs_review,
            'rejected': rejected,
            'approval_rate': (approved / total * 100) if total > 0 else 0,
            'avg_quality_score': round(avg_quality, 2),
            'min_quality_score': min(quality_scores) if quality_scores else 0,
            'max_quality_score': max(quality_scores) if quality_scores else 0,
            'total_issues': len(all_issues),
            'top_issues': dict(top_issues),
            'quality_distribution': {
                'Excellent (9-10)': sum(1 for s in quality_scores if s >= 9),
                'Good (7-8)': sum(1 for s in quality_scores if 7 <= s < 9),
                'Fair (5-6)': sum(1 for s in quality_scores if 5 <= s < 7),
                'Poor (<5)': sum(1 for s in quality_scores if s < 5)
            }
        }
        
        logger.info(f"Generated quality report: {approved}/{total} approved ({report['approval_rate']:.1f}%)")
        
        return report
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get quality review statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = self.stats['total_reviewed']
        
        return {
            'total_reviewed': total,
            'passed': self.stats['passed'],
            'failed': self.stats['failed'],
            'needs_review': self.stats['needs_review'],
            'approval_rate': (self.stats['passed'] / total * 100) if total > 0 else 0,
            'avg_quality_score': round(self.stats['avg_quality_score'], 2),
            'issues_found': dict(self.stats['issues_found']),
            'errors': self.stats['errors'].copy()
        }
    
    def reset_stats(self) -> None:
        """Reset review statistics."""
        self.stats = {
            'total_reviewed': 0,
            'passed': 0,
            'failed': 0,
            'needs_review': 0,
            'avg_quality_score': 0.0,
            'total_quality_score': 0,
            'issues_found': Counter(),
            'errors': []
        }
        logger.info("Statistics reset")

