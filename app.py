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

import streamlit as st
# Import modular components with NIM prefix
from modules import (
    set_page_config as _20221310101_set_page_config,
    load_custom_css as _20221310101_load_custom_css,
    initialize_session_state as _20221310101_initialize_session_state,
    render_sidebar as _20221310101_render_sidebar,
    render_article_analysis_page as _20221310101_render_article_analysis_page,
    render_crisp_dm_page as _20221310101_render_crisp_dm_page,
    render_dataset_page as _20221310101_render_dataset_page
)

def _20221310101_main():
    """Main application entry point"""
    # Configuration
    _20221310101_set_page_config()
    _20221310101_load_custom_css()
    _20221310101_initialize_session_state()

    # Sidebar Navigation
    _20221310101_render_sidebar()

    # Page Routing
    current_page = st.session_state.current_page

    if current_page == 'Article Analysis':
        _20221310101_render_article_analysis_page()
    elif current_page == 'CRISP-DM':
        _20221310101_render_crisp_dm_page()
    elif current_page == 'Dataset':
        _20221310101_render_dataset_page()

if __name__ == "__main__":
    _20221310101_main()
