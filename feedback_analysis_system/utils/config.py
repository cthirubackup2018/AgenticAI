"""
Configuration management utility.
"""

import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class Config:
    """Configuration manager for the application."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize configuration manager."""
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    self.config = yaml.safe_load(f) or {}
                logger.info(f"Configuration loaded from {self.config_path}")
            except Exception as e:
                logger.error(f"Error loading config: {str(e)}")
                self.config = self._get_default_config()
        else:
            logger.warning(f"Config file not found at {self.config_path}, using defaults")
            self.config = self._get_default_config()
        
        # Override with environment variables
        self._load_env_vars()
        
        return self.config
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'app': {
                'name': 'Feedback Analysis System',
                'version': '1.0.0',
                'debug': False
            },
            'llm': {
                'provider': 'openai',
                'model': 'gpt-4',
                'temperature': 0.3,
                'max_tokens': 2000
            },
            'agents': {
                'csv_reader': {
                    'temperature': 0.1,
                    'verbose': True
                },
                'classifier': {
                    'temperature': 0.3,
                    'verbose': True
                },
                'bug_analyst': {
                    'temperature': 0.2,
                    'verbose': True
                },
                'feature_extractor': {
                    'temperature': 0.3,
                    'verbose': True
                },
                'ticket_creator': {
                    'temperature': 0.1,
                    'verbose': True
                },
                'quality_critic': {
                    'temperature': 0.2,
                    'verbose': True
                }
            },
            'processing': {
                'batch_size': 10,
                'enable_quality_check': True,
                'auto_prioritize': True
            },
            'categories': [
                'Bug',
                'Feature Request',
                'Complaint',
                'Praise',
                'Question'
            ],
            'priority_levels': [
                'Critical',
                'High',
                'Medium',
                'Low'
            ],
            'data': {
                'input_dir': 'data/input',
                'output_dir': 'data/output',
                'mock_dir': 'data/mock'
            },
            'ui': {
                'title': 'AI Feedback Analysis System',
                'theme': 'light',
                'show_stats': True
            }
        }
    
    def _load_env_vars(self):
        """Load configuration from environment variables."""
        # OpenAI API Key
        if 'OPENAI_API_KEY' in os.environ:
            self.config.setdefault('llm', {})['api_key'] = os.environ['OPENAI_API_KEY']
        
        # Model override
        if 'LLM_MODEL' in os.environ:
            self.config.setdefault('llm', {})['model'] = os.environ['LLM_MODEL']
        
        # Debug mode
        if 'DEBUG' in os.environ:
            self.config.setdefault('app', {})['debug'] = os.environ['DEBUG'].lower() == 'true'
    
    def save_config(self, config: Optional[Dict[str, Any]] = None):
        """Save configuration to YAML file."""
        if config:
            self.config = config
        
        try:
            with open(self.config_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)
            logger.info(f"Configuration saved to {self.config_path}")
        except Exception as e:
            logger.error(f"Error saving config: {str(e)}")
            raise
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set a configuration value using dot notation."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            config = config.setdefault(k, {})
        
        config[keys[-1]] = value
    
    def update(self, updates: Dict[str, Any]):
        """Update configuration with new values."""
        self._deep_update(self.config, updates)
    
    def _deep_update(self, base: Dict, updates: Dict):
        """Recursively update nested dictionaries."""
        for key, value in updates.items():
            if isinstance(value, dict) and key in base and isinstance(base[key], dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value
    
    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """Get configuration for a specific agent."""
        return self.get(f'agents.{agent_name}', {})
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration."""
        return self.get('llm', {})
    
    def validate(self) -> bool:
        """Validate configuration."""
        required_keys = ['app', 'llm', 'agents', 'processing']
        
        for key in required_keys:
            if key not in self.config:
                logger.error(f"Missing required config key: {key}")
                return False
        
        # Check for API key
        if not self.get('llm.api_key'):
            logger.warning("OpenAI API key not configured")
        
        return True

