"""
Analytics and Visualization Components for the Dashboard.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional


class Analytics:
    """Analytics and visualization component."""
    
    def render_analytics(self):
        """Render the analytics dashboard."""
        st.header("📊 Feedback Analytics")
        
        # Check if data exists
        if 'analysis_data' not in st.session_state:
            st.info("📝 No analysis data available. Please upload and process feedback first.")
            self._render_sample_analytics()
            return
        
        # Render actual analytics
        self._render_category_distribution()
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            self._render_priority_breakdown()
        with col2:
            self._render_sentiment_analysis()
        
        st.markdown("---")
        self._render_timeline_analysis()
    
    def _render_sample_analytics(self):
        """Render sample analytics for demonstration."""
        st.subheader("Sample Analytics (Demo)")
        
        # Sample data
        sample_categories = pd.DataFrame({
            'Category': ['Bug', 'Feature Request', 'Complaint', 'Praise'],
            'Count': [45, 38, 42, 25]
        })
        
        fig = px.pie(
            sample_categories,
            values='Count',
            names='Category',
            title='Feedback Distribution by Category',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Sample priority distribution
        col1, col2 = st.columns(2)
        
        with col1:
            sample_priority = pd.DataFrame({
                'Priority': ['Critical', 'High', 'Medium', 'Low'],
                'Count': [12, 28, 35, 8]
            })
            
            fig = px.bar(
                sample_priority,
                x='Priority',
                y='Count',
                title='Tickets by Priority',
                color='Priority',
                color_discrete_map={
                    'Critical': '#ff4444',
                    'High': '#ff8800',
                    'Medium': '#ffbb33',
                    'Low': '#00C851'
                }
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            sample_sentiment = pd.DataFrame({
                'Sentiment': ['Positive', 'Neutral', 'Negative'],
                'Count': [35, 55, 60]
            })
            
            fig = px.bar(
                sample_sentiment,
                x='Sentiment',
                y='Count',
                title='Sentiment Analysis',
                color='Sentiment',
                color_discrete_map={
                    'Positive': '#00C851',
                    'Neutral': '#ffbb33',
                    'Negative': '#ff4444'
                }
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_category_distribution(self):
        """Render category distribution chart."""
        st.subheader("Category Distribution")
        
        data = st.session_state.get('analysis_data', {})
        categories_df = data.get('categories', pd.DataFrame())
        
        if not categories_df.empty:
            fig = px.pie(
                categories_df,
                values='count',
                names='category',
                title='Feedback by Category'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_priority_breakdown(self):
        """Render priority breakdown chart."""
        st.subheader("Priority Breakdown")
        
        data = st.session_state.get('analysis_data', {})
        priority_df = data.get('priority', pd.DataFrame())
        
        if not priority_df.empty:
            fig = px.bar(
                priority_df,
                x='priority',
                y='count',
                title='Tickets by Priority'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_sentiment_analysis(self):
        """Render sentiment analysis chart."""
        st.subheader("Sentiment Analysis")
        
        data = st.session_state.get('analysis_data', {})
        sentiment_df = data.get('sentiment', pd.DataFrame())
        
        if not sentiment_df.empty:
            fig = px.bar(
                sentiment_df,
                x='sentiment',
                y='count',
                title='Overall Sentiment'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_timeline_analysis(self):
        """Render timeline analysis."""
        st.subheader("Trend Analysis Over Time")
        
        data = st.session_state.get('analysis_data', {})
        timeline_df = data.get('timeline', pd.DataFrame())
        
        if not timeline_df.empty:
            fig = px.line(
                timeline_df,
                x='date',
                y='count',
                color='category',
                title='Feedback Trends'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No timeline data available")
    
    def render_key_metrics(self):
        """Render key metrics cards."""
        col1, col2, col3, col4 = st.columns(4)
        
        metrics = st.session_state.get('metrics', {})
        
        with col1:
            st.metric(
                "Total Feedback",
                metrics.get('total', 0),
                delta=metrics.get('total_delta', 0)
            )
        
        with col2:
            st.metric(
                "Bugs Identified",
                metrics.get('bugs', 0),
                delta=metrics.get('bugs_delta', 0),
                delta_color="inverse"
            )
        
        with col3:
            st.metric(
                "Feature Requests",
                metrics.get('features', 0),
                delta=metrics.get('features_delta', 0)
            )
        
        with col4:
            st.metric(
                "Avg. Sentiment",
                f"{metrics.get('avg_sentiment', 0):.1f}",
                delta=f"{metrics.get('sentiment_delta', 0):.1f}"
            )

