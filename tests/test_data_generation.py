"""Tests for data generation and validation."""
import pytest
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generate_data import (
    generate_users, generate_orders, generate_donations,
    generate_schools, generate_attendance, generate_meal_plan
)
from src.config import (
    N_USERS, N_SCHOOLS, DAYS, CITIES, USER_TYPES,
    PLATFORMS, CHECKOUT_PROMPT_VARIANTS, AGE_GROUPS,
    INCOME_BRACKETS, DEVICE_TYPES, DISTRICTS
)


class TestUserGeneration:
    """Tests for user data generation."""
    
    def test_user_count(self):
        """Test that correct number of users are generated."""
        users_df = generate_users(100)
        assert len(users_df) == 100
    
    def test_user_columns(self):
        """Test that all required columns are present."""
        users_df = generate_users(10)
        required_columns = [
            'user_id', 'city', 'user_type', 'signup_date',
            'acquisition_channel', 'age_group', 'income_bracket',
            'device_type', 'cuisine_preference', 'order_frequency'
        ]
        for col in required_columns:
            assert col in users_df.columns
    
    def test_user_id_uniqueness(self):
        """Test that user IDs are unique."""
        users_df = generate_users(100)
        assert users_df['user_id'].nunique() == 100
    
    def test_city_values(self):
        """Test that cities are from valid list."""
        users_df = generate_users(50)
        assert users_df['city'].isin(CITIES).all()
    
    def test_user_type_values(self):
        """Test that user types are valid."""
        users_df = generate_users(50)
        assert users_df['user_type'].isin(USER_TYPES).all()
    
    def test_demographics_present(self):
        """Test that demographic fields are populated."""
        users_df = generate_users(50)
        assert users_df['age_group'].isin(AGE_GROUPS).all()
        assert users_df['income_bracket'].isin(INCOME_BRACKETS).all()
        assert users_df['device_type'].isin(DEVICE_TYPES).all()
        assert users_df['order_frequency'].isin(['low', 'medium', 'high']).all()


class TestOrderGeneration:
    """Tests for order data generation."""
    
    def test_orders_generated(self):
        """Test that orders are generated."""
        users_df = generate_users(100)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=50)
        assert len(orders_df) > 0
    
    def test_order_columns(self):
        """Test that all required columns are present."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=20)
        required_columns = [
            'order_id', 'date', 'user_id', 'platform',
            'order_value', 'checkout_prompt_variant', 'donation_prompt_shown'
        ]
        for col in required_columns:
            assert col in orders_df.columns
    
    def test_order_id_uniqueness(self):
        """Test that order IDs are unique."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=20)
        assert orders_df['order_id'].nunique() == len(orders_df)
    
    def test_platform_values(self):
        """Test that platforms are from valid list."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=20)
        assert orders_df['platform'].isin(PLATFORMS).all()
    
    def test_variant_values(self):
        """Test that checkout prompt variants are valid."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=20)
        assert orders_df['checkout_prompt_variant'].isin(CHECKOUT_PROMPT_VARIANTS).all()
    
    def test_order_value_range(self):
        """Test that order values are reasonable."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=20)
        assert orders_df['order_value'].min() > 0
        assert orders_df['order_value'].max() < 5000
    
    def test_foreign_key_integrity(self):
        """Test that all order user_ids exist in users table."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=20)
        assert orders_df['user_id'].isin(users_df['user_id']).all()


class TestDonationGeneration:
    """Tests for donation data generation."""
    
    def test_donations_generated(self):
        """Test that some donations are generated."""
        users_df = generate_users(100)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=50)
        donations_df = generate_donations(orders_df, users_df)
        assert len(donations_df) > 0
    
    def test_donation_columns(self):
        """Test that all required columns are present."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=30)
        donations_df = generate_donations(orders_df, users_df)
        required_columns = [
            'donation_id', 'order_id', 'date', 'user_id',
            'platform', 'donation_amount', 'donation_type', 'is_recurring'
        ]
        for col in required_columns:
            assert col in donations_df.columns
    
    def test_donation_foreign_keys(self):
        """Test that donation foreign keys are valid."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=30)
        donations_df = generate_donations(orders_df, users_df)
        
        assert donations_df['order_id'].isin(orders_df['order_id']).all()
        assert donations_df['user_id'].isin(users_df['user_id']).all()
    
    def test_donation_amounts(self):
        """Test that donation amounts are from valid list."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=30)
        donations_df = generate_donations(orders_df, users_df)
        
        valid_amounts = [2, 5, 10, 20]
        assert donations_df['donation_amount'].isin(valid_amounts).all()
    
    def test_is_recurring_binary(self):
        """Test that is_recurring is 0 or 1."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=30)
        donations_df = generate_donations(orders_df, users_df)
        
        assert donations_df['is_recurring'].isin([0, 1]).all()


class TestSchoolGeneration:
    """Tests for school data generation."""
    
    def test_school_count(self):
        """Test that correct number of schools are generated."""
        schools_df = generate_schools(25)
        assert len(schools_df) == 25
    
    def test_school_columns(self):
        """Test that all required columns are present."""
        schools_df = generate_schools(10)
        required_columns = ['school_id', 'school_name', 'district', 'enrolled']
        for col in required_columns:
            assert col in schools_df.columns
    
    def test_school_id_uniqueness(self):
        """Test that school IDs are unique."""
        schools_df = generate_schools(25)
        assert schools_df['school_id'].nunique() == 25
    
    def test_district_values(self):
        """Test that districts are from valid list."""
        schools_df = generate_schools(25)
        assert schools_df['district'].isin(DISTRICTS).all()
    
    def test_enrollment_range(self):
        """Test that enrollment numbers are reasonable."""
        schools_df = generate_schools(25)
        assert schools_df['enrolled'].min() >= 100
        assert schools_df['enrolled'].max() <= 500


class TestAttendanceGeneration:
    """Tests for attendance data generation."""
    
    def test_attendance_generated(self):
        """Test that attendance records are generated."""
        schools_df = generate_schools(10)
        attendance_df = generate_attendance(schools_df, days=7)
        expected_records = 10 * 7  # schools * days
        assert len(attendance_df) == expected_records
    
    def test_attendance_columns(self):
        """Test that all required columns are present."""
        schools_df = generate_schools(5)
        attendance_df = generate_attendance(schools_df, days=7)
        required_columns = [
            'date', 'school_id', 'enrolled', 'present', 'absent', 'attendance_source'
        ]
        for col in required_columns:
            assert col in attendance_df.columns
    
    def test_attendance_math(self):
        """Test that present + absent = enrolled."""
        schools_df = generate_schools(5)
        attendance_df = generate_attendance(schools_df, days=7)
        
        attendance_df['calculated_total'] = attendance_df['present'] + attendance_df['absent']
        assert (attendance_df['calculated_total'] == attendance_df['enrolled']).all()
    
    def test_attendance_rate_range(self):
        """Test that attendance rates are within reasonable bounds."""
        schools_df = generate_schools(10)
        attendance_df = generate_attendance(schools_df, days=7)
        
        attendance_df['rate'] = attendance_df['present'] / attendance_df['enrolled']
        assert attendance_df['rate'].min() >= 0.70  # At least 70% (allowing for 30% max absence)
        assert attendance_df['rate'].max() <= 1.0


class TestMealPlanGeneration:
    """Tests for meal plan data generation."""
    
    def test_meal_plan_generated(self):
        """Test that meal plan records are generated."""
        schools_df = generate_schools(10)
        attendance_df = generate_attendance(schools_df, days=7)
        meal_df = generate_meal_plan(attendance_df)
        
        assert len(meal_df) == len(attendance_df)
    
    def test_meal_plan_columns(self):
        """Test that all required columns are present."""
        schools_df = generate_schools(5)
        attendance_df = generate_attendance(schools_df, days=7)
        meal_df = generate_meal_plan(attendance_df)
        
        required_columns = [
            'date', 'school_id', 'meals_prepared', 'meals_served',
            'waste_meals', 'shortfall_meals'
        ]
        for col in required_columns:
            assert col in meal_df.columns
    
    def test_meals_prepared_reasonable(self):
        """Test that meals prepared is close to attendance."""
        schools_df = generate_schools(5)
        attendance_df = generate_attendance(schools_df, days=7)
        meal_df = generate_meal_plan(attendance_df)
        
        # Merge to compare
        merged = meal_df.merge(attendance_df, on=['date', 'school_id'])
        
        # Meals prepared should be >= present (with buffer)
        assert (merged['meals_prepared'] >= merged['present'] * 0.95).all()
    
    def test_waste_calculation(self):
        """Test that waste is calculated correctly."""
        schools_df = generate_schools(5)
        attendance_df = generate_attendance(schools_df, days=7)
        meal_df = generate_meal_plan(attendance_df)
        
        # Waste should be prepared - served when positive
        calculated_waste = (meal_df['meals_prepared'] - meal_df['meals_served']).clip(lower=0)
        assert (meal_df['waste_meals'] == calculated_waste).all()


class TestDataIntegration:
    """Integration tests for complete data pipeline."""
    
    def test_full_data_generation(self):
        """Test that all data can be generated together."""
        users_df = generate_users(100)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=50)
        donations_df = generate_donations(orders_df, users_df)
        schools_df = generate_schools(10)
        attendance_df = generate_attendance(schools_df, days=7)
        meal_df = generate_meal_plan(attendance_df)
        
        assert len(users_df) > 0
        assert len(orders_df) > 0
        assert len(donations_df) > 0
        assert len(schools_df) > 0
        assert len(attendance_df) > 0
        assert len(meal_df) > 0
    
    def test_date_consistency(self):
        """Test that dates are consistent across tables."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=30)
        donations_df = generate_donations(orders_df, users_df)
        
        # All donation dates should exist in orders
        assert donations_df['date'].isin(orders_df['date']).all()
    
    def test_no_nulls_in_required_fields(self):
        """Test that required fields have no null values."""
        users_df = generate_users(50)
        orders_df = generate_orders(users_df, days=7, avg_orders_per_day=30)
        
        # Check critical fields
        assert users_df['user_id'].notna().all()
        assert orders_df['order_id'].notna().all()
        assert orders_df['user_id'].notna().all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

