#!/usr/bin/env python
import os
from dotenv import load_dotenv
from app import create_app, db
from app.models import User, Client

load_dotenv()

def create_test_data():
    app = create_app()
    
    with app.app_context():
        # Create a test CA user
        test_ca = User.query.filter_by(email='ca@example.com').first()
        if not test_ca:
            test_ca = User(
                email='ca@example.com',
                full_name='Test CA User',
                role='CA',
                phone='9876543210'
            )
            test_ca.set_password('test123')
            db.session.add(test_ca)
            db.session.flush()
            
            # Create a test client for this CA
            test_client = Client(
                ca_id=test_ca.id,
                name='Test Business Pvt Ltd',
                email='client@example.com',
                phone='9876543211',
                business_name='Test Business Pvt Ltd',
                gst_number='27AAAPL1234C1ZV',
                pan_number='AAAPL1234C'
            )
            db.session.add(test_client)
            db.session.flush()
            
            # Create a client user account
            test_client_user = User.query.filter_by(email='client@example.com').first()
            if not test_client_user:
                test_client_user = User(
                    email='client@example.com',
                    full_name='Test Client User',
                    role='CLIENT',
                    phone='9876543212'
                )
                test_client_user.set_password('test123')
                db.session.add(test_client_user)
        
        db.session.commit()
        
        print("✅ Test data created successfully!")
        print("\n👤 Test Accounts Created:")
        print("\n📊 CA Account:")
        print("   Email: ca@example.com")
        print("   Password: test123")
        print("   Role: Chartered Accountant")
        
        print("\n👥 Client Account:")
        print("   Email: client@example.com")
        print("   Password: test123")
        print("   Role: Client")
        print("   Associated CA: Test CA User")
        
        print("\n🎯 Workflow Test:")
        print("1. Login as CA: ca@example.com / test123")
        print("2. Add clients, upload documents")
        print("3. Login as Client: client@example.com / test123")
        print("4. View and download documents")

if __name__ == '__main__':
    create_test_data()