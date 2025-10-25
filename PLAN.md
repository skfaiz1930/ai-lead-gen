# 🧠 AI Lead Generator - Research & Architecture Plan
**Version:** 3.0  
**Last Updated:** October 24, 2025  

---

## 1. API Research & Selection

| API | Free Tier / Pricing | Key Features | Limitations | Why Chosen / Not Chosen |
|-----|---------------------|--------------|-------------|-------------------------|
| Apollo | Free: 50 requests/month<br>Paid: $99+/month | - Company search<br>- Contact details<br>- Intent data | Limited free tier<br>Expensive for high volume | ❌ Not chosen due to cost and dont have api free tier |
| Hunter.io | Free: 50 searches/month<br>Paid: $34+/month | - Email finding<br>- Domain search<br>- Email verification | Limited free tier | ❌ Not chosen - Returning incorrect data |
| **SerpAPI** | Free: 250 searches/month<br>Paid: $50+/month | - Google & LinkedIn search results<br>- News, local results<br>- JSON structured output | Limited free tier | ✅ **Chosen** for search & company discovery |
| Clearbit | Free: 50 lookups/month<br>Paid: $99+/month | - Enrichment, domain → company<br>- Tech stack, size, location | High cost for POC | ❌ Skipped for now |
| Clay | Free: 100 rows<br>Paid: $149+/month | - Email verification<br>- Enrichment & personalization | Not fully API-based yet | ✅ Consider for future scale |

---

## 2. Lead Generation Tool Comparison

| Tool | Type | Pricing | Pros | Cons | Verdict |
|------|------|----------|------|------|---------|
| **Apollo.io** | B2B Lead Database | From $99/mo | Large dataset, accurate leads | Expensive for POC | ❌ Too costly |
| **ZoomInfo** | Enterprise Lead Platform | Custom / $1000+ | Enterprise-grade accuracy | Overkill, very costly | ❌ Not viable |
| **Hunter.io** | Email Finder | From $34/mo | Simple, easy to integrate | Limited company data | ⚙️ Good add-on |
| **Clay** | AI-Enrichment & Workflow | From $149/mo | Combines enrichment + AI | Limited API access | ✅ Future enhancement |
| **SerpAPI + Scraping Combo** | DIY Search Approach | $50/mo (SerpAPI) | Flexible, controllable, scalable | Needs scraping logic | ✅ **Chosen** for flexibility and cost efficiency |

---

## 3. Scraping Tool Comparison

| Tool | Type | Cost | Best For | Pros | Cons | Verdict |
|------|------|------|----------|------|------|---------|
| **BeautifulSoup + aiohttp** | Python library | Free | Static pages | Lightweight, easy | No JS rendering | ✅ **Chosen** for parsing html |
| **Scrapy** | Python framework | Free | Large-scale scraping | Built-in concurrency | Higher setup complexity |  ✅ **Chosen** for fetching html from web|
| **Playwright / Puppeteer** | Headless browser | Free | JS-heavy websites | Handles dynamic pages | Slower, heavy infra | ❌ Overkill for POC |
| **Bright Data / Zyte** | Paid API Service | ~$100+/month | Enterprise scraping | Reliable, anti-blocking | Costly | ⚙️ For production scale |

> **Decision:**  
For POC, `BeautifulSoup + aiohttp` offers speed and simplicity.  
For production, move to **Scrapy + proxy rotation** (or Bright Data API for reliability).

---

## 4. AI Model Comparison

| Provider | Model | Pricing (per 1K tokens) | Speed | Strengths | Weakness | Verdict |
|-----------|--------|--------------------------|--------|------------|-----------|----------|
| **OpenAI GPT-4o-mini** | GPT-4 class | ~$0.005 input / $0.015 output | Fast | Strong personalization, stable | Cost increases with volume | Running slower than grok |
| **Groq (LLaMA 3.1)** | LLaMA model | ~$0.002–$0.004 | Very fast | Low latency, cost-effective | Slightly less creative tone |  ✅ **Chosen for demo** |
| **Anthropic Claude 3 Haiku** | Proprietary | ~$0.005–$0.008 | Medium | Structured writing, business tone | Costlier than Groq | ⚙️ Option for enterprise |
| **Gemini 1.5 Flash** | Google | ~$0.002 | Fast | Good summarization | Limited tone control | ⚙️ Optional |
| **Local Models (Ollama / Mistral)** | On-prem | Free compute | Fast (no API cost) | Zero per-call cost | Requires infra setup | ❌ Not for assignment demo |

> **Decision:**  
For demo → **Groq API (LLaMA 3.1)**
For scale → **Groq API (LLaMA 3.1)** for faster + cheaper generation (~60% cost reduction).

---

## 5. Architecture & Workflow Design

```
START
  |
  v
Google Search (LinkedIn + Website)
  |---> Tech: SerpAPI + aiohttp
  |     Extract LinkedIn URLs & websites
  v
Scrape Company Website
  |---> Tech: BeautifulSoup + aiohttp
  |     Extract homepage text, description, keywords
  v
Clean & Validate Data
  |---> Tech: Python validation
  |     Ensure data completeness (name, content)
  v
Fetch Related News
  |---> Tech: SerpAPI News Endpoint
  |     Pull relevant updates for company
  v
Generate Personalized Outreach Message
  |---> Tech: Groq API / OpenAI
  |     Input: Website + News context
  v
Save Output
  |---> Tech: JSON / CSV
  |     Store messages for export or email sending
  v
END
```

---

## 6. Technical Decisions

| Area | Decision | Reason |
|------|-----------|--------|
| **Scraping** | BeautifulSoup + aiohttp | Lightweight, async-ready |
| **Concurrency** | asyncio | Handle 10+ simultaneous API calls |
| **AI Generation** | Groq (LLaMA 3.1) | Cost-effective, fast inference |
| **Storage** | JSON + CSV | Simple for analysis |
| **Logging** | Python `logging` | Track errors & skipped leads |

---

## 7. Edge Cases & Error Handling

1. **API Rate Limits**
   - Implement exponential backoff  
   - Cache responses  
   - Queue with delay

2. **Website Blocking**
   - Rotate user agents  
   - Randomize delays  
   - Retry failed scrapes

3. **Incomplete Data**
   - Skip leads missing domain/content  
   - Log incomplete entries for manual review

4. **AI Output Quality**
   - Content moderation  
   - Fallback templates  
   - Manual spot-check for tone

---

## 8. Implementation Checklist

- [x] Project structure + dependencies  
- [x] Web scraping for company discovery  
- [x] Website content extraction  
- [x] News enrichment via SerpAPI  
- [x] AI prompt template setup  
- [x] Message generation integration  
- [ ] Error handling + retries  
- [ ] Logging + metrics  
- [x] Export to CSV/JSON  
- [ ] Add Celery worker prototype

---
## 9. Cost Estimation (For 10K Leads)

| Stage | Tool | Cost Estimate | Notes |
|--------|------|----------------|-------|
| Google Search / Discovery | SerpAPI | $50 plan → ~5,000 searches | For 10K, 2x = $100 |
| Scraping Infra | aiohttp / proxies | ~$25 (proxy or server) | Using Bright Data optional |
| AI Message Generation | Groq API | $0.003 avg * 10K = **$30** | At ~400–500 tokens per message |
| Storage (S3 + RDS) | AWS | ~$10–15 | Small instance |
| Logging & Monitoring | CloudWatch | ~$5 | Optional |
| Email Sending (SES) | AWS SES | $0.10 per 1K emails = **$1** | 10K = $1 |
| **Total Estimated Monthly Cost** | — | **≈ $150–$200** | Realistic for 10K lead pipeline |

> ⚡ **Summary:** ~ **$0.02 per lead end-to-end**, including discovery, AI generation, and sending.

---

## 10. Scaling to Production (Tech Upgrades Plan)

| Component | Current | Production Upgrade | Why |
|------------|----------|-------------------|-----|
| **Backend** | Simple Python script | FastAPI + async endpoints | For modular APIs & async flow |
| **Task Execution** | Sequential | **Celery + Redis** | Parallel execution for scraping, AI, and storage |
| **Storage** | CSV / JSON | **AWS RDS (PostgreSQL)** | Durable structured storage |
| **Queue / Worker Infra** | Local | **AWS ECS / Lambda + Redis** | Elastic scaling for 10K+ leads |
| **Email Sending** | Manual CSV → SES | **AWS SES + Bounced tracking** | Reliable, scalable outbound |
| **Scraping Infra** | aiohttp | **Scrapy + Bright Data proxies** | Handle JS & anti-bot protection |
| **AI Generation** | OpenAI | **Groq + caching layer** | Reduce token cost 50–60% |
| **Monitoring** | Logs only | **Grafana + CloudWatch** | Visibility on job status & API usage |
| **Security** | Local env | **AWS Secrets Manager + IAM** | Secure key management |

> **Outcome:**  
The same pipeline architecture scales horizontally.  
Each lead → job in queue → processed in parallel → stored in RDS → sent via SES.

---

## 11. References & Resources
- [SerpAPI Documentation](https://serpapi.com/)
- [Groq API Reference](https://groq.com/)
- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [aiohttp Documentation](https://docs.aiohttp.org/)
- [Celery Documentation](https://docs.celeryq.dev/en/stable/)
- [AWS SES Pricing](https://aws.amazon.com/ses/pricing/)
- [AWS RDS Documentation](https://aws.amazon.com/rds/)

---

✅ **Final Summary:**
- **Current Stage:** Functional POC for 10 leads  
- **Next Step:** Add Celery & Redis for async scaling  
- **Target Scale:** 10K+ leads / month  
- **Estimated Cost:** ~$150/month  
- **Long-Term Plan:** Fully automated AI outbound system on AWS with parallel scraping, AI generation, and real-time tracking.
