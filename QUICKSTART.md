# 🚀 Quick Start Guide

## Installation & Setup (3 Minutes)

### 1. Install Dependencies

```bash
cd "FeedingIndia- Demo Project"
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Launch Dashboard

```bash
streamlit run app.py
```

The dashboard will:
- Auto-generate synthetic data on first run (~30 seconds)
- Open automatically in your browser at http://localhost:8501
- Display the complete analytics dashboard

That's it! 🎉

## What You'll See

✅ **8+ KPI Tiles**: Orders, donations, rates, waste, attendance  
✅ **Interactive Filters**: Date range, platform, city, district, variants  
✅ **10+ Charts**: Time series, bar charts, leaderboards, heatmaps  
✅ **Smart Insights**: Automatic recommendations based on data  
✅ **Zomato Theme**: Professional red/orange color scheme  

## Advanced Usage

### Regenerate Data

```bash
python -m src.generate_data
```

### Run Tests

```bash
pytest tests/ -v
```

### Custom Configuration

Create a `.env` file:

```env
DAYS=180
N_USERS=10000
N_SCHOOLS=100
AVG_ORDERS_PER_DAY=2000
```

Then regenerate data.

## Troubleshooting

**Issue**: ModuleNotFoundError  
**Fix**: Ensure venv is activated and dependencies installed

**Issue**: Database not found  
**Fix**: Run `python -m src.generate_data` or let app auto-generate

**Issue**: Port already in use  
**Fix**: `streamlit run app.py --server.port 8502`

## Key Features to Explore

1. **A/B Testing**: Filter by checkout_prompt_variant to compare conversion rates
2. **Demographics**: View donation patterns by age, income, device
3. **Operations**: Monitor school attendance and meal waste trends
4. **Leaderboard**: Identify top and bottom performing schools
5. **Time Series**: Track daily trends in donations and operations

Enjoy exploring the dashboard! 🍽️

