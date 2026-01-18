"""
Main Application Entry Point
Sentiment Analysis Dashboard - UAS Deep Learning 2026

This is the main entry point for the Streamlit application.
All features are modularized in the 'modules' folder for easy editing and maintenance.

Features:
- Article Analysis with Web Scraping
- AI-Powered Sentiment Analysis
- Database Matching
- NLP Framework Methodology
- Dataset Management

Author: NIM 20221310101
Course: UAS Deep Learning 2026
"""

# Import modular components
from modules import (
    set_page_config,
    load_custom_css,
    initialize_session_state,
    render_sidebar,
    render_article_analysis_page,
    render_crisp_dm_page,
    render_dataset_page
)

def main():
    """Main application entry point"""
    # Configuration
    set_page_config()
    load_custom_css()
    initialize_session_state()

    # Sidebar Navigation
    render_sidebar()

    # Page Routing
    current_page = st.session_state.current_page

    if current_page == 'Article Analysis':
        render_article_analysis_page()
    elif current_page == 'CRISP-DM':
        render_crisp_dm_page()
    elif current_page == 'Dataset':
        render_dataset_page()

if __name__ == "__main__":
    import streamlit as st
    main()
