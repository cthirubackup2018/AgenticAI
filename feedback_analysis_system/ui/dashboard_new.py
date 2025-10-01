"""
Comprehensive Streamlit Dashboard for the Feedback Analysis System.
Real-time monitoring and control interface with full functionality.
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

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ui.config_panel import ConfigPanel
from ui.analytics import Analytics
from main import FeedbackAnalysisSystem
from utils import setup_logger

logger = setup_logger()


# Page configuration
st.set_page_config(
    page_title="AI Feedback Analysis System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Initialize session state
if 'processing_history' not in st.session_state:
    st.session_state.processing_history = []

if 'agent_status' not in st.session_state:
    st.session_state.agent_status = {
        'CSV Reader': '🟢 Ready',
        'Classifier': '🟢 Ready',
        'Bug Analyst': '🟢 Ready',
        'Feature Extractor': '🟢 Ready',
        'Ticket Creator': '🟢 Ready',
        'Quality Critic': '🟢 Ready'
    }

if 'current_tickets' not in st.session_state:
    st.session_state.current_tickets = pd.DataFrame()

if 'processing_stats' not in st.session_state:
    st.session_state.processing_stats = None

if 'last_processing_time' not in st.session_state:
    st.session_state.last_processing_time = None


# Custom CSS
st.markdown("""
<style>
    .big-metric {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .status-good {
        color: #00C851;
        font-weight: bold;
    }
    .status-warning {
        color: #ffbb33;
        font-weight: bold;
    }
    .status-error {
        color: #ff4444;
        font-weight: bold;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ddd;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# Header
st.title("🤖 Intelligent User Feedback Analysis System")
st.markdown("**Multi-Agent AI System** | Powered by CrewAI")
st.markdown("---")


# Sidebar
with st.sidebar:
    st.header("⚙️ System Control")
    
    # Agent Status
    st.subheader("🤖 Agent Status")
    for agent_name, status in st.session_state.agent_status.items():
        st.markdown(f"**{agent_name}**: {status}")
    
    st.markdown("---")
    
    # Quick Stats
    st.subheader("📊 Quick Stats")
    
    if st.session_state.processing_stats:
        stats = st.session_state.processing_stats
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total", stats['input']['total_feedback'])
            st.metric("Bugs", stats['analysis']['bugs_analyzed'])
        with col2:
            st.metric("Approved", stats['tickets']['approved'])
            st.metric("Features", stats['analysis']['features_analyzed'])
    else:
        st.info("No processing data yet")
    
    st.markdown("---")
    
    # Configuration
    with st.expander("⚙️ Configuration"):
        config_panel = ConfigPanel()
        config_panel.render()


# Main content tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "📤 Process Feedback",
    "🎫 Tickets",
    "📈 Analytics",
    "🔍 Review & Approve"
])


# TAB 1: OVERVIEW
with tab1:
    st.header("System Overview")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    if st.session_state.processing_stats:
        stats = st.session_state.processing_stats
        
        with col1:
            st.metric(
                "Total Feedback",
                stats['input']['total_feedback'],
                delta=None
            )
        
        with col2:
            st.metric(
                "Tickets Created",
                stats['tickets']['total_created'],
                delta=None
            )
        
        with col3:
            st.metric(
                "Approval Rate",
                f"{stats['tickets']['approval_rate']:.1f}%",
                delta=None
            )
        
        with col4:
            st.metric(
                "Avg Quality",
                f"{stats['quality']['avg_quality_score']:.1f}/10",
                delta=None
            )
    else:
        with col1:
            st.metric("Total Feedback", 0)
        with col2:
            st.metric("Tickets Created", 0)
        with col3:
            st.metric("Approval Rate", "0%")
        with col4:
            st.metric("Avg Quality", "0/10")
    
    st.markdown("---")
    
    # Agent Performance Indicators
    st.subheader("🤖 Agent Performance")
    
    cols = st.columns(6)
    agent_names = ['CSV Reader', 'Classifier', 'Bug Analyst', 'Feature Extractor', 'Ticket Creator', 'Quality Critic']
    
    for col, agent_name in zip(cols, agent_names):
        with col:
            status = st.session_state.agent_status.get(agent_name, '🟢 Ready')
            st.markdown(f"**{agent_name}**")
            st.markdown(f"{status}")
    
    st.markdown("---")
    
    # Recent Activity
    st.subheader("📜 Recent Processing Activity")
    
    if st.session_state.processing_history:
        history_df = pd.DataFrame(st.session_state.processing_history)
        history_df = history_df.sort_values('timestamp', ascending=False).head(10)
        st.dataframe(history_df[['timestamp', 'file', 'status', 'tickets_created', 'duration']], use_container_width=True)
    else:
        st.info("No processing history yet. Upload and process a file to get started!")
    
    # Processing Stats
    if st.session_state.processing_stats:
        st.markdown("---")
        st.subheader("📊 Latest Processing Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Classification Distribution**")
            dist = stats['classification']['distribution']
            if dist:
                fig = px.pie(
                    values=list(dist.values()),
                    names=list(dist.keys()),
                    title='Feedback Categories',
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**Ticket Priority Distribution**")
            # Create sample priority data from quality report
            if 'quality' in stats and 'quality_distribution' in stats['quality']:
                quality_dist = stats['quality']['quality_distribution']
                fig = px.bar(
                    x=list(quality_dist.keys()),
                    y=list(quality_dist.values()),
                    title='Quality Distribution',
                    labels={'x': 'Quality Level', 'y': 'Count'},
                    color=list(quality_dist.values()),
                    color_continuous_scale='RdYlGn'
                )
                st.plotly_chart(fig, use_container_width=True)


# TAB 2: PROCESS FEEDBACK
with tab2:
    st.header("📤 Process Feedback")
    
    # File Upload Section
    st.subheader("Upload Feedback Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📱 App Store Reviews**")
        app_store_file = st.file_uploader(
            "Upload CSV file with app store reviews",
            type=['csv'],
            key='app_store',
            help="Expected columns: review_id, platform, rating, review_text, user_name, date, app_version"
        )
        
        if app_store_file:
            st.success(f"✅ Loaded: {app_store_file.name}")
            try:
                preview_df = pd.read_csv(app_store_file)
                st.dataframe(preview_df.head(5), use_container_width=True)
                st.info(f"Preview: {len(preview_df)} rows, {len(preview_df.columns)} columns")
                # Reset file pointer
                app_store_file.seek(0)
            except Exception as e:
                st.error(f"Error reading file: {e}")
    
    with col2:
        st.markdown("**📧 Support Emails**")
        support_file = st.file_uploader(
            "Upload CSV file with support emails",
            type=['csv'],
            key='support',
            help="Expected columns: email_id, subject, body, sender_email, timestamp, priority"
        )
        
        if support_file:
            st.success(f"✅ Loaded: {support_file.name}")
            try:
                preview_df = pd.read_csv(support_file)
                st.dataframe(preview_df.head(5), use_container_width=True)
                st.info(f"Preview: {len(preview_df)} rows, {len(preview_df.columns)} columns")
                support_file.seek(0)
            except Exception as e:
                st.error(f"Error reading file: {e}")
    
    st.markdown("---")
    
    # Processing Options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        file_type = st.selectbox(
            "File Type",
            ["Auto-detect", "App Reviews", "Support Emails"],
            help="Let system auto-detect or specify explicitly"
        )
    
    with col2:
        min_confidence = st.slider(
            "Min Confidence",
            min_value=0.0,
            max_value=1.0,
            value=0.6,
            step=0.1,
            help="Minimum classification confidence threshold"
        )
    
    with col3:
        quality_threshold = st.slider(
            "Quality Threshold",
            min_value=1,
            max_value=10,
            value=7,
            help="Minimum quality score for auto-approval"
        )
    
    # Process Button
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        process_button = st.button(
            "🚀 Start Analysis",
            use_container_width=True,
            type="primary",
            disabled=(app_store_file is None and support_file is None)
        )
    
    # Process the file
    if process_button:
        file_to_process = app_store_file or support_file
        file_type_map = {
            "Auto-detect": "auto",
            "App Reviews": "app_reviews",
            "Support Emails": "support_emails"
        }
        
        with st.spinner("🔄 Processing feedback... This may take a moment..."):
            try:
                # Save uploaded file temporarily
                temp_file = Path(f"temp_{file_to_process.name}")
                with open(temp_file, 'wb') as f:
                    f.write(file_to_process.getbuffer())
                
                # Initialize system
                system = FeedbackAnalysisSystem()
                
                # Update agent status
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Process
                start_time = time.time()
                
                status_text.text("Step 1/6: Reading CSV...")
                st.session_state.agent_status['CSV Reader'] = '🟡 Processing'
                progress_bar.progress(1/6)
                time.sleep(0.5)
                
                result = system.process_feedback(
                    str(temp_file),
                    file_type=file_type_map[file_type]
                )
                
                duration = time.time() - start_time
                
                # Update session state
                if result['success']:
                    st.session_state.processing_stats = result['statistics']
                    
                    # Load approved tickets
                    if 'approved' in result['output_files']:
                        st.session_state.current_tickets = pd.read_csv(result['output_files']['approved'])
                    
                    # Add to history
                    st.session_state.processing_history.append({
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'file': file_to_process.name,
                        'status': '✅ Success',
                        'tickets_created': result['statistics']['tickets']['total_created'],
                        'duration': f"{duration:.2f}s"
                    })
                    
                    # Reset agent status
                    for agent in st.session_state.agent_status:
                        st.session_state.agent_status[agent] = '🟢 Ready'
                    
                    progress_bar.progress(1.0)
                    status_text.text("✅ Processing complete!")
                    
                    st.success(f"✅ Successfully processed {file_to_process.name}!")
                    st.balloons()
                    
                    # Show summary
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Input", result['statistics']['input']['total_feedback'])
                    with col2:
                        st.metric("Approved", result['statistics']['tickets']['approved'])
                    with col3:
                        st.metric("Quality", f"{result['statistics']['quality']['avg_quality_score']}/10")
                    with col4:
                        st.metric("Duration", f"{duration:.2f}s")
                else:
                    st.error(f"❌ Processing failed: {result.get('error')}")
                
                # Cleanup
                if temp_file.exists():
                    temp_file.unlink()
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                logger.error(f"Dashboard processing error: {e}", exc_info=True)


# TAB 3: TICKETS
with tab3:
    st.header("🎫 Generated Tickets")
    
    # Load tickets if available
    if not st.session_state.current_tickets.empty:
        df = st.session_state.current_tickets
        
        # Filters
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            categories = ['All'] + df['category'].unique().tolist() if 'category' in df.columns else ['All']
            selected_category = st.selectbox("Category", categories)
        
        with col2:
            priorities = ['All'] + df['priority'].unique().tolist() if 'priority' in df.columns else ['All']
            selected_priority = st.selectbox("Priority", priorities)
        
        with col3:
            teams = ['All'] + df['assignee_suggestion'].unique().tolist() if 'assignee_suggestion' in df.columns else ['All']
            selected_team = st.selectbox("Team", teams)
        
        with col4:
            search_term = st.text_input("🔍 Search", placeholder="Search titles...")
        
        # Apply filters
        filtered_df = df.copy()
        
        if selected_category != 'All':
            filtered_df = filtered_df[filtered_df['category'] == selected_category]
        
        if selected_priority != 'All':
            filtered_df = filtered_df[filtered_df['priority'] == selected_priority]
        
        if selected_team != 'All':
            filtered_df = filtered_df[filtered_df['assignee_suggestion'] == selected_team]
        
        if search_term:
            filtered_df = filtered_df[filtered_df['title'].str.contains(search_term, case=False, na=False)]
        
        st.info(f"Showing {len(filtered_df)} of {len(df)} tickets")
        
        # Display tickets
        if not filtered_df.empty:
            # Select columns to display
            display_cols = ['ticket_id', 'category', 'priority', 'title', 'assignee_suggestion', 'estimated_effort']
            display_cols = [col for col in display_cols if col in filtered_df.columns]
            
            st.dataframe(
                filtered_df[display_cols],
                use_container_width=True,
                hide_index=True
            )
            
            # Ticket details expander
            st.markdown("---")
            st.subheader("Ticket Details")
            
            if len(filtered_df) > 0:
                selected_ticket_id = st.selectbox(
                    "Select ticket to view details",
                    filtered_df['ticket_id'].tolist()
                )
                
                ticket = filtered_df[filtered_df['ticket_id'] == selected_ticket_id].iloc[0]
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"### {ticket['title']}")
                    st.markdown(f"**ID:** {ticket['ticket_id']}")
                    st.markdown(f"**Category:** {ticket['category']}")
                    st.markdown(f"**Priority:** {ticket['priority']}")
                    
                    if 'description' in ticket:
                        st.markdown("**Description:**")
                        st.markdown(ticket['description'])
                
                with col2:
                    st.markdown("**Metadata**")
                    st.markdown(f"**Source:** {ticket.get('source_id', 'N/A')}")
                    st.markdown(f"**Type:** {ticket.get('source_type', 'N/A')}")
                    st.markdown(f"**Assignee:** {ticket.get('assignee_suggestion', 'N/A')}")
                    st.markdown(f"**Effort:** {ticket.get('estimated_effort', 'N/A')}")
                    st.markdown(f"**Created:** {ticket.get('created_timestamp', 'N/A')}")
                    
                    if 'labels' in ticket:
                        st.markdown(f"**Labels:** {ticket['labels']}")
            
            # Download
            st.markdown("---")
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Filtered Tickets",
                data=csv,
                file_name=f"filtered_tickets_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("No tickets match the selected filters.")
    else:
        st.info("📝 No tickets generated yet. Process some feedback in the 'Process Feedback' tab!")


# TAB 4: ANALYTICS
with tab4:
    st.header("📈 Analytics & Insights")
    
    if st.session_state.processing_stats:
        stats = st.session_state.processing_stats
        
        # Performance Metrics
        st.subheader("⚡ Performance Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Duration", f"{stats['performance']['duration_seconds']:.2f}s")
        with col2:
            st.metric("Throughput", f"{stats['performance']['items_per_second']:.1f} items/s")
        with col3:
            st.metric("Avg Confidence", f"{stats['classification']['avg_confidence']:.2f}")
        with col4:
            st.metric("Quality Score", f"{stats['quality']['avg_quality_score']}/10")
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Bug Severity Distribution")
            if stats['analysis']['bug_severity_distribution']:
                severity_data = stats['analysis']['bug_severity_distribution']
                # Filter out zeros
                severity_data = {k: v for k, v in severity_data.items() if v > 0}
                
                if severity_data:
                    fig = px.bar(
                        x=list(severity_data.keys()),
                        y=list(severity_data.values()),
                        labels={'x': 'Severity', 'y': 'Count'},
                        color=list(severity_data.values()),
                        color_continuous_scale='Reds'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No bugs analyzed")
            else:
                st.info("No bug severity data available")
        
        with col2:
            st.subheader("Feature Complexity Distribution")
            if stats['analysis']['feature_complexity_distribution']:
                complexity_data = stats['analysis']['feature_complexity_distribution']
                # Filter out zeros
                complexity_data = {k: v for k, v in complexity_data.items() if v > 0}
                
                if complexity_data:
                    fig = px.bar(
                        x=list(complexity_data.keys()),
                        y=list(complexity_data.values()),
                        labels={'x': 'Complexity', 'y': 'Count'},
                        color=list(complexity_data.values()),
                        color_continuous_scale='Blues'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No features analyzed")
            else:
                st.info("No feature complexity data available")
        
        # Detailed Statistics
        st.markdown("---")
        st.subheader("📊 Detailed Statistics")
        
        with st.expander("View Full Statistics"):
            st.json(stats)
    
    else:
        st.info("📊 No analytics data available. Process some feedback first!")


# TAB 5: REVIEW & APPROVE
with tab5:
    st.header("🔍 Manual Review & Approval")
    
    # Check for tickets needing review
    review_file = Path("data/output/tickets_needing_review.csv")
    
    if review_file.exists():
        tickets_to_review = pd.read_csv(review_file)
        
        st.warning(f"⚠️  {len(tickets_to_review)} tickets need manual review")
        
        if len(tickets_to_review) > 0:
            # Select ticket to review
            ticket_idx = st.selectbox(
                "Select ticket to review",
                range(len(tickets_to_review)),
                format_func=lambda x: f"{tickets_to_review.iloc[x]['ticket_id']} - {tickets_to_review.iloc[x]['title']}"
            )
            
            ticket = tickets_to_review.iloc[ticket_idx]
            
            st.markdown("---")
            
            # Display ticket details
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"## {ticket['title']}")
                st.markdown(f"**ID:** {ticket['ticket_id']}")
                st.markdown(f"**Category:** {ticket['category']}")
                st.markdown(f"**Priority:** {ticket['priority']}")
                
                st.markdown("### Description")
                st.markdown(ticket['description'])
            
            with col2:
                st.markdown("### Metadata")
                st.markdown(f"**Source:** {ticket.get('source_id')}")
                st.markdown(f"**Type:** {ticket.get('source_type')}")
                st.markdown(f"**Assignee:** {ticket.get('assignee_suggestion')}")
                st.markdown(f"**Effort:** {ticket.get('estimated_effort')}")
                st.markdown(f"**Labels:** {ticket.get('labels')}")
                
                # Technical details
                if 'technical_details' in ticket:
                    try:
                        tech_details = json.loads(ticket['technical_details'])
                        st.markdown("### Technical Details")
                        st.json(tech_details)
                    except:
                        pass
            
            # Review Actions
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("✅ Approve", use_container_width=True, type="primary"):
                    st.success(f"Approved ticket {ticket['ticket_id']}")
                    st.info("In production, this would move the ticket to approved_tickets.csv")
            
            with col2:
                if st.button("✏️ Edit", use_container_width=True):
                    st.info("Edit functionality coming soon!")
            
            with col3:
                if st.button("❌ Reject", use_container_width=True):
                    st.warning(f"Rejected ticket {ticket['ticket_id']}")
                    st.info("In production, this would move the ticket to rejected_tickets.csv")
    else:
        st.success("✅ No tickets need manual review!")
        st.info("All generated tickets passed automatic quality checks.")


# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**🤖 Agents**: 6 specialized AI agents")

with col2:
    if st.session_state.last_processing_time:
        st.markdown(f"**⏱️ Last processed**: {st.session_state.last_processing_time}")
    else:
        st.markdown("**⏱️ Last processed**: Never")

with col3:
    st.markdown("**📊 Status**: System Ready")


# Refresh button
if st.button("🔄 Refresh Dashboard"):
    st.rerun()


def main():
    """Main entry point."""
    # Dashboard is rendered above
    pass


if __name__ == "__main__":
    main()

