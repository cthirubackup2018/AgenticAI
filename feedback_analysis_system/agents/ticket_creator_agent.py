"""
Ticket Creator Agent - Generates structured tickets from analyzed feedback.
"""

import uuid
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import logging

from crewai import Agent
from langchain_openai import ChatOpenAI

# Set up logger
logger = logging.getLogger(__name__)


class TicketCreatorAgent:
    """
    CrewAI Agent for creating structured tickets from analyzed feedback.
    
    Generates tickets with proper formatting, metadata, and traceability for both
    bug reports and feature requests.
    """
    
    # Priority levels
    PRIORITY_LEVELS = ['Critical', 'High', 'Medium', 'Low']
    
    # Ticket categories
    TICKET_CATEGORIES = [
        'Bug', 'Feature Request', 'Enhancement', 'Technical Debt',
        'Documentation', 'Performance', 'Security', 'Other'
    ]
    
    # Team assignments based on category
    TEAM_ASSIGNMENTS = {
        'Crash': 'Mobile Team',
        'Performance': 'Platform Team',
        'UI/UX': 'Design Team',
        'Data Loss': 'Backend Team',
        'Login/Auth': 'Security Team',
        'Network': 'Backend Team',
        'Payment': 'Payments Team',
        'Sync': 'Backend Team',
        'Installation': 'DevOps Team',
        'Compatibility': 'QA Team',
        'UI/UX Enhancement': 'Design Team',
        'New Functionality': 'Product Team',
        'Integration': 'Platform Team',
        'Security': 'Security Team',
        'Analytics': 'Data Team',
        'Content': 'Content Team',
        'Other': 'General Team'
    }
    
    # Effort estimation based on complexity
    EFFORT_ESTIMATES = {
        'Simple': '1-2 days',
        'Medium': '3-5 days',
        'Complex': '1-2 weeks'
    }
    
    def __init__(self, llm=None, ticket_prefix: str = 'TICK'):
        """
        Initialize the Ticket Creator Agent.
        
        Args:
            llm: Language model instance (defaults to GPT-4)
            ticket_prefix: Prefix for ticket IDs (default: 'TICK')
        """
        self.llm = llm or ChatOpenAI(model="gpt-4", temperature=0.1)
        self.ticket_prefix = ticket_prefix
        self.ticket_counter = 0
        
        # Statistics
        self.stats = {
            'total_created': 0,
            'by_category': {cat: 0 for cat in self.TICKET_CATEGORIES},
            'by_priority': {pri: 0 for pri in self.PRIORITY_LEVELS},
            'by_source_type': {},
            'errors': []
        }
        
        logger.info(f"Ticket Creator Agent initialized with prefix '{ticket_prefix}'")
    
    def create_agent(self) -> Agent:
        """Create and configure the Ticket Creator Agent."""
        return Agent(
            role='Senior Project Coordinator & Ticket Specialist',
            goal='Create well-structured, actionable tickets with complete details from analyzed feedback to enable efficient development and tracking',
            backstory="""You are a senior project coordinator with over 10 years of experience in 
            agile development and issue tracking. You are an expert in creating detailed, actionable 
            tickets that developers and product teams need to work efficiently. You know exactly what 
            information to include: clear titles, detailed descriptions, acceptance criteria, priority 
            levels, technical details, and all relevant metadata. You ensure proper traceability by 
            linking tickets to original feedback sources. Your tickets are always complete, well-formatted, 
            and ready for implementation. You understand both technical requirements and business priorities, 
            enabling teams to deliver maximum value.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def generate_ticket_id(self) -> str:
        """
        Generate unique ticket ID.
        
        Returns:
            Ticket ID string (e.g., 'TICK-0001')
        """
        self.ticket_counter += 1
        return f"{self.ticket_prefix}-{self.ticket_counter:04d}"
    
    def determine_priority(self, analysis_data: Dict[str, Any]) -> str:
        """
        Determine ticket priority based on analysis data.
        
        Args:
            analysis_data: Analysis results from bug/feature agents
            
        Returns:
            Priority level string
        """
        # Check if it's a bug or feature
        if 'severity' in analysis_data:
            # Bug report - use severity
            return analysis_data['severity']
        elif 'priority_score' in analysis_data:
            # Feature request - convert score to priority
            score = analysis_data['priority_score']
            if score >= 9:
                return 'Critical'
            elif score >= 7:
                return 'High'
            elif score >= 5:
                return 'Medium'
            else:
                return 'Low'
        elif 'demand_score' in analysis_data:
            # Feature request - convert demand to priority
            score = analysis_data['demand_score']
            if score >= 9:
                return 'High'
            elif score >= 6:
                return 'Medium'
            else:
                return 'Low'
        
        # Default
        return 'Medium'
    
    def format_description(self, analysis_data: Dict[str, Any]) -> str:
        """
        Format ticket description from analysis data.
        
        Args:
            analysis_data: Analysis results
            
        Returns:
            Formatted description string
        """
        description_parts = []
        
        # Original feedback
        original_text = analysis_data.get('original_text', '')
        if original_text:
            description_parts.append("## Original Feedback")
            description_parts.append(original_text)
            description_parts.append("")
        
        # Bug-specific details
        if 'bug_category' in analysis_data:
            description_parts.append("## Bug Details")
            description_parts.append(f"**Category:** {analysis_data.get('bug_category', 'Unknown')}")
            description_parts.append(f"**Severity:** {analysis_data.get('severity', 'Unknown')}")
            description_parts.append(f"**User Impact:** {analysis_data.get('user_impact_score', 0)}/100")
            description_parts.append("")
            
            # Technical details
            tech_details = analysis_data.get('technical_details', {})
            if tech_details:
                description_parts.append("### Technical Information")
                if tech_details.get('platform'):
                    description_parts.append(f"- **Platform:** {tech_details['platform']}")
                if tech_details.get('os_version'):
                    description_parts.append(f"- **OS Version:** {tech_details['os_version']}")
                if tech_details.get('device_model'):
                    description_parts.append(f"- **Device:** {tech_details['device_model']}")
                if tech_details.get('app_version'):
                    description_parts.append(f"- **App Version:** {tech_details['app_version']}")
                if tech_details.get('error_messages'):
                    description_parts.append(f"- **Error Messages:** {', '.join(tech_details['error_messages'])}")
                if tech_details.get('affected_features'):
                    description_parts.append(f"- **Affected Features:** {', '.join(tech_details['affected_features'])}")
                description_parts.append("")
            
            # Reproduction steps
            repro_steps = analysis_data.get('reproduction_steps', [])
            if repro_steps:
                description_parts.append("### Steps to Reproduce")
                for i, step in enumerate(repro_steps, 1):
                    description_parts.append(f"{i}. {step}")
                description_parts.append("")
        
        # Feature-specific details
        if 'feature_type' in analysis_data:
            description_parts.append("## Feature Request Details")
            description_parts.append(f"**Type:** {analysis_data.get('feature_type', 'Unknown')}")
            description_parts.append(f"**Complexity:** {analysis_data.get('complexity', 'Unknown')}")
            description_parts.append(f"**Demand Score:** {analysis_data.get('demand_score', 0)}/10")
            description_parts.append(f"**Priority Score:** {analysis_data.get('priority_score', 0)}/10")
            description_parts.append("")
            
            # Feature description
            feat_desc = analysis_data.get('description', '')
            if feat_desc:
                description_parts.append("### Description")
                description_parts.append(feat_desc)
                description_parts.append("")
        
        return "\n".join(description_parts)
    
    def suggest_assignee(self, ticket_data: Dict[str, Any]) -> str:
        """
        Suggest assignee team based on ticket data.
        
        Args:
            ticket_data: Ticket data including category
            
        Returns:
            Suggested team/assignee
        """
        # Check bug category
        if 'bug_category' in ticket_data.get('analysis_data', {}):
            bug_category = ticket_data['analysis_data']['bug_category']
            return self.TEAM_ASSIGNMENTS.get(bug_category, 'General Team')
        
        # Check feature type
        if 'feature_type' in ticket_data.get('analysis_data', {}):
            feature_type = ticket_data['analysis_data']['feature_type']
            return self.TEAM_ASSIGNMENTS.get(feature_type, 'Product Team')
        
        return 'General Team'
    
    def create_ticket(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a structured ticket from analysis result.
        
        Args:
            analysis_result: Analysis from bug/feature agents
            
        Returns:
            Complete ticket dictionary
        """
        try:
            # Generate ticket ID
            ticket_id = self.generate_ticket_id()
            
            # Determine category
            if 'bug_category' in analysis_result:
                category = 'Bug'
                title_base = analysis_result.get('bug_category', 'Bug')
            elif 'feature_type' in analysis_result:
                category = 'Feature Request'
                title_base = analysis_result.get('title', 'Feature Request')
            else:
                category = 'Other'
                title_base = 'Issue'
            
            # Generate title
            title = self._generate_title(analysis_result, title_base)
            
            # Determine priority
            priority = self.determine_priority(analysis_result)
            
            # Format description
            description = self.format_description(analysis_result)
            
            # Extract technical details
            technical_details = self._extract_technical_details(analysis_result)
            
            # Create ticket
            ticket = {
                'ticket_id': ticket_id,
                'source_id': analysis_result.get('metadata', {}).get('review_id') or 
                            analysis_result.get('metadata', {}).get('email_id') or 
                            'UNKNOWN',
                'source_type': self._determine_source_type(analysis_result),
                'category': category,
                'priority': priority,
                'title': title,
                'description': description,
                'technical_details': json.dumps(technical_details),
                'assignee_suggestion': self.suggest_assignee({'analysis_data': analysis_result}),
                'labels': self._generate_labels(analysis_result),
                'created_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'estimated_effort': self._estimate_effort(analysis_result),
                'analysis_data': analysis_result  # For reference
            }
            
            # Update statistics
            self.stats['total_created'] += 1
            if category in self.stats['by_category']:
                self.stats['by_category'][category] += 1
            if priority in self.stats['by_priority']:
                self.stats['by_priority'][priority] += 1
            
            source_type = ticket['source_type']
            self.stats['by_source_type'][source_type] = self.stats['by_source_type'].get(source_type, 0) + 1
            
            logger.info(f"Created ticket {ticket_id}: {title} ({category}, {priority})")
            
            return ticket
            
        except Exception as e:
            error_msg = f"Error creating ticket: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            
            # Return minimal ticket
            return {
                'ticket_id': self.generate_ticket_id(),
                'source_id': 'ERROR',
                'source_type': 'unknown',
                'category': 'Other',
                'priority': 'Medium',
                'title': 'Error Creating Ticket',
                'description': str(e),
                'technical_details': '{}',
                'assignee_suggestion': 'General Team',
                'labels': 'error',
                'created_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'estimated_effort': 'Unknown',
                'error': str(e)
            }
    
    def _generate_title(self, analysis_result: Dict[str, Any], title_base: str) -> str:
        """Generate clear, actionable title."""
        # For bugs
        if 'bug_category' in analysis_result:
            category = analysis_result.get('bug_category', 'Bug')
            severity = analysis_result.get('severity', '')
            
            # Try to extract key info from original text
            original = analysis_result.get('original_text', '')
            if original:
                # Get first sentence
                first_sentence = original.split('.')[0].strip()
                if len(first_sentence) < 80:
                    return f"[{severity}] {category}: {first_sentence}"
            
            return f"[{severity}] {category} Issue"
        
        # For features
        if 'title' in analysis_result:
            return f"Feature: {analysis_result['title']}"
        
        return "Ticket"
    
    def _extract_technical_details(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract technical details for JSON storage."""
        details = {}
        
        # Bug technical details
        if 'technical_details' in analysis_result:
            tech = analysis_result['technical_details']
            details.update({
                'platform': tech.get('platform'),
                'os_version': tech.get('os_version'),
                'device_model': tech.get('device_model'),
                'app_version': tech.get('app_version'),
                'error_messages': tech.get('error_messages', []),
                'affected_features': tech.get('affected_features', [])
            })
        
        # Bug analysis data
        if 'bug_category' in analysis_result:
            details['bug_category'] = analysis_result.get('bug_category')
            details['severity'] = analysis_result.get('severity')
            details['user_impact_score'] = analysis_result.get('user_impact_score')
            details['has_reproduction_steps'] = analysis_result.get('has_reproduction_steps', False)
        
        # Feature analysis data
        if 'feature_type' in analysis_result:
            details['feature_type'] = analysis_result.get('feature_type')
            details['complexity'] = analysis_result.get('complexity')
            details['demand_score'] = analysis_result.get('demand_score')
            details['priority_score'] = analysis_result.get('priority_score')
        
        return details
    
    def _determine_source_type(self, analysis_result: Dict[str, Any]) -> str:
        """Determine source type from metadata."""
        metadata = analysis_result.get('metadata', {})
        
        if 'review_id' in metadata or 'rating' in metadata:
            return 'app_review'
        elif 'email_id' in metadata or 'sender_email' in metadata:
            return 'support_email'
        
        return 'unknown'
    
    def _generate_labels(self, analysis_result: Dict[str, Any]) -> str:
        """Generate labels/tags for the ticket."""
        labels = []
        
        # Bug labels
        if 'bug_category' in analysis_result:
            labels.append(f"bug:{analysis_result['bug_category'].lower()}")
            labels.append(f"severity:{analysis_result.get('severity', 'medium').lower()}")
            
            tech_details = analysis_result.get('technical_details', {})
            if tech_details.get('platform'):
                labels.append(f"platform:{tech_details['platform'].lower()}")
        
        # Feature labels
        if 'feature_type' in analysis_result:
            labels.append(f"feature:{analysis_result['feature_type'].lower().replace('/', '-')}")
            labels.append(f"complexity:{analysis_result.get('complexity', 'medium').lower()}")
        
        return ', '.join(labels)
    
    def _estimate_effort(self, analysis_result: Dict[str, Any]) -> str:
        """Estimate effort based on complexity."""
        # For bugs - use severity
        if 'severity' in analysis_result:
            severity = analysis_result['severity']
            if severity == 'Critical':
                return '1-2 days (urgent)'
            elif severity == 'High':
                return '2-3 days'
            elif severity == 'Medium':
                return '3-5 days'
            else:
                return '1-2 days'
        
        # For features - use complexity
        if 'complexity' in analysis_result:
            complexity = analysis_result['complexity']
            return self.EFFORT_ESTIMATES.get(complexity, '3-5 days')
        
        return 'To be estimated'
    
    def save_tickets_to_csv(
        self, 
        tickets_list: List[Dict[str, Any]], 
        filename: str = 'generated_tickets.csv'
    ) -> bool:
        """
        Save tickets to CSV file.
        
        Args:
            tickets_list: List of ticket dictionaries
            filename: Output filename
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Prepare DataFrame
            df_tickets = []
            
            for ticket in tickets_list:
                # Remove analysis_data for CSV export (too complex)
                ticket_export = {k: v for k, v in ticket.items() if k != 'analysis_data'}
                df_tickets.append(ticket_export)
            
            # Create DataFrame
            df = pd.DataFrame(df_tickets)
            
            # Ensure column order
            columns = [
                'ticket_id', 'source_id', 'source_type', 'category', 'priority',
                'title', 'description', 'technical_details', 'assignee_suggestion',
                'labels', 'created_timestamp', 'estimated_effort'
            ]
            
            # Add any missing columns
            for col in df.columns:
                if col not in columns:
                    columns.append(col)
            
            # Reorder and save
            df = df[[col for col in columns if col in df.columns]]
            df.to_csv(filename, index=False)
            
            logger.info(f"Saved {len(tickets_list)} tickets to {filename}")
            return True
            
        except Exception as e:
            error_msg = f"Error saving tickets to CSV: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get ticket creation statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = self.stats['total_created']
        
        return {
            'total_created': total,
            'by_category': self.stats['by_category'].copy(),
            'by_priority': self.stats['by_priority'].copy(),
            'by_source_type': self.stats['by_source_type'].copy(),
            'category_percentages': {
                cat: (count / total * 100) if total > 0 else 0
                for cat, count in self.stats['by_category'].items()
            },
            'priority_percentages': {
                pri: (count / total * 100) if total > 0 else 0
                for pri, count in self.stats['by_priority'].items()
            },
            'errors': self.stats['errors'].copy()
        }
    
    def reset_stats(self) -> None:
        """Reset ticket creation statistics."""
        self.stats = {
            'total_created': 0,
            'by_category': {cat: 0 for cat in self.TICKET_CATEGORIES},
            'by_priority': {pri: 0 for pri in self.PRIORITY_LEVELS},
            'by_source_type': {},
            'errors': []
        }
        self.ticket_counter = 0
        logger.info("Statistics reset")

