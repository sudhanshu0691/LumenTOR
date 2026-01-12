"""
Initialize LumenTOR Database
Creates all necessary tables
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db

def init_database():
    """Initialize database tables"""
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database initialized successfully!")
        print("📊 Tables created:")
        print("   - urls")
        print("   - analysis_results")
        print("   - bitcoin_addresses")
        print("   - image_evidence")

if __name__ == '__main__':
    init_database()
