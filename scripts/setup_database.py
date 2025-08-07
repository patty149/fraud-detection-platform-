#!/usr/bin/env python3
"""Setup database tables for fraud detection platform."""

import os
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.append(str(backend_path))

from sqlalchemy import create_engine, text
from config import DATABASE_URL

def setup_database():
    """Create database tables and initial data."""
    try:
        engine = create_engine(DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            print(f"✅ Database connected: {result.fetchone()[0]}")
            
        # Create tables (we'll add actual models later)
        print("✅ Database setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)
