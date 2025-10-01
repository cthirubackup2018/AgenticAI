"""
UI module for the Feedback Analysis System.
Contains Streamlit dashboard components.
"""

from .dashboard import Dashboard
from .config_panel import ConfigPanel
from .analytics import Analytics

__all__ = ['Dashboard', 'ConfigPanel', 'Analytics']

