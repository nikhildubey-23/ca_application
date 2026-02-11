from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Client, Document, DocumentAccessLog
from app.utils.decorators import role_required
from datetime import datetime

api_bp = Blueprint('api', __name__)

@api_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

@api_bp.route('/clients', methods=['GET'])
@jwt_required()
@role_required('CA')
def get_clients():
    current_user_id = get_jwt_identity()
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Client.query.filter_by(ca_id=current_user_id, is_active=True)
    
    if search:
        query = query.filter(
            (Client.name.ilike(f'%{search}%')) |
            (Client.email.ilike(f'%{search}%'))
        )
    
    clients = query.paginate(page=page, per_page=20, error_out=False)
    
    return jsonify({
        'clients': [client.to_dict() for client in clients.items],
        'total': clients.total,
        'pages': clients.pages,
        'current_page': page
    }), 200

@api_bp.route('/clients', methods=['POST'])
@jwt_required()
@role_required('CA')
def create_client():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    required_fields = ['name', 'email']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error': f'{field} is required'}), 400
    
    existing_client = Client.query.filter_by(email=data['email'], ca_id=current_user_id).first()
    if existing_client:
        return jsonify({'error': 'Client with this email already exists'}), 400
    
    client = Client(
        ca_id=current_user_id,
        name=data['name'],
        email=data['email'],
        phone=data.get('phone', ''),
        business_name=data.get('business_name', ''),
        gst_number=data.get('gst_number', ''),
        pan_number=data.get('pan_number', '')
    )
    
    db.session.add(client)
    db.session.commit()
    
    return jsonify({'client': client.to_dict()}), 201

@api_bp.route('/documents', methods=['GET'])
@jwt_required()
def get_documents():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    page = request.args.get('page', 1, type=int)
    category_filter = request.args.get('category', '')
    client_filter = request.args.get('client', '', type=int)
    
    if user.role == 'CA':
        query = Document.query.join(Client).filter(
            Client.ca_id == current_user_id,
            Document.is_active == True
        )
    else:
        client = Client.query.filter_by(email=user.email, is_active=True).first()
        if not client:
            return jsonify({'error': 'No client associated with this user'}), 404
        query = Document.query.filter_by(client_id=client.id, is_active=True)
    
    if category_filter:
        query = query.filter(Document.category == category_filter)
    
    if client_filter and user.role == 'CA':
        query = query.filter(Client.id == client_filter)
    
    documents = query.order_by(Document.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    return jsonify({
        'documents': [doc.to_dict() for doc in documents.items],
        'total': documents.total,
        'pages': documents.pages,
        'current_page': page
    }), 200

@api_bp.route('/documents/<int:document_id>', methods=['GET'])
@jwt_required()
def get_document(document_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.role == 'CA':
        document = Document.query.join(Client).filter(
            Document.id == document_id,
            Client.ca_id == current_user_id,
            Document.is_active == True
        ).first()
    else:
        client = Client.query.filter_by(email=user.email, is_active=True).first()
        if not client:
            return jsonify({'error': 'No client associated with this user'}), 404
        document = Document.query.filter_by(
            id=document_id,
            client_id=client.id,
            is_active=True
        ).first()
    
    if not document:
        return jsonify({'error': 'Document not found'}), 404
    
    access_log = DocumentAccessLog(
        document_id=document.id,
        accessed_by=current_user_id,
        access_type='VIEW',
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    db.session.add(access_log)
    db.session.commit()
    
    return jsonify({'document': document.to_dict()}), 200

@api_bp.route('/documents/<int:document_id>/download', methods=['GET'])
@jwt_required()
def download_document(document_id):
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.role == 'CA':
        document = Document.query.join(Client).filter(
            Document.id == document_id,
            Client.ca_id == current_user_id,
            Document.is_active == True
        ).first()
    else:
        client = Client.query.filter_by(email=user.email, is_active=True).first()
        if not client:
            return jsonify({'error': 'No client associated with this user'}), 404
        document = Document.query.filter_by(
            id=document_id,
            client_id=client.id,
            is_active=True
        ).first()
    
    if not document:
        return jsonify({'error': 'Document not found'}), 404
    
    access_log = DocumentAccessLog(
        document_id=document.id,
        accessed_by=current_user_id,
        access_type='DOWNLOAD',
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    db.session.add(access_log)
    db.session.commit()
    
    return send_file(document.file_path, as_attachment=True, download_name=document.original_filename)