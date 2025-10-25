"""
AI-Powered Message Generation Module

This module provides functionality to generate personalized outreach messages
using AI models from Groq or OpenAI.
"""
import json
import logging.config
from typing import Dict, List, Optional, Union

import openai
from groq import Groq

from config.settings import APIConfig, Paths
from config.constants import INDUSTRY_KEYWORDS, LOGGING_CONFIG, DEFAULTS

# Configure logging
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# Initialize API clients
try:
    groq_client = Groq(api_key=APIConfig.GROQ_API_KEY)
    openai.api_key = APIConfig.OPENAI_API_KEY
except Exception as e:
    logger.error(f"Failed to initialize API clients: {e}")
    raise

# Constants
DEFAULT_INDUSTRY = DEFAULTS['industry']
def generate_message_openai(company_name: str, insights: Union[str, List[str]], 
                          news_data: Optional[List[Dict[str, List[str]]]] = None) -> str:
    """
    Generate a personalized outreach message using OpenAI API.
    
    Args:
        company_name: Name of the target company
        insights: Insights from the company's website (string or list of strings)
        news_data: List of news items with 'title', 'pain_points', and 'good_news' keys
        
    Returns:
        str: Generated outreach message or error message
    """
    try:
        # Process insights if it's a list
        if isinstance(insights, list):
            insights = ' '.join(insights)
            
        # Format news data
        formatted_news = format_news_data(news_data) if news_data else ""
        
        # Generate the message
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a professional B2B outreach specialist."},
                {"role": "user", "content": _build_prompt(company_name, insights, formatted_news)}
            ],
            temperature=0.7,
            max_tokens=500,
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"Error in generate_message_openai for {company_name}: {e}")
        return f"Error generating message: {str(e)}"


def generate_message(company_name: str, insights: Union[str, List[str]], 
                   news_data: Optional[List[Dict[str, List[str]]]] = None) -> str:
    """
    Generate a personalized outreach message using Groq API.
    
    Args:
        company_name: Name of the target company
        insights: Insights from the company's website (string or list of strings)
        news_data: List of news items with 'title', 'pain_points', and 'good_news' keys
        
    Returns:
        str: Generated outreach message or error message
    """
    try:
        # Process insights if it's a list
        if isinstance(insights, list):
            insights = ' '.join(insights)
            
        # Format news data
        formatted_news = format_news_data(news_data) if news_data else ""
        
        # Generate the message
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a professional B2B outreach specialist."},
                {"role": "user", "content": _build_prompt(company_name, insights, formatted_news)}
            ],
            temperature=0.7,
            max_tokens=500,
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"Error in generate_message for {company_name}: {e}")
        return f"Error generating message: {str(e)}"


def _build_prompt(company_name: str, insights: str, formatted_news: str) -> str:
    """Build the prompt for message generation."""
    industry = identify_industry_from_content(insights)
    
    return f"""
    Write a very personalized and professional B2B outreach email for {company_name}.
    
    Context:
    - Industry: {industry}
    - Company Insights: {insights[:500]}  # Limit length to avoid token limits
    
    Recent News:
    {formatted_news}
    
    Key points to include:
    1. Mention your expertise in the {industry} sector
    2. Reference specific insights about {company_name}
    3. Keep the tone professional and concise (under 150 words)
    4. Include a clear call-to-action
    
    Format:
    Subject: [Catchy subject line]
    \n\n[Email body]
    """.strip()


def format_news_data(news_data: List[Dict[str, List[str]]]) -> str:
    """Format news data into a readable string."""
    if not news_data:
        return "No recent news available."
        
    formatted = []
    for item in news_data:
        title = item.get('title', 'No title')
        pain_points = ', '.join(item.get('pain_points', [])) or 'None'
        good_news = ', '.join(item.get('good_news', [])) or 'None'
        
        formatted.append(
            f"Title: {title}\n"
            f"Pain Points: {pain_points}\n"
            f"Good News: {good_news}\n"
        )
    
    return "\n".join(formatted)
def generate_messagee(company_name, insights, news_data):

    """Generate a personalized outreach message using Groq API, including formatted news."""
    parsed_data = news_data
    print(parsed_data)
    print(type(parsed_data))
    # Identify the industry from the homepage content
    industry = identify_industry_from_content(insights)
    
    # Create the formatted news content from the collected news data (both pain points and good news)
    formatted_news = ""
    if parsed_data:
        for news_item in parsed_data:
            print(news_item)
            title = news_item['title']
            pain_points = ', '.join(news_item['pain_points'])
            good_news = ', '.join(news_item['good_news'])
            formatted_news += f"Title: {title}\nPain Points: {pain_points}\nGood News: {good_news}\n\n"
    
    # Build the prompt, incorporating the formatted news data
    prompt = f"""
    Write a short, professional B2B outreach message for {company_name}.
    
    Context:
    - Industry: {industry}
    - Insights from the company's website: {insights}
    - Recent News and Updates: {formatted_news}
    
    Key points to include:
    - Mention how your computer hardware store specializes in providing tailored solutions for companies in the {industry} sector.
    - Highlight how your products/services can specifically help {company_name} to improve operations, enhance efficiency, or streamline processes.
    - Keep the tone friendly, professional, and concise, under 150 words.
    - End with a call to action to schedule a call or discuss how you can help them with their hardware needs.

    Please ensure the email feels very personalized to {company_name} and references recent news or insights in the industry.
    
    Output Format:
        - Generate a short, catchy subject line (around 8-12 words).
        - Follow it with the email body (under 150 words), formatted professionally.

    The email should be direct, attention-grabbing, and convey a sense of urgency and value.  
    """

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",   # fast + good for this use case
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error generating message: {e}"

def identify_industry_from_content(homepage_content):
    """Identify the industry based on the content from the homepage.
    
    Args:
        homepage_content (list or str): List of strings or a single string containing homepage content
        
    Returns:
        str: Identified industry or 'IT' as default
    """
    # Define some basic industry keywords (expandable)
    industry_keywords = {
        'IT': ['tech', 'software', 'hardware', 'information technology', 'it', 'engineering', 'technologies'],
        'E-commerce': ['ecommerce', 'online store', 'retail', 'shop', 'shopping', 'e-commerce'],
        'Finance': ['finance', 'banking', 'investment', 'financial', 'money', 'capital', 'wealth'],
        'Healthcare': ['healthcare', 'medical', 'hospital', 'clinic', 'pharmacy', 'health', 'care'],
        'Design': ['design', 'creative', 'studio', 'agency', 'branding', 'graphic'],
        'Education': ['education', 'learning', 'school', 'university', 'course', 'academy'],
        'Manufacturing': ['manufacturing', 'factory', 'production', 'industrial', 'assembly'],
        'Consulting': ['consulting', 'advisor', 'strategy', 'management', 'consultancy'],
    }

    # Convert homepage_content to a single string if it's a list
    content_str = ' '.join(homepage_content) if isinstance(homepage_content, list) else str(homepage_content)
    content_lower = content_str.lower()

    # Check homepage content for keywords and identify industry
    for industry, keywords in industry_keywords.items():
        if any(keyword in content_lower for keyword in keywords):
            return industry
    return "IT"  # Default if no match found

def process_csv_and_generate_messages(csv_file, output_file):
    """Read the CSV, filter valid entries, and generate messages for them, including news data."""

    messages = []
    # Read the CSV file & generate messages for valid rows
    with open(csv_file, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Validate each row and process if valid
            if row['is_valid'] == "True":
                company_name = row['company_name']
                insights = row.get('homepage_content', '')
                # Assuming you have a way to fetch `news_data` (like a function call or from a prior process)
                news_data = row.get('news_data', [])  # You can adjust this part depending on how news is fetched
                # Generate the personalized outreach message
                message = generate_message(company_name, insights, news_data)  # For Groq
                # Or you can use OpenAI: message = generate_message_openai(company_name, insights, news_data)
                
                print(message)
                messages.append({
                    'company_name': company_name,
                    'message': message,
                    })
      
    # Save generated messages to a new CSV file
    with open(output_file, mode='w', newline='') as file:
        fieldnames = ['company_name', 'message']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        
        writer.writeheader()  # Write header
        for data in messages:
            writer.writerow(data)

    print(f"Generated messages have been saved to {output_file}.")
    return messages


def process_json_and_generate_messages(json_file, output_file):
    """Read the JSON file, filter valid entries, and generate messages for them, including news data."""
    
    messages = []

    # Read the JSON file
    with open(json_file, mode='r', encoding='utf-8') as file:
        results = json.load(file)  # Load the entire JSON data

        for result in results:
            # Validate each entry and process if valid
            if result['is_valid']:  # Assuming 'is_valid' is a boolean
                company_name = result['company_name']
                insights = result.get('homepage_content', '')
                news_data = result.get('news_data', [])
                
                # Generate the personalized outreach message
                message = generate_message(company_name, insights, news_data)  # For Groq
                # Or you can use OpenAI: message = generate_message_openai(company_name, insights, news_data)

                print(message)
                messages.append({
                    'company_name': company_name,
                    'message': message,
                })
    
    # Save generated messages to a new JSON file
    with open(output_file, mode='w', encoding='utf-8') as file:
        json.dump(messages, file, indent=4)  # Writing list of messages to JSON
    
    print(f"Generated messages have been saved to {output_file}.")
    return messages
if __name__ == "__main__":
    # Example usage when run directly
    csv_file = 'company_homepage_content.json'  # Path to the JSON file
    output_file = 'generated_messages.json'  # Output file path
    if os.path.exists(csv_file):
        generated_messages = process_json_and_generate_messages(csv_file, output_file)
        print(f"Generated messages saved to {output_file}")
    else:
        print(f"Error: Input file {csv_file} not found.")