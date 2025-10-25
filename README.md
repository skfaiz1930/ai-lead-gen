# AI Lead Generator

## 🌟 Overview

AI Lead Generator is a powerful, automated solution designed to streamline your sales prospecting process. By leveraging advanced AI and web scraping technologies, it helps businesses identify potential leads, analyze their online presence, and craft personalized outreach messages at scale. The tool is perfect for sales teams, marketers, and business development professionals looking to optimize their lead generation workflow.

## 🚀 Key Features

- **🔍 Smart Company Discovery** - Find relevant companies using intelligent search queries and filters
- **🤖 AI-Powered Analysis** - Automatically analyze company websites and extract valuable insights
- **📰 News & Trend Monitoring** - Stay updated with the latest company news and industry trends
- **✉️ Personalized Outreach** - Generate customized, human-like outreach messages using advanced AI
- **📊 Data Export** - Export leads and analysis in multiple formats (JSON, CSV) for easy integration with your CRM
- 

## 📁 Project Structure

```
.
├── src/                    # Source code
│   ├── config/            # Configuration files
│   │   ├── constants.py   # Application constants
│   │   └── settings.py    # Application settings
│   ├── services/          # Core business logic
│   ├── logs/              # Application logs
│   └── main.py            # Application entry point
│
├── data/                  # Data storage
│   └── output/            # Generated output files
│
├── venv/                  # Python virtual environment
├── PLAN.md               # Project plan and roadmap
├── requirements.txt      # Python dependencies
└── README.md            # Project documentation
```
## 🚀 Quick Start

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/ai-lead-generator.git
   cd ai-lead-generator
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file with your API keys:
   ```env
   SERPAPI_API_KEY=your_serpapi_key
   GROQ_API_KEY=your_groq_key
   ```

4. Run the script:
   ```bash
   python src/main.py
   ```

## 🛠️ Usage

### Running the Lead Generation Pipeline

1. **Basic Usage**:
   ```bash
   python src/main.py
   ```

2. **What the Script Does**:
   - Searches for companies based on predefined criteria (editable in `src/main.py`)
   - Extracts company information and website content
   - Generates personalized outreach messages using AI
   - Saves results to JSON files in the `data/` directory

3. **Output Files**:
   - `data/company_homepage_content.json`: Raw company data and scraped content
   - `data/generated_messages.json`: Generated outreach messages

4. **Customization**:
   - Edit the `linkedin_query` variable in `src/main.py` to change search criteria
   - Modify message templates in `src/services/ai_generator.py`
   - Adjust API settings in `.env` file

5. **Monitoring**:
   - Check `logs/app.log` for detailed execution logs
   - Progress is shown in the console during execution

## 📝 Requirements

- Python 3.9+
- Required packages in `requirements.txt`
- API keys for SerpAPI and Groq/OpenAI

## ⚠️ Important Notes

- **API Rate Limits**: Be aware of API rate limits for both SerpAPI and Groq/OpenAI to avoid hitting usage caps
- **Data Privacy**: This tool scrapes publicly available data, but ensure compliance with:
  - LinkedIn's Terms of Service
  - Target websites' robots.txt files
  - GDPR and other data protection regulations
- **Environment Variables**: Keep your `.env` file secure and never commit it to version control
- **Error Handling**: The script includes basic error handling, but manual verification of results is recommended
- **Internet Connection**: A stable internet connection is required for web scraping and API calls

## 🚀 Future Enhancements

### Planned Features
- [ ] Add support for more data sources beyond LinkedIn and Crunchbase
- [ ] Implement rate limiting and retry mechanisms for API calls
- [ ] Add more customization options for message generation
- [ ] Include sentiment analysis of company news
- [ ] Add support for multiple output formats (CSV, Excel, etc.)

### Potential Improvements
- Enhanced error handling and recovery
- More detailed logging and analytics
- User interface for non-technical users
- Integration with CRM systems
- Automated follow-up message generation

### Performance Optimizations
- Implement caching for API responses
- Parallel processing of multiple companies
- Batch processing for large datasets
- Memory usage optimizations

