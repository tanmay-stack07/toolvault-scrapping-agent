# ToolVault Scraper

**ToolVault Scraper** is an intelligent AI agent that scrapes, classifies, and organizes AI tools into a centralized database and Google Sheet. It automates the process of curating tools for indie hackers and developers.

## 🚀 Features

- **🕷️ Intelligent Scraping**: Uses **Playwright** to visit websites and extract semantic content (Title, Meta Description, Hero Text).
- **🧠 AI Classification**: Uses **Qwen 2.5 (via Fireworks AI)** to categorize tools (e.g., AI Tools, Dev Tools, Productivity) and determine pricing models (Free, Paid, Freemium).
- **🗄️ Vector Database**: Stores tool metadata and vector embeddings in **Supabase (PostgreSQL + pgvector)** for semantic search.
- **📊 Google Sheets Sync**: Automatically syncs curated and classified tools to a public Google Sheet.
- **⚡ CLI Automation**: Simple command-line interface to manage the entire pipeline.

## 🛠️ Tech Stack

- **Python 3.10+**
- **Supabase** (Database & Vector Store)
- **Playwright** (Headless Browser)
- **Fireworks AI** (LLM Inference)
- **Google Sheets API** (Data Export)

## ⚙️ Setup

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/toolvault-scrapper.git
    cd toolvault-scrapper
    ```

2.  **Install dependencies**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    playwright install chromium
    ```

3.  **Environment Variables**:
    Create a `.env` file in the root directory:
    ```ini
    SUPABASE_URL=your_supabase_url
    SUPABASE_KEY=your_supabase_service_role_key
    FIREWORKS_API_KEY=your_fireworks_api_key
    
    # Google Sheets Credentials (Minified JSON)
    GOOGLE_CREDS_JSON={"type": "service_account", ...}
    GOOGLE_SHEET_NAME="ToolVault – My AI Tools"
    ```

4.  **Database Setup**:
    Run the SQL scripts in your Supabase SQL Editor:
    - `phase2_setup.sql` (Creates ingestion tables)
    - `phase3_setup.sql` (Creates metadata tables & vector extension)

## 🏃 Usage

The project is controlled via the `main.py` CLI.

### 1. Add & Process a New Tool (Recommended)
Adds a URL, scrapes it, classifies it, and syncs it to Sheets immediately.
```bash
python main.py all https://lovable.dev
```

### 2. Add a URL to Queue
Only adds the URL to the database for later processing.
```bash
python main.py add https://v0.dev
```

### 3. Run the Pipeline
Processes all pending URLs in the queue (Scrape -> Classify -> Sync).
```bash
python main.py run
```

## 📂 Project Structure

- `src/ingest`: Handles raw data entry and storage.
- `src/intel`: Scrapes websites using Playwright.
- `src/classify`: AI classification logic using LLMs and embeddings.
- `src/sync`: Exports processed data to Google Sheets.
- `main.py`: Central CLI orchestrator.

## 📄 License

MIT License.
