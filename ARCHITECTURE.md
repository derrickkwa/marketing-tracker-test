# Architecture - Market Tracker

## System Overview

The Market Tracker is a modular Python application designed for weekly market intelligence gathering and analysis.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                              │
│                   (Orchestrator)                             │
└────────────┬────────────────────────────────────────────────┘
             │
             ├──────────────────────────────────────┐
             │                                       │
             ▼                                       ▼
┌────────────────────────┐              ┌──────────────────────┐
│   Data Collectors      │              │    Analyzers         │
├────────────────────────┤              ├──────────────────────┤
│ - GoogleTrendsCollector│              │ - MarketPulseAnalyzer│
│ - RedditCollector      │              │ - CompetitionAnalyzer│
│ - YouTubeCollector     │◄─────────────┤ - SocialSentiment    │
│ - CompetitorAdCollector│              │ - MarketSignals      │
│ - MarketSignalsCollect.│              │                      │
└────────────┬───────────┘              └──────────┬───────────┘
             │                                      │
             │                                      │
             ▼                                      ▼
┌────────────────────────────────────────────────────────────┐
│                    Database (SQLite)                        │
│  - weekly_snapshots    - competitor_data                   │
│  - trends_data         - market_signals                    │
│  - social_data         - insights                          │
└────────────┬───────────────────────────────────────────────┘
             │
             ▼
┌────────────────────────┐
│   Report Generator     │
├────────────────────────┤
│ - Markdown template    │
│ - HTML template        │
│ - Jinja2 rendering     │
└────────────────────────┘
```

## Core Components

### 1. Configuration System (`src/config.py`)

**Purpose:** Centralized configuration management

**Responsibilities:**
- Load and validate YAML configuration
- Provide access to API credentials (from .env)
- Manage data source settings
- Define analysis parameters

**Key Methods:**
- `brand_name`, `competitors` - Brand/competitor info
- `is_enabled(source)` - Check if data source is enabled
- `category_keywords`, `problem_keywords` - Keyword management

### 2. Storage Layer (`src/storage/`)

#### Database (`database.py`)

**Purpose:** SQLite database abstraction

**Responsibilities:**
- Database initialization and schema creation
- CRUD operations for all data models
- Session management
- Historical data retrieval

**Key Methods:**
- `create_weekly_snapshot()` - Create new tracking period
- `get_recent_snapshots()` - Retrieve historical data
- `add_trends_data()`, `add_social_data()` - Store collected data

#### Models (`models.py`)

**Purpose:** SQLAlchemy ORM models

**Models:**
- `WeeklySnapshot` - Weekly tracking period
- `TrendsData` - Google Trends data
- `SocialData` - Social media mentions
- `CompetitorData` - Competitor activity
- `MarketSignal` - Market micro-signals
- `Insight` - Generated insights

### 3. Data Collectors (`src/collectors/`)

#### Base Collector (`base.py`)

**Purpose:** Abstract base class for all collectors

**Provides:**
- Common utilities (logging, percentage calculations)
- Standard interface (`collect()`, `is_configured()`)
- Trend direction determination

#### Google Trends Collector (`trends.py`)

**Purpose:** Collect search trend data

**Data Collected:**
- Interest over time for keywords
- Week-over-week changes
- Share of Search calculations

**External Dependency:** `pytrends`

#### Social Collectors (`social.py`)

**Reddit Collector:**
- Searches across configured subreddits
- Basic sentiment analysis
- Top post extraction

**YouTube Collector:**
- Video search for keywords
- View counts and engagement metrics
- Creator identification

**External Dependencies:** `praw`, `google-api-python-client`

#### Competitor & Signals (`ads.py`)

**Competitor Ad Collector:**
- Supports manual data input (JSON files)
- Processes competitor ad activity
- Tracks pricing and promotions

**Market Signals Collector:**
- Uses Google Trends for ideology/behavior trends
- Identifies category shifts
- Generates early warning signals

### 4. Analyzers (`src/analyzers/`)

#### Market Pulse Analyzer (`market_pulse.py`)

**Purpose:** Analyze overall market trends

**Analyzes:**
- Category demand direction (rising/falling/stable)
- Top rising/falling keywords
- Market expansion or contraction

**Outputs:**
- Market direction classification
- Rising/falling keyword lists
- Market-level insights

#### Competition Analyzer (`competition.py`)

**Purpose:** Analyze competitive landscape

**Analyzes:**
- Share of Search for brand vs. competitors
- Competitor ad activity
- Promotional activity
- Social mentions

**Outputs:**
- Share of Search percentages
- Competitive positioning insights
- Recommendations for competitive response

#### Social Sentiment Analyzer (`trends_analyzer.py`)

**Purpose:** Analyze social media sentiment

**Analyzes:**
- Platform-level activity (Reddit, YouTube)
- Sentiment distribution (positive/negative/neutral)
- Trending topics
- Top content

**Outputs:**
- Sentiment summary
- Trending topics list
- Social-level insights

#### Market Signals Analyzer (`trends_analyzer.py`)

**Purpose:** Detect market micro-shifts

**Analyzes:**
- Training ideology trends
- Behavior/problem keyword trends
- Product category shifts

**Outputs:**
- Significant signal changes
- Trend directions
- Early warning insights

### 5. Report Generator (`src/reporting/`)

**Purpose:** Generate formatted reports

**Features:**
- Jinja2 templating
- Markdown and HTML output
- Custom template filters
- Structured 6-section reports

**Templates:**
- `report.md.j2` - Markdown template
- `report.html.j2` - HTML template

### 6. Main Orchestrator (`main.py`)

**Purpose:** Coordinate the entire workflow

**Workflow:**
1. Initialize configuration and database
2. Create weekly snapshot
3. Run all collectors
4. Store collected data
5. Run all analyzers
6. Generate insights
7. Create report(s)

**Command-line Interface:**
- `--week-start` - Specify week
- `--format` - Choose report format
- `--config` - Use custom config

## Data Flow

### Collection Phase

```
User runs main.py
    ↓
MarketTracker initializes
    ↓
Create WeeklySnapshot in database
    ↓
For each enabled collector:
    ↓
    Collect data from external APIs
    ↓
    Transform to standard format
    ↓
    Store in database
```

### Analysis Phase

```
All data collected
    ↓
For each analyzer:
    ↓
    Retrieve relevant data from database
    ↓
    Perform analysis
    ↓
    Generate insights
    ↓
Store insights in database
```

### Reporting Phase

```
Analysis complete
    ↓
ReportGenerator retrieves snapshot + insights
    ↓
Render Jinja2 template
    ↓
Write formatted report to reports/
```

## Design Patterns

### 1. Abstract Factory Pattern

All collectors extend `BaseCollector`, providing:
- Consistent interface
- Common utilities
- Easy addition of new collectors

### 2. Repository Pattern

`Database` class provides data access abstraction:
- Hides SQLAlchemy details
- Provides domain-specific queries
- Centralizes database logic

### 3. Strategy Pattern

Analyzers implement different analysis strategies:
- Each analyzer focuses on one aspect
- Results are combined in report
- Easy to add new analysis types

### 4. Template Method Pattern

`BaseCollector.collect()` defines the collection template:
- Subclasses implement specific collection logic
- Common utilities inherited
- Consistent error handling

## Extension Points

### Adding a New Data Source

1. Create collector in `src/collectors/`
2. Extend `BaseCollector`
3. Implement `collect()` and `is_configured()`
4. Add data model to `src/storage/models.py`
5. Add database methods to `src/storage/database.py`
6. Initialize in `main.py`

### Adding a New Analyzer

1. Create analyzer in `src/analyzers/`
2. Implement `analyze(snapshot_id)` method
3. Return structured results with insights
4. Initialize in `main.py`
5. Update report templates to display results

### Customizing Reports

1. Edit templates in `src/reporting/templates/`
2. Add custom Jinja2 filters in `generator.py`
3. Modify report structure as needed

## Dependencies

### Core
- `python-dotenv` - Environment variables
- `pyyaml` - Configuration parsing
- `sqlalchemy` - Database ORM
- `jinja2` - Template rendering

### Data Collection
- `pytrends` - Google Trends
- `praw` - Reddit API
- `google-api-python-client` - YouTube API
- `requests` - HTTP requests

### Analysis
- `pandas` - Data manipulation
- `numpy` - Numerical operations

## Performance Considerations

### Rate Limiting

- Google Trends: 2-second delays between requests
- Reddit: Built-in PRAW rate limiting
- YouTube: Stays within free tier quotas

### Database

- SQLite is sufficient for weekly data
- Indexes on foreign keys and commonly queried fields
- No concurrent write requirements

### Memory

- Processes data in batches
- No large in-memory datasets
- Streaming where possible

## Security Considerations

### API Keys

- Stored in `.env` (not committed)
- Loaded via `python-dotenv`
- Never logged or exposed

### Data Privacy

- Only public data collected
- No personal information stored
- Aggregated data only in reports

### Database

- Local SQLite file
- No remote access
- Standard file permissions

## Testing Strategy

### Unit Tests

Test individual components:
- Collectors with mocked API responses
- Analyzers with fixture data
- Database operations

### Integration Tests

Test component interactions:
- Full collection pipeline
- Analysis with real database
- Report generation

### End-to-End Tests

Test complete workflow:
- Run full tracker with test config
- Verify report output
- Check database state

## Monitoring & Logging

### Logging

- Console output with timestamps
- Component-level logging (collector name)
- Status indicators (✓, ✗, ⚠)

### Error Handling

- Try-except blocks in collectors
- Graceful degradation (continue if one collector fails)
- Error messages include context

## Future Enhancements

### Potential Additions

1. **Real-time alerts** - Webhook/email for significant changes
2. **Dashboard** - Web interface for reports
3. **Machine learning** - Predictive trend analysis
4. **Export options** - CSV, JSON, API endpoints
5. **Multi-brand support** - Track multiple brands
6. **Historical charting** - Trend visualization
7. **Automated scheduling** - Built-in cron/scheduler
8. **Anomaly detection** - Statistical outlier detection

### Scalability Paths

1. **PostgreSQL** - For multi-user or high-volume use
2. **Celery** - For async data collection
3. **Redis** - For caching API responses
4. **Docker** - For easier deployment
