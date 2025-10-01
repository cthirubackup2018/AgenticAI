"""
Feature Extractor Agent - Analyzes and prioritizes feature requests from user feedback.
"""

import re
from typing import Dict, List, Optional, Any, Tuple
from collections import Counter
from difflib import SequenceMatcher
import logging

from crewai import Agent
from langchain_openai import ChatOpenAI

# Set up logger
logger = logging.getLogger(__name__)


class FeatureExtractorAgent:
    """
    CrewAI Agent for analyzing feature requests and assessing user demand.
    
    Extracts features, categorizes types, estimates complexity, and prioritizes requests.
    """
    
    # Feature types
    FEATURE_TYPES = [
        'UI/UX Enhancement', 'New Functionality', 'Integration', 
        'Performance', 'Security', 'Analytics', 'Content', 'Other'
    ]
    
    # Complexity levels (T-shirt sizing)
    COMPLEXITY_LEVELS = ['Simple', 'Medium', 'Complex']
    
    # Feature request patterns
    FEATURE_PATTERNS = {
        'request_indicators': [
            r'\b(add|include|implement|need|want|wish|would\s+like|please\s+add|should\s+have)\b',
            r'\b(feature|functionality|option|ability|support\s+for|integrate|integration)\b',
            r'\b(missing|lack|doesn\'t\s+have|need\s+to\s+be\s+able\s+to)\b'
        ],
        'feature_extraction': [
            r'(?:add|include|implement)\s+([\w\s]+?)(?:\.|$|,|\n)',
            r'(?:need|want|wish)\s+(?:to\s+)?(?:have\s+)?([\w\s]+?)(?:\.|$|,|\n)',
            r'(?:would\s+like|would\s+love)\s+(?:to\s+)?(?:see\s+)?([\w\s]+?)(?:\.|$|,|\n)',
            r'(?:please|kindly)\s+add\s+([\w\s]+?)(?:\.|$|,|\n)'
        ]
    }
    
    # Feature type patterns
    FEATURE_TYPE_PATTERNS = {
        'UI/UX Enhancement': {
            'keywords': ['ui', 'ux', 'interface', 'design', 'theme', 'dark mode', 'layout', 
                        'navigation', 'menu', 'button', 'icon', 'color', 'visual', 'appearance'],
            'patterns': [r'\bui\b', r'\bux\b', r'dark\s+mode', r'theme', r'design', r'layout']
        },
        'New Functionality': {
            'keywords': ['feature', 'functionality', 'function', 'capability', 'feature', 
                        'tool', 'module', 'component', 'system'],
            'patterns': [r'new\s+feature', r'add\s+feature', r'functionality', r'capability']
        },
        'Integration': {
            'keywords': ['integrate', 'integration', 'connect', 'sync', 'api', 'plugin', 
                        'extension', 'third-party', 'import', 'export'],
            'patterns': [r'integrat', r'\bapi\b', r'connect\s+with', r'sync\s+with', r'import|export']
        },
        'Performance': {
            'keywords': ['speed', 'fast', 'faster', 'performance', 'optimize', 'quick', 
                        'efficient', 'load', 'loading'],
            'patterns': [r'speed', r'fast', r'performance', r'optimi[sz]e', r'load\s+time']
        },
        'Security': {
            'keywords': ['security', 'secure', 'privacy', 'encryption', 'authentication', 
                        'password', 'two-factor', '2fa', 'biometric'],
            'patterns': [r'security', r'privacy', r'encrypt', r'auth', r'2fa', r'two.factor']
        },
        'Analytics': {
            'keywords': ['analytics', 'report', 'reporting', 'statistics', 'stats', 'dashboard', 
                        'metrics', 'insights', 'tracking'],
            'patterns': [r'analytic', r'report', r'statistic', r'dashboard', r'metric', r'track']
        },
        'Content': {
            'keywords': ['content', 'media', 'video', 'audio', 'image', 'photo', 'document', 
                        'file', 'upload', 'download'],
            'patterns': [r'content', r'media', r'video|audio', r'image|photo', r'file', r'upload|download']
        }
    }
    
    # Demand intensity indicators
    DEMAND_INDICATORS = {
        'high_intensity': ['must', 'need', 'essential', 'critical', 'important', 'necessary', 
                          'urgent', 'asap', 'immediately', 'badly', 'desperately'],
        'medium_intensity': ['want', 'would like', 'should', 'could', 'prefer', 'wish', 
                            'hope', 'expect'],
        'low_intensity': ['nice to have', 'maybe', 'consider', 'possibly', 'eventually', 
                         'someday', 'minor']
    }
    
    # Complexity indicators
    COMPLEXITY_INDICATORS = {
        'Simple': {
            'keywords': ['simple', 'small', 'minor', 'easy', 'quick', 'basic', 'button', 
                        'color', 'text', 'label'],
            'patterns': [r'\bsimple\b', r'\bsmall\b', r'\beasy\b', r'\bquick\b']
        },
        'Medium': {
            'keywords': ['feature', 'functionality', 'option', 'setting', 'filter', 
                        'search', 'sort'],
            'patterns': [r'feature', r'functionality', r'option', r'setting']
        },
        'Complex': {
            'keywords': ['system', 'platform', 'integration', 'api', 'algorithm', 'ml', 
                        'ai', 'automation', 'workflow', 'advanced'],
            'patterns': [r'system', r'platform', r'integrat', r'\bapi\b', r'algorithm', 
                        r'\b(ml|ai)\b', r'automat', r'workflow', r'advanced']
        }
    }
    
    def __init__(self, llm=None):
        """
        Initialize the Feature Extractor Agent.
        
        Args:
            llm: Language model instance (defaults to GPT-4)
        """
        self.llm = llm or ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Statistics
        self.stats = {
            'total_analyzed': 0,
            'by_type': {ftype: 0 for ftype in self.FEATURE_TYPES},
            'by_complexity': {comp: 0 for comp in self.COMPLEXITY_LEVELS},
            'avg_demand_score': 0.0,
            'total_demand_score': 0,
            'errors': []
        }
        
        logger.info("Feature Extractor Agent initialized")
    
    def create_agent(self) -> Agent:
        """Create and configure the Feature Extractor Agent."""
        return Agent(
            role='Senior Product Manager & Feature Analyst',
            goal='Extract, analyze, and prioritize feature requests based on user needs, demand, and business value to help product teams make data-driven decisions',
            backstory="""You are a senior product manager with over 10 years of experience in 
            product development and user research. You have a deep understanding of user needs 
            and can identify the true value behind feature requests. You excel at extracting 
            specific feature descriptions from user feedback, assessing user demand and impact, 
            estimating implementation complexity, and prioritizing features based on multiple 
            factors. You understand both technical feasibility and user experience, and can 
            translate vague user requests into clear, actionable feature specifications. Your 
            analysis helps development teams focus on features that deliver maximum value.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def extract_feature_request(self, text: str) -> Dict[str, Any]:
        """
        Extract feature request from text.
        
        Args:
            text: Feedback text containing feature request
            
        Returns:
            Dictionary with extracted feature details
        """
        text_lower = text.lower()
        
        # Extract feature description
        feature_description = self._extract_feature_description(text)
        
        # Generate clean title
        feature_title = self.generate_feature_title(feature_description or text)
        
        # Categorize feature type
        feature_type = self.categorize_feature_type(feature_description or text)
        
        # Estimate complexity
        complexity = self.estimate_complexity({
            'description': feature_description or text,
            'type': feature_type
        })
        
        return {
            'title': feature_title,
            'description': feature_description or text[:200],
            'type': feature_type,
            'complexity': complexity,
            'original_text': text
        }
    
    def _extract_feature_description(self, text: str) -> Optional[str]:
        """Extract specific feature description from text."""
        # Try extraction patterns
        for pattern in self.FEATURE_PATTERNS['feature_extraction']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                description = match.group(1).strip()
                # Clean up the description
                description = re.sub(r'\s+', ' ', description)
                if len(description) > 10:  # Minimum length
                    return description
        
        # If no pattern match, look for key phrases
        sentences = re.split(r'[.!?]\s+', text)
        for sentence in sentences:
            if any(ind in sentence.lower() for ind in ['add', 'need', 'want', 'would like']):
                # Remove request indicators
                clean = re.sub(r'\b(add|need|want|would\s+like|please)\b', '', sentence, flags=re.IGNORECASE)
                clean = clean.strip()
                if len(clean) > 10:
                    return clean[:200]
        
        return None
    
    def assess_user_demand(self, text: str, rating: Optional[int] = None) -> int:
        """
        Assess user demand score (1-10).
        
        Args:
            text: Feature request text
            rating: Optional user rating (1-5 stars)
            
        Returns:
            Demand score from 1 to 10
        """
        text_lower = text.lower()
        demand_score = 5  # Base score
        
        # Intensity-based scoring
        high_count = sum(1 for word in self.DEMAND_INDICATORS['high_intensity'] if word in text_lower)
        medium_count = sum(1 for word in self.DEMAND_INDICATORS['medium_intensity'] if word in text_lower)
        low_count = sum(1 for word in self.DEMAND_INDICATORS['low_intensity'] if word in text_lower)
        
        # Adjust score based on intensity
        if high_count > 0:
            demand_score += min(high_count * 2, 4)  # Up to +4
        elif medium_count > 0:
            demand_score += min(medium_count, 2)     # Up to +2
        elif low_count > 0:
            demand_score -= min(low_count, 2)        # Down to -2
        
        # Rating influence (if provided)
        if rating is not None:
            if rating <= 2:
                demand_score -= 1  # Negative feedback reduces demand slightly
            elif rating >= 4:
                demand_score += 1  # Positive feedback increases demand
        
        # Exclamation marks indicate intensity
        exclamation_count = text.count('!')
        if exclamation_count > 0:
            demand_score += min(exclamation_count, 2)
        
        # Capital letters (shouting) indicate intensity
        if text.isupper() and len(text) > 10:
            demand_score += 1
        
        # Repetition indicates emphasis
        words = text_lower.split()
        word_counts = Counter(words)
        max_repetition = max(word_counts.values()) if word_counts else 1
        if max_repetition > 2:
            demand_score += 1
        
        # Clamp to 1-10 range
        return max(1, min(demand_score, 10))
    
    def categorize_feature_type(self, description: str) -> str:
        """
        Categorize feature type.
        
        Args:
            description: Feature description
            
        Returns:
            Feature type string
        """
        text_lower = description.lower()
        scores = {}
        
        for ftype, patterns in self.FEATURE_TYPE_PATTERNS.items():
            score = 0
            
            # Keyword matching
            keywords = patterns.get('keywords', [])
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            
            # Pattern matching
            regex_patterns = patterns.get('patterns', [])
            for pattern in regex_patterns:
                if re.search(pattern, text_lower):
                    score += 2  # Patterns weighted higher
            
            scores[ftype] = score
        
        # Get type with highest score
        if max(scores.values()) > 0:
            return max(scores.items(), key=lambda x: x[1])[0]
        
        return 'Other'
    
    def estimate_complexity(self, feature_details: Dict[str, Any]) -> str:
        """
        Estimate implementation complexity.
        
        Args:
            feature_details: Dictionary with feature details
            
        Returns:
            Complexity level (Simple/Medium/Complex)
        """
        description = feature_details.get('description', '').lower()
        feature_type = feature_details.get('type', 'Other')
        
        scores = {comp: 0 for comp in self.COMPLEXITY_LEVELS}
        
        # Score based on keywords and patterns
        for complexity, indicators in self.COMPLEXITY_INDICATORS.items():
            keywords = indicators.get('keywords', [])
            patterns = indicators.get('patterns', [])
            
            # Keyword matches
            for keyword in keywords:
                if keyword in description:
                    scores[complexity] += 1
            
            # Pattern matches
            for pattern in patterns:
                if re.search(pattern, description):
                    scores[complexity] += 2
        
        # Type-based complexity adjustment
        if feature_type in ['Integration', 'Analytics', 'Security']:
            scores['Complex'] += 2
            scores['Medium'] += 1
        elif feature_type in ['New Functionality']:
            scores['Medium'] += 2
        elif feature_type in ['UI/UX Enhancement', 'Content']:
            scores['Simple'] += 1
            scores['Medium'] += 1
        
        # Description length can indicate complexity
        word_count = len(description.split())
        if word_count > 30:
            scores['Complex'] += 1
        elif word_count < 10:
            scores['Simple'] += 1
        
        # Determine final complexity
        max_score = max(scores.values())
        
        if max_score == 0:
            return 'Medium'  # Default
        
        # Return complexity with highest score
        for complexity in ['Complex', 'Medium', 'Simple']:
            if scores[complexity] == max_score:
                return complexity
        
        return 'Medium'
    
    def generate_feature_title(self, description: str) -> str:
        """
        Generate clear feature title.
        
        Args:
            description: Feature description
            
        Returns:
            Clean, concise feature title
        """
        # Clean up description
        title = description.strip()
        
        # Remove common prefixes
        prefixes = [
            r'^(add|implement|include|need|want|would\s+like|please\s+add|should\s+have)\s+',
            r'^(to\s+have|to\s+be\s+able\s+to|to)\s+'
        ]
        
        for prefix in prefixes:
            title = re.sub(prefix, '', title, flags=re.IGNORECASE)
        
        # Capitalize first letter
        if title:
            title = title[0].upper() + title[1:]
        
        # Limit length
        if len(title) > 60:
            # Try to cut at word boundary
            title = title[:60].rsplit(' ', 1)[0] + '...'
        
        # Clean up
        title = re.sub(r'\s+', ' ', title).strip()
        
        # If title is too short or unclear, create from keywords
        if len(title) < 10:
            # Extract key nouns/verbs
            words = re.findall(r'\b\w{4,}\b', description.lower())
            if words:
                title = ' '.join(words[:5]).title()
        
        return title or "Feature Request"
    
    def group_similar_requests(self, features_list: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Group similar feature requests.
        
        Args:
            features_list: List of feature dictionaries
            
        Returns:
            Dictionary with grouped features
        """
        groups = {}
        group_id = 0
        
        for feature in features_list:
            # Find similar group
            found_group = False
            
            for group_key, group_features in groups.items():
                # Compare with first feature in group
                if group_features:
                    similarity = self._calculate_similarity(
                        feature.get('description', ''),
                        group_features[0].get('description', '')
                    )
                    
                    # If similar enough (>70% similarity), add to group
                    if similarity > 0.7:
                        groups[group_key].append(feature)
                        found_group = True
                        break
            
            # Create new group if not similar to any existing
            if not found_group:
                group_key = f"group_{group_id}"
                groups[group_key] = [feature]
                group_id += 1
        
        return groups
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts."""
        # Normalize texts
        text1_clean = re.sub(r'\W+', ' ', text1.lower()).strip()
        text2_clean = re.sub(r'\W+', ' ', text2.lower()).strip()
        
        # Use SequenceMatcher for similarity
        return SequenceMatcher(None, text1_clean, text2_clean).ratio()
    
    def analyze_feature_request(
        self, 
        text: str, 
        rating: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Complete feature request analysis.
        
        Args:
            text: Feature request text
            rating: Optional user rating
            metadata: Optional metadata
            
        Returns:
            Complete feature analysis
        """
        try:
            metadata = metadata or {}
            
            # Extract feature
            feature = self.extract_feature_request(text)
            
            # Assess demand
            demand_score = self.assess_user_demand(text, rating)
            
            # Compile analysis
            analysis = {
                'title': feature['title'],
                'description': feature['description'],
                'feature_type': feature['type'],
                'complexity': feature['complexity'],
                'demand_score': demand_score,
                'priority_score': self._calculate_priority_score(demand_score, feature['complexity']),
                'original_text': text,
                'metadata': metadata
            }
            
            # Update statistics
            self.stats['total_analyzed'] += 1
            self.stats['by_type'][feature['type']] += 1
            self.stats['by_complexity'][feature['complexity']] += 1
            self.stats['total_demand_score'] += demand_score
            self.stats['avg_demand_score'] = (
                self.stats['total_demand_score'] / self.stats['total_analyzed']
            )
            
            logger.info(f"Analyzed feature: {feature['title']}, Type: {feature['type']}, Priority: {analysis['priority_score']}")
            
            return analysis
            
        except Exception as e:
            error_msg = f"Error analyzing feature request: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            
            return {
                'title': 'Feature Request',
                'description': text[:200],
                'feature_type': 'Other',
                'complexity': 'Medium',
                'demand_score': 5,
                'priority_score': 5,
                'original_text': text,
                'metadata': metadata,
                'error': str(e)
            }
    
    def _calculate_priority_score(self, demand_score: int, complexity: str) -> int:
        """
        Calculate priority score (1-10) based on demand and complexity.
        
        Args:
            demand_score: User demand score (1-10)
            complexity: Implementation complexity
            
        Returns:
            Priority score (1-10)
        """
        # Start with demand score
        priority = demand_score
        
        # Adjust based on complexity (simple features get boost)
        if complexity == 'Simple':
            priority += 2  # Easy wins
        elif complexity == 'Medium':
            priority += 0  # Neutral
        elif complexity == 'Complex':
            priority -= 1  # Harder to implement
        
        # Clamp to 1-10
        return max(1, min(priority, 10))
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get feature analysis statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = self.stats['total_analyzed']
        
        return {
            'total_analyzed': total,
            'by_type': self.stats['by_type'].copy(),
            'by_complexity': self.stats['by_complexity'].copy(),
            'type_percentages': {
                ftype: (count / total * 100) if total > 0 else 0
                for ftype, count in self.stats['by_type'].items()
            },
            'complexity_percentages': {
                comp: (count / total * 100) if total > 0 else 0
                for comp, count in self.stats['by_complexity'].items()
            },
            'avg_demand_score': self.stats['avg_demand_score'],
            'errors': self.stats['errors'].copy()
        }
    
    def reset_stats(self) -> None:
        """Reset analysis statistics."""
        self.stats = {
            'total_analyzed': 0,
            'by_type': {ftype: 0 for ftype in self.FEATURE_TYPES},
            'by_complexity': {comp: 0 for comp in self.COMPLEXITY_LEVELS},
            'avg_demand_score': 0.0,
            'total_demand_score': 0,
            'errors': []
        }
        logger.info("Statistics reset")

