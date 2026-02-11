#!/bin/bash

# CA Document Portal Startup Script

echo "🚀 Starting CA Document Portal..."

# Activate virtual environment
source venv/bin/activate

# Check if admin user exists
echo "📋 Checking admin user..."
python -c "
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    admin = User.query.filter_by(email='admin@caportal.com').first()
    if admin:
        print('✅ Admin user exists')
    else:
        print('❌ Admin user not found. Creating...')
        from flask_bcrypt import Bcrypt
        bcrypt = Bcrypt(app)
        admin = User(
            email='admin@caportal.com',
            full_name='Admin User',
            role='CA',
            phone='1234567890'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('✅ Admin user created')
"

echo "🌐 Starting Flask server..."
echo "📱 Application will be available at: http://localhost:5000"
echo "👤 Admin login: admin@caportal.com / admin123"
echo "⏹️  Press Ctrl+C to stop the server"
echo ""

# Start the application
python run.py