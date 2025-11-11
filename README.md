# Heather's Heroes - Market Tracker

A comprehensive weekly market intelligence system designed to track demand, competition, social sentiment, and market signals for Heather's Heroes dog training products.

## Overview

This market tracker answers the critical question: **"Is performance changing because of US — or because the MARKET is shifting beneath us?"**

### What It Tracks

The tracker operates on **4 core pillars**:

1. **Category Demand & Attention** - Google Trends, Share of Search, keyword movements
2. **Competitive Landscape** - Competitor ads, pricing, activity, and market saturation
3. **Social & Sentiment** - Reddit discussions, YouTube content, trending topics
4. **Product & Category Micro-Signals** - Training ideologies, behavior trends, category shifts

### Weekly Report Sections

Each week, you'll receive a comprehensive report with:

1. **Market Pulse** - Category demand changes, rising/falling keywords
2. **Share of Search** - Your brand vs. competitors in search demand
3. **Competition Check-In** - Competitor activity, new ads, promotions
4. **Social Sentiment** - Reddit/YouTube discussions and sentiment analysis
5. **Category Micro-Shifts** - Early warning signals for market changes
6. **Actionable Recommendations** - Specific action items for the week

## Quick Start

### Prerequisites

- Python 3.8 or higher
- API keys for:
  - Reddit API (optional but recommended)
  - YouTube Data API (optional but recommended)
  - Meta Ad Library (manual collection)

### Installation

1. **Clone the repository**
   ```bash
   cd marketing-tracker-test
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the tracker**
   ```bash
   # Copy example configuration
   cp config.yaml.example config.yaml

   # Copy example environment file
   cp .env.example .env
   ```

4. **Edit configuration files**

   **config.yaml** - Configure your brand, competitors, and keywords:
   ```yaml
   brand:
     name: "Heather's Heroes"
     keywords:
       - "heathers heroes"

   competitors:
     - name: "Blue-9"
       aliases: ["blue 9", "balance harness"]
   # ... add more competitors
   ```

   **.env** - Add your API keys:
   ```bash
   REDDIT_CLIENT_ID=your_reddit_client_id
   REDDIT_CLIENT_SECRET=your_reddit_secret
   YOUTUBE_API_KEY=your_youtube_api_key
   ```

### First Run

Run the tracker for the current week:

```bash
python main.py
```

This will:
1. Collect data from all enabled sources
2. Analyze trends and generate insights
3. Create a weekly report in `reports/`

The first run establishes a baseline. Week-over-week comparisons will appear starting from the second run.

## Usage

### Basic Usage

```bash
# Run for current week (last Monday through Sunday)
python main.py

# Run for a specific week
python main.py --week-start 2024-01-08

# Generate both Markdown and HTML reports
python main.py --format both

# Use custom config file
python main.py --config my-config.yaml
```

### Weekly Workflow

1. **Run the tracker every Monday** (or your preferred day)
   ```bash
   python main.py
   ```

2. **Review the generated report** in `reports/market_report_YYYY-MM-DD.md`

3. **Take action** on the recommendations

4. **(Optional) Add competitor ad data** by creating a JSON file in `data/ads/` (see below)

### Adding Competitor Ad Data

Meta Ad Library doesn't have a straightforward public API. To include competitor ad data:

1. Visit [Meta Ad Library](https://www.facebook.com/ads/library/)
2. Search for each competitor
3. Note their ad count, new ads, themes, pricing
4. Create a JSON file: `data/ads/YYYY-MM-DD.json`

**Example format:**
```json
{
  "Blue-9": {
    "active_ads_count": 12,
    "new_ads_count": 3,
    "ad_themes": ["educational", "UGC", "testimonial"],
    "prices": [34.99],
    "has_promotion": false,
    "promotion_details": "",
    "notable_changes": ["New video ad format"]
  },
  "Halti": {
    "active_ads_count": 8,
    "new_ads_count": 0,
    "ad_themes": ["feature-led"],
    "prices": [19.99, 24.99],
    "has_promotion": true,
    "promotion_details": "20% off sale",
    "notable_changes": []
  }
}
```

## Configuration Guide

### Competitors

Add all competitors you want to track in `config.yaml`:

```yaml
competitors:
  - name: "Competitor Name"
    aliases: ["alternate name", "common misspelling"]
```

The tracker will:
- Monitor their search trends
- Track social mentions
- Calculate their Share of Search

### Keywords

Organize keywords into categories:

```yaml
keywords:
  category:  # Product category keywords
    - "no pull harness"
    - "dog training tools"

  problems:  # Customer pain points
    - "dog pulling on leash"
    - "reactive dog"

  solutions:  # Solution-oriented searches
    - "how to stop dog pulling"
    - "loose leash training"

  training_ideologies:  # Training philosophies
    - "balanced training"
    - "positive reinforcement"
```

### Data Sources

Enable/disable data sources in `config.yaml`:

```yaml
data_sources:
  google_trends:
    enabled: true

  reddit:
    enabled: true
    subreddits:
      - "dogs"
      - "Dogtraining"

  youtube:
    enabled: true

  meta_ad_library:
    enabled: false  # Requires manual data collection
```

## API Setup

### Reddit API

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Choose "script" type
4. Note your client ID and secret
5. Add to `.env`:
   ```
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_secret
   ```

### YouTube Data API

1. Go to https://console.cloud.google.com/
2. Create a new project (or select existing)
3. Enable "YouTube Data API v3"
4. Create credentials (API Key)
5. Add to `.env`:
   ```
   YOUTUBE_API_KEY=your_api_key
   ```

**Note:** YouTube API has daily quotas. The tracker is designed to stay within free tier limits.

## Understanding Your Reports

### Market Pulse

**What to look for:**
- Is overall demand rising or falling?
- Which keywords are trending up? (Opportunities)
- Which keywords are declining? (Risks)

**Actions:**
- Expand into rising keyword areas
- Reduce spend on declining keywords
- Adjust messaging to match demand

### Share of Search

**What to look for:**
- Your percentage of total search demand
- Competitor percentages
- Changes week-over-week

**Benchmarks:**
- \>30% = Strong market position
- 15-30% = Moderate position
- <15% = Need to build awareness

### Competition

**What to look for:**
- New competitor ads or campaigns
- Promotional activity
- Messaging themes

**Actions:**
- Counter competitor promotions
- Differentiate from new messaging angles
- Monitor for sustained competitive pressure

### Social Sentiment

**What to look for:**
- Volume of discussions
- Sentiment (positive/negative)
- Trending topics and pain points

**Actions:**
- Address negative sentiment
- Amplify positive mentions
- Create content around trending topics

### Market Signals

**What to look for:**
- Shifts in training ideology interest
- Changes in problem/behavior searches
- Category-level movements

**Actions:**
- Align messaging with rising ideologies
- Address growing pain points
- Prepare for category shifts

## Data Storage

All data is stored in a SQLite database at `data/market_tracker.db`.

**Tables:**
- `weekly_snapshots` - Weekly tracking periods
- `trends_data` - Google Trends data
- `social_data` - Reddit and YouTube data
- `competitor_data` - Competitor activity
- `market_signals` - Market micro-signals
- `insights` - Generated insights

You can query this database directly for custom analysis or export data.

## Troubleshooting

### "Configuration file not found"

Copy `config.yaml.example` to `config.yaml` and configure it.

### "Google Trends rate limit"

Google Trends has rate limits. If you hit them:
- Add delays between requests (already implemented)
- Reduce the number of keywords
- Run at different times

### "Reddit API authentication failed"

Check your credentials in `.env`. Make sure:
- Client ID and secret are correct
- No extra spaces or quotes
- Reddit app is set to "script" type

### "YouTube quota exceeded"

YouTube API has daily quotas. To manage:
- Reduce `max_results_per_query` in config
- Disable YouTube temporarily
- Request quota increase from Google

### "No trends data collected"

This can happen if:
- Keywords have very low search volume
- Date range is too narrow
- Geographic region has no data

Try:
- Using more popular keywords
- Expanding the date range
- Checking the geo setting in config

## Advanced Usage

### Custom Date Ranges

```bash
# Analyze a specific historical week
python main.py --week-start 2024-01-01
```

### Programmatic Access

You can import and use the tracker programmatically:

```python
from main import MarketTracker
from datetime import datetime

tracker = MarketTracker()
snapshot, results = tracker.run_weekly_collection()
tracker.generate_report(snapshot, results, format='html')
```

### Database Queries

```python
from src.storage.database import Database
from src.config import Config

config = Config()
db = Database(config.database_path)

# Get recent snapshots
snapshots = db.get_recent_snapshots(4)

# Get keyword history
history = db.get_keyword_trends_history('no pull harness', num_weeks=8)
```

## Scheduling Weekly Runs

### Using Cron (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add line to run every Monday at 9 AM
0 9 * * 1 cd /path/to/marketing-tracker && /usr/bin/python3 main.py
```

### Using Task Scheduler (Windows)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Weekly, Monday
4. Action: Start a program
5. Program: `python`
6. Arguments: `main.py`
7. Start in: `C:\path\to\marketing-tracker`

## Privacy & Rate Limits

**Google Trends:**
- No API key required
- Rate limited - tracker includes delays
- Data is aggregated and anonymized

**Reddit:**
- Requires API credentials
- Free tier: 60 requests/minute
- Read-only access

**YouTube:**
- Requires API key
- Free tier: 10,000 quota units/day
- Tracker uses ~100-200 units per run

**Meta Ad Library:**
- Manual collection recommended
- Public data only
- No rate limits

## Support & Contributions

This tracker is designed specifically for Heather's Heroes but can be adapted for other brands.

**To customize:**
1. Update `config.yaml` with your brand and competitors
2. Modify keywords to match your market
3. Adjust analysis thresholds in config
4. Customize report templates in `src/reporting/templates/`

## License

This project is private and proprietary to Heather's Heroes.

---

**Questions?** Review the configuration files and error messages. Most issues are related to:
- Missing API credentials
- Incorrect keyword configuration
- Rate limiting from APIs

**Ready to start?** Run `python main.py` and get your first market snapshot!
