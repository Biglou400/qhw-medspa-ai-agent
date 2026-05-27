"""Enhanced progress tracking routes with templates, custom metrics, and data visualization"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_
import json

progress_enhanced_bp = Blueprint('progress_enhanced', __name__)

# Import will be done in main.py after db initialization
db = None
ProgressTemplate = None
CustomMetric = None
PatientProgressProfile = None
ProgressEntry = None
LabResult = None
WorkoutLog = None
MedicationLog = None

def init_progress_enhanced_routes(database, models):
    """Initialize routes with database and models"""
    global db, ProgressTemplate, CustomMetric, PatientProgressProfile, ProgressEntry
    global LabResult, WorkoutLog, MedicationLog
    db = database
    ProgressTemplate = models['ProgressTemplate']
    CustomMetric = models['CustomMetric']
    PatientProgressProfile = models['PatientProgressProfile']
    ProgressEntry = models['ProgressEntry']
    LabResult = models['LabResult']
    WorkoutLog = models['WorkoutLog']
    MedicationLog = models['MedicationLog']

# ============================================================================
# PROGRESS TEMPLATES
# ============================================================================

@progress_enhanced_bp.route('/templates', methods=['GET'])
def get_templates():
    """Get all progress templates"""
    try:
        category = request.args.get('category')
        is_active = request.args.get('is_active', 'true').lower() == 'true'
        
        query = ProgressTemplate.query
        if category:
            query = query.filter_by(category=category)
        if is_active:
            query = query.filter_by(is_active=True)
        
        templates = query.order_by(ProgressTemplate.name).all()
        return jsonify({
            'success': True,
            'templates': [t.to_dict() for t in templates]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/templates', methods=['POST'])
def create_template():
    """Create a new progress template"""
    try:
        data = request.json
        template = ProgressTemplate(
            name=data['name'],
            description=data.get('description'),
            category=data.get('category'),
            metrics=data.get('metrics', []),
            is_default=data.get('is_default', False),
            created_by=data.get('created_by')
        )
        db.session.add(template)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Template created successfully',
            'template': template.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/templates/<int:template_id>', methods=['GET'])
def get_template(template_id):
    """Get a specific template"""
    try:
        template = ProgressTemplate.query.get(template_id)
        if not template:
            return jsonify({'success': False, 'error': 'Template not found'}), 404
        return jsonify({
            'success': True,
            'template': template.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/templates/<int:template_id>', methods=['PUT'])
def update_template(template_id):
    """Update a template"""
    try:
        template = ProgressTemplate.query.get(template_id)
        if not template:
            return jsonify({'success': False, 'error': 'Template not found'}), 404
        
        data = request.json
        if 'name' in data:
            template.name = data['name']
        if 'description' in data:
            template.description = data['description']
        if 'category' in data:
            template.category = data['category']
        if 'metrics' in data:
            template.metrics = data['metrics']
        if 'is_active' in data:
            template.is_active = data['is_active']
        if 'is_default' in data:
            template.is_default = data['is_default']
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Template updated successfully',
            'template': template.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/templates/<int:template_id>', methods=['DELETE'])
def delete_template(template_id):
    """Delete a template (soft delete by setting is_active=False)"""
    try:
        template = ProgressTemplate.query.get(template_id)
        if not template:
            return jsonify({'success': False, 'error': 'Template not found'}), 404
        
        template.is_active = False
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Template deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# CUSTOM METRICS
# ============================================================================

@progress_enhanced_bp.route('/metrics', methods=['GET'])
def get_metrics():
    """Get all custom metrics"""
    try:
        category = request.args.get('category')
        is_active = request.args.get('is_active', 'true').lower() == 'true'
        
        query = CustomMetric.query
        if category:
            query = query.filter_by(category=category)
        if is_active:
            query = query.filter_by(is_active=True)
        
        metrics = query.order_by(CustomMetric.display_name).all()
        return jsonify({
            'success': True,
            'metrics': [m.to_dict() for m in metrics]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/metrics', methods=['POST'])
def create_metric():
    """Create a new custom metric"""
    try:
        data = request.json
        metric = CustomMetric(
            name=data['name'],
            display_name=data['display_name'],
            unit=data.get('unit'),
            data_type=data.get('data_type', 'number'),
            category=data.get('category'),
            min_value=data.get('min_value'),
            max_value=data.get('max_value'),
            normal_range_min=data.get('normal_range_min'),
            normal_range_max=data.get('normal_range_max'),
            chart_type=data.get('chart_type', 'line')
        )
        db.session.add(metric)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Metric created successfully',
            'metric': metric.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# PATIENT PROGRESS PROFILES
# ============================================================================

@progress_enhanced_bp.route('/profiles/patient/<int:patient_id>', methods=['GET'])
def get_patient_profiles(patient_id):
    """Get all progress profiles for a patient"""
    try:
        profiles = PatientProgressProfile.query.filter_by(
            patient_id=patient_id
        ).order_by(PatientProgressProfile.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'profiles': [p.to_dict() for p in profiles]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/profiles', methods=['POST'])
def create_profile():
    """Create a new patient progress profile"""
    try:
        data = request.json
        profile = PatientProgressProfile(
            patient_id=data['patient_id'],
            template_id=data.get('template_id'),
            custom_metrics=data.get('custom_metrics', []),
            tracking_frequency=data.get('tracking_frequency', 'weekly'),
            start_date=datetime.fromisoformat(data['start_date']) if data.get('start_date') else None,
            end_date=datetime.fromisoformat(data['end_date']) if data.get('end_date') else None,
            goals=data.get('goals', {})
        )
        db.session.add(profile)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Profile created successfully',
            'profile': profile.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/profiles/<int:profile_id>', methods=['PUT'])
def update_profile(profile_id):
    """Update a patient progress profile"""
    try:
        profile = PatientProgressProfile.query.get(profile_id)
        if not profile:
            return jsonify({'success': False, 'error': 'Profile not found'}), 404
        
        data = request.json
        if 'template_id' in data:
            profile.template_id = data['template_id']
        if 'custom_metrics' in data:
            profile.custom_metrics = data['custom_metrics']
        if 'tracking_frequency' in data:
            profile.tracking_frequency = data['tracking_frequency']
        if 'goals' in data:
            profile.goals = data['goals']
        if 'is_active' in data:
            profile.is_active = data['is_active']
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'profile': profile.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# PROGRESS ENTRIES
# ============================================================================

@progress_enhanced_bp.route('/entries/patient/<int:patient_id>', methods=['GET'])
def get_patient_entries(patient_id):
    """Get progress entries for a patient"""
    try:
        profile_id = request.args.get('profile_id', type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        limit = request.args.get('limit', 100, type=int)
        
        query = ProgressEntry.query.filter_by(patient_id=patient_id)
        
        if profile_id:
            query = query.filter_by(profile_id=profile_id)
        if start_date:
            query = query.filter(ProgressEntry.entry_date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(ProgressEntry.entry_date <= datetime.fromisoformat(end_date))
        
        entries = query.order_by(ProgressEntry.entry_date.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'entries': [e.to_dict() for e in entries]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/entries', methods=['POST'])
def create_entry():
    """Create a new progress entry"""
    try:
        data = request.json
        entry = ProgressEntry(
            patient_id=data['patient_id'],
            profile_id=data.get('profile_id'),
            entry_date=datetime.fromisoformat(data.get('entry_date', datetime.utcnow().isoformat())),
            metric_data=data.get('metric_data', {}),
            attachments=data.get('attachments', []),
            patient_notes=data.get('patient_notes'),
            provider_notes=data.get('provider_notes'),
            mood_score=data.get('mood_score'),
            energy_level=data.get('energy_level'),
            recorded_by=data.get('recorded_by', 'patient')
        )
        db.session.add(entry)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Entry created successfully',
            'entry': entry.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/entries/<int:entry_id>', methods=['PUT'])
def update_entry(entry_id):
    """Update a progress entry"""
    try:
        entry = ProgressEntry.query.get(entry_id)
        if not entry:
            return jsonify({'success': False, 'error': 'Entry not found'}), 404
        
        data = request.json
        if 'metric_data' in data:
            entry.metric_data = data['metric_data']
        if 'attachments' in data:
            entry.attachments = data['attachments']
        if 'patient_notes' in data:
            entry.patient_notes = data['patient_notes']
        if 'provider_notes' in data:
            entry.provider_notes = data['provider_notes']
        if 'mood_score' in data:
            entry.mood_score = data['mood_score']
        if 'energy_level' in data:
            entry.energy_level = data['energy_level']
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Entry updated successfully',
            'entry': entry.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# LAB RESULTS
# ============================================================================

@progress_enhanced_bp.route('/labs/patient/<int:patient_id>', methods=['GET'])
def get_patient_labs(patient_id):
    """Get lab results for a patient"""
    try:
        category = request.args.get('category')
        limit = request.args.get('limit', 50, type=int)
        
        query = LabResult.query.filter_by(patient_id=patient_id)
        if category:
            query = query.filter_by(test_category=category)
        
        labs = query.order_by(LabResult.test_date.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'labs': [l.to_dict() for l in labs]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/labs', methods=['POST'])
def create_lab_result():
    """Create a new lab result"""
    try:
        data = request.json
        lab = LabResult(
            patient_id=data['patient_id'],
            test_date=datetime.fromisoformat(data['test_date']).date(),
            test_name=data['test_name'],
            test_category=data.get('test_category'),
            results=data.get('results', {}),
            lab_provider=data.get('lab_provider'),
            ordering_provider=data.get('ordering_provider'),
            report_file=data.get('report_file'),
            notes=data.get('notes'),
            flagged_values=data.get('flagged_values', [])
        )
        db.session.add(lab)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Lab result created successfully',
            'lab': lab.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# WORKOUT LOGS
# ============================================================================

@progress_enhanced_bp.route('/workouts/patient/<int:patient_id>', methods=['GET'])
def get_patient_workouts(patient_id):
    """Get workout logs for a patient"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        workout_type = request.args.get('workout_type')
        limit = request.args.get('limit', 100, type=int)
        
        query = WorkoutLog.query.filter_by(patient_id=patient_id)
        
        if start_date:
            query = query.filter(WorkoutLog.workout_date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(WorkoutLog.workout_date <= datetime.fromisoformat(end_date))
        if workout_type:
            query = query.filter_by(workout_type=workout_type)
        
        workouts = query.order_by(WorkoutLog.workout_date.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'workouts': [w.to_dict() for w in workouts]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/workouts', methods=['POST'])
def create_workout():
    """Create a new workout log"""
    try:
        data = request.json
        workout = WorkoutLog(
            patient_id=data['patient_id'],
            workout_date=datetime.fromisoformat(data.get('workout_date', datetime.utcnow().isoformat())),
            workout_type=data.get('workout_type'),
            duration_minutes=data.get('duration_minutes'),
            calories_burned=data.get('calories_burned'),
            exercises=data.get('exercises', []),
            intensity_level=data.get('intensity_level'),
            heart_rate_avg=data.get('heart_rate_avg'),
            heart_rate_max=data.get('heart_rate_max'),
            notes=data.get('notes')
        )
        db.session.add(workout)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Workout logged successfully',
            'workout': workout.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# MEDICATION LOGS
# ============================================================================

@progress_enhanced_bp.route('/medication-logs/patient/<int:patient_id>', methods=['GET'])
def get_patient_medication_logs(patient_id):
    """Get medication logs for a patient"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        medication_id = request.args.get('medication_id', type=int)
        limit = request.args.get('limit', 100, type=int)
        
        query = MedicationLog.query.filter_by(patient_id=patient_id)
        
        if start_date:
            query = query.filter(MedicationLog.scheduled_time >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(MedicationLog.scheduled_time <= datetime.fromisoformat(end_date))
        if medication_id:
            query = query.filter_by(medication_id=medication_id)
        
        logs = query.order_by(MedicationLog.scheduled_time.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'logs': [l.to_dict() for l in logs]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/medication-logs', methods=['POST'])
def create_medication_log():
    """Create a new medication log"""
    try:
        data = request.json
        log = MedicationLog(
            patient_id=data['patient_id'],
            medication_id=data.get('medication_id'),
            medication_name=data['medication_name'],
            dosage=data.get('dosage'),
            scheduled_time=datetime.fromisoformat(data['scheduled_time']),
            taken_time=datetime.fromisoformat(data['taken_time']) if data.get('taken_time') else None,
            was_taken=data.get('was_taken', False),
            side_effects=data.get('side_effects'),
            effectiveness_rating=data.get('effectiveness_rating'),
            notes=data.get('notes')
        )
        db.session.add(log)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Medication log created successfully',
            'log': log.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# CHART DATA GENERATION
# ============================================================================

@progress_enhanced_bp.route('/charts/patient/<int:patient_id>/metric/<string:metric_name>', methods=['GET'])
def get_metric_chart_data(patient_id, metric_name):
    """Get chart data for a specific metric"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        profile_id = request.args.get('profile_id', type=int)
        
        query = ProgressEntry.query.filter_by(patient_id=patient_id)
        
        if profile_id:
            query = query.filter_by(profile_id=profile_id)
        if start_date:
            query = query.filter(ProgressEntry.entry_date >= datetime.fromisoformat(start_date))
        if end_date:
            query = query.filter(ProgressEntry.entry_date <= datetime.fromisoformat(end_date))
        
        entries = query.order_by(ProgressEntry.entry_date).all()
        
        # Extract metric data
        chart_data = []
        for entry in entries:
            if entry.metric_data and metric_name in entry.metric_data:
                chart_data.append({
                    'date': entry.entry_date.isoformat(),
                    'value': entry.metric_data[metric_name],
                    'entry_id': entry.id
                })
        
        return jsonify({
            'success': True,
            'metric_name': metric_name,
            'data': chart_data
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@progress_enhanced_bp.route('/charts/patient/<int:patient_id>/summary', methods=['GET'])
def get_patient_progress_summary(patient_id):
    """Get comprehensive progress summary with multiple metrics"""
    try:
        profile_id = request.args.get('profile_id', type=int)
        days = request.args.get('days', 30, type=int)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        query = ProgressEntry.query.filter(
            ProgressEntry.patient_id == patient_id,
            ProgressEntry.entry_date >= start_date
        )
        
        if profile_id:
            query = query.filter_by(profile_id=profile_id)
        
        entries = query.order_by(ProgressEntry.entry_date).all()
        
        # Aggregate all metrics
        all_metrics = {}
        for entry in entries:
            if entry.metric_data:
                for metric_name, value in entry.metric_data.items():
                    if metric_name not in all_metrics:
                        all_metrics[metric_name] = []
                    all_metrics[metric_name].append({
                        'date': entry.entry_date.isoformat(),
                        'value': value
                    })
        
        return jsonify({
            'success': True,
            'patient_id': patient_id,
            'period_days': days,
            'total_entries': len(entries),
            'metrics': all_metrics
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

