"""
Configuration module for Streamlit Dashboard
Contains all shared configurations, constants, and settings
"""
import streamlit as st
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def _20221310101_set_page_config():
    """Set Streamlit page configuration"""
    st.set_page_config(
        page_title="Sentiment Analysis Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )

def _20221310101_load_custom_css():
    """Load custom CSS styling for the dashboard - PREMIUM MODERN THEME"""
    st.markdown("""
        <style>
        /* Import fonts */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Inter:wght@300;400;600&display=swap');
        @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');

        :root {
            --primary-gradient: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%);
            --secondary-gradient: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%);
            --glass-bg: rgba(30, 41, 59, 0.7);
            --glass-border: rgba(255, 255, 255, 0.1);
            --text-primary: #ffffff;
            --text-secondary: #ffffff;
            --bg-dark: #0f172a;
            --success: #10b981;
            --danger: #ef4444;
            --warning: #f59e0b;
        }

        /* Global Reset & Typography */
        * {
            font-family: 'Outfit', 'Inter', sans-serif;
        }

        .stApp {
            background-color: var(--bg-dark);
            background-image:
                radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.15) 0px, transparent 50%),
                radial-gradient(at 100% 0%, rgba(6, 182, 212, 0.15) 0px, transparent 50%);
            background-attachment: fixed;
        }

        h1, h2, h3, h4, h5, h6 {
            color: #ffffff !important;
            font-weight: 700;
            letter-spacing: -0.02em;
        }

        p, li, span, label, div {
            color: #ffffff !important;
            line-height: 1.6;
        }

        /* Target Streamlit specific elements that might inherit default colors */
        [data-testid="stMarkdownContainer"],
        [data-testid="stMetricValue"],
        [data-testid="stMetricLabel"],
        [data-testid="stText"],
        .stMarkdown,
        .stText {
            color: #ffffff !important;
        }

        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: rgba(15, 23, 42, 0.95);
            border-right: 1px solid var(--glass-border);
            backdrop-filter: blur(10px);
        }

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #ffffff;
        }

        /* Card Components */
        .metric-card, .article-card, .database-card {
            background: var(--glass-bg);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
            padding: 24px;
            margin-bottom: 24px;
            transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
        }

        .metric-card:hover, .article-card:hover, .database-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.4);
            border-color: rgba(99, 102, 241, 0.3);
        }

        /* Title Container */
        .title-container {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
            border: 1px solid rgba(99, 102, 241, 0.2);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            padding: 40px;
            text-align: center;
            margin-bottom: 40px;
            position: relative;
            overflow: hidden;
        }

        .title-container::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.5), transparent);
        }

        /* Comment Cards */
        .comment-card {
            background: rgba(30, 41, 59, 0.6);
            padding: 16px;
            border-radius: 12px;
            margin-bottom: 12px;
            border: 1px solid var(--glass-border);
            transition: all 0.2s ease;
        }

        .comment-card:hover {
            transform: translateX(4px);
            background: rgba(30, 41, 59, 0.6);
        }

        .positive-card { border-left: 4px solid var(--success); background: rgba(16, 185, 129, 0.05); }
        .negative-card { border-left: 4px solid var(--danger); background: rgba(239, 68, 68, 0.05); }
        .neutral-card { border-left: 4px solid #94a3b8; background: rgba(148, 163, 184, 0.05); }

        /* Buttons */
        .stButton > button {
            background: var(--primary-gradient);
            color: white;
            border-radius: 12px;
            border: none;
            padding: 0.6rem 1.2rem;
            font-weight: 600;
            letter-spacing: 0.02em;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
            text-transform: uppercase;
            font-size: 0.85rem;
        }

        .stButton > button:hover {
            background: linear-gradient(135deg, #4f46e5 0%, #2563eb 100%);
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(99, 102, 241, 0.4);
        }

        .stButton > button:active {
            transform: translateY(0);
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: rgba(30, 41, 59, 0.3);
            padding: 8px;
            border-radius: 16px;
        }

        .stTabs [data-baseweb="tab"] {
            background-color: transparent;
            border-radius: 10px;
            padding: 8px 16px;
            color: #ffffff;
            border: none;
            transition: all 0.2s;
        }

        .stTabs [aria-selected="true"] {
            background: var(--glass-bg);
            color: var(--text-primary);
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        }

        /* Inputs */
        .stTextInput > div > div > input, .stTextArea > div > div > textarea {
            background-color: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            color: var(--text-primary);
            padding: 12px;
            transition: all 0.3s;
        }

        .stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
            border-color: #6366f1;
            box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2);
            background-color: rgba(15, 23, 42, 0.8);
        }

        /* Dataframes */
        [data-testid="stDataFrame"] {
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            overflow: hidden;
        }

        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)

def _20221310101_initialize_session_state():
    """Initialize session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'Article Analysis'
