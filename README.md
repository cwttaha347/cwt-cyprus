# CWT-CYPRUS 🚀

**Code with Taha - CYPRUS Autonomous System**  
*Cyber Yielding Purpose-driven Reasoning & Utils*

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Playwright](https://img.shields.io/badge/Playwright-1.48.0-green.svg)](https://playwright.dev/)
[![Google AI](https://img.shields.io/badge/Google%20AI-Gemini%202.0-orange.svg)](https://ai.google.dev/)

---

## 📖 Overview

**CWT-CYPRUS** is an advanced autonomous browser automation agent powered by Google's Gemini AI. It combines intelligent web navigation, data extraction, and multi-format file conversion capabilities to automate complex web tasks with human-like behavior and anti-detection measures.

Version: **4.0 ULTIMATE**

---

## ✨ Key Features

### 🧠 AI-Powered Intelligence
- **Autonomous Decision Making**: Uses Gemini 2.0 Flash for intelligent planning and navigation
- **Context-Aware Actions**: Learns from previous actions to optimize future decisions
- **Adaptive Planning**: Dynamically adjusts strategies based on page content and goal requirements
- **Multiple API Key Rotation**: Automatic failover across 4 API keys for uninterrupted operation

### 🌐 Advanced Web Automation
- **3-Strategy Element Finding**:
  - CSS Selector matching
  - Text-based searching
  - ARIA label detection
  - XPath support for precise element targeting
  
- **Stealth Mode**:
  - Random user agent rotation
  - WebDriver property masking
  - Human-like delays and interactions
  - Anti-bot detection bypass

### 🔍 Intelligent Crawling & Discovery
- **Auto Link Discovery**: Automatically discovers and maps website structure
- **Smart Crawling**: Breadth-first or depth-first strategies
- **Domain Filtering**: Stays within specified domains
- **Crawl Map Generation**: Creates visual maps of crawled pages
- **Respect Robots.txt**: Ethical crawling with configurable limits

### 📋 Form Automation
- **Automatic Form Detection**: Identifies all forms on any page
- **AI-Powered Form Filling**: Intelligently suggests appropriate values
- **Human-Like Typing**: Realistic delays between keystrokes
- **Form Data Persistence**: Saves filled form data for review

### 🌐 Network & API Monitoring
- **API Request Capture**: Intercepts and logs all API calls
- **GraphQL Query Tracking**: Captures GraphQL operations and variables
- **Response Logging**: Stores API responses for analysis
- **Network Timeline**: Complete request/response timeline

### 💾 Multi-Format Data Extraction

#### Export Formats:
- **PDF**: High-quality page snapshots
- **CSV**: Automatic table extraction and export
- **XML**: AI-structured data conversion
- **HTML/DOCX**: Formatted document export with styling
- **JSON**: Structured data dumps

#### Data Collection:
- **Image Downloading**: Batch download all page images
- **Structured Data Extraction**:
  - JSON-LD parsing
  - OpenGraph metadata
  - Twitter Card data
  - Schema.org microdata
  
- **Text Extraction**: Clean visible text extraction
- **Link Harvesting**: Comprehensive link collection

### 📜 Advanced Page Interaction
- **Auto-Scroll**: Triggers lazy-loaded content
- **Infinite Scroll Detection**: Handles dynamic content loading
- **JavaScript Execution**: Run custom scripts on pages
- **Console Log Capture**: Monitor browser console output

### 🗄️ Session Management
- **Cookie Persistence**: Save and restore browser cookies
- **localStorage/sessionStorage**: Complete session state management
- **Multi-Session Support**: Manage multiple authenticated sessions

### 🧹 Smart Memory Management
- **Automatic File Cleanup**: Removes old files to save disk space
- **Memory Pruning**: Keeps only recent action history
- **Configurable Retention**: Customize how many iterations to keep
- **Organized Output**: Structured directory hierarchy for all data

---

## 📂 Project Structure

```
CWT_CYPRUS_OUTPUT/
├── extracted_data/         # Raw text and JSON data
├── screenshots/            # Page screenshots
├── images/                 # Downloaded images
├── pdfs/                   # Exported PDF files
├── csv_tables/             # Extracted CSV tables
├── xml_exports/            # XML structured data
├── documents/              # HTML/DOCX exports
├── api_logs/               # API request/response logs
├── sessions/               # Saved browser sessions
├── forms_data/             # Form submission data
├── crawl_maps/             # Website crawl maps
└── structured_data/        # JSON-LD, OpenGraph, etc.
```

---

## 🚀 Installation

### Prerequisites
- **Python 3.8+**
- **pip** (Python package manager)

### Step 1: Clone Repository
```bash
git clone https://github.com/cwttaha347/cwt-cyprus.git
cd cwt-cyprus
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Install Playwright Browsers
```bash
playwright install chromium
```

### Step 4: Configure API Keys
Edit `CWT_CYPRUS.py` and add your Google Gemini API keys:
```python
GENAI_KEYS = [
    "YOUR_API_KEY_1",
    "YOUR_API_KEY_2",
    "YOUR_API_KEY_3",
    "YOUR_API_KEY_4"
]
```

Get free API keys at: https://makersuite.google.com/app/apikey

---

## 📖 Usage

### Basic Syntax
```bash
python CWT_CYPRUS.py --mission "YOUR_MISSION_DESCRIPTION"
```

### Example Missions

#### 1. Scrape Product Data
```bash
python CWT_CYPRUS.py --mission "Visit https://example.com/products and extract all product information, save as CSV and PDF"
```

#### 2. Auto-Fill Forms
```bash
python CWT_CYPRUS.py --mission "Navigate to https://forms.example.com, detect all forms, fill them with test data, and save the session"
```

#### 3. Monitor API Calls
```bash
python CWT_CYPRUS.py --mission "Browse https://api-example.com and capture all API requests and GraphQL queries"
```

#### 4. Download Images
```bash
python CWT_CYPRUS.py --mission "Go to https://gallery.example.com and download all images, save structured data"
```

#### 5. Multi-Page Crawling
```bash
python CWT_CYPRUS.py --mission "Start at https://blog.example.com and crawl all blog posts, extract content to XML"
```

### Batch Execution (Windows)
Use the included `RUN_EXAMPLES.bat` for quick testing:
```bash
RUN_EXAMPLES.bat
```

---

## ⚙️ Configuration

### Agent Performance
```python
AGENT_LOOP_LIMIT = 50              # Maximum iterations
MAX_PLAN_RETRIES = 3               # Planning retry attempts
STEP_MAX_RETRIES = 3               # Action retry attempts
MAX_MEMORY_ITEMS = 50              # Memory buffer size
```

### Crawling Settings
```python
AUTO_DISCOVER_LINKS = True         # Enable auto-discovery
MAX_CRAWL_DEPTH = 3                # Maximum crawl depth
MAX_PAGES_PER_DOMAIN = 50          # Page limit per domain
CRAWL_STRATEGY = "breadth_first"   # or "depth_first"
```

### Stealth & Anti-Detection
```python
STEALTH_MODE = True                # Enable stealth features
RANDOMIZE_USER_AGENT = True        # Random UA per session
SIMULATE_HUMAN_BEHAVIOR = True     # Human-like delays
RANDOM_DELAY_RANGE = (1000, 3000)  # Delay range in ms
```

### File Management
```python
AUTO_CLEANUP_OLD_FILES = True      # Auto cleanup enabled
KEEP_LAST_N_ITERATIONS = 20        # Files to keep
CLEANUP_EVERY_N_ITERATIONS = 5     # Cleanup frequency
```

---

## 🎯 Available Actions

The AI can use these actions to accomplish missions:

| Action | Description | Example |
|--------|-------------|---------|
| `navigate` | Navigate to URL | `https://example.com` |
| `click` | Click element | CSS selector, text, or XPath |
| `type` | Type text into field | Input values |
| `wait` | Pause execution | Milliseconds |
| `extract_data` | Save page data | Data type |
| `save_images` | Download images | Category |
| `export_pdf` | Save as PDF | Filename |
| `export_csv` | Extract tables to CSV | Tables |
| `export_xml` | Convert to XML | Structured data |
| `export_docx` | Save as document | HTML document |
| `auto_scroll` | Scroll to load content | Max scrolls |
| `discover_links` | Find page links | - |
| `detect_forms` | Find forms | - |
| `fill_form` | AI form filling | Form index |
| `capture_api` | Save API logs | - |
| `save_session` | Save cookies/storage | Session name |
| `extract_structured` | Get schema data | - |
| `execute_js` | Run JavaScript | Code |

---

## 📊 Output Examples

### Crawl Map (JSON)
```json
{
  "base_url": "https://example.com",
  "total_visited": 15,
  "strategy": "breadth_first",
  "map": {
    "https://example.com": [
      "https://example.com/about",
      "https://example.com/products"
    ]
  }
}
```

### API Call Log (JSON)
```json
{
  "timestamp": "2024-12-04T08:30:15",
  "method": "POST",
  "url": "https://api.example.com/v1/data",
  "headers": {...},
  "response": {
    "status": 200,
    "body": "{...}"
  }
}
```

### Structured Data (JSON-LD)
```json
{
  "json_ld": [{
    "@context": "https://schema.org",
    "@type": "Product",
    "name": "Example Product"
  }],
  "opengraph": {
    "og:title": "Example Page",
    "og:image": "..."
  }
}
```

---

## 🔧 Advanced Features

### Custom JavaScript Execution
```python
result = execute_custom_js(page, """
    return document.querySelectorAll('.product').length;
""", "Count products")
```

### Session Restoration
```python
load_session(page, "path/to/session.json")
```

### Parallel Processing
The agent supports concurrent page processing (configurable):
```python
MAX_CONCURRENT_PAGES = 3
THREAD_POOL_SIZE = 5
```

---

## 🛡️ Anti-Detection Features

- **WebDriver Property Masking**: Removes automation signatures
- **Plugin Emulation**: Mimics real browser plugins
- **Language Spoofing**: Sets realistic language preferences
- **Permission Handling**: Bypasses permission prompts
- **User Agent Rotation**: 5 different browser signatures
- **Human-Like Timing**: Random delays between actions

---

## 📈 Performance Tips

1. **API Keys**: Use multiple API keys for higher throughput
2. **Memory Management**: Keep `MAX_MEMORY_ITEMS` low for long sessions
3. **Cleanup**: Enable `AUTO_CLEANUP_OLD_FILES` to save disk space
4. **Crawl Limits**: Set appropriate `MAX_PAGES_PER_DOMAIN` to avoid overload
5. **Scrolling**: Disable `AUTO_SCROLL_TO_LOAD` if not needed for faster execution

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍💻 Author

**CWT (Code with Taha)**  
GitHub: [@cwttaha347](https://github.com/cwttaha347)

---

## 🙏 Acknowledgments

- **Google Gemini AI** - For powerful language model capabilities
- **Playwright** - For robust browser automation
- **Python Community** - For excellent libraries and tools

---

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Contact: [@cwttaha347](https://github.com/cwttaha347)

---

## 🔮 Roadmap

- [ ] Browser extension support
- [ ] Multi-browser support (Firefox, Safari)
- [ ] Visual regression testing
- [ ] Cloud deployment options
- [ ] Web UI dashboard
- [ ] Docker containerization
- [ ] Advanced proxy support
- [ ] CAPTCHA solving integration

---

## ⚠️ Disclaimer

This tool is for educational and authorized testing purposes only. Always ensure you have permission to automate interactions with websites. Respect robots.txt and terms of service. The authors are not responsible for misuse of this software.

---

**Made with ❤️ by CWT**
