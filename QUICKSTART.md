# Quick Start Guide - Heather's Heroes Market Tracker

Get up and running in 5 minutes!

## Step 1: Install Dependencies (2 min)

```bash
pip install -r requirements.txt
```

## Step 2: Configure (2 min)

```bash
# Copy configuration files
cp config.yaml.example config.yaml
cp .env.example .env
```

**Edit config.yaml** - At minimum, verify:
- Your brand name is correct
- Competitor list is accurate
- Keywords match your market

**Edit .env** - Add API keys (optional for first run):
```bash
# Reddit (optional)
REDDIT_CLIENT_ID=your_id
REDDIT_CLIENT_SECRET=your_secret

# YouTube (optional)
YOUTUBE_API_KEY=your_key
```

> **Note:** The tracker will work with just Google Trends (no API key needed) but you'll get more insights with social data.

## Step 3: Run First Collection (1 min)

```bash
python main.py
```

This will:
1. ✓ Collect Google Trends data for your keywords
2. ✓ Collect social data (if APIs configured)
3. ✓ Analyze and compare trends
4. ✓ Generate your first report

## Step 4: View Your Report

Check the `reports/` folder for your weekly report:
- `market_report_YYYY-MM-DD.md` - Markdown report

Open it in any text editor or Markdown viewer!

## Next Steps

### Weekly Usage

Run every Monday (or your preferred day):
```bash
python main.py
```

### Get Better Insights

1. **Add Reddit API** - Track community discussions
   - Go to https://www.reddit.com/prefs/apps
   - Create a "script" app
   - Add credentials to `.env`

2. **Add YouTube API** - Track video content
   - Go to https://console.cloud.google.com/
   - Enable YouTube Data API v3
   - Create API key
   - Add to `.env`

3. **Track Competitor Ads** (manual)
   - Visit https://www.facebook.com/ads/library/
   - Search for competitors
   - Create `data/ads/YYYY-MM-DD.json` with findings

### Customize

Edit `config.yaml` to:
- Add/remove competitors
- Adjust keywords
- Enable/disable data sources
- Change analysis thresholds

## Common First Run Issues

**"Configuration file not found"**
→ Run `cp config.yaml.example config.yaml`

**"No trends data collected"**
→ Normal for very low-volume keywords. Try adding more popular terms.

**Rate limit errors**
→ The tracker automatically handles this. Just wait and it will complete.

**No week-over-week changes**
→ Normal for first run! Run again next week to see comparisons.

## Understanding Your First Report

### First Week Report

Your first report will show:
- ✓ Current interest levels for all keywords
- ✓ Share of Search calculations
- ✓ Social mentions (if configured)
- ✗ No week-over-week comparisons (need 2+ weeks)

### Second Week Report

Starting from week 2, you'll see:
- ✓ Week-over-week percentage changes
- ✓ Trending keywords (rising/falling)
- ✓ Competitive shifts
- ✓ Actionable recommendations

## Weekly Workflow

```
Monday Morning:
1. Run: python main.py
2. Review: reports/market_report_*.md
3. Take action on recommendations
4. Update your marketing strategy

Optional:
5. Add competitor ad data to data/ads/
6. Re-run if you add manual data
```

## Get Help

- **Full documentation:** See README.md
- **Configuration help:** Check config.yaml.example comments
- **API setup:** See README.md "API Setup" section
- **Errors:** Most are configuration issues - check .env and config.yaml

## Pro Tips

1. **Run consistently** - Same day each week builds better trends
2. **Start simple** - Enable more data sources over time
3. **Track actions** - Note what you changed based on insights
4. **Review history** - Check data/market_tracker.db for historical data
5. **Customize keywords** - Add/remove based on what's relevant

---

**Ready?** Run `python main.py` and get your first market snapshot!

Need the full docs? Check out **README.md**.
