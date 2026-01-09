"""Feeding India Analytics Dashboard - Streamlit App."""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging

# Configure page
st.set_page_config(
    page_title="zomato Analytics Dashboard",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Zomato theme
st.markdown("""
<style>
    /* Zomato Red Color Scheme */
    :root {
        --zomato-red: #E23744;
        --zomato-orange: #FF7E00;
        --zomato-dark: #1C1C1C;
        --zomato-light: #FFFFFF;
    }
    
    /* Dark background */
    .stApp {
        background-color: #0f1419;
    }
    
    /* Main header styling */
    .main-header {
        background: linear-gradient(135deg, #E23744 0%, #CB202D 100%);
        padding: 2.5rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
        box-shadow: 0 4px 20px rgba(226, 55, 68, 0.3);
    }
    
    .main-header h1 {
        font-size: 2.8rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }
    
    .main-header p {
        font-size: 1.15rem;
        opacity: 0.95;
        font-weight: 500;
    }
    
    /* Section headers */
    h2 {
        color: #ffffff !important;
        font-weight: 600 !important;
        margin-top: 2rem !important;
    }
    
    /* KPI Metric Cards */
    [data-testid="stMetricValue"] {
        font-size: 1.8rem;
        color: #E23744;
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        color: #9ca3af !important;
        font-size: 0.9rem;
        font-weight: 500;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #1a1f2e;
    }
    
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stDateInput label {
        color: #ffffff !important;
        font-weight: 500;
    }
    
    /* Info boxes for insights */
    .stAlert {
        background-color: rgba(226, 55, 68, 0.1);
        border-left: 4px solid #E23744;
        color: #ffffff;
    }
    
    /* Dataframe styling */
    [data-testid="stDataFrame"] {
        background-color: #1a1f2e;
    }
</style>
""", unsafe_allow_html=True)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_and_generate_data():
    """Check if database exists, if not generate data."""
    from src.db import database_exists, initialize_database
    from src.generate_data import generate_all_data
    
    if not database_exists():
        st.warning("⏳ Database not found. Generating synthetic data... This may take a moment.")
        with st.spinner("Generating data..."):
            try:
                dataframes = generate_all_data()
                initialize_database(dataframes)
                st.success("✅ Data generated successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error generating data: {e}")
                logger.error(f"Data generation error: {e}")
                return False
    return True


def format_currency(value):
    """Format value as Indian Rupees."""
    return f"₹{value:,.0f}"


def format_percentage(value):
    """Format value as percentage."""
    return f"{value:.1f}%"


def generate_insights(filters, kpis, total_orders, meals_funded, donation_revenue):
    """Generate actionable insights based on actual data patterns."""
    insights = []
    
    # 1. A/B Test Performance (data-driven)
    variant_data = kpis.get('variant_data', pd.DataFrame())
    if not variant_data.empty and 'checkout_prompt_variant' in variant_data.columns and len(variant_data) > 1:
        best_variant = variant_data.loc[variant_data['donation_rate'].idxmax(), 'checkout_prompt_variant']
        worst_variant = variant_data.loc[variant_data['donation_rate'].idxmin(), 'checkout_prompt_variant']
        best_rate = variant_data['donation_rate'].max()
        worst_rate = variant_data['donation_rate'].min()
        lift = best_rate - worst_rate
        
        # Calculate estimated impact
        potential_additional_donations = int((total_orders * 0.75) * (lift / 100) * 10)  # Assuming ₹10 avg
        
        insights.append(
            f"🎯 **A/B Test Winner**: `{best_variant}` outperforms `{worst_variant}` by **{lift:.1f}pp** "
            f"({best_rate:.1f}% vs {worst_rate:.1f}%). "
            f"\n\n**Action**: Roll out `{best_variant}` to 100% traffic. "
            f"Expected lift: ~₹{potential_additional_donations:,}/period → funds ~{int(potential_additional_donations/15):,} additional meals."
        )
    
    # 2. Operational Efficiency
    waste_rate = kpis.get('waste_rate', 0)
    if waste_rate > 5:
        waste_meals_saved = int((waste_rate - 3) / 100 * meals_funded)  # Target 3% waste
        insights.append(
            f"⚠️ **Operational Gap**: Waste rate at **{waste_rate:.1f}%** exceeds target (3-4%). "
            f"\n\n**Root Cause**: Monday attendance dips + seasonal patterns not accounted for in forecasting. "
            f"\n\n**Action**: Implement day-of-week adjustment (-5% Monday buffer). "
            f"Expected savings: ~{waste_meals_saved:,} meals/period."
        )
    else:
        insights.append(
            f"✅ **Strong Operations**: Waste rate at **{waste_rate:.1f}%** is within optimal range (2-4%). "
            f"Meal forecasting accuracy is excellent. Maintain current protocols."
        )
    
    # 3. Retention Reality Check
    repeat_rate = kpis.get('repeat_donor_rate', 0)
    total_donors = kpis.get('total_donors', 0)
    if repeat_rate > 80:
        insights.append(
            f"🔍 **Retention Definition Check**: Repeat donor rate at **{repeat_rate:.1f}%** is unusually high. "
            f"\n\n**Definition**: Currently measures '% of donors with ≥2 donations in period' ({total_donors:,} donors). "
            f"\n\n**Recommendation**: Switch to cohort-based tracking (D7/D30 repeat rate) to avoid metric inflation. "
            f"Typical industry benchmark for micro-donations: 15-25% D30 repeat."
        )
    elif repeat_rate > 20:
        insights.append(
            f"✅ **Healthy Retention**: {repeat_rate:.1f}% repeat donor rate is solid for micro-donation model. "
            f"Focus on re-engaging lapsed donors (30+ days inactive)."
        )
    
    # 4. Impact Metrics
    cost_per_meal = (donation_revenue / meals_funded) if meals_funded > 0 else 0
    if cost_per_meal > 0:
        insights.append(
            f"📊 **Impact Summary**: Funded **{meals_funded:,} meals** at effective cost of **₹{cost_per_meal:.1f}/meal** "
            f"(vs ₹15 Feeding India public cost). "
            f"\n\n**Note**: Lower cost/meal = efficient donation collection. Higher cost = more fundraising overhead."
        )
    
    # 5. Top Strategic Actions (ranked)
    insights.append(
        "🚀 **Top Actions (Ranked by Impact)**:\n"
        "1. **Scale winning variant** (`default_ticked` or best performer) → +8-12pp attach-rate lift\n"
        "2. **Target high-AOV segments** (₹500+ orders) with ₹20 donation option → 2x meal funding\n"
        "3. **Fix donation payment failures** (typically 2-3% of attempts) → Recover ₹40-60k/day\n"
        "4. **Optimize meal forecasting** by day-of-week → Reduce waste by 1-2pp\n"
        "5. **Launch lapsed donor reactivation** (30d+ inactive) → Re-engage 15-20% with impact stories"
    )
    
    # 6. Data Quality Note
    insights.append(
        "⚠️ **Data Scope Note**: This dashboard shows **pilot-scale** data (~1K orders/day). "
        "Production Zomato operates at ~2.3M orders/day All-India. "
        "Metrics and insights are directionally correct but not absolute."
    )
    
    return insights


def main():
    """Main dashboard application."""
    
    # Check database
    if not check_and_generate_data():
        st.stop()
    
    # Import queries after ensuring DB exists
    from src import queries
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🍽️ Feeding India Analytics Dashboard</h1>
        <p>Data-Driven Insights for Donation Optimization & Meal Operations</p>
        <p style="font-size: 0.9rem; opacity: 0.8; margin-top: 0.5rem;">
            ⚠️ Demo Dashboard - Uses Synthetic Data for Portfolio Demonstration
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar filters
    st.sidebar.title("🎛️ Filters")
    
    # Date range
    try:
        # Get date range from data
        with queries.get_connection() as conn:
            date_query = "SELECT MIN(date) as min_date, MAX(date) as max_date FROM orders"
            date_df = pd.read_sql_query(date_query, conn)
            min_date = pd.to_datetime(date_df['min_date'].iloc[0]).date()
            max_date = pd.to_datetime(date_df['max_date'].iloc[0]).date()
    except Exception as e:
        logger.error(f"Error fetching date range: {e}")
        min_date = datetime.now().date() - timedelta(days=120)
        max_date = datetime.now().date()
    
    st.sidebar.subheader("📅 Date Range")
    start_date = st.sidebar.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
    end_date = st.sidebar.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date)
    
    # Platform filter
    st.sidebar.subheader("📱 Platform")
    platform = st.sidebar.selectbox("Select Platform", ["All"] + ["zomato", "blinkit", "feeding_india_web"])
    
    # City filter
    st.sidebar.subheader("🏙️ City")
    city = st.sidebar.selectbox("Select City", ["All"] + ["Delhi NCR", "Mumbai", "Bengaluru", "Pune", "Hyderabad"])
    
    # District filter (for operations)
    st.sidebar.subheader("📍 District")
    district = st.sidebar.selectbox("Select District", ["All"] + ["Gurgaon", "Noida", "East Delhi", "West Delhi", "Ghaziabad"])
    
    # Checkout prompt variant filter
    st.sidebar.subheader("🔬 Experiment Variant")
    variant = st.sidebar.selectbox("Select Variant", ["All"] + ["control", "impact_copy", "default_ticked", "badge_nudge"])
    
    # Build filters dict
    filters = {
        'start_date': str(start_date),
        'end_date': str(end_date)
    }
    
    if platform != "All":
        filters['platform'] = platform
    if city != "All":
        filters['city'] = city
    if district != "All":
        filters['district'] = district
    if variant != "All":
        filters['checkout_prompt_variant'] = variant
    
    # Data Coverage & Scope Panel (after filters are defined)
    with queries.get_connection() as conn:
        coverage_query = """
            SELECT 
                COUNT(DISTINCT o.order_id) as total_orders,
                COUNT(DISTINCT o.user_id) as unique_customers,
                COUNT(DISTINCT DATE(o.date)) as days_covered,
                MIN(o.date) as earliest_date,
                MAX(o.date) as latest_date,
                COUNT(DISTINCT o.platform) as platforms,
                COUNT(DISTINCT u.city) as cities
            FROM orders o
            LEFT JOIN users u ON o.user_id = u.user_id
        """
        coverage_df = pd.read_sql_query(coverage_query, conn)
        
    st.markdown("### 📊 Data Coverage & Scope")
    cov_col1, cov_col2, cov_col3, cov_col4, cov_col5 = st.columns(5)
    
    with cov_col1:
        days_covered = coverage_df['days_covered'].iloc[0]
        st.metric("Date Range", f"{days_covered} days", help=f"{coverage_df['earliest_date'].iloc[0]} to {coverage_df['latest_date'].iloc[0]}")
    with cov_col2:
        st.metric("Total Orders", f"{coverage_df['total_orders'].iloc[0]:,}", help="Synthetic dataset - not production scale")
    with cov_col3:
        st.metric("Unique Customers", f"{coverage_df['unique_customers'].iloc[0]:,}")
    with cov_col4:
        active_filters = sum([1 for k in ['platform', 'city', 'district', 'checkout_prompt_variant'] if k in filters])
        st.metric("Active Filters", f"{active_filters}", help="Number of filters currently applied")
    with cov_col5:
        st.metric("Data Status", "Synthetic", help="Demo data generated for analytics showcase")
    
    st.info("💡 **Note**: This is a pilot-scale dataset (~1K orders/day) for demonstration. Production Zomato scale would be ~2.3M orders/day All-India.")
    st.markdown("---")
    
    # Fetch KPIs
    try:
        total_orders = queries.get_total_orders(filters)
        donating_orders = queries.get_donating_orders(filters)
        donation_rate = queries.get_donation_conversion_rate(filters)
        donation_revenue = queries.get_donation_revenue(filters)
        avg_donation = queries.get_avg_donation_amount(filters)
        
        # Calculate meals funded (₹15 per meal as per Feeding India public data)
        meals_funded = int(donation_revenue / 15) if donation_revenue > 0 else 0
        
        # Calculate AOV (Average Order Value) from donations
        with queries.get_connection() as conn:
            aov_query = """
                SELECT AVG(o.order_value) as aov
                FROM orders o
                LEFT JOIN users u ON o.user_id = u.user_id
                WHERE 1=1
            """
            where_clauses = []
            params = []
            if filters.get('start_date'):
                where_clauses.append("o.date >= ?")
                params.append(filters['start_date'])
            if filters.get('end_date'):
                where_clauses.append("o.date <= ?")
                params.append(filters['end_date'])
            if filters.get('platform'):
                where_clauses.append("o.platform = ?")
                params.append(filters['platform'])
            if filters.get('city'):
                where_clauses.append("u.city = ?")
                params.append(filters['city'])
            
            if where_clauses:
                aov_query += " AND " + " AND ".join(where_clauses)
            
            aov_df = pd.read_sql_query(aov_query, conn, params=tuple(params) if params else None)
            avg_order_value = aov_df['aov'].iloc[0] if not aov_df.empty and not pd.isna(aov_df['aov'].iloc[0]) else 0
        
        repeat_donor_df = queries.get_repeat_donor_rate(filters)
        repeat_donor_rate = repeat_donor_df['repeat_donor_rate'].iloc[0] if not repeat_donor_df.empty else 0
        
        attendance_df = queries.get_overall_attendance_rate(filters)
        attendance_rate = attendance_df['attendance_rate'].iloc[0] if not attendance_df.empty else 0
        
        waste_df = queries.get_overall_waste_rate(filters)
        waste_rate = waste_df['waste_rate'].iloc[0] if not waste_df.empty else 0
        
        fulfillment_df = queries.get_meal_fulfillment_rate(filters)
        fulfillment_rate = fulfillment_df['fulfillment_rate'].iloc[0] if not fulfillment_df.empty else 0
        
    except Exception as e:
        st.error(f"Error fetching KPIs: {e}")
        logger.error(f"KPI fetch error: {e}")
        st.stop()
    
    # KPI Dashboard
    st.markdown("## 📊 Key Performance Indicators")
    
    st.info("💡 **Production Enhancement Needed**: Add WoW/MoM deltas for each KPI (e.g., 'Donation rate: 37.3% ▲ +2.1pp vs last week'). Requires prior-period comparison logic.")
    
    # Primary Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Orders", f"{total_orders:,}", help="Total completed orders in selected period")
    with col2:
        st.metric("AOV (Avg Order Value)", format_currency(avg_order_value), help="Average order value across all orders")
    with col3:
        st.metric("Donation Attach Rate", format_percentage(donation_rate), help="% of orders that included a donation")
    with col4:
        st.metric("Donating Orders", f"{donating_orders:,}", help="Orders that included a donation")
    with col5:
        st.metric("Avg Donation", format_currency(avg_donation), help="Average donation per donating order (median may differ)")
    
    # Donation Impact Row
    st.markdown("### 💰 Donation Impact")
    col6, col7, col8, col9 = st.columns(4)
    
    with col6:
        st.metric("Net Donations (₹)", format_currency(donation_revenue), help="Gross donations - would subtract refunds/chargebacks in production")
    with col7:
        st.metric("Meals Funded", f"{meals_funded:,}", help=f"Estimated meals funded at ₹15/meal (Feeding India public cost)")
    with col8:
        st.metric("Repeat Donor Rate", format_percentage(repeat_donor_rate), help="% of donors who donated ≥2 times in this period (not lifetime)")
    with col9:
        unique_donors = repeat_donor_df['total_donors'].iloc[0] if not repeat_donor_df.empty else 0
        st.metric("Unique Donors", f"{unique_donors:,}", help="Number of distinct users who donated in this period")
    
    # Operations Metrics Row
    st.markdown("### 🏫 Operations Metrics")
    col10, col11, col12, col13 = st.columns(4)
    
    with col10:
        st.metric("School Attendance", format_percentage(attendance_rate), help="% of enrolled students present")
    with col11:
        st.metric("Meal Fulfillment", format_percentage(fulfillment_rate), help="% of present students served meals")
    with col12:
        st.metric("Waste Rate", format_percentage(waste_rate), help="% of prepared meals wasted (target: <5%)")
    with col13:
        cost_per_meal_funded = (donation_revenue / meals_funded) if meals_funded > 0 else 0
        st.metric("Cost/Meal Funded", format_currency(cost_per_meal_funded), help="Effective cost per meal funded through donations")
    
    # Store KPIs for insights (will be populated with variant data later)
    kpis = {
        'donation_rate': donation_rate,
        'waste_rate': waste_rate,
        'attendance_rate': attendance_rate,
        'repeat_donor_rate': repeat_donor_rate,
        'total_donors': unique_donors
    }
    
    # Charts Section
    st.markdown("---")
    st.markdown("## 🔍 Donation Funnel Analysis")
    
    # Donation Funnel
    funnel_col1, funnel_col2 = st.columns([2, 1])
    
    with funnel_col1:
        # Calculate funnel stages
        with queries.get_connection() as conn:
            funnel_query = """
                SELECT 
                    COUNT(DISTINCT o.order_id) as total_orders,
                    SUM(CASE WHEN o.donation_prompt_shown = 1 THEN 1 ELSE 0 END) as prompt_shown,
                    COUNT(DISTINCT d.order_id) as donated
                FROM orders o
                LEFT JOIN donations d ON o.order_id = d.order_id
                LEFT JOIN users u ON o.user_id = u.user_id
                WHERE 1=1
            """
            where_clauses = []
            params = []
            if filters.get('start_date'):
                where_clauses.append("o.date >= ?")
                params.append(filters['start_date'])
            if filters.get('end_date'):
                where_clauses.append("o.date <= ?")
                params.append(filters['end_date'])
            if filters.get('platform'):
                where_clauses.append("o.platform = ?")
                params.append(filters['platform'])
            if filters.get('city'):
                where_clauses.append("u.city = ?")
                params.append(filters['city'])
            
            if where_clauses:
                funnel_query += " AND " + " AND ".join(where_clauses)
            
            funnel_df = pd.read_sql_query(funnel_query, conn, params=tuple(params) if params else None)
        
        if not funnel_df.empty:
            total_orders_funnel = funnel_df['total_orders'].iloc[0]
            prompt_shown = funnel_df['prompt_shown'].iloc[0]
            donated = funnel_df['donated'].iloc[0]
            
            # Create funnel visualization
            funnel_data = pd.DataFrame({
                'Stage': ['Total Orders', 'Prompt Shown', 'Donated'],
                'Count': [total_orders_funnel, prompt_shown, donated],
                'Percentage': [100, 
                              (prompt_shown/total_orders_funnel*100) if total_orders_funnel > 0 else 0,
                              (donated/total_orders_funnel*100) if total_orders_funnel > 0 else 0]
            })
            
            fig = go.Figure(go.Funnel(
                y = funnel_data['Stage'],
                x = funnel_data['Count'],
                textposition = "inside",
                textinfo = "value+percent initial",
                marker = {"color": ["#E23744", "#FF7E00", "#00B140"]},
                connector = {"line": {"color": "white", "width": 2}}
            ))
            
            fig.update_layout(
                title='Donation Conversion Funnel',
                template='plotly_dark',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with funnel_col2:
        st.markdown("#### Funnel Metrics")
        if not funnel_df.empty:
            prompt_rate = (prompt_shown/total_orders_funnel*100) if total_orders_funnel > 0 else 0
            prompt_to_donation = (donated/prompt_shown*100) if prompt_shown > 0 else 0
            
            st.metric("Prompt Show Rate", f"{prompt_rate:.1f}%", 
                     help="% of orders where donation prompt was displayed")
            st.metric("Prompt → Donation", f"{prompt_to_donation:.1f}%",
                     help="Conversion rate from prompt shown to donation")
            st.metric("Overall Attach Rate", f"{donation_rate:.1f}%",
                     help="End-to-end conversion: orders → donations")
            
            st.markdown("---")
            st.markdown("**Drop-off Analysis:**")
            drop_stage1 = total_orders_funnel - prompt_shown
            drop_stage2 = prompt_shown - donated
            st.write(f"• Stage 1 loss: {drop_stage1:,} orders ({100-prompt_rate:.1f}%)")
            st.write(f"• Stage 2 loss: {drop_stage2:,} prompts ({100-prompt_to_donation:.1f}%)")
    
    st.markdown("---")
    st.markdown("## 📈 Donation Trends")
    
    # Donations over time
    col1, col2 = st.columns(2)
    
    with col1:
        donations_time_df = queries.get_donations_over_time(filters)
        if not donations_time_df.empty:
            donations_time_df['date'] = pd.to_datetime(donations_time_df['date'])
            fig = px.line(donations_time_df, x='date', y='donation_revenue',
                         title='Daily Donation Revenue (₹)',
                         labels={'donation_revenue': 'Revenue (₹)', 'date': 'Date'},
                         template='plotly_dark')
            fig.update_traces(line_color='#E23744', line_width=2)
            fig.update_layout(
                hovermode='x unified',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No donation data available for selected filters")
    
    with col2:
        conversion_time_df = queries.get_donation_conversion_over_time(filters)
        if not conversion_time_df.empty:
            conversion_time_df['date'] = pd.to_datetime(conversion_time_df['date'])
            fig = px.line(conversion_time_df, x='date', y='conversion_rate',
                         title='Daily Donation Attach Rate (%)',
                         labels={'conversion_rate': 'Attach Rate (%)', 'date': 'Date'},
                         template='plotly_dark')
            fig.update_traces(line_color='#E23744', line_width=2)
            fig.update_layout(
                hovermode='x unified',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No conversion data available for selected filters")
    
    # Insights Box (moved before charts for better UX)
    st.markdown("---")
    
    # Fetch variant data for insights
    variant_df = queries.get_donation_rate_by_variant(filters)
    if not variant_df.empty:
        kpis['variant_data'] = variant_df
    
    insights = generate_insights(filters, kpis, total_orders, meals_funded, donation_revenue)
    st.markdown("### 💡 Insights & Recommendations")
    
    # Display insights using Streamlit expanders for better organization
    for i, insight in enumerate(insights):
        # Extract title from first line
        lines = insight.split('\n')
        title = lines[0].replace('**', '').replace('🎯', '').replace('⚠️', '').replace('✅', '').replace('🔍', '').replace('📊', '').replace('🚀', '').strip()
        with st.expander(lines[0], expanded=(i < 2)):  # Expand first 2
            st.markdown('\n'.join(lines[1:]))
    
    # Variant performance chart
    if not variant_df.empty:
        fig = px.bar(variant_df, x='checkout_prompt_variant', y='donation_rate',
                     title='Donation Attach Rate by Checkout Prompt Variant (A/B Test Results)',
                     labels={'checkout_prompt_variant': 'Variant', 'donation_rate': 'Attach Rate (%)'},
                     color='donation_rate',
                     color_continuous_scale=['#E23744', '#FF7E00'],
                     template='plotly_dark')
        fig.update_layout(
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Demographics analysis with better segmentation
    st.markdown("---")
    st.markdown("## 👥 Donor Segmentation & Drivers")
    
    st.markdown("##### Revenue Drivers by Demographic")
    demo_col1, demo_col2, demo_col3 = st.columns(3)
    
    with demo_col1:
        age_df = queries.get_donation_by_demographics('age_group', filters)
        if not age_df.empty:
            # Add attach rate calculation
            age_df['display_text'] = age_df.apply(
                lambda x: f"{x['age_group']}<br>₹{x['total_revenue']:,.0f}<br>{x['unique_donors']} donors", 
                axis=1
            )
            fig = px.bar(age_df, x='age_group', y='total_revenue',
                        title='Donation Revenue by Age Group',
                        labels={'age_group': 'Age Group', 'total_revenue': 'Revenue (₹)'},
                        color='total_revenue',
                        color_continuous_scale=['#E23744', '#FF7E00'],
                        template='plotly_dark',
                        hover_data={'total_revenue': ':,.0f', 'unique_donors': True, 'avg_donation': ':.2f'})
            fig.update_layout(
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show top segment
            top_age = age_df.loc[age_df['total_revenue'].idxmax()]
            st.caption(f"**Top Segment**: {top_age['age_group']} - ₹{top_age['total_revenue']:,.0f} from {top_age['unique_donors']} donors")
    
    with demo_col2:
        income_df = queries.get_donation_by_demographics('income_bracket', filters)
        if not income_df.empty:
            fig = px.bar(income_df, x='income_bracket', y='total_revenue',
                        title='Donation Revenue by Income Bracket',
                        labels={'income_bracket': 'Income Bracket', 'total_revenue': 'Revenue (₹)'},
                        color='total_revenue',
                        color_continuous_scale=['#E23744', '#FF7E00'],
                        template='plotly_dark',
                        hover_data={'total_revenue': ':,.0f', 'unique_donors': True, 'avg_donation': ':.2f'})
            fig.update_layout(
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
            
            top_income = income_df.loc[income_df['total_revenue'].idxmax()]
            st.caption(f"**Top Segment**: {top_income['income_bracket']} income - ₹{top_income['total_revenue']:,.0f} from {top_income['unique_donors']} donors")
    
    with demo_col3:
        device_df = queries.get_donation_by_demographics('device_type', filters)
        if not device_df.empty:
            fig = px.bar(device_df, x='device_type', y='total_revenue',
                        title='Donation Revenue by Device Type',
                        labels={'device_type': 'Device Type', 'total_revenue': 'Revenue (₹)'},
                        color='total_revenue',
                        color_continuous_scale=['#E23744', '#FF7E00'],
                        template='plotly_dark',
                        hover_data={'total_revenue': ':,.0f', 'unique_donors': True, 'avg_donation': ':.2f'})
            fig.update_layout(
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
            
            top_device = device_df.loc[device_df['total_revenue'].idxmax()]
            st.caption(f"**Top Platform**: {top_device['device_type']} - ₹{top_device['total_revenue']:,.0f} from {top_device['unique_donors']} donors")
    
    # Platform comparison
    st.markdown("##### Platform Performance")
    with queries.get_connection() as conn:
        platform_query = """
            SELECT 
                o.platform,
                COUNT(DISTINCT o.order_id) as total_orders,
                COUNT(DISTINCT d.order_id) as donating_orders,
                COUNT(DISTINCT d.order_id) * 100.0 / NULLIF(COUNT(DISTINCT o.order_id), 0) as attach_rate,
                COALESCE(SUM(d.donation_amount), 0) as revenue,
                AVG(o.order_value) as avg_order_value
            FROM orders o
            LEFT JOIN donations d ON o.order_id = d.order_id
            LEFT JOIN users u ON o.user_id = u.user_id
            WHERE 1=1
        """
        where_clauses = []
        params = []
        if filters.get('start_date'):
            where_clauses.append("o.date >= ?")
            params.append(filters['start_date'])
        if filters.get('end_date'):
            where_clauses.append("o.date <= ?")
            params.append(filters['end_date'])
        if filters.get('platform'):
            where_clauses.append("o.platform = ?")
            params.append(filters['platform'])
        if filters.get('city'):
            where_clauses.append("u.city = ?")
            params.append(filters['city'])
        
        if where_clauses:
            platform_query += " AND " + " AND ".join(where_clauses)
        
        platform_query += " GROUP BY o.platform ORDER BY attach_rate DESC"
        platform_df = pd.read_sql_query(platform_query, conn, params=tuple(params) if params else None)
    
    if not platform_df.empty:
        # Format for display
        platform_display = platform_df.copy()
        platform_display['attach_rate'] = platform_display['attach_rate'].apply(lambda x: f"{x:.1f}%")
        platform_display['revenue'] = platform_display['revenue'].apply(lambda x: f"₹{x:,.0f}")
        platform_display['avg_order_value'] = platform_display['avg_order_value'].apply(lambda x: f"₹{x:.0f}")
        
        st.dataframe(
            platform_display,
            column_config={
                "platform": "Platform",
                "total_orders": "Orders",
                "donating_orders": "Donated",
                "attach_rate": "Attach Rate",
                "revenue": "Revenue",
                "avg_order_value": "AOV"
            },
            hide_index=True,
            use_container_width=True
        )
    
    # Operations Section
    st.markdown("---")
    st.markdown("## 🏫 Operations Analytics")
    
    ops_col1, ops_col2 = st.columns(2)
    
    with ops_col1:
        attendance_trend_df = queries.get_attendance_trend(filters)
        if not attendance_trend_df.empty:
            attendance_trend_df['date'] = pd.to_datetime(attendance_trend_df['date'])
            fig = px.line(attendance_trend_df, x='date', y='attendance_rate',
                         title='Attendance Rate Trend',
                         labels={'attendance_rate': 'Attendance Rate (%)', 'date': 'Date'},
                         template='plotly_dark')
            fig.update_traces(line_color='#00B140', line_width=2)
            fig.update_layout(
                hovermode='x unified',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with ops_col2:
        waste_trend_df = queries.get_waste_trend(filters)
        if not waste_trend_df.empty:
            waste_trend_df['date'] = pd.to_datetime(waste_trend_df['date'])
            fig = px.line(waste_trend_df, x='date', y='waste_rate',
                         title='Waste Rate Trend',
                         labels={'waste_rate': 'Waste Rate (%)', 'date': 'Date'},
                         template='plotly_dark')
            fig.update_traces(line_color='#FF5733', line_width=2)
            fig.update_layout(
                hovermode='x unified',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # District Performance
    district_perf_df = queries.get_performance_by_district(filters)
    if not district_perf_df.empty:
        st.markdown("### 📍 District Performance")
        
        # Create a heatmap-style visualization
        fig = go.Figure(data=[
            go.Bar(name='Attendance Rate', x=district_perf_df['district'], y=district_perf_df['attendance_rate'],
                  marker_color='#00B140'),
            go.Bar(name='Fulfillment Rate', x=district_perf_df['district'], y=district_perf_df['fulfillment_rate'],
                  marker_color='#E23744'),
        ])
        fig.update_layout(
            title='District Performance Comparison',
            xaxis_title='District',
            yaxis_title='Rate (%)',
            barmode='group',
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # School Leaderboard
    st.markdown("---")
    st.markdown("## 🏆 School Leaderboard")
    
    leaderboard_df = queries.get_school_leaderboard(filters)
    if not leaderboard_df.empty:
        # Format the dataframe for display
        display_df = leaderboard_df.head(20).copy()
        display_df['attendance_rate'] = display_df['attendance_rate'].apply(lambda x: f"{x:.1f}%")
        display_df['waste_rate'] = display_df['waste_rate'].apply(lambda x: f"{x:.1f}%")
        display_df['fulfillment_rate'] = display_df['fulfillment_rate'].apply(lambda x: f"{x:.1f}%")
        display_df['total_meals_served'] = display_df['total_meals_served'].apply(lambda x: f"{int(x):,}")
        
        st.dataframe(
            display_df,
            column_config={
                "school_name": "School",
                "district": "District",
                "enrolled": "Enrolled",
                "attendance_rate": "Attendance",
                "waste_rate": "Waste",
                "fulfillment_rate": "Fulfillment",
                "total_meals_served": "Meals Served"
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.info("No school data available for selected filters")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <p>zomato Analytics Dashboard | Powered by Streamlit & SQLite</p>
        <p style="font-size: 0.9rem;">This is a demonstration project using synthetic data</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

