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
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()

# Page config
st.set_page_config(
    page_title="Article Sentiment Analysis Dashboard",
    page_icon="📰",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }

    .main {
        background-color: #0f172a;
        color: #f8fafc;
    }

    .stApp {
        background-color: #0f172a;
    }

    .metric-card {
        background: #1e293b;
        padding: 20px;
        border-radius: 15px;
        border-left: 5px solid #3b82f6;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        text-align: center;
    }

    .title-container {
        background: linear-gradient(90deg, #1e40af 0%, #3b82f6 100%);
        padding: 40px;
        border-radius: 20px;
        margin-bottom: 30px;
        text-align: center;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
    }

    .article-card {
        background: #1e293b;
        padding: 25px;
        border-radius: 15px;
        margin-bottom: 20px;
        border-left: 5px solid #3b82f6;
    }

    .comment-card {
        background: #1e293b;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 10px;
        border-left: 4px solid;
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
        background: #1e293b;
        padding: 20px;
        border-radius: 15px;
        border-left: 5px solid #f59e0b;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# Web Scraping Functions
@st.cache_data(ttl=600)
def scrape_article(url):
    """Scrape article content and comments from URL"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract title
        title = None
        title_tags = ['h1', 'h2', 'meta[property="og:title"]', 'title']
        for tag in title_tags:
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

        # Extract article content
        article_text = ""
        content_selectors = [
            'article',
            '.article-content',
            '.post-content',
            '.entry-content',
            '[itemprop="articleBody"]',
            'main'
        ]

        for selector in content_selectors:
            content = soup.select_one(selector)
            if content:
                paragraphs = content.find_all('p')
                article_text = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                if article_text:
                    break

        # Extract comments
        comments = []
        comment_selectors = [
            '.comment-content',
            '.comment-body',
            '.comment-text',
            '[class*="comment"]',
            '[id*="comment"]'
        ]

        for selector in comment_selectors:
            comment_elements = soup.select(selector)
            for elem in comment_elements:
                text = elem.get_text().strip()
                if text and len(text) > 20 and not text.startswith(('Reply', 'Share', 'Like')):
                    comments.append(text)
            if comments:
                break

        comments = list(dict.fromkeys(comments))

        return {
            'title': title or 'Article Title Not Found',
            'content': article_text or 'Article content could not be extracted',
            'comments': comments[:50]
        }

    except Exception as e:
        return {
            'title': 'Error',
            'content': str(e),
            'comments': []
        }

# Groq AI Helpers
@st.cache_data(ttl=1800)
def analyze_text_with_groq(text):
    """Analyze text with Groq API"""
    try:
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            return None

        client = Groq(api_key=groq_api_key)
        prompt = f"""
        Analisis teks berikut untuk artikel tentang Prabowo Subianto.
        Berikan:
        1. Sentiment Label (Positive, Negative, atau Neutral)
        2. Category (Politik, Ekonomi, Sosial, Keamanan, Pendidikan, dll)
        3. Aspect (Kepemimpinan, Kebijakan, Rekam Jejak, Elektabilitas, Personalitas, dll)
        4. Confidence Score (0-100)

        Teks: "{text[:500]}"

        Return ONLY valid JSON dengan keys: "label", "category", "aspect", "confidence"
        """

        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.3
        )

        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return None

@st.cache_data(ttl=1800)
def extract_article_keywords(article_content):
    """Extract main keywords from article using Groq AI"""
    try:
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            return []

        client = Groq(api_key=groq_api_key)
        prompt = f"""
        Extract 10-15 main keywords or topics from this article about Prabowo Subianto.
        Focus on: kebijakan, ekonomi, politik, sosial, keamanan, kepemimpinan, dll.

        Article: "{article_content[:1500]}"

        Return ONLY JSON: {{"keywords": ["keyword1", "keyword2", ...]}}
        """

        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.3
        )

        result = json.loads(response.choices[0].message.content)
        return result.get('keywords', [])
    except Exception as e:
        return []

@st.cache_data(ttl=600)
def find_relevant_from_database(keywords, article_content=''):
    """Find relevant database entries based on article keywords"""
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(base_dir)

        possible_paths = [
            os.path.join(parent_dir, 'Prabowo Subianto Labeled.csv'),
            os.path.join(parent_dir, 'Prabowo Subianto.csv'),
        ]

        df = None
        for p in possible_paths:
            if os.path.exists(p):
                df = pd.read_csv(p)
                break

        if df is None or 'Text' not in df.columns:
            return None

        # Ensure we have label column
        if 'label' not in df.columns and 'Label' not in df.columns:
            return None

        # Standardize column name
        if 'Label' in df.columns:
            df['label'] = df['Label']

        # Search for relevant entries using keywords
        relevant_mask = pd.Series([False] * len(df))

        for keyword in keywords[:10]:  # Use top 10 keywords
            if keyword and len(keyword) > 3:
                keyword_mask = df['Text'].astype(str).str.contains(keyword, case=False, na=False, regex=False)
                relevant_mask = relevant_mask | keyword_mask

        relevant_df = df[relevant_mask]

        if len(relevant_df) > 0:
            return relevant_df.head(100)  # Get up to 100 relevant entries

        return None

    except Exception as e:
        st.error(f"Database error: {str(e)}")
        return None

# Render functions
def render_metrics(df_results):
    """Render sentiment metrics"""
    total = len(df_results)
    pos_count = len(df_results[df_results['sentiment'] == 'Positive'])
    neg_count = len(df_results[df_results['sentiment'] == 'Negative'])
    neu_count = len(df_results[df_results['sentiment'] == 'Neutral'])

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f'<div class="metric-card"><h3>Total</h3><h1 style="color:#3b82f6">{total}</h1></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card" style="border-left-color:#10b981"><h3>Positive</h3><h1 style="color:#10b981">{pos_count}</h1><p>{(pos_count/total*100):.1f}%</p></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card" style="border-left-color:#ef4444"><h3>Negative</h3><h1 style="color:#ef4444">{neg_count}</h1><p>{(neg_count/total*100):.1f}%</p></div>', unsafe_allow_html=True)
    with m4:
        st.markdown(f'<div class="metric-card" style="border-left-color:#94a3b8"><h3>Neutral</h3><h1 style="color:#94a3b8">{neu_count}</h1><p>{(neu_count/total*100):.1f}%</p></div>', unsafe_allow_html=True)

def render_visualizations(df_results):
    """Render sentiment visualizations"""
    st.markdown("### 📊 Visual Analysis")
    c1, c2 = st.columns(2)

    with c1:
        fig_pie = px.pie(
            df_results,
            names='sentiment',
            color='sentiment',
            color_discrete_map={'Positive':'#10b981', 'Negative':'#ef4444', 'Neutral':'#94a3b8'},
            title="Sentiment Distribution",
            hole=0.4
        )
        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white'
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with c2:
        cat_counts = df_results['category'].value_counts().head(10)
        fig_cat = px.bar(
            x=cat_counts.index,
            y=cat_counts.values,
            title="Top Categories",
            labels={'x': 'Category', 'y': 'Count'},
            color=cat_counts.values,
            color_continuous_scale='Viridis'
        )
        fig_cat.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            showlegend=False
        )
        st.plotly_chart(fig_cat, use_container_width=True)

# Header
st.markdown("""
    <div class="title-container">
        <h1 style="color: white; margin: 0;">📰 ARTICLE SENTIMENT ANALYSIS</h1>
        <p style="color: #bfdbfe; font-size: 1.2rem;">AI-Powered Auto-Scraping + Database Matching</p>
    </div>
""", unsafe_allow_html=True)

# Main Dashboard
st.markdown("## 🔗 Input Article URL")

article_url = st.text_input(
    "📌 Enter Article URL",
    placeholder="https://detik.com/news/berita/prabowo-kebijakan-baru",
    help="Paste the article URL. We'll auto-extract content, comments, OR match with database!"
)

if st.button("🚀 Analyze Article", use_container_width=True, type="primary"):
    if article_url.strip():
        with st.spinner("🔍 Scraping article..."):
            scraped_data = scrape_article(article_url)

            # Display Article Info
            st.markdown("---")
            st.markdown("## 📄 Article Information")
            st.markdown(f"""
                <div class="article-card">
                    <h3 style="color: #3b82f6; margin-top: 0;">{scraped_data['title']}</h3>
                    <p style="color: #94a3b8; font-size: 0.9rem;">🔗 {article_url}</p>
                    <p style="color: #e2e8f0; margin-top: 15px;">{scraped_data['content'][:500]}...</p>
                    <p style="color: #64748b; font-size: 0.85rem; margin-top: 10px;">
                        📝 {len(scraped_data['content'])} characters | 💬 {len(scraped_data['comments'])} comments extracted
                    </p>
                </div>
            """, unsafe_allow_html=True)

            # CASE 1: Comments found - Analyze comments
            if scraped_data['comments']:
                st.markdown("## 💬 Analyzing Article Comments")
                st.info("✅ Comments found! Analyzing each comment...")

                progress_bar = st.progress(0)
                status_text = st.empty()

                results = []
                for idx, comment in enumerate(scraped_data['comments']):
                    status_text.text(f"Analyzing comment {idx + 1}/{len(scraped_data['comments'])}...")
                    progress_bar.progress((idx + 1) / len(scraped_data['comments']))

                    analysis = analyze_text_with_groq(comment)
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

                    st.markdown("### 📈 Overall Sentiment Metrics")
                    render_metrics(df_results)
                    render_visualizations(df_results)

                    # Export
                    csv = df_results.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Analysis as CSV",
                        data=csv,
                        file_name=f"sentiment_analysis_{scraped_data['title'][:30]}.csv",
                        mime="text/csv"
                    )

            # CASE 2: No comments - Match with database
            else:
                st.markdown("## 🗄️ Matching with Database")
                st.warning("⚠️ No comments found. Analyzing article content and matching with database...")

                with st.spinner("🧠 Extracting article keywords..."):
                    keywords = extract_article_keywords(scraped_data['content'])

                    if keywords:
                        st.success(f"✅ Extracted {len(keywords)} keywords: {', '.join(keywords[:10])}")

                        with st.spinner("🔍 Searching database for relevant responses..."):
                            relevant_data = find_relevant_from_database(keywords, scraped_data['content'])

                            if relevant_data is not None and len(relevant_data) > 0:
                                st.markdown(f"""
                                    <div class="database-card">
                                        <h3 style="color: #f59e0b; margin-top: 0;">📊 Database Match Results</h3>
                                        <p style="color: #e2e8f0;">
                                            Found <strong>{len(relevant_data)}</strong> relevant responses from database
                                            matching article topics: <strong>{', '.join(keywords[:5])}</strong>
                                        </p>
                                    </div>
                                """, unsafe_allow_html=True)

                                # Analyze database responses
                                st.markdown("### 📈 Public Response from Database")
                                st.info("💡 Showing sentiment analysis from existing database entries that match this article's topics")

                                # Create results from database
                                db_results = []
                                for _, row in relevant_data.iterrows():
                                    db_results.append({
                                        'comment': row['Text'],
                                        'sentiment': row['label'] if 'label' in row else 'Neutral',
                                        'category': row.get('category', 'General'),
                                        'aspect': row.get('aspect', 'N/A'),
                                        'confidence': 90
                                    })

                                df_results = pd.DataFrame(db_results)

                                # Show metrics
                                render_metrics(df_results)
                                render_visualizations(df_results)

                                # Show sample responses
                                st.markdown("### 💬 Sample Public Responses from Database")

                                tab1, tab2, tab3 = st.tabs(["✅ Positive", "❌ Negative", "⚪ Neutral"])

                                with tab1:
                                    pos = df_results[df_results['sentiment'] == 'Positive'].head(10)
                                    if len(pos) > 0:
                                        for _, row in pos.iterrows():
                                            st.markdown(f"""
                                                <div class="comment-card positive-card">
                                                    <p style="color: #e2e8f0; margin: 0;">{row['comment'][:200]}...</p>
                                                </div>
                                            """, unsafe_allow_html=True)
                                    else:
                                        st.info("No positive responses found")

                                with tab2:
                                    neg = df_results[df_results['sentiment'] == 'Negative'].head(10)
                                    if len(neg) > 0:
                                        for _, row in neg.iterrows():
                                            st.markdown(f"""
                                                <div class="comment-card negative-card">
                                                    <p style="color: #e2e8f0; margin: 0;">{row['comment'][:200]}...</p>
                                                </div>
                                            """, unsafe_allow_html=True)
                                    else:
                                        st.info("No negative responses found")

                                with tab3:
                                    neu = df_results[df_results['sentiment'] == 'Neutral'].head(10)
                                    if len(neu) > 0:
                                        for _, row in neu.iterrows():
                                            st.markdown(f"""
                                                <div class="comment-card neutral-card">
                                                    <p style="color: #e2e8f0; margin: 0;">{row['comment'][:200]}...</p>
                                                </div>
                                            """, unsafe_allow_html=True)
                                    else:
                                        st.info("No neutral responses found")

                                # Export
                                csv = df_results.to_csv(index=False).encode('utf-8')
                                st.download_button(
                                    label="📥 Download Database Match as CSV",
                                    data=csv,
                                    file_name=f"database_match_{scraped_data['title'][:30]}.csv",
                                    mime="text/csv"
                                )
                            else:
                                st.error("❌ No relevant data found in database matching article topics")
                    else:
                        st.error("❌ Failed to extract keywords from article")
    else:
        st.warning("Please enter an article URL")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #64748b; font-size: 0.9rem; padding: 20px;">
        <p><strong>📰 Article Sentiment Analysis Dashboard</strong></p>
        <p>Auto-Scraping + Database Matching | Groq Llama 3.1 | UAS Deep Learning 2026 | NIM: 20221310101</p>
    </div>
""", unsafe_allow_html=True)
