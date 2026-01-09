"""Configuration module for Feeding India Analytics Demo."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Data directory
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = DATA_DIR / "exports"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
EXPORTS_DIR.mkdir(exist_ok=True)

# Configuration from environment variables with defaults
DAYS = int(os.getenv("DAYS", "120"))
N_USERS = int(os.getenv("N_USERS", "5000"))
N_SCHOOLS = int(os.getenv("N_SCHOOLS", "50"))
AVG_ORDERS_PER_DAY = int(os.getenv("AVG_ORDERS_PER_DAY", "1000"))
DB_PATH = os.getenv("DB_PATH", str(DATA_DIR / "feeding_india.db"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))

# Cities
CITIES = ["Delhi NCR", "Mumbai", "Bengaluru", "Pune", "Hyderabad"]

# User types
USER_TYPES = ["new", "returning"]

# Acquisition channels
ACQUISITION_CHANNELS = ["organic", "ads", "referral", "crm"]

# Platforms
PLATFORMS = ["zomato", "blinkit", "feeding_india_web"]

# Checkout prompt variants
CHECKOUT_PROMPT_VARIANTS = ["control", "impact_copy", "default_ticked", "badge_nudge"]

# Donation amounts (in ₹)
DONATION_AMOUNTS = [2, 5, 10, 20]

# Donation types
DONATION_TYPES = ["checkout_micro", "campaign", "recurring"]

# Districts
DISTRICTS = ["Gurgaon", "Noida", "East Delhi", "West Delhi", "Ghaziabad"]

# Attendance sources
ATTENDANCE_SOURCES = ["tablet_face", "manual_backup"]

# Demographics
AGE_GROUPS = ["18-25", "26-35", "36-45", "46+"]
INCOME_BRACKETS = ["low", "mid", "high"]
DEVICE_TYPES = ["android", "ios", "web"]
CUISINE_PREFERENCES = ["indian", "chinese", "italian", "mexican", "thai", "japanese", "continental"]
ORDER_FREQUENCIES = ["low", "medium", "high"]

