"""Analytics routes for BharatQA."""
import logging
from flask import Blueprint, jsonify
from src.models import db
from src.models.document import Document
from src.models.qa_interaction import QAInteraction

# Create blueprint
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

@analytics_bp.route('/<int:doc_id>')
def document_analytics(doc_id):
    """Get analytics for a specific document."""
    try:
        document = Document.query.get_or_404(doc_id)
        
        # Get Q&A interactions for this document
        interactions = QAInteraction.query.filter_by(document_id=doc_id).all()
        
        # Calculate metrics
        total_questions = len(interactions)
        avg_score = 0.0
        avg_rating = 0.0
        rated_interactions = 0
        
        if interactions:
            # Average evaluation scores
            scores = [i.overall_score for i in interactions if i.overall_score is not None]
            if scores:
                avg_score = sum(scores) / len(scores)
            
            # Average user ratings
            ratings = [i.user_rating for i in interactions if i.user_rating is not None]
            if ratings:
                avg_rating = sum(ratings) / len(ratings)
                rated_interactions = len(ratings)
        
        return jsonify({
            'document': document.to_dict(),
            'analytics': {
                'total_questions': total_questions,
                'average_answer_score': round(avg_score, 3),
                'average_user_rating': round(avg_rating, 3),
                'rated_interactions': rated_interactions,
                'interactions': [i.to_dict() for i in interactions]
            }
        }), 200
        
    except Exception as e:
        logging.error(f"Error getting document analytics {doc_id}: {str(e)}")
        return jsonify({'error': f'Error getting analytics: {str(e)}'}), 500

@analytics_bp.route('/cache/stats')
def cache_stats():
    """Get embedding cache statistics."""
    try:
        from flask import current_app
        from src.services.cache_service import CacheService
        cache_dir = current_app.config.get('CACHE_DIR', None)
        cache_service = CacheService(cache_dir=cache_dir)
        stats = cache_service.get_cache_stats()
        return jsonify(stats), 200
    except Exception as e:
        logging.error(f"Error getting cache stats: {str(e)}")
        return jsonify({'error': f'Error getting cache stats: {str(e)}'}), 500

@analytics_bp.route('/cache/clear', methods=['POST'])
def clear_cache():
    """Clear embedding cache."""
    try:
        from flask import current_app
        from src.services.cache_service import CacheService
        cache_dir = current_app.config.get('CACHE_DIR', None)
        cache_service = CacheService(cache_dir=cache_dir)
        deleted_count = cache_service.clear()
        return jsonify({
            'message': f'Cache cleared successfully',
            'deleted_files': deleted_count
        }), 200
    except Exception as e:
        logging.error(f"Error clearing cache: {str(e)}")
        return jsonify({'error': f'Error clearing cache: {str(e)}'}), 500