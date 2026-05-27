"""Patient Portal routes for patient-facing features"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from src.database import db
import os

patient_portal_bp = Blueprint('patient_portal', __name__)

# Document Upload Model
class PatientDocument(db.Model):
    __tablename__ = 'patient_documents'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    document_type = db.Column(db.String(100))  # medical_record, insurance, id, lab_result, etc.
    file_name = db.Column(db.String(255))
    file_path = db.Column(db.String(500))
    file_size = db.Column(db.Integer)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    reviewed_by = db.Column(db.String(100))
    reviewed_at = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='pending')  # pending, reviewed, approved

# Payment Model
class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50))  # card, cash, check, insurance
    payment_status = db.Column(db.String(50), default='pending')  # pending, completed, failed, refunded
    transaction_id = db.Column(db.String(100))
    description = db.Column(db.Text)
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)
    card_last_four = db.Column(db.String(4))
    
# Payment Method Model
class PaymentMethod(db.Model):
    __tablename__ = 'payment_methods'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    method_type = db.Column(db.String(50))  # card, bank_account
    card_last_four = db.Column(db.String(4))
    card_brand = db.Column(db.String(50))  # visa, mastercard, amex
    expiry_month = db.Column(db.Integer)
    expiry_year = db.Column(db.Integer)
    is_default = db.Column(db.Boolean, default=False)
    billing_address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Patient Form Model
class PatientForm(db.Model):
    __tablename__ = 'patient_forms'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    form_type = db.Column(db.String(100))  # intake, medical_history, consent, etc.
    form_data = db.Column(db.JSON)
    status = db.Column(db.String(50), default='draft')  # draft, submitted, reviewed
    submitted_at = db.Column(db.DateTime)
    reviewed_by = db.Column(db.String(100))
    reviewed_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)

# Message/Communication Model
class PatientMessage(db.Model):
    __tablename__ = 'patient_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    sender_type = db.Column(db.String(50))  # patient, staff, provider, medical_assistant
    sender_name = db.Column(db.String(100))
    recipient_type = db.Column(db.String(50))
    recipient_name = db.Column(db.String(100))
    subject = db.Column(db.String(255))
    message = db.Column(db.Text)
    is_read = db.Column(db.Boolean, default=False)
    priority = db.Column(db.String(50), default='normal')  # low, normal, high, urgent
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_at = db.Column(db.DateTime)

# Routes

@patient_portal_bp.route('/documents/upload', methods=['POST'])
def upload_document():
    """Upload patient document"""
    try:
        data = request.get_json()
        
        document = PatientDocument(
            patient_id=data['patient_id'],
            document_type=data['document_type'],
            file_name=data['file_name'],
            file_path=data.get('file_path', ''),
            file_size=data.get('file_size', 0),
            notes=data.get('notes', '')
        )
        
        db.session.add(document)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Document uploaded successfully',
            'document_id': document.id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/documents/patient/<int:patient_id>', methods=['GET'])
def get_patient_documents(patient_id):
    """Get all documents for a patient"""
    try:
        documents = PatientDocument.query.filter_by(patient_id=patient_id).order_by(PatientDocument.uploaded_at.desc()).all()
        
        return jsonify({
            'success': True,
            'documents': [{
                'id': doc.id,
                'document_type': doc.document_type,
                'file_name': doc.file_name,
                'file_size': doc.file_size,
                'uploaded_at': doc.uploaded_at.isoformat() if doc.uploaded_at else None,
                'status': doc.status,
                'notes': doc.notes
            } for doc in documents]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/payments', methods=['POST'])
def create_payment():
    """Process a payment"""
    try:
        data = request.get_json()
        
        payment = Payment(
            patient_id=data['patient_id'],
            amount=data['amount'],
            payment_method=data['payment_method'],
            description=data.get('description', ''),
            card_last_four=data.get('card_last_four', ''),
            payment_status='completed'  # In production, integrate with payment processor
        )
        
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Payment processed successfully',
            'payment_id': payment.id,
            'transaction_id': f'TXN-{payment.id}-{datetime.now().strftime("%Y%m%d")}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/payments/patient/<int:patient_id>', methods=['GET'])
def get_patient_payments(patient_id):
    """Get payment history for a patient"""
    try:
        payments = Payment.query.filter_by(patient_id=patient_id).order_by(Payment.payment_date.desc()).all()
        
        return jsonify({
            'success': True,
            'payments': [{
                'id': payment.id,
                'amount': payment.amount,
                'payment_method': payment.payment_method,
                'payment_status': payment.payment_status,
                'description': payment.description,
                'payment_date': payment.payment_date.isoformat() if payment.payment_date else None,
                'card_last_four': payment.card_last_four
            } for payment in payments]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/payment-methods', methods=['POST'])
def add_payment_method():
    """Add a payment method"""
    try:
        data = request.get_json()
        
        # If setting as default, unset other defaults
        if data.get('is_default'):
            PaymentMethod.query.filter_by(patient_id=data['patient_id']).update({'is_default': False})
        
        payment_method = PaymentMethod(
            patient_id=data['patient_id'],
            method_type=data['method_type'],
            card_last_four=data.get('card_last_four', ''),
            card_brand=data.get('card_brand', ''),
            expiry_month=data.get('expiry_month'),
            expiry_year=data.get('expiry_year'),
            is_default=data.get('is_default', False),
            billing_address=data.get('billing_address', '')
        )
        
        db.session.add(payment_method)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Payment method added successfully',
            'payment_method_id': payment_method.id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/payment-methods/patient/<int:patient_id>', methods=['GET'])
def get_payment_methods(patient_id):
    """Get all payment methods for a patient"""
    try:
        methods = PaymentMethod.query.filter_by(patient_id=patient_id).all()
        
        return jsonify({
            'success': True,
            'payment_methods': [{
                'id': method.id,
                'method_type': method.method_type,
                'card_last_four': method.card_last_four,
                'card_brand': method.card_brand,
                'expiry_month': method.expiry_month,
                'expiry_year': method.expiry_year,
                'is_default': method.is_default
            } for method in methods]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/forms', methods=['POST'])
def submit_form():
    """Submit a patient form"""
    try:
        data = request.get_json()
        
        form = PatientForm(
            patient_id=data['patient_id'],
            form_type=data['form_type'],
            form_data=data['form_data'],
            status='submitted',
            submitted_at=datetime.utcnow()
        )
        
        db.session.add(form)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Form submitted successfully',
            'form_id': form.id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/forms/patient/<int:patient_id>', methods=['GET'])
def get_patient_forms(patient_id):
    """Get all forms for a patient"""
    try:
        forms = PatientForm.query.filter_by(patient_id=patient_id).order_by(PatientForm.submitted_at.desc()).all()
        
        return jsonify({
            'success': True,
            'forms': [{
                'id': form.id,
                'form_type': form.form_type,
                'status': form.status,
                'submitted_at': form.submitted_at.isoformat() if form.submitted_at else None,
                'form_data': form.form_data
            } for form in forms]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/messages', methods=['POST'])
def send_message():
    """Send a message"""
    try:
        data = request.get_json()
        
        message = PatientMessage(
            patient_id=data['patient_id'],
            sender_type=data['sender_type'],
            sender_name=data['sender_name'],
            recipient_type=data['recipient_type'],
            recipient_name=data.get('recipient_name', ''),
            subject=data['subject'],
            message=data['message'],
            priority=data.get('priority', 'normal')
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Message sent successfully',
            'message_id': message.id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/messages/patient/<int:patient_id>', methods=['GET'])
def get_patient_messages(patient_id):
    """Get all messages for a patient"""
    try:
        messages = PatientMessage.query.filter_by(patient_id=patient_id).order_by(PatientMessage.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'messages': [{
                'id': msg.id,
                'sender_type': msg.sender_type,
                'sender_name': msg.sender_name,
                'recipient_type': msg.recipient_type,
                'subject': msg.subject,
                'message': msg.message,
                'is_read': msg.is_read,
                'priority': msg.priority,
                'created_at': msg.created_at.isoformat() if msg.created_at else None
            } for msg in messages]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@patient_portal_bp.route('/messages/<int:message_id>/read', methods=['PUT'])
def mark_message_read(message_id):
    """Mark a message as read"""
    try:
        message = PatientMessage.query.get(message_id)
        if not message:
            return jsonify({'success': False, 'error': 'Message not found'}), 404
        
        message.is_read = True
        message.read_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Message marked as read'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def init_patient_portal_routes(app, models):
    """Initialize patient portal routes with database models"""
    # Create tables
    with app.app_context():
        db.create_all()
    
    return patient_portal_bp

