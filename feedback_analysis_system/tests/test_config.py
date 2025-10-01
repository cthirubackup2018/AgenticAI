"""
Unit tests for Config utility.
"""

import pytest
import tempfile
import os
from pathlib import Path

from utils.config import Config


class TestConfig:
    """Test suite for Config class."""
    
    @pytest.fixture
    def temp_config_file(self):
        """Create a temporary config file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("""
app:
  name: "Test App"
  version: "1.0.0"

llm:
  model: "gpt-4"
  temperature: 0.5

agents:
  csv_reader:
    temperature: 0.1
""")
            temp_path = f.name
        
        yield temp_path
        
        # Cleanup
        os.unlink(temp_path)
    
    def test_load_default_config(self):
        """Test loading default configuration."""
        config = Config(config_path="nonexistent.yaml")
        
        assert config.config is not None
        assert 'app' in config.config
        assert 'llm' in config.config
        assert 'agents' in config.config
    
    def test_load_custom_config(self, temp_config_file):
        """Test loading custom configuration file."""
        config = Config(config_path=temp_config_file)
        
        assert config.get('app.name') == "Test App"
        assert config.get('llm.model') == "gpt-4"
        assert config.get('llm.temperature') == 0.5
    
    def test_get_with_default(self, temp_config_file):
        """Test get method with default value."""
        config = Config(config_path=temp_config_file)
        
        # Existing key
        assert config.get('app.name') == "Test App"
        
        # Non-existing key with default
        assert config.get('nonexistent.key', 'default') == 'default'
    
    def test_set_value(self, temp_config_file):
        """Test setting configuration values."""
        config = Config(config_path=temp_config_file)
        
        config.set('app.debug', True)
        assert config.get('app.debug') == True
        
        config.set('new.nested.key', 'value')
        assert config.get('new.nested.key') == 'value'
    
    def test_update_config(self, temp_config_file):
        """Test updating configuration."""
        config = Config(config_path=temp_config_file)
        
        updates = {
            'app': {
                'debug': True
            },
            'llm': {
                'temperature': 0.8
            }
        }
        
        config.update(updates)
        
        assert config.get('app.debug') == True
        assert config.get('llm.temperature') == 0.8
        # Original values should remain
        assert config.get('app.name') == "Test App"
    
    def test_get_agent_config(self, temp_config_file):
        """Test getting agent-specific configuration."""
        config = Config(config_path=temp_config_file)
        
        csv_reader_config = config.get_agent_config('csv_reader')
        assert csv_reader_config['temperature'] == 0.1
    
    def test_get_llm_config(self, temp_config_file):
        """Test getting LLM configuration."""
        config = Config(config_path=temp_config_file)
        
        llm_config = config.get_llm_config()
        assert llm_config['model'] == 'gpt-4'
        assert llm_config['temperature'] == 0.5
    
    def test_validate_config(self, temp_config_file):
        """Test configuration validation."""
        config = Config(config_path=temp_config_file)
        
        # Should pass validation
        assert config.validate() == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

