#!/usr/bin/env python
import io
import re
from app import create_app, db
from app.models import User, Client

def test_upload():
    app = create_app()
    
    with app.test_client() as client:
        # Get test user and client
        with app.app_context():
            ca_user = User.query.filter_by(email='ca@example.com').first()
            test_client = Client.query.filter_by(email='client@example.com').first()
            
            if not ca_user or not test_client:
                print('❌ Test data not found. Run create_test_data.py first.')
                return
        
        # Login as CA user and get CSRF token
        with client.session_transaction() as sess:
            sess['_user_id'] = ca_user.id
            sess['_fresh'] = True
        
        # Get upload page to get CSRF token
        response = client.get('/ca/documents/upload')
        if response.status_code != 200:
            print(f'❌ Cannot access upload page: {response.status_code}')
            return
        
        # Extract CSRF token from form
        csrf_match = re.search(b'name="csrf_token".*?value="([^"]+)"', response.data)
        if not csrf_match:
            print('❌ Could not find CSRF token')
            return
        
        csrf_token = csrf_match.group(1).decode('utf-8')
        
        print('📁 Testing Upload Functionality...')
        print(f'🔑 CSRF Token: {csrf_token[:20]}...')
        
        # Create a test file
        test_file_content = b'%PDF-1.7 fake pdf content for testing'
        
        # Test file upload with CSRF token
        response = client.post('/ca/documents/upload', data={
            'client_id': test_client.id,
            'category': 'GST',
            'description': 'Test document upload',
            'csrf_token': csrf_token,
            'file': (io.BytesIO(test_file_content), 'test.pdf', 'application/pdf')
        }, content_type='multipart/form-data')
        
        print(f'📤 Upload response status: {response.status_code}')
        
        if response.status_code == 302:
            print('✅ Upload successful - redirected as expected')
            location = response.headers.get('Location', '')
            if 'documents' in location:
                print('✅ Redirected to documents page correctly')
        elif response.status_code == 200:
            print('⚠️  Upload failed - showing form again')
            if b'error' in response.data.lower():
                print('❌ Error messages found in response')
            
            # Check for flash messages
            if b'danger' in response.data:
                print('❌ Danger messages found')
            if b'success' in response.data:
                print('✅ Success message found')
        else:
            print(f'❌ Unexpected response: {response.status_code}')
        
        # Test documents page
        response = client.get('/ca/documents')
        print(f'📄 Documents page status: {response.status_code}')

if __name__ == '__main__':
    test_upload()