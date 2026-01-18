"""
AI Analysis Module
Handles sentiment analysis and keyword extraction using advanced AI models
"""
import json
import os
from groq import Groq
import streamlit as st

@st.cache_data(ttl=1800)
def _20221310101_analyze_text(text):
    """Analyze text sentiment using AI models"""
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": f"""Analisis sentimen teks berikut dalam Bahasa Indonesia: "{text[:500]}"

            Berikan output JSON dengan format:
            {{
                "label": "Positif/Negatif/Netral",
                "category": "Politik/Ekonomi/Sosial/Hukum/Lainnya",
                "aspect": "Tokoh/Kebijakan/Partai/Isu/Umum",
                "reasoning": "Penjelasan singkat mengapa sentimen tersebut dipilih (maks 1 kalimat)",
                "confidence": 85
            }}"""}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.3
        )
        return json.loads(response.choices[0].message.content)
    except:
        return None

@st.cache_data(ttl=1800)
def _20221310101_extract_keywords(article_content):
    """Extract keywords from article using AI models"""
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

@st.cache_data(ttl=3600)
def _20221310101_translate_batch(texts):
    """Translate a list of texts to Indonesian using AI models"""
    try:
        if not texts:
            return []

        # Prepare the prompt with indexed texts to ensure order
        text_list = "\n".join([f"{i+1}. {text[:200]}" for i, text in enumerate(texts)])

        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": f"""Translate the following texts to Indonesian. Keep the tone natural.

            Texts:
            {text_list}

            Return ONLY a JSON object with a 'translations' key containing the list of translated strings in the same order.
            Example: {{"translations": ["teks 1", "teks 2"]}}
            """}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.3
        )
        result = json.loads(response.choices[0].message.content)
        return result.get('translations', [])
    except Exception as e:
        return texts  # Fallback to original texts on error

@st.cache_data(ttl=1800)
def _20221310101_generate_summary_insight(df_results):
    """Generate a summary insight based on analysis results using AI models"""
    try:
        # Calculate stats
        total = len(df_results)
        sentiment_counts = df_results['sentiment'].value_counts().to_dict()
        top_categories = df_results['category'].value_counts().head(3).index.tolist()

        stats_summary = f"Total: {total}, Sentimen: {sentiment_counts}, Top Kategori: {top_categories}"

        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": f"""Berdasarkan data berikut, berikan ringkasan insight (wawasan) dalam Bahasa Indonesia (maksimal 3 poin utama) mengenai opini publik yang terbentuk.

            Data:
            {stats_summary}

            Return JSON: {{"insight": ["Poin 1...", "Poin 2...", "Poin 3..."]}}
            """}],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
            temperature=0.4
        )
        result = json.loads(response.choices[0].message.content)
        return result.get('insight', [])
    except:
        return ["Gagal menghasilkan insight otomatis."]
