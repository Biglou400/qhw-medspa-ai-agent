"""Consolidated API routes for QHW MEDSPA AI Agent"""
import os
import json
from flask import Blueprint, request, jsonify
from datetime import datetime, date
from src.database import db
from src.models.core_models import (
    Patient, Appointment, Communication, Medication,
    RefillRequest, Document, Payment, PatientForm,
    ProgressEntry, LabResult
)

api_bp = Blueprint('api', __name__)

# ─── AI ASSISTANT ───────────────────────────────────────────────────────────

@api_bp.route('/ai/chat', methods=['POST'])
def ai_chat():
    """AI assistant endpoint"""
    try:
        data = request.get_json()
        message = data.get('message', '')

        # Try OpenAI if available
        try:
            from openai import OpenAI
            client = OpenAI()
            response = client.chat.completions.create(
                model='gpt-4.1-mini',
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            'You are a helpful AI assistant for QHW MEDSPA, '
                            'a premier medical spa specializing in regenerative medicine. '
                            'Our tagline is "Look Good, Feel Good, Live Good." '
                            'You help patients and staff with questions about treatments, '
                            'appointments, wellness, and general health information. '
                            'Be professional, warm, and informative.'
                        )
                    },
                    {'role': 'user', 'content': message}
                ],
                max_tokens=500
            )
            reply = response.choices[0].message.content
        except Exception:
            # Fallback response
            reply = (
                'Thank you for contacting QHW MEDSPA! Our team is here to help you '
                '"Look Good, Feel Good, and Live Good." For immediate assistance, '
                'please call us at (801) 930-9381 or email QUINTESSENCEHW@GMAIL.COM.'
            )

        return jsonify({'success': True, 'response': reply})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ─── PATIENTS ────────────────────────────────────────────────────────────────

@api_bp.route('/patients', methods=['GET'])
def get_patients():
    patients = Patient.query.filter_by(is_active=True).all()
    return jsonify({'success': True, 'patients': [
        {
            'id': p.id, 'first_name': p.first_name, 'last_name': p.last_name,
            'email': p.email, 'phone': p.phone,
            'created_at': p.created_at.isoformat() if p.created_at else None
        } for p in patients
    ]})

@api_bp.route('/patients', methods=['POST'])
def create_patient():
    data = request.get_json()
    patient = Patient(
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        address=data.get('address', ''),
        medical_history=data.get('medical_history', ''),
        allergies=data.get('allergies', ''),
        current_medications=data.get('current_medications', ''),
        insurance_info=data.get('insurance_info', ''),
        emergency_contact=data.get('emergency_contact', ''),
        notes=data.get('notes', '')
    )
    db.session.add(patient)
    db.session.commit()
    return jsonify({'success': True, 'patient_id': patient.id, 'message': 'Patient created'})


# ─── APPOINTMENTS ─────────────────────────────────────────────────────────────

@api_bp.route('/appointments', methods=['GET'])
def get_appointments():
    appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    return jsonify({'success': True, 'appointments': [
        {
            'id': a.id, 'patient_name': a.patient_name,
            'appointment_type': a.appointment_type,
            'appointment_date': a.appointment_date.isoformat() if a.appointment_date else None,
            'status': a.status, 'provider': a.provider, 'notes': a.notes
        } for a in appointments
    ]})

@api_bp.route('/appointments', methods=['POST'])
def create_appointment():
    data = request.get_json()
    appt = Appointment(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        appointment_type=data.get('appointment_type', ''),
        appointment_date=datetime.fromisoformat(data['appointment_date']) if data.get('appointment_date') else None,
        duration_minutes=data.get('duration_minutes', 60),
        provider=data.get('provider', ''),
        notes=data.get('notes', ''),
        status='pending'
    )
    db.session.add(appt)
    db.session.commit()
    return jsonify({'success': True, 'appointment_id': appt.id, 'message': 'Appointment booked'})

@api_bp.route('/appointments/<int:appt_id>/status', methods=['PUT'])
def update_appointment_status(appt_id):
    appt = Appointment.query.get(appt_id)
    if not appt:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    data = request.get_json()
    appt.status = data.get('status', appt.status)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Status updated'})


# ─── COMMUNICATIONS / MESSAGES ───────────────────────────────────────────────

@api_bp.route('/communications', methods=['GET'])
def get_communications():
    comms = Communication.query.order_by(Communication.created_at.desc()).all()
    return jsonify({'success': True, 'communications': [
        {
            'id': c.id, 'patient_name': c.patient_name,
            'sender_role': c.sender_role, 'recipient_role': c.recipient_role,
            'subject': c.subject, 'message': c.message,
            'is_read': c.is_read, 'is_urgent': c.is_urgent,
            'reply_to_id': c.reply_to_id,
            'created_at': c.created_at.isoformat() if c.created_at else None
        } for c in comms
    ]})

@api_bp.route('/communications', methods=['POST'])
def create_communication():
    data = request.get_json()
    comm = Communication(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        sender_role=data.get('sender_role', 'patient'),
        recipient_role=data.get('recipient_role', 'staff'),
        subject=data.get('subject', ''),
        message=data.get('message', ''),
        is_urgent=data.get('is_urgent', False),
        reply_to_id=data.get('reply_to_id')
    )
    db.session.add(comm)
    db.session.commit()
    return jsonify({'success': True, 'message_id': comm.id, 'message': 'Message sent'})

@api_bp.route('/communications/<int:comm_id>/read', methods=['PUT'])
def mark_read(comm_id):
    comm = Communication.query.get(comm_id)
    if not comm:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    comm.is_read = True
    db.session.commit()
    return jsonify({'success': True})


# ─── DOCUMENTS ───────────────────────────────────────────────────────────────

@api_bp.route('/documents', methods=['GET'])
def get_documents():
    docs = Document.query.order_by(Document.uploaded_at.desc()).all()
    return jsonify({'success': True, 'documents': [
        {
            'id': d.id, 'patient_name': d.patient_name,
            'document_type': d.document_type, 'file_name': d.file_name,
            'status': d.status, 'notes': d.notes,
            'uploaded_at': d.uploaded_at.isoformat() if d.uploaded_at else None
        } for d in docs
    ]})

@api_bp.route('/documents', methods=['POST'])
def upload_document():
    data = request.get_json()
    doc = Document(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        document_type=data.get('document_type', 'other'),
        file_name=data.get('file_name', ''),
        file_path=data.get('file_path', ''),
        notes=data.get('notes', ''),
        status='pending'
    )
    db.session.add(doc)
    db.session.commit()
    return jsonify({'success': True, 'document_id': doc.id, 'message': 'Document uploaded'})

@api_bp.route('/documents/<int:doc_id>/status', methods=['PUT'])
def update_document_status(doc_id):
    doc = Document.query.get(doc_id)
    if not doc:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    data = request.get_json()
    doc.status = data.get('status', doc.status)
    doc.reviewed_by = data.get('reviewed_by', '')
    doc.reviewed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': 'Document status updated'})


# ─── REFILL REQUESTS ─────────────────────────────────────────────────────────

@api_bp.route('/refills', methods=['GET'])
def get_refills():
    refills = RefillRequest.query.order_by(RefillRequest.created_at.desc()).all()
    return jsonify({'success': True, 'refills': [
        {
            'id': r.id, 'patient_name': r.patient_name,
            'medication_name': r.medication_name, 'dosage': r.dosage,
            'reason': r.reason, 'status': r.status,
            'reviewed_by': r.reviewed_by, 'review_notes': r.review_notes,
            'created_at': r.created_at.isoformat() if r.created_at else None
        } for r in refills
    ]})

@api_bp.route('/refills', methods=['POST'])
def create_refill():
    data = request.get_json()
    refill = RefillRequest(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        medication_name=data.get('medication_name', ''),
        dosage=data.get('dosage', ''),
        reason=data.get('reason', ''),
        status='pending'
    )
    db.session.add(refill)
    db.session.commit()
    return jsonify({'success': True, 'refill_id': refill.id, 'message': 'Refill request submitted'})

@api_bp.route('/refills/<int:refill_id>/status', methods=['PUT'])
def update_refill_status(refill_id):
    refill = RefillRequest.query.get(refill_id)
    if not refill:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    data = request.get_json()
    refill.status = data.get('status', refill.status)
    refill.reviewed_by = data.get('reviewed_by', '')
    refill.review_notes = data.get('review_notes', '')
    refill.reviewed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': 'Refill status updated'})


# ─── PAYMENTS ────────────────────────────────────────────────────────────────

@api_bp.route('/payments', methods=['GET'])
def get_payments():
    payments = Payment.query.order_by(Payment.created_at.desc()).all()
    return jsonify({'success': True, 'payments': [
        {
            'id': p.id, 'patient_name': p.patient_name,
            'amount': p.amount, 'description': p.description,
            'status': p.status, 'payment_method': p.payment_method,
            'created_at': p.created_at.isoformat() if p.created_at else None
        } for p in payments
    ]})

@api_bp.route('/payments', methods=['POST'])
def create_payment():
    data = request.get_json()
    payment = Payment(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        amount=data.get('amount', 0),
        description=data.get('description', ''),
        payment_method=data.get('payment_method', 'card'),
        status='pending'
    )
    db.session.add(payment)
    db.session.commit()
    return jsonify({'success': True, 'payment_id': payment.id, 'message': 'Payment recorded'})


# ─── FORMS ───────────────────────────────────────────────────────────────────

@api_bp.route('/forms', methods=['GET'])
def get_forms():
    forms = PatientForm.query.order_by(PatientForm.submitted_at.desc()).all()
    return jsonify({'success': True, 'forms': [
        {
            'id': f.id, 'patient_name': f.patient_name,
            'form_type': f.form_type, 'status': f.status,
            'reviewed_by': f.reviewed_by,
            'submitted_at': f.submitted_at.isoformat() if f.submitted_at else None
        } for f in forms
    ]})

@api_bp.route('/forms', methods=['POST'])
def submit_form():
    data = request.get_json()
    form = PatientForm(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        form_type=data.get('form_type', 'intake'),
        form_data=json.dumps(data.get('form_data', {})),
        status='submitted'
    )
    db.session.add(form)
    db.session.commit()
    return jsonify({'success': True, 'form_id': form.id, 'message': 'Form submitted'})

@api_bp.route('/forms/<int:form_id>/status', methods=['PUT'])
def update_form_status(form_id):
    form = PatientForm.query.get(form_id)
    if not form:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    data = request.get_json()
    form.status = data.get('status', form.status)
    form.reviewed_by = data.get('reviewed_by', '')
    form.reviewed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': 'Form status updated'})


# ─── PROGRESS TRACKING ───────────────────────────────────────────────────────

@api_bp.route('/progress', methods=['GET'])
def get_progress():
    patient_id = request.args.get('patient_id')
    query = ProgressEntry.query
    if patient_id:
        query = query.filter_by(patient_id=patient_id)
    entries = query.order_by(ProgressEntry.entry_date.desc()).all()
    return jsonify({'success': True, 'entries': [
        {
            'id': e.id, 'patient_name': e.patient_name,
            'entry_date': e.entry_date.isoformat() if e.entry_date else None,
            'weight': e.weight, 'bmi': e.bmi,
            'blood_pressure_systolic': e.blood_pressure_systolic,
            'blood_pressure_diastolic': e.blood_pressure_diastolic,
            'heart_rate': e.heart_rate, 'glucose': e.glucose,
            'notes': e.notes
        } for e in entries
    ]})

@api_bp.route('/progress', methods=['POST'])
def add_progress():
    data = request.get_json()
    entry = ProgressEntry(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        entry_date=date.fromisoformat(data['entry_date']) if data.get('entry_date') else date.today(),
        weight=data.get('weight'),
        bmi=data.get('bmi'),
        blood_pressure_systolic=data.get('blood_pressure_systolic'),
        blood_pressure_diastolic=data.get('blood_pressure_diastolic'),
        heart_rate=data.get('heart_rate'),
        glucose=data.get('glucose'),
        notes=data.get('notes', ''),
        recorded_by=data.get('recorded_by', '')
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify({'success': True, 'entry_id': entry.id, 'message': 'Progress recorded'})


# ─── LAB RESULTS ─────────────────────────────────────────────────────────────

@api_bp.route('/labs', methods=['GET'])
def get_labs():
    patient_id = request.args.get('patient_id')
    query = LabResult.query
    if patient_id:
        query = query.filter_by(patient_id=patient_id)
    labs = query.order_by(LabResult.test_date.desc()).all()
    return jsonify({'success': True, 'labs': [
        {
            'id': l.id, 'patient_name': l.patient_name,
            'test_name': l.test_name,
            'test_date': l.test_date.isoformat() if l.test_date else None,
            'result_value': l.result_value, 'unit': l.unit,
            'normal_range': l.normal_range, 'is_abnormal': l.is_abnormal,
            'notes': l.notes, 'ordered_by': l.ordered_by
        } for l in labs
    ]})

@api_bp.route('/labs', methods=['POST'])
def add_lab():
    data = request.get_json()
    lab = LabResult(
        patient_id=data.get('patient_id'),
        patient_name=data.get('patient_name', ''),
        test_name=data.get('test_name', ''),
        test_date=date.fromisoformat(data['test_date']) if data.get('test_date') else date.today(),
        result_value=data.get('result_value', ''),
        unit=data.get('unit', ''),
        normal_range=data.get('normal_range', ''),
        is_abnormal=data.get('is_abnormal', False),
        notes=data.get('notes', ''),
        ordered_by=data.get('ordered_by', '')
    )
    db.session.add(lab)
    db.session.commit()
    return jsonify({'success': True, 'lab_id': lab.id, 'message': 'Lab result added'})


# ─── HEALTH LIBRARY ──────────────────────────────────────────────────────────

class HealthResource(db.Model):
    __tablename__ = 'health_resources'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255))
    category = db.Column(db.String(100))
    resource_type = db.Column(db.String(50))  # article, video, pdf, guide
    content = db.Column(db.Text)
    summary = db.Column(db.Text)
    tags = db.Column(db.String(500))
    is_published = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@api_bp.route('/health-library', methods=['GET'])
def get_health_library():
    resources = HealthResource.query.filter_by(is_published=True).order_by(HealthResource.created_at.desc()).all()
    return jsonify({'success': True, 'resources': [
        {
            'id': r.id, 'title': r.title, 'category': r.category,
            'resource_type': r.resource_type, 'summary': r.summary,
            'tags': r.tags, 'created_at': r.created_at.isoformat() if r.created_at else None
        } for r in resources
    ]})

@api_bp.route('/health-library', methods=['POST'])
def add_health_resource():
    data = request.get_json()
    resource = HealthResource(
        title=data.get('title', ''),
        category=data.get('category', ''),
        resource_type=data.get('resource_type', 'article'),
        content=data.get('content', ''),
        summary=data.get('summary', ''),
        tags=data.get('tags', ''),
        created_by=data.get('created_by', 'staff')
    )
    db.session.add(resource)
    db.session.commit()
    return jsonify({'success': True, 'resource_id': resource.id, 'message': 'Resource added'})


# ─── STATS / DASHBOARD ───────────────────────────────────────────────────────

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    try:
        return jsonify({
            'success': True,
            'stats': {
                'total_patients': Patient.query.filter_by(is_active=True).count(),
                'pending_appointments': Appointment.query.filter_by(status='pending').count(),
                'unread_messages': Communication.query.filter_by(is_read=False).count(),
                'pending_documents': Document.query.filter_by(status='pending').count(),
                'pending_refills': RefillRequest.query.filter_by(status='pending').count(),
                'pending_forms': PatientForm.query.filter_by(status='submitted').count(),
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
