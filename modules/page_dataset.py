"""
Dataset Management Page Module
Handles dataset upload and management with authentication
"""
import streamlit as st
import pandas as pd
import os

def _20221310101_render_dataset_page():
    """Render the dataset management page"""
    st.markdown("""
        <div class="title-container">
            <div style="background: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; display: inline-block;">
                <i class="fas fa-database" style="font-size: 64px; margin-bottom: 16px;"></i>
            </div>
            <h1 style="color: #ffffff; margin: 0; font-weight: 800;">Dataset Management</h1>
            <p style="color: #ffffff; font-size: 1.2rem; margin-top: 8px;">Upload and Manage Training Data</p>
        </div>
    """, unsafe_allow_html=True)

    # Authentication
    if not st.session_state.authenticated:
        st.markdown("### <i class='fas fa-lock'></i> Authentication Required", unsafe_allow_html=True)
        password = st.text_input("Enter Password", type="password")

        if st.button("Login", use_container_width=True):
            if password == "password":
                st.session_state.authenticated = True
                st.success("Authentication successful!")
                st.rerun()
            else:
                st.error("Incorrect password")
    else:
        st.markdown("### <i class='fas fa-upload'></i> Upload Dataset", unsafe_allow_html=True)

        uploaded_file = st.file_uploader("Choose CSV file", type="csv")

        if uploaded_file:
            df = pd.read_csv(uploaded_file)
            st.success(f"<i class='fas fa-check-circle'></i> File uploaded: {uploaded_file.name}", unsafe_allow_html=True)
            st.dataframe(df.head(10))

            if st.button("Save to Database", use_container_width=True):
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                save_path = os.path.join(base_dir, uploaded_file.name)
                df.to_csv(save_path, index=False)
                st.success(f"Dataset saved successfully!")

        if st.button("<i class='fas fa-sign-out-alt'></i> Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.rerun()
