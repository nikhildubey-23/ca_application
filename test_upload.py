#!/usr/bin/env python
import io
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
        
        # Login as CA user
        with client.session_transaction() as sess:
            sess['_user_id'] = ca_user.id
            sess['_fresh'] = True
        
        print('📁 Testing Upload Functionality...')
        
        # Create a test file
        test_file = (io.BytesIO(b'fake pdf content'), 'test.pdf', 'application/pdf')
        
        # Test file upload
        response = client.post('/ca/documents/upload', data={
            'client_id': test_client.id,
            'category': 'GST',
            'description': 'Test document upload',
            'file': (test_file, 'test.pdf', 'application/pdf')
        }, content_type='multipart/form-data')
        
        print('Upload response status:', response.status_code)
        
        if response.status_code == 302:
            print('✅ Upload successful - redirected as expected')
        elif response.status_code == 200:
            print('⚠️  Upload failed - showing form again')
            if b'error' in response.data:
                print('Error messages found in response')
        else:
            print(f'❌ Unexpected response: {response.status_code}')
        
        # Test documents page
        response = client.get('/ca/documents')
        print('Documents page status:', response.status_code)

if __name__ == '__main__':
    test_upload()