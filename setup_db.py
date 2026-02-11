#!/usr/bin/env python
import os
from flask_migrate import init, migrate, upgrade, stamp
from app import create_app, db
from app.models import User, Client, Document, DocumentAccessLog

def deploy():
    app = create_app()
    
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
        
        admin = User.query.filter_by(email='admin@caportal.com').first()
        if not admin:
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
        
        print("Deployment completed!")

if __name__ == '__main__':
    deploy()