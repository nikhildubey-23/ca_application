#!/usr/bin/env python
from app import create_app, db
from app.models import User
from flask_bcrypt import Bcrypt

app = create_app()
bcrypt = Bcrypt(app)

def create_admin():
    with app.app_context():
        # Create tables first
        db.create_all()
        print("✅ Tables created successfully!")
        
        # Check if admin already exists
        admin = User.query.filter_by(email='admin@caportal.com').first()
        if admin:
            print("Admin user already exists!")
            print(f"Email: {admin.email}")
            print(f"Name: {admin.full_name}")
            print(f"Role: {admin.role}")
            return
        
        # Create admin user
        admin = User(
            email='admin@caportal.com',
            full_name='Admin User',
            role='CA',
            phone='1234567890'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        
        print("Admin user created successfully!")
        print("Email: admin@caportal.com")
        print("Password: admin123")

if __name__ == '__main__':
    create_admin()