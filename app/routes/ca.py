from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import Client, Document, DocumentAccessLog, User
from app.forms.ca import ClientForm, DocumentForm
from app.utils.file_handler import save_file, delete_file
from datetime import datetime
import os

ca_bp = Blueprint('ca', __name__)

def ca_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'CA':
            flash('Access denied. CA privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@ca_bp.route('/dashboard')
@login_required
@ca_required
def dashboard():
    clients = Client.query.filter_by(ca_id=current_user.id, is_active=True).all()
    recent_documents = Document.query.join(Client).filter(
        Client.ca_id == current_user.id,
        Document.is_active == True
    ).order_by(Document.created_at.desc()).limit(10).all()
    
    stats = {
        'total_clients': len(clients),
        'total_documents': Document.query.join(Client).filter(
            Client.ca_id == current_user.id,
            Document.is_active == True
        ).count(),
        'gst_docs': Document.query.join(Client).filter(
            Client.ca_id == current_user.id,
            Document.category == 'GST',
            Document.is_active == True
        ).count(),
        'itr_docs': Document.query.join(Client).filter(
            Client.ca_id == current_user.id,
            Document.category == 'ITR',
            Document.is_active == True
        ).count()
    }
    
    return render_template('ca/dashboard.html', clients=clients, recent_documents=recent_documents, stats=stats)

@ca_bp.route('/clients')
@login_required
@ca_required
def clients():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Client.query.filter_by(ca_id=current_user.id, is_active=True)
    
    if search:
        query = query.filter(
            (Client.name.ilike(f'%{search}%')) |
            (Client.email.ilike(f'%{search}%')) |
            (Client.business_name.ilike(f'%{search}%'))
        )
    
    clients = query.paginate(page=page, per_page=10, error_out=False)
    
    return render_template('ca/clients.html', clients=clients, search=search)

@ca_bp.route('/clients/new', methods=['GET', 'POST'])
@login_required
@ca_required
def new_client():
    form = ClientForm()
    if form.validate_on_submit():
        client = Client(
            ca_id=current_user.id,
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            business_name=form.business_name.data,
            gst_number=form.gst_number.data,
            pan_number=form.pan_number.data
        )
        
        db.session.add(client)
        db.session.commit()
        
        flash('Client created successfully!', 'success')
        return redirect(url_for('ca.clients'))
    
    return render_template('ca/new_client.html', form=form)

@ca_bp.route('/clients/<int:client_id>/edit', methods=['GET', 'POST'])
@login_required
@ca_required
def edit_client(client_id):
    client = Client.query.filter_by(id=client_id, ca_id=current_user.id).first_or_404()
    form = ClientForm(obj=client)
    
    if form.validate_on_submit():
        client.name = form.name.data
        client.email = form.email.data
        client.phone = form.phone.data
        client.business_name = form.business_name.data
        client.gst_number = form.gst_number.data
        client.pan_number = form.pan_number.data
        client.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Client updated successfully!', 'success')
        return redirect(url_for('ca.clients'))
    
    return render_template('ca/edit_client.html', form=form, client=client)

@ca_bp.route('/documents')
@login_required
@ca_required
def documents():
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category', '')
    client_filter = request.args.get('client', '')
    
    query = Document.query.join(Client).filter(
        Client.ca_id == current_user.id,
        Document.is_active == True
    )
    
    if category_filter:
        query = query.filter(Document.category == category_filter)
    
    if client_filter:
        query = query.filter(Client.id == client_filter)
    
    documents = query.order_by(Document.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    clients = Client.query.filter_by(ca_id=current_user.id, is_active=True).all()
    
    return render_template('ca/documents.html', documents=documents, clients=clients, 
                         category_filter=category_filter, client_filter=client_filter)

@ca_bp.route('/documents/upload', methods=['GET', 'POST'])
@login_required
@ca_required
def upload_document():
    form = DocumentForm()
    form.client_id.choices = [(c.id, f"{c.name} ({c.email})") for c in 
                              Client.query.filter_by(ca_id=current_user.id, is_active=True).all()]
    
    if request.method == 'POST' and form.validate():
        file = form.file.data
        if file:
            try:
                # Debug info
                print(f"Uploading file: {file.filename}")
                print(f"File size: {file.content_length}")
                print(f"Content type: {file.content_type}")
                
                # Simple validation
                if file.content_length > 16 * 1024 * 1024:  # 16MB
                    flash('File size exceeds 16MB limit.', 'danger')
                    return render_template('ca/upload_document.html', form=form)
                
                filename = save_file(file, current_app.config['UPLOAD_FOLDER'], current_app.config['ALLOWED_EXTENSIONS'])
                if filename:
                    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                    file_size = os.path.getsize(file_path)
                    
                    document = Document(
                        client_id=form.client_id.data,
                        filename=filename,
                        original_filename=file.filename,
                        file_path=file_path,
                        file_size=file_size,
                        file_type=file.content_type,
                        category=form.category.data,
                        description=form.description.data,
                        uploaded_by=current_user.id
                    )
                    
                    db.session.add(document)
                    db.session.flush()  # Get the document ID
                    
                    access_log = DocumentAccessLog(
                        document_id=document.id,
                        accessed_by=current_user.id,
                        access_type='UPLOAD',
                        ip_address=request.remote_addr,
                        user_agent=request.headers.get('User-Agent')
                    )
                    db.session.add(access_log)
                    db.session.commit()
                    
                    flash('Document uploaded successfully!', 'success')
                    return redirect(url_for('ca.documents'))
                else:
                    flash('Failed to upload document - file validation failed.', 'danger')
            except Exception as e:
                print(f"Upload error: {str(e)}")
                db.session.rollback()
                flash(f'Upload failed: {str(e)}', 'danger')
        else:
            flash('No file selected.', 'warning')
    
    if form.errors:
        print(f"Form errors: {form.errors}")
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'danger')
    
    return render_template('ca/upload_document.html', form=form)

@ca_bp.route('/documents/<int:document_id>/download')
@login_required
@ca_required
def download_document(document_id):
    document = Document.query.join(Client).filter(
        Document.id == document_id,
        Client.ca_id == current_user.id,
        Document.is_active == True
    ).first_or_404()
    
    access_log = DocumentAccessLog(
        document_id=document.id,
        accessed_by=current_user.id,
        access_type='DOWNLOAD',
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    db.session.add(access_log)
    db.session.commit()
    
    return send_file(document.file_path, as_attachment=True, download_name=document.original_filename)

@ca_bp.route('/clients/<int:client_id>/delete', methods=['POST'])
@login_required
@ca_required
def delete_client(client_id):
    client = Client.query.filter_by(id=client_id, ca_id=current_user.id).first_or_404()
    client.is_active = False
    db.session.commit()
    flash('Client deleted successfully!', 'success')
    return redirect(url_for('ca.clients'))

@ca_bp.route('/documents/<int:document_id>/delete', methods=['POST'])
@login_required
@ca_required
def delete_document(document_id):
    document = Document.query.join(Client).filter(
        Document.id == document_id,
        Client.ca_id == current_user.id,
        Document.is_active == True
    ).first_or_404()
    
    document.is_active = False
    db.session.commit()
    flash('Document deleted successfully!', 'success')
    return redirect(url_for('ca.documents'))