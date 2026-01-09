"""Python wrapper functions for SQL KPI queries."""
import pandas as pd
import sqlite3
import logging
from typing import Optional, List
from datetime import date

from src.db import get_connection

logger = logging.getLogger(__name__)


def execute_query(query: str, params: tuple = None) -> pd.DataFrame:
    """Execute a SQL query and return results as DataFrame."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params or ())
        return df
    except Exception as e:
        logger.error(f"Query execution error: {e}")
        return pd.DataFrame()


def apply_filters(base_query: str, filters: dict) -> tuple:
    """Apply filters to a base query and return modified query with params."""
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("date >= ?")
        params.append(filters['start_date'])
    
    if filters.get('end_date'):
        where_clauses.append("date <= ?")
        params.append(filters['end_date'])
    
    if filters.get('platform'):
        where_clauses.append("platform = ?")
        params.append(filters['platform'])
    
    if filters.get('city'):
        where_clauses.append("city = ?")
        params.append(filters['city'])
    
    if filters.get('district'):
        where_clauses.append("district = ?")
        params.append(filters['district'])
    
    if filters.get('checkout_prompt_variant'):
        where_clauses.append("checkout_prompt_variant = ?")
        params.append(filters['checkout_prompt_variant'])
    
    if filters.get('age_group'):
        where_clauses.append("age_group = ?")
        params.append(filters['age_group'])
    
    if filters.get('income_bracket'):
        where_clauses.append("income_bracket = ?")
        params.append(filters['income_bracket'])
    
    if where_clauses:
        # Insert WHERE clause before GROUP BY, ORDER BY, etc.
        if 'WHERE' in base_query.upper():
            query = base_query.replace('WHERE', f"WHERE {' AND '.join(where_clauses)} AND", 1)
        elif 'GROUP BY' in base_query.upper():
            query = base_query.replace('GROUP BY', f"WHERE {' AND '.join(where_clauses)} GROUP BY", 1)
        else:
            query = f"{base_query.rstrip(';')} WHERE {' AND '.join(where_clauses)}"
    else:
        query = base_query
    
    return query, tuple(params)


# =============================================================================
# DONATION METRICS
# =============================================================================

def get_donation_conversion_rate(filters: dict = None) -> float:
    """Get overall donation conversion rate."""
    filters = filters or {}
    query = """
        SELECT 
            COUNT(DISTINCT CASE WHEN d.donation_id IS NOT NULL THEN o.order_id END) * 100.0 / 
            NULLIF(COUNT(DISTINCT o.order_id), 0) as donation_conversion_rate
        FROM orders o
        LEFT JOIN donations d ON o.order_id = d.order_id
        LEFT JOIN users u ON o.user_id = u.user_id
    """
    
    # Build WHERE clause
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
    if filters.get('checkout_prompt_variant'):
        where_clauses.append("o.checkout_prompt_variant = ?")
        params.append(filters['checkout_prompt_variant'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    df = execute_query(query, tuple(params))
    return df['donation_conversion_rate'].iloc[0] if not df.empty else 0.0


def get_donation_revenue(filters: dict = None) -> float:
    """Get total donation revenue."""
    filters = filters or {}
    query = """
        SELECT COALESCE(SUM(d.donation_amount), 0) as total_donation_revenue
        FROM donations d
        LEFT JOIN users u ON d.user_id = u.user_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("d.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("d.date <= ?")
        params.append(filters['end_date'])
    if filters.get('platform'):
        where_clauses.append("d.platform = ?")
        params.append(filters['platform'])
    if filters.get('city'):
        where_clauses.append("u.city = ?")
        params.append(filters['city'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    df = execute_query(query, tuple(params))
    return df['total_donation_revenue'].iloc[0] if not df.empty else 0.0


def get_avg_donation_amount(filters: dict = None) -> float:
    """Get average donation amount."""
    filters = filters or {}
    query = """
        SELECT AVG(d.donation_amount) as avg_donation_amount
        FROM donations d
        LEFT JOIN users u ON d.user_id = u.user_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("d.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("d.date <= ?")
        params.append(filters['end_date'])
    if filters.get('platform'):
        where_clauses.append("d.platform = ?")
        params.append(filters['platform'])
    if filters.get('city'):
        where_clauses.append("u.city = ?")
        params.append(filters['city'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    df = execute_query(query, tuple(params))
    return df['avg_donation_amount'].iloc[0] if not df.empty else 0.0


def get_donation_rate_by_variant(filters: dict = None) -> pd.DataFrame:
    """Get donation rate by checkout prompt variant."""
    filters = filters or {}
    query = """
        SELECT 
            o.checkout_prompt_variant,
            COUNT(DISTINCT o.order_id) as total_orders,
            COUNT(DISTINCT d.order_id) as donating_orders,
            COUNT(DISTINCT d.order_id) * 100.0 / NULLIF(COUNT(DISTINCT o.order_id), 0) as donation_rate,
            COALESCE(SUM(d.donation_amount), 0) as total_revenue
        FROM orders o
        LEFT JOIN donations d ON o.order_id = d.order_id
        LEFT JOIN users u ON o.user_id = u.user_id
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
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY o.checkout_prompt_variant
        ORDER BY donation_rate DESC
    """
    
    return execute_query(query, tuple(params))


def get_repeat_donor_rate(filters: dict = None) -> pd.DataFrame:
    """Get repeat donor rate.
    
    Definition: % of donors who made ≥2 donations within the filtered period.
    Note: This is NOT a cohort-based retention metric (D7/D30).
    For production use, implement cohort tracking to measure:
      - D7 repeat rate: % of donors who donate again within 7 days
      - D30 repeat rate: % of donors who donate again within 30 days
      - Monthly repeat rate: % of donors in Month N who donated in Month N-1
    
    Current metric can appear inflated for long time periods.
    """
    filters = filters or {}
    query = """
        WITH donor_counts AS (
            SELECT 
                d.user_id,
                COUNT(DISTINCT d.donation_id) as donation_count
            FROM donations d
            LEFT JOIN users u ON d.user_id = u.user_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("d.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("d.date <= ?")
        params.append(filters['end_date'])
    if filters.get('platform'):
        where_clauses.append("d.platform = ?")
        params.append(filters['platform'])
    if filters.get('city'):
        where_clauses.append("u.city = ?")
        params.append(filters['city'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
            GROUP BY d.user_id
        )
        SELECT 
            COUNT(CASE WHEN donation_count >= 2 THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0) as repeat_donor_rate,
            COUNT(CASE WHEN donation_count >= 2 THEN 1 END) as repeat_donors,
            COUNT(*) as total_donors
        FROM donor_counts
    """
    
    return execute_query(query, tuple(params))


def get_donations_over_time(filters: dict = None) -> pd.DataFrame:
    """Get donation trends over time."""
    filters = filters or {}
    query = """
        SELECT 
            d.date,
            COUNT(DISTINCT d.donation_id) as donation_count,
            SUM(d.donation_amount) as donation_revenue,
            AVG(d.donation_amount) as avg_donation
        FROM donations d
        LEFT JOIN users u ON d.user_id = u.user_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("d.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("d.date <= ?")
        params.append(filters['end_date'])
    if filters.get('platform'):
        where_clauses.append("d.platform = ?")
        params.append(filters['platform'])
    if filters.get('city'):
        where_clauses.append("u.city = ?")
        params.append(filters['city'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY d.date
        ORDER BY d.date
    """
    
    return execute_query(query, tuple(params))


def get_donation_conversion_over_time(filters: dict = None) -> pd.DataFrame:
    """Get donation conversion rate over time."""
    filters = filters or {}
    query = """
        SELECT 
            o.date,
            COUNT(DISTINCT o.order_id) as total_orders,
            COUNT(DISTINCT d.order_id) as donating_orders,
            COUNT(DISTINCT d.order_id) * 100.0 / NULLIF(COUNT(DISTINCT o.order_id), 0) as conversion_rate
        FROM orders o
        LEFT JOIN donations d ON o.order_id = d.order_id
        LEFT JOIN users u ON o.user_id = u.user_id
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
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY o.date
        ORDER BY o.date
    """
    
    return execute_query(query, tuple(params))


def get_donation_by_demographics(demographic: str, filters: dict = None) -> pd.DataFrame:
    """Get donation metrics by demographic dimension."""
    filters = filters or {}
    
    valid_demographics = ['age_group', 'income_bracket', 'device_type', 'cuisine_preference', 'order_frequency', 'city', 'user_type']
    if demographic not in valid_demographics:
        logger.error(f"Invalid demographic: {demographic}")
        return pd.DataFrame()
    
    query = f"""
        SELECT 
            u.{demographic},
            COUNT(DISTINCT d.donation_id) as total_donations,
            SUM(d.donation_amount) as total_revenue,
            COUNT(DISTINCT d.user_id) as unique_donors,
            AVG(d.donation_amount) as avg_donation
        FROM donations d
        JOIN users u ON d.user_id = u.user_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("d.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("d.date <= ?")
        params.append(filters['end_date'])
    if filters.get('platform'):
        where_clauses.append("d.platform = ?")
        params.append(filters['platform'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += f"""
        GROUP BY u.{demographic}
        ORDER BY total_revenue DESC
    """
    
    return execute_query(query, tuple(params))


# =============================================================================
# OPERATIONS METRICS
# =============================================================================

def get_overall_attendance_rate(filters: dict = None) -> pd.DataFrame:
    """Get overall attendance rate."""
    filters = filters or {}
    query = """
        SELECT 
            SUM(a.present) * 100.0 / NULLIF(SUM(a.enrolled), 0) as attendance_rate,
            SUM(a.present) as total_present,
            SUM(a.enrolled) as total_enrolled,
            SUM(a.absent) as total_absent
        FROM attendance_daily a
        LEFT JOIN schools s ON a.school_id = s.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("a.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("a.date <= ?")
        params.append(filters['end_date'])
    if filters.get('district'):
        where_clauses.append("s.district = ?")
        params.append(filters['district'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    return execute_query(query, tuple(params))


def get_overall_waste_rate(filters: dict = None) -> pd.DataFrame:
    """Get overall waste rate."""
    filters = filters or {}
    query = """
        SELECT 
            SUM(m.waste_meals) * 100.0 / NULLIF(SUM(m.meals_prepared), 0) as waste_rate,
            SUM(m.waste_meals) as total_waste,
            SUM(m.meals_prepared) as total_prepared,
            SUM(m.meals_served) as total_served
        FROM meal_plan_daily m
        LEFT JOIN schools s ON m.school_id = s.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("m.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("m.date <= ?")
        params.append(filters['end_date'])
    if filters.get('district'):
        where_clauses.append("s.district = ?")
        params.append(filters['district'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    return execute_query(query, tuple(params))


def get_meal_fulfillment_rate(filters: dict = None) -> pd.DataFrame:
    """Get overall meal fulfillment rate."""
    filters = filters or {}
    query = """
        SELECT 
            SUM(m.meals_served) * 100.0 / NULLIF(SUM(a.present), 0) as fulfillment_rate,
            SUM(m.meals_served) as total_served,
            SUM(a.present) as total_present
        FROM meal_plan_daily m
        JOIN attendance_daily a ON m.date = a.date AND m.school_id = a.school_id
        LEFT JOIN schools s ON m.school_id = s.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("m.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("m.date <= ?")
        params.append(filters['end_date'])
    if filters.get('district'):
        where_clauses.append("s.district = ?")
        params.append(filters['district'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    return execute_query(query, tuple(params))


def get_attendance_trend(filters: dict = None) -> pd.DataFrame:
    """Get attendance trend over time."""
    filters = filters or {}
    query = """
        SELECT 
            a.date,
            SUM(a.present) * 100.0 / NULLIF(SUM(a.enrolled), 0) as attendance_rate,
            SUM(a.present) as total_present,
            SUM(a.enrolled) as total_enrolled
        FROM attendance_daily a
        LEFT JOIN schools s ON a.school_id = s.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("a.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("a.date <= ?")
        params.append(filters['end_date'])
    if filters.get('district'):
        where_clauses.append("s.district = ?")
        params.append(filters['district'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY a.date
        ORDER BY a.date
    """
    
    return execute_query(query, tuple(params))


def get_waste_trend(filters: dict = None) -> pd.DataFrame:
    """Get waste trend over time."""
    filters = filters or {}
    query = """
        SELECT 
            m.date,
            SUM(m.waste_meals) * 100.0 / NULLIF(SUM(m.meals_prepared), 0) as waste_rate,
            SUM(m.waste_meals) as total_waste,
            SUM(m.meals_prepared) as total_prepared
        FROM meal_plan_daily m
        LEFT JOIN schools s ON m.school_id = s.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("m.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("m.date <= ?")
        params.append(filters['end_date'])
    if filters.get('district'):
        where_clauses.append("s.district = ?")
        params.append(filters['district'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY m.date
        ORDER BY m.date
    """
    
    return execute_query(query, tuple(params))


def get_school_leaderboard(filters: dict = None) -> pd.DataFrame:
    """Get school leaderboard with combined metrics."""
    filters = filters or {}
    query = """
        SELECT 
            s.school_id,
            s.school_name,
            s.district,
            s.enrolled,
            SUM(a.present) * 100.0 / NULLIF(SUM(a.enrolled), 0) as attendance_rate,
            SUM(m.waste_meals) * 100.0 / NULLIF(SUM(m.meals_prepared), 0) as waste_rate,
            SUM(m.meals_served) * 100.0 / NULLIF(SUM(a.present), 0) as fulfillment_rate,
            SUM(m.meals_served) as total_meals_served
        FROM schools s
        JOIN attendance_daily a ON s.school_id = a.school_id
        JOIN meal_plan_daily m ON a.date = m.date AND a.school_id = m.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("a.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("a.date <= ?")
        params.append(filters['end_date'])
    if filters.get('district'):
        where_clauses.append("s.district = ?")
        params.append(filters['district'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY s.school_id, s.school_name, s.district, s.enrolled
        ORDER BY attendance_rate DESC, waste_rate ASC
    """
    
    return execute_query(query, tuple(params))


def get_performance_by_district(filters: dict = None) -> pd.DataFrame:
    """Get performance metrics by district."""
    filters = filters or {}
    query = """
        SELECT 
            s.district,
            COUNT(DISTINCT s.school_id) as school_count,
            SUM(a.present) * 100.0 / NULLIF(SUM(a.enrolled), 0) as attendance_rate,
            SUM(m.waste_meals) * 100.0 / NULLIF(SUM(m.meals_prepared), 0) as waste_rate,
            SUM(m.meals_served) * 100.0 / NULLIF(SUM(a.present), 0) as fulfillment_rate
        FROM schools s
        JOIN attendance_daily a ON s.school_id = a.school_id
        JOIN meal_plan_daily m ON a.date = m.date AND a.school_id = m.school_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("a.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("a.date <= ?")
        params.append(filters['end_date'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += """
        GROUP BY s.district
        ORDER BY attendance_rate DESC
    """
    
    return execute_query(query, tuple(params))


def get_total_orders(filters: dict = None) -> int:
    """Get total number of orders."""
    filters = filters or {}
    query = """
        SELECT COUNT(DISTINCT o.order_id) as total_orders
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.user_id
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
        query += " WHERE " + " AND ".join(where_clauses)
    
    df = execute_query(query, tuple(params))
    return int(df['total_orders'].iloc[0]) if not df.empty else 0


def get_donating_orders(filters: dict = None) -> int:
    """Get total number of orders with donations."""
    filters = filters or {}
    query = """
        SELECT COUNT(DISTINCT d.order_id) as donating_orders
        FROM donations d
        LEFT JOIN users u ON d.user_id = u.user_id
    """
    
    where_clauses = []
    params = []
    
    if filters.get('start_date'):
        where_clauses.append("d.date >= ?")
        params.append(filters['start_date'])
    if filters.get('end_date'):
        where_clauses.append("d.date <= ?")
        params.append(filters['end_date'])
    if filters.get('platform'):
        where_clauses.append("d.platform = ?")
        params.append(filters['platform'])
    if filters.get('city'):
        where_clauses.append("u.city = ?")
        params.append(filters['city'])
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    df = execute_query(query, tuple(params))
    return int(df['donating_orders'].iloc[0]) if not df.empty else 0

