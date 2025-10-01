"""
Configuration Panel for the Streamlit Dashboard.
"""

import streamlit as st
from typing import Dict, Any


class ConfigPanel:
    """Configuration panel for system settings."""
    
    def render(self):
        """Render the configuration panel."""
        
        # API Configuration
        with st.expander("🔑 API Settings", expanded=False):
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                help="Enter your OpenAI API key",
                key="openai_api_key"
            )
            
            model = st.selectbox(
                "Model",
                ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
                index=0,
                key="model_selection"
            )
            
            temperature = st.slider(
                "Temperature",
                min_value=0.0,
                max_value=1.0,
                value=0.3,
                step=0.1,
                help="Controls randomness in responses",
                key="temperature"
            )
        
        # Processing Options
        with st.expander("⚙️ Processing Options", expanded=False):
            batch_size = st.number_input(
                "Batch Size",
                min_value=1,
                max_value=100,
                value=10,
                help="Number of feedbacks to process at once",
                key="batch_size"
            )
            
            enable_quality_check = st.checkbox(
                "Enable Quality Critic",
                value=True,
                help="Enable quality validation by critic agent",
                key="enable_quality_check"
            )
            
            auto_prioritize = st.checkbox(
                "Auto-prioritize Tickets",
                value=True,
                help="Automatically assign priority to tickets",
                key="auto_prioritize"
            )
        
        # Classification Settings
        with st.expander("🏷️ Classification Settings", expanded=False):
            st.multiselect(
                "Feedback Categories",
                ["Bug", "Feature Request", "Complaint", "Praise", "Question", "Other"],
                default=["Bug", "Feature Request", "Complaint", "Praise"],
                key="categories"
            )
            
            priority_levels = st.multiselect(
                "Priority Levels",
                ["Critical", "High", "Medium", "Low"],
                default=["Critical", "High", "Medium", "Low"],
                key="priority_levels"
            )
        
        # Export Options
        with st.expander("📤 Export Options", expanded=False):
            export_format = st.radio(
                "Export Format",
                ["CSV", "JSON", "Excel"],
                index=0,
                key="export_format"
            )
            
            include_metadata = st.checkbox(
                "Include Metadata",
                value=True,
                help="Include analysis metadata in export",
                key="include_metadata"
            )
        
        # Save configuration
        if st.button("💾 Save Configuration", use_container_width=True):
            self._save_config()
            st.success("Configuration saved!")
    
    def _save_config(self):
        """Save configuration to session state."""
        config = {
            'api_key': st.session_state.get('openai_api_key', ''),
            'model': st.session_state.get('model_selection', 'gpt-4'),
            'temperature': st.session_state.get('temperature', 0.3),
            'batch_size': st.session_state.get('batch_size', 10),
            'enable_quality_check': st.session_state.get('enable_quality_check', True),
            'auto_prioritize': st.session_state.get('auto_prioritize', True),
            'categories': st.session_state.get('categories', []),
            'priority_levels': st.session_state.get('priority_levels', []),
            'export_format': st.session_state.get('export_format', 'CSV'),
            'include_metadata': st.session_state.get('include_metadata', True)
        }
        st.session_state.config = config
    
    def get_config(self) -> Dict[str, Any]:
        """Get current configuration."""
        return st.session_state.get('config', {})

