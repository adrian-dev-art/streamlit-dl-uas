"""
Article Analysis Page Module
Handles article analysis functionality
"""
import streamlit as st
import pandas as pd
from .scraper import _20221310101_scrape_article as scrape_article
from .ai_analysis import (
    _20221310101_analyze_text as analyze_text,
    _20221310101_extract_keywords as extract_keywords,
    _20221310101_translate_batch as translate_batch,
    _20221310101_generate_summary_insight as generate_summary_insight
)
from .database import _20221310101_find_relevant_from_database as find_relevant_from_database
from .visualizations import _20221310101_render_metrics as render_metrics, _20221310101_render_visualizations as render_visualizations

def _20221310101_render_article_analysis_page():
    """Render the article analysis page"""
    st.markdown("""
        <div class="title-container">
            <div style="background: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; display: inline-block;">
                <i class="fas fa-newspaper" style="font-size: 64px; margin-bottom: 16px;"></i>
            </div>
            <h1 style="color: #ffffff; margin: 0; font-weight: 800;">Article Sentiment Analysis</h1>
            <p style="color: #e2e8f0; font-size: 1.2rem; margin-top: 8px;">AI-Powered Public Opinion Dashboard</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("## <i class='fas fa-link'></i> Input Article URL", unsafe_allow_html=True)

    article_url = st.text_input(
        "Enter Article URL",
        value="https://www.kompas.id/artikel/penguasaan-data-dalam-debat-capres-jadi-perhatian-warganet",
        label_visibility="collapsed"
    )

    if st.button("Analyze Article", use_container_width=True, type="primary"):
        if article_url.strip():
            with st.spinner("Analyzing article..."):
                scraped_data = scrape_article(article_url)

                if scraped_data['content'] is None:
                    st.error(f"Failed to extract content from article. {scraped_data.get('error', '')}")
                else:
                    st.markdown("---")
                    st.markdown("## <i class='fas fa-file-alt'></i> Article Information", unsafe_allow_html=True)
                    st.markdown(f"""
                        <div class="article-card">
                            <h3 style="color: #6366f1; margin-top: 0; font-weight: 700;"><i class="fas fa-heading"></i> {scraped_data['title']}</h3>
                            <p style="color: #cbd5e1; font-size: 0.9rem;"><i class="fas fa-link"></i> {article_url}</p>
                            <p style="color: #ffffff; margin-top: 15px; line-height: 1.6;">{scraped_data['content'][:500]}...</p>
                            <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 10px;">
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

                            # Generate and display insights
                            with st.spinner("Menghasilkan insight analisis..."):
                                insights = generate_summary_insight(df_results)
                                if insights:
                                    st.markdown("### <i class='fas fa-lightbulb'></i> Key Insights", unsafe_allow_html=True)
                                    for insight in insights:
                                        st.info(insight, icon="💡")

                            csv = df_results.to_csv(index=False).encode('utf-8')
                            st.download_button("Download CSV", csv,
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
                                                <h3 style="color: #f59e0b; margin-top: 0; font-weight: 700;"><i class="fas fa-database"></i> Database Match Results</h3>
                                                <p style="color: #ffffff; line-height: 1.6;">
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

                                        # Generate and display insights
                                        with st.spinner("Menghasilkan insight analisis..."):
                                            insights = generate_summary_insight(df_results)
                                            if insights:
                                                st.markdown("### <i class='fas fa-lightbulb'></i> Key Insights", unsafe_allow_html=True)
                                                for insight in insights:
                                                    st.info(insight, icon="💡")

                                        st.markdown("### <i class='fas fa-list'></i> Analisis Pernyataan Terkait", unsafe_allow_html=True)
                                        # Translation mappings
                                        sentiment_map = {
                                            'Positive': 'Positif', 'Negative': 'Negatif', 'Neutral': 'Netral',
                                            'Positif': 'Positif', 'Negatif': 'Negatif', 'Netral': 'Netral'
                                        }

                                        category_map = {
                                            'Politics': 'Politik', 'Economy': 'Ekonomi', 'Social': 'Sosial',
                                            'Security': 'Keamanan', 'General': 'Umum', 'Leadership': 'Kepemimpinan'
                                        }

                                        # Prepare data for display
                                        display_df = df_results.head(10).copy()

                                        # Translate comments if they look like English (simple heuristic or just force translate)
                                        # For better UX, we'll just translate the batch
                                        with st.spinner("Menerjemahkan pernyataan ke Bahasa Indonesia..."):
                                            comments_to_translate = display_df['comment'].tolist()
                                            translated_comments = translate_batch(comments_to_translate)

                                            # Update comments with translations if successful
                                            if translated_comments and len(translated_comments) == len(comments_to_translate):
                                                display_df['comment'] = translated_comments

                                        for _, row in display_df.iterrows():
                                            raw_sentiment = row.get('sentiment', 'Netral')
                                            sentiment = sentiment_map.get(raw_sentiment, raw_sentiment)

                                            raw_category = row.get('category', 'Umum')
                                            category = category_map.get(raw_category, raw_category)

                                            sentiment_color = "#10b981" if sentiment == 'Positif' else "#ef4444" if sentiment == 'Negatif' else "#94a3b8"

                                            reasoning_html = ""
                                            if 'reasoning' in row and row['reasoning']:
                                                reasoning_html = f"""
                                                <div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.1);">
                                                    <small style="color: #cbd5e1;"><i class="fas fa-brain"></i> <em>{row['reasoning']}</em></small>
                                                </div>
                                                """
                                            else:
                                                # Generic reasoning for database items if missing
                                                reasoning_text = "Sentimen berdasarkan analisis historis database."
                                                reasoning_html = f"""
                                                <div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.1);">
                                                    <small style="color: #cbd5e1;"><i class="fas fa-database"></i> <em>{reasoning_text}</em></small>
                                                </div>
                                                """

                                            st.markdown(f"""
                                                <div class="comment-card" style="border-left: 4px solid {sentiment_color};">
                                                    <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                                                        <span style="background: {sentiment_color}20; color: {sentiment_color}; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; font-weight: 600;">
                                                            {sentiment}
                                                        </span>
                                                        <span style="color: #94a3b8; font-size: 0.8rem;">
                                                            {category} | {row.get('aspect', 'N/A')}
                                                        </span>
                                                    </div>
                                                    <p style="color: #ffffff; margin: 0; font-size: 0.95rem;">{row['comment']}</p>
                                                    {reasoning_html}
                                                </div>
                                            """, unsafe_allow_html=True)

                                        csv = df_results.to_csv(index=False).encode('utf-8')
                                        st.download_button("<i class='fas fa-download'></i> Download Database Match", csv,
                                                         f"db_match_{hash(article_url)}.csv", "text/csv")
                                    else:
                                        st.error("No relevant data found in database")
                            else:
                                st.error("Failed to extract keywords")
        else:
            st.warning("Please enter an article URL")
