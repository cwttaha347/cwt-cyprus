#!/usr/bin/env python3
"""
CWT-CYPRUS: Autonomous Browser Automation Agent
Version: 4.0 ULTIMATE
Author: CWT (@cwttaha347)
"""

import google.generativeai as genai
from playwright.sync_api import sync_playwright
import re, json, time, os, csv, hashlib, gc, requests
from typing import List, Dict, Any, Optional, Set, Tuple
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse, quote
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import random
import base64
from collections import deque

# CONFIGURATION

AGENT_NAME = "CWT-CYPRUS"
AGENT_VERSION = "4.0 ULTIMATE"
AGENT_CODENAME = "Cyber Yielding Purpose-driven Reasoning & Utils System"

# API Configuration
GENAI_KEYS = [
    "",
    "",
    ""
]
CURRENT_KEY_INDEX = 0
MODEL_NAME = "gemini-2.0-flash"

# Agent Performance Settings
AGENT_LOOP_LIMIT = 50
MAX_PLAN_RETRIES = 3
STEP_MAX_RETRIES = 3
MAX_MEMORY_ITEMS = 50
MAX_DOM_SIZE_FOR_PLANNING = 30000

# File Management Settings
AUTO_CLEANUP_OLD_FILES = True
KEEP_LAST_N_ITERATIONS = 20
CLEANUP_EVERY_N_ITERATIONS = 5

# Auto-Crawling Settings
AUTO_DISCOVER_LINKS = True
MAX_CRAWL_DEPTH = 3
MAX_PAGES_PER_DOMAIN = 50
CRAWL_STRATEGY = "breadth_first"  # breadth_first or depth_first
RESPECT_ROBOTS_TXT = True

# Form Automation Settings
AUTO_FILL_FORMS = True
AUTO_SUBMIT_FORMS = False  # Safety: require explicit confirmation
FORM_FILL_DELAY_MS = (100, 300)  # Random delay range

# Parallel Processing
MAX_CONCURRENT_PAGES = 3
THREAD_POOL_SIZE = 5

# Anti-Detection & Stealth
STEALTH_MODE = True
RANDOMIZE_USER_AGENT = True
SIMULATE_HUMAN_BEHAVIOR = True
RANDOM_DELAY_RANGE = (1000, 3000)  # Milliseconds

# API & Network Monitoring
CAPTURE_API_REQUESTS = True
CAPTURE_GRAPHQL = True
SAVE_NETWORK_LOGS = True

# Advanced Scraping
AUTO_SCROLL_TO_LOAD = True
DETECT_INFINITE_SCROLL = True
EXTRACT_STRUCTURED_DATA = True  # JSON-LD, Schema.org, etc.
USE_XPATH_SELECTORS = True

# Output Directory Structure
OUTPUT_DIR = Path("CWT_CYPRUS_OUTPUT")
OUTPUT_DIR.mkdir(exist_ok=True)

# Create organized subdirectories
DIRS = {
    'data': OUTPUT_DIR / "extracted_data",
    'screenshots': OUTPUT_DIR / "screenshots",
    'images': OUTPUT_DIR / "images",
    'pdfs': OUTPUT_DIR / "pdfs",
    'csv': OUTPUT_DIR / "csv_tables",
    'xml': OUTPUT_DIR / "xml_exports",
    'docs': OUTPUT_DIR / "documents",
    'api_logs': OUTPUT_DIR / "api_logs",
    'sessions': OUTPUT_DIR / "sessions",
    'forms': OUTPUT_DIR / "forms_data",
    'crawl_maps': OUTPUT_DIR / "crawl_maps",
    'structured': OUTPUT_DIR / "structured_data",
}

for dir_path in DIRS.values():
    dir_path.mkdir(exist_ok=True)

# GEMINI AI SETUP

def get_current_api_key():
    global CURRENT_KEY_INDEX
    return GENAI_KEYS[CURRENT_KEY_INDEX % len(GENAI_KEYS)]

def rotate_api_key():
    global CURRENT_KEY_INDEX, model
    CURRENT_KEY_INDEX = (CURRENT_KEY_INDEX + 1) % len(GENAI_KEYS)
    new_key = get_current_api_key()
    print(f"🔄 [{AGENT_NAME}] Rotating to API key #{CURRENT_KEY_INDEX + 1}/{len(GENAI_KEYS)}")
    genai.configure(api_key=new_key)
    model = genai.GenerativeModel(MODEL_NAME)
    return model

def call_gemini_with_retry(prompt: str, max_retries: int = None):
    if max_retries is None:
        max_retries = len(GENAI_KEYS)
    
    for attempt in range(max_retries):
        try:
            resp = model.generate_content(prompt)
            return resp
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower():
                if attempt < max_retries - 1:
                    rotate_api_key()
                    time.sleep(1)
                    continue
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            raise e
    raise Exception(f"[{AGENT_NAME}] All API keys exhausted")

genai.configure(api_key=get_current_api_key())
model = genai.GenerativeModel(MODEL_NAME)
print(f"🔑 [{AGENT_NAME}] Initialized with API key #{CURRENT_KEY_INDEX + 1}/{len(GENAI_KEYS)}")

# UTILITY FUNCTIONS

def extract_json(text: str):
    if text is None:
        return None
    text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"```", "", text).strip()
    m = re.search(r"(\[|\{)[\s\S]*(\]|\})", text)
    if not m:
        return None
    json_str = text[m.start():m.end()]
    try:
        return json.loads(json_str)
    except:
        try:
            return json.loads(re.sub(r",\s*([\]}])", r"\1", json_str))
        except:
            return None

def prune_memory(memory: List[Dict], max_items: int = MAX_MEMORY_ITEMS):
    if len(memory) > max_items:
        removed = len(memory) - max_items
        memory[:] = memory[-max_items:]
        gc.collect()
        print(f"🧹 [{AGENT_NAME}] Pruned {removed} memory items")
        return removed
    return 0

def cleanup_old_files():
    if not AUTO_CLEANUP_OLD_FILES:
        return 0
    
    try:
        all_files = []
        for dir_path in DIRS.values():
            all_files.extend(list(dir_path.glob('*.*')))
        
        all_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        max_files = KEEP_LAST_N_ITERATIONS * 10  # 10 files per iteration estimate
        
        deleted = 0
        for old_file in all_files[max_files:]:
            old_file.unlink()
            deleted += 1
        
        if deleted > 0:
            print(f"🗑️  [{AGENT_NAME}] Cleaned {deleted} old files")
        return deleted
    except Exception as e:
        print(f"⚠️  [{AGENT_NAME}] Cleanup error: {e}")
        return 0

def save_to_file(content: str, filename: str, category: str = 'data'):
    try:
        file_path = DIRS.get(category, DIRS['data']) / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"💾 [{AGENT_NAME}] Saved: {filename}")
        return str(file_path)
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Save error: {e}")
        return None

# ANTI-DETECTION & STEALTH

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

def get_random_user_agent():
    return random.choice(USER_AGENTS)

def add_stealth_scripts(page):
    if not STEALTH_MODE:
        return
    
    try:
        page.add_init_script("""
            // Remove webdriver property
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            
            // Override permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );
            
            // Mock plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            // Mock languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
        """)
        print(f"🛡️  [{AGENT_NAME}] Stealth mode activated")
    except Exception as e:
        print(f"⚠️  [{AGENT_NAME}] Stealth setup error: {e}")

def human_like_delay():
    if SIMULATE_HUMAN_BEHAVIOR:
        delay = random.randint(*RANDOM_DELAY_RANGE) / 1000
        time.sleep(delay)
        return delay
    return 0

# ═══════════════════════════════════════════════════════════════════════
# AUTO-DISCOVERY & CRAWLING
# ═══════════════════════════════════════════════════════════════════════

class CrawlManager:
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.visited: Set[str] = set()
        self.to_visit: deque = deque([base_url])
        self.crawl_map: Dict[str, List[str]] = {}
        self.lock = threading.Lock()
    
    def discover_links(self, page, current_url: str) -> List[str]:
        try:
            links = page.evaluate("""
                () => {
                    return Array.from(document.querySelectorAll('a[href]'))
                        .map(a => a.href)
                        .filter(href => href && href.startsWith('http'));
                }
            """)
            
            # Filter links to same domain
            valid_links = []
            for link in links:
                parsed = urlparse(link)
                if parsed.netloc == self.base_domain:
                    # Clean URL
                    clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                    if clean_url not in self.visited and len(self.visited) < MAX_PAGES_PER_DOMAIN:
                        valid_links.append(clean_url)
            
            with self.lock:
                self.crawl_map[current_url] = valid_links
                for link in valid_links:
                    if link not in self.visited:
                        self.to_visit.append(link)
            
            print(f"🔍 [{AGENT_NAME}] Discovered {len(valid_links)} new links")
            return valid_links
            
        except Exception as e:
            print(f"❌ [{AGENT_NAME}] Link discovery error: {e}")
            return []
    
    def get_next_url(self) -> Optional[str]:
        with self.lock:
            if not self.to_visit:
                return None
            
            if CRAWL_STRATEGY == "depth_first":
                url = self.to_visit.pop()  # LIFO
            else:  # breadth_first
                url = self.to_visit.popleft()  # FIFO
            
            self.visited.add(url)
            return url
    
    def save_crawl_map(self, iteration: int):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crawl_map_{timestamp}_iter{iteration}.json"
            
            map_data = {
                "base_url": self.base_url,
                "total_visited": len(self.visited),
                "strategy": CRAWL_STRATEGY,
                "map": self.crawl_map
            }
            
            save_to_file(json.dumps(map_data, indent=2), filename, 'crawl_maps')
            return filename
        except Exception as e:
            print(f"❌ [{AGENT_NAME}] Crawl map save error: {e}")
            return None

# ═══════════════════════════════════════════════════════════════════════
# FORM AUTOMATION
# ═══════════════════════════════════════════════════════════════════════

def detect_forms(page) -> List[Dict]:
    try:
        forms = page.evaluate("""
            () => {
                return Array.from(document.querySelectorAll('form')).map((form, idx) => {
                    const inputs = Array.from(form.querySelectorAll('input, textarea, select')).map(input => ({
                        type: input.type || input.tagName.toLowerCase(),
                        name: input.name,
                        id: input.id,
                        placeholder: input.placeholder,
                        required: input.required,
                        value: input.value
                    }));
                    
                    return {
                        index: idx,
                        action: form.action,
                        method: form.method,
                        inputs: inputs,
                        submitButton: form.querySelector('button[type="submit"], input[type="submit"]') ? true : false
                    };
                });
            }
        """)
        
        if forms:
            print(f"📝 [{AGENT_NAME}] Detected {len(forms)} forms")
        return forms
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Form detection error: {e}")
        return []

def auto_fill_form(page, form_data: Dict, goal: str, iteration: int) -> bool:
    if not AUTO_FILL_FORMS:
        return False
    
    try:
        print(f"🤖 [{AGENT_NAME}] AI filling form...")
        
        # Use AI to determine form values
        prompt = f"""Given this form and goal, suggest values to fill:

GOAL: {goal}
FORM INPUTS: {json.dumps(form_data['inputs'][:10])}

Return JSON: {{"field_name": "suggested_value", ...}}
Only suggest safe, test values. For emails use test@example.com format."""

        resp = call_gemini_with_retry(prompt)
        values = extract_json(resp.text)
        
        if not values:
            print(f"⚠️  [{AGENT_NAME}] AI couldn't suggest form values")
            return False
        
        # Fill form
        for input_data in form_data['inputs']:
            field_name = input_data.get('name') or input_data.get('id')
            if field_name and field_name in values:
                try:
                    selector = f"[name='{field_name}']" if input_data.get('name') else f"#{field_name}"
                    
                    if input_data['type'] == 'select':
                        page.select_option(selector, values[field_name])
                    else:
                        page.fill(selector, str(values[field_name]))
                    
                    # Human-like delay
                    delay = random.randint(*FORM_FILL_DELAY_MS) / 1000
                    time.sleep(delay)
                    
                    print(f"  ✓ Filled: {field_name}")
                except Exception as e:
                    print(f"  ⚠️  Could not fill {field_name}: {e}")
        
        # Save form data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_to_file(
            json.dumps({"form": form_data, "values": values}, indent=2),
            f"form_{timestamp}_iter{iteration}.json",
            'forms'
        )
        
        return True
        
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Auto-fill error: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════
# API & NETWORK MONITORING
# ═══════════════════════════════════════════════════════════════════════

class NetworkMonitor:
    
    def __init__(self):
        self.api_calls: List[Dict] = []
        self.graphql_queries: List[Dict] = []
        self.lock = threading.Lock()
    
    def setup_listeners(self, page):
        if not CAPTURE_API_REQUESTS:
            return
        
        def on_request(request):
            try:
                url = request.url
                
                # Capture API calls
                if any(api_indicator in url for api_indicator in ['/api/', '/graphql', '.json', '/v1/', '/v2/']):
                    with self.lock:
                        self.api_calls.append({
                            "timestamp": datetime.now().isoformat(),
                            "method": request.method,
                            "url": url,
                            "headers": dict(request.headers),
                            "post_data": request.post_data if request.method == "POST" else None
                        })
                
                # Capture GraphQL
                if CAPTURE_GRAPHQL and 'graphql' in url.lower():
                    post_data = request.post_data
                    if post_data:
                        try:
                            gql_data = json.loads(post_data)
                            with self.lock:
                                self.graphql_queries.append({
                                    "timestamp": datetime.now().isoformat(),
                                    "query": gql_data.get('query'),
                                    "variables": gql_data.get('variables')
                                })
                        except:
                            pass
            except:
                pass
        
        def on_response(response):
            try:
                url = response.url
                if any(api_indicator in url for api_indicator in ['/api/', '/graphql', '.json']):
                    # Find matching request
                    with self.lock:
                        for api_call in reversed(self.api_calls):
                            if api_call['url'] == url and 'response' not in api_call:
                                try:
                                    api_call['response'] = {
                                        "status": response.status,
                                        "headers": dict(response.headers),
                                        "body": response.text() if response.ok else None
                                    }
                                except:
                                    pass
                                break
            except:
                pass
        
        page.on("request", on_request)
        page.on("response", on_response)
        
        print(f"🌐 [{AGENT_NAME}] Network monitoring active")
    
    def save_logs(self, iteration: int):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if self.api_calls:
                filename = f"api_calls_{timestamp}_iter{iteration}.json"
                save_to_file(json.dumps(self.api_calls, indent=2), filename, 'api_logs')
                print(f"📡 [{AGENT_NAME}] Saved {len(self.api_calls)} API calls")
            
            if self.graphql_queries:
                filename = f"graphql_{timestamp}_iter{iteration}.json"
                save_to_file(json.dumps(self.graphql_queries, indent=2), filename, 'api_logs')
                print(f"🔷 [{AGENT_NAME}] Saved {len(self.graphql_queries)} GraphQL queries")
            
        except Exception as e:
            print(f"❌ [{AGENT_NAME}] Network log save error: {e}")

# ═══════════════════════════════════════════════════════════════════════
# SESSION MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════

def save_session(page, session_name: str = "default"):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Get cookies
        cookies = page.context.cookies()
        
        # Get storage
        storage = page.evaluate("""
            () => ({
                localStorage: Object.entries(localStorage),
                sessionStorage: Object.entries(sessionStorage)
            })
        """)
        
        session_data = {
            "timestamp": timestamp,
            "url": page.url,
            "cookies": cookies,
            "localStorage": storage['localStorage'],
            "sessionStorage": storage['sessionStorage']
        }
        
        filename = f"session_{session_name}_{timestamp}.json"
        save_to_file(json.dumps(session_data, indent=2), filename, 'sessions')
        
        print(f"💾 [{AGENT_NAME}] Session saved: {session_name}")
        return filename
        
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Session save error: {e}")
        return None

def load_session(page, session_file: Path):
    try:
        with open(session_file, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
        
        # Restore cookies
        page.context.add_cookies(session_data['cookies'])
        
        # Restore localStorage and sessionStorage
        page.evaluate("""
            (storage) => {
                storage.localStorage.forEach(([key, value]) => {
                    localStorage.setItem(key, value);
                });
                storage.sessionStorage.forEach(([key, value]) => {
                    sessionStorage.setItem(key, value);
                });
            }
        """, {"localStorage": session_data['localStorage'], "sessionStorage": session_data['sessionStorage']})
        
        print(f"✅ [{AGENT_NAME}] Session restored")
        return True
        
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Session load error: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════
# STRUCTURED DATA EXTRACTION
# ═══════════════════════════════════════════════════════════════════════

def extract_structured_data(page, iteration: int):
    if not EXTRACT_STRUCTURED_DATA:
        return None
    
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        structured = {}
        
        # Extract JSON-LD
        json_ld = page.evaluate("""
            () => {
                const scripts = Array.from(document.querySelectorAll('script[type="application/ld+json"]'));
                return scripts.map(s => {
                    try {
                        return JSON.parse(s.textContent);
                    } catch {
                        return null;
                    }
                }).filter(Boolean);
            }
        """)
        if json_ld:
            structured['json_ld'] = json_ld
        
        # Extract OpenGraph tags
        og_tags = page.evaluate("""
            () => {
                const tags = {};
                document.querySelectorAll('meta[property^="og:"]').forEach(meta => {
                    tags[meta.getAttribute('property')] = meta.getAttribute('content');
                });
                return tags;
            }
        """)
        if og_tags:
            structured['opengraph'] = og_tags
        
        # Extract Twitter Card tags
        twitter_tags = page.evaluate("""
            () => {
                const tags = {};
                document.querySelectorAll('meta[name^="twitter:"]').forEach(meta => {
                    tags[meta.getAttribute('name')] = meta.getAttribute('content');
                });
                return tags;
            }
        """)
        if twitter_tags:
            structured['twitter_card'] = twitter_tags
        
        # Extract Schema.org microdata
        microdata = page.evaluate("""
            () => {
                const items = [];
                document.querySelectorAll('[itemscope]').forEach(elem => {
                    const item = {
                        type: elem.getAttribute('itemtype'),
                        properties: {}
                    };
                    elem.querySelectorAll('[itemprop]').forEach(prop => {
                        const name = prop.getAttribute('itemprop');
                        const value = prop.getAttribute('content') || prop.textContent.trim();
                        item.properties[name] = value;
                    });
                    items.push(item);
                });
                return items;
            }
        """)
        if microdata:
            structured['microdata'] = microdata
        
        if structured:
            filename = f"structured_{timestamp}_iter{iteration}.json"
            save_to_file(json.dumps(structured, indent=2), filename, 'structured')
            print(f"📊 [{AGENT_NAME}] Extracted structured data")
            return structured
        
        return None
        
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Structured data extraction error: {e}")
        return None

# ═══════════════════════════════════════════════════════════════════════
# AUTO-SCROLL & LAZY LOAD HANDLING
# ═══════════════════════════════════════════════════════════════════════

def auto_scroll_page(page, max_scrolls: int = 10):
    if not AUTO_SCROLL_TO_LOAD:
        return 0
    
    try:
        print(f"📜 [{AGENT_NAME}] Auto-scrolling to load content...")
        
        scroll_count = 0
        previous_height = 0
        
        for i in range(max_scrolls):
            # Get current scroll height
            current_height = page.evaluate("document.body.scrollHeight")
            
            if current_height == previous_height:
                # No new content loaded
                break
            
            # Scroll to bottom
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            
            # Wait for content to load
            time.sleep(random.uniform(1, 2))
            
            previous_height = current_height
            scroll_count += 1
        
        # Scroll back to top
        page.evaluate("window.scrollTo(0, 0)")
        
        print(f"  ✓ Scrolled {scroll_count} times")
        return scroll_count
        
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Auto-scroll error: {e}")
        return 0

# ═══════════════════════════════════════════════════════════════════════
# JAVASCRIPT EXECUTION
# ═══════════════════════════════════════════════════════════════════════

def execute_custom_js(page, script: str, description: str = "custom script"):
    try:
        result = page.evaluate(script)
        print(f"⚡ [{AGENT_NAME}] Executed: {description}")
        return result
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] JS execution error: {e}")
        return None

def capture_console_logs(page):
    console_logs = []
    
    def on_console(msg):
        console_logs.append({
            "type": msg.type,
            "text": msg.text,
            "timestamp": datetime.now().isoformat()
        })
    
    page.on("console", on_console)
    
    return console_logs

# ═══════════════════════════════════════════════════════════════════════
# ADVANCED FILE CONVERSION POWERS
# ═══════════════════════════════════════════════════════════════════════

def save_images_from_page(page, goal: str, iteration: int):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        images = page.evaluate("""
            () => {
                return Array.from(document.querySelectorAll('img')).map(img => ({
                    src: img.src,
                    alt: img.alt || 'image'
                })).filter(img => img.src && img.src.startsWith('http'));
            }
        """)
        
        saved_count = 0
        for idx, img in enumerate(images[:20]):
            try:
                response = requests.get(img['src'], timeout=10)
                if response.status_code == 200:
                    ext = img['src'].split('.')[-1].split('?')[0][:4] or 'jpg'
                    filename = f"img_{timestamp}_iter{iteration}_{idx+1}.{ext}"
                    filepath = DIRS['images'] / filename
                    
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    saved_count += 1
            except:
                continue
        
        print(f"📸 [{AGENT_NAME}] Saved {saved_count} images")
        return saved_count
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Image save error: {e}")
        return 0

def export_to_pdf(page, goal: str, iteration: int):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"page_{timestamp}_iter{iteration}.pdf"
        filepath = DIRS['pdfs'] / filename
        
        page.pdf(path=str(filepath), format='A4')
        print(f"📄 [{AGENT_NAME}] PDF exported: {filename}")
        return str(filepath)
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] PDF export error: {e}")
        return None

def export_to_csv(page, goal: str, iteration: int):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        tables = page.evaluate("""
            () => {
                return Array.from(document.querySelectorAll('table')).map(table => {
                    const rows = Array.from(table.querySelectorAll('tr'));
                    return rows.map(row => {
                        return Array.from(row.querySelectorAll('th, td')).map(cell => cell.innerText.trim())
;
                    });
                });
            }
        """)
        
        saved_count = 0
        for idx, table_data in enumerate(tables):
            if table_data:
                filename = f"table_{timestamp}_iter{iteration}_{idx+1}.csv"
                filepath = DIRS['csv'] / filename
                
                with open(filepath, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerows(table_data)
                saved_count += 1
        
        print(f"📊 [{AGENT_NAME}] Exported {saved_count} CSV tables")
        return saved_count
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] CSV export error: {e}")
        return 0

def export_to_xml(page, goal: str, iteration: int):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        content = page.evaluate("() => document.body.innerText")
        
        prompt = f"""Convert this content to valid XML for: {goal}

CONTENT: {content[:2000]}

Return ONLY valid XML with semantic structure.
Example: <data><item><name>...</name><value>...</value></item></data>"""
        
        resp = call_gemini_with_retry(prompt)
        xml_content = re.sub(r'```(?:xml)?\n?', '', resp.text.strip())
        
        filename = f"data_{timestamp}_iter{iteration}.xml"
        filepath = DIRS['xml'] / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        print(f"📋 [{AGENT_NAME}] XML exported: {filename}")
        return str(filepath)
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] XML export error: {e}")
        return None

def export_to_docx(page, goal: str, iteration: int):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        content = page.evaluate("""
            () => {
                return {
                    title: document.title,
                    html: document.body.innerHTML
                };
            }
        """)
        
        doc_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{content['title']}</title>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; line-height: 1.8; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; }}
        p {{ margin: 15px 0; }}
        a {{ color: #3498db; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <h1>{content['title']}</h1>
    <p><em>Extracted by {AGENT_NAME} on {timestamp}</em></p>
    <hr>
    <div>{content['html']}</div>
    <hr>
    <footer><small>Generated by {AGENT_NAME} v{AGENT_VERSION}</small></footer>
</body>
</html>"""
        
        filename = f"doc_{timestamp}_iter{iteration}.html"
        filepath = DIRS['docs'] / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(doc_html)
        
        print(f"📝 [{AGENT_NAME}] Document exported: {filename}")
        return str(filepath)
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Document export error: {e}")
        return None

# ═══════════════════════════════════════════════════════════════════════
# DATA EXTRACTION
# ═══════════════════════════════════════════════════════════════════════

def extract_and_save_data(page, goal: str, iteration: int):
    """Extract and analyze page data with AI."""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        visible_text = page.evaluate("() => document.body.innerText")
        links = page.evaluate("""
            () => Array.from(document.querySelectorAll('a')).map(a => ({
                text: a.innerText.trim(),
                href: a.href
            })).filter(link => link.href && link.href.startsWith('http'))
        """)
        
        # Save raw data
        save_to_file(visible_text, f"data_{timestamp}_iter{iteration}.txt", 'data')
        if links:
            save_to_file(json.dumps(links, indent=2), f"links_{timestamp}_iter{iteration}.json", 'data')
        
        # AI analysis
        try:
            extract_prompt = f"""Extract relevant information for: {goal}

PAGE CONTENT: {visible_text[:3000]}

Return JSON: {{"key_findings": "summary", "relevant_data": ["item1", "item2"]}}"""
            
            resp = call_gemini_with_retry(extract_prompt)
            analysis = extract_json(resp.text)
            if analysis:
                save_to_file(json.dumps(analysis, indent=2), f"analysis_{timestamp}_iter{iteration}.json", 'data')
                print(f"✅ [{AGENT_NAME}] Analysis: {analysis.get('key_findings', '')[:60]}")
        except:
            pass
        
        return True
    except Exception as e:
        print(f"❌ [{AGENT_NAME}] Extract error: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════
# AI PLANNER
# ═══════════════════════════════════════════════════════════════════════

def ask_gemini_for_plan(dom: str, goal: str, memory: List[Dict]) -> List[Dict]:
    """Generate intelligent action plan using AI."""
    memory_summary = [{"action": m.get("action"), "success": m.get("success")} for m in memory[-5:]]
    
    prompt = f"""You are {AGENT_NAME} - an intelligent browser automation agent.

MISSION: {goal}
RECENT ACTIONS: {json.dumps(memory_summary)}
PAGE CONTENT: {dom[:MAX_DOM_SIZE_FOR_PLANNING]}

AVAILABLE ACTIONS:
1. navigate: Full URLs only (https://...)
2. click: CSS selectors, XPath, or text
3. type: Input text
4. wait: Pause (milliseconds)
5. extract_data: Save current page data
6. save_images: Download all images
7. export_pdf: Save page as PDF
8. export_csv: Extract tables to CSV
9. export_xml: Convert data to XML
10. export_docx: Save as document
11. auto_scroll: Scroll to load lazy content
12. discover_links: Auto-discover links on page
13. detect_forms: Find all forms on page
14. fill_form: AI-powered form filling (by form index)
15. capture_api: Monitor API requests/responses
16. save_session: Save cookies & storage
17. extract_structured: Get JSON-LD, OpenGraph, microdata
18. execute_js: Run custom JavaScript

RULES:
- Use specific, accurate selectors
- Extract data before navigating away
- Use actual URLs from page content
- Use discover_links to find new pages
- Use detect_forms before fill_form
- Capture structured data for rich content

Return JSON array:
[
  {{"id": 1, "action": "action_name", "selector": "...", "value": "...", "reasoning": "why"}}
]
"""
    
    resp = call_gemini_with_retry(prompt)
    plan = extract_json(resp.text)
    if not isinstance(plan, list):
        raise ValueError(f"[{AGENT_NAME}] Planner returned invalid format")
    return plan

# ═══════════════════════════════════════════════════════════════════════
# ACTION EXECUTOR
# ═══════════════════════════════════════════════════════════════════════

def execute_step(page, step: Dict, memory: List[Dict], iteration: int, crawl_mgr=None, network_mon=None, detected_forms=None) -> Dict:
    """Execute a single action step with advanced error handling."""
    outcome = {
        "id": step.get("id"),
        "action": step.get("action"),
        "success": False,
        "error": None
    }
    
    action = step.get("action")
    selector = step.get("selector", "")
    value = step.get("value", "")
    
    print(f"▶️  [{AGENT_NAME}] {action}: {(selector or value)[:50]}")
    
    for attempt in range(STEP_MAX_RETRIES):
        try:
            if action == "navigate":
                if value and not value.startswith('http'):
                    href = page.evaluate(f"() => {{const e = document.querySelector('{value}'); return e ? e.href : null;}}")
                    value = href if href else value
                page.goto(value, wait_until="domcontentloaded", timeout=30000)
                time.sleep(2)
                human_like_delay()
            
            elif action == "click":
                clicked = False
                # Try XPath first if it looks like XPath
                if USE_XPATH_SELECTORS and (selector.startswith('//') or selector.startswith('(/')):
                    try:
                        page.click(f"xpath={selector}", timeout=8000)
                        clicked = True
                        print(f"  ✓ Using: xpath")
                    except:
                        pass
                
                if not clicked:
                    strategies = [
                        ('selector', lambda: page.click(selector, timeout=8000)),
                        ('text', lambda: page.click(f"text=/{selector}/i", timeout=5000)),
                        ('aria', lambda: page.click(f"[aria-label*='{selector}']", timeout=5000))
                    ]
                    for strategy_name, strategy_func in strategies:
                        try:
                            strategy_func()
                            clicked = True
                            print(f"  ✓ Using: {strategy_name}")
                            break
                        except:
                            continue
                if not clicked:
                    raise Exception(f"Could not click: {selector}")
                time.sleep(1)
                human_like_delay()
            
            elif action == "type":
                page.click(selector, timeout=5000)
                page.keyboard.type(value, delay=50)
                time.sleep(0.5)
                human_like_delay()
            
            elif action == "wait":
                time.sleep(int(value) / 1000 if str(value).isdigit() else 2)
            
            elif action == "extract_data":
                extract_and_save_data(page, value or "general", iteration)
            
            elif action == "save_images":
                save_images_from_page(page, value or "images", iteration)
            
            elif action == "export_pdf":
                export_to_pdf(page, value or "page", iteration)
            
            elif action == "export_csv":
                export_to_csv(page, value or "tables", iteration)
            
            elif action == "export_xml":
                export_to_xml(page, value or "data", iteration)
            
            elif action == "export_docx":
                export_to_docx(page, value or "document", iteration)
            
            elif action == "auto_scroll":
                max_scrolls = int(value) if str(value).isdigit() else 10
                auto_scroll_page(page, max_scrolls)
            
            elif action == "discover_links":
                if crawl_mgr and AUTO_DISCOVER_LINKS:
                    crawl_mgr.discover_links(page, page.url)
                else:
                    print(f"  ⚠️  Crawl manager not initialized")
            
            elif action == "detect_forms":
                forms = detect_forms(page)
                if detected_forms is not None:
                    detected_forms.clear()
                    detected_forms.extend(forms)
                print(f"  ✓ Found {len(forms)} forms")
            
            elif action == "fill_form":
                if detected_forms and len(detected_forms) > 0:
                    form_idx = int(selector) if str(selector).isdigit() else 0
                    if form_idx < len(detected_forms):
                        auto_fill_form(page, detected_forms[form_idx], value or "form filling", iteration)
                    else:
                        print(f"  ⚠️  Form index {form_idx} out of range")
                else:
                    print(f"  ⚠️  No forms detected, run detect_forms first")
            
            elif action == "capture_api":
                if network_mon:
                    network_mon.save_logs(iteration)
                else:
                    print(f"  ⚠️  Network monitor not initialized")
            
            elif action == "save_session":
                session_name = value or "default"
                save_session(page, session_name)
            
            elif action == "extract_structured":
                extract_structured_data(page, iteration)
            
            elif action == "execute_js":
                result = execute_custom_js(page, value, selector or "custom script")
                if result:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    save_to_file(
                        json.dumps({"result": result}, indent=2),
                        f"js_result_{timestamp}_iter{iteration}.json",
                        'data'
                    )
            
            outcome["success"] = True
            break
            
        except Exception as e:
            outcome["error"] = str(e)[:100]
            if attempt < STEP_MAX_RETRIES - 1:
                print(f"  ⚠️  Retry {attempt + 1}/{STEP_MAX_RETRIES}")
                time.sleep(1)
    
    memory.append({
        "timestamp": datetime.now().isoformat(),
        "action": action,
        "success": outcome["success"],
        "error": outcome["error"],
        "url": page.url
    })
    
    if len(memory) % 10 == 0:
        prune_memory(memory)
    
    return outcome

# ═══════════════════════════════════════════════════════════════════════
# MAIN EXECUTION ENGINE
# ═══════════════════════════════════════════════════════════════════════

def run_cyprus_agent(goal: str):
    """Run the CWT-CYPRUS autonomous agent."""
    memory = []
    iteration = 0
    
    print(f"""
╔═══════════════════════════════════════════════════════════════════════╗
║                    {AGENT_NAME} AGENT INITIALIZED                    ║
║                       Version: {AGENT_VERSION}                        ║
╠═══════════════════════════════════════════════════════════════════════╣
║  🎯 Mission: {goal[:55]}{"..." if len(goal) > 55 else ""}
║  📁 Output: {OUTPUT_DIR}
║  🧠 AI Model: {MODEL_NAME}
║  🛡️  Stealth: {"ON" if STEALTH_MODE else "OFF"} | 🌐 API Monitor: {"ON" if CAPTURE_API_REQUESTS else "OFF"}
║  🔍 Auto-Crawl: {"ON" if AUTO_DISCOVER_LINKS else "OFF"} | 📝 Auto-Forms: {"ON" if AUTO_FILL_FORMS else "OFF"}
╚═══════════════════════════════════════════════════════════════════════╝
""")
    
    with sync_playwright() as p:
        # Browser launch with stealth
        user_agent = get_random_user_agent() if RANDOMIZE_USER_AGENT else None
        
        browser = p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            user_agent=user_agent,
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = context.new_page()
        
        # Setup stealth
        if STEALTH_MODE:
            add_stealth_scripts(page)
        
        # Initialize managers
        crawl_manager = None
        network_monitor = NetworkMonitor()
        detected_forms = []
        console_logs = capture_console_logs(page) if True else []
        
        # Setup network monitoring
        if CAPTURE_API_REQUESTS:
            network_monitor.setup_listeners(page)
        
        # ✅ SMART URL DETECTION: Parse URL from mission instead of Google search
        url_match = re.search(r'https?://[^\s\'"]+', goal)
        if url_match:
            start_url = url_match.group(0)
            print(f"🎯 [{AGENT_NAME}] Detected URL in mission: {start_url}")
            
            # Initialize crawl manager
            if AUTO_DISCOVER_LINKS:
                crawl_manager = CrawlManager(start_url)
        else:
            start_url = f"https://www.google.com/search?q={quote(goal)}"
            print(f"🔍 [{AGENT_NAME}] No URL found, using Google search")
        
        try:
            page.goto(start_url, timeout=30000)
            print(f"✅ [{AGENT_NAME}] Navigated to: {start_url[:60]}")
        except Exception as e:
            print(f"⚠️  [{AGENT_NAME}] Initial navigation: {e}")
        
        while iteration < AGENT_LOOP_LIMIT:
            iteration += 1
            print(f"\n{'═'*70}")
            print(f"🔄 [{AGENT_NAME}] ITERATION {iteration}/{AGENT_LOOP_LIMIT}")
            print(f"🌐 URL: {page.url[:65]}")
            print(f"{'═'*70}")
            
            # Auto-extract periodically
            if iteration % 5 == 0:
                extract_and_save_data(page, goal, iteration)
                
                # Extract structured data
                if EXTRACT_STRUCTURED_DATA:
                    extract_structured_data(page, iteration)
                
                # Save API logs
                if CAPTURE_API_REQUESTS:
                    network_monitor.save_logs(iteration)
                
                # Save crawl map
                if crawl_manager:
                    crawl_manager.save_crawl_map(iteration)
            
            # Auto-cleanup
            if AUTO_CLEANUP_OLD_FILES and iteration % CLEANUP_EVERY_N_ITERATIONS == 0:
                cleanup_old_files()
            
            # Auto-scroll to load lazy content
            if AUTO_SCROLL_TO_LOAD and iteration % 3 == 0:
                auto_scroll_page(page)
            
            # Get DOM
            try:
                dom = page.content()
            except:
                dom = ""
            
            # Get AI plan
            plan = None
            for retry in range(MAX_PLAN_RETRIES):
                try:
                    plan = ask_gemini_for_plan(dom, goal, memory)
                    break
                except Exception as e:
                    error_msg = str(e)
                    if "429" in error_msg or "quota" in error_msg.lower():
                        print(f"❌ [{AGENT_NAME}] API QUOTA EXHAUSTED!")
                        print(f"⚠️  [{AGENT_NAME}] All {len(GENAI_KEYS)} API keys are out of quota")
                        print(f"💡 [{AGENT_NAME}] Solution: Add more API keys or wait for quota reset")
                        
                        # Fallback: Use basic actions without AI
                        print(f"🔄 [{AGENT_NAME}] Switching to MANUAL MODE (no AI planning)")
                        plan = [
                            {"id": 1, "action": "auto_scroll", "value": "10"},
                            {"id": 2, "action": "extract_data", "value": "page content"},
                            {"id": 3, "action": "extract_structured", "value": "structured data"},
                            {"id": 4, "action": "export_pdf", "value": "current page"},
                            {"id": 5, "action": "save_images", "value": "page images"},
                            {"id": 6, "action": "capture_api", "value": "api logs"}
                        ]
                        if crawl_manager:
                            plan.append({"id": 7, "action": "discover_links", "value": "next pages"})
                        break
                    
                    print(f"⚠️  [{AGENT_NAME}] Planner retry {retry + 1}: {error_msg[:50]}")
                    if retry < MAX_PLAN_RETRIES - 1:
                        time.sleep(2)
            
            if not plan:
                print(f"❌ [{AGENT_NAME}] Planning failed, stopping")
                break
            
            print(f"📋 [{AGENT_NAME}] Plan: {len(plan)} steps")
            
            # Execute plan
            for step in plan:
                outcome = execute_step(page, step, memory, iteration, crawl_manager, network_monitor, detected_forms)
                
                if outcome["success"]:
                    print(f"  ✅ Step {step.get('id')} completed")
                else:
                    print(f"  ❌ Step {step.get('id')}: {outcome['error'][:50]}")
                
                time.sleep(0.5)
            
            # Auto-discover and crawl to next page
            if AUTO_DISCOVER_LINKS and crawl_manager and iteration % 3 == 0:
                next_url = crawl_manager.get_next_url()
                if next_url and next_url != page.url:
                    print(f"🔗 [{AGENT_NAME}] Auto-navigating to: {next_url[:60]}")
                    try:
                        page.goto(next_url, timeout=30000)
                        human_like_delay()
                    except Exception as e:
                        print(f"  ⚠️  Navigation failed: {e}")
        
        print(f"""
╔═══════════════════════════════════════════════════════════════════════╗
║                   {AGENT_NAME} MISSION COMPLETE                      ║
╠═══════════════════════════════════════════════════════════════════════╣
║  ✅ Iterations: {iteration}
║  ✅ Actions: {len(memory)}
║  📁 Output: {OUTPUT_DIR}
║  🌐 URLs Visited: {len(crawl_manager.visited) if crawl_manager else 1}
║  📡 API Calls: {len(network_monitor.api_calls) if network_monitor else 0}
║  
║  Check the output directory for all extracted data!
╚═══════════════════════════════════════════════════════════════════════╝
""")
        
        # Final extraction
        extract_and_save_data(page, goal, iteration)
        if EXTRACT_STRUCTURED_DATA:
            extract_structured_data(page, iteration)
        if CAPTURE_API_REQUESTS:
            network_monitor.save_logs(iteration)
        if crawl_manager:
            crawl_manager.save_crawl_map(iteration)
        
        input(f"\n[{AGENT_NAME}] Press Enter to close browser...")
        browser.close()

# ═══════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="CWT-CYPRUS - The Ultimate Autonomous Browser Agent")
    parser.add_argument("--mission", type=str, required=True,
                        help="Mission for the agent, e.g., 'scrape data from website and save as PDF'")
    args = parser.parse_args()

    MISSION = args.mission
    
    print("""
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║   ██████╗██╗    ██╗████████╗      ██████╗██╗   ██╗██████╗ ██████╗██╗ ██╗███████╗
    ║  ██╔════╝██║    ██║╚══██╔══╝     ██╔════╝╚██╗ ██╔╝██╔══██╗██╔══██╗██║ ██║██╔════╝
    ║  ██║     ██║ █╗ ██║   ██║  █████╗██║      ╚████╔╝ ██████╔╝██████╔╝██║ ██║███████╗
    ║  ██║     ██║███╗██║   ██║  ╚════╝██║       ╚██╔╝  ██╔═══╝ ██╔══██╗██║ ██║╚════██║
    ║  ╚██████╗╚███╔███╔╝   ██║        ╚██████╗   ██║   ██║     ██║  ██║╚██████╔╝███████║
    ║   ╚═════╝ ╚══╝╚══╝    ╚═╝         ╚═════╝   ╚═╝   ╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚══════╝
    ╠═══════════════════════════════════════════════════════════════════════╣
    ║                    CYBER WEB TASK - CYPRUS SYSTEM                     ║
    ║          Cyber Yielding Purpose-driven Reasoning & Utils              ║
    ║                                                                       ║
    ║  🚀 The Ultimate Autonomous Browser Agent                            ║
    ║  🧠 AI-Powered • 📸 Image Saver • 📄 Multi-Format Export            ║
    ║  🗑️ Auto-Cleanup • ⚡ Memory-Optimized • 🎯 Smart Navigation        ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    """)
    
    run_cyprus_agent(goal=MISSION)

