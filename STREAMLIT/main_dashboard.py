import streamlit as st
import pandas as pd
from groq import Groq
import os
import json
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse
import hashlib

load_dotenv()

# Page config
st.set_page_config(
    page_title="Sentiment Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with floating sidebar
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');

    * {
        font-family: 'Inter', sans-serif;
    }

    .main {
        background-color: #0f172a;
        color: #f8fafc;
    }

    .stApp {
        background-color: #0f172a;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
        border-right: 1px solid #334155;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #e2e8f0;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 24px;
        border-radius: 16px;
        border: 1px solid #334155;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        text-align: center;
        transition: transform 0.2s;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4);
    }

    .title-container {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        padding: 48px;
        border-radius: 20px;
        margin-bottom: 32px;
        text-align: center;
        box-shadow: 0 10px 30px rgba(59, 130, 246, 0.3);
    }

    .article-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 28px;
        border-radius: 16px;
        margin-bottom: 24px;
        border-left: 4px solid #3b82f6;
        border: 1px solid #334155;
    }

    .comment-card {
        background: #1e293b;
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 12px;
        border-left: 4px solid;
        border: 1px solid #334155;
        transition: transform 0.2s;
    }

    .comment-card:hover {
        transform: translateX(4px);
    }

    .positive-card {
        border-left-color: #10b981;
    }

    .negative-card {
        border-left-color: #ef4444;
    }

    .neutral-card {
        border-left-color: #94a3b8;
    }

    .database-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 24px;
        border-radius: 16px;
        border-left: 4px solid #f59e0b;
        border: 1px solid #334155;
        margin-bottom: 20px;
    }

    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        border-radius: 12px;
        border: none;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #1e293b;
        border-radius: 8px;
        padding: 12px 20px;
        color: #94a3b8;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
    }

    /* Input styling */
    .stTextInput > div > div > input {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
        color: #e2e8f0;
        padding: 12px;
    }

    .stTextInput > div > div > input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# Session state initialization
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'Article Analysis'

# Sidebar Navigation
with st.sidebar:
    st.markdown("""
        <div style="text-align: center; padding: 20px 0;">
            <i class="fas fa-chart-line" style="font-size: 48px; color: #3b82f6;"></i>
            <h2 style="margin-top: 12px; color: #e2e8f0;">Dashboard</h2>
            <p style="color: #94a3b8; font-size: 14px;">Sentiment Analysis Platform</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Navigation
    st.markdown("### <i class='fas fa-compass'></i> Navigation", unsafe_allow_html=True)

    if st.button("📰 Article Analysis", use_container_width=True):
        st.session_state.current_page = 'Article Analysis'
        st.rerun()

    if st.button("📚 Methodology (CRISP-DM)", use_container_width=True):
        st.session_state.current_page = 'CRISP-DM'
        st.rerun()

    if st.button("📊 Dataset Management", use_container_width=True):
        st.session_state.current_page = 'Dataset'
        st.rerun()

    st.markdown("---")

    # Footer
    st.markdown("""
        <div style="position: fixed; bottom: 20px; padding: 16px; background: #1e293b; border-radius: 12px; border: 1px solid #334155;">
            <p style="margin: 0; color: #64748b; font-size: 12px; text-align: center;">
                <i class="fas fa-graduation-cap"></i> UAS Deep Learning 2026<br>
                <strong>NIM:</strong> 20221310101
            </p>
        </div>
    """, unsafe_allow_html=True)

# Web Scraping Functions
@st.cache_data(ttl=600)
def scrape_article(url):
    """Scrape article content and comments from URL"""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract title
        title = None
        for tag in ['h1', 'h2', 'meta[property="og:title"]', 'title']:
            if '[' in tag:
                element = soup.select_one(tag)
                if element:
                    title = element.get('content', '')
            else:
                element = soup.find(tag)
                if element:
                    title = element.get_text().strip()
            if title:
                break

        # Extract content
        article_text = ""
        for selector in ['article', '.article-content', '.post-content', '.entry-content', '[itemprop="articleBody"]', 'main']:
            content = soup.select_one(selector)
            if content:
                paragraphs = content.find_all('p')
                article_text = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                if article_text:
                    break

        # Extract comments
        comments = []
        for selector in ['.comment-content', '.comment-body', '.comment-text', '[class*="comment"]']:
            comment_elements = soup.select(selector)
            for elem in comment_elements:
                text = elem.get_text().strip()
                if text and len(text) > 20 and not text.startswith(('Reply', 'Share', 'Like')):
                    comments.append(text)
            if comments:
                break

        return {
            'title': title or 'Article Title Not Found',
            'content': article_text or 'Article content could not be extracted',
            'comments': list(dict.fromkeys(comments))[:50]
        }
    except Exception as e:
        return {'title': 'Error', 'content': str(e), 'comments': []}

# AI Analysis Functions
@st.cache_data(ttl=1800)
def analyze_text(text):
    """Analyze text sentiment"""
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": f"""Analyze: "{text[:500]}"
            Return JSON: {{"label": "Positive/Negative/Neutral", "category": "Politik/Ekonomi/etc", "aspect": "Kepemimpinan/etc", "confidence": 85}}"""}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.3
        )
        return json.loads(response.choices[0].message.content)
    except:
        return None

@st.cache_data(ttl=1800)
def extract_keywords(article_content):
    """Extract keywords from article"""
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": f"""Extract 10-15 keywords from: "{article_content[:1500]}"
            Return JSON: {{"keywords": ["word1", "word2", ...]}}"""}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.3
        )
        result = json.loads(response.choices[0].message.content)
        return result.get('keywords', [])
    except:
        return []

@st.cache_data(ttl=600)
def find_relevant_from_database(keywords):
    """Find relevant database entries"""
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(base_dir)

        for path in [os.path.join(parent_dir, 'Prabowo Subianto Labeled.csv'), os.path.join(parent_dir, 'Prabowo Subianto.csv')]:
            if os.path.exists(path):
                df = pd.read_csv(path)
                if 'Text' in df.columns:
                    if 'Label' in df.columns:
                        df['label'] = df['Label']

                    relevant_mask = pd.Series([False] * len(df))
                    for keyword in keywords[:10]:
                        if keyword and len(keyword) > 3:
                            relevant_mask |= df['Text'].astype(str).str.contains(keyword, case=False, na=False, regex=False)

                    relevant_df = df[relevant_mask]
                    if len(relevant_df) > 0:
                        return relevant_df.head(100)
        return None
    except:
        return None

# Render Functions
def render_metrics(df_results):
    """Render metrics"""
    total = len(df_results)
    pos = len(df_results[df_results['sentiment'] == 'Positive'])
    neg = len(df_results[df_results['sentiment'] == 'Negative'])
    neu = len(df_results[df_results['sentiment'] == 'Neutral'])

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f'<div class="metric-card"><i class="fas fa-comments" style="font-size: 24px; color: #3b82f6;"></i><h3 style="margin-top: 12px;">Total</h3><h1 style="color:#3b82f6">{total}</h1></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card"><i class="fas fa-thumbs-up" style="font-size: 24px; color: #10b981;"></i><h3 style="margin-top: 12px;">Positive</h3><h1 style="color:#10b981">{pos}</h1><p>{(pos/total*100):.1f}%</p></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card"><i class="fas fa-thumbs-down" style="font-size: 24px; color: #ef4444;"></i><h3 style="margin-top: 12px;">Negative</h3><h1 style="color:#ef4444">{neg}</h1><p>{(neg/total*100):.1f}%</p></div>', unsafe_allow_html=True)
    with m4:
        st.markdown(f'<div class="metric-card"><i class="fas fa-minus-circle" style="font-size: 24px; color: #94a3b8;"></i><h3 style="margin-top: 12px;">Neutral</h3><h1 style="color:#94a3b8">{neu}</h1><p>{(neu/total*100):.1f}%</p></div>', unsafe_allow_html=True)

def render_visualizations(df_results):
    """Render visualizations"""
    st.markdown("### <i class='fas fa-chart-pie'></i> Visual Analysis", unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        fig_pie = px.pie(df_results, names='sentiment', color='sentiment',
                        color_discrete_map={'Positive':'#10b981', 'Negative':'#ef4444', 'Neutral':'#94a3b8'},
                        title="Sentiment Distribution", hole=0.4)
        fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig_pie, use_container_width=True)

    with c2:
        cat_counts = df_results['category'].value_counts().head(10)
        fig_cat = px.bar(x=cat_counts.index, y=cat_counts.values, title="Top Categories",
                        labels={'x': 'Category', 'y': 'Count'}, color=cat_counts.values, color_continuous_scale='Viridis')
        fig_cat.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white', showlegend=False)
        st.plotly_chart(fig_cat, use_container_width=True)

# ==================== PAGE: ARTICLE ANALYSIS ====================
if st.session_state.current_page == 'Article Analysis':
    st.markdown("""
        <div class="title-container">
            <i class="fas fa-newspaper" style="font-size: 64px; color: white; margin-bottom: 16px;"></i>
            <h1 style="color: white; margin: 0;">Article Sentiment Analysis</h1>
            <p style="color: #bfdbfe; font-size: 1.2rem; margin-top: 8px;">AI-Powered Public Opinion Dashboard</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("## <i class='fas fa-link'></i> Input Article URL", unsafe_allow_html=True)

    article_url = st.text_input(
        "Enter Article URL",
        placeholder="https://www.kompas.id/artikel/penguasaan-data-dalam-debat-capres-jadi-perhatian-warganet",
        label_visibility="collapsed"
    )

    if st.button("<i class='fas fa-play-circle'></i> Analyze Article", use_container_width=True, type="primary"):
        if article_url.strip():
            with st.spinner("Analyzing article..."):
                scraped_data = scrape_article(article_url)

                st.markdown("---")
                st.markdown("## <i class='fas fa-file-alt'></i> Article Information", unsafe_allow_html=True)
                st.markdown(f"""
                    <div class="article-card">
                        <h3 style="color: #3b82f6; margin-top: 0;"><i class="fas fa-heading"></i> {scraped_data['title']}</h3>
                        <p style="color: #94a3b8; font-size: 0.9rem;"><i class="fas fa-link"></i> {article_url}</p>
                        <p style="color: #e2e8f0; margin-top: 15px;">{scraped_data['content'][:500]}...</p>
                        <p style="color: #64748b; font-size: 0.85rem; margin-top: 10px;">
                            <i class="fas fa-file-text"></i> {len(scraped_data['content'])} characters |
                            <i class="fas fa-comments"></i> {len(scraped_data['comments'])} comments extracted
                        </p>
                    </div>
                """, unsafe_allow_html=True)

                # Comments Analysis
                if scraped_data['comments']:
                    st.markdown("## <i class='fas fa-comments'></i> Comment Analysis", unsafe_allow_html=True)
                    st.success("Comments found! Analyzing each comment...")

                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    results = []
                    for idx, comment in enumerate(scraped_data['comments']):
                        status_text.text(f"Analyzing comment {idx + 1}/{len(scraped_data['comments'])}...")
                        progress_bar.progress((idx + 1) / len(scraped_data['comments']))

                        analysis = analyze_text(comment)
                        if analysis:
                            results.append({
                                'comment': comment,
                                'sentiment': analysis.get('label', 'Neutral'),
                                'category': analysis.get('category', 'General'),
                                'aspect': analysis.get('aspect', 'N/A'),
                                'confidence': analysis.get('confidence', 85)
                            })

                    status_text.empty()
                    progress_bar.empty()

                    if results:
                        df_results = pd.DataFrame(results)

                        st.markdown("### <i class='fas fa-chart-bar'></i> Overall Metrics", unsafe_allow_html=True)
                        render_metrics(df_results)
                        render_visualizations(df_results)

                        csv = df_results.to_csv(index=False).encode('utf-8')
                        st.download_button("<i class='fas fa-download'></i> Download CSV", csv,
                                         f"analysis_{hash(article_url)}.csv", "text/csv")

                # Database Matching
                else:
                    st.markdown("## <i class='fas fa-database'></i> Database Matching", unsafe_allow_html=True)
                    st.warning("No comments found. Matching with database...")

                    with st.spinner("Extracting keywords..."):
                        keywords = extract_keywords(scraped_data['content'])

                        if keywords:
                            st.success(f"Extracted {len(keywords)} keywords: {', '.join(keywords[:10])}")

                            with st.spinner("Searching database..."):
                                relevant_data = find_relevant_from_database(keywords)

                                if relevant_data is not None and len(relevant_data) > 0:
                                    st.markdown(f"""
                                        <div class="database-card">
                                            <h3 style="color: #f59e0b; margin-top: 0;"><i class="fas fa-database"></i> Database Match Results</h3>
                                            <p style="color: #e2e8f0;">
                                                Found <strong>{len(relevant_data)}</strong> relevant responses matching:
                                                <strong>{', '.join(keywords[:5])}</strong>
                                            </p>
                                        </div>
                                    """, unsafe_allow_html=True)

                                    db_results = []
                                    for _, row in relevant_data.iterrows():
                                        db_results.append({
                                            'comment': row['Text'],
                                            'sentiment': row.get('label', 'Neutral'),
                                            'category': row.get('category', 'General'),
                                            'aspect': row.get('aspect', 'N/A'),
                                            'confidence': 90
                                        })

                                    df_results = pd.DataFrame(db_results)

                                    st.markdown("### <i class='fas fa-chart-bar'></i> Public Response Metrics", unsafe_allow_html=True)
                                    render_metrics(df_results)
                                    render_visualizations(df_results)

                                    csv = df_results.to_csv(index=False).encode('utf-8')
                                    st.download_button("<i class='fas fa-download'></i> Download Database Match", csv,
                                                     f"db_match_{hash(article_url)}.csv", "text/csv")
                                else:
                                    st.error("No relevant data found in database")
                        else:
                            st.error("Failed to extract keywords")
        else:
            st.warning("Please enter an article URL")

# ==================== PAGE: CRISP-DM ====================
elif st.session_state.current_page == 'CRISP-DM':
    st.markdown("""
        <div class="title-container">
            <i class="fas fa-project-diagram" style="font-size: 64px; color: white; margin-bottom: 16px;"></i>
            <h1 style="color: white; margin: 0;">CRISP-DM Methodology</h1>
            <p style="color: #bfdbfe; font-size: 1.2rem; margin-top: 8px;">Data Mining Process Framework</p>
        </div>
    """, unsafe_allow_html=True)

    st.info("Access CRISP-DM methodology dashboard at: http://localhost:8502")
    st.markdown("This module contains the complete academic methodology documentation.")

# ==================== PAGE: DATASET MANAGEMENT ====================
elif st.session_state.current_page == 'Dataset':
    st.markdown("""
        <div class="title-container">
            <i class="fas fa-database" style="font-size: 64px; color: white; margin-bottom: 16px;"></i>
            <h1 style="color: white; margin: 0;">Dataset Management</h1>
            <p style="color: #bfdbfe; font-size: 1.2rem; margin-top: 8px;">Upload and Manage Training Data</p>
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
                save_path = os.path.join(os.path.dirname(__file__), '..', uploaded_file.name)
                df.to_csv(save_path, index=False)
                st.success(f"Dataset saved successfully!")

        if st.button("<i class='fas fa-sign-out-alt'></i> Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.rerun()
