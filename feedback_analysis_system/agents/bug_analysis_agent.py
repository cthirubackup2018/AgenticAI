"""
Bug Analysis Agent - Extracts technical details and assesses severity from bug reports.
"""

import re
from typing import Dict, List, Optional, Any, Tuple
from collections import Counter
import logging

from crewai import Agent
from langchain_openai import ChatOpenAI

# Set up logger
logger = logging.getLogger(__name__)


class BugAnalysisAgent:
    """
    CrewAI Agent for analyzing bug reports and extracting technical details.
    
    Extracts device info, reproduction steps, severity, app version, and categorizes bugs.
    """
    
    # Bug severity levels
    SEVERITY_LEVELS = ['Critical', 'High', 'Medium', 'Low']
    
    # Bug categories
    BUG_CATEGORIES = [
        'Crash', 'Performance', 'UI/UX', 'Data Loss', 'Login/Auth',
        'Network', 'Payment', 'Sync', 'Installation', 'Compatibility', 'Other'
    ]
    
    # Platform/Device patterns
    PLATFORM_PATTERNS = {
        'ios': r'\b(ios|iphone|ipad|ipod)\s*(\d+(?:\.\d+)?)?',
        'android': r'\b(android)\s*(\d+(?:\.\d+)?)?',
        'device_models': r'\b(iphone\s*(?:\d+|x[rs]?|se|pro|plus|mini)|galaxy\s*\w+|pixel\s*\d+|oneplus\s*\d+)',
    }
    
    # Version patterns
    VERSION_PATTERNS = {
        'app_version': r'(?:version|v\.?|ver\.?)\s*(\d+\.\d+(?:\.\d+)?)',
        'os_version': r'(?:ios|android)\s*(\d+(?:\.\d+)?)',
    }
    
    # Bug type patterns
    BUG_TYPE_PATTERNS = {
        'Crash': {
            'keywords': ['crash', 'crashed', 'crashes', 'crashing', 'force close', 'force closed', 'freeze', 'frozen', 'hang'],
            'patterns': [r'\bcrash', r'\bfreez', r'force\s+clos', r'\bhang']
        },
        'Performance': {
            'keywords': ['slow', 'lag', 'lagging', 'sluggish', 'performance', 'loading', 'timeout', 'stuck'],
            'patterns': [r'\bslow', r'\blag', r'takes?\s+(too\s+)?long', r'performance']
        },
        'UI/UX': {
            'keywords': ['button', 'display', 'ui', 'interface', 'layout', 'design', 'overlap', 'alignment', 'missing', 'visual'],
            'patterns': [r'\bui\b', r'\bux\b', r'display\s+issue', r'button.*work', r'overlap']
        },
        'Data Loss': {
            'keywords': ['lost', 'deleted', 'missing', 'disappeared', 'corrupted', 'data loss', 'restore'],
            'patterns': [r'\blost\s+(data|files?|progress)', r'disappear', r'corrupt', r'data\s+loss']
        },
        'Login/Auth': {
            'keywords': ['login', 'log in', 'sign in', 'signin', 'authenticate', 'password', 'credentials', 'logout'],
            'patterns': [r'log\s*in', r'sign\s*in', r'auth', r'password', r'credential']
        },
        'Network': {
            'keywords': ['network', 'connection', 'offline', 'internet', 'wifi', 'connectivity', 'server', 'timeout'],
            'patterns': [r'network', r'connect', r'offline', r'server\s+(error|down)', r'timeout']
        },
        'Payment': {
            'keywords': ['payment', 'purchase', 'billing', 'charge', 'transaction', 'refund', 'checkout'],
            'patterns': [r'payment', r'purchas', r'billing', r'transaction', r'checkout']
        },
        'Sync': {
            'keywords': ['sync', 'synchronize', 'synchronization', 'backup', 'cloud'],
            'patterns': [r'\bsync', r'synchron', r'backup', r'cloud']
        },
        'Installation': {
            'keywords': ['install', 'installation', 'update', 'upgrade', 'download'],
            'patterns': [r'install', r'update', r'upgrade', r'download']
        },
        'Compatibility': {
            'keywords': ['compatible', 'compatibility', 'support', 'device', 'version'],
            'patterns': [r'compat', r'not\s+support', r'device.*work', r'version.*work']
        }
    }
    
    # Severity indicators
    SEVERITY_INDICATORS = {
        'Critical': {
            'keywords': ['critical', 'urgent', 'data loss', 'lost all', 'cant use', 'unusable', 'completely broken'],
            'patterns': [r'critical', r'urgent', r'data\s+loss', r'lost\s+all', r'can.*t\s+use', r'unusable']
        },
        'High': {
            'keywords': ['crash', 'broken', 'major', 'important', 'serious', 'severe'],
            'patterns': [r'\bcrash', r'\bbroken', r'\bmajor', r'serious', r'severe']
        },
        'Medium': {
            'keywords': ['issue', 'problem', 'bug', 'annoying', 'inconvenient'],
            'patterns': [r'\bissue', r'\bproblem', r'\bbug', r'annoy', r'inconvenient']
        },
        'Low': {
            'keywords': ['minor', 'small', 'cosmetic', 'typo', 'visual'],
            'patterns': [r'\bminor', r'\bsmall', r'cosmetic', r'typo', r'visual']
        }
    }
    
    def __init__(self, llm=None):
        """
        Initialize the Bug Analysis Agent.
        
        Args:
            llm: Language model instance (defaults to GPT-4)
        """
        self.llm = llm or ChatOpenAI(model="gpt-4", temperature=0.2)
        
        # Statistics
        self.stats = {
            'total_analyzed': 0,
            'by_severity': {sev: 0 for sev in self.SEVERITY_LEVELS},
            'by_category': {cat: 0 for cat in self.BUG_CATEGORIES},
            'with_reproduction_steps': 0,
            'with_device_info': 0,
            'errors': []
        }
        
        logger.info("Bug Analysis Agent initialized")
    
    def create_agent(self) -> Agent:
        """Create and configure the Bug Analysis Agent."""
        return Agent(
            role='Senior Bug Analyst & QA Engineer',
            goal='Analyze bug reports to extract technical details, severity, impact, reproduction steps, and provide actionable insights for the development team',
            backstory="""You are a senior QA engineer with over 10 years of experience in 
            software testing and bug analysis. You have deep technical expertise in identifying 
            root causes, extracting critical information from bug reports, and determining severity 
            levels based on user impact and business criticality. You excel at analyzing both 
            technical and non-technical bug descriptions, extracting device information, app versions, 
            and reproduction steps. You can assess the severity of issues ranging from critical 
            data loss to minor UI glitches. Your analysis helps development teams prioritize and 
            fix bugs efficiently.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def extract_technical_details(self, text: str) -> Dict[str, Any]:
        """
        Extract technical details from bug report text.
        
        Args:
            text: Bug report text
            
        Returns:
            Dictionary with extracted technical details
        """
        text_lower = text.lower()
        
        details = {
            'platform': None,
            'os_version': None,
            'device_model': None,
            'app_version': None,
            'error_messages': [],
            'affected_features': []
        }
        
        # Extract platform (iOS/Android)
        ios_match = re.search(self.PLATFORM_PATTERNS['ios'], text_lower)
        android_match = re.search(self.PLATFORM_PATTERNS['android'], text_lower)
        
        if ios_match:
            details['platform'] = 'iOS'
            if ios_match.group(2):
                details['os_version'] = ios_match.group(2)
        elif android_match:
            details['platform'] = 'Android'
            if android_match.group(2):
                details['os_version'] = android_match.group(2)
        
        # Extract device model
        device_match = re.search(self.PLATFORM_PATTERNS['device_models'], text_lower)
        if device_match:
            details['device_model'] = device_match.group(0).title()
        
        # Extract app version
        app_version_match = re.search(self.VERSION_PATTERNS['app_version'], text_lower)
        if app_version_match:
            details['app_version'] = app_version_match.group(1)
        
        # Extract error messages (text in quotes or after "error:")
        error_patterns = [
            r'"([^"]+)"',
            r"'([^']+)'",
            r'error[:\s]+([^\n\.]+)',
            r'message[:\s]+([^\n\.]+)'
        ]
        
        for pattern in error_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            details['error_messages'].extend(matches)
        
        # Extract affected features (common app features mentioned)
        feature_keywords = ['login', 'signup', 'search', 'payment', 'checkout', 'profile', 
                          'settings', 'dashboard', 'home', 'upload', 'download', 'sync']
        
        for keyword in feature_keywords:
            if keyword in text_lower:
                details['affected_features'].append(keyword.title())
        
        return details
    
    def extract_reproduction_steps(self, text: str) -> List[str]:
        """
        Extract reproduction steps from bug report.
        
        Args:
            text: Bug report text
            
        Returns:
            List of reproduction steps
        """
        steps = []
        
        # Look for numbered steps
        numbered_pattern = r'(?:^|\n)\s*(\d+)[.)\s]+(.+?)(?=\n\s*\d+[.)\s]|\n\n|$)'
        numbered_matches = re.findall(numbered_pattern, text, re.MULTILINE)
        
        if numbered_matches:
            steps = [match[1].strip() for match in numbered_matches]
        else:
            # Look for bullet points or dashes
            bullet_pattern = r'(?:^|\n)\s*[-•*]\s*(.+?)(?=\n\s*[-•*]|\n\n|$)'
            bullet_matches = re.findall(bullet_pattern, text, re.MULTILINE)
            
            if bullet_matches:
                steps = [match.strip() for match in bullet_matches]
            else:
                # Look for "steps to reproduce" section
                steps_section = re.search(
                    r'(?:steps?\s+to\s+reproduce|how\s+to\s+reproduce|reproduction\s+steps?)[:\s]+(.+?)(?=\n\n|$)',
                    text,
                    re.IGNORECASE | re.DOTALL
                )
                
                if steps_section:
                    # Split by sentences or newlines
                    section_text = steps_section.group(1)
                    steps = [s.strip() for s in re.split(r'[.\n]+', section_text) if s.strip()]
        
        return steps[:10]  # Limit to 10 steps
    
    def identify_bug_category(self, text: str) -> str:
        """
        Identify the bug category based on text content.
        
        Args:
            text: Bug report text
            
        Returns:
            Bug category string
        """
        text_lower = text.lower()
        scores = {}
        
        for category, patterns in self.BUG_TYPE_PATTERNS.items():
            score = 0
            
            # Check keywords
            keywords = patterns.get('keywords', [])
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            
            # Check regex patterns
            regex_patterns = patterns.get('patterns', [])
            for pattern in regex_patterns:
                if re.search(pattern, text_lower):
                    score += 2  # Patterns are weighted higher
            
            scores[category] = score
        
        # Get category with highest score
        if max(scores.values()) > 0:
            return max(scores.items(), key=lambda x: x[1])[0]
        
        return 'Other'
    
    def assess_severity(self, bug_details: Dict[str, Any]) -> str:
        """
        Assess bug severity based on extracted details.
        
        Args:
            bug_details: Dictionary with bug details
            
        Returns:
            Severity level (Critical/High/Medium/Low)
        """
        text = bug_details.get('text', '').lower()
        category = bug_details.get('category', 'Other')
        has_error_msg = len(bug_details.get('technical_details', {}).get('error_messages', [])) > 0
        
        severity_scores = {sev: 0 for sev in self.SEVERITY_LEVELS}
        
        # Score based on keywords and patterns
        for severity, indicators in self.SEVERITY_INDICATORS.items():
            keywords = indicators.get('keywords', [])
            patterns = indicators.get('patterns', [])
            
            # Keyword matches
            for keyword in keywords:
                if keyword in text:
                    severity_scores[severity] += 1
            
            # Pattern matches
            for pattern in patterns:
                if re.search(pattern, text):
                    severity_scores[severity] += 2
        
        # Category-based severity adjustment
        critical_categories = ['Crash', 'Data Loss', 'Payment', 'Login/Auth']
        high_categories = ['Performance', 'Network', 'Sync']
        
        if category in critical_categories:
            severity_scores['Critical'] += 3
            severity_scores['High'] += 1
        elif category in high_categories:
            severity_scores['High'] += 2
            severity_scores['Medium'] += 1
        
        # Error message presence increases severity
        if has_error_msg:
            severity_scores['High'] += 1
            severity_scores['Critical'] += 1
        
        # Determine final severity
        max_score = max(severity_scores.values())
        
        if max_score == 0:
            return 'Medium'  # Default
        
        # Get severity with highest score
        for severity in ['Critical', 'High', 'Medium', 'Low']:
            if severity_scores[severity] == max_score:
                return severity
        
        return 'Medium'
    
    def calculate_user_impact(self, bug_details: Dict[str, Any]) -> int:
        """
        Calculate user impact score (0-100).
        
        Args:
            bug_details: Dictionary with bug details
            
        Returns:
            Impact score (0-100)
        """
        impact = 0
        
        severity = bug_details.get('severity', 'Low')
        category = bug_details.get('category', 'Other')
        
        # Base impact from severity
        severity_impact = {
            'Critical': 80,
            'High': 60,
            'Medium': 40,
            'Low': 20
        }
        impact += severity_impact.get(severity, 40)
        
        # Additional impact from category
        high_impact_categories = ['Crash', 'Data Loss', 'Payment', 'Login/Auth']
        if category in high_impact_categories:
            impact += 15
        
        # Boost if affects core features
        affected_features = bug_details.get('technical_details', {}).get('affected_features', [])
        core_features = ['Login', 'Payment', 'Checkout', 'Signup']
        
        if any(f in affected_features for f in core_features):
            impact += 5
        
        # Cap at 100
        return min(impact, 100)
    
    def analyze_bug_report(
        self, 
        text: str, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive bug report analysis.
        
        Args:
            text: Bug report text
            metadata: Optional metadata (rating, platform, etc.)
            
        Returns:
            Dictionary with complete bug analysis
        """
        try:
            metadata = metadata or {}
            
            # Extract technical details
            technical_details = self.extract_technical_details(text)
            
            # Extract reproduction steps
            reproduction_steps = self.extract_reproduction_steps(text)
            
            # Identify bug category
            category = self.identify_bug_category(text)
            
            # Prepare details for severity assessment
            bug_details_for_severity = {
                'text': text,
                'category': category,
                'technical_details': technical_details,
                'metadata': metadata
            }
            
            # Assess severity
            severity = self.assess_severity(bug_details_for_severity)
            
            # Calculate user impact
            bug_details_for_impact = {
                'severity': severity,
                'category': category,
                'technical_details': technical_details
            }
            user_impact = self.calculate_user_impact(bug_details_for_impact)
            
            # Compile full analysis
            analysis = {
                'bug_category': category,
                'severity': severity,
                'user_impact_score': user_impact,
                'technical_details': technical_details,
                'reproduction_steps': reproduction_steps,
                'has_reproduction_steps': len(reproduction_steps) > 0,
                'has_device_info': technical_details['platform'] is not None,
                'metadata': metadata,
                'analysis_timestamp': None  # Can add timestamp if needed
            }
            
            # Update statistics
            self.stats['total_analyzed'] += 1
            self.stats['by_severity'][severity] += 1
            self.stats['by_category'][category] += 1
            
            if len(reproduction_steps) > 0:
                self.stats['with_reproduction_steps'] += 1
            
            if technical_details['platform'] is not None:
                self.stats['with_device_info'] += 1
            
            logger.info(f"Analyzed bug: {category}, Severity: {severity}, Impact: {user_impact}")
            
            return analysis
            
        except Exception as e:
            error_msg = f"Error analyzing bug report: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            
            return {
                'bug_category': 'Other',
                'severity': 'Medium',
                'user_impact_score': 50,
                'technical_details': {},
                'reproduction_steps': [],
                'has_reproduction_steps': False,
                'has_device_info': False,
                'metadata': metadata,
                'error': str(e)
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get bug analysis statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = self.stats['total_analyzed']
        
        return {
            'total_analyzed': total,
            'by_severity': self.stats['by_severity'].copy(),
            'by_category': self.stats['by_category'].copy(),
            'severity_percentages': {
                sev: (count / total * 100) if total > 0 else 0
                for sev, count in self.stats['by_severity'].items()
            },
            'category_percentages': {
                cat: (count / total * 100) if total > 0 else 0
                for cat, count in self.stats['by_category'].items()
            },
            'with_reproduction_steps': self.stats['with_reproduction_steps'],
            'with_device_info': self.stats['with_device_info'],
            'reproduction_steps_percentage': (
                self.stats['with_reproduction_steps'] / total * 100 if total > 0 else 0
            ),
            'device_info_percentage': (
                self.stats['with_device_info'] / total * 100 if total > 0 else 0
            ),
            'errors': self.stats['errors'].copy()
        }
    
    def reset_stats(self) -> None:
        """Reset analysis statistics."""
        self.stats = {
            'total_analyzed': 0,
            'by_severity': {sev: 0 for sev in self.SEVERITY_LEVELS},
            'by_category': {cat: 0 for cat in self.BUG_CATEGORIES},
            'with_reproduction_steps': 0,
            'with_device_info': 0,
            'errors': []
        }
        logger.info("Statistics reset")

