"""Enhanced progress tracking models for patient treatment outcomes with templates and custom metrics"""
from datetime import datetime
from src.database import db

class ProgressTemplate(db.Model):
    """Templates for different types of progress tracking (weight loss, lab results, etc.)"""
    __tablename__ = 'progress_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))  # weight_loss, lab_results, medications, workouts, etc.
    metrics = db.Column(db.JSON)  # List of metric definitions
    is_active = db.Column(db.Boolean, default=True)
    is_default = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'metrics': self.metrics,
            'is_active': self.is_active,
            'is_default': self.is_default,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class CustomMetric(db.Model):
    """Custom metrics that can be tracked for patients"""
    __tablename__ = 'custom_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    display_name = db.Column(db.String(200), nullable=False)
    unit = db.Column(db.String(50))  # lbs, kg, mg/dL, mmHg, etc.
    data_type = db.Column(db.String(50))  # number, text, boolean, date, file
    category = db.Column(db.String(100))
    min_value = db.Column(db.Float)
    max_value = db.Column(db.Float)
    normal_range_min = db.Column(db.Float)
    normal_range_max = db.Column(db.Float)
    chart_type = db.Column(db.String(50))  # line, bar, area, scatter
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'unit': self.unit,
            'data_type': self.data_type,
            'category': self.category,
            'min_value': self.min_value,
            'max_value': self.max_value,
            'normal_range_min': self.normal_range_min,
            'normal_range_max': self.normal_range_max,
            'chart_type': self.chart_type,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class PatientProgressProfile(db.Model):
    """Patient's progress tracking profile with assigned templates and custom metrics"""
    __tablename__ = 'patient_progress_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    template_id = db.Column(db.Integer, db.ForeignKey('progress_templates.id'))
    custom_metrics = db.Column(db.JSON)  # List of custom metric IDs to track
    tracking_frequency = db.Column(db.String(50))  # daily, weekly, biweekly, monthly
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    goals = db.Column(db.JSON)  # Patient goals and targets
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'template_id': self.template_id,
            'custom_metrics': self.custom_metrics,
            'tracking_frequency': self.tracking_frequency,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'goals': self.goals,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ProgressEntry(db.Model):
    """Individual progress tracking entries with flexible metric data"""
    __tablename__ = 'progress_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    profile_id = db.Column(db.Integer, db.ForeignKey('patient_progress_profiles.id'))
    entry_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    metric_data = db.Column(db.JSON)  # Flexible storage for all metric values
    attachments = db.Column(db.JSON)  # Photos, lab reports, etc.
    patient_notes = db.Column(db.Text)
    provider_notes = db.Column(db.Text)
    mood_score = db.Column(db.Integer)  # 1-10
    energy_level = db.Column(db.Integer)  # 1-10
    recorded_by = db.Column(db.String(100))  # patient, staff, provider
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'profile_id': self.profile_id,
            'entry_date': self.entry_date.isoformat() if self.entry_date else None,
            'metric_data': self.metric_data,
            'attachments': self.attachments,
            'patient_notes': self.patient_notes,
            'provider_notes': self.provider_notes,
            'mood_score': self.mood_score,
            'energy_level': self.energy_level,
            'recorded_by': self.recorded_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class LabResult(db.Model):
    """Lab results tracking"""
    __tablename__ = 'lab_results'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    test_date = db.Column(db.Date, nullable=False)
    test_name = db.Column(db.String(200), nullable=False)
    test_category = db.Column(db.String(100))  # blood_work, hormones, metabolic, etc.
    results = db.Column(db.JSON)  # Detailed test results
    lab_provider = db.Column(db.String(200))
    ordering_provider = db.Column(db.String(200))
    report_file = db.Column(db.String(500))  # File path or URL
    notes = db.Column(db.Text)
    flagged_values = db.Column(db.JSON)  # Values outside normal range
    reviewed_by = db.Column(db.String(100))
    reviewed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'test_date': self.test_date.isoformat() if self.test_date else None,
            'test_name': self.test_name,
            'test_category': self.test_category,
            'results': self.results,
            'lab_provider': self.lab_provider,
            'ordering_provider': self.ordering_provider,
            'report_file': self.report_file,
            'notes': self.notes,
            'flagged_values': self.flagged_values,
            'reviewed_by': self.reviewed_by,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class WorkoutLog(db.Model):
    """Workout and exercise tracking"""
    __tablename__ = 'workout_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    workout_date = db.Column(db.DateTime, nullable=False)
    workout_type = db.Column(db.String(100))  # cardio, strength, flexibility, etc.
    duration_minutes = db.Column(db.Integer)
    calories_burned = db.Column(db.Integer)
    exercises = db.Column(db.JSON)  # List of exercises performed
    intensity_level = db.Column(db.String(50))  # low, moderate, high
    heart_rate_avg = db.Column(db.Integer)
    heart_rate_max = db.Column(db.Integer)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'workout_date': self.workout_date.isoformat() if self.workout_date else None,
            'workout_type': self.workout_type,
            'duration_minutes': self.duration_minutes,
            'calories_burned': self.calories_burned,
            'exercises': self.exercises,
            'intensity_level': self.intensity_level,
            'heart_rate_avg': self.heart_rate_avg,
            'heart_rate_max': self.heart_rate_max,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class MedicationLog(db.Model):
    """Medication adherence and tracking"""
    __tablename__ = 'medication_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medications.id'))
    medication_name = db.Column(db.String(200), nullable=False)
    dosage = db.Column(db.String(100))
    scheduled_time = db.Column(db.DateTime, nullable=False)
    taken_time = db.Column(db.DateTime)
    was_taken = db.Column(db.Boolean, default=False)
    side_effects = db.Column(db.Text)
    effectiveness_rating = db.Column(db.Integer)  # 1-10
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'medication_id': self.medication_id,
            'medication_name': self.medication_name,
            'dosage': self.dosage,
            'scheduled_time': self.scheduled_time.isoformat() if self.scheduled_time else None,
            'taken_time': self.taken_time.isoformat() if self.taken_time else None,
            'was_taken': self.was_taken,
            'side_effects': self.side_effects,
            'effectiveness_rating': self.effectiveness_rating,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Keep original models for backward compatibility
class ProgressRecord(db.Model):
    __tablename__ = 'progress_records'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    treatment_id = db.Column(db.Integer, db.ForeignKey('treatments.id'), nullable=False)
    record_date = db.Column(db.Date, nullable=False)
    measurements = db.Column(db.JSON)
    photos = db.Column(db.JSON)
    patient_notes = db.Column(db.Text)
    provider_notes = db.Column(db.Text)
    satisfaction_score = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'treatment_id': self.treatment_id,
            'record_date': self.record_date.isoformat() if self.record_date else None,
            'measurements': self.measurements,
            'photos': self.photos,
            'patient_notes': self.patient_notes,
            'provider_notes': self.provider_notes,
            'satisfaction_score': self.satisfaction_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Milestone(db.Model):
    __tablename__ = 'milestones'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    treatment_id = db.Column(db.Integer, db.ForeignKey('treatments.id'), nullable=False)
    milestone_type = db.Column(db.String(100), nullable=False)
    target_date = db.Column(db.Date)
    achieved_date = db.Column(db.Date)
    description = db.Column(db.Text)
    is_achieved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'treatment_id': self.treatment_id,
            'milestone_type': self.milestone_type,
            'target_date': self.target_date.isoformat() if self.target_date else None,
            'achieved_date': self.achieved_date.isoformat() if self.achieved_date else None,
            'description': self.description,
            'is_achieved': self.is_achieved,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ProgressReport(db.Model):
    __tablename__ = 'progress_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    treatment_id = db.Column(db.Integer, db.ForeignKey('treatments.id'), nullable=False)
    report_date = db.Column(db.Date, nullable=False)
    summary = db.Column(db.Text)
    ai_insights = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    overall_progress = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'treatment_id': self.treatment_id,
            'report_date': self.report_date.isoformat() if self.report_date else None,
            'summary': self.summary,
            'ai_insights': self.ai_insights,
            'recommendations': self.recommendations,
            'overall_progress': self.overall_progress,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

