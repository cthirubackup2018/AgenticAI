"""
Advanced Configuration Management Panel for the Streamlit Dashboard.
Comprehensive settings management with validation, save/load, and history tracking.
"""

import streamlit as st
import yaml
import os
from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime
import json
import pandas as pd


class AdvancedConfigPanel:
    """
    Advanced configuration panel for comprehensive system settings management.
    
    Features:
    - Form-based configuration editor
    - Real-time parameter validation
    - Save/load functionality
    - Reset to defaults
    - Configuration history tracking
    - Parameter impact explanations
    """
    
    DEFAULT_CONFIG = {
        'llm': {
            'model': 'gpt-4',
            'temperature': 0.3,
            'max_tokens': 2000
        },
        'classification': {
            'confidence_threshold': 0.6,
            'categories': ['Bug', 'Feature Request', 'Praise', 'Complaint', 'Spam']
        },
        'bug_analysis': {
            'min_severity_score': 0.5,
            'require_reproduction_steps': False
        },
        'feature_extraction': {
            'min_demand_score': 5,
            'complexity_threshold': 0.6
        },
        'ticket_creation': {
            'ticket_prefix': 'TICK',
            'require_assignee': True
        },
        'quality_assurance': {
            'quality_threshold': 7,
            'duplicate_threshold': 0.85,
            'min_description_length': 50
        },
        'processing': {
            'batch_size': 10,
            'enable_quality_check': True,
            'auto_prioritize': True
        },
        'paths': {
            'input_dir': 'data/input',
            'output_dir': 'data/output',
            'log_dir': 'logs'
        },
        'logging': {
            'level': 'INFO',
            'console_output': True,
            'file_output': True
        }
    }
    
    def __init__(self):
        """Initialize config panel."""
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize session state variables."""
        if 'config_settings' not in st.session_state:
            st.session_state.config_settings = self.DEFAULT_CONFIG.copy()
        
        if 'config_history' not in st.session_state:
            st.session_state.config_history = []
        
        if 'config_modified' not in st.session_state:
            st.session_state.config_modified = False
    
    def render(self):
        """Render the advanced configuration panel."""
        
        # Modified indicator
        if st.session_state.config_modified:
            st.warning("⚠️ Unsaved changes")
        
        # Tabs for different config sections
        tab1, tab2, tab3, tab4 = st.tabs([
            "🔑 Core",
            "🤖 Agents",
            "📁 Paths",
            "💾 Manage"
        ])
        
        with tab1:
            self._render_core_settings()
        
        with tab2:
            self._render_agent_parameters()
        
        with tab3:
            self._render_paths_logging()
        
        with tab4:
            self._render_config_management()
    
    def _render_core_settings(self):
        """Render core LLM and processing settings."""
        # LLM Settings
        st.markdown("**🔑 LLM Configuration**")
        
        model = st.selectbox(
            "Model",
            ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
            index=0,
            help="gpt-4: Best accuracy | gpt-3.5-turbo: Fastest",
            key="cfg_model"
        )
        
        temp = st.slider(
            "Temperature",
            0.0, 1.0, 0.3, 0.05,
            help="Lower = consistent | Higher = creative",
            key="cfg_temp"
        )
        
        st.markdown("**⚙️ Processing**")
        
        col1, col2 = st.columns(2)
        with col1:
            st.number_input(
                "Batch Size",
                1, 500, 10,
                help="Items per batch",
                key="cfg_batch"
            )
        
        with col2:
            st.text_input(
                "Ticket Prefix",
                value="TICK",
                help="Prefix for ticket IDs",
                key="cfg_prefix"
            )
    
    def _render_agent_parameters(self):
        """Render agent-specific thresholds."""
        st.markdown("**🏷️ Classifier**")
        confidence = st.slider(
            "Confidence Threshold",
            0.0, 1.0, 0.6, 0.05,
            help="Min confidence for classification",
            key="cfg_conf"
        )
        
        if confidence < 0.5:
            st.warning("Low threshold → more false positives")
        elif confidence > 0.8:
            st.info("High threshold → may miss items")
        
        st.markdown("**✅ Quality Critic**")
        quality = st.slider(
            "Quality Threshold",
            1, 10, 7,
            help="Min score for auto-approval",
            key="cfg_quality"
        )
        
        approval_est = 100 - (quality - 1) * 10
        st.info(f"Est. approval rate: ~{approval_est}%")
        
        st.slider(
            "Duplicate Threshold",
            0.5, 1.0, 0.85, 0.05,
            help="Similarity for duplicate detection",
            key="cfg_dup"
        )
    
    def _render_paths_logging(self):
        """Render paths and logging settings."""
        st.markdown("**📁 Directories**")
        
        st.text_input("Input", value="data/input", key="cfg_input")
        st.text_input("Output", value="data/output", key="cfg_output")
        st.text_input("Logs", value="logs", key="cfg_logs")
        
        st.markdown("**📝 Logging**")
        
        st.selectbox(
            "Log Level",
            ["DEBUG", "INFO", "WARNING", "ERROR"],
            index=1,
            key="cfg_log_level"
        )
        
        st.checkbox("Console Output", value=True, key="cfg_console")
        st.checkbox("File Output", value=True, key="cfg_file")
    
    def _render_config_management(self):
        """Render save/load/reset options."""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Save", use_container_width=True, type="primary"):
                self._save_config_to_file()
                st.success("Saved!")
        
        with col2:
            if st.button("🔄 Load", use_container_width=True):
                self._load_config_from_file()
                st.success("Loaded!")
        
        with col3:
            if st.button("🔙 Reset", use_container_width=True):
                st.session_state.config_settings = self.DEFAULT_CONFIG.copy()
                st.success("Reset!")
        
        # Export/Import
        config_json = json.dumps(st.session_state.config_settings, indent=2)
        st.download_button(
            "📥 Export JSON",
            config_json,
            f"config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
        
        # Preview
        with st.expander("🔍 Preview Config"):
            st.json(st.session_state.config_settings)
    
    def _save_config_to_file(self):
        """Save to config.yaml."""
        try:
            with open('config.yaml', 'w') as f:
                yaml.dump(st.session_state.config_settings, f)
            
            st.session_state.config_history.append({
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'action': 'Saved'
            })
            st.session_state.config_modified = False
        except Exception as e:
            st.error(f"Error: {e}")
    
    def _load_config_from_file(self):
        """Load from config.yaml."""
        try:
            if Path('config.yaml').exists():
                with open('config.yaml', 'r') as f:
                    st.session_state.config_settings = yaml.safe_load(f)
                
                st.session_state.config_history.append({
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'action': 'Loaded'
                })
                st.session_state.config_modified = False
        except Exception as e:
            st.error(f"Error: {e}")


def main():
    """Standalone configuration panel."""
    st.title("⚙️ System Configuration")
    panel = AdvancedConfigPanel()
    panel.render()


if __name__ == "__main__":
    main()

