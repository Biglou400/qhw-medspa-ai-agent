"""QHW Health Library routes for educational resource management"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from sqlalchemy import or_, func
import re

health_library_bp = Blueprint('health_library', __name__)

# Import will be done in main.py after db initialization
db = None
HealthCategory = None
HealthResource = None
HealthResourceSection = None
PatientResourceAccess = None
RecommendedResource = None
HealthLibrarySearch = None

def init_health_library_routes(database, models):
    """Initialize routes with database and models"""
    global db, HealthCategory, HealthResource, HealthResourceSection
    global PatientResourceAccess, RecommendedResource, HealthLibrarySearch
    db = database
    HealthCategory = models['HealthCategory']
    HealthResource = models['HealthResource']
    HealthResourceSection = models['HealthResourceSection']
    PatientResourceAccess = models['PatientResourceAccess']
    RecommendedResource = models['RecommendedResource']
    HealthLibrarySearch = models['HealthLibrarySearch']

def generate_slug(text):
    """Generate URL-friendly slug from text"""
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text.strip('-')

# ============================================================================
# HEALTH CATEGORIES
# ============================================================================

@health_library_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all health library categories"""
    try:
        is_active = request.args.get('is_active', 'true').lower() == 'true'
        
        query = HealthCategory.query
        if is_active:
            query = query.filter_by(is_active=True)
        
        categories = query.order_by(HealthCategory.display_order, HealthCategory.name).all()
        
        return jsonify({
            'success': True,
            'categories': [c.to_dict() for c in categories]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/categories', methods=['POST'])
def create_category():
    """Create a new health library category"""
    try:
        data = request.json
        
        # Generate slug if not provided
        slug = data.get('slug') or generate_slug(data['name'])
        
        category = HealthCategory(
            name=data['name'],
            slug=slug,
            description=data.get('description'),
            parent_id=data.get('parent_id'),
            icon=data.get('icon'),
            color=data.get('color'),
            display_order=data.get('display_order', 0)
        )
        db.session.add(category)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Category created successfully',
            'category': category.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    """Update a health library category"""
    try:
        category = HealthCategory.query.get(category_id)
        if not category:
            return jsonify({'success': False, 'error': 'Category not found'}), 404
        
        data = request.json
        if 'name' in data:
            category.name = data['name']
        if 'slug' in data:
            category.slug = data['slug']
        if 'description' in data:
            category.description = data['description']
        if 'parent_id' in data:
            category.parent_id = data['parent_id']
        if 'icon' in data:
            category.icon = data['icon']
        if 'color' in data:
            category.color = data['color']
        if 'display_order' in data:
            category.display_order = data['display_order']
        if 'is_active' in data:
            category.is_active = data['is_active']
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Category updated successfully',
            'category': category.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# HEALTH RESOURCES
# ============================================================================

@health_library_bp.route('/resources', methods=['GET'])
def get_resources():
    """Get health library resources with filtering and search"""
    try:
        category_id = request.args.get('category_id', type=int)
        resource_type = request.args.get('resource_type')
        is_featured = request.args.get('is_featured')
        is_published = request.args.get('is_published', 'true').lower() == 'true'
        search = request.args.get('search')
        tags = request.args.getlist('tags')
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        query = HealthResource.query
        
        if is_published:
            query = query.filter_by(is_published=True)
        if category_id:
            query = query.filter_by(category_id=category_id)
        if resource_type:
            query = query.filter_by(resource_type=resource_type)
        if is_featured is not None:
            query = query.filter_by(is_featured=is_featured.lower() == 'true')
        
        # Search in title, summary, and content
        if search:
            search_term = f'%{search}%'
            query = query.filter(
                or_(
                    HealthResource.title.ilike(search_term),
                    HealthResource.summary.ilike(search_term),
                    HealthResource.content.ilike(search_term)
                )
            )
        
        # Filter by tags
        if tags:
            for tag in tags:
                query = query.filter(HealthResource.tags.contains([tag]))
        
        total = query.count()
        resources = query.order_by(
            HealthResource.is_featured.desc(),
            HealthResource.published_at.desc()
        ).limit(limit).offset(offset).all()
        
        return jsonify({
            'success': True,
            'total': total,
            'limit': limit,
            'offset': offset,
            'resources': [r.to_dict() for r in resources]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/resources/<int:resource_id>', methods=['GET'])
def get_resource(resource_id):
    """Get a specific health resource with sections"""
    try:
        resource = HealthResource.query.get(resource_id)
        if not resource:
            return jsonify({'success': False, 'error': 'Resource not found'}), 404
        
        # Increment view count
        resource.view_count += 1
        db.session.commit()
        
        # Get sections
        sections = HealthResourceSection.query.filter_by(
            resource_id=resource_id
        ).order_by(HealthResourceSection.section_order).all()
        
        resource_dict = resource.to_dict()
        resource_dict['sections'] = [s.to_dict() for s in sections]
        
        return jsonify({
            'success': True,
            'resource': resource_dict
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/resources/slug/<string:slug>', methods=['GET'])
def get_resource_by_slug(slug):
    """Get a resource by its slug"""
    try:
        resource = HealthResource.query.filter_by(slug=slug, is_published=True).first()
        if not resource:
            return jsonify({'success': False, 'error': 'Resource not found'}), 404
        
        # Increment view count
        resource.view_count += 1
        db.session.commit()
        
        # Get sections
        sections = HealthResourceSection.query.filter_by(
            resource_id=resource.id
        ).order_by(HealthResourceSection.section_order).all()
        
        resource_dict = resource.to_dict()
        resource_dict['sections'] = [s.to_dict() for s in sections]
        
        return jsonify({
            'success': True,
            'resource': resource_dict
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/resources', methods=['POST'])
def create_resource():
    """Create a new health resource"""
    try:
        data = request.json
        
        # Generate slug if not provided
        slug = data.get('slug') or generate_slug(data['title'])
        
        resource = HealthResource(
            title=data['title'],
            slug=slug,
            category_id=data.get('category_id'),
            resource_type=data['resource_type'],
            content=data.get('content'),
            summary=data.get('summary'),
            featured_image=data.get('featured_image'),
            attachments=data.get('attachments', []),
            tags=data.get('tags', []),
            author=data.get('author'),
            reviewer=data.get('reviewer'),
            reading_time=data.get('reading_time'),
            difficulty_level=data.get('difficulty_level', 'beginner'),
            is_featured=data.get('is_featured', False),
            is_published=data.get('is_published', False)
        )
        
        if resource.is_published and not resource.published_at:
            resource.published_at = datetime.utcnow()
        
        db.session.add(resource)
        db.session.commit()
        
        # Add sections if provided
        if 'sections' in data:
            for section_data in data['sections']:
                section = HealthResourceSection(
                    resource_id=resource.id,
                    title=section_data['title'],
                    content=section_data.get('content'),
                    section_order=section_data.get('section_order', 0),
                    section_type=section_data.get('section_type', 'text')
                )
                db.session.add(section)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Resource created successfully',
            'resource': resource.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/resources/<int:resource_id>', methods=['PUT'])
def update_resource(resource_id):
    """Update a health resource"""
    try:
        resource = HealthResource.query.get(resource_id)
        if not resource:
            return jsonify({'success': False, 'error': 'Resource not found'}), 404
        
        data = request.json
        
        if 'title' in data:
            resource.title = data['title']
        if 'slug' in data:
            resource.slug = data['slug']
        if 'category_id' in data:
            resource.category_id = data['category_id']
        if 'resource_type' in data:
            resource.resource_type = data['resource_type']
        if 'content' in data:
            resource.content = data['content']
        if 'summary' in data:
            resource.summary = data['summary']
        if 'featured_image' in data:
            resource.featured_image = data['featured_image']
        if 'attachments' in data:
            resource.attachments = data['attachments']
        if 'tags' in data:
            resource.tags = data['tags']
        if 'author' in data:
            resource.author = data['author']
        if 'reviewer' in data:
            resource.reviewer = data['reviewer']
        if 'reading_time' in data:
            resource.reading_time = data['reading_time']
        if 'difficulty_level' in data:
            resource.difficulty_level = data['difficulty_level']
        if 'is_featured' in data:
            resource.is_featured = data['is_featured']
        if 'is_published' in data:
            was_published = resource.is_published
            resource.is_published = data['is_published']
            if not was_published and resource.is_published:
                resource.published_at = datetime.utcnow()
        if 'last_reviewed_at' in data:
            resource.last_reviewed_at = datetime.fromisoformat(data['last_reviewed_at'])
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Resource updated successfully',
            'resource': resource.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/resources/<int:resource_id>', methods=['DELETE'])
def delete_resource(resource_id):
    """Delete a health resource (soft delete by unpublishing)"""
    try:
        resource = HealthResource.query.get(resource_id)
        if not resource:
            return jsonify({'success': False, 'error': 'Resource not found'}), 404
        
        resource.is_published = False
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Resource deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# RESOURCE SECTIONS
# ============================================================================

@health_library_bp.route('/resources/<int:resource_id>/sections', methods=['POST'])
def add_resource_section(resource_id):
    """Add a section to a resource"""
    try:
        resource = HealthResource.query.get(resource_id)
        if not resource:
            return jsonify({'success': False, 'error': 'Resource not found'}), 404
        
        data = request.json
        section = HealthResourceSection(
            resource_id=resource_id,
            title=data['title'],
            content=data.get('content'),
            section_order=data.get('section_order', 0),
            section_type=data.get('section_type', 'text')
        )
        db.session.add(section)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Section added successfully',
            'section': section.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/sections/<int:section_id>', methods=['PUT'])
def update_section(section_id):
    """Update a resource section"""
    try:
        section = HealthResourceSection.query.get(section_id)
        if not section:
            return jsonify({'success': False, 'error': 'Section not found'}), 404
        
        data = request.json
        if 'title' in data:
            section.title = data['title']
        if 'content' in data:
            section.content = data['content']
        if 'section_order' in data:
            section.section_order = data['section_order']
        if 'section_type' in data:
            section.section_type = data['section_type']
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Section updated successfully',
            'section': section.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# PATIENT RESOURCE ACCESS
# ============================================================================

@health_library_bp.route('/access/patient/<int:patient_id>', methods=['GET'])
def get_patient_access_history(patient_id):
    """Get patient's resource access history"""
    try:
        limit = request.args.get('limit', 50, type=int)
        
        access_records = PatientResourceAccess.query.filter_by(
            patient_id=patient_id
        ).order_by(PatientResourceAccess.access_date.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'access_history': [a.to_dict() for a in access_records]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/access', methods=['POST'])
def record_resource_access():
    """Record a patient accessing a resource"""
    try:
        data = request.json
        
        # Check if access record already exists
        access = PatientResourceAccess.query.filter_by(
            patient_id=data['patient_id'],
            resource_id=data['resource_id']
        ).first()
        
        if access:
            # Update existing record
            access.access_date = datetime.utcnow()
            if 'completion_percentage' in data:
                access.completion_percentage = data['completion_percentage']
            if 'time_spent_seconds' in data:
                access.time_spent_seconds += data.get('time_spent_seconds', 0)
        else:
            # Create new record
            access = PatientResourceAccess(
                patient_id=data['patient_id'],
                resource_id=data['resource_id'],
                completion_percentage=data.get('completion_percentage', 0),
                time_spent_seconds=data.get('time_spent_seconds', 0)
            )
            db.session.add(access)
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Access recorded successfully',
            'access': access.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/access/<int:access_id>/bookmark', methods=['POST'])
def toggle_bookmark(access_id):
    """Toggle bookmark status for a resource"""
    try:
        access = PatientResourceAccess.query.get(access_id)
        if not access:
            return jsonify({'success': False, 'error': 'Access record not found'}), 404
        
        access.is_bookmarked = not access.is_bookmarked
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Bookmark toggled successfully',
            'is_bookmarked': access.is_bookmarked
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/access/<int:access_id>/rate', methods=['POST'])
def rate_resource(access_id):
    """Rate a resource"""
    try:
        access = PatientResourceAccess.query.get(access_id)
        if not access:
            return jsonify({'success': False, 'error': 'Access record not found'}), 404
        
        data = request.json
        access.rating = data.get('rating')
        access.feedback = data.get('feedback')
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Rating submitted successfully',
            'access': access.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# RECOMMENDED RESOURCES
# ============================================================================

@health_library_bp.route('/recommendations/patient/<int:patient_id>', methods=['GET'])
def get_patient_recommendations(patient_id):
    """Get resources recommended to a patient"""
    try:
        include_completed = request.args.get('include_completed', 'false').lower() == 'true'
        
        query = RecommendedResource.query.filter_by(patient_id=patient_id)
        
        if not include_completed:
            query = query.filter_by(is_completed=False)
        
        recommendations = query.order_by(
            RecommendedResource.priority.desc(),
            RecommendedResource.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'recommendations': [r.to_dict() for r in recommendations]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/recommendations', methods=['POST'])
def recommend_resource():
    """Recommend a resource to a patient"""
    try:
        data = request.json
        recommendation = RecommendedResource(
            patient_id=data['patient_id'],
            resource_id=data['resource_id'],
            recommended_by=data.get('recommended_by'),
            recommendation_reason=data.get('recommendation_reason'),
            priority=data.get('priority', 'medium'),
            due_date=datetime.fromisoformat(data['due_date']).date() if data.get('due_date') else None
        )
        db.session.add(recommendation)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Resource recommended successfully',
            'recommendation': recommendation.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/recommendations/<int:recommendation_id>/complete', methods=['POST'])
def complete_recommendation(recommendation_id):
    """Mark a recommendation as completed"""
    try:
        recommendation = RecommendedResource.query.get(recommendation_id)
        if not recommendation:
            return jsonify({'success': False, 'error': 'Recommendation not found'}), 404
        
        recommendation.is_completed = True
        recommendation.completed_at = datetime.utcnow()
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Recommendation marked as completed'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# SEARCH
# ============================================================================

@health_library_bp.route('/search', methods=['GET'])
def search_resources():
    """Search health library resources"""
    try:
        query_text = request.args.get('q', '')
        patient_id = request.args.get('patient_id', type=int)
        limit = request.args.get('limit', 20, type=int)
        
        if not query_text:
            return jsonify({'success': False, 'error': 'Search query required'}), 400
        
        # Search in resources
        search_term = f'%{query_text}%'
        resources = HealthResource.query.filter(
            HealthResource.is_published == True,
            or_(
                HealthResource.title.ilike(search_term),
                HealthResource.summary.ilike(search_term),
                HealthResource.content.ilike(search_term)
            )
        ).limit(limit).all()
        
        # Log search
        search_log = HealthLibrarySearch(
            search_query=query_text,
            patient_id=patient_id,
            results_count=len(resources)
        )
        db.session.add(search_log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'query': query_text,
            'count': len(resources),
            'results': [r.to_dict() for r in resources]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@health_library_bp.route('/search/popular', methods=['GET'])
def get_popular_searches():
    """Get popular search queries"""
    try:
        limit = request.args.get('limit', 10, type=int)
        days = request.args.get('days', 30, type=int)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        popular = db.session.query(
            HealthLibrarySearch.search_query,
            func.count(HealthLibrarySearch.id).label('count')
        ).filter(
            HealthLibrarySearch.search_date >= start_date
        ).group_by(
            HealthLibrarySearch.search_query
        ).order_by(
            func.count(HealthLibrarySearch.id).desc()
        ).limit(limit).all()
        
        return jsonify({
            'success': True,
            'popular_searches': [{'query': q, 'count': c} for q, c in popular]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

