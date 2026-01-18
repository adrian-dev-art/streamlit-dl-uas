"""
Sidebar Navigation Module
Handles sidebar rendering and navigation
"""
import streamlit as st

def _20221310101_render_sidebar():
    """Render sidebar with navigation"""
    with st.sidebar:
        st.markdown("""
            <div style="text-align: center; padding: 20px 0;">
                <div style="background: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; display: inline-block;">
                </div>
                <h2 style="margin-top: 12px; font-weight: 700; color: #ffffff;">Dashboard</h2>
                <p style="color: #ffffff; font-size: 14px;">Sentiment Analysis Platform</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Navigation
        st.markdown("### Navigation", unsafe_allow_html=True)

        if st.button("Article Analysis", use_container_width=True):
            st.session_state.current_page = 'Article Analysis'
            st.rerun()

        if st.button("NLP Framework", use_container_width=True):
            st.session_state.current_page = 'CRISP-DM'
            st.rerun()

        if st.button("Dataset Management", use_container_width=True):
            st.session_state.current_page = 'Dataset'
            st.rerun()

        st.markdown("---")

        # Footer
        st.markdown("""
            <div style="margin-top: auto; padding: 16px; background: rgba(30, 41, 59, 0.6); border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.1); backdrop-filter: blur(10px);">
                <p style="margin: 0; color: #ffffff; font-size: 12px; text-align: center;">
                    UAS Deep Learning 2026<br>
                    <strong>NIM:</strong> 20221310101
                </p>
            </div>
        """, unsafe_allow_html=True)
