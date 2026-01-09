"""Generate synthetic data for Feeding India Analytics Demo."""
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker
from pathlib import Path
import logging

from src.config import (
    DAYS, N_USERS, N_SCHOOLS, AVG_ORDERS_PER_DAY, RANDOM_SEED,
    CITIES, USER_TYPES, ACQUISITION_CHANNELS, PLATFORMS,
    CHECKOUT_PROMPT_VARIANTS, DONATION_AMOUNTS, DONATION_TYPES,
    DISTRICTS, ATTENDANCE_SOURCES, AGE_GROUPS, INCOME_BRACKETS,
    DEVICE_TYPES, CUISINE_PREFERENCES, ORDER_FREQUENCIES,
    EXPORTS_DIR
)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set random seeds
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
fake = Faker()
Faker.seed(RANDOM_SEED)


def generate_users(n_users: int) -> pd.DataFrame:
    """Generate synthetic users with demographics."""
    logger.info(f"Generating {n_users} users...")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=DAYS)
    
    users = []
    for user_id in range(1, n_users + 1):
        signup_date = fake.date_between(start_date=start_date - timedelta(days=365), end_date=end_date)
        
        # Returning users are those who signed up at least 30 days before start
        user_type = "returning" if signup_date < start_date else "new"
        
        user = {
            "user_id": user_id,
            "city": random.choice(CITIES),
            "user_type": user_type,
            "signup_date": signup_date,
            "acquisition_channel": random.choice(ACQUISITION_CHANNELS),
            "age_group": random.choice(AGE_GROUPS),
            "income_bracket": random.choice(INCOME_BRACKETS),
            "device_type": random.choice(DEVICE_TYPES),
            "cuisine_preference": random.choice(CUISINE_PREFERENCES),
            "order_frequency": random.choice(ORDER_FREQUENCIES),
        }
        users.append(user)
    
    df = pd.DataFrame(users)
    logger.info(f"Generated {len(df)} users")
    return df


def generate_orders(users_df: pd.DataFrame, days: int, avg_orders_per_day: int) -> pd.DataFrame:
    """Generate synthetic orders."""
    logger.info(f"Generating orders for {days} days...")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Filter users who had signed up before the period
    active_users = users_df[users_df['signup_date'] <= end_date].copy()
    
    orders = []
    order_id = 1
    
    for date in date_range:
        # Users active by this date
        users_by_date = active_users[active_users['signup_date'] <= date.date()]
        
        # Daily order count with variation
        daily_orders = int(avg_orders_per_day * random.uniform(0.7, 1.3))
        
        # Weekend boost
        if date.weekday() in [5, 6]:  # Saturday, Sunday
            daily_orders = int(daily_orders * 1.2)
        
        for _ in range(daily_orders):
            if len(users_by_date) == 0:
                continue
                
            # Sample user with preference for high frequency orderers
            user_sample = users_by_date.sample(n=1, weights=users_by_date['order_frequency'].map({
                'low': 0.3, 'medium': 1.0, 'high': 2.0
            }))
            user = user_sample.iloc[0]
            
            # Order value influenced by income
            base_value = random.uniform(150, 800)
            if user['income_bracket'] == 'high':
                order_value = base_value * random.uniform(1.5, 2.5)
            elif user['income_bracket'] == 'mid':
                order_value = base_value * random.uniform(1.0, 1.5)
            else:
                order_value = base_value * random.uniform(0.5, 1.0)
            
            order = {
                "order_id": order_id,
                "date": date.date(),
                "user_id": user['user_id'],
                "platform": random.choice(PLATFORMS),
                "order_value": round(order_value, 2),
                "checkout_prompt_variant": random.choice(CHECKOUT_PROMPT_VARIANTS),
                "donation_prompt_shown": np.random.choice([0, 1], p=[0.1, 0.9])  # 90% shown
            }
            orders.append(order)
            order_id += 1
    
    df = pd.DataFrame(orders)
    logger.info(f"Generated {len(df)} orders")
    return df


def calculate_donation_probability(order_row, user_row, is_campaign_day: bool) -> float:
    """Calculate donation probability based on multiple factors."""
    base_prob = 0.05  # 5% baseline
    
    # Variant effect (biggest driver)
    variant_multipliers = {
        "default_ticked": 4.0,
        "impact_copy": 2.5,
        "badge_nudge": 1.5,
        "control": 1.0
    }
    prob = base_prob * variant_multipliers.get(order_row['checkout_prompt_variant'], 1.0)
    
    # User type effect
    if user_row['user_type'] == 'returning':
        prob *= 1.5
    
    # Age group effect (older users donate more)
    age_multipliers = {"18-25": 0.8, "26-35": 1.2, "36-45": 1.4, "46+": 1.6}
    prob *= age_multipliers.get(user_row['age_group'], 1.0)
    
    # Income effect
    income_multipliers = {"low": 0.7, "mid": 1.0, "high": 1.8}
    prob *= income_multipliers.get(user_row['income_bracket'], 1.0)
    
    # Order frequency effect (loyal customers donate more)
    freq_multipliers = {"low": 0.9, "medium": 1.0, "high": 1.3}
    prob *= freq_multipliers.get(user_row['order_frequency'], 1.0)
    
    # Platform effect
    platform_multipliers = {"zomato": 1.2, "blinkit": 0.9, "feeding_india_web": 2.0}
    prob *= platform_multipliers.get(order_row['platform'], 1.0)
    
    # Order value effect (higher orders more likely to donate)
    if order_row['order_value'] > 500:
        prob *= 1.3
    elif order_row['order_value'] > 300:
        prob *= 1.1
    
    # Campaign spike
    if is_campaign_day:
        prob *= 2.5
    
    # Prompt shown effect
    if order_row['donation_prompt_shown'] == 0:
        prob *= 0.1
    
    return min(prob, 0.95)  # Cap at 95%


def generate_donations(orders_df: pd.DataFrame, users_df: pd.DataFrame) -> pd.DataFrame:
    """Generate synthetic donations with realistic patterns."""
    logger.info("Generating donations...")
    
    # Select 3-5 random campaign days
    unique_dates = orders_df['date'].unique()
    n_campaign_days = random.randint(3, 5)
    campaign_days = set(random.sample(list(unique_dates), n_campaign_days))
    logger.info(f"Campaign days: {sorted(campaign_days)}")
    
    # Merge orders with users for context
    orders_with_users = orders_df.merge(users_df, on='user_id', how='left')
    
    donations = []
    donation_id = 1
    
    for _, order_row in orders_with_users.iterrows():
        is_campaign = order_row['date'] in campaign_days
        
        # Calculate donation probability
        prob = calculate_donation_probability(order_row, order_row, is_campaign)
        
        # Decide if this order donates
        if random.random() < prob:
            # Determine donation amount (higher income -> higher amounts)
            if order_row['income_bracket'] == 'high':
                amount = np.random.choice([10, 20], p=[0.4, 0.6])
            elif order_row['income_bracket'] == 'mid':
                amount = np.random.choice([5, 10], p=[0.6, 0.4])
            else:
                amount = np.random.choice([2, 5], p=[0.7, 0.3])
            
            # Donation type
            if is_campaign:
                donation_type = "campaign"
            elif random.random() < 0.05:  # 5% recurring
                donation_type = "recurring"
            else:
                donation_type = "checkout_micro"
            
            donation = {
                "donation_id": donation_id,
                "order_id": order_row['order_id'],
                "date": order_row['date'],
                "user_id": order_row['user_id'],
                "platform": order_row['platform'],
                "donation_amount": amount,
                "donation_type": donation_type,
                "is_recurring": 1 if donation_type == "recurring" else 0
            }
            donations.append(donation)
            donation_id += 1
    
    df = pd.DataFrame(donations)
    logger.info(f"Generated {len(df)} donations")
    return df


def generate_schools(n_schools: int) -> pd.DataFrame:
    """Generate synthetic schools."""
    logger.info(f"Generating {n_schools} schools...")
    
    schools = []
    for school_id in range(1, n_schools + 1):
        school = {
            "school_id": school_id,
            "school_name": f"School_{school_id:03d}",
            "district": random.choice(DISTRICTS),
            "enrolled": random.randint(100, 500)
        }
        schools.append(school)
    
    df = pd.DataFrame(schools)
    logger.info(f"Generated {len(df)} schools")
    return df


def generate_attendance(schools_df: pd.DataFrame, days: int) -> pd.DataFrame:
    """Generate synthetic daily attendance with realistic patterns."""
    logger.info(f"Generating attendance for {days} days...")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Select seasonal dip period (1-2 weeks)
    dip_duration = random.randint(7, 14)
    dip_start_idx = random.randint(10, len(date_range) - dip_duration - 10)
    dip_dates = set(date_range[dip_start_idx:dip_start_idx + dip_duration].date)
    
    attendance_records = []
    
    for date in date_range:
        for _, school in schools_df.iterrows():
            enrolled = school['enrolled']
            
            # Base absenteeism rate (5-15%)
            base_absent_rate = random.uniform(0.05, 0.15)
            
            # Monday effect
            if date.weekday() == 0:  # Monday
                base_absent_rate += 0.05
            
            # Seasonal dip effect
            if date.date() in dip_dates:
                base_absent_rate += 0.10
            
            # School-specific variation
            school_factor = random.uniform(0.9, 1.1)
            absent_rate = min(base_absent_rate * school_factor, 0.25)
            
            # Calculate present/absent
            absent = int(enrolled * absent_rate)
            present = enrolled - absent
            
            record = {
                "date": date.date(),
                "school_id": school['school_id'],
                "enrolled": enrolled,
                "present": present,
                "absent": absent,
                "attendance_source": np.random.choice(ATTENDANCE_SOURCES, p=[0.85, 0.15])
            }
            attendance_records.append(record)
    
    df = pd.DataFrame(attendance_records)
    logger.info(f"Generated {len(df)} attendance records")
    return df


def generate_meal_plan(attendance_df: pd.DataFrame) -> pd.DataFrame:
    """Generate synthetic meal planning data."""
    logger.info("Generating meal planning data...")
    
    # Select a few dates for ops mistakes
    unique_dates = attendance_df['date'].unique()
    n_mistake_days = random.randint(3, 7)
    mistake_days = set(random.sample(list(unique_dates), n_mistake_days))
    
    meal_records = []
    
    for _, att in attendance_df.iterrows():
        present = att['present']
        
        # Normal buffer: 2-4%
        if att['date'] in mistake_days:
            # Ops mistake: much higher buffer
            buffer_pct = random.uniform(0.10, 0.15)
        else:
            buffer_pct = random.choice([0.02, 0.03, 0.04])
        
        meals_prepared = int(present * (1 + buffer_pct))
        
        # Meals served is approximately present (small noise)
        meals_served = present + random.randint(-2, 2)
        meals_served = max(0, meals_served)
        
        # Calculate waste and shortfall
        waste_meals = max(0, meals_prepared - meals_served)
        shortfall_meals = max(0, meals_served - meals_prepared)
        
        record = {
            "date": att['date'],
            "school_id": att['school_id'],
            "meals_prepared": meals_prepared,
            "meals_served": meals_served,
            "waste_meals": waste_meals,
            "shortfall_meals": shortfall_meals
        }
        meal_records.append(record)
    
    df = pd.DataFrame(meal_records)
    logger.info(f"Generated {len(df)} meal planning records")
    return df


def save_to_csv(dataframes: dict):
    """Save all dataframes to CSV files."""
    logger.info("Saving data to CSV files...")
    
    for name, df in dataframes.items():
        filepath = EXPORTS_DIR / f"{name}.csv"
        df.to_csv(filepath, index=False)
        logger.info(f"Saved {name}.csv with {len(df)} rows")


def generate_all_data():
    """Main function to generate all synthetic data."""
    logger.info("=" * 60)
    logger.info("Starting Feeding India data generation")
    logger.info(f"Configuration: {DAYS} days, {N_USERS} users, {N_SCHOOLS} schools")
    logger.info("=" * 60)
    
    # Generate data in order (respecting dependencies)
    users_df = generate_users(N_USERS)
    orders_df = generate_orders(users_df, DAYS, AVG_ORDERS_PER_DAY)
    donations_df = generate_donations(orders_df, users_df)
    schools_df = generate_schools(N_SCHOOLS)
    attendance_df = generate_attendance(schools_df, DAYS)
    meal_plan_df = generate_meal_plan(attendance_df)
    
    # Save to CSV
    dataframes = {
        "users": users_df,
        "orders": orders_df,
        "donations": donations_df,
        "schools": schools_df,
        "attendance_daily": attendance_df,
        "meal_plan_daily": meal_plan_df
    }
    save_to_csv(dataframes)
    
    logger.info("=" * 60)
    logger.info("Data generation complete!")
    logger.info("=" * 60)
    
    return dataframes


if __name__ == "__main__":
    generate_all_data()

