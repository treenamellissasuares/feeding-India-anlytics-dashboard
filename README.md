# 🍽️ Feeding India Analytics Dashboard

> **A comprehensive analytics demo project showcasing data-driven insights for donation optimization and meal planning operations**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📖 Project Overview

This project demonstrates end-to-end analytics capabilities for **Feeding India**, a Zomato-backed initiative focused on fighting hunger. The dashboard provides actionable insights into:

- **Donation Analytics**: Track donation conversion rates, revenue, and experiment with different checkout prompts
- **Demographic Insights**: Understand donor behavior across age groups, income brackets, devices, and preferences
- **Operations Management**: Monitor school attendance, meal planning efficiency, and waste reduction
- **A/B Testing**: Analyze effectiveness of different donation prompt variants

### 🎯 Business Context

Feeding India partners with Zomato and Blinkit to enable micro-donations at checkout, while also managing meal distribution programs across schools. This dashboard helps answer critical questions:

- Which checkout prompt variant drives the highest donations?
- What demographic segments are most likely to donate?
- How can we reduce meal waste while maintaining adequate supply?
- Which schools need attention to improve attendance and meal fulfillment?

---

## 🗂️ Data Model

The project uses 6 interconnected tables to model the entire ecosystem:

```
┌─────────────────┐
│     USERS       │
├─────────────────┤
│ user_id (PK)    │
│ city            │
│ user_type       │
│ signup_date     │
│ demographics... │
└────────┬────────┘
         │
         │ 1:N
         ▼
┌─────────────────┐     1:N     ┌──────────────────┐
│     ORDERS      │─────────────▶│   DONATIONS      │
├─────────────────┤              ├──────────────────┤
│ order_id (PK)   │              │ donation_id (PK) │
│ date            │              │ order_id (FK)    │
│ user_id (FK)    │              │ user_id (FK)     │
│ platform        │              │ donation_amount  │
│ order_value     │              │ donation_type    │
│ prompt_variant  │              │ is_recurring     │
└─────────────────┘              └──────────────────┘


┌─────────────────┐     1:N     ┌────────────────────┐
│    SCHOOLS      │─────────────▶│ ATTENDANCE_DAILY   │
├─────────────────┤              ├────────────────────┤
│ school_id (PK)  │              │ date (PK)          │
│ school_name     │              │ school_id (PK,FK)  │
│ district        │              │ enrolled           │
│ enrolled        │              │ present            │
└────────┬────────┘              │ absent             │
         │                       └────────────────────┘
         │ 1:N
         ▼
┌─────────────────────┐
│ MEAL_PLAN_DAILY     │
├─────────────────────┤
│ date (PK)           │
│ school_id (PK,FK)   │
│ meals_prepared      │
│ meals_served        │
│ waste_meals         │
│ shortfall_meals     │
└─────────────────────┘
```

### Table Details

#### Users
- **Demographics**: age_group (18-25, 26-35, 36-45, 46+), income_bracket (low, mid, high), device_type (android, ios, web), cuisine_preference, order_frequency
- **Purpose**: Enable segmentation and demographic analysis of donor behavior

#### Orders & Donations
- **Relationship**: One order can have zero or one donation
- **Experiment Tracking**: Each order is assigned a `checkout_prompt_variant` for A/B testing
- **Purpose**: Track donation conversion funnel and revenue

#### Schools, Attendance & Meal Planning
- **Purpose**: Monitor operational efficiency, attendance patterns, and meal waste optimization
- **Key Metrics**: Attendance rate, waste rate, meal fulfillment rate

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip package manager
- 150MB free disk space

### Installation

1. **Clone or download this project**

```bash
cd "FeedingIndia- Demo Project"
```

2. **Create virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Generate synthetic data**

```bash
python -m src.generate_data
```

This will create:
- SQLite database at `data/feeding_india.db`
- CSV exports in `data/exports/`
- Approximately 120 days of data with 5000 users and 50 schools

5. **Launch the dashboard**

```bash
streamlit run app.py
```

The dashboard will open automatically in your browser at `http://localhost:8501`

### One-Command Setup (Alternative)

If you just want to launch the dashboard, it will auto-generate data on first run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## 📊 Key Performance Indicators (KPIs)

### Donation Metrics

| KPI | Formula | Business Meaning |
|-----|---------|------------------|
| **Donation Conversion Rate** | (Donating Orders / Total Orders) × 100 | What % of customers donate at checkout? |
| **Total Donation Revenue** | SUM(donation_amount) | How much money is being raised? |
| **Average Donation** | AVG(donation_amount) | What's the typical donation size? |
| **Repeat Donor Rate** | (Donors with 2+ donations / Total Donors) × 100 | How many donors come back? |

### Operations Metrics

| KPI | Formula | Business Meaning |
|-----|---------|------------------|
| **Attendance Rate** | (Present Students / Enrolled) × 100 | Are students showing up to school? |
| **Waste Rate** | (Wasted Meals / Prepared Meals) × 100 | How much food are we wasting? |
| **Meal Fulfillment Rate** | (Served Meals / Present Students) × 100 | Are we meeting student meal needs? |

### How to Interpret

- **Good Donation Rate**: >12% is considered strong (varies by variant)
- **Target Attendance**: >90% indicates healthy school engagement
- **Acceptable Waste**: <5% is optimal (2-4% buffer is normal)
- **Fulfillment Goal**: 98-100% means every student gets fed

---

## 🎨 Dashboard Features

### Interactive Filters
- **Date Range**: Analyze any time period
- **Platform**: Compare Zomato, Blinkit, and Feeding India web
- **City & District**: Geographic segmentation
- **Experiment Variant**: A/B test analysis
- **Demographics**: Age, income, device filters

### Visualizations

1. **Donation Revenue Over Time**: Track daily donation trends
2. **Conversion Rate Trend**: Monitor donation rate changes
3. **Variant Performance**: Compare A/B test effectiveness
4. **Demographic Breakdown**: Understand who donates (age, income, device)
5. **Attendance Trends**: Monitor school participation
6. **Waste Analysis**: Identify waste spikes and patterns
7. **School Leaderboard**: Rank schools by performance
8. **District Heatmap**: Geographic performance comparison

### Smart Insights

The dashboard automatically generates actionable recommendations:
- Low donation rate? Get variant suggestions
- High waste detected? Receive buffer optimization tips
- Strong performance? Learn what to scale

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```env
# Data generation settings
DAYS=120                    # Number of days of data
N_USERS=5000               # Number of users
N_SCHOOLS=50               # Number of schools
AVG_ORDERS_PER_DAY=1000    # Daily order volume

# Database
DB_PATH=data/feeding_india.db

# Reproducibility
RANDOM_SEED=42
```

### Regenerate Data

To regenerate data with different parameters:

```bash
# Edit .env file with new values
python -m src.generate_data
```

---

## 🧪 Testing

Run basic data validation tests:

```bash
pytest tests/
```

Tests verify:
- Data generation produces expected row counts
- Referential integrity (no orphan records)
- Date ranges are correct
- Value ranges are within bounds

---

## 📦 Project Structure

```
FeedingIndia- Demo Project/
├── app.py                      # Streamlit dashboard (main entry point)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .env.example               # Environment variable template
├── .gitignore                 # Git ignore rules
│
├── data/
│   ├── feeding_india.db       # SQLite database (generated)
│   └── exports/               # CSV exports (generated)
│       ├── users.csv
│       ├── orders.csv
│       ├── donations.csv
│       ├── schools.csv
│       ├── attendance_daily.csv
│       └── meal_plan_daily.csv
│
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── generate_data.py       # Synthetic data generator
│   ├── db.py                  # Database setup and management
│   ├── kpis.sql              # SQL query definitions
│   └── queries.py             # Python query wrappers
│
└── tests/
    ├── __init__.py
    └── test_data_generation.py  # Data validation tests
```

---

## 🚀 Deployment to Streamlit Cloud

### Step-by-Step Deployment

1. **Push to GitHub**

```bash
git init
git add .
git commit -m "Initial commit: Feeding India Analytics"
git remote add origin https://github.com/yourusername/feeding-india-demo.git
git push -u origin main
```

2. **Deploy to Streamlit Cloud**

- Go to [share.streamlit.io](https://share.streamlit.io)
- Click "New app"
- Select your GitHub repository
- Set main file path: `app.py`
- Click "Deploy"

3. **Configure Secrets** (if using custom config)

In Streamlit Cloud dashboard → App settings → Secrets:

```toml
DAYS = 120
N_USERS = 5000
N_SCHOOLS = 50
```

### Performance Considerations

- First load generates data (~30 seconds for default config)
- Subsequent loads use cached database
- For production, pre-generate data in CI/CD pipeline

---

## 🎯 Use Cases & Insights

### For Business Analysts

**Question**: Which checkout prompt drives the most donations?
- **Analysis**: Filter by variant → Compare donation rates
- **Action**: Scale winning variant across platforms

**Question**: What demographics donate most?
- **Analysis**: View demographic breakdown charts
- **Action**: Target high-value segments in marketing

### For Operations Teams

**Question**: Which schools need attention?
- **Analysis**: School leaderboard → Sort by attendance/waste
- **Action**: Deploy resources to underperforming schools

**Question**: How can we reduce waste?
- **Analysis**: Waste trend + district comparison
- **Action**: Adjust meal preparation buffers dynamically

### For Product Managers

**Question**: Should we invest in mobile app improvements?
- **Analysis**: Device-wise donation breakdown
- **Action**: Prioritize iOS/Android if showing high conversion

---

## 📊 Sample Insights from Data

Based on synthetic data patterns:

1. **"default_ticked" variant outperforms others by 3-4x** → Pre-selecting donation checkbox drives highest conversion
2. **High-income users donate 2x more on average** → Target premium segments
3. **iOS users show 20% higher donation rate** → Optimize iOS UX
4. **Monday attendance dips by 5%** → Consider engagement programs for Mondays
5. **Waste spikes correlate with ops mistakes** → Implement automated buffer calculations

---

## 🔬 Technical Details

### Data Generation Logic

**Realistic Patterns**:
- Donation probability varies by variant, demographics, order value
- Campaign days create 2.5x donation spikes
- Attendance has Monday dips and seasonal patterns
- Meal waste includes normal 2-4% buffer + occasional ops mistakes

**Referential Integrity**:
- All foreign keys validated
- No orphan records
- Date ranges consistent across tables

### Database Optimization

**Indexes**:
- `orders(date, platform, user_id, checkout_prompt_variant)`
- `donations(date, platform, user_id, order_id)`
- `attendance_daily(date, school_id)`
- `meal_plan_daily(date, school_id)`

**Query Performance**:
- All KPI queries run in <100ms on default dataset
- Dashboard loads in <2 seconds after data generation

---

## ⚠️ Important Notes

### Synthetic Data Disclaimer

**This project uses 100% synthetic data generated by Faker and random distributions.**

- No real user information
- No actual transaction data
- Not affiliated with Feeding India or Zomato
- For demonstration and portfolio purposes only

### Limitations

- Data patterns are simulated, not based on real-world behavior
- Statistical relationships are hypothetical
- Not suitable for actual business decisions

---

## 🛠️ Troubleshooting

### Database Not Found

**Solution**: Run `python -m src.generate_data` or let the app auto-generate on first launch

### Import Errors

**Solution**: Ensure virtual environment is activated and dependencies installed:
```bash
pip install -r requirements.txt
```

### Slow Performance

**Solution**: Reduce data volume in `.env`:
```env
DAYS=30
N_USERS=1000
AVG_ORDERS_PER_DAY=500
```

### Port Already in Use

**Solution**: Specify different port:
```bash
streamlit run app.py --server.port 8502
```

---

## 🤝 Contributing

This is a demo project, but suggestions are welcome! Feel free to:

- Report issues
- Suggest features
- Improve documentation
- Add new KPIs or visualizations

---

## 📝 License

MIT License - feel free to use this project as a portfolio piece or learning resource.

---

## 👨‍💻 Author

Created as a demonstration of analytics engineering and product analysis capabilities for a Business Analyst role.

**Skills Demonstrated**:
- Python data engineering (pandas, numpy, faker)
- SQL query design and optimization
- Data modeling and database design
- Interactive dashboard development (Streamlit)
- Data visualization (Plotly)
- Business intelligence and KPI definition
- A/B test analysis
- Operations analytics

---

## 🙏 Acknowledgments

- **Feeding India**: Inspiration for the project theme
- **Zomato**: Platform context for donation mechanics
- **Streamlit**: Excellent dashboard framework
- **Plotly**: Beautiful visualizations

---

**⭐ If you found this project helpful, please star it on GitHub!**

For questions or feedback, open an issue or reach out via LinkedIn.

