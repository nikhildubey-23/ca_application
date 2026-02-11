#!/usr/bin/env python
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')

def reset_database():
    # Connect to database
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Drop all tables in correct order
        tables_to_drop = [
            'document_access_logs',
            'documents', 
            'clients',
            'users'
        ]
        
        for table in tables_to_drop:
            try:
                conn.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE"))
                print(f"✅ Dropped table: {table}")
            except Exception as e:
                print(f"⚠️  Could not drop table {table}: {e}")
        
        # Commit the changes
        conn.commit()
    
    print("✅ Database reset complete!")

if __name__ == '__main__':
    reset_database()