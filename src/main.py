"""QHW MEDSPA AI Agent - Main Application"""
import os
from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime
from src.database import db

# Import models
from src.models.core_models import (
    User, Patient, Appointment, Treatment, Communication,
    Medication, RefillRequest, Document, Payment, PatientForm,
    ProgressEntry, LabResult, SystemUser
)

# Import routes
from src.routes.web_interface import web_bp
from src.routes.api_routes import api_bp
from src.routes.user_management import user_management_bp

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    CORS(app)

    # Configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'qhw-medspa-secret-key-2024')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(basedir, "../qhw_medspa.db")}'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
    app.config['UPLOAD_FOLDER'] = os.path.join(basedir, '../uploads')

    # Initialize database
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(user_management_bp, url_prefix='/api/users')

    # Health check
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'QHW MEDSPA AI Agent',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '2.0.0'
        })

    # Root endpoint
    @app.route('/')
    def root():
        return jsonify({
            'message': 'QHW MEDSPA AI Agent API',
            'version': '2.0.0',
            'interfaces': {
                'patient_portal': '/patient-portal',
                'staff_admin': '/staff-admin',
                'admin_users': '/admin/users',
                'dashboard': '/dashboard'
            }
        })

    # Create all tables
    with app.app_context():
        db.create_all()
        print("✅ Database tables created")

    return app


app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
