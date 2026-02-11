#!/usr/bin/env python
import os
from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

def test_connection():
    with app.app_context():
        try:
            # Test database connection
            db.session.execute(db.text("SELECT 1"))
            print("✅ Database connection successful!")
            
            # Test basic model creation
            db.create_all()
            print("✅ Tables created/verified successfully!")
            
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

if __name__ == '__main__':
    test_connection()