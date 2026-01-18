"""
Visualization Module
Handles all chart rendering and metric displays
"""
import streamlit as st
import plotly.express as px

def _20221310101_render_metrics(df_results):
    """Render metrics cards"""
    total = len(df_results)
    # Support both English and Indonesian labels
    pos = len(df_results[df_results['sentiment'].isin(['Positive', 'Positif'])])
    neg = len(df_results[df_results['sentiment'].isin(['Negative', 'Negatif'])])
    neu = len(df_results[df_results['sentiment'].isin(['Neutral', 'Netral'])])

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f'<div class="metric-card"><i class="fas fa-comments" style="font-size: 24px; color: #6366f1;"></i><h3 style="margin-top: 12px; color: #ffffff;">Total</h3><h1 style="color:#6366f1">{total}</h1></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card"><i class="fas fa-thumbs-up" style="font-size: 24px; color: #10b981;"></i><h3 style="margin-top: 12px; color: #ffffff;">Positif</h3><h1 style="color:#10b981">{pos}</h1><p style="color: #ffffff;">{(pos/total*100):.1f}%</p></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card"><i class="fas fa-thumbs-down" style="font-size: 24px; color: #ef4444;"></i><h3 style="margin-top: 12px; color: #ffffff;">Negatif</h3><h1 style="color:#ef4444">{neg}</h1><p style="color: #ffffff;">{(neg/total*100):.1f}%</p></div>', unsafe_allow_html=True)
    with m4:
        st.markdown(f'<div class="metric-card"><i class="fas fa-minus-circle" style="font-size: 24px; color: #94a3b8;"></i><h3 style="margin-top: 12px; color: #ffffff;">Netral</h3><h1 style="color:#94a3b8">{neu}</h1><p style="color: #ffffff;">{(neu/total*100):.1f}%</p></div>', unsafe_allow_html=True)

def _20221310101_render_visualizations(df_results):
    """Render visualization charts"""
    st.markdown("### <i class='fas fa-chart-pie'></i> Visual Analysis", unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        # Map colors for both languages
        color_map = {
            'Positive': '#10b981', 'Positif': '#10b981',
            'Negative': '#ef4444', 'Negatif': '#ef4444',
            'Neutral': '#94a3b8', 'Netral': '#94a3b8'
        }
        fig_pie = px.pie(df_results, names='sentiment', color='sentiment',
                        color_discrete_map=color_map,
                        title="Distribusi Sentimen", hole=0.5)
        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#ffffff',
            title_font_size=20,
            showlegend=True,
            legend=dict(font=dict(color='#ffffff'))
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with c2:
        cat_counts = df_results['category'].value_counts().head(10)
        fig_cat = px.bar(x=cat_counts.index, y=cat_counts.values, title="Top Categories",
                        labels={'x': 'Category', 'y': 'Count'}, color=cat_counts.values, color_continuous_scale='Bluyl')
        fig_cat.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#ffffff',
            showlegend=False,
            title_font_size=20,
            xaxis=dict(showgrid=False, color='#ffffff'),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', color='#ffffff')
        )
        st.plotly_chart(fig_cat, use_container_width=True)
