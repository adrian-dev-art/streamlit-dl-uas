"""
Database Module
Handles database operations and data matching
"""
import os
import pandas as pd
import streamlit as st

@st.cache_data(ttl=600)
def _20221310101_find_relevant_from_database(keywords):
    """Find relevant database entries based on keywords"""
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        for path in [os.path.join(base_dir, 'Prabowo Subianto Labeled.csv'), os.path.join(base_dir, 'Prabowo Subianto.csv')]:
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
