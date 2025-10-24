"""
Web Scraping and Insights Generation Module

This module provides functionality to scrape company websites, analyze content,
and generate insights using NLP and external APIs.
"""
import asyncio
import aiohttp
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

import requests
from bs4 import BeautifulSoup
import spacy
from rapidfuzz import fuzz

from src.config.settings import APIConfig, AppConfig, Paths
from src.config.constants import (
    DEFAULT_SEARCH_PARAMS,
    INDUSTRY_KEYWORDS,
    NLP_SETTINGS,
    REQUEST_SETTINGS,
    FILE_PATHS
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, AppConfig.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize spaCy NLP
try:
    nlp = spacy.load(NLP_SETTINGS['model'])
    nlp.max_length = NLP_SETTINGS['max_length']
except OSError:
    logger.error(f"SpaCy model '{NLP_SETTINGS['model']}' not found. Please install it first.")
    raise

# Update API keys in search params
SEARCH_PARAMS = DEFAULT_SEARCH_PARAMS.copy()
SEARCH_PARAMS['api_key'] = APIConfig.SERPAPI_API_KEY

# List of keywords related to pain points
problem_keywords = [
    'outage', 'downtime', 'hack', 'data breach', 'complaint', 'lawsuit', 
    'performance issue', 'slow', 'error', 'issue', 'bug', 'struggling', 
    'glitch', 'crash', 'vulnerability', 'attack', 'failure', 'broken', 
    'delayed', 'not working', 'missed', 'unavailable', 'difficult', 
    'negative', 'setback', 'problem', 'malfunction', 'unresponsive', 
    'broke', 'disruption', 'maintenance', 'inconvenience', 'unsatisfied', 
    'frustrating', 'rejected', 'lost', 'compromised', 'penalty', 'unresolved',
    'denial', 'problematic', 'underperforming', 'deficiency', 'missing'
]
good_news_keywords = [
    'growth', 'award', 'success', 'innovation', 'partnership', 'expansion', 
    'milestone', 'record-breaking', 'achievement', 'investment', 'funding', 
    'acquisition', 'launch', 'collaboration', 'breakthrough', 'new product', 
    'improvement', 'positive feedback', 'renowned', 'leading', 'growth rate', 
    'rising', 'celebrates', 'award-winning', 'best performance', 'recognized', 
    'high demand', 'positive results', 'excellence', 'sustainability', 
    'leadership', 'public listing', 'market share', 'customer satisfaction', 
    'team success', 'top-rated', 'global presence', 'awarded', 'first mover', 
    'best-in-class', 'expanded', 'new hires', 'record sales', 'company milestone', 
    'celebrated', 'boost', 'upward trend', 'new contract', 'solid earnings'
]

# Helper function to fetch news articles from SerpAPI
async def fetch_news(company_name):
    url = f'https://serpapi.com/search?q={company_name}+news&tbm=nws&api_key={APIConfig.SERPAPI_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                return await response.json()
            else:
                return []


# Function to process a sentence and check for pain points
def extract_pain_points(text, company_name):
    doc = nlp(text)
    sentences = list(doc.sents)
    
    pain_points = []
    
    for sent in sentences:
        # Fuzzy matching to ensure the company name is mentioned
        if fuzz.partial_ratio(company_name.lower(), sent.text.lower()) > 50:
            # Check if it contains a problem keyword
            if any(keyword in sent.text.lower() for keyword in problem_keywords):
                pain_points.append(sent.text.strip())
                
    return pain_points

# Function to check for positive news (good news)
def extract_good_news(text, company_name):
    doc = nlp(text)
    sentences = list(doc.sents)

    good_news = []
    
    # You can define "positive" by excluding pain points
    for sent in sentences:
        # Fuzzy matching to ensure the company name is mentioned
        if fuzz.partial_ratio(company_name.lower(), sent.text.lower()) > 50:
            if not any(keyword in sent.text.lower() for keyword in good_news_keywords):
                good_news.append(sent.text.strip())
                
    return good_news

# Main function to gather both pain points and good news
async def gather_news(company_name):
    news = []

    # Fetch news articles
    news_data = await fetch_news(company_name)
    print(news_data,"news_data")
    if news_data.get('news_results'):
        for article in news_data['news_results']:
            title = article.get('title', '')
            snippet = article.get('snippet', '')
            full_text = title + ' ' + snippet
            # Extract pain points and good news
            pain_points = extract_pain_points(full_text, company_name)
            good_news = extract_good_news(full_text, company_name)

            # If there's any pain point or good news, add it to the results
            if pain_points:
                news.append({
                    'title': title,
                    'pain_points': pain_points,
                    'good_news': []  # No good news in this article
                })
            if good_news:
                news.append({
                    'title': title,
                    'pain_points': [],  # No pain points in this article
                    'good_news': good_news
                })
    return news

