"""User Management routes for QHW MEDSPA"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from src.database import db
from src.models.core_models import SystemUser
from werkzeug.security import generate_password_hash

user_management_bp = Blueprint('user_management', __name__)

DEFAULT_PERMISSIONS = {
    'admin': ['manage_users','manage_roles','view_all_patients','edit_all_patients','manage_appointments','manage_documents','manage_payments','view_reports','manage_settings','approve_refills','send_messages'],
    'physician': ['view_all_patients','edit_all_patients','view_appointments','approve_refills','view_documents','send_messages','view_lab_results','prescribe_medications','approve_forms','view_reports'],
    'clinician': ['view_assigned_patients','edit_assigned_patients','view_appointments','view_documents','send_messages','view_lab_results','request_refills','view_forms'],
    'staff': ['view_appointments','manage_appointments','view_documents','send_messages','process_payments','view_forms','basic_patient_info'],
    'patient': ['view_own_data','book_appointments','upload_documents','send_messages','make_payments','submit_forms','view_own_progress','request_refills']
}

@user_management_bp.route('', methods=['GET'])
def get_all_users():
    users = SystemUser.query.all()
    return jsonify({'success': True, 'users': [
        {
            'id': u.id, 'username': u.username, 'email': u.email,
            'first_name': u.first_name, 'last_name': u.last_name,
            'phone': u.phone, 'role': u.role, 'is_active': u.is_active,
            'employee_id': u.employee_id, 'department': u.department,
            'title': u.title, 'license_number': u.license_number,
            'created_at': u.created_at.isoformat() if u.created_at else None,
            'last_login': u.last_login.isoformat() if u.last_login else None
        } for u in users
    ]})

@user_management_bp.route('', methods=['POST'])
def create_user():
    data = request.get_json()
    if SystemUser.query.filter_by(username=data['username']).first():
        return jsonify({'success': False, 'error': 'Username already exists'}), 400
    if SystemUser.query.filter_by(email=data['email']).first():
        return jsonify({'success': False, 'error': 'Email already exists'}), 400
    user = SystemUser(
        username=data['username'], email=data['email'],
        password_hash=generate_password_hash(data['password']),
        first_name=data.get('first_name',''), last_name=data.get('last_name',''),
        phone=data.get('phone',''), role=data['role'],
        employee_id=data.get('employee_id',''), department=data.get('department',''),
        title=data.get('title',''), license_number=data.get('license_number','')
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'success': True, 'message': 'User created successfully', 'user_id': user.id})

@user_management_bp.route('/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = SystemUser.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    data = request.get_json()
    for field in ['email','first_name','last_name','phone','role','employee_id','department','title','license_number']:
        if field in data:
            setattr(user, field, data[field])
    if 'is_active' in data:
        user.is_active = data['is_active']
    if data.get('password'):
        user.password_hash = generate_password_hash(data['password'])
    db.session.commit()
    return jsonify({'success': True, 'message': 'User updated successfully'})

@user_management_bp.route('/<int:user_id>', methods=['DELETE'])
def deactivate_user(user_id):
    user = SystemUser.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    user.is_active = False
    db.session.commit()
    return jsonify({'success': True, 'message': 'User deactivated'})

@user_management_bp.route('/<int:user_id>/activate', methods=['PUT'])
def activate_user(user_id):
    user = SystemUser.query.get(user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    user.is_active = True
    db.session.commit()
    return jsonify({'success': True, 'message': 'User activated'})

@user_management_bp.route('/roles', methods=['GET'])
def get_roles():
    return jsonify({'success': True, 'roles': [
        {'name': 'admin', 'display_name': 'Administrator', 'description': 'Full system access and user management'},
        {'name': 'physician', 'display_name': 'Physician/Doctor', 'description': 'Medical provider with full patient access'},
        {'name': 'clinician', 'display_name': 'Clinician/Nurse', 'description': 'Clinical staff with assigned patient access'},
        {'name': 'staff', 'display_name': 'Office Staff', 'description': 'Administrative and front desk staff'},
        {'name': 'patient', 'display_name': 'Patient', 'description': 'Patient portal access only'}
    ]})

@user_management_bp.route('/roles/<role>/permissions', methods=['GET'])
def get_role_permissions(role):
    return jsonify({'success': True, 'role': role, 'permissions': DEFAULT_PERMISSIONS.get(role, [])})

def init_user_management_routes(app, models):
    with app.app_context():
        db.create_all()
    return user_management_bp
