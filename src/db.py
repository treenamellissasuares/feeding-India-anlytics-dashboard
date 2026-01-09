"""Database setup and management for Feeding India Analytics."""
import sqlite3
import pandas as pd
import logging
from pathlib import Path
from contextlib import contextmanager

from src.config import DB_PATH

logger = logging.getLogger(__name__)


@contextmanager
def get_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        conn.close()


def create_tables():
    """Create all database tables with proper schema."""
    logger.info("Creating database tables...")
    
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                city TEXT NOT NULL,
                user_type TEXT NOT NULL,
                signup_date DATE NOT NULL,
                acquisition_channel TEXT NOT NULL,
                age_group TEXT NOT NULL,
                income_bracket TEXT NOT NULL,
                device_type TEXT NOT NULL,
                cuisine_preference TEXT NOT NULL,
                order_frequency TEXT NOT NULL
            )
        """)
        
        # Orders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                date DATE NOT NULL,
                user_id INTEGER NOT NULL,
                platform TEXT NOT NULL,
                order_value REAL NOT NULL,
                checkout_prompt_variant TEXT NOT NULL,
                donation_prompt_shown INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # Donations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS donations (
                donation_id INTEGER PRIMARY KEY,
                order_id INTEGER NOT NULL,
                date DATE NOT NULL,
                user_id INTEGER NOT NULL,
                platform TEXT NOT NULL,
                donation_amount INTEGER NOT NULL,
                donation_type TEXT NOT NULL,
                is_recurring INTEGER NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # Schools table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schools (
                school_id INTEGER PRIMARY KEY,
                school_name TEXT NOT NULL,
                district TEXT NOT NULL,
                enrolled INTEGER NOT NULL
            )
        """)
        
        # Attendance daily table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance_daily (
                date DATE NOT NULL,
                school_id INTEGER NOT NULL,
                enrolled INTEGER NOT NULL,
                present INTEGER NOT NULL,
                absent INTEGER NOT NULL,
                attendance_source TEXT NOT NULL,
                PRIMARY KEY (date, school_id),
                FOREIGN KEY (school_id) REFERENCES schools(school_id)
            )
        """)
        
        # Meal plan daily table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meal_plan_daily (
                date DATE NOT NULL,
                school_id INTEGER NOT NULL,
                meals_prepared INTEGER NOT NULL,
                meals_served INTEGER NOT NULL,
                waste_meals INTEGER NOT NULL,
                shortfall_meals INTEGER NOT NULL,
                PRIMARY KEY (date, school_id),
                FOREIGN KEY (school_id) REFERENCES schools(school_id)
            )
        """)
        
        logger.info("Tables created successfully")


def create_indexes():
    """Create indexes for common query patterns."""
    logger.info("Creating database indexes...")
    
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Orders indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_platform ON orders(platform)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_orders_variant ON orders(checkout_prompt_variant)")
        
        # Donations indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_donations_date ON donations(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_donations_platform ON donations(platform)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_donations_user ON donations(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_donations_order ON donations(order_id)")
        
        # Attendance indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance_daily(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_attendance_school ON attendance_daily(school_id)")
        
        # Meal plan indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_meal_plan_date ON meal_plan_daily(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_meal_plan_school ON meal_plan_daily(school_id)")
        
        # Users indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_city ON users(city)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_type ON users(user_type)")
        
        # Schools indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_schools_district ON schools(district)")
        
        logger.info("Indexes created successfully")


def load_data_from_dataframes(dataframes: dict):
    """Load data from pandas DataFrames into the database."""
    logger.info("Loading data into database...")
    
    # Create tables first
    create_tables()
    
    with get_connection() as conn:
        # Load each dataframe (replace existing data)
        for table_name, df in dataframes.items():
            logger.info(f"Loading {len(df)} rows into {table_name}...")
            df.to_sql(table_name, conn, if_exists='replace', index=False)
    
    # Create indexes after data load
    create_indexes()
    
    logger.info("Data loaded successfully")


def load_data_from_csv():
    """Load data from CSV files into the database."""
    from src.config import EXPORTS_DIR
    
    logger.info("Loading data from CSV files...")
    
    tables = ["users", "orders", "donations", "schools", "attendance_daily", "meal_plan_daily"]
    dataframes = {}
    
    for table in tables:
        csv_path = EXPORTS_DIR / f"{table}.csv"
        if csv_path.exists():
            df = pd.read_csv(csv_path)
            dataframes[table] = df
            logger.info(f"Loaded {len(df)} rows from {table}.csv")
        else:
            logger.warning(f"CSV file not found: {csv_path}")
    
    if dataframes:
        load_data_from_dataframes(dataframes)
    else:
        logger.error("No CSV files found to load")


def initialize_database(dataframes: dict = None):
    """Initialize database - create tables and optionally load data."""
    logger.info("Initializing database...")
    
    # Ensure DB directory exists
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    
    if dataframes:
        load_data_from_dataframes(dataframes)
    else:
        create_tables()
        create_indexes()
    
    logger.info("Database initialized successfully")


def database_exists() -> bool:
    """Check if database exists and has data."""
    db_path = Path(DB_PATH)
    if not db_path.exists():
        return False
    
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            count = cursor.fetchone()[0]
            return count > 0
    except Exception:
        return False


if __name__ == "__main__":
    # For testing
    logging.basicConfig(level=logging.INFO)
    initialize_database()

