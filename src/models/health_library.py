"""QHW Health Library models for educational resources and content management"""
from datetime import datetime
from src.database import db

class HealthCategory(db.Model):
    """Categories for organizing health library content"""
    __tablename__ = 'health_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True)
    slug = db.Column(db.String(200), nullable=False, unique=True)
    description = db.Column(db.Text)
    parent_id = db.Column(db.Integer, db.ForeignKey('health_categories.id'))
    icon = db.Column(db.String(100))
    color = db.Column(db.String(50))
    display_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'parent_id': self.parent_id,
            'icon': self.icon,
            'color': self.color,
            'display_order': self.display_order,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class HealthResource(db.Model):
    """Educational resources in the health library"""
    __tablename__ = 'health_resources'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    slug = db.Column(db.String(500), nullable=False, unique=True)
    category_id = db.Column(db.Integer, db.ForeignKey('health_categories.id'))
    resource_type = db.Column(db.String(50), nullable=False)  # article, video, pdf, infographic, guide, faq
    content = db.Column(db.Text)  # Main content (HTML or Markdown)
    summary = db.Column(db.Text)  # Brief summary/excerpt
    featured_image = db.Column(db.String(500))
    attachments = db.Column(db.JSON)  # Additional files, videos, images
    tags = db.Column(db.JSON)  # Searchable tags
    author = db.Column(db.String(200))
    reviewer = db.Column(db.String(200))  # Medical reviewer
    reading_time = db.Column(db.Integer)  # Estimated reading time in minutes
    difficulty_level = db.Column(db.String(50))  # beginner, intermediate, advanced
    is_featured = db.Column(db.Boolean, default=False)
    is_published = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    published_at = db.Column(db.DateTime)
    last_reviewed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'category_id': self.category_id,
            'resource_type': self.resource_type,
            'content': self.content,
            'summary': self.summary,
            'featured_image': self.featured_image,
            'attachments': self.attachments,
            'tags': self.tags,
            'author': self.author,
            'reviewer': self.reviewer,
            'reading_time': self.reading_time,
            'difficulty_level': self.difficulty_level,
            'is_featured': self.is_featured,
            'is_published': self.is_published,
            'view_count': self.view_count,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'last_reviewed_at': self.last_reviewed_at.isoformat() if self.last_reviewed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class HealthResourceSection(db.Model):
    """Sections within a health resource for better organization"""
    __tablename__ = 'health_resource_sections'
    
    id = db.Column(db.Integer, primary_key=True)
    resource_id = db.Column(db.Integer, db.ForeignKey('health_resources.id'), nullable=False)
    title = db.Column(db.String(500), nullable=False)
    content = db.Column(db.Text)
    section_order = db.Column(db.Integer, default=0)
    section_type = db.Column(db.String(50))  # text, video, image, callout, table, list
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'resource_id': self.resource_id,
            'title': self.title,
            'content': self.content,
            'section_order': self.section_order,
            'section_type': self.section_type,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class PatientResourceAccess(db.Model):
    """Track which resources patients have accessed"""
    __tablename__ = 'patient_resource_access'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('health_resources.id'), nullable=False)
    access_date = db.Column(db.DateTime, default=datetime.utcnow)
    completion_percentage = db.Column(db.Integer, default=0)
    time_spent_seconds = db.Column(db.Integer, default=0)
    is_bookmarked = db.Column(db.Boolean, default=False)
    rating = db.Column(db.Integer)  # 1-5 stars
    feedback = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'resource_id': self.resource_id,
            'access_date': self.access_date.isoformat() if self.access_date else None,
            'completion_percentage': self.completion_percentage,
            'time_spent_seconds': self.time_spent_seconds,
            'is_bookmarked': self.is_bookmarked,
            'rating': self.rating,
            'feedback': self.feedback,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class RecommendedResource(db.Model):
    """Resources recommended to patients by providers"""
    __tablename__ = 'recommended_resources'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('health_resources.id'), nullable=False)
    recommended_by = db.Column(db.String(200))
    recommendation_reason = db.Column(db.Text)
    priority = db.Column(db.String(50))  # high, medium, low
    due_date = db.Column(db.Date)
    is_completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'resource_id': self.resource_id,
            'recommended_by': self.recommended_by,
            'recommendation_reason': self.recommendation_reason,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'is_completed': self.is_completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class HealthLibrarySearch(db.Model):
    """Track search queries for analytics and improvement"""
    __tablename__ = 'health_library_searches'
    
    id = db.Column(db.Integer, primary_key=True)
    search_query = db.Column(db.String(500), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'))
    results_count = db.Column(db.Integer, default=0)
    selected_resource_id = db.Column(db.Integer, db.ForeignKey('health_resources.id'))
    search_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'search_query': self.search_query,
            'patient_id': self.patient_id,
            'results_count': self.results_count,
            'selected_resource_id': self.selected_resource_id,
            'search_date': self.search_date.isoformat() if self.search_date else None
        }

