-- Feeding India Analytics - SQL KPI Definitions
-- This file contains SQL snippets for key performance indicators

-- =============================================================================
-- DONATION METRICS
-- =============================================================================

-- Overall donation conversion rate
-- donation_conversion_rate
SELECT 
    COUNT(DISTINCT CASE WHEN d.donation_id IS NOT NULL THEN o.order_id END) * 100.0 / COUNT(DISTINCT o.order_id) as donation_conversion_rate
FROM orders o
LEFT JOIN donations d ON o.order_id = d.order_id;

-- Total donation revenue
-- donation_revenue
SELECT 
    COALESCE(SUM(donation_amount), 0) as total_donation_revenue
FROM donations;

-- Average donation amount
-- avg_donation_amount
SELECT 
    AVG(donation_amount) as avg_donation_amount
FROM donations;

-- Donation rate by checkout prompt variant
-- donation_rate_by_variant
SELECT 
    o.checkout_prompt_variant,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT d.order_id) as donating_orders,
    COUNT(DISTINCT d.order_id) * 100.0 / COUNT(DISTINCT o.order_id) as donation_rate,
    COALESCE(SUM(d.donation_amount), 0) as total_revenue
FROM orders o
LEFT JOIN donations d ON o.order_id = d.order_id
GROUP BY o.checkout_prompt_variant
ORDER BY donation_rate DESC;

-- Donation rate by platform
-- donation_rate_by_platform
SELECT 
    o.platform,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT d.order_id) as donating_orders,
    COUNT(DISTINCT d.order_id) * 100.0 / COUNT(DISTINCT o.order_id) as donation_rate,
    COALESCE(SUM(d.donation_amount), 0) as total_revenue
FROM orders o
LEFT JOIN donations d ON o.order_id = d.order_id
GROUP BY o.platform
ORDER BY donation_rate DESC;

-- Repeat donor rate
-- repeat_donor_rate
WITH donor_counts AS (
    SELECT 
        user_id,
        COUNT(DISTINCT donation_id) as donation_count
    FROM donations
    GROUP BY user_id
)
SELECT 
    COUNT(CASE WHEN donation_count >= 2 THEN 1 END) * 100.0 / COUNT(*) as repeat_donor_rate,
    COUNT(CASE WHEN donation_count >= 2 THEN 1 END) as repeat_donors,
    COUNT(*) as total_donors
FROM donor_counts;

-- Donation trends over time (daily)
-- donations_over_time
SELECT 
    date,
    COUNT(DISTINCT donation_id) as donation_count,
    SUM(donation_amount) as donation_revenue,
    AVG(donation_amount) as avg_donation
FROM donations
GROUP BY date
ORDER BY date;

-- Donation conversion over time (daily)
-- donation_conversion_over_time
SELECT 
    o.date,
    COUNT(DISTINCT o.order_id) as total_orders,
    COUNT(DISTINCT d.order_id) as donating_orders,
    COUNT(DISTINCT d.order_id) * 100.0 / COUNT(DISTINCT o.order_id) as conversion_rate
FROM orders o
LEFT JOIN donations d ON o.order_id = d.order_id
GROUP BY o.date
ORDER BY o.date;

-- Donation by city
-- donation_by_city
SELECT 
    u.city,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation
FROM donations d
JOIN users u ON d.user_id = u.user_id
GROUP BY u.city
ORDER BY total_revenue DESC;

-- Donation by user type
-- donation_by_user_type
SELECT 
    u.user_type,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation
FROM donations d
JOIN users u ON d.user_id = u.user_id
GROUP BY u.user_type;

-- Donation by acquisition channel
-- donation_by_acquisition_channel
SELECT 
    u.acquisition_channel,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation
FROM donations d
JOIN users u ON d.user_id = u.user_id
GROUP BY u.acquisition_channel
ORDER BY total_revenue DESC;

-- =============================================================================
-- DEMOGRAPHIC DONATION INSIGHTS
-- =============================================================================

-- Donation by age group
-- donation_by_age_group
SELECT 
    u.age_group,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation,
    COUNT(DISTINCT d.order_id) * 100.0 / COUNT(DISTINCT o.order_id) as conversion_rate
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
LEFT JOIN donations d ON o.order_id = d.order_id
GROUP BY u.age_group
ORDER BY total_revenue DESC;

-- Donation by income bracket
-- donation_by_income_bracket
SELECT 
    u.income_bracket,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation,
    COUNT(DISTINCT d.order_id) * 100.0 / COUNT(DISTINCT o.order_id) as conversion_rate
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
LEFT JOIN donations d ON o.order_id = d.order_id
GROUP BY u.income_bracket
ORDER BY total_revenue DESC;

-- Donation by device type
-- donation_by_device_type
SELECT 
    u.device_type,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation
FROM donations d
JOIN users u ON d.user_id = u.user_id
GROUP BY u.device_type
ORDER BY total_revenue DESC;

-- Donation by cuisine preference
-- donation_by_cuisine_preference
SELECT 
    u.cuisine_preference,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation
FROM donations d
JOIN users u ON d.user_id = u.user_id
GROUP BY u.cuisine_preference
ORDER BY total_revenue DESC;

-- Donation by order frequency
-- donation_by_order_frequency
SELECT 
    u.order_frequency,
    COUNT(DISTINCT d.donation_id) as total_donations,
    SUM(d.donation_amount) as total_revenue,
    COUNT(DISTINCT d.user_id) as unique_donors,
    AVG(d.donation_amount) as avg_donation
FROM donations d
JOIN users u ON d.user_id = u.user_id
GROUP BY u.order_frequency
ORDER BY CASE u.order_frequency WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END;

-- =============================================================================
-- OPERATIONS METRICS
-- =============================================================================

-- Overall attendance rate
-- overall_attendance_rate
SELECT 
    SUM(present) * 100.0 / SUM(enrolled) as attendance_rate,
    SUM(present) as total_present,
    SUM(enrolled) as total_enrolled,
    SUM(absent) as total_absent
FROM attendance_daily;

-- Overall waste rate
-- overall_waste_rate
SELECT 
    SUM(waste_meals) * 100.0 / SUM(meals_prepared) as waste_rate,
    SUM(waste_meals) as total_waste,
    SUM(meals_prepared) as total_prepared,
    SUM(meals_served) as total_served
FROM meal_plan_daily;

-- Overall meal fulfillment rate
-- overall_meal_fulfillment_rate
SELECT 
    SUM(meals_served) * 100.0 / SUM(present) as fulfillment_rate,
    SUM(meals_served) as total_served,
    SUM(present) as total_present
FROM meal_plan_daily m
JOIN attendance_daily a ON m.date = a.date AND m.school_id = a.school_id;

-- Attendance trend over time
-- attendance_trend
SELECT 
    date,
    SUM(present) * 100.0 / SUM(enrolled) as attendance_rate,
    SUM(present) as total_present,
    SUM(enrolled) as total_enrolled
FROM attendance_daily
GROUP BY date
ORDER BY date;

-- Waste trend over time
-- waste_trend
SELECT 
    date,
    SUM(waste_meals) * 100.0 / SUM(meals_prepared) as waste_rate,
    SUM(waste_meals) as total_waste,
    SUM(meals_prepared) as total_prepared
FROM meal_plan_daily
GROUP BY date
ORDER BY date;

-- Top schools by attendance rate
-- top_schools_by_attendance
SELECT 
    s.school_id,
    s.school_name,
    s.district,
    s.enrolled,
    SUM(a.present) * 100.0 / SUM(a.enrolled) as attendance_rate,
    SUM(a.present) as total_present
FROM schools s
JOIN attendance_daily a ON s.school_id = a.school_id
GROUP BY s.school_id, s.school_name, s.district, s.enrolled
ORDER BY attendance_rate DESC;

-- Schools with high waste rates
-- schools_with_high_waste
SELECT 
    s.school_id,
    s.school_name,
    s.district,
    SUM(m.waste_meals) * 100.0 / SUM(m.meals_prepared) as waste_rate,
    SUM(m.waste_meals) as total_waste,
    SUM(m.meals_prepared) as total_prepared
FROM schools s
JOIN meal_plan_daily m ON s.school_id = m.school_id
GROUP BY s.school_id, s.school_name, s.district
HAVING waste_rate > 5
ORDER BY waste_rate DESC;

-- Performance by district
-- performance_by_district
SELECT 
    s.district,
    COUNT(DISTINCT s.school_id) as school_count,
    SUM(a.present) * 100.0 / SUM(a.enrolled) as attendance_rate,
    SUM(m.waste_meals) * 100.0 / SUM(m.meals_prepared) as waste_rate,
    SUM(m.meals_served) * 100.0 / SUM(a.present) as fulfillment_rate
FROM schools s
JOIN attendance_daily a ON s.school_id = a.school_id
JOIN meal_plan_daily m ON a.date = m.date AND a.school_id = m.school_id
GROUP BY s.district
ORDER BY attendance_rate DESC;

-- School leaderboard (combined metrics)
-- school_leaderboard
SELECT 
    s.school_id,
    s.school_name,
    s.district,
    s.enrolled,
    SUM(a.present) * 100.0 / SUM(a.enrolled) as attendance_rate,
    SUM(m.waste_meals) * 100.0 / SUM(m.meals_prepared) as waste_rate,
    SUM(m.meals_served) * 100.0 / SUM(a.present) as fulfillment_rate,
    SUM(m.meals_served) as total_meals_served
FROM schools s
JOIN attendance_daily a ON s.school_id = a.school_id
JOIN meal_plan_daily m ON a.date = m.date AND a.school_id = m.school_id
GROUP BY s.school_id, s.school_name, s.district, s.enrolled
ORDER BY attendance_rate DESC, waste_rate ASC;

