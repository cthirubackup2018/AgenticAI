"""
Feedback Classifier Agent - Classifies feedback using NLP into categories.
"""

import re
import string
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from collections import Counter
import logging

from crewai import Agent
from langchain_openai import ChatOpenAI

# Set up logger
logger = logging.getLogger(__name__)


class FeedbackClassifierAgent:
    """
    CrewAI Agent for intelligent feedback classification using NLP.
    
    Classifies feedback into: Bug, Feature Request, Praise, Complaint, Spam
    Supports both app reviews and support emails with confidence scoring.
    """
    
    # Classification categories
    CATEGORIES = ['Bug', 'Feature Request', 'Praise', 'Complaint', 'Spam']
    
    # Keyword patterns for rule-based classification
    CLASSIFICATION_PATTERNS = {
        'Bug': {
            'keywords': [
                'crash', 'bug', 'error', 'broken', 'not working', 'doesnt work',
                'issue', 'problem', 'freeze', 'freezing', 'stuck', 'glitch',
                'fail', 'failed', 'wont', 'cant', 'cannot', 'unable',
                'corrupted', 'lost data', 'losing', 'disappeared', 'missing',
                'slow', 'loading', 'timeout', 'hang', 'unresponsive'
            ],
            'patterns': [
                r'\b(crash|bug|error|broken|glitch)\b',
                r'(not|n\'t)\s+(work|load|open|start)',
                r'(keeps?|keep)\s+(crash|freez|fail)',
                r'(lost|losing|disappeared)\s+(data|progress|file)'
            ]
        },
        'Feature Request': {
            'keywords': [
                'add', 'feature', 'request', 'suggest', 'would love',
                'would like', 'should have', 'need', 'wants', 'implement',
                'enhancement', 'improve', 'improvement', 'integrate',
                'integration', 'support for', 'wish', 'hope', 'could',
                'please add', 'missing', 'lack'
            ],
            'patterns': [
                r'\b(add|implement|include)\s+\w+',
                r'(would|should|could)\s+(love|like|be)\s+',
                r'(please|kindly)\s+add',
                r'(feature|functionality)\s+request',
                r'(need|want|wish)\s+(to|for|a)',
                r'(support|integrate)\s+(for|with)'
            ]
        },
        'Praise': {
            'keywords': [
                'great', 'excellent', 'amazing', 'fantastic', 'wonderful',
                'love', 'perfect', 'awesome', 'best', 'brilliant',
                'outstanding', 'superb', 'incredible', 'lovely', 'beautiful',
                'thank', 'thanks', 'appreciate', 'helpful', 'good job',
                'well done', 'impressed', 'enjoy', 'favorite', 'favourite'
            ],
            'patterns': [
                r'\b(great|excellent|amazing|fantastic|wonderful|awesome)\b',
                r'\b(love|loved|loving)\s+(this|it|the)',
                r'\b(best|perfect|brilliant)\s+\w+',
                r'(thank|thanks)\s+(you|team)',
                r'(keep|keep up)\s+the\s+(good|great)'
            ]
        },
        'Complaint': {
            'keywords': [
                'terrible', 'awful', 'horrible', 'worst', 'hate',
                'disappointed', 'disappointing', 'frustrating', 'frustrated',
                'angry', 'annoyed', 'annoying', 'useless', 'pathetic',
                'garbage', 'trash', 'waste', 'bad', 'poor', 'unacceptable',
                'disgust', 'disgusting', 'refund', 'cancel', 'uninstall'
            ],
            'patterns': [
                r'\b(terrible|awful|horrible|worst|hate)\b',
                r'(very|so|extremely)\s+(bad|poor|disappointing)',
                r'\b(waste|wasted)\s+(of|time|money)',
                r'(want|need|demand)\s+(refund|money back)',
                r'(going to|will|gonna)\s+(uninstall|delete|cancel)'
            ]
        },
        'Spam': {
            'keywords': [
                'click here', 'buy now', 'limited time', 'act now',
                'free money', 'winner', 'prize', 'congratulations',
                'viagra', 'casino', 'lottery', 'investment opportunity',
                'work from home', 'make money fast', 'http://', 'https://'
            ],
            'patterns': [
                r'(click|tap)\s+(here|now|link)',
                r'\b(buy|purchase)\s+now\b',
                r'(limited|exclusive)\s+(time|offer)',
                r'(free|won|win)\s+(money|prize|cash)',
                r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+])+',
                r'\b\d{3,}\s*[A-Z]{3,}\b'  # Suspicious patterns
            ]
        }
    }
    
    def __init__(self, llm=None, confidence_threshold: float = 0.6):
        """
        Initialize the Feedback Classifier Agent.
        
        Args:
            llm: Language model instance (defaults to GPT-4)
            confidence_threshold: Minimum confidence for classification (0-1)
        """
        self.llm = llm or ChatOpenAI(model="gpt-4", temperature=0.3)
        self.confidence_threshold = confidence_threshold
        
        # Statistics
        self.stats = {
            'total_classified': 0,
            'by_category': {cat: 0 for cat in self.CATEGORIES},
            'low_confidence': 0,
            'errors': []
        }
        
        logger.info(f"Feedback Classifier initialized with threshold {confidence_threshold}")
    
    def create_agent(self) -> Agent:
        """Create and configure the Feedback Classifier Agent."""
        return Agent(
            role='Intelligent Feedback Classifier',
            goal='Accurately classify user feedback into categories (Bug, Feature Request, Praise, Complaint, Spam) with high confidence using NLP techniques',
            backstory="""You are an expert NLP specialist with deep understanding of user sentiment 
            and intent. With years of experience analyzing customer feedback across multiple industries, 
            you can quickly and accurately identify the core category of any feedback message. 
            You understand context, emotion, technical language, and subtle nuances in user communication. 
            You use advanced text analysis techniques to provide reliable classifications with confidence scores.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for classification.
        
        Args:
            text: Raw text input
            
        Returns:
            Cleaned and preprocessed text
        """
        if not isinstance(text, str):
            text = str(text)
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def _calculate_keyword_score(self, text: str, category: str) -> float:
        """
        Calculate keyword-based score for a category.
        
        Args:
            text: Preprocessed text
            category: Category to score
            
        Returns:
            Score between 0 and 1
        """
        patterns = self.CLASSIFICATION_PATTERNS.get(category, {})
        keywords = patterns.get('keywords', [])
        regex_patterns = patterns.get('patterns', [])
        
        # Count keyword matches
        keyword_matches = sum(1 for keyword in keywords if keyword in text)
        
        # Count regex pattern matches
        pattern_matches = sum(1 for pattern in regex_patterns if re.search(pattern, text, re.IGNORECASE))
        
        # Calculate score (weighted)
        total_keywords = len(keywords)
        total_patterns = len(regex_patterns)
        
        keyword_score = keyword_matches / max(total_keywords, 1) if total_keywords > 0 else 0
        pattern_score = pattern_matches / max(total_patterns, 1) if total_patterns > 0 else 0
        
        # Weighted average (patterns are more reliable)
        combined_score = (keyword_score * 0.4) + (pattern_score * 0.6)
        
        return min(combined_score, 1.0)
    
    def classify_feedback(
        self, 
        text: str, 
        source_type: str = 'general'
    ) -> Dict[str, Any]:
        """
        Classify a single feedback text.
        
        Args:
            text: Feedback text to classify
            source_type: Type of source ('app_review', 'support_email', 'general')
            
        Returns:
            Dictionary with classification results:
            {
                'category': str,
                'confidence': float,
                'all_scores': dict,
                'preprocessed_text': str,
                'source_type': str
            }
        """
        try:
            # Preprocess text
            preprocessed = self.preprocess_text(text)
            
            if not preprocessed:
                logger.warning("Empty text after preprocessing")
                return {
                    'category': 'Uncategorized',
                    'confidence': 0.0,
                    'all_scores': {cat: 0.0 for cat in self.CATEGORIES},
                    'preprocessed_text': preprocessed,
                    'source_type': source_type
                }
            
            # Calculate scores for all categories
            scores = {}
            for category in self.CATEGORIES:
                score = self._calculate_keyword_score(preprocessed, category)
                scores[category] = score
            
            # Adjust scores based on source type
            if source_type == 'app_review':
                # App reviews are less likely to be spam
                scores['Spam'] *= 0.5
                # More likely to be praise or complaint
                if scores['Praise'] > 0.2:
                    scores['Praise'] *= 1.2
                if scores['Complaint'] > 0.2:
                    scores['Complaint'] *= 1.2
            
            # Get the category with highest score
            predicted_category = max(scores.items(), key=lambda x: x[1])[0]
            confidence = scores[predicted_category]
            
            # If confidence is too low, mark as uncategorized
            if confidence < self.confidence_threshold:
                logger.info(f"Low confidence ({confidence:.2f}) for text: {text[:50]}...")
                self.stats['low_confidence'] += 1
                predicted_category = 'Uncategorized'
            else:
                self.stats['by_category'][predicted_category] += 1
            
            self.stats['total_classified'] += 1
            
            result = {
                'category': predicted_category,
                'confidence': float(confidence),
                'all_scores': {k: float(v) for k, v in scores.items()},
                'preprocessed_text': preprocessed,
                'source_type': source_type
            }
            
            logger.debug(f"Classified as {predicted_category} with confidence {confidence:.2f}")
            
            return result
            
        except Exception as e:
            error_msg = f"Error classifying feedback: {str(e)}"
            logger.error(error_msg)
            self.stats['errors'].append(error_msg)
            
            return {
                'category': 'Error',
                'confidence': 0.0,
                'all_scores': {cat: 0.0 for cat in self.CATEGORIES},
                'preprocessed_text': '',
                'source_type': source_type,
                'error': str(e)
            }
    
    def get_confidence_score(self, text: str, predicted_class: str) -> float:
        """
        Get confidence score for a specific class prediction.
        
        Args:
            text: Feedback text
            predicted_class: The predicted category
            
        Returns:
            Confidence score (0-1)
        """
        preprocessed = self.preprocess_text(text)
        score = self._calculate_keyword_score(preprocessed, predicted_class)
        return float(score)
    
    def batch_classify(
        self, 
        dataframe: pd.DataFrame, 
        text_column: str = 'review_text',
        source_type_column: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Classify multiple feedback items in a DataFrame.
        
        Args:
            dataframe: DataFrame with feedback data
            text_column: Name of column containing text to classify
            source_type_column: Optional column name for source type
            
        Returns:
            DataFrame with added classification columns
        """
        logger.info(f"Starting batch classification of {len(dataframe)} items")
        
        df = dataframe.copy()
        
        # Initialize result columns
        df['classified_category'] = ''
        df['classification_confidence'] = 0.0
        df['classification_scores'] = None
        
        # Classify each row
        for idx, row in df.iterrows():
            text = row.get(text_column, '')
            
            # Determine source type
            if source_type_column and source_type_column in df.columns:
                source_type = row[source_type_column]
            else:
                # Auto-detect based on available columns
                if 'review_text' in df.columns:
                    source_type = 'app_review'
                elif 'body' in df.columns or 'subject' in df.columns:
                    source_type = 'support_email'
                else:
                    source_type = 'general'
            
            # Classify
            result = self.classify_feedback(text, source_type)
            
            # Store results
            df.at[idx, 'classified_category'] = result['category']
            df.at[idx, 'classification_confidence'] = result['confidence']
            df.at[idx, 'classification_scores'] = result['all_scores']
        
        logger.info(f"Batch classification complete: {len(df)} items processed")
        
        return df
    
    def update_classification_rules(
        self, 
        category: str, 
        new_keywords: Optional[List[str]] = None,
        new_patterns: Optional[List[str]] = None
    ) -> None:
        """
        Update classification rules for a category.
        
        Args:
            category: Category to update
            new_keywords: New keywords to add
            new_patterns: New regex patterns to add
        """
        if category not in self.CATEGORIES:
            raise ValueError(f"Invalid category: {category}")
        
        if category not in self.CLASSIFICATION_PATTERNS:
            self.CLASSIFICATION_PATTERNS[category] = {'keywords': [], 'patterns': []}
        
        if new_keywords:
            self.CLASSIFICATION_PATTERNS[category]['keywords'].extend(new_keywords)
            logger.info(f"Added {len(new_keywords)} keywords to {category}")
        
        if new_patterns:
            self.CLASSIFICATION_PATTERNS[category]['patterns'].extend(new_patterns)
            logger.info(f"Added {len(new_patterns)} patterns to {category}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get classification statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = self.stats['total_classified']
        
        return {
            'total_classified': total,
            'by_category': self.stats['by_category'].copy(),
            'category_percentages': {
                cat: (count / total * 100) if total > 0 else 0
                for cat, count in self.stats['by_category'].items()
            },
            'low_confidence_count': self.stats['low_confidence'],
            'low_confidence_percentage': (
                self.stats['low_confidence'] / total * 100 if total > 0 else 0
            ),
            'errors': self.stats['errors'].copy()
        }
    
    def reset_stats(self) -> None:
        """Reset classification statistics."""
        self.stats = {
            'total_classified': 0,
            'by_category': {cat: 0 for cat in self.CATEGORIES},
            'low_confidence': 0,
            'errors': []
        }
        logger.info("Statistics reset")
    
    def get_category_distribution(self, dataframe: pd.DataFrame) -> Dict[str, int]:
        """
        Get distribution of categories in a classified DataFrame.
        
        Args:
            dataframe: DataFrame with 'classified_category' column
            
        Returns:
            Dictionary with category counts
        """
        if 'classified_category' not in dataframe.columns:
            raise ValueError("DataFrame must have 'classified_category' column")
        
        return dataframe['classified_category'].value_counts().to_dict()
    
    def filter_by_category(
        self, 
        dataframe: pd.DataFrame, 
        category: str,
        min_confidence: Optional[float] = None
    ) -> pd.DataFrame:
        """
        Filter DataFrame by classification category.
        
        Args:
            dataframe: Classified DataFrame
            category: Category to filter for
            min_confidence: Optional minimum confidence threshold
            
        Returns:
            Filtered DataFrame
        """
        if 'classified_category' not in dataframe.columns:
            raise ValueError("DataFrame must have 'classified_category' column")
        
        filtered = dataframe[dataframe['classified_category'] == category]
        
        if min_confidence is not None and 'classification_confidence' in dataframe.columns:
            filtered = filtered[filtered['classification_confidence'] >= min_confidence]
        
        return filtered

