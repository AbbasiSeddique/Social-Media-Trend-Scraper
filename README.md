# Social Media Trend Scraper

A multi-platform social media scraping application that monitors **Reddit**, **X (Twitter)**, and **Facebook** for specific keywords. Built with FastAPI, Next.js, and Supabase.

## Features

-   **Multi-Platform Search**: Unified search interface for Reddit, X, and Facebook.
-   **Reddit Integration**: Uses public JSON API for reliable scraping.
-   **X (Twitter) Integration**: Hybrid approach using Nitter (no login) and Twikit (fallback with cookies).
-   **Facebook Integration**: Uses DuckDuckGo discovery + direct scraping to bypass internal search limitations.
-   **Data Persistence**: Stores posts and metadata in Supabase (PostgreSQL).
-   **Modern UI**: Responsive Next.js frontend with real-time status updates.

## Tech Stack

-   **Backend**: Python, FastAPI, Uvicorn
-   **Frontend**: Next.js, TailwindCSS
-   **Database**: Supabase
-   **Scraping Libraries**:
    -   `facebook-scraper`
    -   `twikit`
    -   `ntscraper`
    -   `duckduckgo-search`

## Installation

### Prerequisites

-   Python 3.10+
-   Node.js 16+
-   Supabase Project

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### 2. Backend Setup

Install Python dependencies:

```bash
pip install fastapi uvicorn requests supabase facebook-scraper twikit ntscraper duckduckgo-search
# Fix for facebook-scraper dependency
pip install lxml_html_clean
# Ensure websockets compatibility
pip install websockets==13.0
```

Configure `backend_config.py`:
Open `backend_config.py` and verify your Supabase credentials:

```python
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-service-role-key"
```

### 3. Database Setup (Supabase)

Run the following SQL in your Supabase SQL Editor to create the necessary tables:

```sql
-- Reddit Posts
CREATE TABLE posts (
    post_id TEXT PRIMARY KEY,
    title TEXT,
    subreddit TEXT,
    created_utc TIMESTAMPTZ,
    score INTEGER,
    num_comments INTEGER,
    url TEXT,
    selftext TEXT,
    keyword TEXT,
    scraped_at TIMESTAMPTZ DEFAULT NOW(),
    relevance_score FLOAT
);

-- X (Twitter) Posts
CREATE TABLE x_posts (
    id BIGSERIAL PRIMARY KEY,
    post_id TEXT UNIQUE NOT NULL,
    keyword TEXT,
    username TEXT,
    display_name TEXT,
    text TEXT,
    likes INTEGER DEFAULT 0,
    retweets INTEGER DEFAULT 0,
    replies INTEGER DEFAULT 0,
    post_url TEXT,
    created_at TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ DEFAULT NOW()
);

-- Facebook Posts
CREATE TABLE facebook_posts (
    id BIGSERIAL PRIMARY KEY,
    post_id TEXT UNIQUE NOT NULL,
    keyword TEXT,
    page_name TEXT,
    text TEXT,
    likes INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    post_url TEXT,
    created_at TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 4. Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
npm install
```

Configure `src/lib/supa_client.js` or `.env.local` with your Supabase anonymous key if different from backend.

## Authentication (Crucial)

To enable scraping for X and Facebook, you must provide valid session cookies, as these platforms block automated logins.

### Facebook Cookies
1.  Install the Chrome extension **"Get cookies.txt LOCALLY"**.
2.  Log into Facebook.
3.  Export cookies via the extension.
4.  Save the file as `fb_cookies.txt` in the root project directory.

### X (Twitter) Cookies
1.  Log into X (Twitter).
2.  Export cookies using the same extension.
3.  Save the file as `x_cookies.txt` in the root project directory.
4.  The system will automatically convert this to the JSON format used by Twikit.

> **Note**: These cookie files are ignored by git (`.gitignore`) for security. You must generate them on each machine you run the scraper on.

## Running the Application

You need to run the backend and frontend in separate terminals.

**Terminal 1: Backend**
```powershell
python api_server.py
```
*Server will run on http://localhost:8000*

**Terminal 2: Frontend**
```powershell
cd frontend
npm run dev
```
*App will be available at http://localhost:3000*

## Usage

1.  Open http://localhost:3000
2.  Select platforms to scrape (Reddit, X, Facebook).
3.  Enter a keyword (e.g., "technology").
4.  Click **SEARCH**.
5.  Results will stream in. Please allow up to 60 seconds for external scrapers to complete.
