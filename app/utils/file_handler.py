import os
import uuid
from werkzeug.utils import secure_filename

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

def get_file_extension(filename):
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

def get_mime_type(filename):
    """Simple MIME type detection based on file extension"""
    ext = get_file_extension(filename).lower()
    mime_types = {
        'pdf': 'application/pdf',
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg', 
        'png': 'image/png'
    }
    return mime_types.get(ext, 'application/octet-stream')

def generate_unique_filename(original_filename):
    ext = get_file_extension(original_filename)
    unique_id = str(uuid.uuid4())
    return f"{unique_id}.{ext}" if ext else unique_id

def save_file(file, upload_folder, allowed_extensions):
    if not file or not allowed_file(file.filename, allowed_extensions):
        return None
    
    filename = secure_filename(file.filename)
    unique_filename = generate_unique_filename(filename)
    file_path = os.path.join(upload_folder, unique_filename)
    
    try:
        # Ensure upload directory exists
        os.makedirs(upload_folder, exist_ok=True)
        
        file.save(file_path)
        
        file_size = os.path.getsize(file_path)
        if file_size > 16 * 1024 * 1024:  # 16MB limit
            os.remove(file_path)
            return None
        
        # Use simple MIME type detection based on extension
        file_type = get_mime_type(filename)
        if file_type not in ['application/pdf', 'image/jpeg', 'image/png']:
            os.remove(file_path)
            return None
        
        return unique_filename
    
    except Exception as e:
        print(f"File save error: {str(e)}")
        if os.path.exists(file_path):
            os.remove(file_path)
        return None

def delete_file(file_path):
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
    except Exception:
        pass
    return False

def validate_file_type(file_path):
    try:
        # Use simple MIME type detection based on extension
        mime_type = get_mime_type(os.path.basename(file_path))
        return mime_type in ['application/pdf', 'image/jpeg', 'image/png']
    except Exception:
        return False