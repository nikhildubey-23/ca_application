from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app import db
from app.models import Document, Client, DocumentAccessLog, User

from datetime import datetime

client_bp = Blueprint('client', __name__)

def client_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'CLIENT':
            flash('Access denied. Client privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@client_bp.route('/dashboard')
@login_required
@client_required
def dashboard():
    client = Client.query.filter_by(email=current_user.email, is_active=True).first()
    if not client:
        flash('Your account is not associated with any client. Please contact your CA to complete your setup.', 'warning')
        return render_template('client/setup_required.html', user=current_user)
    
    recent_documents = Document.query.filter_by(
        client_id=client.id, 
        is_active=True
    ).order_by(Document.created_at.desc()).limit(10).all()
    
    stats = {
        'total_documents': Document.query.filter_by(client_id=client.id, is_active=True).count(),
        'gst_docs': Document.query.filter_by(client_id=client.id, category='GST', is_active=True).count(),
        'itr_docs': Document.query.filter_by(client_id=client.id, category='ITR', is_active=True).count(),
        'audit_docs': Document.query.filter_by(client_id=client.id, category='AUDIT', is_active=True).count(),
        'other_docs': Document.query.filter_by(client_id=client.id, category='OTHER', is_active=True).count()
    }
    
    return render_template('client/dashboard.html', client=client, recent_documents=recent_documents, stats=stats)

@client_bp.route('/documents')
@login_required
@client_required
def documents():
    client = Client.query.filter_by(email=current_user.email, is_active=True).first()
    if not client:
        flash('Your account is not associated with any client. Please contact your CA to complete your setup.', 'warning')
        return render_template('client/setup_required.html', user=current_user)
    
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category', '')
    
    query = Document.query.filter_by(client_id=client.id, is_active=True)
    
    if category_filter:
        query = query.filter(Document.category == category_filter)
    
    documents = query.order_by(Document.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('client/documents.html', documents=documents, client=client, category_filter=category_filter)

@client_bp.route('/documents/<int:document_id>/download')
@login_required
@client_required
def download_document(document_id):
    client = Client.query.filter_by(email=current_user.email, is_active=True).first()
    if not client:
        flash('Your account is not associated with any client. Please contact your CA to complete your setup.', 'warning')
        return render_template('client/setup_required.html', user=current_user)
    
    document = Document.query.filter_by(
        id=document_id,
        client_id=client.id,
        is_active=True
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

@client_bp.route('/profile')
@login_required
@client_required
def profile():
    client = Client.query.filter_by(email=current_user.email, is_active=True).first()
    
    return render_template('client/profile.html', user=current_user, client=client)