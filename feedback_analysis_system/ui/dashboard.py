"""
Main Streamlit Dashboard for the Feedback Analysis System.
Real-time monitoring and control interface for feedback processing.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, Dict, Any, List
import sys
import os
from pathlib import Path
from datetime import datetime
import json
import time

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ui.config_panel import ConfigPanel
from ui.analytics import Analytics

# Import the main system
from main import FeedbackAnalysisSystem
from agents import (
    CSVReaderAgent,
    FeedbackClassifierAgent,
    BugAnalysisAgent,
    FeatureExtractorAgent,
    TicketCreatorAgent,
    QualityCriticAgent
)
from utils import Config, setup_logger

# Initialize logger
logger = setup_logger()


class Dashboard:
    """
    Main dashboard class for the Streamlit UI.
    
    Provides real-time monitoring, processing control, and analytics.
    """
    
    def __init__(self):
        self.config_panel = ConfigPanel()
        self.analytics = Analytics()
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize session state variables."""
        if 'processing_history' not in st.session_state:
            st.session_state.processing_history = []
        
        if 'agent_status' not in st.session_state:
            st.session_state.agent_status = {
                'CSV Reader': 'Ready',
                'Classifier': 'Ready',
                'Bug Analyst': 'Ready',
                'Feature Extractor': 'Ready',
                'Ticket Creator': 'Ready',
                'Quality Critic': 'Ready'
            }
        
        if 'current_tickets' not in st.session_state:
            st.session_state.current_tickets = pd.DataFrame()
        
        if 'processing_stats' not in st.session_state:
            st.session_state.processing_stats = None
    
    def render(self):
        """Render the main dashboard."""
        st.set_page_config(
            page_title="AI Feedback Analysis System",
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Header
        st.title("🤖 Intelligent User Feedback Analysis System")
        st.markdown("---")
        
        # Sidebar
        with st.sidebar:
            st.header("⚙️ Configuration")
            self.config_panel.render()
            
            st.markdown("---")
            st.header("📊 Quick Stats")
            self._render_quick_stats()
        
        # Main content
        tab1, tab2, tab3, tab4 = st.tabs([
            "📤 Upload & Process", 
            "📊 Analytics", 
            "🎫 Tickets", 
            "📈 Reports"
        ])
        
        with tab1:
            self._render_upload_section()
        
        with tab2:
            self.analytics.render_analytics()
        
        with tab3:
            self._render_tickets_section()
        
        with tab4:
            self._render_reports_section()
    
    def _render_quick_stats(self):
        """Render quick statistics in sidebar."""
        if 'stats' in st.session_state:
            stats = st.session_state.stats
            st.metric("Total Feedback", stats.get('total', 0))
            st.metric("Bugs Found", stats.get('bugs', 0))
            st.metric("Features", stats.get('features', 0))
            st.metric("Tickets Created", stats.get('tickets', 0))
        else:
            st.info("No data processed yet")
    
    def _render_upload_section(self):
        """Render the file upload and processing section."""
        st.header("Upload Feedback Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📁 App Store Reviews")
            app_store_file = st.file_uploader(
                "Upload CSV file with app store reviews",
                type=['csv'],
                key='app_store'
            )
            if app_store_file:
                st.success(f"Loaded: {app_store_file.name}")
                df = pd.read_csv(app_store_file)
                st.dataframe(df.head(), use_container_width=True)
        
        with col2:
            st.subheader("📧 Support Emails")
            support_file = st.file_uploader(
                "Upload CSV file with support emails",
                type=['csv'],
                key='support'
            )
            if support_file:
                st.success(f"Loaded: {support_file.name}")
                df = pd.read_csv(support_file)
                st.dataframe(df.head(), use_container_width=True)
        
        st.markdown("---")
        
        # Process button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🚀 Start Analysis", use_container_width=True, type="primary"):
                if app_store_file or support_file:
                    with st.spinner("Processing feedback..."):
                        self._process_feedback(app_store_file, support_file)
                else:
                    st.warning("Please upload at least one CSV file")
    
    def _process_feedback(self, app_store_file: Optional, support_file: Optional):
        """Process uploaded feedback files."""
        # Placeholder for actual processing logic
        st.success("✅ Analysis complete!")
        st.info("Check the Analytics and Tickets tabs for results")
        
        # Store dummy stats for demo
        st.session_state.stats = {
            'total': 150,
            'bugs': 45,
            'features': 38,
            'tickets': 83
        }
    
    def _render_tickets_section(self):
        """Render the tickets view section."""
        st.header("Generated Tickets")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            ticket_type = st.selectbox("Type", ["All", "Bug", "Feature", "Improvement"])
        with col2:
            priority = st.selectbox("Priority", ["All", "Critical", "High", "Medium", "Low"])
        with col3:
            status = st.selectbox("Status", ["All", "Open", "In Progress", "Resolved"])
        
        # Display tickets
        st.markdown("---")
        
        # Placeholder for actual tickets
        if 'tickets' in st.session_state:
            df = st.session_state.tickets
            st.dataframe(df, use_container_width=True)
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Tickets CSV",
                data=csv,
                file_name="tickets.csv",
                mime="text/csv"
            )
        else:
            st.info("No tickets generated yet. Process some feedback first!")
    
    def _render_reports_section(self):
        """Render the reports section."""
        st.header("Reports & Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Trend Analysis")
            st.info("Coming soon: Feedback trends over time")
        
        with col2:
            st.subheader("🎯 Action Items")
            st.info("Coming soon: Prioritized action recommendations")
        
        st.markdown("---")
        
        st.subheader("📝 Executive Summary")
        st.info("Coming soon: AI-generated executive summary of feedback analysis")


def main():
    """Main entry point for the dashboard."""
    dashboard = Dashboard()
    dashboard.render()


if __name__ == "__main__":
    main()

