# CA Document Portal

A production-ready web-based application for secure document sharing between Chartered Accountants (CA) and Business Owners.

## Features

### For Chartered Accountants
- Client management with detailed profiles
- Secure document upload and categorization (GST, ITR, Audit, Other)
- Dashboard with statistics and analytics
- Role-based access control
- Audit logging for all document activities

### For Clients
- Secure document viewing and downloading
- Personal dashboard with document statistics
- Mobile-responsive interface
- 24/7 access to documents

### Security Features
- Token-based authentication (JWT)
- Encrypted password storage
- File type and size validation
- Access logging and audit trails
- Role-based permissions
- Secure file handling

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: PostgreSQL (Neon)
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Authentication**: Flask-Login, JWT
- **File Handling**: Secure file upload with validation
- **Security**: Bcrypt password hashing, CSRF protection

## Project Structure

```
ca_by_flask/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # Database models
│   ├── forms/               # WTForms
│   │   ├── auth.py
│   │   └── ca.py
│   ├── routes/              # Blueprint routes
│   │   ├── main.py          # Main routes
│   │   ├── auth.py          # Authentication
│   │   ├── ca.py            # CA dashboard
│   │   ├── client.py        # Client dashboard
│   │   └── api.py           # API endpoints
│   └── utils/               # Utility functions
│       ├── file_handler.py  # File operations
│       └── decorators.py    # Custom decorators
├── templates/               # Jinja2 templates
│   ├── base.html
│   ├── index.html
│   ├── auth/
│   ├── ca/
│   └── client/
├── static/                  # Static files (CSS, JS, images)
├── uploads/                 # Uploaded files (created automatically)
├── .env                     # Environment variables
├── requirements.txt         # Python dependencies
├── run.py                   # Application runner
└── setup_db.py             # Database setup script
```

## Installation and Setup

### Prerequisites
- Python 3.8+
- PostgreSQL database (Neon recommended)

### 1. Clone and Install Dependencies

```bash
# Clone the repository
git clone <repository-url>
cd ca_by_flask

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file with the following:

```env
DATABASE_URL="postgresql://neondb_owner:npg_8hWoX6wfZKUp@ep-twilight-grass-aid3eqgy-pooler.c-4.us-east-1.aws.neon.tech/neondb?sslmode=require"
SECRET_KEY="your-super-secret-key-change-in-production"
JWT_SECRET_KEY="your-jwt-secret-key-change-in-production"
UPLOAD_FOLDER="uploads"
MAX_CONTENT_LENGTH=16777216
ALLOWED_EXTENSIONS={'pdf', 'png', 'jpg', 'jpeg'}
JWT_ACCESS_TOKEN_EXPIRES=3600
```

**Important**: Change the secret keys in production!

### 3. Database Setup

```bash
# Initialize database and create tables
python setup_db.py
```

This will create all necessary tables and create an admin user:
- Email: `admin@caportal.com`
- Password: `admin123`

### 4. Run the Application

```bash
python run.py
```

The application will be available at `http://localhost:5000`

## Usage

### For Chartered Accountants

1. **Login** using admin credentials or register a new CA account
2. **Add Clients** via the dashboard
3. **Upload Documents** categorized as GST, ITR, Audit, or Other
4. **Manage Documents** with full CRUD operations
5. **Monitor Activity** through audit logs

### For Clients

1. **Register** a client account or have CA create profile
2. **Login** to access personal dashboard
3. **View Documents** shared by your CA
4. **Download Files** securely with time-limited access

## API Endpoints

The application includes RESTful API endpoints:

- `POST /api/auth/login` - User authentication
- `GET /api/me` - Current user profile
- `GET /api/clients` - List clients (CA only)
- `POST /api/clients` - Create client (CA only)
- `GET /api/documents` - List documents (filtered by role)
- `GET /api/documents/{id}` - Get document details
- `GET /api/documents/{id}/download` - Download document

## Security Features

### Authentication & Authorization
- JWT-based authentication for API
- Session-based authentication for web
- Role-based access control (CA/CLIENT)
- Password hashing with Bcrypt

### File Security
- File type validation (PDF, JPG, PNG)
- File size limits (16MB default)
- Secure file storage with unique names
- Access logging for all file operations

### Data Protection
- CSRF protection on forms
- SQL injection prevention through ORM
- Input validation and sanitization
- Environment-based configuration

## Deployment

### Production Configuration

1. **Environment Variables**:
   - Set strong secret keys
   - Configure production database URL
   - Set appropriate file upload limits

2. **Web Server**:
   - Use Gunicorn or uWSGI
   - Configure reverse proxy (Nginx)
   - Enable SSL/TLS

3. **Database**:
   - Use connection pooling
   - Regular backups
   - Monitor performance

### Example Gunicorn Command

```bash
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please create an issue in the repository.

## Architecture Decisions

### Modular Structure
- Separated concerns with blueprints
- Clean architecture for scalability
- Easy to maintain and extend

### Security First
- Defense in depth approach
- Multiple layers of authentication
- Comprehensive audit logging

### Mobile Responsive
- Bootstrap 5 for responsive design
- Mobile-first approach
- Touch-friendly interface

### Database Design
- Normalized schema for data integrity
- Indexed columns for performance
- Foreign key constraints for consistency

## Future Enhancements

- Email notifications for document uploads
- Document sharing with expiration dates
- Advanced search and filtering
- Document preview functionality
- Bulk document operations
- Client portal customization
- Integration with accounting software
- Document versioning