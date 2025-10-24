"""
Main Module for AI Lead Generator

This module handles the core functionality for finding and processing
company information from various sources.
"""
import asyncio
import json
import logging
import logging.config
import os
import re
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse, urljoin

import aiohttp
import tldextract
from bs4 import BeautifulSoup
from fuzzywuzzy import fuzz
from serpapi import GoogleSearch

from src.config.settings import APIConfig, AppConfig, Paths, SearchConfig
from src.constants import (
    DEFAULT_SEARCH_PARAMS,
    FILE_PATHS,
    LOGGING_CONFIG,
    REQUEST_SETTINGS
)
from src.services.scrap_insights import gather_news

# Ensure directories exist
Paths.ensure_directories_exist()

# Configure logging
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# Initialize tldextract extractor
tld_extract = tldextract.TLDExtract()


def normalize_domain(url: Optional[str]) -> Optional[str]:
    """
    Normalize a URL to extract a clean domain name.
    
    Args:
        url: The URL to normalize
        
    Returns:
        str: Normalized domain or None if invalid
    """
    if not url:
        return None
        
    try:
        # Handle common URL formats
        if not url.startswith(('http://', 'https://')):
            url = f'https://{url}'
            
        # Extract domain components
        extracted = tld_extract(url)
        
        if not extracted.domain or not extracted.suffix:
            return None
            
        return f"{extracted.domain}.{extracted.suffix}".lower()
        
    except Exception as e:
        logger.warning(f"Error normalizing URL {url}: {e}")
        return None

async def scrape_homepage_text(session: aiohttp.ClientSession, url: str) -> List[str]:
    """
    Scrape key information from a company homepage.
    
    Args:
        session: aiohttp client session
        url: URL of the website to scrape
        
    Returns:
        List of insights (title, description, h1, etc.)
    """
    try:
        # Configure request timeout
        timeout = aiohttp.ClientTimeout(total=REQUEST_SETTINGS['timeout'])
        
        async with session.get(url, timeout=timeout, 
                             headers=REQUEST_SETTINGS['headers']) as resp:
            if resp.status != 200:
                logger.warning(f"HTTP {resp.status} while fetching {url}")
                return []
                
            text = await resp.text()
            soup = BeautifulSoup(text, "html.parser")

            # Extract key elements
            elements = {
                'title': soup.title.string.strip() if soup.title else "",
                'meta_description': "",
                'h1': "",
                'h2': [],
                'meta_keywords': ""
            }

            # Meta description
            meta_desc = soup.find("meta", attrs={"name": "description"}) or \
                       soup.find("meta", attrs={"property": "og:description"})
            if meta_desc and meta_desc.get("content"):
                elements['meta_description'] = meta_desc["content"].strip()

            # Headings
            if h1 := soup.find("h1"):
                elements['h1'] = h1.get_text(strip=True)
            
            # Get first 3 h2s
            elements['h2'] = [h2.get_text(strip=True) for h2 in soup.find_all("h2", limit=3)]

            # Meta keywords
            if meta_keywords := soup.find("meta", attrs={"name": "keywords"}):
                elements['meta_keywords'] = meta_keywords.get("content", "")

            # Combine into a list of non-empty values
            insights = [
                elements['title'],
                elements['meta_description'],
                elements['h1'],
                *elements['h2']
            ]
            
            # Add keywords if they exist
            if elements['meta_keywords']:
                insights.append(f"Keywords: {elements['meta_keywords']}")
            
            return [i for i in insights if i]  # Remove empty strings
            
    except asyncio.TimeoutError:
        logger.warning(f"Timeout while fetching {url}")
    except Exception as e:
        logger.error(f"Error scraping {url}: {e}")
    
    return []
# -------------- SerpAPI Search for Company Website --------------
def serpapi_get_website_from_company_name(company_name):
    """
    Get company website by searching the company name using SerpAPI or Google.
    Returns website URL or None.
    """
    if not APIConfig.SERPAPI_API_KEY:
        return None

    try:
        params = {
            "engine": "google",
            "q": company_name,
            "api_key": APIConfig.SERPAPI_API_KEY,
            "num": 1
        }
        search = GoogleSearch(params)
        res = search.get_dict()
        # Try to find the website in the knowledge panel or search results
        kg = res.get("knowledge_graph") or {}
        if kg.get("website"):
            return kg.get("website")
        # Check organic search results for website link
        for r in res.get("organic_results", []):
            if r.get("link"):
                domain = normalize_domain(r.get("link"))
                if domain and "linkedin" not in domain:
                    return f"https://{domain}"
    except Exception as e:
        print(f"Error while fetching website for {company_name}: {e}")
    return None

def name_similarity(query_name: str, result_title: str) -> int:
    """
    Calculate similarity score between query name and result title.
    
    Args:
        query_name: The original company name being searched for
        result_title: The title from search results
        
    Returns:
        int: Similarity score (0-100)
    """
    try:
        return fuzz.ratio(query_name.lower(), result_title.lower())
    except Exception as e:
        logger.warning(f"Error calculating name similarity: {e}")
        return 0


def is_valid_data(company_name: str, homepage_content: List[str]) -> bool:
    """
    Validate if the scraped data meets quality criteria.
    
    Args:
        company_name: Name of the company being searched
        homepage_content: List of text snippets from the homepage
        
    Returns:
        bool: True if data is valid, False otherwise
    """
    if not company_name or not homepage_content:
        return False
    
    # Check if we have any content
    if not any(homepage_content):
        logger.debug(f"No content found for {company_name}")
        return False
    
    # Convert everything to lowercase for case-insensitive comparison
    content_lower = ' '.join(homepage_content).lower()
    company_name_lower = company_name.lower()
    
    # Check if company name appears in the content
    if company_name_lower not in content_lower:
        # Try with just the first word of the company name
        first_word = company_name_lower.split()[0] if company_name_lower.split() else ""
        if first_word and first_word not in content_lower:
            logger.debug(f"Company name not found in content: {company_name}")
            return False
    
    return True


async def get_company_website(company_name: str) -> Optional[str]:
    """
    Get company website URL using SerpAPI.
    
    Args:
        company_name: Name of the company to search for
        
    Returns:
        str: Website URL if found, None otherwise
    """
    if not APIConfig.SERPAPI_API_KEY:
        logger.warning("SERPAPI_API_KEY not configured")
        return None
    
    try:
        params = {
            'q': f'site:{company_name} official website',
            'api_key': APIConfig.SERPAPI_API_KEY,
            'num': 3  # Get top 3 results for better accuracy
        }
        
        search = GoogleSearch(params)
        results = search.get_dict()
        
        if 'organic_results' in results and results['organic_results']:
            # Return the first valid URL
            for result in results['organic_results']:
                if 'link' in result:
                    return result['link']
                    
    except Exception as e:
        logger.error(f"Error in get_company_website for {company_name}: {e}")
    
    return None


async def get_company_emails(session, domain):
    """Fetch up to 5 emails associated with the company domain using Prospeo API."""
    url = "https://api.prospeo.io/email-finder"
    
    required_headers = {
        'Content-Type': 'application/json',
        'X-KEY': 'd28e346ac37b4f653c56219e25568854' # Make sure your env var name is correct
    }
    
    data = {
        'company': domain
    }
    print(data,)
    try:
        async with session.post(url, json=data, headers=required_headers, timeout=20) as response:
            if response.status != 200:
                print(f"Error: Prospeo API returned status {response.status}")
                return ""

            # Parse JSON asynchronously
            emails_data = await response.json()

            # Extract emails safely
            emails = emails_data.get('emails', [])
            if not isinstance(emails, list):
                emails = []

            # Limit to first 5 emails and join as comma-separated string
            return ', '.join(emails[:5])

    except aiohttp.ClientError as e:
        print(f"Network error while fetching emails: {e}")
        return ""
    except Exception as e:
        print(f"Unexpected error while fetching emails: {e}")
        return ""

# -------------- Full Flow: Company Name -> Website -> Homepage Content --------------
async def get_company_homepage_content(company_name, session=None):
    """Get the homepage content by scraping the main domain."""
    # Step 1: Find the company's website using a search engine
    website = serpapi_get_website_from_company_name(company_name)
    if not website:
        return {"company_name": company_name, "website": None, "domain": None, "homepage_content": "", "is_valid": False}
    # Step 2: Reuse Website URL and Scrape Homepage Content
    homepage_content = await scrape_homepage_text(session, website)

    # step 3: Get emails associated with the company domain
    # emails = await get_company_emails(session,website.split("//")[1])

     # Step 4: Gather news insights for pain points and good news
    news_data = await gather_news(company_name)  # Call the insights gathering function

    # Check validity
    is_valid = is_valid_data(company_name, homepage_content)
    
    return {
        "company_name": company_name,
        "website": website,
        "homepage_content": homepage_content,
        "news_data": news_data,
        # "emails": emails, 
        "is_valid": is_valid
    }

# ---------------- Extract Company Names from LinkedIn Query ----------------
async def extract_company_names_from_linkedin_query(query):
    """
    Perform a search to extract company names from LinkedIn search results using SerpAPI or Google.
    Returns a list of company names.
    
    Args:
        query: The search query to find companies
        
    Returns:
        List of company names
    """
    if not APIConfig.SERPAPI_API_KEY:
        logger.warning("SERPAPI_API_KEY not configured in environment variables")
        return []

    try:
        params = {
            "engine": "google",
            "q": query,
            "api_key": APIConfig.SERPAPI_API_KEY,
            "num": 5
        }
        search = GoogleSearch(params)
        res = search.get_dict()

        # Extract company names from organic results (titles or descriptions)
        company_names = []
        for r in res.get("organic_results", []):
            if r.get("title"):
                # Extract company name from the title or description (heuristic)
                title = r["title"]
                company_name = re.sub(r" - LinkedIn$", "", title)  # Remove " - LinkedIn"
                company_names.append(company_name)
        print(company_names)
        return company_names

    except Exception as e:
        print(f"Error extracting company names: {e}")
        return []

# ---------------- Main Function: LinkedIn Query -> Company Website and Homepage Content ----------------
async def linkedin_query_to_homepage_content(linkedin_query):
    """
    Extract company names from LinkedIn search query and get homepage content for each.
    """
    # Step 1: Extract company names from LinkedIn query
    company_names = await extract_company_names_from_linkedin_query(linkedin_query)
    if not company_names:
        return {"error": "No company names found from LinkedIn query."}

    # Step 2: For each company name, get website and homepage content
    async with aiohttp.ClientSession(headers={"User-Agent": "Mozilla/5.0"}) as session:
        results = []
        for company_name in company_names:
            result = await get_company_homepage_content(company_name, session=session)
            results.append(result)

    return results

# ---------------- Save Results to CSV ----------------
def save_results_to_csv(results, filename="company_homepage_content.csv"):
    """Save the extracted results to a CSV file."""
    # Prepare CSV headers
    headers = ["company_name", "website", "domain", "homepage_content", "is_valid", "news_data"]
    
    # Prepare the data to be written to CSV
    rows = []
    for result in results:
        company_name = result.get("company_name", "")
        website = result.get("website", "")
        domain = result.get("domain", "")
        homepage_content = result.get("homepage_content", "")
        is_valid = result.get("is_valid", False)
        news_data = result.get("news_data", "")

         
        # Formatting news data to be written in CSV (can store as JSON or string representation)
        formatted_news = ""
        for news_item in news_data:
            title = news_item['title']
            pain_points = ', '.join(news_item['pain_points'])
            good_news = ', '.join(news_item['good_news'])
            formatted_news += f"Title: {title}\nPain Points: {pain_points}\nGood News: {good_news}\n\n"
        
        rows.append([company_name, website, domain, homepage_content, formatted_news, is_valid])

    
    # Write to CSV file
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(headers)  # Write the header
        writer.writerows(rows)    # Write the data rows
def save_results_to_json(results, filename="company_homepage_content.json"):
    """Save the extracted results to a JSON file."""
    
    # Prepare the data to be written to JSON
    formatted_results = []
    for result in results:
        company_name = result.get("company_name", "")
        website = result.get("website", "")
        domain = result.get("domain", "")
        homepage_content = result.get("homepage_content", "")
        is_valid = result.get("is_valid", False)
        news_data = result.get("news_data", [])
        
        # Format the news data (you can save it as a list of dictionaries)
        formatted_news = []
        for news_item in news_data:
            news_entry = {
                "title": news_item['title'],
                "pain_points": news_item['pain_points'],
                "good_news": news_item['good_news']
            }
            formatted_news.append(news_entry)
        
        formatted_results.append({
            "company_name": company_name,
            "website": website,
            "domain": domain,
            "homepage_content": homepage_content,
            "is_valid": is_valid,
            "news_data": formatted_news
        })
    
    # Write to JSON file
    with open(filename, mode='w', encoding='utf-8') as file:
        json.dump(formatted_results, file, indent=4)

    print(f"Results have been saved to {filename}.")
# ---------------- Example Usage ----------------
if __name__ == "__main__":
    linkedin_query = "Find businesses that might use or rely on computer hardware, including IT companies, tech startups, data centers, gaming companies, hardware manufacturers, and other tech-driven companies — located in India. site:linkedin.com/company OR site:crunchbase.com/organization"
    
    # Perform the entire process (extract companies and get homepage content)
    result = asyncio.run(linkedin_query_to_homepage_content(linkedin_query))
    
    # Save the results to a CSV file
    save_results_to_json(result)
    
    print(f"Results saved to 'company_homepage_content.csv'")
