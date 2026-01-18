"""
Web Scraping Module
Handles web scraping of articles and comments
"""
import requests
from bs4 import BeautifulSoup
import streamlit as st

@st.cache_data(ttl=600)
def _20221310101_scrape_article(url):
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
        # Expanded list of selectors including Kompas.id specific ones
        selectors = [
            'article', '.article-content', '.post-content', '.entry-content',
            '[itemprop="articleBody"]', 'main', '.read__content',
            '.col-bs10-10', '.kmp-read__content', '.pt-20', '#js-read-article'
        ]

        for selector in selectors:
            content = soup.select_one(selector)
            if content:
                paragraphs = content.find_all('p')
                text = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                if len(text) > 100:  # Ensure we got substantial content
                    article_text = text
                    break

        # Fallback: Find the div with the most paragraphs if no specific container worked
        if not article_text:
            max_p_count = 0
            best_div = None
            for div in soup.find_all('div'):
                p_count = len(div.find_all('p', recursive=False))
                if p_count > max_p_count:
                    max_p_count = p_count
                    best_div = div

            if best_div and max_p_count > 3:
                paragraphs = best_div.find_all('p', recursive=False)
                article_text = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])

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
            'content': article_text if article_text else None,
            'comments': list(dict.fromkeys(comments))[:50]
        }
    except Exception as e:
        return {'title': 'Error', 'content': None, 'error': str(e), 'comments': []}
