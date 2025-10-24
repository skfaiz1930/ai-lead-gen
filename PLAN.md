# AI Lead Generator - Research & Architecture Plan
# AI Lead Generator - Research & Architecture Plan

## 1. API Research & Selection

| API | Free Tier / Pricing | Key Features | Limitations | Why Chosen / Not Chosen |
|-----|---------------------|--------------|-------------|-------------------------|
| Apollo | Free: 50 requests/month<br>Paid: $99+/month | - Company search<br>- Contact details<br>- Intent data | Limited free tier<br>Expensive for high volume | Not chosen due to cost |
| Hunter.io | Free: 50 searches/month<br>Paid: $34+/month | - Email finding<br>- Domain search<br>- Email verification | Limited free tier | Not chosen - focus on company data |
| SerpAPI | Free: 100 searches/month<br>Paid: $50+/month | - Google search results<br>- News search<br>- Local results | Limited free tier | Chosen for news search |

## 2. Architecture & Workflow Design

```
START
  |
  v
Scrape Data from LinkedIn
  |---> Technology: `Scrapy`, `BeautifulSoup` 
  |     (Company data: name, website, homepage content, etc.)
  v
Parse and Extract Data
  |---> Technology: `BeautifulSoup`, `Scrapy` 
  |     (Extract company details like name, domain, and homepage content)
  v
Fetch News Articles for Company
  |---> Technology: `SerpAPI`, `aiohttp`, `asyncio` 
  |     (Fetch news related to the company from SerpAPI using asynchronous API calls)
  v
Identify Pain Points and Good News
  |---> Technology: `spaCy`, `rapidfuzz` 
  |     (Identify negative and positive news using keyword matching and fuzzy matching)
  v
Save Data to JSON
  |---> Technology: `json` 
  |     (Store structured data: company details, homepage content, news)
  v
Generate Personalized Outreach Message
  |---> Technology: `Groq API`, `OpenAI GPT` 
  |     (Generate B2B outreach email based on homepage content and news data)
  v
Save Messages to JSON
  |---> Technology: `json` 
  |     (Save generated messages with company name)
  v
END
```


## 3. Technical Decisions

### Web Scraping Approach:
- **Tool**: BeautifulSoup with aiohttp
- **Why?**: Lightweight, fast, and sufficient for static content. Playwright/Puppeteer would be overkill for basic scraping needs.

### AI Message Generation:
- **Model**: Groq API (LLaMA 3.1)
- **Prompt Structure**:
  1. Company context
  2. Key insights from website
  3. News/pain points
  4. Personalization rules
- **Context**: Company name, industry, services, recent news

### Data Storage:
- **Format**: JSON for flexibility, CSV for spreadsheet use
- **Why?**: Simple, human-readable formats that work well with Python's data tools

## 4. Edge Cases & Error Handling

1. **API Rate Limits**
   - Implement exponential backoff
   - Queue requests
   - Cache responses

2. **Website Blocking**
   - Rotate user agents
   - Respect robots.txt
   - Implement delays between requests

3. **No Relevant Data**
   - Fallback to generic template
   - Flag for manual review
   - Log for improvement

4. **Inappropriate AI Content**
   - Content filtering
   - Moderation API
   - Manual review queue

## 5. Implementation Checklist

- [ ] 1. Set up project structure and install dependencies
- [ ] 2. Implement web scraping for company discovery
- [ ] 3. Build website content extraction
- [ ] 4. Integrate news search (SerpAPI)
- [ ] 5. Create AI prompt templates
- [ ] 6. Implement message generation (Groq API)
- [ ] 7. Add error handling and retries
- [ ] 8. Test with sample data
- [ ] 9. Format and export results
- [ ] 10. Add logging and monitoring

## 6. Resources
- [SerpAPI Documentation](https://serpapi.com/)
- [Groq API Reference](https://groq.com/)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [aiohttp Documentation](https://docs.aiohttp.org/)

---
*Last Updated: October 24, 2025*
*Version: 2.0*