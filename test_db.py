import os
from dotenv import load_dotenv
import psycopg2

# Load environment variables from .env file
load_dotenv()

# Get the database URL
database_url = os.getenv('DATABASE_URL')

print("Testing database connection...")

try:
    # Try to connect
    conn = psycopg2.connect(database_url)
    print("✅ Database connected successfully!")
    
    # Get database version to confirm
    cur = conn.cursor()
    cur.execute("SELECT version();")
    version = cur.fetchone()
    print(f"✅ PostgreSQL version: {version[0][:50]}...")
    
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Error: {e}") 